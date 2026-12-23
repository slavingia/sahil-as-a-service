#!/usr/bin/env bash
# Fails on anything that looks like personal data or a secret, in the files and in the
# messages and identities of commits you haven't pushed yet.
# Generic patterns live here. Your org's own names (company, people, internal hosts,
# ticket prefixes) belong in a PRIVATE denylist outside the repo, one regex per line:
#   SCRUB_DENYLIST=~/.config/scrub-denylist.txt ./scripts/scrub-check.sh
# Never commit that file; publishing a denylist publishes what it hides.
# This is a backstop, not a full secret scanner. Run gitleaks too before a first publish.
cd "$(dirname "$0")/.." || exit 2

email='[a-z0-9._%+-]+@([a-z0-9-]+\.)+[a-z]{2,}'
secret='\bgh[opsur]_[a-z0-9]{16}|github_pat_|\bxox[a-z]-|\bsk-[a-z0-9_-]{20}|\bAKIA[0-9A-Z]{16}|\bAIza[0-9a-z_-]{35}|BEGIN ([A-Z]+ )*PRIVATE KEY'
personal='/Users/[a-z]|/home/[a-z]|\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b|\b[0-9]{9,}\b|\(?\b[0-9]{3}\)?[-. ][0-9]{3}[-.][0-9]{4}\b|\([0-9]{3}\) ?[0-9]{3}[-.][0-9]{4}\b'
pat="$email|$secret|$personal"
# Placeholder addresses. Applied to each match, never to the whole line, so a real secret
# next to an example.com address still fails.
ok='(^|:)(noreply@[a-z0-9.-]+|[^:]*@(users\.noreply\.github\.com|([a-z0-9-]+\.)*example\.(com|org|net)))$'

# grep exits 1 for "no match" and 2 for "broken pattern"; only the first one is fine.
scan() { grep "$@"; [ $? -le 1 ] || { echo "SCRUB ERROR: grep failed (bad denylist regex?)" >&2; return 2; }; }
files() { scan -rnoiE "$1" --exclude-dir=.git --exclude=scrub-check.sh .; }
label() { sed "s/^/$1: /"; }

hits=$(files "$pat") || exit 2
hits=$(printf '%s\n' "$hits" | grep -viE "$ok")

# Unpushed commits: git publishes the author and committer along with the files, and an unset
# user.email becomes login@machine-name.
range=HEAD
git rev-parse -q --verify origin/main >/dev/null 2>&1 && range=origin/main..HEAD
log=$(git log --format='author %an <%ae>%ncommitter %cn <%ce>%n%B' "$range" 2>/dev/null)
machine='^(author|committer) .*<([^@>]*|[^>]*@([^.>]*|[^>]*\.(local|lan|internal|localdomain)))>$'
meta=$(printf '%s\n' "$log" | scan -iE "$machine") || exit 2
msg=$(printf '%s\n' "$log" | grep -vE '^(author|committer) .*<.*>$' | scan -oiE "$secret|$personal") || exit 2

deny="${SCRUB_DENYLIST:-$HOME/.config/scrub-denylist.txt}"
if [ -s "$deny" ]; then
  dpat=$(grep -vE '^(#|[[:space:]]*$)' "$deny" | paste -sd'|' -)
  if [ -n "$dpat" ]; then
    denied=$(files "$dpat") || exit 2
    denied_log=$(printf '%s\n' "$log" | scan -iE "$dpat") || exit 2
  fi
fi

all=$({ printf '%s\n' "$hits" "$denied"; printf '%s\n' "$meta" "$msg" "$denied_log" | grep . | label "unpushed commit"; } | grep . | sort -u)
if [ -n "$all" ]; then
  printf '%s\n' "$all" | head -80
  echo "SCRUB FAIL: $(printf '%s\n' "$all" | wc -l | tr -d ' ') hits"; exit 1
fi
echo "scrub ok"
