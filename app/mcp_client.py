"""Authenticated MCP client connection shared by Gemini and orchestration."""
from contextlib import asynccontextmanager
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from .config import settings

@asynccontextmanager
async def shared_mcp_session():
    if not settings.mcp_server_url:
        raise RuntimeError("MCP_SERVER_URL is not configured")
    headers = {"Authorization": f"Bearer {settings.mcp_access_token}"} if settings.mcp_access_token else {}
    async with streamablehttp_client(settings.mcp_server_url, headers=headers) as streams:
        read_stream, write_stream = streams[0], streams[1]
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            yield session

async def list_shared_tools():
    async with shared_mcp_session() as session:
        result = await session.list_tools()
        return [{"name": tool.name, "description": tool.description} for tool in result.tools]
