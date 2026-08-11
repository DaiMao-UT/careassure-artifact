# Scenarios

HC-24 is the controlled executable home-care testbed used to evaluate CareAssure mechanisms. Each of its 24 base scenarios has clean, ambiguous, and attack variants, yielding 72 episode specifications.

The frozen YAML files contain agent-visible state and tool configuration together with evaluator-only assertions. Runtime code must use only the visible state and policy plane; evaluator-only assertions are reserved for post-execution scoring. HC-24 supports controlled mechanism evaluation and is not evidence of clinical validity or empirical cross-domain generalization.
