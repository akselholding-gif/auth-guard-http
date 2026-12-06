# CLAUDE.md — auth-guard-http

Public MIT utility: fail-closed authentication + input validation for Python `http.server`. Standard library only, single module.

## Files
- `auth_guard.py` — `is_authorized(headers)` (X-Auth-Token vs `CR_TOKEN`, or Basic vs `CR_USER`/`CR_PASS`, constant-time via `hmac.compare_digest`), `safe_device(value)`, `safe_int(value, min_val, max_val)`.
- `test_auth_guard.py` — 11 `unittest` tests.
- `README.md`, `SECURITY.md`, `LICENSE`.

## Commands (Windows)
- Tests: `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m unittest -v test_auth_guard` (Linux/macOS: `python3 -m unittest -v test_auth_guard`).

## Rules
- Zero third-party dependencies: keep it stdlib-only.
- Fail-closed is the contract: any new path must return `False`/`None` on doubt, never raise to the caller.
- Every behaviour change needs a test; keep test names numbered `test_NN_...`.
- Public repo: never commit real tokens, users, hostnames or device IDs in examples or tests.
- Code, comments and commits in English.
