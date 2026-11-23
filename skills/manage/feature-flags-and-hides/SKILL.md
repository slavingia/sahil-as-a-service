---
name: feature-flags-and-hides
description: Ship behind flags (dev on, prod hidden) and hide a feature fast when field reports come in. Covers finding every entry point, flipping both tiers, fixing tests, proving the doors are shut, and setting a return condition. Use for staged features and "hide X, it's broken" asks.
---

# Feature flags and hides

## When to use
- A new feature lands before it should be visible to the public.
- "Hide X, we're getting reports it doesn't work."
- Before a deck or brief claims something is or isn't built.

## Flag conventions
- One table, for example `src/config/features.ts`: `myFeature: { prod: "hidden", dev: "enabled" }`.
- Port reference behavior behind a flag that is on in dev and hidden in prod. Flip prod in its
  own reviewed commit, with the owner's quote and the date in a comment.
- Trust flag *values*, not comments. Comments go stale.
- A flag often guards only one choke point while the UI stays mounted. Grep every
  `isEnabled("<flag>")` call site.

## Hiding a feature (about 15 minutes, one PR)
1. **Find every way in, then the one flag behind them:**
   ```bash
   grep -rn "<route-segment>\|<FeatureKey>" --include=*.ts --include=*.tsx src | grep -v __tests__
   ```
   Expect a route guard, a search or directory entry, and a row on some screen. Some features
   have no row at all. Don't invent one to remove.
2. **Flip both tiers**, `{ prod: "hidden", dev: "hidden" }`, with a dated comment naming the
   entry points. Hide dev too, because testers report from dev builds.
3. **Fix tests that pin it visible:** `grep -rln "<FeatureKey>\|<Screen title>" __tests__ e2e`.
   End-to-end specs that assert "the last search result is <title>" break. Rewrite them to be
   independent of position.
4. **Prove every entry point is shut** with a short probe on the dev build: search returns
   nothing, the direct route bounces home, and the screen's text is absent.
5. Run the local CI gate, open the PR, and let the owner merge.

## In the reply, always say
- **Whether the hide is in the build currently in store review.** If the build was cut before
  the PR, offer to pull and re-cut. The owner decides.
- **What "doesn't work" looked like**, and the condition for bringing it back. A hide with no
  return condition becomes permanent by accident.

## Auditing "is X built?"
Check main, then release and feature branches (`git branch -r`, `git log main..origin/release/*`,
open PRs) before you say "not built". Use `git log -S<flag>` to get the decision timeline. Say
"built on branch X, unmerged, flag off in prod" rather than "designed only". Don't give a status
until the audit is back.

## Pitfalls
- A string search that finds nothing doesn't prove the UI is absent. Shared components hide
  strings. Render the screen and look.
- The route guard and the search directory can drift onto different flags. Flip both.

## Verify
- The probe output shows every entry point shut on the dev build.
- CI is green, and the PR body lists the entry points and the return condition.
