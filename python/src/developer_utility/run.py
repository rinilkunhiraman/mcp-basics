
import os

import uvicorn

from developer_utility.auth import BearerTokenMiddleware
from developer_utility.server import mcp


def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio").lower()

    if transport == "stdio":
        mcp.run()
        return

    if transport == "streamable-http":
        host = os.getenv("MCP_HOST", "127.0.0.1")
        port = int(os.getenv("PORT", os.getenv("MCP_PORT", "8000")))
        path = os.getenv("MCP_PATH", "/mcp")

        token = os.getenv("MCP_BEARER_TOKEN")
        if not token:
            raise RuntimeError(
                "MCP_BEARER_TOKEN must be configured for HTTP transport."
            )

        app = mcp.streamable_http_app(
            streamable_http_path=path,
            host=host,
        )

        app = BearerTokenMiddleware(
            app=app,
            expected_token=token,
            protected_path=path,
        )

        uvicorn.run(app, host=host, port=port)
        return

    raise ValueError(
        f"Unsupported MCP_TRANSPORT: {transport}. "
        "Supported transports: stdio, streamable-http."
    )


if __name__ == "__main__":
    main()
