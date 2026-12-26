# BUG-001: SiteWatch says the portfolio is down, but it works

- **Severity:** High. Telling people whether a site works is SiteWatch's main job.
- **Status:** Fixed on 26 December 2026. SiteWatch no longer checks the three redirect pages.
- **Found:** 26 December 2026
- **Test:** `test_pages_called_down_really_fail`

## Steps

1. Open https://sitewatch.rakshit-raj.workers.dev/api/status
2. Find the site with the id `portfolio`, and its open incident.
3. Open the page named in the incident: https://portfolio-website-iota-six-39.vercel.app/about/

## Expected

A site is called down only when visitors can't use it.

## Actual

- `status` is `down`, with the reason "opened, but the expected content was missing".
- The incident started on 9 December 2026 at 10:25 UTC and is still open.
- `/about/` answers 200 and sends visitors to `/#about`, which works.

## Cause

SiteWatch looks for fixed text in each page. The portfolio was redesigned on 9 December, and three pages became redirects with new titles:

| Page | Text SiteWatch looks for | Title now |
|---|---|---|
| `/projects/` | `<title>Projects \|` | `Redirecting to: /#work` |
| `/about/` | `<title>About \|` | `Redirecting to: /#about` |
| `/contact/` | `<title>Contact \|` | `Redirecting to: /#contact` |

## Suggested fix

Remove the three redirect pages from `src/targets.ts`, or update the text to look for. When a site is redesigned, update SiteWatch as part of the same work.
