---
name: get-main-green
description: Playbook for "get main green" — run the full CI locally, read every job/shard marker, triage reds (stale spec vs lane vs real defect vs flake vs load), fix one cause per commit, verify on the final head. Use when main or a release branch is red, or before reporting CI status.
---

# Get main green

## When to use
- CI on main is red, flaky, or you are asked "is main green?"
- You are about to say "green" or "failed" from a wrapper's exit code (don't).
- Several PRs must land and you want a combined-head verdict first.

## Steps
1. **Clean start.** `git fetch`, `gh pr list --state open`, use a clean checkout of main (back up dirty files first: `git diff --binary > /tmp/wip.patch`). Revert files that test runs rewrite (screenshots/docs assets). Start your local CI script in the background, logging to `/tmp/ci-<sha>.log`, verdict to `.ci-local/<sha>.json`.
2. **Confirm it actually started**: `head -3` the log after ~8 s. A `DIRTY_TREE`-style abort can exit 0 from the backgrounding wrapper.
3. **Read EVERY marker**: each job ✓/✗, each browser shard `N/M` and its `{passed, failed, flaky, skipped}` line, "all lanes clean", final exit marker. A verdict can cover 1 of 3 shards if the script stops at the first red one — count shard markers. `flaky:1` is NOT clean. Never take Jest totals from the last "Tests:" line (nested suites).
4. **Main moved under you?** The verdict is stale. Say which merges landed, reproduce failures *alone* on the new head (`E2E_PORT=99xx npx playwright test e2e/<spec> --project=chromium --retries=0 --reporter=line`), fix, then run once more on the final head. Don't ask people to freeze merges.
5. **Bucket early.** Once quality/unit jobs are red, kill the full run, group failures by error signature (one cause = one bucket), and let the browser shards continue in the background meanwhile. A lint red on `import/no-unresolved` in a sub-package usually means missing sub-package `node_modules`.
6. **Per failing spec, decide in order:**
   1. Reproduce alone on main (idle machine, own port).
   2. Passes alone → load/OOM/timing: rerun on idle machine with a memory sampler on the red head and last green head; matching curves = headroom, not the merge. Fix by more shards/less parallelism, not by editing specs.
   3. Fails alone → find the owning change (`git log -S '<string>' -- <file>`; cap archaeology at ~1/3 of budget). Stale spec vs real defect: if the app change was intended, update the spec; if not, fix the app.
   4. Spec is skipped/ungated by a lane → run it under its lane config with the **full CI env** (env set only in a webServer block is invisible to the test process). Fix = a lane (config + CI matrix + ignore lists + hygiene test), never a bare `test.skip`.
7. **Skips are hidden failures.** If CI rejects skipped tests, specs gated on an env var silently rot. A new spec must be in *every* ignore list that applies or it reds the browser job.
8. **One commit per cause**, each with a *planted break* that provably fails the test (and a real behavior change, not a no-op prop). Run full unit tests before pushing a test fix. Push via a PR by default; if your policy allows direct pushes to main: `git fetch && git rebase origin/main && git push origin HEAD:main`; never force-push; non-fast-forward → rebase+retry. Never update a branch with `git reset --soft origin/main` (it stages a revert of every merge in between).
9. **Gate traps.** A pre-commit gate that lints the whole repo means one unrelated warning reds every commit: fix it in its own one-line commit. Don't chain `gate && git push` (on gate red nothing is committed and the push publishes someone else's tip). Red unit tests on main block every PR's gate: include the other red's fix in your commit.
10. **Several PRs to land?** Merge them into a detached worktree of origin/main, run full CI there, report "main <sha> + #A #B #C".
11. **Other authors edit/close your PRs**: `gh pr view N --json state,title,commits` before reporting; rerun the spec on main to confirm it's fixed.
12. Time-sensitive specs: pin the clock (`page.clock.setFixedTime`) — unpinned date logic passes weekdays and fails weekends. Autosave labels: wait for `toBeHidden` then `toBeVisible`, or the previous save vouches for the new edit.

## Pitfalls
- Hung test: a shard's finished-row count stops moving → kill your own run after two flat samples, reproduce that test alone.
- "Heap out of memory" + connection refused across a whole shard is not N broken specs (measure first).
- Jest dies in seconds = one suite failing to load (missing native module): stub the first app-level hook in the require chain, don't stack native mocks.
- A planted break that still passes means the suite doesn't pin that value — say so, don't claim coverage.
- Fixture persona built by deep-copying another breaks when a rule changes; change the copy only, then grep neighbor suites that pin equality.
- Your own killed CI run (exit 143) is not a verdict.
- Don't call a status "green" in any message without the SHA of the passing run.

## Verify
- Final verdict file/log is for the current `origin/main` SHA, all shards listed, exit marker read.
- Each fix has its planted-break proof and `git log -1` shows the commit; `git ls-remote origin main` matches your push.
- Report: SHA, job table, what was fixed per cause, what is still red with cause unknown ("crashed 2 of 8 runs, not reproduced idle").

## Reference script
`scripts/ci-red-gate.sh` sketches a gate that prints one verdict line per job and fails on any skip/flaky.
