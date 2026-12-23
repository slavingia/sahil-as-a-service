#!/usr/bin/env bash
# Summarize a local CI log: print every job/shard marker and fail on any red/skip/flaky.
# usage: ci-red-gate.sh /tmp/ci-<sha>.log   (adapt the patterns to your CI script's markers)
set -u
log="${1:?log file}"
grep -nE '^(✓|✗)|shard [0-9]+/[0-9]+|passed|failed|flaky|skipped|EXIT' "$log" || true
# Counts come as "failed: 2" / "failed":2 or as Playwright/Jest "2 failed".
if grep -qE '✗|FAILED|DIRTY_TREE|EXIT[= ][1-9]' "$log" ||
   grep -qE '(failed|flaky|skipped)"?: *[1-9]|(^|[^0-9])[1-9][0-9]* (failed|flaky|skipped)' "$log"; then
  echo "VERDICT: NOT CLEAN"; exit 1
fi
grep -q 'EXIT=0\|EXIT 0' "$log" || { echo "VERDICT: no exit marker (incomplete)"; exit 2; }
echo "VERDICT: clean"
