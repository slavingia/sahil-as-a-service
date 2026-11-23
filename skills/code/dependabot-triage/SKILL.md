---
name: dependabot-triage
description: Triage and merge dependency-bot PRs (Dependabot/Renovate) safely — classify, test each in its own worktree, merge clean ones one at a time, close pinned or failing ones with a concrete reason. Use for "merge the dependabot PRs" or a pile of bump PRs.
---

# Dependency-bump PR triage

## When to use
- "Merge the dependabot PRs", or `gh pr list` shows a pile of bot bumps.
- Also when deciding whether the bot is worth keeping on at all.

## Steps
1. List: `gh pr list --state open --author "app/dependabot" --json number,title,headRefName`. (Renovate: `app/renovate`.) Only touch bot PRs; report human PRs in a table, don't merge them.
2. **Classify before testing**
   - CI-action bumps: confirm the new tag exists and its `runs.using` runtime is supported; run the workflow-hygiene tests/linters. Custom composite actions you pin on purpose stay pinned.
   - Package bumps: compare to what the framework pins (e.g. Expo: `node_modules/expo/bundledNativeModules.json`, `npx expo install --check`). Anything the SDK pins (framework core, native modules, test runner majors, lint-config presets) → close with "moves with the SDK upgrade".
   - Held-by-design packages (exact-pinned for a reason, majors that break typecheck) → close with the concrete error.
3. **Test the survivors**, one worktree each:
   ```bash
   git worktree add ~/wt/dep-N origin/main --detach && cd ~/wt/dep-N
   git fetch origin pull/N/head && git merge --no-edit FETCH_HEAD
   npm ci --ignore-scripts
   npx tsc --noEmit && npx eslint . --max-warnings 0 && npx jest --ci
   ```
   Loop over PRs, write `/tmp/dep-N.result`, run in background and notify on completion.
4. **Runtime-affecting bumps** (SDKs, i18n, browser test tools, formatters): also build the web/native bundle and run the e2e specs that exercise them.
5. **Scanner/test-tool bumps need the spec that uses them** (e.g. an a11y scanner bump flips color-contrast verdicts). Run the full suite that uses the tool, not just unit tests.
6. **Merge one at a time.** Several bumps on one scratch branch conflict in the lockfile. Between merges comment `@dependabot rebase` and poll `gh pr view N --json mergeable` until MERGEABLE. Merge: `gh pr merge N --squash --delete-branch` (add `--admin` only if your policy allows).
7. Formatter/linter bump fails format on a few files: run the formatter and commit onto the bot's branch. Get the branch from `gh pr view N --json headRefName`; never guess it (a guessed name creates a stray remote branch).
8. Test-runner bumps: reinstall browsers (`npx playwright install chromium`) or every spec fails "Executable doesn't exist".
9. After the batch, run the **full** local CI on main in a fresh worktree (`npm ci` first). Read the per-job lines and find any failing spec in the log before saying "green"; quote the SHA of the passing run.
10. Close failing/pinned PRs with a comment stating the concrete reason. Anything the comment promises ("config now ignores X") must exist in config first — verify `ignore:` patterns actually match (`expo-*` does not cover `@expo/*`).

## Deciding to turn the bot off
If most PRs are SDK-pinned noise, delete `.github/dependabot.yml` via a PR, drop it from docs/checklists, verify `git ls-remote --heads origin 'dependabot/*'` is empty, and tell the owner to check Settings → Code security (the API for security-updates settings is often unreadable). Don't re-add it unprompted.

## Pitfalls
- A bump passing unit tests can still redden main later (browser/a11y jobs the quick gate skips). Don't report green without the full run.
- Copied/stale `node_modules` carries an old formatter → false red format gate. `npm ci --ignore-scripts` fresh.
- A PDF/parsing lib pinned exact on purpose: a major bump needs its own PR plus a real-file check.
- Bot only changes behaviour on its next scheduled run; say so after config edits.

## Verify
- `gh pr list --author app/dependabot --state open` shows only intentionally open PRs.
- Full CI on the final main SHA passed (job lines read, not just exit code).
- Every closed PR has a reason comment.
