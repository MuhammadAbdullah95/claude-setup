# Philosophy: AI that builds fast, inside rules you can trust

I use Claude Code every day on a real production project: a logistics platform with money, cash collection, tax, and data that belongs to many separate businesses. Speed matters, but one wrong line in money code or one leaked record costs more than a week of slow work. This setup is how I get both.

## 1. Plan before code

No code is written for a milestone until its task list is approved by a person. The plan names each task, what "done" means, and the questions only the owner can answer. The agent asks; it never guesses a business rule.

**Why:** most bad AI code is correct code for the wrong problem. A one-page plan catches that in minutes.

## 2. Small steps you can review

One task, one branch, one pull request. A task fits in one review. Work that does not depend on each other runs in parallel, each in its own worktree.

**Why:** a 3,000-line change is not reviewed; it is approved. Small changes are actually read.

## 3. Write the rules down once, where every agent reads them

`AGENTS.md` holds the phase, the domain rules that must never break, and the working rules. It is short (under 200 lines) and links to longer documents. Path rules in `.claude/rules/` load only when matching files change, so the context stays small and on topic.

**Why:** an agent forgets the conversation; it never forgets a file it reads every time.

## 4. Two reviewers before any human

Before each pull request, two read-only agents review the diff: one against the project's domain rules, one for security. Every finding is fixed or answered before a person sees the change.

**Why:** reviewers that cannot run commands or edit files can do little harm if the code they read tries to mislead them, and they never get tired on the 40th pull request. They are a second pair of eyes, not a guarantee: a person still owns the merge.

## 5. Guardrails are code, not only promises

What must never happen is enforced where it can be, and asked for where it cannot:

- Claude's file tools cannot read common secret files, and git hooks refuse to commit them;
- common force-push, hook-skipping and `sudo` commands are denied;
- pushes, hard resets, deletions and edits to the guardrail files ask a person first;
- commit messages and file contents follow the project's rules, checked by git hooks that stop people too, not only agents.

These layers lower risk; they are not a sandbox. A determined shell command can get around a pattern rule, so the outer layers matter too: Claude Code's sandbox, a server-side secret scan, branch protection, and a person reviewing what merges. `SECURITY.md` lists exactly what is and is not covered.

**Why:** an instruction can be forgotten. A hook cannot, and where a hook is not enough, saying so plainly is part of being responsible.

## 6. Decisions are recorded the moment they are made

Every business decision gets a dated line in the decision log, and every document it touches is updated at once.

**Why:** six weeks later, "why does it round that way?" has an answer with a date on it.

## 7. Evidence, not claims

"Tests pass" means the output was read. "Fixed" means a test shows it. Automated security findings on this very repository were fixed and are listed in `SECURITY.md`, not hidden.

**Why:** trust in AI work is earned the same way as trust in a person's work: by showing it.

## 8. The human stays the owner

The agent recommends; the person decides. Anything outward-facing, destructive or about the business goes to the owner, with the options and a recommendation, in a few plain lines.

**Why:** responsibility cannot be delegated to a tool. Good tools make the decision easy, not automatic.
