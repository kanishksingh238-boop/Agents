from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from .config import settings
from .store import init_db, add_record, get_records
from .orchestrator import run_workflow

app = FastAPI(title="Gandham Multi-Agent Orchestrator", version="0.1.0")

@app.on_event("startup")
def startup():
    init_db()

def authorize(x_api_key: str | None):
    if not settings.app_api_key or settings.app_api_key == "change-this-before-exposing":
        raise HTTPException(503, "Set a strong APP_API_KEY before using protected endpoints")
    if x_api_key != settings.app_api_key:
        raise HTTPException(401, "Invalid API key")

class TaskRequest(BaseModel):
    task: str

class RecordRequest(BaseModel):
    kind: str
    content: str

@app.get("/health")
def health():
    return {"status":"ok", "service":"gandham-agents"}

@app.post("/run")
def run(req: TaskRequest, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    if not req.task.strip():
        raise HTTPException(400, "Task is required")
    try:
        return run_workflow(req.task)
    except Exception as exc:
        raise HTTPException(502, str(exc))

@app.post("/records")
def record(req: RecordRequest, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    record_id = add_record(req.kind, req.content)
    return {"id": record_id, "status":"recorded"}

@app.get("/records")
def records(x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    return get_records()
