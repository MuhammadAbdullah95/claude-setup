---
name: record-decision
description: Record a decision the user just made in the project's decision log and in every document it changes. Use the moment the user decides or approves something, before moving on.
---

# Record a decision

Decisions are recorded the moment they are made, not at the end.

1. **Decision log:** add a dated line at the end of the table in `docs/00-decision-log.md` (create it from the starter kit if it is missing): `| YYYY-MM-DD | <decision in one or two plain sentences, with the reason> |`. Use today's date.
2. **The document it belongs to:** if the decision settles a question in a document under `docs/`:
   - mark the question "Decided on YYYY-MM-DD: ...";
   - add a row to that document's Decisions table (`| # | Decision | Date |`);
   - update the text the decision changes.
3. **Documents that repeat the old rule:** search `docs/` and `AGENTS.md` for the old wording and update every place, so no document disagrees.
4. **`AGENTS.md`:** update it only if the decision changes the phase or step, a hard rule, the stack or a key decision. Keep it under 200 lines.
5. **Tell the user** in one line what was recorded and where.
