# M1 Orders: task list

**Status:** Approved 2026-01-14.
**Done when:** a reader can put books in a cart, check out, pay with the fake payment provider, and see the order; a partner shop sees only its own orders.

## Answer first

- Five tasks, in two waves; wave 1 tasks run in parallel.
- Money and stock rules come before the endpoints that use them.
- No new tools: the job queue already in the stack handles reservation expiry.

## Tasks

| # | Task and branch | Delivers | Needs | Done when |
|---|---|---|---|---|
| 1 | Price rules (`feat/orders/M1-1`) | Cart total from versioned prices, discounts and tax, in cents | – | Unit tests for rounding, discounts and tax versions pass |
| 2 | Stock reservations (`feat/stock/M1-2`) | Reserve and release stock in one transaction; expiry job | – | Database test: two parallel reservations for the last copy, one wins |
| 3 | Checkout (`feat/orders/M1-3`) | `POST /api/v1/orders`: freezes the total, reserves stock, records the first event | 1, 2 | API test incl. idempotent retry and a cross-shop request that fails |
| 4 | Payment capture (`feat/payments/M1-4`) | Fake provider; capture exactly once | 3 | Database test: a second capture of the same payment is refused |
| 5 | Order history (`feat/orders/M1-5`) | `GET /api/v1/orders/{id}` with events, for the reader and the shop | 3 | Shop A cannot read shop B's order |

## Rules set in this milestone

- Rounding: once, half up, on the total (Q-1).
- Reservation hold: 15 minutes (Q-2).

## Left for later

- Refunds and their approval (M2).
- Real payment provider (before launch).

## Questions

- Q-1: Round per line or once on the total? **Decided on 2026-01-14: once on the total.**
- Q-2: How long does a reservation hold stock? **Decided on 2026-01-14: 15 minutes.**

## Decisions

| # | Decision | Date |
|---|---|---|
| 1 | Round once, half up, on the order total | 2026-01-14 |
| 2 | Reservation hold 15 minutes, released by a job | 2026-01-14 |
