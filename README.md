# sahil-as-a-service

The skills, conventions, and stack one person uses to design, build, do product work, navigate
bureaucracy, and **ship** software with AI agents doing most of the typing.

Written while shipping an Expo app with a small team, where most reviewers don't use GitHub.
Most skills assume macOS, `gh`, and an Expo/React Native app. Mote and Servant are optional:
only `setup/*` and the chat-delivery bits need them.

Copy what's useful. Everything here is CC0 (public domain).

**Start here:** `code/expo-app-engineering`, `manage/issue-collab-protocol`, `ship/feedback-loop`.

## The stack

| Layer | What | Why |
|---|---|---|
| Agent | [Mote](https://github.com/slavingia/mote) | A small agent with a home folder of plain files: memory and skills it rewrites itself, four tools, a calendar, a Telegram plugin |
| Coding agents | [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Codex CLI](https://github.com/openai/codex) | Heavy code edits, delegated from the main agent |
| Team chat with agents | [Servant](https://github.com/slavingia/servant) | Self-hosted messaging where humans and agents share channels, threads, DMs. It runs Mote for each reply; coding agents connect over MCP |
| Source + CI | GitHub + `gh` CLI | Issues are the queue, PRs are the unit of work |
| Mobile | Expo / React Native, Xcode simulators, Android emulators, Playwright for web | Agents reproduce and verify on real runtimes, never "should work" |

Any agent that reads `SKILL.md` files works: Mote, Claude Code, Codex, Hermes, and others that follow
the [Agent Skills](https://agentskills.io) format.

## Install

```bash
git clone https://github.com/slavingia/sahil-as-a-service ~/sahil-as-a-service

# Mote
mkdir -p ~/.mote/skills && cp -R ~/sahil-as-a-service/skills/* ~/.mote/skills/

# Claude Code (flattened: one dir per skill)
mkdir -p ~/.claude/skills && for d in ~/sahil-as-a-service/skills/*/*/; do cp -R "${d%/}" ~/.claude/skills/; done
```

Then read [`CONVENTIONS.md`](CONVENTIONS.md) and paste the parts you agree with into your
agent's memory or `AGENTS.md`. The skills follow those conventions.

## Skills

| Group | What's in it |
|---|---|
| `setup/` | Standing up Mote and Servant, Telegram, an issue-to-prototype webhook, getting screenshots and files to humans |
| `design/` | HTML prototypes, slide decks, A/B variants, code-rendered promo videos, UX research reviews |
| `product/` | Plain-language copy, getting a second model's opinion on product calls |
| `code/` | Running an app repo with agents, getting main green, dependency PRs, accessibility audits, research from the terminal, reading findings that only exist in issue images, training a small text classifier |
| `manage/` | How agents work issues with humans, feature flags and fast hides |
| `bureaucracy/` | Compliance docs written from code, launch readiness and go/no-go, stakeholder asks |
| `ship/` | Tester releases (TestFlight + Firebase), feedback loops, open-sourcing a private app |

Each skill is `skills/<group>/<name>/SKILL.md` with: when to use, steps with real commands,
pitfalls, and how to verify. Placeholders are in angle brackets (`<owner>/<repo>`, `<base>`, `<N>`); `scripts/...` paths are relative to the skill's folder.

## What I stopped doing

- **Recurring jobs and polling loops.** Cron jobs that watch CI, triage issues, post status
  feeds, or summarize channels kept breaking, spent tokens, and produced feeds nobody read. Ask
  the agent when you need something. Event-driven webhooks are fine if you really need them.
- **Agent status feeds.** If it matters, it's a reply in the thread where someone asked.

## Adapting

1. Swap the placeholders for your org, repo, reviewers, and bundle IDs, in your private copy.
2. Delete what doesn't apply. Skills are cheap to remove, and stale ones mislead the agent.
3. When the agent hits a pitfall a skill didn't cover, have it patch the skill right away.
   That loop is the whole point.

## Contributing

PRs welcome. Run `./scripts/scrub-check.sh` first. It fails on common
patterns for personal data and credentials, in files and in your unpushed commits. It's a
backstop, so read your own diff too. Keep your own org's names in a private denylist outside the repo
(see the script header).
