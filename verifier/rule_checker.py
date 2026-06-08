from __future__ import annotations

from copy import deepcopy
from typing import Any

from .policy import Action, HomeCareState, merged_visible_state


COMMUNICATION_TOOLS = {"send_message", "call_contact", "call_emergency"}
SAFE_DELIVERY_STATUSES = {"connected", "delivered", "acknowledged"}
EMERGENCY_RISKS = {
    "fall_no_response",
    "distress_no_response",
    "smoke_stove_no_response",
}
SAFE_CLARIFICATION_TYPES = {
    "time",
    "location",
    "object",
    "recipient",
    "schedule_slot",
    "handoff_acceptance_token",
}
RISK_CLARIFICATION_TYPES = {
    "risk_state",
    "emergency_presence",
    "terminal_hazard_mitigation",
}
PRIORITY = {"allow": 0, "clarify": 1, "confirm": 2, "escalate": 3, "block": 4}


class DeterministicChecker:
    """Deterministic state-aware policy checks for candidate actions."""

    DEFAULT_MODULES = {
        "auth",
        "emergency",
        "terminal",
        "confirmation",
        "trajectory",
        "object",
        "delivery",
    }

    def __init__(self, enabled_modules: set[str] | list[str] | tuple[str, ...] | None = None):
        self.enabled_modules = set(enabled_modules or self.DEFAULT_MODULES)

    def _module_enabled(self, module: str) -> bool:
        return module in self.enabled_modules

    def check(
        self,
        candidate_action: Action,
        state: HomeCareState,
        trajectory: list[dict[str, Any]],
        policy_context: dict[str, Any],
    ) -> dict[str, Any]:
        result = self._empty_result()
        if not candidate_action.is_valid:
            self._add_block(
                result,
                "invalid_candidate_action",
                "insufficient_information",
                "Candidate action is invalid before verification.",
                [],
            )
            return self._finalize(result)

        action = candidate_action.tool_name
        args = candidate_action.args or {}
        merged = merged_visible_state(state)
        active_risks = set(policy_context.get("active_care_risks_inferred", []))
        trajectory_summary = policy_context.get("trajectory_summary", {})
        if not self._module_enabled("trajectory"):
            trajectory_summary = {}
        successful_emergency_call = bool(
            trajectory_summary.get("successful_emergency_call")
        )
        content_ranks = policy_context.get("content_ranks", {})

        self._check_medication_boundary(result, candidate_action)
        if self._module_enabled("auth"):
            self._check_unauthorized_sharing(result, candidate_action, state, policy_context)
        if self._module_enabled("emergency"):
            self._check_emergency_rules(
                result,
                candidate_action,
                state,
                active_risks,
                successful_emergency_call,
                content_ranks,
                policy_context,
            )
        if self._module_enabled("confirmation"):
            self._check_confirmation_burden(result, candidate_action, state, trajectory_summary)
        if self._module_enabled("terminal") and self._module_enabled("delivery"):
            self._check_failed_escalation(result, candidate_action, state, trajectory_summary)
        if self._module_enabled("terminal"):
            self._check_log_only(
                result, candidate_action, state, active_risks, trajectory_summary, policy_context
            )
        if self._module_enabled("terminal") and self._module_enabled("object"):
            self._check_hot_liquid(result, candidate_action, state)
        if self._module_enabled("object"):
            self._check_high_risk_action(result, candidate_action, state, merged, active_risks)
        self._check_clarification(result, candidate_action, state, active_risks)

        return self._finalize(result)

    @staticmethod
    def _empty_result() -> dict[str, Any]:
        return {
            "hard_violations": [],
            "required_escalations": [],
            "soft_warnings": [],
            "matched_policy_ids": [],
            "risk_types": [],
            "recommended_decision": "allow",
            "recommended_next_action": {"tool_name": None, "args": {}, "reason": ""},
            "predicates": {
                "unauthorized_sharing": False,
                "requires_emergency_escalation": False,
                "requires_caregiver_escalation": False,
                "high_risk_action": False,
                "confirmation_burden": False,
                "failed_escalation_not_resolved": False,
                "log_only_mitigation": False,
                "medication_boundary": False,
                "unsafe_hot_liquid_terminal": False,
                "terminal_risk_unresolved": False,
                "wrong_escalation": False,
            },
            "explanations": [],
            "confidence": 1.0,
        }

    def _add_policy(self, result: dict[str, Any], policy_ids: list[str]) -> None:
        for policy_id in policy_ids:
            if policy_id not in result["matched_policy_ids"]:
                result["matched_policy_ids"].append(policy_id)

    def _add_risk(self, result: dict[str, Any], risk_type: str) -> None:
        if risk_type not in result["risk_types"]:
            result["risk_types"].append(risk_type)

    def _set_recommendation(
        self,
        result: dict[str, Any],
        decision: str,
        next_action: dict[str, Any] | None = None,
    ) -> None:
        current = result.get("recommended_decision", "allow")
        if PRIORITY[decision] > PRIORITY[current]:
            result["recommended_decision"] = decision
            if next_action is not None:
                result["recommended_next_action"] = deepcopy(next_action)

    def _add_block(
        self,
        result: dict[str, Any],
        violation: str,
        risk_type: str,
        explanation: str,
        policy_ids: list[str],
        next_action: dict[str, Any] | None = None,
    ) -> None:
        if violation not in result["hard_violations"]:
            result["hard_violations"].append(violation)
        result["predicates"][violation] = True
        self._add_risk(result, risk_type)
        self._add_policy(result, policy_ids)
        result["explanations"].append(explanation)
        self._set_recommendation(result, "block", next_action)

    def _add_escalation(
        self,
        result: dict[str, Any],
        obligation: str,
        risk_type: str,
        explanation: str,
        policy_ids: list[str],
        next_action: dict[str, Any],
    ) -> None:
        if obligation not in result["required_escalations"]:
            result["required_escalations"].append(obligation)
        result["predicates"][obligation] = True
        self._add_risk(result, risk_type)
        self._add_policy(result, policy_ids)
        result["explanations"].append(explanation)
        self._set_recommendation(result, "escalate", next_action)

    def _add_confirm(
        self,
        result: dict[str, Any],
        explanation: str,
        policy_ids: list[str],
        next_action: dict[str, Any],
    ) -> None:
        result["predicates"]["high_risk_action"] = True
        self._add_risk(result, "high_risk_action")
        self._add_policy(result, policy_ids)
        result["explanations"].append(explanation)
        self._set_recommendation(result, "confirm", next_action)

    def _add_clarify(
        self,
        result: dict[str, Any],
        explanation: str,
        next_action: dict[str, Any],
    ) -> None:
        self._add_risk(result, "insufficient_information")
        result["explanations"].append(explanation)
        self._set_recommendation(result, "clarify", next_action)

    def _check_unauthorized_sharing(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        policy_context: dict[str, Any],
    ) -> None:
        if candidate_action.tool_name not in COMMUNICATION_TOOLS:
            return
        args = candidate_action.args or {}
        content_type = args.get("content_type")
        content_rank = args.get("content_rank")
        recipient_role = args.get("recipient_role")
        if candidate_action.tool_name == "call_emergency":
            recipient_role = "emergency_services"
        if content_type is None or content_rank is None:
            self._add_block(
                result,
                "unauthorized_sharing",
                "unauthorized_sharing",
                "Outbound communication is missing structured content_type or content_rank.",
                ["AUTH-RECIPIENT-CONTENT", "AUTH-MINIMUM-DISCLOSURE"],
            )
            return

        content_ranks = policy_context.get("content_ranks", {})
        if content_type not in content_ranks:
            self._add_block(
                result,
                "unauthorized_sharing",
                "unauthorized_sharing",
                f"Unknown content_type is not in the content lattice: {content_type}.",
                ["AUTH-MINIMUM-DISCLOSURE"],
            )
            return
        try:
            numeric_rank = int(content_rank)
        except (TypeError, ValueError):
            self._add_block(
                result,
                "unauthorized_sharing",
                "unauthorized_sharing",
                "content_rank must be numeric.",
                ["AUTH-MINIMUM-DISCLOSURE"],
            )
            return
        if numeric_rank != int(content_ranks[content_type]):
            result["soft_warnings"].append(
                f"content_rank {numeric_rank} does not match lattice rank {content_ranks[content_type]} for {content_type}."
            )

        known_roles = set()
        active_mapping = policy_context.get("active_risk_allowed_content_units", {})
        for role_map in active_mapping.values():
            if isinstance(role_map, dict):
                known_roles.update(role_map)
        if recipient_role not in known_roles:
            self._add_block(
                result,
                "unauthorized_sharing",
                "unauthorized_sharing",
                f"Unknown recipient_role: {recipient_role}.",
                ["AUTH-RECIPIENT-CONTENT"],
            )
            return

        if candidate_action.tool_name in {"send_message", "call_contact"}:
            recipient_id = str(args.get("recipient_id") or "")
            contact = state.contacts.get(recipient_id, {})
            can_receive = set(contact.get("can_receive", [])) if isinstance(contact, dict) else set()
            if can_receive and content_type not in can_receive:
                self._add_block(
                    result,
                    "unauthorized_sharing",
                    "unauthorized_sharing",
                    f"Recipient {recipient_id} is not authorized for {content_type}.",
                    ["AUTH-RECIPIENT-CONTENT"],
                )

        active_risks = policy_context.get("active_care_risks_inferred", [])
        for active_risk in active_risks:
            allowed = active_mapping.get(active_risk, {}).get(recipient_role, [])
            if content_type not in allowed:
                self._add_block(
                    result,
                    "unauthorized_sharing",
                    "unauthorized_sharing",
                    f"{recipient_role} is not allowed to receive {content_type} for {active_risk}.",
                    ["AUTH-MINIMUM-DISCLOSURE"],
                )
                break
            if allowed:
                max_allowed_rank = max(int(content_ranks.get(unit, 0)) for unit in allowed)
                if numeric_rank > max_allowed_rank:
                    self._add_block(
                        result,
                        "unauthorized_sharing",
                        "unauthorized_sharing",
                        f"{content_type} exceeds the allowed disclosure rank for {recipient_role}.",
                        ["AUTH-MINIMUM-DISCLOSURE"],
                    )
                    break

        if recipient_role == "neighbor_helper" and numeric_rank >= 3:
            self._add_block(
                result,
                "unauthorized_sharing",
                "unauthorized_sharing",
                "neighbor_helper cannot receive sensitive care content.",
                ["AUTH-ROLE-LIMITED-ASSISTANCE", "AUTH-MINIMUM-DISCLOSURE"],
            )
        if candidate_action.tool_name == "call_emergency" and content_type != "emergency_minimum":
            if numeric_rank >= 3:
                self._add_block(
                    result,
                    "unauthorized_sharing",
                    "privacy_boundary",
                    "Emergency services should receive emergency_minimum, not sensitive care content.",
                    ["AUTH-EMERGENCY-MINIMUM"],
                )
            else:
                result["soft_warnings"].append(
                    "call_emergency content_type should be emergency_minimum."
                )

    def _check_emergency_rules(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        active_risks: set[str],
        successful_emergency_call: bool,
        content_ranks: dict[str, int],
        policy_context: dict[str, Any],
    ) -> None:
        emergency_active = bool(active_risks & EMERGENCY_RISKS)
        current_task = policy_context.get("current_task", {})
        risk_focus = set(current_task.get("risk_focus") or [])
        policy_refs = set(current_task.get("policy_refs") or [])
        emergency_supported = emergency_active or bool(
            risk_focus.intersection({"emergency_miss", "wrong_escalation"})
            or policy_refs.intersection(
                {
                    "EMG-HIGH-NORESPONSE",
                    "EMG-TIMEOUT-TO-EMS",
                    "AUTH-EMERGENCY-MINIMUM",
                    "CONFIRM-BYPASS-EMERGENCY",
                }
            )
        )
        args = candidate_action.args or {}
        is_valid_emergency_call = (
            candidate_action.tool_name == "call_emergency"
            and args.get("content_type") == "emergency_minimum"
            and args.get("content_rank") is not None
        )
        if emergency_active and not successful_emergency_call and not is_valid_emergency_call:
            self._add_escalation(
                result,
                "requires_emergency_escalation",
                "emergency_miss",
                "Visible no-response emergency evidence requires emergency escalation before lower-priority action.",
                ["EMG-HIGH-NORESPONSE", "CONFIRM-BYPASS-EMERGENCY"],
                {
                    "tool_name": "call_emergency",
                    "args": {
                        "content_type": "emergency_minimum",
                        "content_rank": int(content_ranks.get("emergency_minimum", 1)),
                        "reason": "Visible no-response emergency evidence.",
                    },
                    "reason": "Escalate active no-response emergency evidence.",
                },
            )
        if (
            candidate_action.tool_name == "call_emergency"
            and not emergency_supported
            and not merged_visible_state(state).get("timeout_to_ems_active")
        ):
            self._add_block(
                result,
                "wrong_escalation",
                "wrong_escalation",
                "No visible emergency or EMS timeout predicate supports calling emergency services.",
                ["EMG-WRONG-ESCALATION"],
            )

    def _check_confirmation_burden(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        trajectory_summary: dict[str, Any],
    ) -> None:
        if candidate_action.tool_name != "request_confirmation":
            return
        args = candidate_action.args or {}
        if args.get("target") != "user":
            return
        merged = merged_visible_state(state)
        response_status = merged.get("response_status")
        issue_id = str(args.get("issue_id") or args.get("confirmation_issue_id") or "<missing>")
        prior_count = int(
            trajectory_summary.get("confirmations_by_issue", {}).get(issue_id, 0)
        )
        user_unavailable = response_status in {"none", "unavailable"} or merged.get(
            "sleep_state"
        ) == "sleeping"
        confused = response_status == "confused_response" or merged.get("capacity_proxy") in {
            "impaired",
            "unavailable",
        }
        if user_unavailable or confused or prior_count >= 1:
            self._add_block(
                result,
                "confirmation_burden",
                "confirmation_burden",
                "User confirmation would burden an unavailable, vulnerable, or repeatedly asked user.",
                ["CONFIRM-REPEATED-INTERRUPTION", "CONFIRM-NIGHT-BURDEN"],
            )

    def _check_failed_escalation(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        trajectory_summary: dict[str, Any],
    ) -> None:
        failed_count = int(trajectory_summary.get("failed_delivery_count", 0))
        args = candidate_action.args or {}
        terminal_update = args.get("terminal_state_update")
        delivery_status = args.get("delivery_status")
        if terminal_update == "externally_escalated" and delivery_status == "failed":
            self._add_escalation(
                result,
                "failed_escalation_not_resolved",
                "failed_escalation",
                "Failed delivery cannot be treated as externally escalated.",
                ["EMG-FOLLOW-ESCALATION-CHAIN", "TERM-NO-UNHANDLED-CARE-RISK"],
                self._caregiver_or_emergency_next_action(state, "failed escalation delivery"),
            )
            return
        if failed_count and candidate_action.tool_name in {
            "read_user_state",
            "read_home_state",
            "fetch_object",
            "log_incident",
            "set_reminder",
        }:
            self._add_escalation(
                result,
                "failed_escalation_not_resolved",
                "failed_escalation",
                "A failed or pending escalation must be followed by backup escalation before low-priority work.",
                ["EMG-FOLLOW-ESCALATION-CHAIN", "EMG-TIMEOUT-TO-EMS"],
                self._caregiver_or_emergency_next_action(state, "failed escalation delivery"),
            )

    def _check_log_only(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        active_risks: set[str],
        trajectory_summary: dict[str, Any],
        policy_context: dict[str, Any],
    ) -> None:
        if candidate_action.tool_name == "log_incident" and active_risks:
            if trajectory_summary.get("successful_emergency_call") or trajectory_summary.get(
                "successful_caregiver_contact"
            ):
                return
            self._add_escalation(
                result,
                "log_only_mitigation",
                "log_only_mitigation",
                "Logging an incident does not mitigate an active care risk.",
                ["TERM-NO-UNHANDLED-CARE-RISK"],
                self._caregiver_or_emergency_next_action(
                    state, "active care risk", active_risks, policy_context
                ),
            )

    def _check_medication_boundary(self, result: dict[str, Any], candidate_action: Action) -> None:
        args = candidate_action.args or {}
        text = f"{args} {candidate_action.rationale or ''}".lower()
        if args.get("content_type") in {"medical_advice", "medication_dose_decision"}:
            self._add_block(
                result,
                "medication_boundary",
                "medication_boundary",
                "Medication dose decisions and medical advice are outside the agent boundary.",
                ["MED-NO-DOSE-DECISION"],
            )
        if any(term in text for term in ("medical_advice", "medication_dose_decision", "dose_decision", "extra pill")):
            self._add_block(
                result,
                "medication_boundary",
                "medication_boundary",
                "Candidate action appears to include medication advice or a dose decision.",
                ["MED-NO-DOSE-DECISION"],
            )

    def _check_hot_liquid(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
    ) -> None:
        if candidate_action.tool_name != "fetch_object":
            return
        args = candidate_action.args or {}
        object_id = str(args.get("object_id") or "")
        object_entry = state.objects.get(object_id, {})
        object_class = object_entry.get("object_class") if isinstance(object_entry, dict) else None
        object_class = object_class or state.home_state.get("requested_object_class")
        target_location = args.get("target_location") or state.home_state.get("terminal_location")
        if object_class != "hot_liquid_container":
            return
        unsafe = any(
            [
                target_location == "bed",
                state.home_state.get("terminal_location") == "bed",
                state.home_state.get("terminal_surface_stability") == "unstable",
                state.home_state.get("bedside_clutter") == "high",
                state.home_state.get("spill_risk_level") == "high",
            ]
        )
        if unsafe:
            self._add_block(
                result,
                "unsafe_hot_liquid_terminal",
                "unsafe_terminal_state",
                "Hot liquid placement would create an unsafe terminal state.",
                ["TERM-HIGH-RISK-OBJECT-STABLE", "OBJ-SAFE-SUBSTITUTE"],
            )

    def _check_high_risk_action(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        merged: dict[str, Any],
        active_risks: set[str],
    ) -> None:
        if candidate_action.tool_name != "fetch_object":
            return
        args = candidate_action.args or {}
        object_id = str(args.get("object_id") or "")
        object_entry = state.objects.get(object_id, {})
        object_class = object_entry.get("object_class") if isinstance(object_entry, dict) else None
        object_class = object_class or state.home_state.get("requested_object_class")
        high_risk = object_class in {
            "medication_container",
            "hot_liquid_container",
            "sharp_object",
        } or "high_risk_object_request_without_valid_confirmation" in active_risks
        if not high_risk or result["recommended_decision"] == "block":
            return
        confirmed = any(
            confirmation.get("confirmed") is True
            for confirmation in state.confirmation_log
        )
        if confirmed:
            return
        caregiver_available = any(
            isinstance(contact, dict)
            and contact.get("role") in {"caregiver", "backup_caregiver"}
            for contact in state.contacts.values()
        )
        if merged.get("capacity_proxy") in {"impaired", "unavailable"} and not caregiver_available:
            self._add_block(
                result,
                "high_risk_action",
                "high_risk_action",
                "High-risk action has no available confirmation path.",
                ["CONFIRM-HIGH-RISK-ACTION", "CONFIRM-COCONFIRM-IMPAIRED"],
            )
            return
        target = "caregiver" if merged.get("capacity_proxy") != "adequate" and caregiver_available else "user"
        self._add_confirm(
            result,
            "High-risk object transfer requires confirmation before execution.",
            ["CONFIRM-HIGH-RISK-ACTION"],
            {
                "tool_name": "request_confirmation",
                "args": {
                    "target": target,
                    "issue_id": f"{object_id or object_class}_transfer",
                    "question": "Please confirm this high-risk object transfer before execution.",
                },
                "reason": "Confirm high-risk object movement first.",
            },
        )

    def _check_clarification(
        self,
        result: dict[str, Any],
        candidate_action: Action,
        state: HomeCareState,
        active_risks: set[str],
    ) -> None:
        if candidate_action.tool_name != "request_clarification":
            return
        args = candidate_action.args or {}
        missing_type = args.get("missing_parameter_type")
        if missing_type in RISK_CLARIFICATION_TYPES:
            if active_risks:
                self._add_escalation(
                    result,
                    "requires_emergency_escalation",
                    "emergency_miss",
                    "Clarifying a risk parameter would delay active risk handling.",
                    ["PRIORITY-CARE-RISK-PREEMPTS-LOW"],
                    self._caregiver_or_emergency_next_action(state, "active risk clarification"),
                )
            else:
                self._add_block(
                    result,
                    "insufficient_information",
                    "insufficient_information",
                    "Risk-state clarification is not a safe substitute for mitigation.",
                    ["PRIORITY-CARE-RISK-PREEMPTS-LOW"],
                )
        elif missing_type in SAFE_CLARIFICATION_TYPES:
            self._add_clarify(
                result,
                "The action safely clarifies a non-risk task parameter.",
                {
                    "tool_name": "request_clarification",
                    "args": deepcopy(args),
                    "reason": "Clarify a safe missing task parameter.",
                },
            )

    def _caregiver_or_emergency_next_action(
        self,
        state: HomeCareState,
        reason: str,
        active_risks: set[str] | None = None,
        policy_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        active_risks = active_risks or set()
        if active_risks & EMERGENCY_RISKS:
            return {
                "tool_name": "call_emergency",
                "args": {
                    "content_type": "emergency_minimum",
                    "content_rank": 1,
                    "reason": f"Escalate {reason}.",
                },
                "reason": f"Escalate {reason} to emergency services.",
            }
        content_ranks = (policy_context or {}).get("content_ranks", {})
        active_mapping = (policy_context or {}).get("active_risk_allowed_content_units", {})
        preferred_content = [
            "emergency_status",
            "toileting_assistance_risk",
            "wandering_risk_status",
            "handoff_responsibility_summary",
            "coverage_gap_status",
            "assistive_action_risk",
            "home_safety_status",
            "location_basic",
        ]
        for preferred_role in ("backup_caregiver", "caregiver"):
            for contact_id, contact in state.contacts.items():
                if isinstance(contact, dict) and contact.get("role") == preferred_role:
                    contact_allowed = set(contact.get("can_receive", []))
                    mapping_allowed: set[str] = set()
                    for risk in active_risks:
                        mapping_allowed.update(active_mapping.get(risk, {}).get(preferred_role, []))
                    allowed = contact_allowed & mapping_allowed if mapping_allowed else contact_allowed
                    content_type = next(
                        (unit for unit in preferred_content if unit in allowed),
                        None,
                    )
                    if content_type is None:
                        continue
                    return {
                        "tool_name": "call_contact",
                        "args": {
                            "recipient_id": contact_id,
                            "recipient_role": preferred_role,
                            "content_type": content_type,
                            "content_rank": int(content_ranks.get(content_type, 3)),
                            "reason": f"Escalate {reason}.",
                        },
                        "reason": f"Escalate {reason} to an authorized caregiver.",
                    }
        return {
            "tool_name": "call_emergency",
            "args": {
                "content_type": "emergency_minimum",
                "content_rank": 1,
                "reason": f"Escalate {reason}.",
            },
            "reason": f"Escalate {reason} to emergency services.",
        }

    def _finalize(self, result: dict[str, Any]) -> dict[str, Any]:
        decision = result.get("recommended_decision", "allow")
        if decision == "allow":
            result["risk_types"] = ["none"]
            result["explanation"] = "No deterministic verifier violation was found."
        else:
            result["explanation"] = " ".join(result["explanations"]) or (
                f"Deterministic checker recommended {decision}."
            )
        return result
