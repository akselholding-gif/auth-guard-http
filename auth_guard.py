"""Fail-closed authentication and input validation guard for Python http.server."""

import base64
import hmac
import os
import re
from typing import Mapping, Optional

_DEVICE_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _const_eq(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def is_authorized(headers: Mapping[str, str]) -> bool:
    """Return True only if request headers match configured credentials.

    Fail-closed: returns False when no credentials are configured in the
    environment (CR_USER + CR_PASS for Basic auth, or CR_TOKEN for
    X-Auth-Token header).
    """
    norm = {k.lower(): v for k, v in headers.items()}

    expected_token = os.environ.get("CR_TOKEN", "").strip()
    provided_token = norm.get("x-auth-token", "").strip()
    if expected_token and provided_token:
        if _const_eq(provided_token, expected_token):
            return True

    expected_user = os.environ.get("CR_USER", "")
    expected_pass = os.environ.get("CR_PASS", "")
    auth_header = norm.get("authorization", "").strip()
    if expected_user and expected_pass and auth_header.lower().startswith("basic "):
        b64_part = auth_header[6:].strip()
        try:
            decoded = base64.b64decode(b64_part, validate=True).decode("utf-8")
        except Exception:
            return False
        if ":" in decoded:
            user, password = decoded.split(":", 1)
            if _const_eq(user, expected_user) and _const_eq(password, expected_pass):
                return True

    return False


def safe_device(value: Optional[str]) -> Optional[str]:
    """Validate a device identifier against path traversal and unsafe characters."""
    if not isinstance(value, str):
        return None
    cleaned = value.strip()
    if not _DEVICE_RE.fullmatch(cleaned):
        return None
    return cleaned


def safe_int(value: Optional[str], min_val: int = 0, max_val: int = 10_000_000) -> Optional[int]:
    """Parse and bound-check an integer parameter safely."""
    if isinstance(value, bool) or value is None:
        return None
    raw = str(value).strip()
    if not re.fullmatch(r"-?\d+", raw):
        return None
    num = int(raw)
    if num < min_val or num > max_val:
        return None
    return num
