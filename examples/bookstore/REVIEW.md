# Review checklist

## Blockers

- **Money:** a float anywhere in money code; a total recomputed for a placed order; a payment that could be captured twice.
- **Stock:** a path where stock can go below zero, or reservation and order in separate transactions.
- **Shop walls:** a query not scoped to the partner shop, or an endpoint without a cross-shop test.
- **Approvals:** a refund above 100.00 without a second approver, or the requester approving their own refund.
- **History:** an order event edited or deleted.
- **API:** a breaking change inside `/api/v1`, or a state-changing endpoint without `Idempotency-Key`.
- **Scope:** work outside the approved milestone task list.

## Should fix

- Rules without tests; settings missing from `.env.example`; a decision not in the decision log.
