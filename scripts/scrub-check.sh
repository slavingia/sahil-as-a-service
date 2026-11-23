#!/usr/bin/env bash
# Fails on anything that looks like personal data or a secret.
# Generic patterns live here. Your org's own names (company, people, internal hosts,
# ticket prefixes) belong in a PRIVATE denylist outside the repo, one regex per line:
#   SCRUB_DENYLIST=~/.config/scrub-denylist.txt ./scripts/scrub-check.sh
# Never commit that file; publishing a denylist publishes what it hides.
cd "$(dirname "$0")/.."
pat='(@[a-z0-9.-]+\.(com|gov|org|net|io)\b|/Users/[a-z]|/home/[a-z]|gho_|ghp_|github_pat_|xox[bpa]-|sk-[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|BEGIN (RSA|OPENSSH|EC|PGP) PRIVATE|\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b|\b[0-9]{9,}\b)'
deny="${SCRUB_DENYLIST:-$HOME/.config/scrub-denylist.txt}"
if [ -s "$deny" ]; then pat="${pat%)}|$(grep -v '^#' "$deny" | grep -v '^$' | paste -sd'|' -))"; fi
hits=$(grep -rniE "$pat" --exclude-dir=.git --exclude=scrub-check.sh . | grep -viE 'example\.(com|org)|noreply' || true)
if [ -n "$hits" ]; then echo "$hits" | head -80; echo "SCRUB FAIL: $(echo "$hits" | wc -l | tr -d ' ') hits"; exit 1; fi
echo "scrub ok"
