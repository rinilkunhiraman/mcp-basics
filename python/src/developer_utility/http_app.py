
from starlette.types import ASGIApp

from developer_utility.auth import BearerTokenMiddleware
from developer_utility.server import mcp


def create_authenticated_http_app(
    *,
    token: str,
    host: str = "127.0.0.1",
    path: str = "/mcp",
) -> ASGIApp:
    """Create the MCP HTTP app protected by Bearer token authentication."""
    if not token:
        raise RuntimeError(
            "MCP_BEARER_TOKEN must be configured for HTTP transport."
        )

    app = mcp.streamable_http_app(
        streamable_http_path=path,
        host=host,
    )

    return BearerTokenMiddleware(
        app=app,
        expected_token=token,
        protected_path=path,
    )
