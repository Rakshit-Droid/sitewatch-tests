"""Rules that every SiteWatch report must follow.

Each function takes a report and returns a list of problems.
An empty list means the report follows the rule.

All times in a report are in milliseconds.
"""

MINUTE = 60_000
DAY = 24 * 60 * MINUTE

# SiteWatch promises to call its results old after 11 minutes without a check.
STALE_AFTER = 11 * MINUTE

REPORT_FIELDS = ["now", "every", "lastRun", "stale", "ownProblem", "sites", "incidents"]
SITE_FIELDS = ["id", "name", "url", "status", "since", "checkedAt", "ms", "reason", "checks", "links"]
STATUSES = ["new", "up", "suspect", "down", "recovering"]


def check_fields(report):
    """The report and every site in it have all their fields."""
    problems = [f"report has no '{field}'" for field in REPORT_FIELDS if field not in report]
    for site in report.get("sites", []):
        for field in SITE_FIELDS:
            if field not in site:
                problems.append(f"site {site.get('id', '?')} has no '{field}'")
    return problems


def check_stale(report):
    """Old results are called old, and fresh results are not."""
    last_run = report["lastRun"]
    is_old = last_run is None or report["now"] - last_run > STALE_AFTER
    if report["stale"] != is_old:
        return [f"stale is {report['stale']} but should be {is_old}"]
    return []


def check_sites(report):
    """A site's status agrees with its response time and its reason."""
    problems = []
    for site in report["sites"]:
        name, status = site["id"], site["status"]
        if status not in STATUSES:
            problems.append(f"{name}: unknown status '{status}'")
        if status == "up" and site["ms"] is None:
            problems.append(f"{name}: up, but has no response time")
        if status == "up" and site["reason"] is not None:
            problems.append(f"{name}: up, but gives a reason for failing")
        if status in ("suspect", "down") and not site["reason"]:
            problems.append(f"{name}: {status}, but gives no reason")
        if status in ("suspect", "down") and site["ms"] is not None:
            problems.append(f"{name}: {status}, but has a response time")
    return problems


def check_incidents(report):
    """A site that is down has one open incident. A working site has none."""
    problems = []
    for incident in report["incidents"]:
        if incident["end"] is not None and incident["end"] <= incident["start"]:
            problems.append(f"{incident['site']}: incident ends before it starts")
    for site in report["sites"]:
        still_open = [i for i in report["incidents"] if i["site"] == site["name"] and i["end"] is None]
        expected = 1 if site["status"] in ("down", "recovering") else 0
        if len(still_open) != expected:
            problems.append(f"{site['id']}: {site['status']}, but has {len(still_open)} open incidents")
        elif site["status"] == "down" and still_open[0]["start"] != site["since"]:
            problems.append(f"{site['id']}: down time and incident start do not match")
    return problems


def check_history(report):
    """The last 24 hours are in order, and only passed checks have a response time."""
    problems = []
    for site in report["sites"]:
        name = site["id"]
        times = [check[0] for check in site["checks"]]
        if times != sorted(set(times)):
            problems.append(f"{name}: checks are out of order or repeated")
        for at, passed, ms in site["checks"]:
            if not report["now"] - DAY < at <= report["now"]:
                problems.append(f"{name}: check at {at} is outside the last 24 hours")
            if bool(passed) != (ms is not None):
                problems.append(f"{name}: check at {at} has the wrong response time")
    return problems


ALL_RULES = [check_fields, check_stale, check_sites, check_incidents, check_history]
