# Contributing

Thanks for helping. Issues and pull requests are welcome.

## Before you open a pull request

1. Run the checks:
   ```
   claude plugin validate .
   shellcheck --external-sources --source-path=SCRIPTDIR plugins/dev-workflow/hooks/*.sh
   python3 -I -m unittest discover -s tests
   ```
2. Add a test for any change to a hook or to `guardrails.py`.
3. Add a line to `CHANGELOG.md` under a new version, and raise `version` in `plugins/dev-workflow/.claude-plugin/plugin.json`.

## House rules

- Keep the plugin stack-neutral. Anything that only fits one stack goes in `examples/`.
- Hooks must never block on their own failure, never touch files outside the project, and never run project code in an untrusted project.
- Skills and agents are written in plain, short English: answer first, then the steps.
- Commit subjects follow `<type>(<scope>): <description>` (the starter kit's own rule).

## Releasing

1. Raise `version` in `plugins/dev-workflow/.claude-plugin/plugin.json` and add the `CHANGELOG.md` entry.
2. Set the starter kit's pin (`ref` in `plugins/dev-workflow/skills/new-project/template/.claude/settings.json`) to the new tag.
3. After CI passes on `main`, tag and push: `git tag vX.Y.Z && git push origin vX.Y.Z`. Never move or delete a published tag: projects pin to it.
4. Create the GitHub release from the tag, with the changelog entry as its notes.
