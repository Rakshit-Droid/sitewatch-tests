"""Tests the real SiteWatch over the internet. They only read; nothing is changed.

Tests for known bugs are marked xfail ("expected to fail"). With strict=True,
pytest complains as soon as the bug is fixed, so the mark can't be forgotten.
"""

import pytest
import requests

from sitewatch_checks import rules

pytestmark = pytest.mark.live


def opens(url):
    """True if a visitor can open this address."""
    try:
        return requests.get(url, timeout=15, headers={"User-Agent": "sitewatch-tests/1.0"}).ok
    except requests.RequestException:
        return False


# The API


def test_status_returns_json(client):
    response = client.request("GET", "/api/status")
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    assert response.headers["X-Content-Type-Options"] == "nosniff"


@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE"])
def test_methods_that_change_things_are_refused(client, method):
    response = client.request(method, "/api/status")
    assert response.status_code == 405
    assert "GET" in response.headers["Allow"]


@pytest.mark.parametrize("path", ["/api/nope", "/api/status/", "/API/STATUS"])
def test_unknown_address_gives_404(client, path):
    assert client.request("GET", path).status_code == 404


@pytest.mark.xfail(reason="BUG-003: HEAD is refused", strict=True, raises=AssertionError)
def test_head_is_allowed(client):
    assert client.request("HEAD", "/api/status").status_code == 200


# The report


@pytest.mark.parametrize("rule", rules.ALL_RULES)
def test_live_report_follows_the_rule(rule, live_report):
    assert rule(live_report) == []


def test_checks_are_still_running(live_report):
    assert live_report["stale"] is False


# Is the report true? Open the sites ourselves and compare.


def test_sites_called_up_really_open(live_report):
    wrong = [s["url"] for s in live_report["sites"] if s["status"] == "up" and not opens(s["url"])]
    assert wrong == []


@pytest.mark.xfail(reason="BUG-001: the portfolio is called down, but it works", strict=True, raises=AssertionError)
def test_pages_called_down_really_fail(live_report):
    site_urls = {site["name"]: site["url"] for site in live_report["sites"]}
    down = [site_urls[i["site"]] + i["page"] for i in live_report["incidents"] if i["end"] is None]
    wrong = [url for url in down if opens(url)]
    assert wrong == []


@pytest.mark.xfail(reason="BUG-002: working links are called broken", strict=True, raises=AssertionError)
def test_links_called_broken_really_fail(live_report):
    broken = [link["url"] for site in live_report["sites"] for link in site["links"]["broken"]]
    wrong = [url for url in broken if opens(url)]
    assert wrong == []
