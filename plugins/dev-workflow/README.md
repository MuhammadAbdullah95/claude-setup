# dev-workflow

A Claude Code plugin for building real software with AI responsibly: plans approved before code, one task per pull request, two read-only reviewer agents (domain and security) on every change, decisions recorded as they are made, and a starter kit that puts guardrails into any new repository.

- **Agents:** `domain-reviewer`, `security-reviewer`
- **Skills:** `new-project`, `plan-milestone`, `ship-task`, `record-decision`
- **Hooks:** format each edited file (Prettier, Ruff or gofmt) and run the project's type check before finishing. Both run only in projects listed in `~/.claude/dev-workflow/trusted-projects`.
- **Starter kit for parallel agents:** `scripts/heavy-run` (one heavy job at a time across all your projects, low priority, 2 to 4 test workers, stall warnings) and `scripts/test-db` (one shared in-memory PostgreSQL server, one database per test worker).

Setup, the workflow diagram, a worked example and the security model are in the [repository README](https://github.com/MuhammadAbdullah95/claude-setup#readme).
