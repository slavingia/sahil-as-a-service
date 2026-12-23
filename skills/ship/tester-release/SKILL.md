---
name: tester-release
description: Ship an Expo/React Native app to testers, iOS via TestFlight and Android via Firebase App Distribution, diff-gated, with notes and readback.
---

# Tester release (Expo / React Native)

**When to use:** "send out a tester build", "push a new build", or "what's the latest build?". Covers iOS TestFlight (xcodebuild + altool or fastlane) and Android Firebase App Distribution, plus the gate that decides whether to ship at all.

Placeholders: `<app>` (scheme/workspace), `<bundle-id>`, `<team-id>`, `<repo>` = `~/code/<repo>`, `<default-branch>`.

## 1. Gate: only ship when something is new
1. Keep a state file with the last shipped commit: `~/.hermes/state/<app>-last-tester-build`.
2. A cheap gate script (prints nothing when there is nothing to do, so it's safe to run any time):
   - `git fetch origin <default-branch>`; `LAST=$(cat $STATE)`; missing state file -> print "ship manually and write state", exit.
   - `git log --format=%s $LAST..origin/<default-branch> | grep -vE '^Build [0-9]+$|^Bump build'`; empty -> exit silently.
   - Otherwise print the merged subjects, the CI verdict for that head, and `git diff --stat $LAST..origin/<default-branch> -- ios android package.json app.json | tail -1` (empty = JS-only change).
3. If a manual ask arrives and the gate says nothing is new, say so with the last build number and sha; don't rebuild to be helpful.
4. Self-heal generated files: local CI and Xcode rewrite a few tracked files (pbxproj, Podfile.lock, generated screenshots). If no build is running and every dirty path is on that short list, save a patch, restore them, and say so. Anything else dirty is reported, never discarded.
5. Sanity gate before any build: `git pull --rebase origin <default-branch>`, `npx tsc --noEmit`, `npx jest --silent` (check its exit code; never pipe it through grep). Red = do not ship; report the failing output.
6. Check for parallel sessions: `pgrep -fl "xcodebuild archive|altool|gradlew"` and the newest build number already on the stores before choosing yours.

## 2. Build number = timestamp, one script, every pinned location
Use `YYYYMMDDNN` (date + two-digit counter, higher than anything uploaded). It is pinned in several files: `Info.plist` `CFBundleVersion`, `app.json` (`ios.buildNumber`, `android.versionCode`, `version`), `build.gradle` (`versionCode`, `versionName`), `package.json` version, plus any metadata yaml. Write one `scripts/bump-version.sh <build> [<marketing-version>]` that edits all of them, and a test that asserts they agree. **Run the full jest suite after the bump commit**, not only before; a bump can break a consistency test. Commit as `Build <n>` so the gate can ignore it.

## 3. iOS: TestFlight, headless (~15-25 min)
```bash
# pods with the right build profile if your Podfile switches native modules on it
<PROFILE_ENV>=<profile> pod install --project-directory=ios
xcodebuild -workspace ios/<app>.xcworkspace -scheme <app> -configuration Release \
  -destination "generic/platform=iOS" -archivePath /tmp/<app>-$BUILD.xcarchive archive \
  CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM=<team-id> \
  PROVISIONING_PROFILE_SPECIFIER="<profile-name>" "CODE_SIGN_IDENTITY=Apple Distribution"
xcodebuild -exportArchive -archivePath /tmp/<app>-$BUILD.xcarchive \
  -exportPath /tmp/<app>-$BUILD-export -exportOptionsPlist scripts/ExportOptions.plist -allowProvisioningUpdates
unzip -p /tmp/<app>-$BUILD-export/<app>.ipa 'Payload/*.app/Info.plist' | plutil -p - | grep CFBundleVersion   # must equal $BUILD
xcrun altool --upload-app -f /tmp/<app>-$BUILD-export/<app>.ipa -t ios -u "$APPLE_ID" -p @keychain:APP_SPECIFIC_PASSWORD
```
- Run the archive in the background with notify-on-complete; it is the long pole. A tool's `wait` may be clamped to ~60 s, so rely on the notification, not blocking.
- Success marker: `UPLOAD SUCCEEDED`. Then wait for "processing" to finish in App Store Connect before testers can install; poll via the ASC API (a small script) rather than refreshing a page.
- Keychain: store the app-specific password once (`xcrun altool` reads `@keychain:NAME`). `altool` reads it itself, so an agent has no reason to fetch it with `security ... -w` (which can block on a GUI prompt). `security add-generic-password -T <path>` with a nonexistent path aborts silently with exit 0; verify with an altool probe after saving.
- **New iOS entitlement => check the provisioning profile before archiving** (Associated Domains, Push, App Groups). A profile without the capability fails the archive late. Regenerate the profile first.
- Pods must be installed with the same build-profile env as the archive; a module excluded at `pod install` is silently missing in the shipped binary. Assert it (`grep -c <Module> ios/Pods/Manifest.lock` >= 1).
- A mid-ship native fix that lands on the branch after the bump commit changes the shipped hash. Re-write the state file with the real commit that was archived.

## 4. Android: Firebase App Distribution (~20-45 min, via CI)
1. Keep the distribution job out of the default workflow, or gated to `workflow_dispatch` on a release branch, so ordinary pushes don't ship. Generate it with a small script when needed.
2. `git worktree add ~/wt/fb-$BUILD -b release/firebase-$BUILD origin/<default-branch>`; bump `versionCode` to `$BUILD`; commit; push; `gh workflow run <workflow> --ref release/firebase-$BUILD`. Use a branch name, never a bare SHA, as the ref.
3. Pick the `workflow_dispatch` run from `gh run list --branch ... --json databaseId,event,status`; the push also starts a CI run you should ignore.
4. Pin action versions to what your CI host can resolve (self-hosted/enterprise runners often lag the newest majors); a job with unresolvable versions dies at startup.
5. Poll **steps**, not the job: the job `status` lags by minutes. `gh run view <id> --json jobs --jq '.jobs[]|select(.name|test("irebase"))|.steps[]|{name,conclusion}'`. Success: log contains `uploaded new release` and `Share this release`; the share link goes in your report. A trailing `Failed to save ... tar` is the cache step after the upload, not a failure.
6. Source of truth for what testers have: the Firebase App Distribution REST API (`.../projects/<project-number>/apps/<app-id>/releases?pageSize=5`) using a service account with the Firebase App Distribution Admin role (`GOOGLE_APPLICATION_CREDENTIALS`), not a scavenged CLI login.

## 5. Notes, record, report
1. Release notes = **delta only** (what changed since the previous tester build), plain words, no PR numbers or file names. Write them once and reuse for TestFlight "What to test", Firebase notes, and the chat message.
2. Write the state file with the archived commit sha; tag it (`git push origin <tag>` first, then `gh release create <tag> --target <branch-name>`; `--target <sha>` can fail on some hosts).
3. Report (one message): build number, sha, what's in it, iOS status (uploaded / processing / ready to test), Android status with the share link, any platform that failed with the *real* error. Over chat, text is one message and screenshots are separate bare media messages (see `deliver-artifacts-to-humans`).
4. Readback of store state beats memory: query App Store Connect (builds, processing state, beta review) and Firebase (latest release) and quote them.

## Pitfalls
- Improvising instead of following the steps verbatim causes silent misses: wrong profile env, notes posted before upload finished, forgetting the state file.
- Cutting from a release branch: `git checkout <branch> && git pull --ff-only`, bump on that branch, dispatch with that branch as ref, and put the branch in the title so testers can tell builds apart.
- Don't merge or rebase other people's PR branches as a side effect of shipping.
- If two tester builds land within minutes, the later bump must be higher; fetch remote branches named for today's builds to see which counters are taken.
- Build failures: read the first real error in the xcodebuild log (`grep -n "error:" | head`), not the tail summary.

## Verify
- IPA's `CFBundleVersion` equals the bump; `altool` printed `UPLOAD SUCCEEDED`; ASC shows the build as processed.
- Firebase releases API lists the new `buildVersion`.
- State file holds the shipped sha; gate prints nothing afterwards.
