# Worktree + toolchain pitfalls

- **Check the branch before touching a shared clone.** Parallel agents sometimes leave the main clone on their branch with uncommitted work. Run `git branch --show-current`; if it isn't yours, don't touch it: work in your own worktree. If someone's stash was dropped:
  ```bash
  git fsck --no-reflog --lost-found | awk '/dangling commit/{print $3}' > /tmp/d.txt
  for c in $(cat /tmp/d.txt); do git show -s --format="%ci %h %s" $c; done | sort -r | head -3
  git stash store -m "RECOVERED" <sha>
  ```
  Untracked files are not in a plain stash; check them separately.
- Do release/build work in `git worktree add ~/wt/<job> origin/main --detach`.
- `/tmp` gets swept by the OS: a worktree's `.git` pointer file can vanish. Restore: `echo "gitdir: <main>/.git/worktrees/<name>" > <wt>/.git`. Mass `D` in `git status` after a sweep: commit real changes first, then `git checkout -- .`.
- Copying `node_modules` between temp worktrees can silently drop files (symptom: `Cannot find module '../lib/tsc.js'`). Re-copy from the canonical clone, or just `npm ci`.
- **Never symlink `node_modules` into a worktree**: Metro resolves real paths → blank web bundle, no error.
- **Several Metros, several worktrees**: confirm the port owner (`lsof -ti:<port>`; `ps -p <pid> -o command=`) before capturing evidence.
- `git worktree add` says "missing but already registered": `git worktree prune`, then add. Tear down with `git worktree remove` and `git branch -d`; reach for `--force` / `-D` only after confirming nothing unpushed is there.
- A stale native cache copied into a new worktree (`android/.cxx`, `android/build` inside node_modules packages) breaks CMake with "missing and no known rule": delete those dirs before `assembleDebug`, and set `ANDROID_HOME` (worktrees have no `local.properties`).
- `git revert --no-edit HEAD` (no `-q`).
- Playwright renders can run from any worktree with intact node_modules via `createRequire('<wt>/package.json')`.
- Updating a branch: rebase onto origin/main, never `git reset --soft origin/main` (stages a revert of everything in between). Mid-rebase, `--theirs/--ours` are swapped; name the ref explicitly: `git checkout origin/main -- <path>`.
