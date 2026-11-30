"""Unit tests for auth_guard (11 tests, standard library only)."""

import base64
import os
import unittest
from unittest.mock import patch

import auth_guard


def _basic(user: str, password: str) -> str:
    raw = f"{user}:{password}".encode("utf-8")
    return "Basic " + base64.b64encode(raw).decode("ascii")


class TestAuthGuard(unittest.TestCase):
    def test_01_fail_closed_when_unconfigured(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(auth_guard.is_authorized({}))
            self.assertFalse(auth_guard.is_authorized({"X-Auth-Token": "anything"}))
            self.assertFalse(auth_guard.is_authorized({"Authorization": _basic("a", "b")}))

    def test_02_valid_token_header(self):
        with patch.dict(os.environ, {"CR_TOKEN": "tok-example-123"}, clear=True):
            self.assertTrue(auth_guard.is_authorized({"X-Auth-Token": "tok-example-123"}))

    def test_03_invalid_token_header(self):
        with patch.dict(os.environ, {"CR_TOKEN": "tok-example-123"}, clear=True):
            self.assertFalse(auth_guard.is_authorized({"X-Auth-Token": "wrong-token"}))
            self.assertFalse(auth_guard.is_authorized({}))

    def test_04_case_insensitive_header_lookup(self):
        with patch.dict(os.environ, {"CR_TOKEN": "tok-example-123"}, clear=True):
            self.assertTrue(auth_guard.is_authorized({"x-auth-token": "tok-example-123"}))

    def test_05_valid_basic_auth(self):
        with patch.dict(os.environ, {"CR_USER": "admin", "CR_PASS": "s3cr3t"}, clear=True):
            self.assertTrue(auth_guard.is_authorized({"Authorization": _basic("admin", "s3cr3t")}))

    def test_06_invalid_basic_auth_credentials(self):
        with patch.dict(os.environ, {"CR_USER": "admin", "CR_PASS": "s3cr3t"}, clear=True):
            self.assertFalse(auth_guard.is_authorized({"Authorization": _basic("admin", "wrong")}))
            self.assertFalse(auth_guard.is_authorized({"Authorization": _basic("other", "s3cr3t")}))

    def test_07_malformed_basic_auth_header(self):
        with patch.dict(os.environ, {"CR_USER": "admin", "CR_PASS": "s3cr3t"}, clear=True):
            self.assertFalse(auth_guard.is_authorized({"Authorization": "Basic !!!not-base64!!!"}))
            self.assertFalse(auth_guard.is_authorized({"Authorization": "Bearer abc"}))

    def test_08_safe_device_valid_ids(self):
        self.assertEqual(auth_guard.safe_device("device_01-A"), "device_01-A")
        self.assertEqual(auth_guard.safe_device("  node42  "), "node42")

    def test_09_safe_device_blocks_path_traversal(self):
        self.assertIsNone(auth_guard.safe_device("../etc/passwd"))
        self.assertIsNone(auth_guard.safe_device("dev/../../secret"))
        self.assertIsNone(auth_guard.safe_device("dev\\win"))
        self.assertIsNone(auth_guard.safe_device(""))
        self.assertIsNone(auth_guard.safe_device(None))

    def test_10_safe_int_valid_bounds(self):
        self.assertEqual(auth_guard.safe_int("0"), 0)
        self.assertEqual(auth_guard.safe_int(" 42 "), 42)
        self.assertEqual(auth_guard.safe_int("-5", min_val=-10, max_val=10), -5)

    def test_11_safe_int_rejects_malformed_and_out_of_range(self):
        self.assertIsNone(auth_guard.safe_int("12.34"))
        self.assertIsNone(auth_guard.safe_int("10; rm -rf"))
        self.assertIsNone(auth_guard.safe_int("-1", min_val=0))
        self.assertIsNone(auth_guard.safe_int("101", max_val=100))
        self.assertIsNone(auth_guard.safe_int(True))
        self.assertIsNone(auth_guard.safe_int(None))


if __name__ == "__main__":
    unittest.main()
