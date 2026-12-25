# Changelog

All notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.3.0] - 2026-12-25

### Added

- Starter kit support for running several agents and projects on one machine:
  - `scripts/heavy-run` holds one lock for heavy jobs (test runs, Docker builds, starting local stacks) shared by all your projects, runs them at low priority, sets `TEST_WORKERS` to 4 (2 when the machine is busy), and can write a log and warn when the output stops. The command inherits the lock, so it stays taken even if `heavy-run` is killed.
  - `scripts/test-db` runs one shared PostgreSQL server in memory with fsync off, its port published on 127.0.0.1 and a random password kept in your cache folder. Each test worker gets its own database copied from a migrated template instead of its own container. `clean` drops only the named project's databases, and `stop` refuses while another run is connected.
  - `.claude/rules/testing-resources.md` and `docs/testing.md`: only related tests locally, cleanup after runs, no live `.env` during tests, and setup recipes for Vitest and pytest (with a note for Jest).
- `ship-task` checks for shared files before tasks run in parallel, runs tests through `heavy-run`, and merges each pull request as soon as it is green instead of stacking them.

## [0.2.1] - 2026-12-11

### Added

- Plugin icon and a README demo recorded from real guardrail output.

### Fixed

- The pre-commit check printed the English-only rule even when it blocked only a secret file; it now prints it only for language problems.

## [0.2.0] - 2026-12-11

### Added

- Worked example: Pagewise, a made-up online bookstore, showing a filled `AGENTS.md`, path rules, a project skill, a milestone task list and a reviewer report.
- Automated tests for the guardrails and hooks, and CI that validates the plugin, lints the shell scripts and runs the tests.
- `PHILOSOPHY.md`, `SECURITY.md`, `CONTRIBUTING.md` and this changelog.

### Security

- Format hook: with no root Prettier settings file, Prettier now runs with `--no-config` instead of searching upward from the edited file.
- Starter kit: secret read rules match in every folder and cover more key and credential files; the pre-commit check and `.gitignore` know the same names; more hook-skipping and force-push spellings are denied; the marketplace is pinned to a release tag.
- Documentation states plainly what the guardrails do not cover, and which outer layers to add.

## [0.1.2] - 2026-12-11

### Security

- The trusted-project check compares paths exactly and refuses folder names with line breaks.

## [0.1.1] - 2026-12-11

### Security

- The format and type-check hooks run only in projects listed in `~/.claude/dev-workflow/trusted-projects`.

## [0.1.0] - 2026-12-11

### Added

- `dev-workflow` plugin: `domain-reviewer` and `security-reviewer` agents; `new-project`, `plan-milestone`, `ship-task` and `record-decision` skills; format and type-check hooks.
- Starter kit: `AGENTS.md`, `CLAUDE.md`, `REVIEW.md`, `.claude/settings.json` guardrails, git hooks, test rules and a decision log.
