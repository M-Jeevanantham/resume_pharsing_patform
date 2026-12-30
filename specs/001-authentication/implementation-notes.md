# Phase 01 review • 2026-12-23

AUTH-001–004 implemented. Phase 00 accepted. D032 sets fixed 60-minute sessions. Used HTTPX and PyJWT with its crypto extra for the narrow Google flow. No Authlib or test framework needed. Settings load from simple backend/.env assignments or the environment. An incomplete setup remains viewable and retries configuration on login. The preview uses Vite proxying and one Uvicorn worker. No permanent JWT sessions, database or admin grants.

Google transaction references expire in five minutes. The callback consumes matching state before exchanging the code. Only the subject survives verification in process memory alongside session metadata. Store lookups enforce expiration immediately and a periodic sweep removes stale records. Losing a worker requires new login. No credentials or provider errors should appear in logs. Disable upstream query logging before deployment.

## Evidence

- B1. pip dry-run checked wheels before installing pins. pip check passed. Vite returned 200 for the page. Through the proxy, anonymous session returned false and an unconfigured login redirected 303 to /?auth=setup. Verified again after restarting Uvicorn.
- B2/B3. Run backend\.venv\Scripts\python.exe backend/check_auth.py. Initial duplicate nonce argument in fixture fixed. Final check passed with a synthetic signing key, mocked provider exchange and in-process HTTP requests. Covered wrong signature, issuer, audience, authorized party, nonce, expiry, empty subject, unverified email, state mismatch, cancellation, PKCE challenge, successful callback, replay, secure cookie, forged admin role, invalid CSRF/origin, logout and simulated expiry.
- B4. npm.cmd --prefix frontend run build passed. Headless Edge rendered the sign-in page at 1100 × 740. Reviewed illustration, text and button layout. Temporary profile used after sandbox blocked browser startup.

Live consent, token exchange, provider key retrieval, real browser logout, keyboard navigation, mobile rendering and provider failure recovery remain unverified. Follow README setup and acceptance.md. Review production throttling and proxy logging before deployment. No Git executable available. No authorization for Phase 02.

## Follow-up • 2026-12-23 • AUTH-002 and AUTH-004

Confirmed both configured values were present in backend/.env without displaying them. Verified client ID match, exact callback and S256 via Vite and directly. Google authorization returned a redirect to Google sign-in and the public signing keys endpoint returned 200. No user data was needed for these checks. Verified cancellation redirect and mobile retry view in a 390 × 844 Edge frame. npm build passed and the configured secret was absent from the output.

The offline check now substitutes only the HTTP transport and tests the actual exchange function with synthetic credentials, PKCE verifier, redirect, client and signed response. backend/check_auth.py passed. No application code or credentials changed.

## AUTH-002 clock verification • 2026-12-23

A live attempt returned the generic provider/identity error. The Google token endpoint Date was about 68 seconds ahead of local UTC. A synthetic signed identity with the same lead reproduced ImmatureSignatureError before the fix. The original live failure did not record its exact exception.

Allow up to 90 seconds for issued-at, with explicit strict expiration and not-before checks because library leeway otherwise covers all three. No change to session duration, signature, audience, issuer or nonce checks. The callback records fixed failure categories only. After the change backend/check_auth.py accepted a 68-second lead and rejected a 100-second lead, one-second-expired token and future not-before. Restarted Uvicorn and checked the frontend, proxied session and Google redirect.

After restart the user retried sign-in. The running server emitted AUTH_SUCCEEDED, confirming live exchange, identity verification and session issuance. No credentials, session identifiers or account details were recorded. Real browser logout and keyboard checks remain unverified.
D033 supersedes the original one-hour policy. The user set SESSION_SECONDS to 86400. AUTH-003 verified the cookie and fixed expiry boundary with simulated time. Updated login copy. The five-minute OAuth transaction and planned assessment duration are unchanged.

D048 preflight found redirect_uri_mismatch for the additional localhost:5176 callback. Windows 127.0.0.1:5173 reached the provider sign-in redirect. Historical Windows success does not verify the Ubuntu flow. Owner will update the registered callback.

D054 AUTH-005 passed wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test, npm.cmd --prefix frontend run build and node check_ui.mjs from frontend. Verified mocked signed claims, legacy repair and preserving real names. Completed-screen browser fixtures passed at 375 and 1280 pixels. Live local redirect included profile. Interactive Google consent and account-specific repair require sign-in.
