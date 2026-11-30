
import os

import httpx2
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import TextContent

pytestmark = pytest.mark.integration

SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:9000/api/mcp",
)


def get_text_content(content: list) -> str:
    assert len(content) > 0
    assert isinstance(content[0], TextContent)
    return content[0].text


def get_http_client() -> httpx2.AsyncClient:
    token = os.environ["MCP_BEARER_TOKEN"]

    return httpx2.AsyncClient(
        headers={"Authorization": f"Bearer {token}"},
        timeout=120.0,
    )


@pytest.mark.anyio
async def test_http_initialization_and_tool_discovery():
    async with get_http_client() as http_client:
        async with (
            streamable_http_client(
                SERVER_URL, http_client=http_client
            ) as (read_stream, write_stream),
            ClientSession(read_stream, write_stream) as session,
        ):
            result = await session.initialize()

            assert result.server_info.name == "Developer Utility Server"

            tools = await session.list_tools()
            tool_names = {tool.name for tool in tools.tools}

            assert tool_names == {
                "add", "subtract", "multiply", "divide", "word_count"
            }


@pytest.mark.anyio
async def test_http_add_tool():
    async with get_http_client() as http_client:
        async with (
            streamable_http_client(
                SERVER_URL, http_client=http_client
            ) as (read_stream, write_stream),
            ClientSession(read_stream, write_stream) as session,
        ):
            await session.initialize()

            result = await session.call_tool(
                "add", arguments={"a": 125, "b": 375}
            )

            assert result.is_error is False
            assert get_text_content(result.content) == "500"


@pytest.mark.anyio
async def test_http_divide_by_zero():
    async with get_http_client() as http_client:
        async with (
            streamable_http_client(
                SERVER_URL, http_client=http_client
            ) as (read_stream, write_stream),
            ClientSession(read_stream, write_stream) as session,
        ):
            await session.initialize()

            result = await session.call_tool(
                "divide", arguments={"a": 100, "b": 0}
            )

            assert result.is_error is True
            assert get_text_content(result.content) == (
                "Error executing tool divide"
            )


@pytest.mark.anyio
async def test_http_server_remains_usable_after_tool_error():
    async with get_http_client() as http_client:
        async with (
            streamable_http_client(
                SERVER_URL, http_client=http_client
            ) as (read_stream, write_stream),
            ClientSession(read_stream, write_stream) as session,
        ):
            await session.initialize()

            failed_result = await session.call_tool(
                "divide", arguments={"a": 100, "b": 0}
            )

            assert failed_result.is_error is True
            assert get_text_content(failed_result.content) == (
                "Error executing tool divide"
            )

            successful_result = await session.call_tool(
                "add", arguments={"a": 10, "b": 20}
            )

            assert successful_result.is_error is False
            assert get_text_content(successful_result.content) == "30"
