# OrbitalOps: Space-Station Operations AgentBench

Version `0.1.0`

A local-first web dashboard and research simulator for safety-gated multi-agent space mission operations.

## Product capabilities

- Two station archetypes: International Space Station (ISS) and China's Tiangong.
- Pakistan collaboration/astronaut-participation context represented within selected Tiangong payload scenarios. Pakistan is **not** modelled as a separate station.
- Role-separated workflow: Systems Analyst, Logistics Planner, Crew Safety Reviewer and Independent Verifier.
- Policy comparison: rule-based baseline, single-agent planner and coordinated safety-gated planner.
- Synthetic scenarios: power shortfall, cargo delay, water-reserve pressure, equipment fault and crew workload.
- Human approval gate, safety veto, deterministic run identifiers, JSON API, CLI and browser dashboard.
- Automated tests.

> SAFETY AND SCOPE: This is a synthetic educational/research prototype. It is not connected to ISS, Tiangong, SUPARCO, telemetry, flight software, crew systems or real mission operations. Resource values, thresholds, events and outcomes are invented. Do not use it for real spacecraft or crew-safety decisions.

## macOS / VS Code setup

```bash
cd space-station-ops-agentbench
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest -q
uvicorn orbitalops.api:app --reload
```

Open http://127.0.0.1:8000. API documentation: http://127.0.0.1:8000/docs.

## CLI

```bash
orbitalops list-scenarios
orbitalops run --station tiangong --scenario power_shortfall
orbitalops run --station iss --scenario cargo_delay --policy rule_based --output reports/iss-cargo.json
orbitalops run --station tiangong --scenario cargo_delay --approve
```

Alternative:

```bash
python -m orbitalops.cli list-scenarios
python -m orbitalops.cli run --station tiangong --scenario power_shortfall
```

## Research question

Does role-separated planning with an independent safety verifier reduce synthetic constraint violations while retaining useful mission utility, compared with simpler baselines?

Metrics: synthetic utility score, constraint violations, safety veto, approval state and resource index. Version 0.1.0 uses deterministic Python agents as an inspectable baseline. It does not claim LLM reasoning, empirical superiority or operational validity.

## Pakistan participation dimension

Pakistan is represented as a national collaboration/participation context associated with selected Tiangong payload scenarios. This is distinct from station identity. The simulator does not claim to represent a real astronaut's live location, actual payload assignment, mission schedule or official operational activity. Check official sources for current mission status before publishing time-sensitive claims.

## Architecture and research

See `docs/ARCHITECTURE.md`, `docs/SAFETY_CASE.md` and `docs/RESEARCH_PLAN.md`.

## Background sources

- NASA — International Space Station: https://www.nasa.gov/international-space-station/
- NASA — ISS research: https://www.nasa.gov/international-space-station/space-station-research-and-technology/
- SUPARCO — Astronaut Programme: https://suparco.gov.pk/major-programmes/astronaut-program.html
- SUPARCO — Astronaut programme timeline: https://astronaut.suparco.gov.pk/timeline
- China Manned Space Agency: http://en.cmse.gov.cn/

These are background references, not live data integrations.

## License

MIT.

## Real-data study: spacecraft telemetry anomalies (in progress)

`telemetry_study/telemetry_study.py` uses the expert-labelled SMAP and MSL telemetry released with Hundman et al.
(KDD 2018). It asks how much the scoring rule decides a detector's result: a random control, a z-score and a
forecast-error detector are scored by point F1, point-adjusted F1 and event F1, with thresholds set from training
data or tuned on the test labels. Kaggle CPU notebooks: `notebooks/telemetry_smap_cpu.ipynb` and
`notebooks/telemetry_msl_cpu.ipynb`. Results will be added here.

