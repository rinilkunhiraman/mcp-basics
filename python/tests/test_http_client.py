import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main() -> None:
    server_url = "http://127.0.0.1:9000/api/mcp"

    async with (
        streamable_http_client(server_url) as (
            read_stream,
            write_stream,
        ),
        ClientSession(read_stream, write_stream) as session,
    ):
        await session.initialize()

        tests = [
            ("add", {"a": 125, "b": 375}),
            ("divide", {"a": 100, "b": 0}),
        ]

        for tool_name, arguments in tests:
            result = await session.call_tool(
                tool_name,
                arguments=arguments,
            )

            print(f"\nTool: {tool_name}")
            print(f"Error: {result.is_error}")
            print(f"Result: {result.content}")


if __name__ == "__main__":
    asyncio.run(main())
