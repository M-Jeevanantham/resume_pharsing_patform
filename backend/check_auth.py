"""Run from backend with the project interpreter. No network or real identities."""
import asyncio
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from app.modules import fullstack
import base64
import hashlib
import time
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

import httpx
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa


from app.core.config import Settings
from app.main import create_app
from app.modules.auth import google
from app.modules.auth.sessions import require_admin

settings = Settings("https://example.test", "test.apps.googleusercontent.com", "synthetic")
private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
key = jwt.algorithms.RSAAlgorithm.to_jwk(private.public_key(), as_dict=True)
keys = {"keys": [dict(key, kid="fixture", use="sig", alg="RS256")]}


def signed(expected, **changes):
    now = int(time.time())
    claims = dict(iss=google.ISSUERS[0], sub="fixture", aud=settings.client_id, iat=now,
                  exp=now + 300, nonce=expected, email="fixture@example.test", email_verified=True)
    claims.update(changes)
    return jwt.encode(claims, private, algorithm="RS256", headers={"kid": "fixture"})


async def main():
    assert google.verify(signed("abc"), keys, settings.client_id, "abc") == "fixture"
    assert google.verify_identity(signed("abc"), keys, settings.client_id, "abc")[2] == ""
    fallback = signed("abc", name="   ", given_name="  Avery ")
    assert google.verify_identity(fallback, keys, settings.client_id, "abc")[2] == "Avery"
    now = int(time.time())
    ahead = signed("abc", iat=now + 68)
    assert google.verify(ahead, keys, settings.client_id, "abc") == "fixture"
    for change in (dict(iss="wrong"), dict(sub=""), dict(aud="wrong"), dict(exp=1),
                   dict(iat=now + 100), dict(exp=now - 1), dict(nbf=now + 30),
                   dict(email_verified=False), dict(nonce="wrong"), dict(azp="wrong")):
        try:
            google.verify(signed("abc", **change), keys, settings.client_id, "abc")
        except (ValueError, jwt.InvalidTokenError):
            continue
        raise AssertionError("Invalid identity accepted")
    invalid = signed("abc").split(".")
    invalid[2] = ("A" if invalid[2][0] != "A" else "B") + invalid[2][1:]
    try:
        google.verify(".".join(invalid), keys, settings.client_id, "abc")
    except jwt.InvalidSignatureError:
        pass
    else:
        raise AssertionError("Invalid signature accepted")

    app = create_app(settings)
    app.state.uploads.root = fullstack.DB_PATH.parent / "uploads"
    app.get("/guard")(require_admin)
    prefix = "/api/v1/auth"
    headers = {"Origin": settings.origin}
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=settings.origin)
    async with client:
        assert (await client.get("/guard")).status_code == 401
        async def begin():
            response = await client.get(prefix + "/google/login")
            assert response.status_code == 303
            assert "Secure" in response.headers["set-cookie"]
            q = parse_qs(urlsplit(response.headers["location"]).query)
            assert q["scope"] == ["openid email profile"] and q["code_challenge_method"] == ["S256"]
            return q

        async def finish(**params):
            return await client.get(prefix + "/google/callback", params=params)

        q = await begin()
        assert (await finish(state="bad", code="test")).headers["location"] == "/?auth=invalid"
        assert (await finish(state=q["state"][0], error="access_denied")).headers["location"] == "/?auth=cancelled"
        q = await begin()

        profile = {}
        def provider(request):
            if request.method == "GET":
                assert str(request.url) == "https://www.googleapis.com/oauth2/v3/certs"
                return httpx.Response(200, json=keys)
            assert str(request.url) == "https://oauth2.googleapis.com/token"
            form = parse_qs(request.content.decode())
            assert form["client_id"] == [settings.client_id]
            assert form["client_secret"] == [settings.secret]
            assert form["grant_type"] == ["authorization_code"]
            assert form["redirect_uri"] == q["redirect_uri"]
            assert form["code"] == ["fixture"]
            verifier = form["code_verifier"][0]
            challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
            assert challenge.rstrip(b"=").decode() == q["code_challenge"][0]
            return httpx.Response(200, json={"id_token": signed(q["nonce"][0], **profile)})

        # Run the real exchange logic, replacing only the provider transport.
        async_client = httpx.AsyncClient
        def offline_client(**kwargs):
            return async_client(transport=httpx.MockTransport(provider), **kwargs)

        with patch.object(google.httpx, "AsyncClient", offline_client):
            params = dict(state=q["state"][0], code="fixture")
            ok = await finish(**params)
            assert ok.headers["location"] == "/"
            assert "HttpOnly" in ok.headers["set-cookie"] and "Max-Age=86400" in ok.headers["set-cookie"]
            assert (await finish(**params)).headers["location"] == "/?auth=invalid"
            assert (await client.get("/guard?role=admin")).status_code == 403
            assert (await client.get(prefix + "/me")).json()["name"] == ""
            with fullstack.connect() as db:
                db.execute("UPDATE app_users SET display_name='Google Candidate' WHERE google_sub='fixture'")
            current = await client.get(prefix + "/session")
            assert current.headers["cache-control"] == "no-store"
            assert set(current.json()) == {"authenticated", "csrf", "remainingSeconds"}
            assert (await client.post(prefix + "/logout", headers=headers)).status_code == 403
            headers["X-CSRF-Token"] = current.json()["csrf"]
            assert (await client.post(prefix + "/logout", headers={**headers, "Origin":"https://other.test"})).status_code == 403
            assert (await client.post(prefix + "/logout", headers=headers)).status_code == 204
            assert not app.state.store.sessions
            profile["name"] = "  R.K.   Example  "
            q = await begin()
            await finish(state=q["state"][0], code="fixture")
            assert (await client.get(prefix + "/me")).json()["name"] == "R.K. Example"
            profile["name"] = "New Profile"
            q = await begin()
            await finish(state=q["state"][0], code="fixture")
            assert (await client.get(prefix + "/me")).json()["name"] == "R.K. Example"
            assert app.state.store.sessions
            deadline = next(iter(app.state.store.sessions.values())).expires
            assert 86395 < deadline - time.monotonic() <= 86400
            with patch("app.modules.auth.sessions.monotonic", return_value=deadline - 1):
                assert (await client.get(prefix + "/session")).json()["authenticated"]
            with patch("app.modules.auth.sessions.monotonic", return_value=deadline):
                assert (await client.get(prefix + "/session")).json() == {"authenticated": False}
                assert not app.state.store.sessions
    print("Offline identity, callback, authorization, logout and expiry checks passed")


if __name__ == "__main__":
    with TemporaryDirectory() as folder, patch.dict(os.environ, ADMIN_EMAIL="", ADMIN_PASSWORD=""):
        base = Path(folder)
        with patch.object(fullstack, "DB_PATH", base / "synthetic.sqlite3"), \
                patch.object(fullstack, "UPLOAD_ROOT", base / "accepted"):
            fullstack.init_db()
            asyncio.run(main())
            with fullstack.connect() as db:
                assert db.execute("SELECT COUNT(*) FROM app_users").fetchone()[0] == 1

