
import pytest

from mcp_jsonrpc.messages import classify_message, validate_message


def test_classify_request():
    message = {
        "jsonrpc": "2.0",
        "id": 101,
        "method": "tools/list",
    }

    assert classify_message(message) == "request"


def test_classify_notification():
    message = {
        "jsonrpc": "2.0",
        "method": "notifications/initialized",
    }

    assert classify_message(message) == "notification"


def test_classify_response():
    message = {
        "jsonrpc": "2.0",
        "id": 101,
        "result": {"status": "ok"},
    }

    assert classify_message(message) == "response"


@pytest.mark.parametrize(
    "message",
    [
        {"jsonrpc": "2.0", "id": 12, "method": "ping"},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 12, "result": {"status": "ok"}},
        {
            "jsonrpc": "2.0",
            "id": 12,
            "error": {"code": -32601, "message": "Method not found"},
        },
    ],
)
def test_valid_messages(message):
    assert validate_message(message) is True


def test_invalid_message_type():
    with pytest.raises(TypeError, match="Message must be a JSON object"):
        validate_message(["jsonrpc", "2.0"])


@pytest.mark.parametrize(
    "message",
    [
        {"jsonrpc": "1.0", "id": 1, "method": "ping"},
        {"jsonrpc": "2.0", "id": True, "method": "ping"},
        {"jsonrpc": "2.0", "id": 1, "method": ""},
        {"jsonrpc": "2.0", "id": 1},
        {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {},
            "error": {},
        },
        {"jsonrpc": "2.0", "id": True, "result": {}},
        {"jsonrpc": "2.0", "id": [], "result": {}},
        {"jsonrpc": "2.0", "id": 1, "method": "ping", "params": "invalid"},
        {"jsonrpc": "2.0", "method": "ping", "params": None},
    ],
)
def test_invalid_messages(message):
    with pytest.raises(ValueError):
        validate_message(message)
