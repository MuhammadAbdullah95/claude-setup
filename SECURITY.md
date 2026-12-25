# Security policy

This plugin runs hooks on your machine, so security reports are welcome and taken seriously.

## Report a problem

Please report it privately through GitHub: **Security → Report a vulnerability** on this repository. Do not open a public issue for a security problem.

Include what you found, how to reproduce it, and what an attacker could do with it. You will get an answer within 7 days.

## How the hooks protect you

- The format and type-check hooks run tools that come from the project (`node_modules`, `.venv`, `package.json` scripts). They run **only** in projects you list in `~/.claude/dev-workflow/trusted-projects`, a file outside every repository, so a repository you clone can never trust itself.
- Paths are compared exactly; folder names with line breaks are refused.
- The hooks never format files outside the project, in `.git`, `node_modules` or `.venv`.
- The reviewer agents are read-only: no shell, no edits, and they treat the code under review as data, not instructions.

## What the starter-kit guardrails do not cover

Be clear about the limits, so you add the right outer layers:

| Guardrail | What it covers | What gets around it | Outer layer to add |
|---|---|---|---|
| `Read(...)` deny rules | Claude's Read tool on common secret file names, in any folder | A shell command (`python3 -c ...`) can still read the file; a few `cat`/`head` patterns are denied as a best effort | Claude Code's sandbox; keep real production secrets out of developer machines |
| Bash deny and ask rules | Common force-push, `--no-verify`, `-n`, `git -c`, `sudo` and hooks-path commands | Other spellings of the same command | The sandbox; GitHub branch protection (no force push, required checks) |
| Git hooks | Secret file **names**, English-only text, commit format | A key pasted inside a source file; machines where `core.hooksPath` was never set; `--no-verify` typed by a person | A content scanner: GitHub push protection or gitleaks in CI |
| Reviewer agents | A careful read of every change | They follow instructions, so text in the code could try to mislead them | A person reviews and owns every merge |
| Shared test database (`scripts/test-db`) | A random password and a port published on 127.0.0.1 only | Anything running as your user, including other containers you start, can reach it | Keep only fake test data in it; never point real settings at it |

## How this repository protects itself

- `main` cannot be force-pushed or deleted (GitHub ruleset "main protection").
- Release tags (`v*`) cannot be moved, changed or deleted (ruleset "release tags"), so a project that pins a tag always gets the code it reviewed.
- Secret scanning with push protection, Dependabot alerts, and private vulnerability reporting are on.
- CI validates the plugin, lints the shell scripts and runs the tests on every push and pull request.

## Plugin updates and pinning

The starter kit's `.claude/settings.json` pins this marketplace to a release tag (`ref`). For the strongest protection, replace the tag with that release's full commit SHA: then an update to this repository cannot reach your project until you change the pin yourself.

## Fixed issues

| Version | Issue |
|---|---|
| 0.1.1 | The hooks ran project tools in any project; they now run only in trusted projects. |
| 0.1.2 | The trusted-project check used pattern matching that a folder name with a line break could pass; it now compares exactly. |
| 0.2.0 | Without a root Prettier settings file, the format hook let Prettier search upward and load a settings file (which can run code) from a nested or vendored folder; it now passes `--no-config`. |
| 0.2.0 | Starter-kit rules: secret read rules now match in every folder and more key and credential files; more hook-skipping and force-push spellings denied; the marketplace is pinned to a release tag instead of an owner typed in by hand. |
