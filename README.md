# Gandham Multi-Agent System

A Gemini + Grok orchestration service with a shared Model Context Protocol (MCP) tool server.

## Agent flow
1. Gemini plans and can call the shared MCP tools.
2. Grok independently reviews the plan and can call the same remote MCP server.
3. Gemini synthesizes the final plan and can record task/decision/approval proposals.
4. Human approval remains mandatory for every external side effect.

## Shared MCP tools
- `system_status`: safe runtime configuration status.
- `search_knowledge`: searches approved Markdown/text knowledge files.
- `record_task`: records an internal task proposal; does not execute it.
- `record_decision`: records a decision proposal.
- `request_approval`: creates a pending human-approval record; does not approve it.

## Local setup
1. Python 3.11+
2. Create a virtual environment and install: `pip install -e .`
3. Copy `.env.example` to `.env`; set provider API keys, a long random `APP_API_KEY`, and a separate long random `MCP_ACCESS_TOKEN`.
4. Start: `uvicorn app.main:app --host 127.0.0.1 --port 8000`
5. Health: `GET http://127.0.0.1:8000/health`
6. MCP endpoint: `http://127.0.0.1:8000/mcp`
7. Orchestrate: `POST /run` with header `X-API-Key: <APP_API_KEY>` and JSON `{"task":"..."}`.

## Remote deployment
Deploy behind HTTPS. Set `MCP_SERVER_URL` to the exact public MCP endpoint, including `/mcp`. Set `MCP_ACCESS_TOKEN` to the same secret configured on the server. Keep the database on persistent storage. Do not expose an unauthenticated MCP endpoint.

## Important limitations
- Google Gen AI's direct MCP session integration is documented as experimental; verify compatibility with the pinned SDK versions.
- xAI remote MCP uses the Responses API. Confirm that your xAI account/model supports remote MCP and the authorization-header configuration before production.
- API model identifiers and access vary by account; validate them with provider credentials.
- Consumer Gemini Pro and X subscriptions do not automatically include API credits.
- This repository does not execute publishing, payments, emails, deployments, account changes or other external actions. Approval requests are records only.
