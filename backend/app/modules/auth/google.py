import base64
import hashlib
import secrets
import time
from urllib.parse import urlencode

import httpx
import jwt

from app.core.config import CALLBACK

ISSUERS = ("https://accounts.google.com", "accounts.google.com")
MAX_ISSUER_LEAD = 90


def authorize(settings, flow):
    challenge = hashlib.sha256(flow.verifier.encode()).digest()
    query = urlencode({
        "client_id": settings.client_id,
        "redirect_uri": settings.origin + CALLBACK,
        "response_type": "code",
        "scope": "openid email profile",
        "state": flow.state,
        "nonce": flow.nonce,
        "code_challenge_method": "S256",
        "code_challenge": base64.urlsafe_b64encode(challenge).rstrip(b"=").decode(),
    })
    return "https://accounts.google.com/o/oauth2/v2/auth?" + query


def verify_identity(token, keys, client_id, nonce):
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    if not isinstance(kid, str) or not kid or header.get("alg") != "RS256":
        raise ValueError("Invalid token header")
    key = jwt.PyJWKSet.from_dict(keys)[kid]
    if key.key_type != "RSA" or key.public_key_use not in (None, "sig"):
        raise ValueError("Invalid signing key")
    claims = jwt.decode(
        token, key.key, algorithms=["RS256"], issuer=ISSUERS, audience=client_id,
        leeway=MAX_ISSUER_LEAD,
        options={"strict_aud": True, "require": ["exp", "iat", "iss", "aud", "sub", "nonce"]},
    )
    # PyJWT applies leeway to all time claims. Allow it only for issued-at.
    now = time.time()
    if int(claims["exp"]) <= now:
        raise jwt.ExpiredSignatureError("Expired identity")
    if "nbf" in claims and int(claims["nbf"]) > now:
        raise jwt.ImmatureSignatureError("Identity not yet valid")
    subject = claims["sub"]
    email = claims.get("email")
    if (not secrets.compare_digest(claims["nonce"], nonce)
            or claims.get("azp", client_id) != client_id
            or claims.get("email_verified") is not True
            or not isinstance(email, str) or "@" not in email
            or not isinstance(subject, str) or not subject.strip() or len(subject) > 255):
        raise ValueError("Invalid identity")
    for key in ("name", "given_name"):
        value = claims.get(key)
        if isinstance(value, str):
            name = " ".join(value.split())
            if name and name.casefold() != "google candidate":
                return subject, email.lower(), name[:100]
    return subject, email.lower(), ""


def verify(token, keys, client_id, nonce):
    subject, _email, _name = verify_identity(token, keys, client_id, nonce)
    return subject


async def exchange(settings, flow, code):
    async with httpx.AsyncClient(timeout=8, trust_env=False) as client:
        response = await client.post("https://oauth2.googleapis.com/token", data={
            "grant_type": "authorization_code",
            "client_id": settings.client_id,
            "client_secret": settings.secret,
            "redirect_uri": settings.origin + CALLBACK,
            "code": code,
            "code_verifier": flow.verifier,
        })
        response.raise_for_status()
        token = response.json()["id_token"]
        keys = await client.get("https://www.googleapis.com/oauth2/v3/certs")
        keys.raise_for_status()
        return verify_identity(token, keys.json(), settings.client_id, flow.nonce)
