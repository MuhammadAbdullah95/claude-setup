# AGENTS.md: {{PROJECT_NAME}}

Shared context and rules for every AI coding agent and every person working in this repository. Read the whole file before doing anything. `CLAUDE.md` imports this file, so it is the single source of truth. Keep it under 200 lines; link to documents instead of copying them.

## 1. Current phase

**Phase: {{PHASE}}** (for example "Discovery": requirements, flows, data model and stack choice; no product code yet).

**Step now: {{STEP}}.**

Before each milestone, its task list goes to the user for approval in `docs/milestones/`. Until it is approved, agents must NOT write that milestone's code, add its dependencies, or change infrastructure for it.

When the phase or step changes, update this section and the decision log first.

## 2. Language rule

- Everything written to this repository is in English: code, identifiers, comments, documentation, file names, branch names, commit messages, pull request text, logs and configuration.
- Chat with the user may be in any language. Reply in simple English unless asked otherwise, and never carry that language into files.
- Only exception: user-facing strings in localization files ({{LOCALE_FOLDERS}}). Enforced by `.githooks/guardrails.py`.

## 3. The product in brief

{{PRODUCT_SUMMARY}}

- **Users:** {{USERS}}
- **Surfaces:** {{SURFACES}}
- **Out of scope:** {{OUT_OF_SCOPE}}

## 4. Domain invariants (non-negotiable)

Rules every design, data model, API and line of code must keep. Add them as the domain becomes clear. Examples of the kind of rule that belongs here:

- Money is exact: integer minor units, never floating point. Corrections are reversals, never edits.
- Every record and query is scoped to its tenant. No cross-tenant access, ever.
- History that matters (status changes, audit) is append-only.
- Every outside company sits behind one interface in our code, with a fake provider until the real one is chosen.

## 5. Architecture and stack

**Status: {{STACK_STATUS}}.** Until the stack is approved, no product code, no dependencies.

Stack rule: follow the choice most teams make, unless it has a specific problem for our needs, the other option is mature, and switching back is cheap.

## 6. Working rules

**How to explain and write:** simple, clear and to the point. Answer first. For a decision: the problem, the options and your recommendation, in a few lines. Explain a technical term the first time you use it.

**General**

- Stay inside the current phase. Ask instead of guessing when a requirement is unclear or documents conflict.
- Keep changes small and focused. Do not reformat files you are not changing.
- **Secrets:** never read, print or commit `.env` files, keys or credentials. Use `.env.example` with placeholders.
- **Personal data:** only clearly fake data in examples and tests.
- **Git:** commit or push only when the user allows it. Code reaches `main` only through one branch and pull request per task, after CI passes. Never force-push, never `--no-verify`, never rewrite shared history.
- **Naming:** branches `<type>/<module>/<task>`; commit subjects and pull request titles `<type>(<module>): <description>`, up to 100 characters, the title ending with the task. Types: feat, fix, docs, refactor, test, chore, ci, build, perf, style, revert.
- **Review and merge:** run both reviewer agents (`domain-reviewer`, `security-reviewer`) before each pull request and fix every finding. {{MERGE_RULE}}
- **Testing and machine resources:** only the tests related to a change run locally, through `scripts/heavy-run` (one heavy job at a time across all your projects, at most 4 workers), on one shared test database server (`scripts/test-db`). Details in `.claude/rules/testing-resources.md` and `docs/testing.md`.
- Destructive or irreversible actions need the user's confirmation first.

## 7. Context management

- **Folder rules:** an `AGENTS.md` inside an app folder holds that app's commands and recipes.
- **File rules:** `.claude/rules/*.md`, each scoped by `paths` to matching files.
- **Skills and reviewers** come from the `dev-workflow` plugin (`record-decision`, `plan-milestone`, `ship-task`, `domain-reviewer`, `security-reviewer`). Project-only skills go in `.claude/skills/`.
- **Reviewer agents have no shell:** save `git diff $(git merge-base main HEAD)` to a file outside the repository and give them its path, the changed files and any untracked files.
- Record every decision the moment the user makes it: a dated line in `docs/00-decision-log.md`.
- When delegating to a sub-agent, state the goal, point it to the relevant sections here, and repeat the hard rules that matter (phase gate, language, domain invariants).

## 8. Decisions

The full, dated decision log is in `docs/00-decision-log.md`.

| Document | What it settles |
|---|---|
| `docs/00-decision-log.md` | Every decision, dated |
| `docs/milestones/` | Each milestone's approved task list |
| `docs/testing.md` | The shared test database and how test runs share the machine |

## 9. Guardrails

| Guardrail | Where |
|---|---|
| English-only text in written files | `.claude/settings.json` PreToolUse hook running `.githooks/guardrails.py` |
| English-only contents, file names and commit messages; commit subject format; no secret files committed | `.githooks/pre-commit`, `.githooks/commit-msg` |
| Claude's file tools cannot read common secret files; common force-push, hook-skipping and `sudo` commands are denied | `.claude/settings.json` deny rules (best-effort for shell commands, not a sandbox) |
| Confirmation before push, hard reset, `git clean`, `rm -rf`, branch deletion and guardrail edits | `.claude/settings.json` ask rules |
| Format after each edit; type check before finishing | `dev-workflow` plugin hooks |

One-time setup per clone: `git config core.hooksPath .githooks` (needs `python3`).

These rules lower risk; they are not a sandbox. A shell command can still read a file the Read rules deny, and the git hooks run only where `core.hooksPath` is set. For real enforcement, turn on Claude Code's sandbox and a server-side secret scan (GitHub push protection or gitleaks in CI).
