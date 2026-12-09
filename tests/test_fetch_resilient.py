# -*- coding: utf-8 -*-
"""Resumable fetcher read-path tests (_common.fetch_bytes/fetch_text)
against simulated truncating hosts — the failure class behind the
BMMB truncations and the GA GPR / SCBO failures of republications
#30–#32 (plain read-all cut at ~16–32 KB while other read shapes
completed whole).

Run: python3 tests/test_fetch_resilient.py
"""
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

from _common import fetch_bytes, fetch_text  # noqa: E402

time.sleep = lambda _s: None  # the retry backoff is not under test

BODY = (b"tender-row," * 9000)  # 99,000 bytes — past the ~32 KB cut point
CUT = 20000


class _State:
    def __init__(self):
        self.mode = "whole"
        self.requests = 0


STATE = _State()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # one request per connection

    def log_message(self, *args):  # keep the test output clean
        pass

    def _send(self, payload: bytes, status: int = 200, extra=None):
        self.send_response(status)
        self.send_header("Content-Length", str(len(payload)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)
        self.wfile.flush()

    def _cut(self, payload: bytes):
        # Declare the whole length, deliver part of it, then drop the
        # connection — the truncating-host shape.
        self.send_response(200)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload[:CUT])
        self.wfile.flush()
        self.connection.shutdown(1)
        self.connection.close()

    def _serve(self):
        STATE.requests += 1
        mode = STATE.mode
        if mode == "whole":
            self._send(BODY)
        elif mode == "range":
            rng = self.headers.get("Range")
            if rng:
                start = int(rng.removeprefix("bytes=").rstrip("-"))
                self._send(BODY[start:], status=206, extra={
                    "Content-Range": f"bytes {start}-{len(BODY) - 1}/{len(BODY)}"})
            elif STATE.requests == 1:
                self._cut(BODY)
            else:
                self._send(BODY)
        elif mode == "ignore-range":
            # Truncates the first response, then answers any request
            # (Range included) with a fresh whole 200 body.
            if STATE.requests == 1:
                self._cut(BODY)
            else:
                self._send(BODY)
        elif mode == "chunked":
            # No Content-Length: a chunked stream cut before its
            # terminating chunk (the GA GPR shape). A Range request
            # gets the whole body with a declared length.
            if self.headers.get("Range"):
                self._send(BODY)
            else:
                self.send_response(200)
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                part = BODY[:CUT]
                self.wfile.write(b"%x\r\n%s\r\n" % (len(part), part))
                self.wfile.flush()
                self.connection.shutdown(1)
                self.connection.close()
        elif mode == "never":
            self._cut(BODY)
        else:  # pragma: no cover
            raise AssertionError(mode)

    do_GET = _serve
    do_POST = _serve


def _run(mode):
    STATE.mode = mode
    STATE.requests = 0
    return f"http://127.0.0.1:{PORT}/x"


def test_whole():
    url = _run("whole")
    assert fetch_bytes(url) == BODY
    assert STATE.requests == 1


def test_range_resume():
    url = _run("range")
    assert fetch_bytes(url) == BODY
    assert STATE.requests == 2  # cut once, resumed once


def test_range_ignored_restarts():
    url = _run("ignore-range")
    assert fetch_bytes(url) == BODY
    assert STATE.requests == 2  # cut once, fresh 200 body restarts


def test_post_truncation_restarts_whole():
    url = _run("ignore-range")
    assert fetch_bytes(url, data=b"a=1") == BODY
    assert STATE.requests == 2


def test_chunked_truncation_not_returned_partial():
    url = _run("chunked")
    assert fetch_bytes(url) == BODY
    assert STATE.requests == 2  # cut chunked stream, resumed whole


def test_never_completes_raises():
    url = _run("never")
    try:
        fetch_bytes(url)
    except RuntimeError:
        pass
    else:
        raise AssertionError("a host that never completes must raise")
    assert STATE.requests <= 30  # the bounded budget held


def test_fetch_text_decodes():
    url = _run("whole")
    assert fetch_text(url) == BODY.decode("ascii")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    PORT = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    tests = [(n, f) for n, f in sorted(globals().items())
             if n.startswith("test_") and callable(f)]
    for name, fn in tests:
        fn()
        print(f"OK {name}")
    server.shutdown()
    print(f"{len(tests)} tests OK")
