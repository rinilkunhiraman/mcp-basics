
import pytest

from developer_client.config import (
    MCPClientConfig,
    validate_server_url,
)


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/mcp",
        "https://developer-utility-mcp.onrender.com/api/mcp",
        "http://localhost:9000/api/mcp",
        "http://127.0.0.1:9000/api/mcp",
        "http://[::1]:9000/api/mcp",
    ],
)
def test_valid_server_urls(url):
    validate_server_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/mcp",
        "http://192.168.1.10:9000/mcp",
        "ftp://example.com/mcp",
        "not-a-valid-url",
        "",
    ],
)
def test_invalid_server_urls(url):
    with pytest.raises(ValueError):
        validate_server_url(url)


def test_server_url_rejects_embedded_credentials():
    with pytest.raises(ValueError, match="embedded credentials"):
        validate_server_url("https://user:password@example.com/mcp")


def test_config_loads_valid_environment(monkeypatch):
    monkeypatch.setenv("MCP_SERVER_URL", "https://example.com/mcp")
    monkeypatch.setenv("MCP_BEARER_TOKEN", "test-secret")

    config = MCPClientConfig.from_environment()

    assert config.server_url == "https://example.com/mcp"
    assert config.bearer_token == "test-secret"


def test_config_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("MCP_SERVER_URL", "https://example.com/mcp")
    monkeypatch.delenv("MCP_BEARER_TOKEN", raising=False)

    with pytest.raises(RuntimeError, match="MCP_BEARER_TOKEN"):
        MCPClientConfig.from_environment()


def test_config_rejects_insecure_remote_url(monkeypatch):
    monkeypatch.setenv("MCP_SERVER_URL", "http://example.com/mcp")
    monkeypatch.setenv("MCP_BEARER_TOKEN", "test-secret")

    with pytest.raises(ValueError, match="HTTPS"):
        MCPClientConfig.from_environment()
