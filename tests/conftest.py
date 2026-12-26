"""Fixtures: things pytest prepares and hands to the tests that ask for them."""

import json
import os
from pathlib import Path

import pytest

from sitewatch_checks.client import SiteWatchClient

DEFAULT_URL = "https://sitewatch.rakshit-raj.workers.dev"


@pytest.fixture
def report():
    """A made-up report that follows every rule. Each test gets its own fresh copy."""
    path = Path(__file__).parent / "healthy_report.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def client():
    return SiteWatchClient(os.environ.get("SITEWATCH_URL", DEFAULT_URL))


@pytest.fixture(scope="session")
def live_report(client):
    """The real report, fetched once and shared by all live tests."""
    return client.get_report()
