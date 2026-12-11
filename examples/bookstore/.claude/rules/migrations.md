---
paths:
  - 'migrations/**'
---

# Migration rules

- Plain SQL, one file per change, never edit a merged migration.
- Schema-qualified names (`orders.orders`); `uuid` keys; times as `timestamptz` with an `_at` suffix; money as `bigint` with a `_cents` suffix and a `CHECK (... >= 0)`.
- Every table that holds shop data has row-level security on, with a policy that uses the current shop.
- Append-only tables (`orders.order_events`) grant the app `INSERT` and `SELECT` only.
- A breaking change is split into steps: add, move data, switch code, remove later.
- Each migration has a database test for its constraints.
