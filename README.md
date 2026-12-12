# Spacecraft Telemetry Anomaly Evaluation, with the OrbitalOps operations prototype

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25132094.svg)](https://doi.org/10.5281/zenodo.25132094)

Version `0.1.0`: real-data study on SMAP and MSL telemetry, plus a synthetic operations prototype.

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
cd spacecraft-telemetry-anomaly-evaluation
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

## Real-data study: spacecraft telemetry anomalies

`telemetry_study/telemetry_study.py` uses the expert-labelled telemetry released with Hundman et al. (KDD 2018):
55 SMAP channels with 69 anomalies and 27 MSL (Curiosity rover) channels with 36
(data from the Kaggle copy `nasa-anomaly-detection-dataset-smap-msl`, not redistributed here). The question: how
much does the scoring rule, rather than the detector, decide the result?

Each channel's detector is fitted on its training series only. Detectors: a **random control** (uniform random
scores, no information), a **z-score** of the value, and a **forecast error** (ridge regression on the last 30
values, smoothed absolute error). Thresholds: the 99.5th percentile of training scores (usable in practice), or the
one setting that maximises point-adjusted F1 on the test labels (common in papers, not usable in practice). Scoring
rules: **point F1** (every time step), **point-adjusted F1** (if any step of an anomaly is flagged, the whole
anomaly counts as found), and **event F1** (an anomaly is found if any alarm touches it; each alarm run that touches
no anomaly is a false alarm).

| Spacecraft | Detector | Threshold | Point F1 | Point-adjusted F1 | Event F1 | Anomalies found | False alarm runs |
|---|---|---|---|---|---|---|---|
| SMAP | random control | from training data | 0.01 | **0.95** | 0.03 | 40/69 | 2182 |
| SMAP | z-score | from training data | 0.38 | **0.58** | 0.09 | 41/69 | 853 |
| SMAP | forecast error | from training data | 0.34 | **0.50** | 0.28 | 57/69 | 279 |
| SMAP | random control | tuned on test labels | 0.02 | **0.95** | 0.03 | 50/69 | 3486 |
| SMAP | z-score | tuned on test labels | 0.13 | **0.85** | 0.05 | 50/69 | 1908 |
| SMAP | forecast error | tuned on test labels | 0.11 | **0.89** | 0.19 | 57/69 | 476 |
| MSL | random control | from training data | 0.01 | **0.84** | 0.08 | 15/36 | 348 |
| MSL | z-score | from training data | 0.16 | **0.31** | 0.27 | 23/36 | 111 |
| MSL | forecast error | from training data | 0.17 | **0.41** | 0.26 | 29/36 | 162 |
| MSL | random control | tuned on test labels | 0.03 | **0.92** | 0.05 | 30/36 | 1137 |
| MSL | z-score | tuned on test labels | 0.25 | **0.73** | 0.11 | 31/36 | 515 |
| MSL | forecast error | tuned on test labels | 0.12 | **0.88** | 0.32 | 25/36 | 93 |

![SMAP](telemetry_study/results/telemetry_smap.png)
![MSL](telemetry_study/results/telemetry_msl.png)

Findings:

1. **Point adjustment ranks a detector with no information first.** With thresholds from training data, random
   scores reach point-adjusted F1 of 0.95 on SMAP and 0.84 on MSL, above both real detectors
   (SMAP: z-score 0.58, forecast 0.50; MSL: 0.31 and 0.41). Anomalies are long (13% and 11% of test
   steps), so a few scattered random alarms land inside most of them, and point adjustment then credits every step.
2. **Event F1 orders the detectors sensibly.** Random scores fall to 0.03 (SMAP) and 0.08 (MSL) because they raise
   2182 and 348 false alarm runs. The forecast detector finds 57 of 69 SMAP anomalies with 279 false runs (event F1
   0.28) and 29 of 36 MSL anomalies with 162 (event F1 0.26).
3. **Tuning the threshold on test labels inflates point-adjusted F1 further and hurts event F1.** The tuned setting
   raises point-adjusted F1 to 0.73-0.95 for every detector, mostly by alarming more often; on SMAP the forecast detector's
   event F1 drops from 0.28 to 0.19 and its false runs rise from 279 to 476.
4. **Results tables that report only point-adjusted F1 on these datasets cannot separate real detectors from
   chance.** Reporting event-level recall together with false alarm counts, and a random control, avoids this.

Limits: univariate detectors on the telemetry value only (command columns unused); one random seed for the control;
one row of the label file (SMAP channel P-2) appears twice and is kept as published. The random-control result
matches earlier critiques of point adjustment (Kim et al., AAAI 2022); this study reproduces it on simple, fully
open detectors with both threshold settings.

Kaggle CPU notebooks: `notebooks/telemetry_smap_cpu.ipynb`, `notebooks/telemetry_msl_cpu.ipynb`.
