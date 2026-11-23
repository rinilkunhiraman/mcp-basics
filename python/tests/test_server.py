
import pytest
from mcp.server.mcpserver.exceptions import UnexpectedToolError

from developer_utility.server import mcp


@pytest.mark.anyio
async def test_tool_discovery():
    registered_tools = await mcp.list_tools()

    tool_names = {tool.name for tool in registered_tools}

    assert tool_names == {
        "add",
        "subtract",
        "multiply",
        "divide",
        "word_count",
    }


@pytest.mark.anyio
async def test_divide_input_schema():
    registered_tools = await mcp.list_tools()

    divide_tool = next(
        tool for tool in registered_tools
        if tool.name == "divide"
    )

    properties = divide_tool.input_schema["properties"]

    assert properties["a"]["type"] == "number"
    assert properties["b"]["type"] == "number"


@pytest.mark.anyio
async def test_add_tool_call():
    result = await mcp.call_tool("add", {"a": 10, "b": 20})

    assert result.is_error is False
    assert result.structured_content == {"result": 30}


@pytest.mark.anyio
async def test_divide_tool_call_with_decimals():
    result = await mcp.call_tool("divide", {"a": 10.0, "b": 4.0})

    assert result.is_error is False
    assert result.structured_content == {"result": 2.5}


@pytest.mark.anyio
async def test_divide_by_zero_raises_tool_error():
    with pytest.raises(UnexpectedToolError):
        await mcp.call_tool("divide", {"a": 10.0, "b": 0.0})

