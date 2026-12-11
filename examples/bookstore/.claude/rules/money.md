---
paths:
  - 'src/modules/payments/**'
  - 'src/modules/orders/**/pricing*'
  - 'src/modules/refunds/**'
---

# Money rules

- Amounts are `bigint` cents in the database and `bigint` in TypeScript. Never `number` for money, never floating point, never `toFixed`.
- Rounding happens once, at the end, with the rule in `docs/00-decision-log.md` (2026-01-14: half up on the order total).
- Prices, discounts and tax rates are read from versioned settings for the order's checkout time. Store the setting version on the order.
- A placed order's total is never recomputed. Corrections are refunds or new charges.
- Payment capture and refund calls carry an idempotency key, and a unique key in the database stops a second capture.
- Write the tests first: each rule above gets a test that fails without it.
