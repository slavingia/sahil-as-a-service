---
name: ux-research-review
description: Have the agent act as a UX research expert reviewing a prototype against research evidence, usability heuristics and plain language, in a fixed finding format, then publish the review page. Use when asked for a UX research or heuristic review of a prototype.
---

# UX research review of a prototype

The agent plays a UX researcher: it reads the prototype and the available evidence, produces structured findings, and (on request) publishes a review page. It is an automated first pass, never a human sign-off, and every page says so.

## When to use
- "Review this prototype from a UX research point of view."
- "Publish that review."

## Steps
1. **Set up read-only access.** Fetch the prototype repo and evidence repo; read with `git show origin/main:<path>` or `git archive origin/main <path> | tar -x -C <tmp>`. Never reset, check out, commit or push in these clones. For big repos use `git clone --shared --no-checkout <local> <dest>` or `--filter=blob:none --no-checkout`.
2. **Inventory and coverage.** List prototypes from the catalog, keep genuinely separate versions apart, exclude decks, guides, archives and review forms (record why). Fingerprint each version by hashing sources, assets and manifests. A cosmetic change is logged with a reason, not re-reviewed. A design-only or blank-template review is not research coverage.
3. **Read the evidence rules first** (status file, agent instructions). Counts are usually multi-coded assignments, not unique users. Keep complete vs partial periods, suppressed values and conditional releases distinct. Never export raw comments. A theme count justifies investigating a need; it does not validate a specific pattern. Label adjacent or historical studies as such.
4. **Capture the prototype** with Playwright at phone 390x844 and desktop 1440x900. Walk each flow and note screens.
5. **Assess against these lenses**: task success path, error and recovery, clarity of next step, plain language (see `plain-language-copy`), accessibility basics (contrast, focus, touch targets), trust and safety, and consistency with the design system.
6. **Write findings** with exactly these fields: `id` (`<slug>-uxr-NN`), discipline, product, prototype_url, source_revision, flow, screen (or "Entire flow"), user_need, assessment, priority, finding, observed_design_evidence, evidence (with class), inference_limit, recommendation. Separate what you observed from what you infer.
   - Assessment labels, exactly: Addresses the need / Partially addresses the need / Needs revision / Blocking issue / Needs validation.
   - Priority, exactly: Critical / High / Medium / Low. Priority comes from evidence strength and user consequence (blocked, wrong decision, confusion, lost effort, hard to recover), never from technical severity.
7. **Output JSON + markdown**: metadata (sign-off text "automated first pass, not human approval", covered and not covered flows, evidence cutoffs), synthesis, strengths, material gaps, underserved users, scope limits, validation questions, findings. Validate labels and required fields before marking complete; partial reviews stay pending with a resume point.
8. **Publish** (only when asked):
   1. Fast-forward the local checkout (`git fetch && git merge --ff-only origin/main`).
   2. Build `<prototype>/design-review/` from an existing review page as template: `index.html`, `README.md`, `manifest.json` (flows -> published captures), and the review md/json. Keep the "automated first pass" notice visible and leave out local file paths.
   3. Add `.feedback-card,.feedback-card dd{overflow-wrap:anywhere;min-width:0}` so long evidence strings do not overflow phones.
   4. Link it from the prototype page and README, add the catalog entry by inserting text before the final `]` (re-dumping JSON reformats the whole file), rebuild the catalog.
   5. QA with Playwright at 320, 390 and 1440: every seed renders, no console errors, `scrollWidth == innerWidth`, all links return 200.
   6. Commit with the checks in the message, push, poll hosting until 200, then `cmp` the live file against the commit.
   7. Reply with link, commit, checks and screenshots of the live page, one per message.
9. **Notifications**: anything that pings a person (mentions, email, invites) respects their quiet hours. Hold it and send once inside allowed hours, rather than posting at 2 a.m.

## Pitfalls
- Paths supplied by a user may belong to another account; map to this machine's home and say so.
- A "baseline" the user says exists may not; check, then create it from a full inventory.
- A full review takes a while; with a long queue, tell the owner the pace up front.
- Clean up scratch scripts and verify the repos have no stray changes.
- Do not claim a review is live until live bytes match the commit.

## Verify
- Every finding has all required fields and valid labels.
- Evidence cited is allowed evidence only, with inference limits stated.
- Published page: no console errors, no overflow at 320/390/1440, links 200, live `cmp` matches.
