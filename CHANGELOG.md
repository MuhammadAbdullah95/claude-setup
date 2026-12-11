# Changelog

All notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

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
