import asyncio
from app.core.diagnostics import log
import math
import secrets
from time import monotonic

import httpx
import jwt
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import RedirectResponse

from app.core.config import load_settings
from . import google
from .sessions import CAPACITY, SESSION_SECONDS, Flow, Session, token

router = APIRouter(prefix="/api/v1/auth")


def redirect(reason=""):
    return RedirectResponse("/?auth=" + reason if reason else "/", status_code=303)


def cookie(response, key, value, age, settings):
    response.set_cookie(key, value, max_age=age, httponly=True,
                        samesite="lax", secure=settings.secure, path="/")


@router.get("/google/login")
async def login(request: Request):
    settings = request.app.state.settings
    if not settings.configured:
        # Allow first-time local configuration while the preview is running.
        try:
            updated = load_settings()
        except (ValueError, OSError):
            return redirect("setup")
        if not updated.configured or updated.origin != settings.origin:
            return redirect("setup")
        request.app.state.settings = settings = updated
    store = request.app.state.store
    store.purge()
    store.flows.pop(request.cookies.get("ri_flow"), None)
    if len(store.flows) >= CAPACITY:
        return redirect("busy")
    key = token()
    flow = Flow(token(), token(), token(), monotonic() + 300)
    store.flows[key] = flow
    result = RedirectResponse(google.authorize(settings, flow), status_code=303)
    cookie(result, "ri_flow", key, 300, settings)
    log.info("AUTH_STARTED")
    return result


@router.get("/google/callback")
async def callback(request: Request):
    store = request.app.state.store
    settings = request.app.state.settings
    query = request.query_params
    key = request.cookies.get("ri_flow")
    flow = store.flows.get(key)
    if (not flow or flow.expires <= monotonic() or len(query.getlist("state")) != 1
            or not secrets.compare_digest(flow.state.encode(), query["state"].encode())):
        log.warning("AUTH_FAILED INVALID_STATE")
        return redirect("invalid")
    del store.flows[key]
    if "error" in query:
        if query["error"] == "redirect_uri_mismatch":
            log.warning("AUTH_FAILED REDIRECT_URI_MISMATCH")
        return redirect("cancelled" if query["error"] == "access_denied" else "failed")
    if len(query.getlist("code")) != 1 or not 0 < len(query["code"]) <= 4096:
        return redirect("invalid")
    try:
        identity = await asyncio.wait_for(google.exchange(settings, flow, query["code"]), 15)
        subject, google_email, google_name = identity
    except Exception as error:
        # Only fixed labels. Provider exception text may contain credentials.
        reason = "IDENTITY"
        if isinstance(error, jwt.ImmatureSignatureError):
            reason = "TOKEN_EARLY"
        elif isinstance(error, jwt.ExpiredSignatureError):
            reason = "TOKEN_EXPIRED"
        elif isinstance(error, jwt.InvalidTokenError):
            reason = "TOKEN_INVALID"
        elif isinstance(error, httpx.HTTPStatusError):
            reason = "EXCHANGE" if error.request.method == "POST" else "SIGNING_KEYS"
        elif isinstance(error, (httpx.RequestError, TimeoutError)):
            reason = "NETWORK"
        log.warning("AUTH_FAILED %s", reason)
        return redirect("failed")
    from app.modules.fullstack import ensure_google_user
    try:
        account_id = ensure_google_user(subject,google_email,google_name)
    except Exception:
        log.warning("AUTH_FAILED ACCOUNT_SETUP")
        return redirect("failed")
    store.purge()
    if flow.expires <= monotonic():
        return redirect("invalid")
    if len(store.sessions) >= CAPACITY:
        return redirect("busy")
    request.app.state.store.revoke(request)
    session_id = token()
    store.sessions[session_id] = Session(account_id, token(), monotonic() + SESSION_SECONDS)
    result = redirect()
    cookie(result, "ri_flow", "", 0, settings)
    cookie(result, "ri_session", session_id, SESSION_SECONDS, settings)
    log.info("AUTH_SUCCEEDED")
    return result


@router.get("/session")
async def session(request: Request):
    current = request.app.state.store.current(request)
    if current is None:
        return {"authenticated": False}
    return {"authenticated": True, "csrf": current.csrf,
            "remainingSeconds": max(1, math.ceil(current.expires - monotonic()))}


@router.post("/logout", status_code=204)
async def logout(request: Request):
    settings = request.app.state.settings
    store = request.app.state.store
    current = store.current(request)
    supplied = request.headers.get("x-csrf-token", "")
    if (request.headers.get("origin") != settings.origin or
            (current and not secrets.compare_digest(current.csrf.encode(), supplied.encode()))):
        raise HTTPException(403, "forbidden")
    request.app.state.store.revoke(request)
    store.flows.pop(request.cookies.get("ri_flow"), None)
    result = Response(status_code=204)
    for name in ("ri_session", "ri_flow"):
        cookie(result, name, "", 0, settings)
    return result
