# UI maintenance proposal

Candidates need keyboard-accessible sign-in, upload, assessment and completion controls. Administrators need usable search, navigation, pagination and detail controls on narrow and wide screens.

Use local shadcn/ui components with existing React 19 and Tailwind 4. Preserve Google and password flows, file and radio behavior, native disabled states, accessible names, role boundaries, assessment timing, retry messages and server authority. Keep candidate scores and keys private. Avoid duplicate actions during pending requests. No new packages, network assets, database migration, API change or hiring policy change. Roll back by restoring the prior frontend source and rebuilding.

Risks include global CSS overriding components, lost keyboard focus, stale assessment state and accidental form submission. Require visible focus, one primary action for each candidate state, retryable failures, keyboard form submission, no page overflow at 375 and 1280 pixels, a passing production build and isolated backend regression checks. Record any untested browser paths.
