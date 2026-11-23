# Before/after captures for a UI change

## Rules
- Every UI change, including token/palette/rename changes. Light + dark when theme is touched. Label the platform. Add tablet pairs when you touch navigation rails, search, or layout.
- "Before" = what users currently have (the shipped build or the base commit), never a half-edited tree. "After" = your branch.
- Same screen, persona, viewport, locale, and scroll position for both.
- Check the whole screen, not the changed strip: crop the top ~400 px and confirm nothing sits under the status bar/notch.
- Look at both images yourself. Animation/motion changes get a before/after **video** (record a warm launch per branch, cut from the same frame, hstack with labels), not stills.

## Procedure (web, fastest)
```bash
git worktree add ~/wt/before <base> && (cd ~/wt/before && npm ci)
(cd ~/wt/before && E2E_PORT=<free-port> npx playwright test e2e/zz-shot.spec.ts --project=chromium --retries=0)
# repeat for after; compose side by side
python3 - <<'PY'
from PIL import Image
b, a = Image.open('before.png'), Image.open('after.png')
w = Image.new('RGB', (b.width + a.width + 20, max(b.height, a.height)), 'black')
w.paste(b, (0, 0)); w.paste(a, (b.width + 20, 0)); w.save('compare.png')
PY
```
- A throwaway spec is named `zz-*.spec.ts`; **delete before commit**. If you `git stash -u` and the new spec is untracked, copy it to `/tmp` first, then back before `git add`.
- Wait for the target `toBeVisible()` plus ~900 ms for sheet animations.
- Locale shot on a sim: `xcrun simctl launch <udid> <bundle-id> -AppleLanguages "(es)" -AppleLocale "es_ES"`.

## Procedure (simulator)
1. Own sim, own Metro port, `lsof` to confirm the port owner serves your worktree; clear the bundler cache (`npx expo start -c`) before **both** runs.
2. Reach the state via the dev bridge (sign in as fixture, navigate), not coordinates.
3. `xcrun simctl io <udid> screenshot after.png`; hide dev toasts/log overlays first.
4. For "before", check out the base in a second worktree or `git stash`, reload, shoot.

## "Nothing changed" proof (fences, refactors)
```python
from PIL import Image, ImageChops
print(ImageChops.difference(Image.open('before.png').convert('RGB'),
                            Image.open('after.png').convert('RGB')).getbbox())  # None = identical
```
For the fixed surface expect `None`; for the fix pair the bbox should sit on the changed element.

## Flag-hidden screens
Flip the flag in the registry for both runs with a `/* TEMP shot */` marker; revert with `git checkout <registry file>`.

## Verify
- Both PNGs show the expected difference (vision or eyeball), and a stale bundle was ruled out (version chip / unique string visible).
- Media attached with `gh pr comment --attach`; no PNGs committed; `git status` clean of `zz-*` files.
