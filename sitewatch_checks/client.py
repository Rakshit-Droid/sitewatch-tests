"""Talks to the SiteWatch API."""

import requests

TIMEOUT_SECONDS = 15


class SiteWatchError(Exception):
    """SiteWatch could not be reached, or its answer could not be used."""


class SiteWatchClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "sitewatch-tests/1.0"

    def request(self, method, path):
        """Send one request and return the raw response, whatever its status."""
        try:
            return self.session.request(method, self.base_url + path, timeout=TIMEOUT_SECONDS)
        except requests.RequestException as error:
            raise SiteWatchError(f"{method} {path} got no answer: {error}") from error

    def get_report(self):
        """Return the status report as a dictionary."""
        response = self.request("GET", "/api/status")
        if response.status_code != 200:
            raise SiteWatchError(f"/api/status answered {response.status_code}")
        try:
            return response.json()
        except ValueError as error:
            raise SiteWatchError("/api/status did not return JSON") from error
