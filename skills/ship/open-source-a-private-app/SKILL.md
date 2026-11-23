---
name: open-source-a-private-app
description: Publish a private app as a fresh public repo (scrubbed, one commit, CC0) with demo personas and a mechanical verifier.
---

# Open-source a private app

**When to use:** "make this public", "open-source the app", "publish a clean copy". The private repo's history and internal bits must never go public; you publish a *snapshot* into a **new** repo.

## Decisions to settle first (then don't re-ask)
- **Fresh single-commit repo.** History holds old credentials and internal names; never publish it.
- The human creates the empty public repo and does the final push by hand.
- License (CC0 / MIT / Apache), who the maintainers/CODEOWNERS are (a team that exists in the *new* org), CI kept or not, dependency bot on or off.
- The public build supports **production auth only plus demo personas**: no mock/staging/test-environment modes, no internal hostnames.

## Steps
1. **Write a snapshot script** (`scripts/open-source/make-public-snapshot.py`) with modes: generate, `--check`, `--init-git --author "Name <email>" --code-owners "@org/team"`, `--verify <folder> [--deep]`. It copies `git ls-files` from a clean checkout equal to origin, then:
   - drops a **blocklist** of paths (internal docs, agent instruction files like `AGENTS.md`/`.claude`/`.agents`, readiness/runbook docs, private fixtures, tests that only make sense internally);
   - rewrites or removes hard-coded hosts: move every test host into an optional env var (unset = production), list them in `.env.example`, use `example.com` placeholders in tests, and make every build script that checks bundles set a placeholder for those vars (an empty string matches everything);
   - neuters internal-only feature flags/stubs by code change *in the private repo first* (a reviewed PR), not by script regex;
   - writes `LICENSE`, README with official store links, SECURITY/CONTRIBUTING/CODE_OF_CONDUCT, and a CODEOWNERS file **into the public copy only** (adding it to the private main would start requesting reviews there).
2. **Demo data**: replace real accounts with made-up personas and fixtures (invent new names; never reuse real test accounts), seeded deterministically; tests and screenshots use only these. Keep a persona picker out of production builds.
3. **Secrets scan**: run gitleaks (checksum-pinned in CI) on the snapshot. Keep an **exact allowlist** of known public values (e.g. client-side API keys that ship in every binary), by file and count; anything else fails. Never use inline `gitleaks:allow`.
4. **Scrub grep** for org names, people, emails, internal hostnames, ticket ids, home-directory paths, bundle/team ids. The public repo gets generic patterns only (emails, keys, home paths, long numeric ids; see this repo's `scripts/scrub-check.sh`). Your org-specific denylist stays in a private file or the private repo's CI: a published denylist is a list of exactly what you were hiding. Bundle ids, team ids, store credentials and project names come from env vars with neutral defaults (`com.example.app`).
5. **Verifier (`--verify --deep`)**: mechanical, not a checklist. Check blocklist absent; history is exactly 1 commit, 1 ref, 0 remotes, clean tree; config executed under several env combinations resolves to production; workflows/scripts reference real files; exact gitleaks set; CODEOWNERS present and not a placeholder.
6. **Negative-test the verifier yourself**: copy the verified folder, break exactly one thing, commit it into the single commit (otherwise the dirty-tree check fires first and hides whether the content check works), run `--verify`, require nonzero **and the right cause**; include an untouched control that must pass. After mutating `.git`, `git reflog expire --expire=now --all && git gc --prune=now`. Expect to find gaps the implementer missed (extra branch/tag at the same commit, a mode regaining a dev setting, a missing check).
7. **Full run on the final commit**: generate -> `--verify --deep` with no `--allow-*` flags; state which edits came after the last full run.
8. Add a weekly + PR snapshot-check workflow (read-only, hosted runners).
9. Hand the human: the folder path, the verify output, and the three commands to create/push. Do not push for them.

## Pitfalls
- The script should refuse a dirty checkout; commit script edits before running.
- `git stash` is repo-wide, not per-worktree; a stash/checkout/pop round trip can pop another branch's stash. Compare with a throwaway worktree or `git show <sha>:path`.
- Copied `node_modules` can carry a stale formatter; `npm ci --ignore-scripts` in the copy.
- Tests built on `git ls-files` need a git repo in the copy; make a throwaway one for `--check`.
- "No X files left" claims need a listing; stubs may remain by design.
- Agent skills/instructions that describe the publishing procedure live *outside* the repo; the control in the repo is the verifier + CI check + runbook.
- Never state "check run green" without the sha; it goes stale in minutes.
- Legal/policy sign-off items (public keys in source, license choice) are surfaced as open questions to a human, with draft wording they can forward; never guess a lawyer's address.
- When asked an open design question and told "you decide", decide, state the decision and the one place a choice was left, then act.

## Verify
- `--verify <folder> --deep` exits 0; every negative-test case exits nonzero for the intended reason; the control passes.
- Scrub script prints OK on the folder; gitleaks findings equal the allowlist exactly.
- `git -C <folder> log --oneline | wc -l` = 1, `git remote` empty, `git status` clean.
