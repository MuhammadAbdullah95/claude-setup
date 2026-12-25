---
name: ship-task
description: Take one approved task from branch to merged pull request - build with tests, run both reviewer agents, fix every finding, open the pull request, wait for CI. Use when starting work on a task from an approved milestone task list.
---

# Ship one task

One task, one branch, one pull request. Follow the project's `AGENTS.md` where it says something different.

1. **Check the gate.** The task is in an approved task list and inside the current phase. If not, stop and ask.
2. **Branch** from an up-to-date `main`: `<type>/<module>/<task>` (for example `feat/accounts/M1-4`). Use a separate worktree when other tasks run in parallel. Before starting a task beside another, list the shared files each will touch (registries, module or route lists, shared API clients); if they overlap, run the tasks one after the other.
3. **Build with tests.** Write tests first for business rules (money, statuses, permissions, approvals). Use fake data only. Keep the change small; do not reformat files you do not change.
4. **Verify.** Run the project's lint, type check and the tests related to the change (never the full suite locally; CI runs it). Start test runs through `scripts/heavy-run` on the shared test database (`docs/testing.md`), with no live `.env` in the folder. For a long run add `--log <file> --stall 600` and watch the log. Read the output; do not claim a pass you did not see. Stop any local server or stack you started.
5. **Review.** Save `git diff $(git merge-base main HEAD)` to a file outside the repository (the session scratchpad). Run the `domain-reviewer` and `security-reviewer` agents in parallel, giving each the diff path, the changed files and any untracked files. Reviewers have no shell, so they need these paths.
6. **Fix every finding** or explain why it is not a problem. Re-run the checks. Re-run a reviewer if a fix was large.
7. **Decisions.** Any business choice goes to the user with a recommendation; record the answer with `record-decision`.
8. **Commit and push** only when the user has allowed it. Commit subject `<type>(<module>): <description>`; never `--no-verify`, never force-push.
9. **Pull request.** Title like the commit subject, ending with the task (`feat(accounts): Suspend accounts (M1-14b)`). Body: what it does, why, how it was tested, the decisions it records, requirement IDs.
10. **CI and merge.** Wait for CI. Merge only if the project lets the agent merge (otherwise assign it to the user), and merge as soon as it is green rather than building a queue; never stack a pull request on an unmerged one. Then tell the user in a few lines what was merged.
