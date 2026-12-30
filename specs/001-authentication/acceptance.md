# F01 acceptance draft

- B1 Start with missing configuration. Expect safe failure without secret output. Review all four contracts against §39.
- B2 Compare a successful callback with cancellation, replay, wrong state, nonce, verifier, signature, issuer, audience, expired token, missing subject and unverified email. Only valid callbacks establish identity.
- B3 Inspect cookie attributes, test forged role, cross-site logout, expiry, restart and valid logout. Require denied privilege escalation and invalidation on successful logout. Check for zero permanent candidate writes.
- B4 Navigate with keyboard, sign in and retry after cancellation. Inspect browser storage, network and logs for leaked credentials. Confirm no password path.
B3 / D033 — verify Max-Age=86400, active at 86,399 seconds and expired exactly at 86,400 seconds without renewal on read.
