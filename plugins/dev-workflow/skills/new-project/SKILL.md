---
name: new-project
description: Set up a new or empty repository with the standard Claude Code project files - AGENTS.md and CLAUDE.md, REVIEW.md, .claude/settings.json guardrails, git hooks (English-only text, commit format, no secret files), test rules, a shared test database and a one-heavy-job-at-a-time runner, and a decision log. Use when the user starts a new project or asks to add this setup to an existing one.
---

# Set up a new project

The files to copy are in the `template/` folder next to this file (this skill's base directory).

## 1. Ask (one AskUserQuestion call, with recommendations)

- Project name and a one-line purpose.
- Stack: decided (which) or "not decided yet" (then the first phase is Discovery and no code is written until the stack is approved).
- Language rule: English-only files (recommended), and which folders may hold other languages (default `locales/`).
- Who merges: the agent after reviewers and CI pass, or the user.
- Only if the user uses their own fork of `claude-setup`: its `owner/repo`. Otherwise keep `MuhammadAbdullah95/claude-setup`.

## 2. Copy

- Copy every file from `template/` into the project root, keeping the folders. Hidden files and folders (`.claude/`, `.githooks/`, `.gitignore`, `.env.example`) are included.
- **Never overwrite.** If a file already exists, show the user the difference and merge only with their OK.
- Make the git hooks and scripts executable: `chmod +x .githooks/pre-commit .githooks/commit-msg scripts/heavy-run scripts/test-db`.
- `scripts/test-db` and `docs/testing.md` are for projects with a PostgreSQL database. If the project has none, or the stack is not decided, keep them and say so in the report; remove them only with the user's OK.

## 3. Fill in

- Replace every `{{PLACEHOLDER}}` in `AGENTS.md` and `REVIEW.md` with the answers.
- In `.claude/settings.json`, the marketplace is pinned with `ref` to a release tag. Set it to the tag of the plugin version the user installed (or, stronger, that tag's full commit SHA), and if they use a fork, change `repo`. Show the user the final `extraKnownMarketplaces` block: every teammate who trusts the folder will be offered plugins from it. Leave sections the user has not decided as "Not decided yet" rather than guessing.
- If the language rule is off, set `ENGLISH_ONLY = False` in `.githooks/guardrails.py` and remove section 2 of `AGENTS.md`.
- Add the first lines to `docs/00-decision-log.md`: the project start and each answer from step 1.

## 4. Turn on

- Ask before running `git config core.hooksPath .githooks` (it changes how git runs hooks in this clone).
- Ask before trusting this project for the plugin hooks. They run the project's own formatter and `check-types` script, so they only run in projects listed in `~/.claude/dev-workflow/trusted-projects`, a file outside every repository. With the user's OK, append the project's real absolute path (`pwd -P`) as one line. Never add a project the user cloned from someone they do not trust.
- Tell the user to install the plugin for this project if it is not already: `claude plugin install dev-workflow@claude-setup --scope project`.

## 5. Report

List the files added, the placeholders still open, and the next step (usually: write the discovery documents, or plan the first milestone with `plan-milestone`).
