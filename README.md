<div align="center">

<img src="docs/assets/icon.svg" alt="dev-workflow icon: a shield with a check mark beside a git branch" width="120">

# claude-setup

**Build real software with Claude Code, fast and responsibly.**

Plans approved before code · two reviewer agents on every change · guardrails as code

[![CI](https://github.com/MuhammadAbdullah95/claude-setup/actions/workflows/ci.yml/badge.svg)](https://github.com/MuhammadAbdullah95/claude-setup/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/MuhammadAbdullah95/claude-setup?color=34d399&label=release)](https://github.com/MuhammadAbdullah95/claude-setup/releases) [![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-6366f1)](https://code.claude.com/docs/en/plugins) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![PRs welcome](https://img.shields.io/badge/PRs-welcome-34d399.svg)](CONTRIBUTING.md)

[Quick start](#-quick-start) · [What you get](#-what-you-get) · [How it works](#-how-it-works) · [Example](#-see-it-on-a-project) · [Philosophy](PHILOSOPHY.md) · [Security](SECURITY.md)

<br>

<img src="docs/assets/demo.gif" alt="The starter-kit guardrails blocking non-English text, a vague commit message, a secret file and a registry token, then accepting a proper commit." width="820">

<sub>Real output, recorded from a test repository set up with the starter kit.</sub>

</div>

---

## 💡 Why

AI writes code fast. Without rules, it also writes the wrong thing fast: code for a misunderstood requirement, a secret in a commit, a money bug nobody reviewed.

This setup comes from daily use on a production platform with money, tax and multi-tenant data. It is stack-neutral, so it fits any new project.

| Without it | With it |
|---|---|
| The agent starts coding from a one-line request | A task list is approved first; open questions go to the owner with a recommendation |
| One huge change, skimmed and approved | One task, one branch, one pull request that is actually read |
| "Please don't commit secrets" | A git hook refuses the commit |
| Review happens when a person finds time | Two reviewer agents check every change before any person does |
| "Why does it round that way?" | A dated line in the decision log answers it |

## 🚀 Quick start

```text
/plugin marketplace add MuhammadAbdullah95/claude-setup
/plugin install dev-workflow@claude-setup
```

Then, in a new or empty repository, ask Claude: **"set up this project"** (or run `/dev-workflow:new-project`).

<details>
<summary><b>Two one-time steps per project</b> (click to open)</summary>

<br>

```bash
# Turn on the git hooks (commit format, English-only text, no secret files)
git config core.hooksPath .githooks

# Trust this project for the format and type-check hooks
mkdir -p ~/.claude/dev-workflow && pwd -P >> ~/.claude/dev-workflow/trusted-projects
```

The second step matters: those hooks run tools from the project itself (`node_modules`, `.venv`, `package.json` scripts), so they stay off until you trust it. The list lives outside every repository, so a repository you clone can never trust itself.

</details>

> [!IMPORTANT]
> The guardrails lower risk; they are not a sandbox. For real enforcement, also turn on Claude Code's sandbox and a server-side secret scan. [SECURITY.md](SECURITY.md) lists exactly what is and is not covered.

## 📦 What you get

### Agents

<details>
<summary><b>🧭 domain-reviewer</b>: checks each change against <i>your</i> project's rules</summary>

<br>

Reads `AGENTS.md`, `REVIEW.md`, the matching `.claude/rules/` and the approved task list, then reviews the diff for:

- **Scope:** nothing outside the approved task
- **Money:** exact minor units, balanced ledger entries, reversals instead of edits, no double settlement
- **Statuses:** only allowed transitions, append-only history
- **Tenant walls:** every query scoped, a cross-tenant test for every endpoint
- **Approvals, idempotency, module boundaries, settings instead of constants, recorded decisions**

Each finding comes with the file and line, the rule it breaks (quoted), a failing scenario, and the fix.

</details>

<details>
<summary><b>🛡️ security-reviewer</b>: an OWASP-based review of every change</summary>

<br>

Access control and IDOR, token checks, input validation, injection, personal data in logs, webhook signatures and SSRF, file uploads, secrets, dependency pinning, CI permissions, and unbounded input. Every finding is marked **blocker** or **should fix**, with an attack scenario.

Both reviewers are **read-only**: no shell, no edits.

</details>

### Skills

| Skill | What it does |
|---|---|
| `new-project` | Sets up a repository with the starter kit, asking a few questions and never overwriting a file |
| `plan-milestone` | Writes a milestone task list for approval: small tasks, waves that run in parallel, questions with recommendations |
| `ship-task` | Takes one task from branch to merged pull request, with both reviewers before the pull request |
| `record-decision` | Logs a decision the moment it is made and updates every document it touches |

### Hooks

| Hook | What it does |
|---|---|
| Format | Formats each edited file with Prettier, Ruff or gofmt, whichever the project has |
| Type check | Runs the project's `check-types` script before Claude finishes, and sends errors back once |

<details>
<summary><b>📁 The starter kit</b>: the files <code>new-project</code> adds to your repository</summary>

<br>

```text
your-project/
├── AGENTS.md                  # phase gate, domain invariants, working rules (the source of truth)
├── CLAUDE.md                  # imports AGENTS.md, plus Claude Code notes
├── REVIEW.md                  # blocker and should-fix checklist
├── .claude/
│   ├── settings.json          # deny and ask rules, the language hook, the pinned plugin
│   └── rules/
│       ├── tests.md           # loads only when test files change
│       └── testing-resources.md  # one heavy job at a time, shared test database
├── .githooks/                 # pre-commit and commit-msg, run by guardrails.py
├── scripts/
│   ├── heavy-run              # one heavy job at a time, low priority, 2-4 workers, stall warning
│   └── test-db                # one shared in-memory PostgreSQL for every test run
├── docs/
│   ├── 00-decision-log.md     # every decision, dated
│   ├── testing.md             # per-worker databases for Vitest and pytest
│   └── milestones/            # approved task lists
├── .env.example
└── .gitignore
```

</details>

## 🔄 How it works

```mermaid
flowchart LR
    A([new-project]) --> B[Discovery:<br/>rules into AGENTS.md]
    B --> C[plan-milestone]
    C --> D{Owner approves<br/>task list}
    D --> E[ship-task:<br/>branch + tests]
    E --> F[domain-reviewer +<br/>security-reviewer]
    F -->|findings| E
    F --> G[Pull request + CI]
    G --> H([Merge, tell owner])
    H --> E
    C -.questions.-> I[record-decision]

    classDef gate fill:#34d399,stroke:#059669,color:#06281c
    classDef review fill:#6366f1,stroke:#4338ca,color:#ffffff
    class D gate
    class F review
```

## 🧪 See it on a project

[`examples/bookstore/`](examples/bookstore/) is a made-up online bookstore after one milestone: a filled `AGENTS.md`, path rules for money and migrations, a project skill, and an approved task list.

<details>
<summary><b>What the two reviewers found on one task</b> (6 findings, all fixed before any human review)</summary>

<br>

| Reviewer | Finding | Severity |
|---|---|---|
| domain | Stock reserved in one transaction and the order inserted in another | blocker |
| domain | Rounding per line, against the decision to round once on the total | blocker |
| domain | Price-setting version not stored, so the total cannot be recomputed | should fix |
| security | `shopId` taken from the request body without an ownership check (IDOR) | blocker |
| security | No limit on cart lines (unbounded input) | should fix |
| security | Idempotency key not scoped to the endpoint | should fix |

Full report: [`examples/bookstore/reviews/M1-3-review.md`](examples/bookstore/reviews/M1-3-review.md)

</details>

## ❓ FAQ

<details>
<summary><b>Does it work with my stack?</b></summary>

<br>

Yes. The agents and skills are stack-neutral. The hooks look for Prettier, Ruff, gofmt and a `check-types` script, and quietly do nothing when they are missing. Stack-specific recipes (adding an endpoint, a migration) go in your project's own `.claude/skills/`; the bookstore example shows how.

</details>

<details>
<summary><b>I run several agents at once. Will they choke my laptop?</b></summary>

<br>

Not with the starter kit. When every agent starts its own database container per test worker, a 16 GB laptop ends up with a dozen Postgres containers and freezes. The kit runs one shared PostgreSQL server in memory (`scripts/test-db`), gives each test worker its own database copied from a migrated template in about a second, and lets only one heavy job run at a time across all your projects (`scripts/heavy-run`). On one real project the same tests ran in 36 s instead of 59 s with 4 containers. Details in the kit's `docs/testing.md`. The full story is in [My AI Agents Were Choking My Laptop](https://agenticabdullah.com/writing/harness-engineering-parallel-ai-agents).

</details>

<details>
<summary><b>Do I have to keep files in English?</b></summary>

<br>

No. The English-only check is on by default, because mixed-language repositories are hard to maintain. Set `ENGLISH_ONLY = False` in `.githooks/guardrails.py` to turn it off; the secret-file and commit-format checks stay on.

</details>

<details>
<summary><b>Will the agent merge pull requests by itself?</b></summary>

<br>

Only if your `AGENTS.md` says so. `new-project` asks who merges: the agent after both reviewers and CI pass, or a person.

</details>

<details>
<summary><b>Is it safe to install from a public repository?</b></summary>

<br>

The starter kit pins this marketplace to a release tag, and `SECURITY.md` shows how to pin an exact commit instead. The hooks never run project code in a project you have not trusted. Read the hook scripts before you trust them: they are short.

</details>

## 📋 Requirements

- Claude Code 2.1.324 or later (needed for the pinned marketplace in the starter kit)
- `python3` (the git hooks and hook helpers use only the standard library)
- `git`

## 🤝 Contributing

Issues and pull requests are welcome: [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems privately: [SECURITY.md](SECURITY.md).

<div align="center">

<br>

**[⭐ Star this repository](https://github.com/MuhammadAbdullah95/claude-setup)** if it helps you ship with AI responsibly.

[MIT](LICENSE) © 2026 [Muhammad Abdullah](https://github.com/MuhammadAbdullah95)

</div>
