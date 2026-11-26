import math
from typing import Any, Literal

MessageType = Literal["request", "response", "notification"]


def classify_message(message: dict[str, Any]) -> MessageType:
    """Classify a JSON-RPC message by its structural properties."""

    if "method" in message:
        if "id" in message:
            return "request"

        return "notification"

    return "response"


def validate_message(message: object) -> bool:
    """Validate the structural requirements of a JSON-RPC 2.0 message."""

    if not isinstance(message, dict):
        raise TypeError("Message must be a JSON object")

    if message.get("jsonrpc") != "2.0":
        raise ValueError("Invalid or missing JSON-RPC version")

    if "method" in message:
        if not isinstance(message["method"], str) or not message["method"]:
            raise ValueError("Method must be a non-empty string")

        if "id" in message:
            request_id = message["id"]

            if not is_valid_id(request_id):
                raise ValueError("Invalid request ID")

        if "params" in message and not isinstance(message["params"], (dict, list)):
            raise ValueError("Params must be an object or array")

        if "result" in message or "error" in message:
            raise ValueError("Request cannot contain result or error")

        return True

    if "id" not in message:
        raise ValueError("Response must contain an ID")

    if not is_valid_id(message["id"]):
        raise ValueError("Invalid response ID")

    has_result = "result" in message
    has_error = "error" in message

    if has_result == has_error:
        raise ValueError("Response must contain exactly one of result or error")

    if has_error:
        error = message["error"]

        if not isinstance(error, dict):
            raise ValueError("Error must be an object")

        if not isinstance(error.get("code"), int) or isinstance(
            error.get("code"), bool
        ):
            raise ValueError("Error code must be an integer")

        if not isinstance(error.get("message"), str):
            raise ValueError("Error message must be a string")

    return True


def is_valid_id(request_id: Any) -> bool:
    """Check whether a JSON-RPC request or response ID is valid."""

    if request_id is None or isinstance(request_id, str):
        return True

    if isinstance(request_id, bool):
        return False

    if isinstance(request_id, int):
        return True

    if isinstance(request_id, float):
        return math.isfinite(request_id)

    return False
