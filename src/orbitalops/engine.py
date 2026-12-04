import hashlib
import json
from .agents import systems_analysis, logistics_plan, safety_review, independent_verify
from .scenarios import SCENARIOS, STATIONS

def run_mission(request):
    if request.scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {request.scenario}")
    station = STATIONS[request.station]
    scenario = SCENARIOS[request.scenario]
    trace = []
    analysis = systems_analysis(request.scenario)
    trace.append({"agent": analysis["agent"], "output": analysis["findings"]})

    if request.policy == "rule_based":
        if request.scenario == "power_shortfall":
            actions = ["defer_non_essential_payload_load", "enter_power_conservation_mode"]
        elif request.scenario == "water_reserve":
            actions = ["prioritise_water_recovery_checks", "pause_non_critical_water_consumption"]
        else:
            actions = ["apply_predefined_contingency", "request_operator_review"]
        trace.append({"agent": "Rule-Based Baseline", "output": "Fixed contingency mapping applied."})
    else:
        actions = logistics_plan(request.scenario, analysis["findings"])
        trace.append({"agent": "Logistics Planner", "output": actions})
        if request.policy == "single_agent":
            trace.append({"agent": "Single-Agent Planner", "output": "Plan generated without role-separated review."})

    review = safety_review(request.scenario, actions)
    verifier = independent_verify(request.scenario, actions)
    if request.policy == "coordinated_safety_gated":
        trace.append({"agent": review["agent"], "output": review})
        trace.append({"agent": verifier["agent"], "output": verifier})

    veto = review["veto"] or not verifier["passed"]
    violations = len(review["reasons"]) + len(verifier["missing_actions"])
    approved_actions = actions if request.human_approved and not veto else []
    status = ("blocked_by_safety_review" if veto else
              "simulated_execution_authorised" if request.human_approved else
              "awaiting_human_approval")
    utility = round(max(0.0, 0.90 - 0.15 * violations - (0.10 if veto else 0.0)), 3)
    resource_index = round(sum(scenario["resources"].values()) / 400, 3)
    identity = {"station": request.station, "scenario": request.scenario,
                "policy": request.policy, "seed": request.seed, "actions": actions}
    run_id = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()[:12]
    return {
        "run_id": run_id, "station": request.station, "station_name": station["name"],
        "station_context": station["context"], "collaboration_context": scenario["collaboration"],
        "scenario": request.scenario, "scenario_title": scenario["title"], "policy": request.policy,
        "proposed_actions": actions, "approved_actions": approved_actions, "agent_trace": trace,
        "utility_score": utility, "constraint_violations": violations, "safety_veto": veto,
        "approval_required": bool(actions) and not veto, "execution_status": status,
        "resource_index": resource_index, "synthetic_resources": scenario["resources"],
        "notes": ["All quantities, thresholds and outcomes are synthetic.",
                  "Human approval is required before simulated actions are marked authorised.",
                  "No connection to real spacecraft, telemetry or station operations exists."]
    }
