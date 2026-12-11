<img src="docs/assets/icon.svg" alt="" width="96" align="right">

# claude-setup

[![CI](https://github.com/MuhammadAbdullah95/claude-setup/actions/workflows/ci.yml/badge.svg)](https://github.com/MuhammadAbdullah95/claude-setup/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**A Claude Code setup for building real software with AI, responsibly.** Plans approved before code, small reviewed steps, two reviewer agents on every change, and guardrails enforced by hooks and permission rules wherever they can be.

It comes from daily use on a production project with money, tax and multi-tenant data, made stack-neutral so it fits any new project.

![The starter-kit guardrails blocking non-English text, a vague commit message, a secret file and a registry token, then accepting a proper commit. Real output from a test repository.](docs/assets/demo.gif)

<sub>Real output, recorded from a test repository set up with the starter kit.</sub>

## What you get

| Part | What it does |
|---|---|
| `domain-reviewer` agent | Reviews each change against *your* project's rules (`AGENTS.md`, `REVIEW.md`, `.claude/rules/`): money, statuses, tenant walls, approvals, scope |
| `security-reviewer` agent | OWASP-based review: access control, IDOR, input, secrets, personal data, webhooks, files, CI |
| `new-project` skill | Sets up a repository with the starter kit below, asking a few questions and never overwriting a file |
| `plan-milestone` skill | Writes a milestone task list for approval: small tasks, waves that run in parallel, open questions with recommendations |
| `ship-task` skill | Takes one task from branch to merged pull request, with both reviewers before the pull request |
| `record-decision` skill | Logs a decision the moment it is made and updates every document it touches |
| Format hook | Formats each edited file with Prettier, Ruff or gofmt, whichever the project has |
| Type-check hook | Runs the project's `check-types` script before Claude finishes, and sends errors back once |

**Starter kit** (copied by `new-project`): `AGENTS.md` with a phase gate and domain invariants, `CLAUDE.md`, `REVIEW.md`, `.claude/settings.json` with deny and ask rules, git hooks (English-only text, commit format, no secret files), test rules, and a decision log.

## How the workflow fits together

```mermaid
flowchart LR
    A[new-project] --> B[Discovery:<br/>rules into AGENTS.md]
    B --> C[plan-milestone]
    C --> D{Owner approves<br/>task list}
    D --> E[ship-task:<br/>branch + tests]
    E --> F[domain-reviewer +<br/>security-reviewer]
    F -->|findings| E
    F --> G[Pull request + CI]
    G --> H[Merge, tell owner]
    H --> E
    C -.questions.-> I[record-decision]
```

## Quick start

```
/plugin marketplace add MuhammadAbdullah95/claude-setup
/plugin install dev-workflow@claude-setup
```

Then, in a new or empty repository, ask Claude: **"set up this project"** (or run `/dev-workflow:new-project`).

Two one-time steps per project:

```
git config core.hooksPath .githooks                                      # turn on the git hooks
mkdir -p ~/.claude/dev-workflow && pwd -P >> ~/.claude/dev-workflow/trusted-projects   # turn on the format and type-check hooks
```

The second line matters: those hooks run tools from the project itself, so they stay off until you trust it. Only trust projects whose code you trust.

**The guardrails lower risk; they are not a sandbox.** For real enforcement, also turn on Claude Code's sandbox and a server-side secret scan. [SECURITY.md](SECURITY.md) lists what is and is not covered.

## See it on a project

[`examples/bookstore/`](examples/bookstore/) is a made-up online bookstore after one milestone: a filled `AGENTS.md`, path rules for money and migrations, a project skill, an approved task list, and [what the two reviewers found on one task](examples/bookstore/reviews/M1-3-review.md).

## Why it works this way

Read [PHILOSOPHY.md](PHILOSOPHY.md): plan before code, small steps, rules written once, two reviewers before any human, guardrails as code, decisions recorded, evidence over claims, and the human stays the owner.

## Requirements

- Claude Code 2.1.324 or later (needed for the pinned marketplace in the starter kit)
- `python3` (git hooks and hook helpers use only the standard library)
- `git`

## Contributing and security

Issues and pull requests are welcome: [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems privately: [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Muhammad Abdullah
