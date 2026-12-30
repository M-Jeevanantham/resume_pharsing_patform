"""Local application events only. Never attach these handlers to root or access logs."""
import asyncio
import logging
import time
from contextlib import contextmanager
from contextvars import ContextVar
from logging.handlers import RotatingFileHandler
from uuid import uuid4

from starlette.datastructures import MutableHeaders

request_id = ContextVar("request_id", default="-")
log = logging.getLogger("screening.events")
log.setLevel(logging.INFO)
log.propagate = False


class EventFormat(logging.Formatter):
    converter = time.gmtime

    def format(self, record):
        record.request_id = request_id.get()
        return super().format(record)


formatter = EventFormat("%(asctime)s.%(msecs)03dZ %(levelname)s id=%(request_id)s %(message)s",
                        "%Y-%m-%dT%H:%M:%S")
console = logging.StreamHandler()
console.setFormatter(formatter)
log.addHandler(console)


class PrivateLog(RotatingFileHandler):
    def handleError(self, record):
        # Never dump the record or a traceback on a logging failure.
        if not getattr(self, "warned", False):
            self.warned = True
            console.handle(log.makeRecord(log.name, logging.ERROR, "", 0,
                                          "LOG_WRITE_FAILED", (), None))


@contextmanager
def file_logging(root):
    if root is None:
        yield
        return
    try:
        directory = root / "logs"
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        handler = PrivateLog(directory / "app.log", maxBytes=5 * 1024**2,
                             backupCount=3, encoding="utf-8")
    except OSError:
        log.error("LOG_FILE_UNAVAILABLE")
        yield
        return
    handler.setFormatter(formatter)
    log.addHandler(handler)
    try:
        yield
    finally:
        log.removeHandler(handler)
        handler.close()


METHODS = {"GET", "HEAD", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"}
CAUSES = {301:"REDIRECT", 302:"REDIRECT", 303:"REDIRECT", 307:"REDIRECT", 308:"REDIRECT",
          400:"BAD_REQUEST", 401:"UNAUTHENTICATED", 403:"FORBIDDEN", 404:"NOT_FOUND",
          405:"METHOD_NOT_ALLOWED", 409:"CONFLICT", 413:"SIZE_LIMIT", 415:"MEDIA_TYPE",
          422:"INVALID_INPUT", 423:"LOCKED", 429:"RATE_LIMIT", 503:"UNAVAILABLE"}


class RequestLog:
    """Wrap the entire response, including body streaming, without reading its content."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        token = request_id.set(uuid4().hex)
        started = time.monotonic()
        status = 500
        interrupted = None
        auth_failure = None

        async def send_logged(message):
            nonlocal status, auth_failure
            if message["type"] == "http.response.start":
                status = message["status"]
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id.get()
                if status == 303:
                    # Never log the redirect URL itself, which can carry OAuth state.
                    auth_failure = {
                        "/?auth=invalid": "AUTH_INVALID", "/?auth=failed": "AUTH_FAILED",
                        "/?auth=cancelled": "AUTH_CANCELLED", "/?auth=setup": "AUTH_SETUP",
                        "/?auth=busy": "AUTH_BUSY",
                    }.get(headers.get("location"))
            await send(message)

        try:
            await self.app(scope, receive, send_logged)
        except asyncio.CancelledError:
            interrupted = "CANCELLED"
            raise
        except Exception:
            interrupted = "RESPONSE_FAILED"
            # Do not let an exception containing request content reach server logs.
            raise RuntimeError("RESPONSE_FAILED") from None
        finally:
            try:
                route = getattr(scope.get("route"), "path", None) or scope.get("limited_route", "UNMATCHED")
                method = scope["method"] if scope["method"] in METHODS else "OTHER"
                cause = interrupted or auth_failure or scope.get("failure_code") or CAUSES.get(status)
                level = logging.ERROR if interrupted or status >= 500 else (
                    logging.WARNING if auth_failure or status >= 400 else logging.INFO)
                elapsed = (time.monotonic() - started) * 1000
                log.log(level, "method=%s route=%s status=%d elapsed_ms=%.1f cause=%s",
                        method, route, status, elapsed, cause or ("HTTP_ERROR" if status >= 400 else "OK"))
            finally:
                request_id.reset(token)
