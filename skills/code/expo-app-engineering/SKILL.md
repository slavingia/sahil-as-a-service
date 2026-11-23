---
name: expo-app-engineering
description: Repo conventions for an Expo / React Native app worked on by coding agents — worktree per change, headless simulators/emulators, reproduce every bug yourself, feature flags (dev-on/prod-hidden), before+after screenshots on every UI change, zero-warning lint, root-cause on surprises. Use when changing, fixing, or shipping anything in such a repo.
---

# Expo / React Native app engineering with agents

## When to use
- Any feature, bug fix, copy change or UI tweak in an Expo/RN repo that agents (you plus parallel sessions) touch.
- A bug report arrives (issue, chat message, screenshot) and you must decide what to do.
- Before you say "done" on a UI change.

## Steps

### 1. One worktree per change
Never edit inside the main clone: another session may `git checkout` it under you.
```bash
git fetch origin && git worktree prune
git worktree add ~/wt/<topic> origin/main -b <topic>
cd ~/wt/<topic> && npm ci --ignore-scripts
```
- Each worktree gets its **own `npm ci`** (or an APFS clone `cp -Rc <main>/node_modules .`). **Never symlink `node_modules`**: Metro resolves the real path and serves a blank/broken bundle with no error.
- Check `git branch --show-current` and `git status` before any stash/checkout in a shared clone. If the dirty work isn't yours, leave it alone and work in your own worktree.
- Don't park worktrees in `/tmp` (OS sweeps break the `.git` pointer file). Tear down with `git worktree remove <path>` (add `--force` only after checking `git -C <path> status` shows nothing you need); `git worktree prune` if "missing but registered".
- See `references/worktree-pitfalls.md`.

### 2. Reproduce first — you, not the reporter
Don't interrogate a reporter for device/OS/build. Reproduce on whatever matches: web export at the reported viewport, iOS simulator, or Android emulator. Fast order: **web first** (≈2 s/loop), simulator/emulator once at the end for native-only behavior. Ask the reporter *one* question only when a run can't show it (hardware sensor, real account). Check first that it isn't already fixed: grep for the named constant, `git log -S'<string>'`, and test the *shipped* tag, not just main. "Can't reproduce" is a valid, reported outcome — don't change code to chase it.

### 3. Fault-injection seam instead of temp hooks
Give the app a dev-only seam (`__DEV__` globals or a fault service read by the fetch layer) to fail endpoints, add latency, sign in as a fixture persona, navigate to a route. Tests and sim drivers then use the same seam; no throwaway `TEMP` hooks in `queryFn`. If you must add a temporary hook, tag it `TEMP-QA` and `grep -rn TEMP-QA` must be 0 before commit.

### 4. Simulators/emulators headless, own Metro per worktree
- Create a spare simulator for yourself (`xcrun simctl create`/`boot`), own Metro port per worktree; before capturing, confirm *which worktree owns the port*: `lsof -ti:<port>` then `ps -p <pid> -o command=`. Wrong port = screenshot of a stale bundle.
- Screenshots: `xcrun simctl io <udid> screenshot out.png`; video: `xcrun simctl io <udid> recordVideo out.mp4`. Android: `adb exec-out screencap -p > out.png`, `adb reverse tcp:8081 tcp:<port>`.
- A merged PR that adds a native module breaks every rig until the debug binary is rebuilt: `git log --oneline <last-build-sha>..HEAD -- package.json ios/Podfile` non-empty ⇒ `pod install`, rebuild.
- After changing `Podfile`/native config the Podfile.lock checksum is whatever `pod install` wrote; don't revert it.
- Taps that miss usually mean a stale automation session, a modal sheet, or an offscreen element; prefer the dev bridge to coordinates.

### 5. Feature flags: dev-on, prod-hidden
One registry file (`config/features.ts`): `{ dev: "enabled", prod: "hidden" }`.
- "Hold X until launch" = flip to hidden **and add a route guard** (`if (!isEnabled('x')) return <Redirect href="/" />`) — hiding the doors does not close deep links or stale back stacks. Keep an env override for the dev tier so browser tests still cover it.
- Going live must be a one-line flip. Pin both tiers in a unit test.
- Capturing a flagged-off screen: flip the flag with a `/* TEMP shot */` marker for **both** before and after runs, then `git checkout config/features.ts`.

### 6. Before + after on every UI change
No exceptions, including token/palette/rename changes. Same screen, same persona, same viewport; light and dark if theme is touched; label the platform. Procedure and "nothing changed" proof (`ImageChops.difference` bbox = `None`) in `references/before-after-capture.md`. Look at both images yourself before pushing. Attach media to the PR/issue comment (`gh pr comment N --body "![x](./s.png)" --attach ./s.png` on recent gh) — a local path in a PR *body* is a dead link; don't commit screenshots unless they are repo artifacts.

### 7. Accessibility is part of "done"
Whole-card buttons carry the full sentence in the label; a caption only sighted users see is a defect; decorative/promotional content hidden from the screen reader. See `references/screen-reader-patterns.md`.

### 8. Gate, then commit, then push
```bash
npx tsc --noEmit
npx eslint . --max-warnings 0     # the SAME linter/config CI uses; warnings are failures
npx prettier --check . || npx <your-formatter> --check .
npx jest --ci <touched>
```
- Never `--no-verify` on code commits (docs-only is the only exception).
- Any string change: `grep -rn "<old literal>" e2e __tests__` first; accessible names embed copy.
- i18n: every locale in the same commit.
- Commit each discrete change (≤15 min apart); never leave the only copy of work in a stash.
- Rebase, then push: `git fetch && git rebase origin/main && git push` (never force; non-fast-forward → rebase and retry).
- Check `baseRefName` and `additions` before any merge: `gh pr view N --json baseRefName,additions,deletions` (wrong base or +0/−0 PRs merge "successfully" with nothing in them).

### 9. Unexpected failure ⇒ root-cause + guard
When a test, gate, or build fails in a way you didn't predict: find the cause (not the nearest workaround), fix it, and add a guard (test, lint rule, script check) so it cannot recur silently. A measurement that doesn't move across three edits means the measurement or the edit-is-live assumption is wrong — stop editing and verify the bundle you're looking at. A red that fails identically on stashed main is pre-existing; say so with the evidence.

### 10. Claims need evidence
"Green" requires the passing run's SHA after your last push; a pending check is not a pass. Security/regression claims need a grep of the current tree, retracted in one line if disproved. Reply with the artifact first (screenshot strip), then ≤3 sentences.

## Pitfalls
- Stale typed routes after pulling: `.expo/types/router.d.ts` regenerates only on `expo start` — don't "fix" code for a local tsc error CI doesn't have.
- Version strings pinned in several files (app config, plist, gradle, package.json) are guarded by tests; bump via one script, not by hand in a feature PR.
- `gh issue create --label X` with a nonexistent label can abort the whole create; verify with `gh issue list --search`.
- Foreground commands that start servers or background with `&` may be rejected by agent shells; start servers in a background process of their own.
- Parallel sessions: `ps aux | grep -E "xcodebuild|pod install"` before shipping; expect merge races and `git pull --rebase`.
- Never `--delete-branch` while a sibling PR is mid-rebase.
- Simulator/emulator dev builds on an old binary show red boxes that are stale-binary states, not app bugs.

## Verify
- `git status` clean in the worktree; `tsc`, eslint (0 warnings), jest pass; `grep -rn "TEMP" ` for leftover hooks is empty.
- Before/after images exist, were viewed, and are attached.
- `git ls-remote origin <branch>` matches local HEAD; CI on that SHA is green.

## References
- `references/worktree-pitfalls.md`
- `references/before-after-capture.md`
- `references/screen-reader-patterns.md`
- `references/web-first-proof-loop.md`
