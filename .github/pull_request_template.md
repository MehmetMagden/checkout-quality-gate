## Summary
- What changed and why (link to plan day / risk ID, e.g., R-01, R-02, R-08).

## Key Decisions & Trade-offs
- Why this approach was chosen over alternatives (isolation, solo-maintainability, strict vs. loose assertions).

## Verification
- `ruff check .`
- `mypy .`
- `pytest tests/api -n 4 -v` (include pass/xfail counts and duration)

## Known Gaps / Follow-ups
- Documented SUT defects, accepted gaps (`docs/accepted_gaps.md`), or deferred wiring (e.g., MailCatcher).

## Hygiene Checklist
- [ ] No `.auth/` or `storage_state*.json` files tracked in git
- [ ] Test data isolated per user/worker (`w{worker_id}-{uuid8}`)
- [ ] Ready for squash/merge