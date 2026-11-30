
import secrets
from typing import Any


class BearerTokenMiddleware:
    """Protect one HTTP path using a static Bearer token."""

    def __init__(
        self,
        app: Any,
        expected_token: str,
        protected_path: str,
    ) -> None:
        if not expected_token:
            raise ValueError("Bearer token cannot be empty")

        self.app = app
        self.expected_token = expected_token
        self.protected_path = protected_path.rstrip("/") or "/"

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_path = scope["path"].rstrip("/") or "/"

        # Leave health checks and other routes accessible.
        if request_path != self.protected_path:
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        authorization = headers.get(b"authorization", b"").decode("latin-1")

        scheme, separator, token = authorization.partition(" ")

        is_valid = (
            separator == " "
            and scheme.lower() == "bearer"
            and secrets.compare_digest(token, self.expected_token)
        )

        if not is_valid:
            body = b'{"error":"Unauthorized"}'

            await send({
                "type": "http.response.start",
                "status": 401,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"www-authenticate", b"Bearer"),
                    (b"content-length", str(len(body)).encode()),
                ],
            })
            await send({
                "type": "http.response.body",
                "body": body,
            })
            return

        await self.app(scope, receive, send)
