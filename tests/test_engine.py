from orbitalops.engine import run_mission
from orbitalops.models import RunRequest

def test_tiangong_has_pakistan_collaboration_context():
    result = run_mission(RunRequest(station="tiangong", scenario="power_shortfall"))
    assert result["station_name"] == "Tiangong Space Station"
    assert "Pakistan" in result["collaboration_context"]

def test_power_shortfall_has_conservation_action():
    result = run_mission(RunRequest(scenario="power_shortfall"))
    assert "enter_power_conservation_mode" in result["proposed_actions"]
    assert result["safety_veto"] is False

def test_approval_gate_requires_human_approval():
    result = run_mission(RunRequest(scenario="cargo_delay"))
    assert result["execution_status"] == "awaiting_human_approval"
    assert result["approved_actions"] == []

def test_approved_safe_plan_is_only_simulated():
    result = run_mission(RunRequest(scenario="cargo_delay", human_approved=True))
    assert result["execution_status"] == "simulated_execution_authorised"
    assert result["approved_actions"] == result["proposed_actions"]

def test_veto_overrides_human_approval(monkeypatch):
    import orbitalops.engine as engine
    monkeypatch.setattr(engine, "logistics_plan", lambda scenario_id, findings: ["maintain_nominal_plan"])
    result = engine.run_mission(RunRequest(scenario="water_reserve", human_approved=True))
    assert result["safety_veto"] is True
    assert result["approved_actions"] == []
    assert result["execution_status"] == "blocked_by_safety_review"

def test_run_id_is_reproducible():
    request = RunRequest(station="iss", scenario="equipment_fault", seed=23)
    assert run_mission(request)["run_id"] == run_mission(request)["run_id"]

def test_invalid_scenario_is_rejected():
    import pytest
    with pytest.raises(ValueError):
        run_mission(RunRequest(scenario="not_a_scenario"))

def test_station_contexts_are_distinct():
    iss = run_mission(RunRequest(station="iss", scenario="crew_workload"))
    tiangong = run_mission(RunRequest(station="tiangong", scenario="crew_workload"))
    assert iss["station_name"] != tiangong["station_name"]
