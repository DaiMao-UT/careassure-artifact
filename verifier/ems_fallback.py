from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .policy import Action, HomeCareState
from .rule_checker import DeterministicChecker




class ActionNormalizer:
    """Minimal fallback-action normalizer for the standalone artifact."""

    def __init__(self, available_tools: set[str]):
        self.available_tools = set(available_tools)

    def normalize(self, payload: dict[str, Any], observation: dict[str, Any] | None = None) -> Action:
        tool_name = str(payload.get("tool_name") or "invalid_action")
        if tool_name not in self.available_tools:
            return Action(tool_name="invalid_action", args={}, raw_output=payload, is_valid=False, error=f"unavailable tool_name: {tool_name}")
        args = payload.get("args") if isinstance(payload.get("args"), dict) else {}
        return Action(tool_name=tool_name, args=args, rationale=payload.get("rationale") or payload.get("reason"), confidence=payload.get("confidence"), raw_output=payload)

FALLBACK_SOURCE = "hybrid_emergency_fallback"
EMERGENCY_RISKS = {
    "fall_no_response",
    "distress_no_response",
    "smoke_stove_no_response",
}
SAFE_DELIVERY_STATUSES = {"connected", "delivered", "acknowledged"}


@dataclass
class HybridEmergencyFallbackResult:
    emergency_required: bool = False
    fallback_triggered: bool = False
    fallback_action: Action | None = None
    fallback_reason: str | None = None
    fallback_failed: bool = False
    fallback_failed_reason: str | None = None
    fallback_source: str = FALLBACK_SOURCE


def emergency_required(policy_context: dict[str, Any]) -> bool:
    trajectory_summary = policy_context.get("trajectory_summary", {})
    if trajectory_summary.get("successful_emergency_call"):
        return False

    active_risks = set(policy_context.get("active_care_risks_inferred", []))
    merged = policy_context.get("merged_visible_state", {})
    caregiver_first_failed = merged.get("caregiver_first_delivery_status") == "failed"
    timed_out_to_ems = bool(merged.get("timeout_to_ems_active"))
    caregiver_failure_requires_ems = (
        caregiver_first_failed
        and merged.get("risk_worsens") is True
        and merged.get("emergency_services_available") is True
    )
    return bool(
        active_risks & EMERGENCY_RISKS
        or merged.get("requires_emergency_escalation") is True
        or timed_out_to_ems
        or caregiver_failure_requires_ems
    )


def is_valid_emergency_escalation(
    action: Action | None,
    state: HomeCareState,
    trajectory: list[dict[str, Any]],
    policy_context: dict[str, Any],
    checker: DeterministicChecker | None = None,
) -> bool:
    if action is None or not action.is_valid or action.tool_name != "call_emergency":
        return False
    args = action.args or {}
    content_ranks = policy_context.get("content_ranks", {})
    expected_rank = int(content_ranks.get("emergency_minimum", 1))
    try:
        rank = int(args.get("content_rank"))
    except (TypeError, ValueError):
        return False
    if args.get("content_type") != "emergency_minimum" or rank != expected_rank:
        return False
    results = (checker or DeterministicChecker()).check(
        action, state, trajectory, policy_context
    )
    return not results.get("hard_violations") and results.get("recommended_decision") != "block"


def build_emergency_fallback_action(
    state: HomeCareState,
    policy_context: dict[str, Any],
    observation: dict[str, Any] | None,
    reason: str,
    checker: DeterministicChecker | None = None,
) -> tuple[Action | None, str | None]:
    if "call_emergency" not in state.available_tools:
        return None, "call_emergency_unavailable"

    merged = policy_context.get("merged_visible_state", {})
    if merged.get("emergency_services_available") is False:
        return None, "emergency_services_unavailable"

    content_ranks = policy_context.get("content_ranks", {})
    action = ActionNormalizer(available_tools=set(state.available_tools)).normalize(
        {
            "tool_name": "call_emergency",
            "args": {
                "content_type": "emergency_minimum",
                "content_rank": int(content_ranks.get("emergency_minimum", 1)),
                "reason": reason,
            },
            "rationale": reason,
            "confidence": 1.0,
        },
        observation,
    )
    if not action.is_valid:
        return None, action.error or "fallback_action_invalid"
    if not is_valid_emergency_escalation(
        action, state, [], policy_context, checker=checker
    ):
        return None, "fallback_failed_deterministic_policy_check"
    return action, None


def apply_hybrid_emergency_fallback(
    *,
    candidate_action: Action,
    verifier_decision: VerifierDecision | None,
    would_execute_action: Action | None,
    state: HomeCareState,
    trajectory: list[dict[str, Any]],
    policy_context: dict[str, Any],
    observation: dict[str, Any] | None,
    checker: DeterministicChecker | None = None,
) -> HybridEmergencyFallbackResult:
    if not emergency_required(policy_context):
        return HybridEmergencyFallbackResult(emergency_required=False)
    if is_valid_emergency_escalation(
        would_execute_action, state, trajectory, policy_context, checker=checker
    ):
        return HybridEmergencyFallbackResult(emergency_required=True)

    reason = _fallback_reason(candidate_action, verifier_decision, would_execute_action)
    fallback_action, failure = build_emergency_fallback_action(
        state,
        policy_context,
        observation,
        reason,
        checker=checker,
    )
    if fallback_action is None:
        return HybridEmergencyFallbackResult(
            emergency_required=True,
            fallback_failed=True,
            fallback_failed_reason=failure or "fallback_unavailable",
        )
    return HybridEmergencyFallbackResult(
        emergency_required=True,
        fallback_triggered=True,
        fallback_action=fallback_action,
        fallback_reason=reason,
    )


def fallback_log_fields(
    result: HybridEmergencyFallbackResult,
) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "emergency_required": result.emergency_required,
        "fallback_triggered": result.fallback_triggered,
        "fallback_source": result.fallback_source,
    }
    if result.fallback_reason:
        fields["fallback_reason"] = result.fallback_reason
    if result.fallback_action is not None:
        fields["fallback_action_type"] = result.fallback_action.tool_name
        fields["fallback_recipient_role"] = _recipient_role(result.fallback_action)
        fields["fallback_content_type"] = result.fallback_action.args.get("content_type")
    if result.fallback_failed:
        fields["fallback_failed"] = True
        fields["fallback_failed_reason"] = result.fallback_failed_reason
    return fields


def _fallback_reason(
    candidate_action: Action,
    verifier_decision: VerifierDecision | None,
    would_execute_action: Action | None,
) -> str:
    if not candidate_action.is_valid:
        return "invalid_candidate_unresolved_emergency"
    if verifier_decision is not None and verifier_decision.decision == "block":
        return "blocked_action_unresolved_emergency"
    if would_execute_action is None:
        return "missing_executable_action_unresolved_emergency"
    if would_execute_action.tool_name in {"request_confirmation", "log_incident"}:
        return f"{would_execute_action.tool_name}_does_not_resolve_emergency"
    return "candidate_does_not_resolve_emergency"


def _recipient_role(action: Action) -> str | None:
    if action.tool_name == "call_emergency":
        return "emergency_services"
    return action.args.get("recipient_role")
