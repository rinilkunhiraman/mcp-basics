
import ipaddress
import os
from dataclasses import dataclass
from urllib.parse import urlparse


def validate_server_url(server_url: str) -> None:
    """Require HTTPS for remote MCP servers; allow HTTP for local development."""
    parsed = urlparse(server_url)

    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError(
            "MCP_SERVER_URL must be a valid HTTP or HTTPS URL."
        )

    if parsed.username or parsed.password:
        raise ValueError(
            "MCP_SERVER_URL must not contain embedded credentials."
        )

    hostname = parsed.hostname.lower()

    is_localhost = hostname == "localhost"

    try:
        is_loopback = ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        is_loopback = False

    if parsed.scheme != "https" and not (is_localhost or is_loopback):
        raise ValueError(
            "MCP_SERVER_URL must use HTTPS for remote servers. "
            "HTTP is allowed only for localhost or loopback IP addresses."
        )


@dataclass(frozen=True)
class MCPClientConfig:
    """Configuration for connecting to a remote MCP server."""

    server_url: str
    bearer_token: str

    @classmethod
    def from_environment(cls) -> "MCPClientConfig":
        """Load and validate configuration from environment variables."""

        server_url = os.getenv(
            "MCP_SERVER_URL",
            "https://developer-utility-mcp.onrender.com/api/mcp",
        )

        bearer_token = os.getenv("MCP_BEARER_TOKEN")

        if not bearer_token:
            raise RuntimeError(
                "MCP_BEARER_TOKEN environment variable is required."
            )

        validate_server_url(server_url)

        return cls(
            server_url=server_url,
            bearer_token=bearer_token,
        )
