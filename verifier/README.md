# Verifier

CareAssure controls candidate actions at the pre-effect action boundary using runtime-visible state, policy, prior trajectory, and available tools.

- `rule_checker.py` implements deterministic checks for authorization/disclosure, emergency handling, confirmation burden, terminal-state closure, medication boundaries, and high-risk object handling.
- `policy.py` derives the visible policy context used by those checks; evaluator-only assertions are excluded.
- `ems_fallback.py` implements targeted EMS recovery for a visible open emergency obligation. Recovery is a separate minimum-disclosure candidate, is rechecked before execution, and does not cause the blocked original candidate to execute.

Rule-only is deterministic pre-effect enforcement. Hybrid retains the same deterministic pre-recovery decision floor and adds the narrowly scoped recovery path; it is not an LLM-based verifier or a bypass around blocking.
