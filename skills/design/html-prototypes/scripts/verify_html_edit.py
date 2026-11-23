#!/usr/bin/env python3
"""Ad-hoc structural/JS integrity probe for a single-file HTML prototype.

Usage:  python3 verify_html_edit.py path/to/index.html

Catches the failure modes that a clean-looking `patch` diff hides:
  - leaked inline-SVG/blob fragments in the markup
  - JS getElementById/querySelector targets that no longer resolve to an id
  - dangling references to removed component classes/ids
  - <div> open/close imbalance
  - missing required structural anchors

Exit 0 = clean, exit 1 = problems (printed). This is AD-HOC verification, not a
test suite — say so when reporting.
"""
import re
import sys

# Component tokens that, if you removed a region this session, should be GONE.
# Override per task by editing this list before running.
REMOVED_TOKENS: list[str] = []  # e.g. ["apphdr", "hdr-msg", 'class="brand"']

# Structural anchors that must survive any edit. Override per prototype.
REQUIRED: list[str] = []  # e.g. ['id="view-guest"', 'id="a-signout"']


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: verify_html_edit.py <index.html>")
        return 2
    p = sys.argv[1]
    h = open(p, encoding="utf-8").read()
    fails: list[str] = []

    for tok in REMOVED_TOKENS:
        if tok in h:
            fails.append(f"leftover reference to removed component: {tok}")

    ids_used = set(re.findall(r'getElementById\(["\']([\w-]+)["\']\)', h))
    ids_defined = set(re.findall(r'\bid=["\']([\w-]+)["\']', h))
    missing = ids_used - ids_defined
    if missing:
        fails.append(f"JS references missing ids: {sorted(missing)}")

    # Leaked inline-SVG path fragment glued to markup (corruption signature).
    if re.search(r">\d,\d+\.\d+z", h) or re.search(r'"\s*>\d[\d.,]+[zZ]\s', h):
        fails.append("garbled SVG/blob fragment leaked into markup")

    opens, closes = h.count("<div"), h.count("</div>")
    if opens != closes:
        fails.append(f"<div> imbalance: {opens} open vs {closes} close")

    for s in REQUIRED:
        if s not in h:
            fails.append(f"missing required anchor: {s}")

    # Sanity: report a couple of useful counts.
    radii = len(re.findall(r"border-radius:\s*\d", h))
    print(f"ids_used={len(ids_used)} divs={opens}/{closes} border-radius_rules={radii}")

    if fails:
        print("FAIL")
        for f in fails:
            print(" -", f)
        return 1
    print("PASS: structural/JS checks clean (ad-hoc, not a full test suite)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
