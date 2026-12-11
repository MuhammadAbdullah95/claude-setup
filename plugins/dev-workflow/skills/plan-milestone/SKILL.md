---
name: plan-milestone
description: Write the task list for the next milestone for the user's approval, as small tasks that are one branch and one pull request each. Use when a milestone is finished or the user asks to plan the next one.
---

# Write a milestone task list

No code for a milestone is written until the user approves its task list.

## Gather

1. The milestone's row in the build plan (usually `docs/08-build-plan.md` or `docs/build-plan.md`): its features, size and "done when".
2. Each feature and its requirement IDs, if the project uses them.
3. The flows, statuses, tables and roles these features touch.
4. Open questions or gaps between documents. List them as questions; never guess.
5. Any tool the milestone needs. Prefer the choice most teams make unless it has a specific problem for this project. Check current usage and maintenance; never answer from memory.

## Write `docs/milestones/<milestone>-<short-name>.md`

- **Status** "Draft for approval", the milestone, and "Done when".
- **Answer first:** three or four bullets.
- **Tool choices** (if any): need, choice, why (with numbers), alternative.
- **Tasks:** a table with #, task, branch (`<type>/<module>/<task>`), what it delivers, needs (other task numbers), done when. Each task fits one pull request. Rules work (money, statuses, permissions) comes before the endpoints that use it. Group tasks into waves that can run in parallel.
- **Rules set in this milestone**, **Left for later**, **Questions** (Q-1, Q-2 ...) and an empty **Decisions** table.

## Then

- Link the task list from the build plan.
- Show the user a short summary and ask the questions, each with your recommendation. Record answers with the `record-decision` skill.
