
import os

import uvicorn

from developer_utility.http_app import create_authenticated_http_app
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
        token = os.getenv("MCP_BEARER_TOKEN", "")

        app = create_authenticated_http_app(
            token=token,
            host=host,
            path=path,
        )

        uvicorn.run(app, host=host, port=port)
        return

    raise ValueError(
        f"Unsupported MCP_TRANSPORT: {transport}. "
        "Supported transports: stdio, streamable-http."
    )


if __name__ == "__main__":
    main()
