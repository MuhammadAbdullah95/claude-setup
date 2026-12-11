# Worked example: Pagewise (a made-up online bookstore)

Pagewise is a fictional project. It shows what a repository looks like after `new-project` has run and the team has worked through one milestone with `plan-milestone` and `ship-task`. Copy the parts that fit your project and rewrite them for your domain.

| File | What it shows |
|---|---|
| [`AGENTS.md`](AGENTS.md) | The starter `AGENTS.md`, filled in: phase gate, domain invariants, stack, working rules |
| [`REVIEW.md`](REVIEW.md) | A review checklist tuned to the domain |
| [`.claude/rules/money.md`](.claude/rules/money.md) | A path-scoped rule: loads only when money code is edited |
| [`.claude/rules/migrations.md`](.claude/rules/migrations.md) | A path-scoped rule for database migrations |
| [`.claude/skills/add-endpoint/`](.claude/skills/add-endpoint/SKILL.md) | A project-only skill: the recipe for the most common change |
| [`docs/00-decision-log.md`](docs/00-decision-log.md) | Decisions recorded the moment they were made |
| [`docs/milestones/m1-orders.md`](docs/milestones/m1-orders.md) | A milestone task list, approved before any code |
| [`reviews/M1-3-review.md`](reviews/M1-3-review.md) | What the two reviewer agents found on one task, and how each finding was handled |

## The flow it went through

1. `new-project` copied the starter files and asked for the name, purpose, stack status and merge rule.
2. Discovery: the team wrote the domain rules into `AGENTS.md` section 4 and chose the stack (decision log, 2026-01-12).
3. `plan-milestone` wrote `m1-orders.md` with five tasks and two questions; the owner answered both, and `record-decision` logged the answers.
4. `ship-task` took task M1-3 from branch to pull request; both reviewers ran before the pull request was opened (`reviews/M1-3-review.md`).
