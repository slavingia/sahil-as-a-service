---
name: feedback-loop
description: "Run a chat feedback loop: terse feedback in Telegram/Servant becomes a branch, a fix, screenshots for approval, then merge and reply with before/after."
---

# Feedback loop (chat -> issue -> fix -> build -> reply)

**When to use:** a designated chat (Telegram group, Servant channel/thread) is where people drop UI/UX feedback on an app, often in terse or voice-dictated fragments, and you own turning it into shipped changes. Pairs with `deliver-artifacts-to-humans` and `tester-release`.

Contract: **apply on a feedback branch -> send screenshots back -> merge only after the person approves.** Never commit straight to the integration branch for chat feedback.

## Steps
1. **Interpret.** Fragments are normal. If genuinely ambiguous, ask one tight question; otherwise take the most reasonable reading and state your assumption with the screenshots. Check what already exists before asking for requirements ("grep before asking").
2. **Track it.** Create or find the issue (title = the user's words, body = who said it, where, link/quote, screenshot). One issue per ask. If a reporter's answer is needed, ask *them*, in their original thread, at most three short numbered questions with the reason in brackets, plus "a screenshot of X would answer all three". Comment on the issue with what you asked and where.
3. **Branch in a worktree**, never in the tree your dev server is serving:
   ```bash
   cd ~/code/<repo> && git fetch origin
   git log --oneline origin/<base>..<base>      # non-empty => local base is ahead; branch from it
   git worktree add ~/wt/fb-<slug> -b feedback/<slug> <base>
   cd ~/wt/fb-<slug> && npm ci
   ```
   After creating it, make sure every edit targets `~/wt/fb-<slug>/...`; absolute paths from earlier searches point at the main checkout. If you slip: `git diff <files>` there first, move your hunks to the worktree (`git diff <files> | git -C ~/wt/fb-<slug> apply`), and only then restore the files you alone changed.
4. **Make the change** following the repo's design rules and copy conventions. Apply owner-written copy exactly (no added commas, no rewording, same capitalisation). Verify `npx tsc --noEmit`, `npx jest --silent`, and only the touched e2e spec.
5. **Before/after shots from the same rig and viewport.** Capture "before" from a clean checkout of the base, "after" from the branch, with the same seed data. Prove the bundler is serving new code (grep the served bundle for a new string) before shooting; a long-running dev server serves stale code. Look at every image yourself.
6. **Reply to the chat.** Text reply first: what changed in plain words, assumptions, checks done. Then each image as its own bare media message (composite before|after if the delta is subtle). Push the feedback branch now so the work survives the session.
7. **Wait for approval** ("perfect", "ship it", thumbs-up). Revision feedback means iterate on the same branch and re-send.
8. **Merge on approval**, through a PR by default:
   ```bash
   cd ~/wt/fb-<slug> && git fetch origin && git rebase origin/<base>
   npx tsc --noEmit && npx jest --silent
   git push --force-with-lease origin feedback/<slug>   # your own branch, rewritten by the rebase
   gh pr create --base <base> --head feedback/<slug> --title "<what changed>" --body-file /tmp/pr.md
   gh pr merge feedback/<slug> --squash                 # once checks pass
   git push origin --delete feedback/<slug>
   ```
   If your policy allows direct pushes, replace the first three with `git push origin HEAD:<base>` (fast-forward only; rejected = fetch, rebase, retest).
9. **Cleanup and close the loop:** `git worktree remove ~/wt/fb-<slug>`; reply in the *original* thread with what shipped + short sha, say honestly when it lands ("in the next tester build", not "live"), and close the issue. If a tester build goes out, tell them the build number.

## Annotated images ("read the image, notes within")
People paste a tall image with red annotations. Load this procedure *before* any image call:
1. Cut into bands/slides first (scan a column's grey level for white gaps; crop with PIL).
2. Crop each band into left/right halves (~40 px overlap), upscale ~1.4x, save as PNG under **new filenames**, one image per call, plain question ("list each red annotation verbatim and what it points at").
3. **Two tries per image.** A result that is only "image loaded" or a bare placeholder is not a read. Never repeat the identical call; change the crop, size, or question, or read the source HTML/text for the literal wording. Never batch many parallel reads of the same set.
4. Write the full list (slide, note verbatim, target) *before* editing anything. If a note is unread, say so and ask; don't edit from a partial read.
5. When a note contradicts something else on the slide, change the literal and put the contradiction to the author.
6. Don't claim "matches what I applied" about notes you never saw.

## Pitfalls
- Reply to terse approvals with the commit and next step, not a recap.
- Unclear symptom reports ("the list is broken"): one cheap batched triage, then ask for one screenshot; don't spend 25 calls on full suites.
- Android/iOS differences: say which platform each screenshot is from.
- Don't merge into other people's open PRs as a side effect.
- Quiet changes to what teammates see belong in an announcement, not silently.

## Verify
- Issue exists and links the original message; branch pushed; screenshots delivered (one per message) and acknowledged.
- After merge: base contains the commit, remote feedback branch deleted, worktree removed, original thread has the sha.
