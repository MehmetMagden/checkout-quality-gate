# Test Strategy

## Selector Policy
- Prefer user-facing and resilient locators (`get_by_role`, `get_by_label`, `get_by_placeholder`, `get_by_text`, or explicit `data-testid` attributes).
- Avoid brittle CSS class chains, index-based selectors, and deeply nested XPath expressions.
- Keep locator definitions inside page objects rather than scattering raw selectors across test files.