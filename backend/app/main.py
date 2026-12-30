import asyncio
import sqlite3
import logging
from time import monotonic
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.core.monitor import Monitor
from app.core.diagnostics import RequestLog, file_logging, log
from app.db.engine import STORAGE_ROOT
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.core.config import load_settings
from app.modules.auth.routes import router
from app.modules.auth.sessions import Store
from app.modules.files.upload import Uploads, cleanup_uploads, router as upload_router
from app.modules.assessment import AttemptAccess
from app.modules.fullstack import router as fullstack_router, init_db, expire_attempts

# OAuth callback query strings contain authorization codes.
logging.getLogger("uvicorn.access").disabled = True


async def check_deadlines():
    while True:
        await asyncio.sleep(2)
        try:
            await asyncio.to_thread(expire_attempts)
        except (sqlite3.Error, ValueError, KeyError, TypeError):
            log.warning("ASSESSMENT_EXPIRY_RETRY")


@asynccontextmanager
async def lifespan(app):
    with file_logging(app.state.log_root):
        try:
            async with services(app):
                log.info("SERVICE_READY")
                yield
        except Exception:
            log.error("SERVICE_FAILED")
            raise
        finally:
            log.info("SERVICE_STOPPED")


@asynccontextmanager
async def services(app):
    store = app.state.store
    init_db()
    expire_attempts()
    app.state.uploads.startup()
    app.state.uploads.counters.start()
    deadlines = asyncio.create_task(check_deadlines())
    upload_cleanup = asyncio.create_task(cleanup_uploads(app))
    cleanup = asyncio.create_task(store.cleanup())
    try:
        yield
    finally:
        app.state.uploads.counters.close()
        deadlines.cancel()
        with suppress(asyncio.CancelledError):
            await deadlines
        upload_cleanup.cancel()
        with suppress(asyncio.CancelledError):
            await upload_cleanup
        cleanup.cancel()
        with suppress(asyncio.CancelledError):
            await cleanup
        store.sessions.clear()
        store.flows.clear()
        app.state.uploads.sweep({})


def create_app(settings=None):
    app = FastAPI(
        title="Resume Intelligence & Skill Assessment System",
        version="0.2.0", openapi_url=None, lifespan=lifespan,
    )
    app.state.settings = settings or load_settings()
    app.state.monitor = Monitor()
    app.state.log_root = STORAGE_ROOT if settings is None else None
    app.state.store = Store()
    app.state.attempts = AttemptAccess()
    app.state.uploads = Uploads()
    app.include_router(router)
    app.include_router(upload_router)
    app.include_router(fullstack_router)

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request, exc):
        request.scope["failure_code"] = "SCHEMA_VALIDATION"
        return JSONResponse({"detail":"Invalid request. Check the supplied fields."}, status_code=422)

    @app.middleware("http")
    async def private_response(request, call_next):
        start = monotonic()
        monitor = app.state.monitor
        try:
            if not monitor.allowed(request):
                response = JSONResponse({"detail":"Too many requests. Please retry shortly."},
                                        status_code=429, headers={"Retry-After":"60"})
            else:
                response = await call_next(request)
        except sqlite3.Error as error:
            request.scope["failure_code"] = "STORAGE_ERROR"
            if getattr(error, "sqlite_errorcode", None) in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}:
                monitor.metrics["lock_contention"] += 1
                request.scope["failure_code"] = "STORAGE_BUSY"
            response = JSONResponse({"detail":"Storage unavailable. Please retry."}, status_code=503)
        except Exception:
            request.scope["failure_code"] = "UNEXPECTED_ERROR"
            response = JSONResponse({"detail":"Service unavailable. Please retry."}, status_code=503)
        monitor.record(response.status_code, start)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        if app.state.settings.secure:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    app.add_middleware(RequestLog)
    return app


app = create_app()
