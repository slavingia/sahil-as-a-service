---
name: issue-collab-protocol
description: How an agent works issues alongside humans. Check ownership, claim, comment as you go, close out, file everything unsaid, and answer "anything left?" in buckets. Use on every tracked issue an agent touches.
---

# Issue collaboration protocol

Agents that work silently produce duplicate PRs and empty issue threads. This protocol costs
about three comments per issue and saves a lot of rework.

## When to use
Every time an agent picks up, fixes, or closes a tracked issue.

## Steps
0. **Check ownership first, even when you're in a hurry:**
   ```bash
   gh pr list --state open --search "<N>"
   gh issue view <N> --comments
   ```
   An earlier claim or an open PR wins. Skipping this is how you build a duplicate of an open PR.
1. **Claim before you touch code:**
   ```bash
   gh label create claimed:agent --color BFD4F2 2>/dev/null || true   # once per repo
   gh issue edit <N> --add-assignee @me --add-label claimed:agent
   gh issue comment <N> --body-file /tmp/claim.md   # who, branch, plan in 2-3 lines
   ```
2. **Comment mid-work** when you learn something: the root cause, a dead end, a scope change,
   or "verified on X".
3. **Hand off** with the PR link, a one-line summary, and where it was verified (simulator,
   device, web, test-only). After merge, post one close-out comment on the *issue*. "Closes #N"
   alone leaves the thread empty for the next person who reads it.
4. **Works as designed:** still comment with the evidence and a citation, close with
   `--reason "not planned"`, and say what *would* help.
5. **The owner says "just merge and close, good enough" on a blocked issue.** That's a scope
   decision. Confirm the PR merged, post one close-out (what shipped, where the deferred material
   lives, what resuming would take), close it, and don't pitch the deferred work again.
6. **The owner gives instructions in issue comments.** "See my comment on N" means:
   `gh api repos/<owner>/<repo>/issues/<N>/comments --jq '.[-2:][] | .body'`. That comment is
   the task. Post the deliverable on the same issue.
7. **At the end of a work burst, file whatever was only said in chat.** Things that existed only
   in chat are lost once the session ends. Open an issue for each of these: platforms you didn't
   check by eye, blockers you can't clear, decisions raised but not made, the doable half of a
   blocked issue, and infra asks that need an admin. Batch them in one script.
8. **"Anything left?"** Run `gh pr list`, `gh issue list`, the main CI conclusion, `git status`,
   and `git stash list | wc -l`. Answer in three buckets:
   - **mine**: open PRs and issues I own
   - **theirs**: uploads, emails, decisions
   - **parked**: things they declined, with the reason

   No narrative.

## Mechanics
- Backticks and `$` in bodies break inline `--body "..."`. Always use `--body-file`.
- If a merge watcher keeps reporting the same failed run, someone probably closed or merged the
  PR. Check `gh pr view N --json state,mergedAt,mergedBy` before you push a fix.
- One bug report = one tracker issue (a table plus a checklist). Close duplicates as not planned
  with a pointer.
- Close an issue only when it's verified done.

## Verify
- Each issue you touched has a claim, a handoff, and a close-out comment.
- `gh issue list --label claimed:agent` shows only work that's really in progress.
