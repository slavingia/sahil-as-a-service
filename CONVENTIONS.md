# Conventions

These are the working rules behind the skills: the stuff in the agent's memory that stops a human
from repeating themselves. Take the ones you agree with.

## Doing the work
- **Act, don't narrate.** Treat terse messages ("fix", "go", "both", "you decide", a bare "?")
  as asks to do the thing. Infer the obvious; don't ask.
- **Real output only.** If a build, install, or API call fails, say so and try another way.
  Never show plausible-looking output for something you couldn't run.
- **Reproduce every bug yourself** on a simulator, emulator, or web build before fixing it.
  Don't ask the human for a device. The only thing worth asking for is the app's debug export.
- **Unexpected failure = root cause + a guard** (a test, a lint rule, a check) so it can't recur.
- **Batch your checks.** One script that gathers everything beats ten slow round-trips.
- **A repeated ask means you're stalling.** Reply with findings or a specific question right away.

## Work tracking
- Every ask becomes an issue with a reviewer from the right discipline (research, design,
  content, engineering, QA). Close it when it's pushed, with the commit SHA.
- One bug report = one issue (a table plus a checklist). Close duplicates as not planned, with
  a pointer to the original.
- Close issues only when they're verified done.
- Treat other people's repos as read-only: open a PR and never push to them directly.

## Showing work
- **Every UI change comes with before and after screenshots, without being asked.** "Before"
  means the current store build, not the last commit.
- Do visual QA on what you ship, including messages in chat. Look at the pixels.
- Send screenshots to the human as soon as they exist.
- Screens should look like production: no fixture error banners, and dev-only UI labeled as such.
- On release eve, test the real production build.

## Shipping
- Features go to main behind a flag: on in dev, hidden in prod.
- Lint touched files with the same linter CI uses, at zero warnings.
- Git worktrees for parallel work, each with its own `npm ci`. Don't symlink `node_modules`.
- Auth re-sign-ins and two-factor codes are done by the human. The agent can request a code
  through chat, but it never stores credentials. Credentials pasted into a session are used only
  in that session.

## Copy and design
See `skills/product/plain-language-copy`. In short: plain words, letter-like tone, buttons are
words, and good news first.

## Decks
Black background, real app captures, four slides or fewer. HTML source, PDF output.

## Things that didn't earn their keep
Scheduled cron jobs, polling loops, and agent status feeds. See the README.
