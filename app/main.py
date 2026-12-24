from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from .config import settings
from .store import init_db, add_record, get_records
from .orchestrator import run_workflow
from .mcp_server import mcp
from .mcp_auth import MCPBearerGuard

mcp_app = mcp.streamable_http_app()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    async with mcp.session_manager.run():
        yield

app = FastAPI(title="Gandham Multi-Agent Orchestrator", version="0.2.0", lifespan=lifespan)
app.add_middleware(MCPBearerGuard)
app.mount("/mcp", mcp_app)

def authorize(x_api_key: str | None):
    if not settings.app_api_key or x_api_key != settings.app_api_key:
        raise HTTPException(401, "Invalid or missing API key")

class TaskRequest(BaseModel):
    task: str

class RecordRequest(BaseModel):
    kind: str
    content: str

@app.get("/health")
def health():
    return {"status":"ok", "service":"gandham-agents", "mcp_path":"/mcp"}

@app.get("/status")
def status(x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    return {
        "gemini_configured": bool(settings.gemini_api_key),
        "grok_configured": bool(settings.grok_api_key),
        "mcp_token_configured": bool(settings.mcp_access_token),
        "mcp_server_url_configured": bool(settings.mcp_server_url),
    }

@app.post("/run")
async def run(req: TaskRequest, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    if not req.task.strip():
        raise HTTPException(400, "Task is required")
    try:
        return await run_workflow(req.task)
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
