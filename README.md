# Gandham Multi-Agent System

A controlled Gemini + Grok agent workspace exposed through an MCP server.

## Architecture
1. Gemini creates the first plan.
2. Grok independently reviews and challenges it.
3. Gemini produces the final synthesis.
4. Shared tools expose project knowledge and an approval queue.
5. External actions remain disabled until a human approves them and an integration is explicitly added.

## Quick start
- Python 3.11+
- Copy .env.example to .env and add provider API keys.
- Install: `pip install -e .`
- Run: `uvicorn app.main:app --reload`
- Health: `GET /health`
- Orchestrate: `POST /run` with `{"task":"..."}`

This is an integration scaffold, not a production deployment. Verify current model IDs and provider SDK/API compatibility before live use. Gemini consumer subscriptions do not include API usage by default; API access and billing are separate.

## Safety
No publishing, payments, account changes, emails, deployments, or other external writes are implemented. Approval records are requests only; models cannot approve themselves. Protect the API with authentication and HTTPS before exposing it publicly.
