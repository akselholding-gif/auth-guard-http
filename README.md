# auth-guard-http

A minimal, zero-dependency Python module (standard library only) that adds **fail-closed** authentication and input validation to servers built on `http.server`.

> **Project status:** Early-stage personal open-source utility (single author, newly published).

## What It Does

- **Fail-closed by default:** Denies all requests (`False`) unless valid credentials are explicitly configured via environment variables.
- **Two authentication modes:**
  - **Token header:** Checks `X-Auth-Token` against `CR_TOKEN` using constant-time comparison (`hmac.compare_digest`).
  - **HTTP Basic Auth:** Checks `Authorization: Basic ...` against `CR_USER` and `CR_PASS`.
- **Input validators:**
  - `safe_device(value)`: Accepts only safe alphanumeric/hyphen/underscore identifiers (`1-64` chars), blocking path traversal (`../`, `/`, `\`).
  - `safe_int(value, min_val, max_val)`: Parses integer strings strictly and enforces numeric bounds.

## Installation & Usage

Copy `auth_guard.py` into your project directory (no `pip install` or third-party dependencies required):

    from http.server import BaseHTTPRequestHandler, HTTPServer
    from urllib.parse import parse_qs, urlparse
    import auth_guard


    class GuardedHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if not auth_guard.is_authorized(self.headers):
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b"Unauthorized")
                return

            qs = parse_qs(urlparse(self.path).query)
            device = auth_guard.safe_device(qs.get("device", [None])[0])
            index = auth_guard.safe_int(qs.get("index", [None])[0], min_val=1, max_val=1000)

            if device is None or index is None:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Bad Request")
                return

            self.send_response(200)
            self.end_headers()
            self.wfile.write(f"OK: {device} #{index}".encode("utf-8"))


    if __name__ == "__main__":
        HTTPServer(("127.0.0.1", 8080), GuardedHandler).serve_forever()

## Environment Variables

- `CR_TOKEN`: Expected secret token for the `X-Auth-Token` request header.
- `CR_USER`: Username for HTTP Basic authentication (must be set together with `CR_PASS`).
- `CR_PASS`: Password for HTTP Basic authentication (must be set together with `CR_USER`).

Note: At least `CR_TOKEN` or both `CR_USER` and `CR_PASS` must be set; otherwise `is_authorized()` always returns `False`.

## Running Tests

Run the 11 unit tests using Python's built-in `unittest` runner:

    python3 -m unittest -v test_auth_guard

## Known Limitations

- **Single-operator scope:** HTTP Basic Auth and static tokens are intended for small, single-operator internal endpoints, not multi-user public web applications.
- **Transport security:** This module does not terminate TLS; always place it behind HTTPS (e.g., a reverse proxy or encrypted tunnel) in production.
- **Compromised client devices:** Static credentials cannot protect an endpoint if the client device holding the token or password is compromised.
- **No rate limiting:** Built-in brute-force throttling or IP lockout is not included.

## License

Released under the [MIT License](LICENSE).
