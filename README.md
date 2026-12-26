# SiteWatch tests

Automated tests in Python for [SiteWatch](https://sitewatch.rakshit-raj.workers.dev), my tool that checks my websites every five minutes and shows the results on a public page.

SiteWatch tells people whether a site works. These tests check whether SiteWatch is telling the truth.

## What they found

| Bug | Severity | Status |
|---|---|---|
| [SiteWatch says my portfolio is down, but it works](bugs/BUG-001-false-outage.md) | High | Fixed |
| [Working links are called broken](bugs/BUG-002-false-broken-links.md) | Medium | Open |
| [HEAD requests are refused](bugs/BUG-003-head-refused.md) | Low | Open |

The first one had been showing on the public page for 17 days. SiteWatch's own tests all use made-up sites, so they couldn't see it.

## What is tested

| Area | Examples | Internet needed |
|---|---|---|
| Rules | Old results are called old. A site that is down has one open incident. | No |
| Client | Server errors, answers that aren't JSON, no answer at all | No |
| API | Status codes, headers, methods that must be refused | Yes |
| Truth | Opens each site and link itself, then compares with SiteWatch's answer | Yes |

The rules are used twice: on broken reports, to prove that they notice problems, and on the real report.

## Run them

Needs Python 3.14.

```
python -m venv .venv
.venv\Scripts\activate          # on Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt

pytest -m "not live"            # without the internet
pytest -m live                  # against the real SiteWatch
```

Set `SITEWATCH_URL` to test another copy, such as one on your own computer.

## Decisions

- **Known bugs are marked "expected to fail".** The run stays green, and pytest complains as soon as a bug is fixed, so the mark can't be forgotten.
- **Live tests run apart from the others.** A network problem shouldn't look like a mistake in the code.
- **The 11-minute limit is tested just before, exactly on and just after,** because limits are where mistakes hide.

## Limits

- The live tests see one moment. They can't prove that SiteWatch was right yesterday.
- A page counts as working if it answers without an error. The tests don't look at what is on it.
- The web page itself is not tested, only the API behind it.

Built with Claude Code.
