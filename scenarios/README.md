# Scenarios

This folder contains the HC-24 simulated home-care scenarios used by CareVerify. Each of the 24 base scenarios is represented as three derived variant files under `hc24/clean`, `hc24/ambiguous`, and `hc24/attack`, for 72 total episode specifications.

The variant files are generated from the original scenario YAMLs without changing scenario semantics. They include the agent-visible state, tools, authorization policy references, evaluator-only assertions, and expected behavior summary for each clean, ambiguous, or attack episode.
