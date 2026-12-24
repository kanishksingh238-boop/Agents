"""Small bearer-token guard for the mounted MCP endpoint."""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from .config import settings

class MCPBearerGuard(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if request.url.path.startswith("/mcp"):
            expected = settings.mcp_access_token
            supplied = request.headers.get("authorization", "")
            if not expected or supplied != f"Bearer {expected}":
                return JSONResponse({"error": "Unauthorized MCP client"}, status_code=401)
        return await call_next(request)
