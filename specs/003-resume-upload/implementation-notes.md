# Phase 03 verification

Pinned standalone PyMuPDF 1.26.7 after checking the wheel dependency graph. Capped concurrent intake at four, one per session. Limit each session to 100 distinct operations. Use a 60-second receive timeout and a ten-second child-process deadline. Session cleanup runs every 15 seconds, retries filesystem failures and reconciles generated files on startup. The receipt and idempotency history last for one session. A crash after counting and before acknowledgement can lead to an additional count on a new session. No persistent candidate identifiers added.

backend/check_upload.py passed with generated PDFs and a disposable migrated database. Confirmed 1 and 10 pages accepted, 11 pages and oversize rejected, signature checked, unauthorized requests denied, replay counted once, replacement counted twice, one private file retained, zero permanent users and zero rejections. Cleanup removed the fixture. npm build, pip check and check_auth.py passed. Live proxy returned 200 for the page and 401 for both anonymous resume routes. Full browser interaction and production worker resource isolation remain unverified. The database tests and running server required storage-owner permissions.

## Phase 03 acceptance

The user explicitly accepted Phase 03 on 2026-12-23 and authorized Phase 04. Browser upload interaction, production OS isolation, per-worker memory limits and PyMuPDF licensing review remain open; acceptance does not imply those gaps were verified.
