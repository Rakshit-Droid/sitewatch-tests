"""Tests how the client handles bad answers, using a small local server."""

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from sitewatch_checks.client import SiteWatchClient, SiteWatchError


@pytest.fixture
def fake_server():
    """A server on this computer. Set server.reply to (status, text) to choose its answer."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            status, text = self.server.reply
            self.send_response(status)
            self.end_headers()
            self.wfile.write(text.encode())

        def log_message(self, *args):
            pass  # keep the test output clean

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def client_for(server):
    return SiteWatchClient(f"http://127.0.0.1:{server.server_port}")


def test_good_answer_is_returned(fake_server):
    fake_server.reply = (200, '{"stale": false}')
    assert client_for(fake_server).get_report() == {"stale": False}


def test_server_error_is_explained(fake_server):
    fake_server.reply = (503, '{"error": "no"}')
    with pytest.raises(SiteWatchError, match="answered 503"):
        client_for(fake_server).get_report()


def test_answer_that_is_not_json_is_explained(fake_server):
    fake_server.reply = (200, "<p>Hello</p>")
    with pytest.raises(SiteWatchError, match="did not return JSON"):
        client_for(fake_server).get_report()


def test_no_answer_is_explained():
    # Nothing listens on port 9, so the connection fails.
    with pytest.raises(SiteWatchError, match="got no answer"):
        SiteWatchClient("http://127.0.0.1:9").get_report()
