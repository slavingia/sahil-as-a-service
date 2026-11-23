---
name: design-review-with-a-second-model
description: Route a design, product or strategy question to a separate strong model through a read-only CLI call and use its answer as a second opinion. Use when a decision is ambiguous, high-impact, or you want an independent critique before shipping.
---

# Design review with a second model

A different model, with no stake in your draft, catches blind spots. Call it non-interactively with read-only access, give it the context, forbid invented constraints, then reconcile.

## When to use
- Choosing between UX directions, naming, scope cuts, roadmap or pricing logic.
- Critiquing a prototype, spec or PRD before review.
- Anything where "am I missing something obvious?" is worth a minute.

## Steps
1. **Write a brief file** (`brief.md`): the decision, the options, who the users are, hard constraints you actually know, links to files for it to read, and the exact output wanted (for example "recommend one option, list three risks, say what evidence would change your mind").
2. **Call it read-only.** Example with Claude Code in print mode:
   ```bash
   claude -p --model <strong-model> --tools Read \
     "Read brief.md and the files it names. Answer the questions in it. \
   Do not invent constraints, requirements, users or data that are not in the files; \
   if something is unknown, say 'unknown' and what you would need." > review.md
   ```
   Any equivalent works (another vendor's CLI with a read-only or plan mode). Keep tools limited to reading; no write, no shell. (`--tools` restricts what exists; `--allowedTools` only pre-approves and leaves other tools available.)
3. **Ask for structure**: recommendation first, then reasoning, risks, and open questions. Request that it separate facts from your files versus its own assumptions.
4. **Run two framings if the stakes are high**: once neutral, once "argue against the current plan".
5. **Reconcile.** Read the answer critically. Verify any factual claim against the source. Keep what survives, note what you rejected and why. The second model advises; you decide and you own the result.
6. **Report** to the user: the question, the second model's recommendation in two lines, where you agree or differ, and the next step.

## Pitfalls
- Do not paste secrets, personal data or private customer details into the brief; summarize or redact.
- Models invent constraints to sound helpful. The "do not invent" line plus an "unknown" escape hatch reduces this; still check.
- Do not let it edit files; read-only tools keep it a reviewer.
- Long contexts degrade answers; point to the few files that matter.
- Quoting its answer as fact in a deliverable. Treat it as input, cite it as a second opinion if you mention it.
- Cost and time: one focused call, not a chat of ten.

## Verify
- The call used only read tools (check the command).
- Every constraint cited in the answer exists in your files; anything else is marked as assumption or dropped.
- Your final message states what changed because of the review, or why nothing did.
