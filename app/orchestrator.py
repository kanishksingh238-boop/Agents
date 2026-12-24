from google import genai
from google.genai import types
from openai import OpenAI
from .config import settings
from .mcp_client import shared_mcp_session
from .store import add_record

async def _gemini_with_mcp(prompt: str) -> str:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    client = genai.Client(api_key=settings.gemini_api_key)
    async with shared_mcp_session() as session:
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2, tools=[session]),
        )
    return response.text or ""

def _grok_with_mcp(prompt: str) -> str:
    if not settings.grok_api_key:
        raise RuntimeError("GROK_API_KEY is not configured")
    if not settings.mcp_server_url or not settings.mcp_access_token:
        raise RuntimeError("MCP_SERVER_URL and MCP_ACCESS_TOKEN are required for Grok remote MCP")
    client = OpenAI(api_key=settings.grok_api_key, base_url="https://api.x.ai/v1")
    response = client.responses.create(
        model=settings.grok_model,
        input=prompt,
        tools=[{
            "type": "mcp",
            "server_label": "gandham_shared",
            "server_url": settings.mcp_server_url,
            "headers": {"Authorization": f"Bearer {settings.mcp_access_token}"},
            "require_approval": "never"
        }],
    )
    return response.output_text or str(response.output)

async def run_workflow(task: str):
    plan = await _gemini_with_mcp(
        "You are Gandham's planning agent. Use shared MCP tools to retrieve relevant "
        "approved knowledge and current system status. Produce an execution plan. "
        "Separate verified facts, assumptions, risks, dependencies and actions needing "
        "human approval. Do not execute external actions.\nTASK: " + task
    )
    critique = _grok_with_mcp(
        "Independently audit this Gandham plan. Use shared MCP tools when useful. "
        "Find omissions, unsupported claims, risks, dependencies and simpler alternatives. "
        "Do not execute external actions.\n\n" + plan
    )
    final = await _gemini_with_mcp(
        "Revise this plan using Grok's independent critique. Use shared MCP tools to "
        "record important proposed tasks or approval requests where appropriate. "
        "Do not treat a proposal as approval. Never perform external actions. "
        "\nTASK: " + task + "\nPLAN:\n" + plan + "\nGROK REVIEW:\n" + critique
    )
    add_record("workflow", f"TASK: {task}\nPLAN: {plan}\nGROK REVIEW: {critique}\nFINAL: {final}")
    return {"plan": plan, "review": critique, "final": final}
