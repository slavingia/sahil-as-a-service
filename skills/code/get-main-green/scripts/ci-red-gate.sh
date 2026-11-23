#!/usr/bin/env bash
# Summarize a local CI log: print every job/shard marker and fail on any red/skip/flaky.
# usage: ci-red-gate.sh /tmp/ci-<sha>.log   (adapt the patterns to your CI script's markers)
set -u
log="${1:?log file}"
grep -nE '^(✓|✗)|shard [0-9]+/[0-9]+|passed|failed|flaky|skipped|EXIT' "$log" || true
if grep -qE '✗|FAILED|DIRTY_TREE' "$log" || grep -qE 'flaky: *[1-9]|skipped: *[1-9]' "$log"; then
  echo "VERDICT: NOT CLEAN"; exit 1
fi
grep -q 'EXIT=0\|EXIT 0' "$log" || { echo "VERDICT: no exit marker (incomplete)"; exit 2; }
echo "VERDICT: clean"
