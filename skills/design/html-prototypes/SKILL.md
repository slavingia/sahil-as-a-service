---
name: html-prototypes
description: Create and edit self-contained single-file HTML prototypes (inline CSS/JS, USWDS or another design system) safely, and verify them with structural probes, behaviour tests and screenshots. Use when asked to build or refine a clickable web prototype.
---

# Self-contained HTML prototypes

Single-file prototypes (`<slug>/index.html`, inline CSS and JS, optional shared kit) are fast to share and review. They usually have no test suite, so the discipline is: patch deterministically, probe the result, look at screenshots.

## When to use
- Build a new clickable prototype of a screen or flow, styled with USWDS (US Web Design System) or your own kit.
- Refine an existing prototype after feedback (copy, layout, states).
- Prove an edit did not break DOM or JS when there is no `npm test`.

## Steps
1. **Start from a kit.** Copy a starter page that already links the shared CSS (or inline USWDS tokens). Reuse its component classes; do not invent a parallel set. Keep ids and `data-*` hooks stable (research or tests may depend on them).
2. **Design as a state machine.** One view per state (`data-view="step-2"`), a tiny router or `hidden` toggles, sample data in one `const DATA`. Label every sample value as sample.
3. **Edit deterministically.** For 10-30 scattered changes use an asserted list in Python:
   ```python
   s = open(p).read()
   for old, new in PAIRS:
       assert s.count(old) == 1, (old[:80], s.count(old))
       s = s.replace(old, new)
   open(p, "w").write(s)
   ```
   For replacing a whole `<script>` or `<style>` block, write the new block to a scratch file and splice between markers (`s.rindex('<script>')` for the last one), then delete the scratch file.
4. **Never fuzzy-patch across blobs.** Giant inline SVG, base64 or minified JS can corrupt a fuzzy matcher: fragments of the blob leak into markup while the diff looks plausible. Delete or replace blocks containing a blob by line-index splice:
   ```python
   lines = open(p).read().split("\n")
   print(lines[236][:40], lines[242][:40])      # confirm boundaries first
   lines[236:243] = ['<div class="appbody">', '']
   open(p, "w").write("\n".join(lines))
   ```
5. **Syntax gate.** Extract the longest `<script>` and run `node --check`. A broken template literal blanks the whole page with no visible error, so a "blank screenshot" means run this first.
6. **Structural probe**: `python3 scripts/verify_html_edit.py <slug>/index.html`. It checks leaked blob fragments, JS ids that no longer exist, `<div>` balance and required anchors (edit `REQUIRED` and `REMOVED_TOKENS` at the top). Also count `<svg>` vs `</svg>` and `<g` vs `</g>` after hand-written SVG.
7. **Behaviour probe** for anything with logic (search ranking, wizard gating, validation). Extract the pure functions verbatim, run input-to-expected cases in node, and include a gibberish case that must return nothing. Include the `var NAME =` or `function name(` prefix in your regex or the harness hits a ReferenceError.
8. **Flow test in a real browser.** Serve the folder (`python3 -m http.server 8765` in the background; curl it for a 200 first) and drive it with Playwright: `fill`, `click`, `waitForTimeout`, collect `pageerror` and console errors, exit non-zero on failure. Assert derived counts from the source, not hard-coded numbers.
   - ESM `import 'playwright'` ignores `NODE_PATH`. Put the script in the directory that contains `node_modules`, or import by absolute path.
   - jsdom works for pure DOM logic: stub `window.scrollTo`, and run assertions on async results inside a matching `setTimeout`.
9. **Screenshots.** Capture phone (390x844) and desktop (1440x900), light and dark if the kit supports it. Check no horizontal overflow: `document.documentElement.scrollWidth === innerWidth`. Stitch states into one contact sheet and view once.
10. **Ship.** Commit only the prototype folder; re-run the probes against the committed blob (`git show HEAD:<path>`) so verification describes what shipped.

## Content rules
- Copy follows the `plain-language-copy` skill.
- No "fourth wall" in the page: no wording about the prototype being a prototype inside the product UI, except a small "Sample data" or "Concept" label.
- A copy or layout request changes the prototype only, not the production app, unless the user says to port it.
- If something can be inferred (device size, signed-in state), do not add a control for it.

## Pitfalls
- Chat or wizard prototypes can pass every behaviour check and still show reply chips for the wrong question. Assert that the chips on screen belong to the last message.
- A custom `MutationObserver` that edits the DOM it observes loops forever. Disconnect while mutating.
- Status colour should come from a data attribute mapped to kit tones, not one-off hex values.
- Headless Chrome at narrow widths can clip the right edge in screenshots only. Confirm with the overflow check before "fixing" CSS.
- Do not rebuild shared catalogs or indexes for a small edit to an existing prototype.
- Report this as **ad-hoc verification**, not a green suite.

## Verify
- `node --check` passes on the inline script; `verify_html_edit.py` exits 0.
- Flow test passes with zero page errors; no overflow at 390 and 1440.
- Screenshots viewed (state which you did not view); live URL returns 200 and matches the commit if hosted.
