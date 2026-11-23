---
name: compliance-docs-from-code
description: Write or refresh a privacy, security, or accessibility compliance doc (privacy impact assessment, security plan, accessibility conformance report) from greps of the real code. Use when a release changes what data the app touches.
---

# Compliance docs from code

The people who read these docs (privacy officers, security reviewers, accessibility leads)
usually can't read code. They trust the doc, so a sentence that's wrong in it is wrong in an
official filing. An agent is well suited to this work because it can back every claim with a
grep, as long as it says what the grep covered. It's badly suited if it writes from memory.

## When to use
- "Update the privacy assessment for this release", "refresh the security plan", "draft the ACR/VPAT".
- A release adds sign-in, new data types, a new third party, or a new OS permission.
- Leadership asks "what data does the app hold?" and the answer needs to be defensible.

## Steps
1. **Pull the facts in one batch before you write anything.** Adapt this to your stack:
   ```bash
   # hosts the client actually talks to
   grep -rhoE "https?://[a-zA-Z0-9.-]+\.[a-z]{2,}[^\"' \`)]*" --include="*.ts" --include="*.tsx" --include="*.json" src config app.json | sort -u
   # what is persisted on device
   grep -rhoE "(SecureStore|AsyncStorage|localStorage)\.(set|get)Item(Async)?\(\s*[A-Za-z_.]+" --include="*.ts*" src | sort -u
   # third-party SDKs and OS permissions
   grep -nE "firebase|sentry|posthog|amplitude|segment|webview|camera|image-picker|notifications|local-authentication" package.json
   grep -nE "NS[A-Za-z]+UsageDescription" ios/*/Info.plist
   grep -n "uses-permission" android/app/src/main/AndroidManifest.xml
   # is a user identifier ever sent to analytics?
   grep -rn "setUserId\|identify(" --include="*.ts*" src | grep -v node_modules
   # auth model: any secret in the binary? PKCE present?
   grep -rn "client_secret\|clientSecret" --include="*.ts*" src | grep -v test
   grep -rn "code_verifier\|codeChallenge" --include="*.ts*" src
   # what is actually reachable in this release
   grep -nE "prod: \"(enabled|hidden)\"" src/config/features.ts
   ```
2. **Make a facts table** (claim | evidence file:line | true/false) and write only from it.
   Useful distinctions the table forces:
   - A function that's *defined but never called* lets you say "no call that sets a user ID was found in the app source at <sha>". Greps miss native code and SDKs that collect on their own, so name the scope; don't claim more.
   - A feature that's built but flagged off should be described as "present in code, disabled
     this release". Don't just leave it out.
3. **Edit additively and tag the changes.** Mark every new or changed passage inline with
   `[v2.0]` (or whatever this release's revision is). The tags give the reviewer the diff. Leave
   sections about unchanged surfaces alone, even if the wording is dated, and say once at the
   top that they're unchanged.
4. **Model new data honestly.** If the app now *receives and displays* data it didn't collect
   before, give that its own table with a "Received / Displayed" column. Don't inflate the
   "Collected" table.
5. **Keep a "what the app still does NOT do" list** (no data at rest, no biometrics stored, no
   identifying analytics, no contacts or location). Reviewers look for it first.
6. **Add the sections a new capability needs:** an overview of each shell (guest vs signed-in),
   the data-received table, a storage table, interfaces (each external system, the protocol, what
   it gets and what it does NOT get), one row of controls and risks per new mechanism tied to a
   code fact, data locations, and revision history.
7. **Ask the reviewer to confirm what code can't prove.** Legal basis, records
   notices, and data-sharing agreements aren't in the repo. Write "reviewer to confirm"
   inline and repeat the list in the PR body. Never assert them.
8. Open a PR whose body has the facts table, the list of things to confirm, and a count of
   lines changed and tags added.

## Pitfalls
- Writing from memory or from an older version of the doc. Run the greps again for every release.
- Quoting a claim ("the assessment says a future review is required") without opening the doc
  to check it's really there.
- Assuming a dependency in package.json is used. Grep the imports.
- Reading comments in place of values. A flag comment that says "hidden in prod" next to
  `prod: "enabled"` is still enabled.
- Describing the live store binary from repo state. The repo shows what *will* ship. What is
  live is whatever the store says.

## Verify
- Every row in the facts table points to a file:line that still exists on the release commit.
- Searching the doc for `[v2.0]` gives a sensible changelog.
- The PR body lists every item marked "reviewer to confirm".
- The doc names the commit SHA it was checked against.
