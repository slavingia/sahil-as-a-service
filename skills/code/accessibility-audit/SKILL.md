---
name: accessibility-audit
description: Screen-reader (VoiceOver/TalkBack) and Section 508/WCAG-style audit of a mobile app — drive each screen, dump the accessibility tree, READ the spoken transcript, triage tool-vs-app false positives, report root causes. Use for "audit accessibility", "what does VoiceOver say", or before releasing a new screen.
---

# Mobile accessibility audit

## When to use
- Auditing screens for VoiceOver/TalkBack and WCAG/508 conformance.
- A reviewer says "too much to listen to" or "blind users shouldn't hear that first".
- After an audit report someone says "fix them" (root-cause first, see Steps 6).

## Steps
1. **Set up a driveable build.** A debug build attached to the bundler lets a script reach any state through dev globals (sign in as fixture, navigate, set context). On iOS use a simulator and an accessibility-dump tool (`idb ui describe-all --udid <udid> --json`, or an automation CLI's `snapshot`); on Android `adb shell uiautomator dump` or an accessibility scanner. Run the bundler as a background process redirected to a log file — never pipe it through `head` (it exits and kills the bundler).
2. **Confirm you're on your bundle.** Read the build/version line in the dump. A stale embedded bundle looks like "already fixed". If the bundler says "port in use, use another?" the app loaded embedded JS: kill the owner of the port, restart, relaunch.
3. **List screens** in a manifest: `[{id, title, route, persona, eval, settleMs}]`. Use `settleMs` ≥ 2500 for data screens so the tree is realized before dumping.
4. **Run the tool** (any of: a purpose-built auditor that computes speech per screen and runs tree rules, or your own loop: navigate → settle → dump → classify). Keep per-screen outputs: `transcript` (what the screen reader would say, in order) and `findings` (rule, WCAG criterion, severity, element).
5. **READ every transcript.** Rules passing ≠ accessible. Look for: sibling rows where some say ", button" and others don't; toggles speaking raw "1"/"0"; orphaned fragments; tab items announcing inconsistently; decorative/promotional content as the first stop; sighted-only captions; too many stops before the primary action.
6. **Triage before touching app code** — chase each finding to root cause:
   - *Dump timing race*: take a **settled** manual dump a few seconds after the screen is up. If it's clean the finding is tool/timing, not an app bug.
   - *Dump ≠ speech*: platform translations differ from real speech (a switch can dump as "CheckBox, value 1" while the screen reader says "switch, on"). Verify with the real reader on a device when it matters.
   - *Rule false positives*: platform-sized controls (switches) are exempt from target-size rules; a rule that makes a role "interactive" must be re-validated against every other rule that keys on interactivity (target size, list-row).
   - In one real audit, most "app bugs" turned out to be tool gaps; app-side fixes were zero. "Fix them" ≠ add roles blindly.
7. **Findings that survive become rules** in the audit tool (rule + test + doc table), validated against the live app for false positives (e.g. a list-row rule needs ≥3 rows, majority interactive, similar height, short labels). Re-run the *whole* audit after every rule change.
8. **Fixes to apply** (see also `expo-app-engineering/references/screen-reader-patterns.md`): whole-card buttons with full labels; selection state in hints; hide decorative content with all three platform props (`accessibilityElementsHidden`, `importantForAccessibility="no-hide-descendants"`, `aria-hidden`); controls before prose; no placeholder-as-label.
9. **Report**: table `screen | what the reader says | problem | class` split into *true app bugs / tool gaps / intermittent*, honest root cause each. Never claim "0 errors = clean": the transcript read is the audit.

## Pitfalls
- Stale automation sessions cause "ambiguous match / device not found": close sessions, clear session dir, pass the device by the flag the tool expects (UDID vs name).
- Asynchronous screens: dump too early and rows intermittently appear as static text.
- Web builds are not a proxy for native speech; use them only for fast tree-order checks.
- Don't fix by sprinkling `accessibilityRole="button"` to silence a rule.

## Verify
- Every screen in the manifest has a transcript you read; each finding is classified with evidence (settled dump or device check).
- Before/after tree snapshots for each fix; re-audit shows the finding gone and no new findings.
- Report lists unverified items explicitly.
