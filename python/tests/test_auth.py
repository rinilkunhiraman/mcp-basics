
import pytest
from starlette.responses import JSONResponse
from starlette.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Route

from developer_utility.auth import BearerTokenMiddleware


async def protected_endpoint(request):
    return JSONResponse({"status": "authenticated"})


async def health_endpoint(request):
    return JSONResponse({"status": "healthy"})


@pytest.fixture
def client():
    app = Starlette(
        routes=[
            Route("/api/mcp", protected_endpoint, methods=["GET"]),
            Route("/health", health_endpoint, methods=["GET"]),
        ]
    )

    app = BearerTokenMiddleware(
        app=app,
        expected_token="test-secret",
        protected_path="/api/mcp",
    )

    return TestClient(app)


def test_missing_token_returns_401(client):
    response = client.get("/api/mcp")
    assert response.status_code == 401


def test_invalid_token_returns_401(client):
    response = client.get(
        "/api/mcp",
        headers={"Authorization": "Bearer wrong-secret"},
    )
    assert response.status_code == 401


def test_valid_token_allows_request(client):
    response = client.get(
        "/api/mcp",
        headers={"Authorization": "Bearer test-secret"},
    )
    assert response.status_code == 200
    assert response.json() == {"status": "authenticated"}


def test_health_endpoint_does_not_require_authentication(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}
