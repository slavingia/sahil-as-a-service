---
name: mote-stack
description: Install Mote, give it a home, your skills and its secrets, put it behind Servant for chat, and schedule work with its calendar. Also covers moving from Hermes.
---

# Mote stack (install, home, chat, calendar, models)

**When to use:** setting up [Mote](https://github.com/slavingia/mote) on a Mac you own; "the agent stopped answering"; running work at a set time; changing the model or provider; moving an agent off Hermes.

Mote's README is the source of truth for commands and settings, and `mote --help` lists every command. This skill is the order to do things in and what to check after each.

## 1. Install and first run
1. Needs Python 3.10 or newer and nothing else: `uv tool install git+https://github.com/slavingia/mote` (or `pipx install ...`). Check: `mote --help && mote home`.
2. The first run makes the home, `~/.mote`, and asks who owns the agent (or set `MOTE_OWNER="Name (Org)"`). With no `owner` in `config.json`, Mote does not run.
3. Model: `ANTHROPIC_API_KEY` in the environment that starts Mote, or set `provider`, `model` (and `vertex_project` for Claude on Vertex) in `~/.mote/config.json`. Mote reads the model's key from its own environment only, never from the home, and never hands it to a shell command. Keep it out of chat.
4. Smoke test: `mote "say hi"`. Try anything risky in a throwaway home first: `MOTE_HOME=/tmp/scratch mote "hello"`.
5. Two files are yours: `SOUL.md` (who the agent is, how it talks) and `config.json`. The agent writes the rest itself: `BODY.md` (memory) and `skills/`.
6. `mote git` puts the home under git, one commit per turn, so every change the agent makes to itself can be read (`git -C ~/.mote log --stat`) and taken back (`git revert`). Use it only where one run happens at a time; overlapping runs land in each other's commits.

## 2. Skills, secrets, connectors
- **Skills**: `cp -R ~/sahil-as-a-service/skills/* ~/.mote/skills/`. Any folder with a `SKILL.md`, at any depth, is a skill. Check: `mote recall <a few words from one>` prints lines from it.
- Mote never lists skills in the prompt. The agent finds them with `mote recall` and `grep`, so a skill's description has to say when to use it in the words someone would ask with.
- **Secrets** live beside the skill that uses them: `mote secret skills/github GH_TOKEN` prompts you and saves it (mode 600); `mote secret` lists names by folder. The model writes `$GH_TOKEN` and never sees the value; values are masked in tool output.
- **Connectors**: MCP servers go in `~/.mote/mcp.json`, in the shape of Claude Desktop's file (`mcpServers`). A server's credential goes in `connectors/<name>.env`, referenced as `$NAME` in `mcp.json`. `mote mcp` lists servers, and `mote mcp <server> <tool> '<json>'` calls one with no model.

## 3. Chat: Servant
People talk to the agent in [Servant](https://github.com/slavingia/servant), not in a terminal. Setting that up is in `servant-stack`; what it means for Mote:
- **Nothing of Mote's stays running.** Servant starts `mote` itself, one process for each reply, with the home named in `agent.home` of the server's `config.json`. There is no gateway, port or bot to keep alive, and nothing of Mote's to restart.
- **That home is the agent.** Skills, secrets and connectors go into it, not into `~/.mote`, unless you point Servant at `~/.mote`. Run `mote home` to see which one a shell uses, and prefix `MOTE_HOME=<agent.home>` when you work on Servant's from a terminal.
- **Who may talk to it is Servant's to decide**: its accounts and roles, not a list in Mote. Owners get the full agent; members get it too unless `"agentAccess": "limited"` gives them one with no tools.
- "The agent stopped answering" is then a Servant question. Check the home answers on its own (`MOTE_HOME=<agent.home> mote "say hi"`), then the server's log for its `agent: <command> with its home at <home>` line, then the model's sign-in (section 5).
- To write first (a calendar event, a script), post through Servant's MCP or `node mcp/src/handoff.ts post <conversation> "..."`.
- Sending files from a reply: see `deliver-artifacts-to-humans`.

Mote also ships a Telegram plugin (`plugins/telegram/` in its repo). This stack doesn't use it.

## 4. Work at a set time (calendar)
An event is one file in `~/.mote/calendar/`. Ask the agent to write it, or write it yourself:
```
---
when: 0 9 * * 1-5
run: ./scripts/open-orders.sh
---
Say which of these orders need a person today. Answer [SILENT] if none does.
```
- `when` is five cron fields, `every 15m` (also `h`, `d`), or one local date and time.
- `run` with no prompt below it calls no model and spends no tokens. With a prompt, the model gets the command's output, and no output means the model is not called.
- Nothing runs by itself. Have launchd or cron call `mote calendar run` each minute; it runs what is due and exits. This is the only job Mote needs. launchd has no shell `PATH` or environment, so give it a two-line wrapper with full paths that reads the model's key from a mode-600 file:
  ```bash
  #!/bin/bash
  set -a; . "$HOME/.config/mote/model.env"; set +a
  MOTE_HOME="<agent.home>" exec "$HOME/.local/bin/mote" calendar run      # the path `which mote` prints
  ```
- `mote calendar` shows the past runs with what they said, and the next time of each event.
- Whoever can write a file in `calendar/` can do what the agent can.
- Keep these few. A gate that prints nothing when there is nothing to do is cheap; a feed nobody reads is not.

## 5. Models and the "reauth is human" rule
- Name other models in `models` in `config.json`, on any provider. `mote -m <name> "..."` uses one for a run, and `model: <name>` in a calendar event uses one for that event.
- **There is no silent fallback.** A name Mote doesn't know is an error, and it never runs a model other than the one asked for. So when the main provider's credentials expire, the agent is down until a person signs in again. Configure a second model ahead of time so you can switch with `-m`.
- **Reauth is a human step.** When a provider needs an interactive login, MFA, or a one-time code: start the login flow, hand the human the URL or code, and wait. Do not script around the control, do not store passwords, and if a password is pasted into chat tell them to rotate it. For one-time codes, ask the human's phone (Servant has a `request_code` tool) rather than chat.
- What it costs: every turn prints its tokens, and `mote usage 7` gives the last week as one JSON object.

## 6. No permissions
Mote asks nothing and refuses nothing: every command, edit and connector call runs, in chat, from the calendar and behind Servant.
- What the agent can touch is the machine's to decide. Run it as its own user, or in a container, VM or sandbox, with only the files, network and credentials it should have.
- A page or an issue the agent reads can contain text that tells it what to do, and nothing in Mote stops a command that follows from it.
- For text you don't trust, use fewer tools: `mote --tools bash,mcp` for one run, or a separate home with `"tools": []`, which is a model that can only answer.

## Moving from Hermes
1. Copy the profile's soul into `SOUL.md`, its memory into `BODY.md`, its skills into `skills/`, and each credential with `mote secret`.
2. Point Servant at the new home (`agent` in its `config.json`), restart its worker, then stop the Hermes services. Nothing of Servant's uses them any more, and chats begun on Hermes continue. Servant's `docs/agent.md` has the full steps.
3. What Mote does not have: a webhook receiver, a scheduler that is always up, subagents, a browser that clicks, and approval prompts. Use a connector, a shell command or the calendar. (`issue-to-prototype-webhook` still describes the Hermes webhook platform.)
4. A subagent becomes `mote "<task>"` from the agent's own shell: a new session with the same home and none of the conversation.
5. There is no "Approval required" card any more. What a person's agent may do is set in Servant (roles and entitlements) and on the machine.

## Pitfalls
- "Can't find mote" or "not signed in" under launchd or Servant while it works in your terminal: `PATH` and the key are missing from the service's environment. Give full paths, and put the key in Servant's `agent.envFile` or the wrapper's file.
- A skill or secret added to `~/.mote` that the agent in Servant can't find: Servant uses its own home. Check `agent.home`.
- Keep only real secrets in `.env` files. Every value in one is masked wherever it appears, so a plain URL stored as a secret is masked in every file the agent reads.
- A connector added in the middle of a session is not a tool until the next session; reach it with `mote mcp` in the shell until then.
- A shell command still running after 120 seconds (`background_after`) is not stopped. It goes to the background and its output arrives in the same turn when it ends. A server that never ends should be started as `command > file 2>&1 &`.
- Masking is by exact value. A command that transforms a secret (base64, reversing) can still print it.

## Verify
- `mote "say hi"` answers, and `mote recall <words>` finds a skill you copied in.
- In Servant, a message to the agent gets a reply, and the server's log names the home you expect.
- `mote calendar` shows a next time for each event, and a due event shows up under the past after `mote calendar run`.
- `launchctl list | grep <label>` shows the calendar job, with exit status 0 after its last run.
