---
name: launch-readiness-and-go-no-go
description: Answer "are we ready to launch / roll out?" from evidence, separating code-ready from launch-ready, and turn a scheduled go/no-go meeting into a checklist doc with owners. Use before any rollout, store release, or leadership readiness question.
---

# Launch readiness and go/no-go

Usually the code is close and the owner knows it. The gaps are gates outside the repo:
authorizations, security sign-offs, store accounts, legal review, comms. The useful answer
names each gate and its owner, and says plainly "I can't see this from here."

## When to use
- "Are we ready for <rollout>? What's left?"
- A go/no-go meeting is on the calendar.
- A staged rollout (employees, beta cohort) is being weighed against a public launch.

## Steps
1. **Gather evidence in one terminal call:**
   ```bash
   # flag census: what ships vs what's dark
   python3 - <<'EOF'
   import re; s=open('src/config/features.ts').read()
   rows=re.findall(r'^\s+(\w+): \{ prod: "(\w+)", dev: "(\w+)" \}', s, re.M)
   print("enabled:", sum(p=="enabled" for _,p,_ in rows), "hidden:", [k for k,p,_ in rows if p=="hidden"])
   EOF
   grep -iE "^#+ .*\[(critical|high)\]" SECURITY-FINDINGS.md   # findings that block
   ls docs | grep -iE "security|privacy|assessment|a11y"      # posture docs + dates
   gh pr list --state open --json number,title --jq '.[] | "\(.number) \(.title[0:70])"'
   gh issue list --state open --limit 30 --json number,title --jq '.[] | "\(.number) \(.title[0:60])"'
   ```
   Before you name a security finding, check it against the code again. Findings lists go stale,
   and some are false positives (for example a "client secret" in a PKCE public client).
2. **Answer in this shape:**
   - A one-line verdict first ("No on both, and the gap is not code").
   - **What I can vouch for**, in two lines: flags, test count, parity, tester cadence.
   - **What I can't vouch for**, as a table with columns `Gate | Status as seen from the repo |
     Who owns it`. Typical rows: security authorization or change request, open high findings,
     privacy assessment covering the new data, accessibility conformance artifact, store listings
     and privacy labels, developer-portal capabilities (push, associated domains), website
     `.well-known` files, production OAuth client registration, push certificates.
   - **Cohort vs public**, as separate sections. A staged cohort usually skips store review but
     still needs a build profile with dev-only features off.
   - **What I'd do this week, in order**, with who unblocks each step. End with the items you
     can finish without waiting on anyone, and offer to start them.
3. **If a meeting is scheduled, write a doc** (`docs/go-no-go-<date>.md`) so the meeting reads
   the current state instead of building a list in the room:
   - A header table of candidate builds per platform (build, where the artifact is, status).
   - Sections: A binaries + stores, B production verification matrix (one checkbox per platform
     per check), C day-one monitoring, D decisions that must be *made* rather than discovered,
     E automated evidence.
   - Every row is ✅ (evidence linked), ⛔ (blocks GO, owner named), or 🟡 (decided not to block,
     with the reason).
   - One GO condition line, e.g. `GO ⇔ every ⛔ in A–C is ✅ and every 🟡 in D has a written decision`.
   - One "fastest path from here" line.
4. **Update rows as soon as facts arrive.** When the owner mentions something in passing
   ("approved by the store"), flip the row to ✅ with the date and "owner" as the source, and
   close the tracking issue.

## Pitfalls
- Answering with a feature checklist. The blockers are rarely features.
- Writing verification rows loosely. "Home renders" passed while a sign-out bug kicked users out
  a second later. Write "lands on Home AND stays there after the first data load".
- Claiming a rollout happened when the distribution channel you can see shows no installs. Add a
  "where are the N users?" row.
- Resolving conflicting sources yourself (repo says build X is live, store says build Y). Show a
  table and ask.

## Verify
- Every ⛔ row has a named owner and every ✅ links evidence.
- The doc is linked from older readiness docs, and any deck or doc with the wrong date is fixed.
