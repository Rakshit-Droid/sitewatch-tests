# BUG-002: Working links are called broken

- **Severity:** Medium. The public page shows wrong information, but no alert is sent for links.
- **Status:** Open
- **Found:** 26 December 2026
- **Test:** `test_links_called_broken_really_fail`

## Steps

1. Open https://sitewatch.rakshit-raj.workers.dev/api/status
2. Look at `links.broken` for the site with the id `portfolio`.
3. Open each link listed there.

## Expected

Only links that don't work are listed.

## Actual

Two links are listed, and both answer 200:

- https://ledger-match.rakshit-raj.workers.dev/
- https://sitewatch.rakshit-raj.workers.dev/

## Likely cause (not confirmed)

SiteWatch calls a link broken only when it gets a 404 or 410. Both links are on the same `workers.dev` address as SiteWatch itself, and no other link is affected. Cloudflare may be refusing requests from one Worker to another on the same address. The status SiteWatch received is saved in its database, so that is the first thing to check.

## Suggested fix

After confirming the cause, call links on SiteWatch's own `workers.dev` address "unclear" and not "broken", or connect to those Workers with a service binding.
