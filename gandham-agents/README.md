# Gandham Agents

A multi-agent orchestration scaffold for the Gandham Group ecosystem. Gemini plans and synthesizes; Grok independently reviews; shared MCP tools provide controlled access to project knowledge and records.

## Safety model
- No public publishing, spending, external submissions, or production changes without explicit human approval.
- Model agents cannot approve their own requests.
- All task and decision records are stored locally in SQLite.

## Status
Starter scaffold. Configure provider API credentials and validate provider model/API compatibility before deployment. See `.env.example` and the application modules.
