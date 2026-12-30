# F01 • Google SSO draft

As a candidate I want to sign in with Google before uploading. As an administrator I need access limited to provisioned identities. As a returning user I need safe expiry and logout.

Apply functional-requirements.md §15 in full and F14 privacy, security and logging rules. Require Google client configuration and one backend worker. Keep only necessary identity and workflow data in volatile memory. No permanent accounts, uploads, dashboards or passwords in this phase. Handle cancellation, invalid state or identity, expiry and access denial per failure-scenarios.md.

Pending decisions include returning users, admin provisioning, identities and MFA. Keep privileged access closed until provisioned. Permanent sessions depend on F02 and F08.

## Phase 01 authorization and resolution

Phase 00 accepted and Phase 01 authorized on 2026-12-23. D033 sets a fixed 24-hour lifetime from sign-in. The login page must work without credentials, explain unavailable configuration without a fake sign-in and support retries. After authentication, present confirmation and logout only. Administrative grants remain disabled pending provisioning. See the current API contract.

## AUTH-002 clock drift and diagnostics

Allow a maximum of 90 seconds of provider clock lead for the signed issued-at claim. Enforce local expiry and not-before boundaries without extra grace. Preserve nonce, signature, issuer, audience and temporary-session lifetime requirements. Log only categorical failure codes. Check a 68-second lead, excessive lead and recently expired tokens before repeating live login.

D054 AUTH-005 requests openid email profile. Use name or given_name from a validated Google identity for display only. Keep existing non-placeholder names and never link by name or email. The signed-in greeting is independent of resume extraction.
