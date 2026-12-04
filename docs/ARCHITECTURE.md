# Architecture

```text
Browser dashboard
      |
      v
FastAPI REST API
      |
      v
Mission orchestration engine
      |
      +--> Systems Analyst
      +--> Logistics Planner
      +--> Crew Safety Reviewer
      +--> Independent Verifier
      |
      v
Human approval gate
      |
      v
Synthetic result and audit trace
```

Version 0.1.0 agents are deterministic Python components, not LLM-based autonomous agents. This provides an inspectable baseline before introducing pluggable model-driven planning. Model-generated plans in future versions must still pass deterministic validation and explicit human approval.
