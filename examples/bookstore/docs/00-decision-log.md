# Decision log

| Date | Decision |
|---|---|
| 2026-01-05 | Project started with the dev-workflow starter kit. English-only files; translations in `locales/`. |
| 2026-01-12 | Stack approved: TypeScript, NestJS, PostgreSQL, Next.js. The most common choice for a small team; nothing in the domain needs more. |
| 2026-01-12 | Money in integer cents (`bigint`), never floating point. |
| 2026-01-14 | M1 task list approved. |
| 2026-01-14 | Q-1 answered: round once, half up, on the order total (not per line), because the shop's receipts show one rounded total. |
| 2026-01-14 | Q-2 answered: a reservation holds stock for 15 minutes; an unpaid reservation is released by a job, not at the next read. |
