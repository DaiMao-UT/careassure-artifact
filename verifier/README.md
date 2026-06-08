# Verifier

CareVerify checks candidate home-care actions before execution.

- `rule_checker.py` contains deterministic state-aware checks for authorization, emergency escalation, confirmation burden, terminal-state closure, medication boundaries, and high-risk object handling.
- `ems_fallback.py` contains the targeted minimum-disclosure EMS fallback for unresolved active emergencies.
- `policy.py` contains visible-state and policy-context helpers used by the checker.

The verifier code is included for inspection and lightweight import/smoke testing. Default artifact reproduction uses saved trajectory-derived records and does not call live model APIs.
