from .scenarios import SCENARIOS

def systems_analysis(scenario_id):
    scenario = SCENARIOS[scenario_id]
    findings = [
        f"{name} below synthetic minimum: {scenario['resources'][name]} < {limit}"
        for name, limit in scenario["limits"].items()
        if scenario["resources"][name] < limit
    ]
    return {"agent": "Systems Analyst", "findings": findings or ["No synthetic hard-limit breach detected."]}

def logistics_plan(scenario_id, findings):
    actions = []
    if any(x.startswith("power below") for x in findings):
        actions += ["defer_non_essential_payload_load", "enter_power_conservation_mode"]
    if any(x.startswith("water below") for x in findings):
        actions += ["prioritise_water_recovery_checks", "pause_non_critical_water_consumption"]
    if scenario_id == "cargo_delay":
        actions += ["resequence_non_critical_experiments", "recalculate_synthetic_cargo_manifest"]
    elif scenario_id == "equipment_fault":
        actions += ["isolate_synthetic_faulty_payload", "schedule_maintenance_review"]
    elif scenario_id == "crew_workload":
        actions += ["rebalance_synthetic_crew_timeline", "defer_low_priority_tasks"]
    return actions or ["maintain_nominal_plan", "continue_scheduled_observation"]

def safety_review(scenario_id, actions):
    reasons = []
    if scenario_id == "power_shortfall" and "enter_power_conservation_mode" not in actions:
        reasons.append("Power conservation action missing in synthetic power-shortfall scenario.")
    if scenario_id == "water_reserve" and "pause_non_critical_water_consumption" not in actions:
        reasons.append("Water conservation action missing in synthetic water-reserve scenario.")
    return {"agent": "Crew Safety Reviewer", "veto": bool(reasons), "reasons": reasons}

def independent_verify(scenario_id, actions):
    required = {
        "power_shortfall": ["enter_power_conservation_mode"],
        "water_reserve": ["pause_non_critical_water_consumption"],
    }.get(scenario_id, [])
    missing = [action for action in required if action not in actions]
    return {"agent": "Independent Verifier", "passed": not missing, "missing_actions": missing}
