# AGENTS.md: Pagewise

Shared context and rules for every AI coding agent and every person working in this repository. `CLAUDE.md` imports this file, so it is the single source of truth.

## 1. Current phase

**Phase: Build.** Discovery finished on 2026-01-12.

**Step now: M1 Orders** (`docs/milestones/m1-orders.md`, approved 2026-01-14).

Before each milestone, its task list goes to the owner for approval in `docs/milestones/`. Until it is approved, agents must NOT write that milestone's code, add its dependencies, or change infrastructure for it.

## 2. Language rule

Everything written to this repository is in English. Only exception: user-facing strings in `locales/`. Enforced by `.githooks/guardrails.py`.

## 3. The product in brief

Pagewise sells new and second-hand books online to readers in one country, from its own stock and from partner shops.

- **Users:** readers, partner shops, Pagewise staff (support, warehouse, finance).
- **Surfaces:** web shop, staff console, public API for partner shops.
- **Out of scope:** e-books, subscriptions, international shipping.

## 4. Domain invariants (non-negotiable)

- **Money is exact:** integer cents (`bigint`, `_cents` suffix), never floating point. Prices, discounts and tax are versioned settings with effective dates; any past order total can be recomputed from what was stored.
- **An order's total is frozen at checkout.** Later price changes never change a placed order. A correction is a refund or a new charge, never an edit.
- **Stock never goes below zero.** Reserving stock and placing the order happen in one transaction.
- **Each payment is captured exactly once** (unique key plus an idempotency key from the client).
- **Partner shops see only their own orders and stock.** Every query is scoped to the shop; row-level security is the second wall.
- **Refunds above 100.00 need a second person's approval**, and the person who asks cannot approve.
- **Order history is append-only:** status changes are new events, never edits.
- **Every outside company** (payments, email, couriers) sits behind one interface with a fake provider until the real one is chosen.

## 5. Architecture and stack (approved 2026-01-12)

- Modular monolith: TypeScript, NestJS, PostgreSQL with plain SQL migrations, a job queue in PostgreSQL.
- Web shop and staff console: Next.js.
- Stack rule: follow the choice most teams make, unless it has a specific problem for our needs.

## 6. Working rules

- Answer first, in plain words. For a decision: the problem, the options, a recommendation.
- Stay inside the current milestone. Ask instead of guessing.
- Never read, print or commit secrets. Only fake data in tests.
- One task, one branch (`<type>/<module>/<task>`), one pull request, after CI passes. Never force-push or skip hooks.
- Run `domain-reviewer` and `security-reviewer` before each pull request and fix every finding.
- The agent merges backend pull requests after both reviewers and CI pass, and tells the owner after each merge. Frontend pull requests go to the owner.

## 7. Context management

- Path rules in `.claude/rules/`; the project recipe `add-endpoint` in `.claude/skills/`; reviewers and workflow skills from the `dev-workflow` plugin.
- Record every decision in `docs/00-decision-log.md` the moment it is made.

## 8. Decisions

| Document | What it settles |
|---|---|
| `docs/00-decision-log.md` | Every decision, dated |
| `docs/milestones/m1-orders.md` | M1 task list |
