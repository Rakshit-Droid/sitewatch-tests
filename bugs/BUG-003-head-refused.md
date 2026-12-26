# BUG-003: HEAD requests are refused

- **Severity:** Low. The page doesn't use HEAD, but link checkers and monitors often do.
- **Status:** Open
- **Found:** 26 December 2026
- **Test:** `test_head_is_allowed`

## Steps

```
curl -I https://sitewatch.rakshit-raj.workers.dev/api/status
```

## Expected

200 with the same headers as GET and no body. The HTTP standard (RFC 9110, section 9.1) says general-purpose servers must support both GET and HEAD.

## Actual

405, with `Allow: GET`.

## Cause

`src/index.ts` refuses every method except GET.

## Suggested fix

Allow HEAD as well, and return `Allow: GET, HEAD` when refusing other methods.
