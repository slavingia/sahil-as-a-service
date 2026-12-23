---
name: issue-image-findings
description: Read findings that exist only inside an image/video attached to a GitHub issue or PR (annotated UX review screenshots, mockups, demo videos). Load BEFORE calling any vision tool on the image. Authenticated download, tile + OCR, verify.
---

# Reading findings that live only in an issue image

## When to use
- "Address the review / comments on <issue>" and the issue has no text comments, only an attached annotated screenshot or deck.
- A bug or design story whose spec is a mockup image.
- "Send me the video from <PR>".
- A bot/watcher said it "couldn't see the attachment" or asked the reporter for text.

## Steps
1. **Do not start with a vision tool.** Vision calls on tall images often return "image loaded" with no text, and re-asking (even reworded) returns the same. Start with OCR. Vision results may also be dropped from context next turn, so persist anything you read into a file the same turn.
2. **One command**: `python3 scripts/tile_ocr.py <issue-number> [--repo owner/name]`. It reads body + comments with `gh`, finds attachment URLs, downloads them **with the gh token**, tiles each image (~1283×950, 80 px overlap), OCRs every tile (macOS Vision; swap in `tesseract` elsewhere) and writes `<out>/callouts.txt`. Read that file.
3. Manual equivalent:
   ```bash
   gh issue view N --json body,comments | grep -oE 'https://github.com/user-attachments/assets/[A-Za-z0-9-]+'
   # -K keeps the token out of `ps`
   curl -sSL -K <(printf 'header = "Authorization: token %s"\n' "$(gh auth token)") -o /tmp/x.png "<url>"
   file /tmp/x.png   # must say PNG/JPEG; "ASCII text" = you saved a 404 page
   ```
4. **Locate every red callout** so none is missed: numpy mask (R>185, G<60, 25<B<110), group on a ~12 px grid, keep clusters ≥250 red px and ≥24 px tall (typically 4–9 per image). OCR a padded (60–160 px), 3× upscaled crop of each.
5. **Then** use a vision tool once per callout on a small, natural-size crop (callout + the element it points at), with one question asking for exact strings. Change the crop rather than re-asking.
6. Map each callout to a file. Classify: actionable now / "wait for research" (= change nothing, say so, keep the issue open) / redesign (needs a scope decision, not one PR). Quote callouts verbatim in your reply.
7. Check current code first: the screenshot may predate main, so the "missing" element may already exist — pin it with a test instead of rebuilding.
8. Reply on the issue with PR + commit SHA.

### Videos on a PR
`gh pr view N --json body,comments`, grep `user-attachments/assets/<uuid>`, download all with the token, run `file -b` on each; the one reporting `ISO Media, MP4` is the video. Downloads have no extension — copy to a descriptive name ending `.mp4` before delivering.

## Pitfalls
- Unauthenticated fetches of private-repo attachments return 404; `curl` happily saves the text "Not Found" as `.png`. Always check with `file`.
- Automation that decides from comment text alone never sees the image. Check the issue body for `<img ...user-attachments...>` yourself before accepting "no action" or asking the reporter.
- OCR misreads small text ("rn"→"m", "l"→"1"); confirm the two or three strings that drive code by viewing the crop.
- Deck-style images hold before/after pairs; callouts are normally on the AFTER column and each slide's caption states the rule.
- Layout rules (spacing, error-vs-warning styling, order) are invisible to unit tests: pin at the source and check on a simulator/browser.
- Plain mockups are specs: list what they do not show (assets, link targets, destinations) before coding.

## Verify
- `callouts.txt` exists and every red cluster is accounted for in your list.
- Each downloaded file passes `file`.
- Your reply quotes callouts verbatim and labels each actionable/wait/redesign.
