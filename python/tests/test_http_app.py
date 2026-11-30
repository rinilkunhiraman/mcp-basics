
import pytest
from starlette.testclient import TestClient

from developer_utility.http_app import create_authenticated_http_app


def test_http_app_rejects_missing_token():
    app = create_authenticated_http_app(
        token="test-secret",
        path="/api/mcp",
    )

    with TestClient(app) as client:
        response = client.get("/api/mcp")

    assert response.status_code == 401


def test_http_app_allows_valid_token():
    app = create_authenticated_http_app(
        token="test-secret",
        path="/api/mcp",
    )

    with TestClient(app) as client:
        response = client.get(
            "/api/mcp",
            headers={"Authorization": "Bearer test-secret"},
        )

    # The MCP endpoint may return a protocol-level error because
    # this request has no initialized MCP session. Authentication
    # must nevertheless allow it through.
    assert response.status_code != 401


def test_http_app_keeps_health_endpoint_public():
    app = create_authenticated_http_app(
        token="test-secret",
        path="/api/mcp",
    )

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_http_app_rejects_empty_token():
    with pytest.raises(RuntimeError, match="MCP_BEARER_TOKEN"):
        create_authenticated_http_app(token="")
