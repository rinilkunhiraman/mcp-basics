
import asyncio
import os
import sys

import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


# --------------------------------------------------
# 1. Remote MCP Server Configuration
# --------------------------------------------------

SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "https://developer-utility-mcp.onrender.com/api/mcp",
)

BEARER_TOKEN = os.getenv("MCP_BEARER_TOKEN")


def validate_config() -> None:
    """Validate the remote MCP client configuration."""

    if not BEARER_TOKEN:
        raise RuntimeError(
            "MCP_BEARER_TOKEN is missing. "
            "Configure it in your environment."
        )


# --------------------------------------------------
# 2. Dynamic Tool Selection
# --------------------------------------------------

def select_tool(tools):
    """Allow the user to select a tool dynamically."""

    print("\nAvailable tools:")

    for index, tool in enumerate(tools, start=1):
        print(f"{index}. {tool.name} — {tool.description}")

    while True:
        choice = input("\nSelect a tool by number: ").strip()

        try:
            selected_index = int(choice) - 1

            if 0 <= selected_index < len(tools):
                return tools[selected_index]

            print("Invalid selection. Choose a listed tool.")

        except ValueError:
            print("Please enter a valid number.")


# --------------------------------------------------
# 3. Schema-Driven Argument Collection
# --------------------------------------------------

def collect_arguments(tool) -> dict:
    """Collect tool arguments dynamically using its input schema."""

    arguments = {}

    properties = tool.input_schema.get("properties", {})
    required = tool.input_schema.get("required", [])

    print(f"\nEnter arguments for '{tool.name}':")

    for name, schema in properties.items():
        field_type = schema.get("type")
        is_required = name in required

        while True:
            value = input(f"{name} ({field_type}): ").strip()

            if not value:
                if is_required:
                    print(f"{name} is required.")
                    continue

                break

            try:
                if field_type == "integer":
                    arguments[name] = int(value)

                elif field_type == "number":
                    arguments[name] = float(value)

                elif field_type == "string":
                    arguments[name] = value

                else:
                    raise NotImplementedError(
                        f"Unsupported input type: {field_type}"
                    )

                break

            except ValueError:
                print(f"Please enter a valid {field_type}.")


    return arguments


# --------------------------------------------------
# 4. MCP Tool Execution
# --------------------------------------------------

async def call_tool(
    session: ClientSession,
    name: str,
    arguments: dict,
) -> None:
    """Call an MCP tool and handle its result."""

    result = await session.call_tool(
        name,
        arguments=arguments,
    )

    if result.is_error:
        print(f"\nTool '{name}' failed:")

        for content in result.content:
            if content.type == "text":
                print(f"Error: {content.text}")

        return

    print(f"\nTool '{name}' executed successfully.")

    if result.structured_content is not None:
        print("Result:", result.structured_content)
    else:
        for content in result.content:
            if content.type == "text":
                print("Result:", content.text)


# --------------------------------------------------
# 5. Remote MCP Connection
# --------------------------------------------------

async def connect_to_server() -> None:
    """Connect to the remote MCP server and interact with its tools."""

    validate_config()

    headers = {
        "Authorization": f"Bearer {BEARER_TOKEN}"
    }

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=30.0,
    ) as http_client:

        async with streamable_http_client(
            SERVER_URL,
            http_client=http_client,
        ) as (read_stream, write_stream):

            print(f"Connected to remote MCP endpoint: {SERVER_URL}")

            async with ClientSession(
                read_stream,
                write_stream,
            ) as session:

                # Initialize MCP session
                initialization = await session.initialize()

                print("MCP session initialized.")
                print(
                    "Server:",
                    initialization.server_info.name,
                )

                # Discover available tools
                tools_result = await session.list_tools()
                tools = tools_result.tools

                print("\nDiscovered tools and their schemas:")

                for tool in tools:
                    print(f"\nTool: {tool.name}")
                    print(f"Description: {tool.description}")
                    print(f"Input schema: {tool.input_schema}")

                if not tools:
                    print("\nNo tools are available on this server.")
                    return

                # Dynamic interaction loop
                while True:
                    selected_tool = select_tool(tools)

                    arguments = collect_arguments(selected_tool)

                    await call_tool(
                        session,
                        selected_tool.name,
                        arguments,
                    )

                    continue_choice = (
                        input(
                            "\nWould you like to execute another "
                            "tool? (y/n): "
                        )
                        .strip()
                        .lower()
                    )

                    if continue_choice != "y":
                        print("\nClosing MCP client session.")
                        break


# --------------------------------------------------
# 6. Application Entry Point
# --------------------------------------------------

async def main() -> None:
    """Application entry point."""

    try:
        await connect_to_server()
    except KeyboardInterrupt:
        print("\nClient interrupted.")
    except Exception as exc:
        print(f"\nMCP client error: {exc}", file=sys.stderr)
        raise


if __name__ == "__main__":
    asyncio.run(main())
