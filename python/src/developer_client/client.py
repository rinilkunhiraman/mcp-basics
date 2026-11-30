
import asyncio
import sys

import logging
import httpx2

from mcp import ClientSession
from developer_client.config import MCPClientConfig
from developer_client.connection import connect

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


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

    # Load and validate configuration
    config = MCPClientConfig.from_environment()

    logger.info(
        "Connecting to MCP server: %s",
        config.server_url,
    )

    # Establish the remote MCP connection
    async with connect(config) as session:

        logger.info("MCP session initialized successfully.")

        # Discover available tools
        tools_result = await session.list_tools()
        tools = tools_result.tools

        logger.info(
            "Discovered %d MCP tools.",
            len(tools),
        )

        if not tools:
            print("\nNo tools are available on this server.")
            return

        # Display available tools and their schemas
        print("\nDiscovered tools and their schemas:")

        for tool in tools:
            print(f"\nTool: {tool.name}")
            print(f"Description: {tool.description}")
            print(f"Input schema: {tool.input_schema}")

        # Dynamic interaction loop
        while True:

            # Select a tool
            selected_tool = select_tool(tools)

            # Collect arguments using the tool's input schema
            arguments = collect_arguments(selected_tool)

            # Execute the selected tool
            logger.info(
                "Executing MCP tool: %s",
                selected_tool.name,
            )

            await call_tool(
                session,
                selected_tool.name,
                arguments,
            )

            logger.info(
                "Tool execution completed: %s",
                selected_tool.name,
            )

            # Ask whether to continue
            continue_choice = (
                input(
                    "\nWould you like to execute another "
                    "tool? (y/n): "
                )
                .strip()
                .lower()
            )

            if continue_choice != "y":
                logger.info("Closing MCP client session.")
                break


# --------------------------------------------------
# 6. Application Entry Point
# --------------------------------------------------

async def main() -> None:
    """Application entry point."""

    try:
        await connect_to_server()

    except KeyboardInterrupt:
        logger.info("Client interrupted by user.")

    except httpx2.TimeoutException:
        logger.error("Connection to MCP server timed out.")

    except httpx2.HTTPStatusError as exc:
        logger.error(
            "HTTP error: %s",
            exc.response.status_code,
        )

    except httpx2.RequestError as exc:
        logger.error("Network connection failed: %s", exc)

    except Exception:
        logger.exception("Unexpected MCP client error.")
        raise


if __name__ == "__main__":
    asyncio.run(main())
