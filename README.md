# MCP Basics

A hands-on project exploring the **Model Context Protocol (MCP)** through Python, JSON-RPC fundamentals, server and client development, authentication, Docker, and remote deployment.

This repository documents the journey from understanding MCP fundamentals to building and deploying a working remote MCP server and client.

## Project Overview

The project contains a Python-based MCP server that exposes developer utility tools and supports two communication transports:

- **STDIO** — for local MCP integrations.
- **Streamable HTTP** — for remote MCP communication over HTTP.

The server is deployed on Render and protected using Bearer token authentication.

A Python MCP client demonstrates remote server connectivity, dynamic tool discovery, schema-driven argument collection, tool execution, and MCP session lifecycle management.

The repository also includes a small JSON-RPC implementation developed as a learning exercise to understand the fundamentals behind MCP communication. It is not a replacement for the official MCP protocol implementation.

## Architecture

```text
                  MCP Client
                      |
          +-----------+-----------+
          |                       |
        STDIO              Streamable HTTP
          |                       |
          v                       v
      Local MCP              Authenticated
        Server                HTTP Entry Point
                                  |
                              Bearer Auth
                                  |
                                  v
                            Render Hosting
                                  |
                     +------------+------------+
                     |            |            |
                    add        subtract     multiply
                     |            |            |
                   divide      word_count
```

The HTTP server is started through the project's authenticated application entry point. The raw MCP server object can also create an HTTP application, but that does not automatically apply the project's Bearer authentication middleware.

## Features

- Python MCP server using the official MCP Python SDK.
- JSON-RPC fundamentals and message validation exercises.
- STDIO transport for local communication.
- Streamable HTTP transport for remote communication.
- Bearer token authentication for the HTTP endpoint.
- Public health-check endpoint.
- Docker containerization.
- Cloud deployment using Render.
- Python remote MCP client.
- Dynamic MCP tool discovery.
- Schema-driven argument collection.
- MCP session lifecycle management.
- HTTPS validation for remote client connections.
- Basic application logging and error handling.
- Automated unit and HTTP integration tests.

## Available Tools

| Tool | Description |
|---|---|
| `add` | Adds two integers |
| `subtract` | Subtracts the second integer from the first |
| `multiply` | Multiplies two integers |
| `divide` | Divides two numbers |
| `word_count` | Counts words in a text string |

## Technology Stack

- Python 3.13
- MCP Python SDK
- JSON-RPC
- httpx2
- Uvicorn
- Starlette
- Docker
- Render
- pytest
- uv

## Repository Structure

```text
mcp-basics/
├── docs/
├── exercises/
├── experiments/
├── notes/
├── docker/
│   └── .env.example
├── python/
│   ├── src/
│   │   ├── mcp_jsonrpc/
│   │   ├── developer_utility/
│   │   │   ├── auth.py
│   │   │   ├── http_app.py
│   │   │   ├── run.py
│   │   │   ├── server.py
│   │   │   └── tools.py
│   │   └── developer_client/
│   │       ├── config.py
│   │       ├── connection.py
│   │       └── client.py
│   ├── tests/
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── uv.lock
└── README.md
```

Local environment files, virtual environments, and generated cache files are excluded from version control.

## Getting Started

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- Docker (optional, for containerized execution)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/rinilkunhiraman/mcp-basics.git

cd mcp-basics/python
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Run the MCP server locally using STDIO

```bash
uv run mcp run src/developer_utility/server.py:mcp --transport stdio
```

This starts the MCP server using STDIO transport.

STDIO is intended for local MCP integrations where an MCP host launches and communicates with the server process.

### 4. Run the MCP server using Streamable HTTP

Create a local environment file using the supplied example:

```bash
cp ../docker/.env.example ../docker/.env
```

Configure the required environment variables:

```dotenv
MCP_TRANSPORT=streamable-http
MCP_HOST=127.0.0.1
MCP_PORT=9000
MCP_PATH=/api/mcp
MCP_BEARER_TOKEN=your_secure_token
```

Keep the actual `.env` file private. Never commit credentials.

Load the environment variables and start the server:

```bash
set -a
source ../docker/.env
set +a

PYTHONPATH=src uv run --no-editable python -m developer_utility.run
```

The local endpoints are:

**MCP endpoint**

```text
http://localhost:9000/api/mcp
```

**Health endpoint**

```text
http://localhost:9000/health
```

The MCP endpoint requires a valid Bearer token. The health endpoint is publicly accessible.

**Important:** Use `developer_utility.run` as the supported authenticated HTTP startup path. Starting the raw MCP server's HTTP application independently does not automatically apply the authentication middleware.

### 5. Run the remote MCP client

Configure the client environment:

```dotenv
MCP_SERVER_URL=https://developer-utility-mcp.onrender.com/api/mcp
MCP_BEARER_TOKEN=your_secure_token
```

Load the environment variables and run:

```bash
set -a
source ../docker/.env
set +a

PYTHONPATH=src uv run --no-editable python -m developer_client.client
```

The client:

1. Loads and validates its configuration.
2. Establishes an authenticated remote connection.
3. Initializes an MCP session.
4. Discovers available tools.
5. Displays tool descriptions and input schemas.
6. Collects arguments dynamically.
7. Executes the selected tool.

Remote connections must use HTTPS. HTTP is permitted for localhost and loopback addresses during local development.

## Docker

Build the Docker image from the repository root:

```bash
docker build -t developer-utility-mcp:latest ./python
```

Run the container:

```bash
docker run --rm \
  --env-file docker/.env \
  -e MCP_PORT=8000 \
  -p 9000:8000 \
  developer-utility-mcp:latest
```

The container listens on port `8000`, while the service is accessible on port `9000` on your host machine.

Verify the health endpoint:

```bash
curl http://localhost:9000/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

The container uses the configured HTTP transport and requires a valid Bearer token for MCP requests.

## Remote Deployment

The MCP server is deployed on Render.

**Service URL:**

https://developer-utility-mcp.onrender.com

**Health endpoint:**

https://developer-utility-mcp.onrender.com/health

**MCP endpoint:**

https://developer-utility-mcp.onrender.com/api/mcp

The remote MCP endpoint requires a valid Bearer token.

The deployed service has been tested using a remote Python MCP client, including:

- MCP initialization.
- Tool discovery.
- Successful tool execution.
- Tool execution errors.
- Continued server usability after a tool error.

> Note: The Render free service may take some time to respond after periods of inactivity.

## Testing

The test suite separates ordinary tests from live HTTP integration tests.

### Run the default test suite

From the `python/` directory:

```bash
uv run pytest -v
```

Integration tests are excluded by default.

### Run HTTP integration tests

The integration tests require:

- A running and reachable MCP HTTP server.
- A valid `MCP_SERVER_URL`.
- A valid `MCP_BEARER_TOKEN`.

Configure the environment variables and run:

```bash
uv run pytest -v -m integration
```

The integration tests verify initialization, tool discovery, tool execution, error handling, and server usability after a tool error.

## Learning Objectives

This project explores:

1. What MCP is and why it exists.
2. JSON-RPC fundamentals.
3. MCP server and client architecture.
4. Tool registration and discovery.
5. STDIO and Streamable HTTP transports.
6. Authentication and remote communication.
7. Docker-based deployment.
8. Remote MCP client implementation.
9. Session management and error handling.
10. Testing and validating remote MCP integrations.

## Future Improvements

This repository is a foundational learning project. Potential improvements include:

- Expanded automated client tests.
- More comprehensive connection and authentication handling.
- Structured operational observability.
- Additional MCP capabilities, including resources and prompts.
- Integration with different MCP-compatible AI hosts.

## License

This project is licensed under the [MIT License](LICENSE).

---

**Built as part of a hands-on journey into Model Context Protocol engineering.**
