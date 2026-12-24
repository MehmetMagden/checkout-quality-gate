New-Item -ItemType Directory -Force -Path docs | Out-Null
@'
# Accepted Gaps & Deferred Risks

This file tracks intentional scope boundaries, unattached external services,
and confirmed SUT defects so they remain visible instead of being hidden by
weakened assertions.

## Unattached Infrastructure
- **MailCatcher (email verification):** Live MailCatcher service is not wired
  into the local OWASP Juice Shop test harness yet; email-dependent flows are
  deferred/accepted as a known gap.

## Confirmed SUT Defects
- **R-08 (Duplicate checkout idempotency):** Repeating checkout on the same
  basket can return HTTP 200 with a new `orderConfirmation` instead of
  rejecting or returning the existing order. Tracked via `strict=True` `xfail`.

## Deferred Risks (Week 3 Schedule)
- **R-04, R-05, R-06, R-07, R-09:** Not yet covered as of Day 11; scheduled for
  subsequent Week 3 sessions and API/UI depth work.
'@ | Set-Content -Encoding utf8 docs\accepted_gaps.md