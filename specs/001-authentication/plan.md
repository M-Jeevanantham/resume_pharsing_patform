# Proposed sequence

1. Validate environment settings and allowed callback origin. Review Authlib and HTTPX compatibility. Use minimal OIDC scopes.
2. Have the backend bind a one-use state, nonce and PKCE verifier to a short-lived browser transaction. Redirect to Google and exchange the callback code server-side. Validate all §15 claims before rotating the session reference.
3. Hold identity in one worker, issue an opaque HttpOnly cookie, enforce SameSite, production Secure and CSRF checks. Discard provider tokens. Require backend provisioning for admin rights. Purge on logout or expiry. Restart requires fresh login.
4. Render an accessible Google button, pending, retry and signed-in states. No database changes. Use the four proposed auth routes in api-contracts.md. Finalize schemas and error mappings before coding.

## AUTH-005 candidate greeting correction
Returning Google candidates need a real account name or a neutral greeting even after submission. The UI takes the first word of the stored Google Candidate placeholder. The old sign-in requests only openid email and never repairs an existing placeholder. This is independent of the D050 pre-attempt resume review.

1. Add profile to Google sign-in scopes. Read only name or given_name from validated ID token claims for display. No new endpoint or token storage. The extra scope may require consent. No identity or role changes.
2. On successful sign-in update only blank or placeholder names of the same Google subject, preserving real names. No migration, bulk edits, email guesses or resume lookup. If the profile name is absent show Welcome. Keep manual names intact.
3. Test absent and supplied claims, returning candidate repair, preserved names, signed-out state and completed screen with synthetic accounts. Rollback restores the earlier scope and greeting. Do not rewrite saved assessments.
