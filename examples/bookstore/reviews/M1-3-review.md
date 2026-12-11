# Review of task M1-3 (Checkout)

Both reviewer agents ran on the diff before the pull request was opened. This is what they found and what happened to each finding.

## domain-reviewer

| # | Finding | Severity | Outcome |
|---|---|---|---|
| 1 | `checkout.use-case.ts`: stock is reserved in one transaction and the order inserted in a second one. If the second fails, the stock stays reserved for 15 minutes with no order. Breaks AGENTS.md section 4, "Reserving stock and placing the order happen in one transaction". | blocker | Fixed: both now run in one transaction; a database test forces the insert to fail and checks the stock is untouched. |
| 2 | `order-total.ts`: rounds each line, then sums. Decision 2026-01-14 says round once on the total. | blocker | Fixed: rounding moved to the total; a test with three lines of 3.335 shows the difference. |
| 3 | The order stores the price but not the price-setting version, so an old total cannot be recomputed. | should fix | Fixed: `price_version_id` added to the order. |

## security-reviewer

| # | Finding | Severity | Outcome |
|---|---|---|---|
| 1 | `POST /api/v1/orders` takes `shopId` from the request body and does not check that the caller may order from that shop's private catalogue (IDOR, OWASP A01). | blocker | Fixed: the shop comes from the catalogue item, and the use case checks the item is public or the caller belongs to the shop; API test added. |
| 2 | No upper limit on cart lines; a request with 100,000 lines is accepted (unbounded input, ASVS 13.1). | should fix | Fixed: at most 100 lines, documented in OpenAPI. |
| 3 | The idempotency key is stored per user, not per user and endpoint, so a key reused on another endpoint returns the wrong stored response. | should fix | Fixed: the key is scoped to user, method and path. |

## Result

Six findings, six fixed, before any human review. CI passed; the pull request was merged by the agent, and the owner was told in three lines.
