
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from developer_client.config import MCPClientConfig


@asynccontextmanager
async def connect(
    config: MCPClientConfig,
) -> AsyncIterator[ClientSession]:
    """Establish an authenticated remote MCP session."""

    headers = {
        "Authorization": f"Bearer {config.bearer_token}"
    }

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=30.0,
    ) as http_client:

        async with streamable_http_client(
            config.server_url,
            http_client=http_client,
        ) as (read_stream, write_stream):

            async with ClientSession(
                read_stream,
                write_stream,
            ) as session:

                await session.initialize()

                yield session
