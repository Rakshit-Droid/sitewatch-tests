"""Tests the rules themselves, without the internet.

A rule that never complains is useless, so each test breaks a good report
in one way and expects the right rule to notice.
"""

import pytest

from sitewatch_checks import rules

SHOP, BLOG = 0, 1  # positions in healthy_report.json: Shop is up, Blog is down


@pytest.mark.parametrize("rule", rules.ALL_RULES)
def test_a_good_report_has_no_problems(rule, report):
    assert rule(report) == []


# Missing fields


def test_missing_report_field_is_found(report):
    del report["lastRun"]
    assert rules.check_fields(report) == ["report has no 'lastRun'"]


def test_missing_site_field_is_found(report):
    del report["sites"][SHOP]["ms"]
    assert rules.check_fields(report) == ["site shop has no 'ms'"]


# Old results: test just before, exactly on and just after the 11-minute limit


@pytest.mark.parametrize(
    "age, should_be_stale",
    [
        (0, False),
        (11 * rules.MINUTE - 1, False),
        (11 * rules.MINUTE, False),
        (11 * rules.MINUTE + 1, True),
    ],
)
def test_stale_limit(report, age, should_be_stale):
    report["lastRun"] = report["now"] - age

    report["stale"] = should_be_stale
    assert rules.check_stale(report) == []

    report["stale"] = not should_be_stale
    assert len(rules.check_stale(report)) == 1


def test_never_checked_must_be_stale(report):
    report["lastRun"] = None
    assert rules.check_stale(report) == ["stale is False but should be True"]


# Site status


@pytest.mark.parametrize(
    "site, field, bad_value, expected",
    [
        (SHOP, "status", "sleeping", "shop: unknown status 'sleeping'"),
        (SHOP, "ms", None, "shop: up, but has no response time"),
        (SHOP, "reason", "answered 500", "shop: up, but gives a reason for failing"),
        (BLOG, "reason", None, "blog: down, but gives no reason"),
        (BLOG, "ms", 80, "blog: down, but has a response time"),
    ],
)
def test_wrong_site_details_are_found(report, site, field, bad_value, expected):
    report["sites"][site][field] = bad_value
    assert rules.check_sites(report) == [expected]


# Incidents


def test_down_site_without_incident_is_found(report):
    report["incidents"] = []
    assert rules.check_incidents(report) == ["blog: down, but has 0 open incidents"]


def test_working_site_with_open_incident_is_found(report):
    report["incidents"][1]["end"] = None
    assert rules.check_incidents(report) == ["shop: up, but has 1 open incidents"]


def test_recovering_site_keeps_its_incident_open(report):
    report["sites"][BLOG]["status"] = "recovering"
    assert rules.check_incidents(report) == []


def test_wrong_incident_start_is_found(report):
    report["incidents"][0]["start"] += rules.MINUTE
    assert rules.check_incidents(report) == ["blog: down time and incident start do not match"]


def test_incident_that_ends_before_it_starts_is_found(report):
    report["incidents"][1]["end"] = report["incidents"][1]["start"] - 1
    assert rules.check_incidents(report) == ["Shop: incident ends before it starts"]


# History


def test_repeated_check_is_found(report):
    checks = report["sites"][SHOP]["checks"]
    checks.append(checks[-1])
    assert rules.check_history(report) == ["shop: checks are out of order or repeated"]


def test_checks_in_the_wrong_order_are_found(report):
    report["sites"][SHOP]["checks"].reverse()
    assert rules.check_history(report) == ["shop: checks are out of order or repeated"]


def test_failed_check_with_response_time_is_found(report):
    report["sites"][BLOG]["checks"][-1][2] = 50
    assert len(rules.check_history(report)) == 1


@pytest.mark.parametrize("move", [-rules.DAY, 2 * rules.MINUTE], ids=["too old", "in the future"])
def test_check_outside_the_last_day_is_found(report, move):
    check = report["sites"][SHOP]["checks"][0 if move < 0 else -1]
    check[0] += move
    problems = rules.check_history(report)
    assert len(problems) == 1
    assert "outside the last 24 hours" in problems[0]
