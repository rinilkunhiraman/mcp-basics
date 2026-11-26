import os

from developer_utility.server import mcp


def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio").lower()

    if transport == "stdio":
        mcp.run()
        return

    if transport == "streamable-http":
        host = os.getenv("MCP_HOST", "127.0.0.1")
        port = int(os.getenv("MCP_PORT", "8000"))
        path = os.getenv("MCP_PATH", "/mcp")

        mcp.run(
            transport="streamable-http",
            host=host,
            port=port,
            streamable_http_path=path,
        )
        return

    raise ValueError(
        f"Unsupported MCP_TRANSPORT: {transport}. "
        "Supported transports: stdio, streamable-http."
    )


if __name__ == "__main__":
    main()
