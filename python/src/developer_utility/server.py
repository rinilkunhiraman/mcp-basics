from mcp.server import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse

from developer_utility import tools

# Create the MCP Server
mcp = MCPServer("Developer Utility Server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers and return their sum"""
    return tools.add(a, b)


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two integers and return their difference"""
    return tools.subtract(a, b)


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two integers and return their product"""
    return tools.multiply(a, b)


@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divide the first number by the second and return the quotient."""
    return tools.divide(a, b)


@mcp.tool()
def word_count(text: str) -> int:
    """Count the number of words in a text string."""
    return tools.word_count(text)

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    """Return the health status of the MCP server."""
    return JSONResponse({"status": "healthy"})
