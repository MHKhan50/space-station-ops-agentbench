from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from .models import RunRequest
from .engine import run_mission
from .scenarios import SCENARIOS, STATIONS

app = FastAPI(title="ORBITALOPS Mission Operations", version="0.1.0",
              description="Synthetic local-first multi-agent mission operations simulator.")
WEB_FILE = Path(__file__).resolve().parents[2] / "web" / "index.html"

@app.get("/")
def dashboard():
    return FileResponse(WEB_FILE)

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "synthetic_simulation_only", "version": "0.1.0"}

@app.get("/api/stations")
def stations():
    return [{"id": key, **value} for key, value in STATIONS.items()]

@app.get("/api/scenarios")
def scenarios():
    return [{"id": key, **value} for key, value in SCENARIOS.items()]

@app.post("/api/run")
def run(request: RunRequest):
    try:
        return run_mission(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
