import time
import logging
from fastapi import Request
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.responses import Response

logger = logging.getLogger(__name__)

class LoggingMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope)
        start_time = time.time()

        # Capture response to get status code
        response_body = []

        async def capture_body(message):
            if message["type"] == "http.response.body":
                response_body.append(message.get("body", b""))

        async def send_with_logging(message):
            if message["type"] == "http.response.start":
                status_code = message["status"]
                process_time = time.time() - start_time
                logger.info(
                    f"{request.method} {request.url.path} "
                    f"{status_code} {process_time:.2f}s"
                )
            await send(message)

        await self.app(scope, receive, send_with_logging)