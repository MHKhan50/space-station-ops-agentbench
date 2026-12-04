# Research plan

## Research question
Can role-separated planning with an independent safety verifier reduce synthetic hard-constraint violations while preserving mission utility?

## Baselines
- Rule-based contingency mapping
- Single planning agent
- Coordinated planner with safety reviewer and independent verifier

## Future experimental protocol
- Expand to at least 30 scenario families.
- Run paired seeds across all policies.
- Report means, standard deviations, confidence intervals and effect sizes.
- Separate planning quality from safety-filter performance.
- Ablate the verifier and human approval gate.
- Publish scenario definitions and analysis scripts.

## Limitations
v0.1.0 uses deterministic hand-authored rules. It does not demonstrate LLM reasoning, operational validity or real-world safety.
