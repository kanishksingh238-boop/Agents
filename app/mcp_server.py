"""Shared MCP tool server for both model agents."""
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from .config import settings
from .store import add_record, get_records

mcp = FastMCP("Gandham Shared Tools", stateless_http=True, json_response=True, streamable_http_path="/")

@mcp.tool()
def system_status() -> dict:
    """Return safe runtime configuration status; never expose secrets."""
    return {
        "service": "gandham-agents",
        "gemini_configured": bool(settings.gemini_api_key),
        "grok_configured": bool(settings.grok_api_key),
        "knowledge_directory_exists": Path(settings.knowledge_dir).exists(),
        "approval_required_for_external_actions": True,
    }

@mcp.tool()
def search_knowledge(query: str, max_results: int = 5) -> list[dict]:
    """Search approved Markdown/text files in the Gandham knowledge directory."""
    root = Path(settings.knowledge_dir)
    if not root.exists() or not query.strip():
        return []
    terms = [term.lower() for term in query.split() if len(term) > 1]
    matches = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        score = sum(content.lower().count(term) for term in terms)
        if score:
            matches.append({"file": str(path.relative_to(root)), "score": score,
                            "excerpt": content[:2500]})
    return sorted(matches, key=lambda item: item["score"], reverse=True)[:max(1, min(max_results, 10))]

@mcp.tool()
def record_task(task: str, owner: str = "unassigned", priority: str = "P1") -> dict:
    """Record a proposed internal task. This does not execute the task."""
    record_id = add_record("task", f"Task: {task}\nOwner: {owner}\nPriority: {priority}", "open")
    return {"id": record_id, "status": "recorded", "execution": "not_started"}

@mcp.tool()
def record_decision(decision: str, rationale: str, source: str = "agent proposal") -> dict:
    """Record a decision proposal with its rationale; not a public or legal approval."""
    record_id = add_record("decision_proposal",
                           f"Decision: {decision}\nRationale: {rationale}\nSource: {source}",
                           "proposed")
    return {"id": record_id, "status": "proposed"}

@mcp.tool()
def request_approval(action: str, details: str, impact: str = "unspecified") -> dict:
    """Create a pending human-approval request. Agents cannot approve requests."""
    record_id = add_record("approval_request",
                           f"Action: {action}\nDetails: {details}\nImpact: {impact}",
                           "pending_human_approval")
    return {"id": record_id, "status": "pending_human_approval",
            "message": "No external action was performed."}
