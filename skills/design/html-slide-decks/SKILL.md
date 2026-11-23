---
name: html-slide-decks
description: Build, iterate and render single-file HTML slide decks (black background, real product captures, four slides or fewer) to per-slide PNGs and a PDF with Playwright. Use when asked for a deck, one-pager, pitch or slides.
---

# HTML slide decks

A deck is one self-contained `deck.html` where every slide is a `<section class="slide">` of fixed size (1280x800, 16:10). Python or small scripts edit it, Playwright renders it, and you look at the pixels before sending.

## When to use
- "Make a deck / slides / pitch" for a product, a feature or a design change.
- Feedback on an existing deck ("cut slide 3", "bigger phone", "less text").
- You need a PDF that is exactly one page per slide.

## Rules of the house style
- Black background, white headline, grey body. Few words. One idea per slide.
- Four slides or fewer unless asked. Fewer is the default.
- Use real captures of the real product (simulator, browser, device). Never draw a fake UI and never edit text into a screenshot.
- Sample data only. Blur or crop anything personal before it goes in the deck.
- Images sit in `assets/` next to the deck and use relative paths.

## Steps
1. **Start from the template**: `cp templates/deck.html docs/deck.html` and `mkdir docs/assets`. Keep the `section.slide` and `@page` rules, because the PDF relies on them.
2. **Capture screenshots** at device resolution. Name them by screen (`home.png`), not by number. Open each once and write down what it shows, so you do not re-inspect it later.
3. **Write slide copy** in the deck: headline (one line, benefit first), then one sentence or two bullets. Cut anything a reader would skip.
4. **Edit with a script, not by hand-fuzzing.** For many small changes use an asserted replace list:
   ```python
   p = "docs/deck.html"; s = open(p).read()
   for old, new in [("Old headline", "New headline")]:
       assert s.count(old) == 1, (old, s.count(old))
       s = s.replace(old, new)
   open(p, "w").write(s)
   ```
5. **Render and QA** (needs `@playwright/test`; run where it is installed):
   ```bash
   DECK=docs/deck.html OUT=$HOME/deck-shots/slides node scripts/render-deck-qa.js
   ```
   It writes `s1.png...`, the PDF next to the deck, and prints JSON: slide count, PDF page count, broken images, elements overflowing a slide, titles. It exits non-zero if pages differ from slides or an image is broken.
6. **Look at all slides in one go**:
   ```bash
   W=380 COLS=4 python3 scripts/contact-sheet.py $HOME/deck-shots/sheet.png $HOME/deck-shots/slides/s*.png
   ```
   Then view the sheet once, and open one slide at full size if text is small.
7. **Iterate in batches.** Collect all feedback, apply it in one replace pass, re-render, re-check. Two or three rounds is normal. Keep the previous PDF under another name when the change is large.
8. **Deliver** the PDF (and the HTML if they edit it). Say which slides changed in one line each.

## Pitfalls
- **PDF page count != slide count.** Usually a slide taller than 800px or a missing `page-break-after`. The render script asserts this; do not skip it.
- **Image still loading at render time** gives blank phones. The script awaits all `img` loads and reports `broken` sources.
- **Overflow is silent.** Text running past the slide edge looks fine in a browser window. The `over` list in the script output catches it.
- **Vision tools may not read `/tmp`** on some systems. Write screenshots under your home directory.
- **White flash in PDF**: keep `printBackground: true` and a black `html, body` rule inside `@media print`.
- **Re-opening the same image many times** burns your budget. Look once, write down coordinates and layout notes, then work from code.
- **Do not claim a visual check you did not get.** If an image tool returns nothing useful, say which slides you did not view.
- A deck screenshot of a feature that is not shipped needs a visible "Concept" label.

## Verify
- Render script prints `pages == slides`, `broken: []`, `over: []`.
- Contact sheet viewed; every slide has one headline and readable text at thumbnail size.
- No personal data in any capture; copy has no typos (grep the text for double spaces and `!`).
