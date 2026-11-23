---
name: ab-test-variants
description: Maintain two or more design variants (control A, treatment B, phone versions) of one prototype for a usability or A/B study, keep copies in sync, and package it for a survey tool. Use when asked to "update Design B" or add a variant to a study.
---

# A/B test variants

A study compares a control (A) with one or more treatments (B). Most mistakes come from copies drifting apart and from changing the control by accident.

## When to use
- Edit the treatment of an existing A/B prototype.
- Add a phone variant of a desktop study.
- Package a study for a survey platform (Qualtrics-style embed).

## Steps
1. **Inventory the copies first.** The treatment often exists in several places (the linked URL, the folder copy, the phone copy). Run `git log -- <path>` on each and `diff` them. Any may be ahead. Decide the source of truth, edit it, then sync the others while preserving known differences (script path depth, page title, forced phone layout class).
2. **Leave the control alone** unless told to change it. "Same update to all versions" means all treatments, not the control or archived variants.
3. **Keep ids stable.** Studies key on `data-*` hooks (`data-test-id=...`). List them in a README beside the prototype and never rename them silently.
4. **Edit with asserted replaces** (see `html-prototypes`), then gate: extract the longest `<script>`, `node --check`; a broken template literal blanks the page.
5. **Match wording used elsewhere in the flow** instead of asking about small copy choices ("next" vs "upcoming" appointment). Pick, apply, say why in one line. Use the requester's wording exactly, including apostrophes; they often tweak it right after.
6. **Verify per variant and viewport.** Matrix: variant x theme x viewport (390, 820, 1280) x task. Drive every task end to end by clicking through the real UI (never `page.goto` between steps of a flow, since state resets). Touch-only controls need `hasTouch`/`isMobile` contexts. Run a long matrix in the background.
7. **Phone variants**: copy the desktop treatment, fix relative paths (watch for a double `../` from sed), force the phone layout, and drop device restrictions in the study config (a "desktop only" setting blocks phones).
8. **Study file** (when the study repo is read-only for you): work on a local branch, bump study count in tests, run the tests, then `git format-patch -N -o <dir>` and hand over the patch or ask for a PR. Never push to a repo you do not own.
9. **Survey package** (per variant): starter survey file, the question JavaScript, embedded-data field list, README with links, setup and a launch checklist split into verified and not verified. Run an embed test with a phone user agent, touch enabled, and only the variants you need.
10. **Report** with live links. Check each returns 200 first; static hosting can lag several minutes after a push.

## Pitfalls
- Editing the wrong copy: the one the user links is the one that matters.
- Screenshot clipping at 390px in headless Chrome is often a capture artifact; verify with `scrollWidth`.
- Interactive checks in an iframe: reach modal buttons through the iframe document, not the top document; state may reset when you re-enter a route after completion.
- Do not change the control's look when sharing styles; scope CSS to the treatment.
- Flag leftovers you chose not to change (for example one more instance of old wording) instead of silently fixing or ignoring them.

## Verify
- Diff of the copies shows only the intended differences.
- All tasks pass in all variants and viewports with zero page errors.
- Package README states what was and was not verified (real survey import, real phones, landscape).
