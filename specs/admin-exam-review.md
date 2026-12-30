# Admin theme and exam warning amendment

Administrators need consistent candidate-portal styling and readable data on phone and desktop. Candidates need an unmistakable explanation for each warning, including the final automatic submission.

The user requests a narrower F11 rule set than D046. Only right-click/context menu, switching away from the visible exam tab, and copying or pasting should count during an active assessment. One shared count includes repeats. Clipboard shortcuts and their associated browser events must count once. No clipboard content, key history or focus tracking. Remove penalties for fullscreen exit, cut and print/save/source shortcuts. Keep assessment timing, tab ownership, event replay protection and server submission. Preserve prior incident history and counts. Older clients sending retired event kinds must not increase counts. No migration, schema, package, credential or live data changes. Update both client and server together between attempts to avoid mixed rules.

## Tasks and acceptance

1. AD-01 extend D044 local shadcn/ui components, replace conflicting admin palette, match the existing evergreen, cream and serif theme across navigation, overview, tables and detail dialogs. Preserve filters, pagination, access control and keyboard operation.
2. EX-02 update F11 instructions, active-only listener, visible warning feedback, server validation and third-event submission. Keep failures retryable. Confirm identical and mixed categories, no duplicate actions, no penalty for unrelated actions and no exposed answers.
3. QA-03 after both run TypeScript/Vite build, synthetic browser cases at 375 and 1280 pixels and disposable backend regressions. Record results. Roll back by restoring both prior sources between attempts. No deletion of event history.

## Candidate review amendment CR-01

Eligible candidates want to review extracted contact, education, experience and skills plus AI and DevOps match percentages before starting. Constitution 12 and the AGENTS.md score rule currently prohibit sharing internal percentages. Proposed narrow exception for authenticated owners before their first attempt only. Extend GET /candidate/summary from existing stored fields via explicit allowlist. No other applicant data, scoring weights, raw evidence, exam marks or answer keys. No new retention or schema change. No details on rejection. Verify cross-account isolation, absent fields and removal after start. Rollback removes the optional response and panel together. If declined, keep internal scores private.

## Review on 2026-12-27

D049 and D050 approved. AD-01, EX-02, CR-01 and QA-03 implemented. npm.cmd --prefix frontend run build and node check_ui.mjs from frontend passed at 375 and 1280 CSS pixels using synthetic data. Covered admin metrics, table, detail focus, pre-start review, hidden review on resume, exam-only controls, deduplicated hidden state, ignored events, repeated right-click and mixed warning submission. wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh test passed the model probe and seven disposable regressions. Checked owner scoping, admin denial, removal after start, unsupported events, retry UUIDs, repeated paste and mixed incidents, final count and persisted submission reason.

Browser events were simulated. Browser visibility cannot distinguish every OS interruption. Real device switching, accessibility tools and offline incident delivery remain limitations. No new packages, migration, data cleanup or deployment. Owner acceptance pending.
