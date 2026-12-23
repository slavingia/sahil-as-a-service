---
name: mote-stack
description: Install Mote, give it a home, your skills and its secrets, lock down Telegram, keep it running under launchd, and schedule work with its calendar. Also covers moving from Hermes.
---

# Mote stack (install, home, Telegram, calendar, models)

**When to use:** setting up [Mote](https://github.com/slavingia/mote) on a Mac you own; adding a person to the Telegram bot; "the bot stopped answering"; running work at a set time; changing the model or provider; moving an agent off Hermes.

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

## 3. Telegram, allowlist first
Telegram is a plugin: one file that is not part of Mote.
1. Make the bot with BotFather. Get each person's numeric user ID (they write to @userinfobot).
2. Load it: `cp <mote checkout>/plugins/telegram/telegram.py ~/.mote/plugins/telegram.py`, and add `"plugins": ["telegram"]` to `config.json`.
3. Put both secrets in `~/.mote/plugins/telegram.env` (mode 600):
   ```
   TELEGRAM_BOT_TOKEN=<token>
   TELEGRAM_ALLOWED_USERS=<id>,<id>:ada
   ```
   `<id>:ada` also names the person, so the agent keeps what it learns of them in `users/ada.md`.
4. Run `mote telegram` and keep it running (section 4).
- **The allowlist is the only door.** The agent has a shell and asks no permission, so the plugin refuses to start without `TELEGRAM_ALLOWED_USERS`.
- **Adding someone**: a message from anyone not on the list gets no answer and leaves no log line, so you can't read their ID off a blocked attempt. Ask for the ID, confirm it out of band (a username in a chat is not proof), append it, then restart the plugin: the file is read at startup.
- Symptom "they wrote and the agent never answered" is nearly always the allowlist, not message loss.
- In a chat: `/new` starts a new session, `/stop` ends the running turn. A message sent mid-turn goes to that turn. In a group the agent only gets messages that name the bot or reply to it.
- Writing first: `mote telegram send <chat> <text>` (`-` reads the text from stdin; `--file <path>` sends a file with the text as its caption). Use it from a calendar event or a script.
- Sending files from a reply: see `deliver-artifacts-to-humans`.

## 4. Keep it running (launchd)
`mote telegram` is the one long-running process; Mote itself has no daemon.
1. launchd does not have your shell's `PATH` or environment. Give it a two-line wrapper with full paths, and keep the model's key in a mode-600 file that the wrapper reads:
   ```bash
   #!/bin/bash
   set -a; . "$HOME/.config/mote/model.env"; set +a
   exec "$HOME/.local/bin/mote" telegram      # the path `which mote` prints
   ```
2. Point a LaunchAgent at the wrapper with `KeepAlive` on and stdout/stderr going to log files. Check: `launchctl list | grep <label>` shows a PID, and the log has the plugin's line `telegram: @<bot> answers N user(s)`.
3. Restart: `launchctl kickstart -k "gui/$(id -u)/<label>"`.
- **A restart kills every turn in flight.** Each chat is a child process of the plugin, and so is everything those turns started. Never restart while a build or a long task is running, and don't restart it from inside a Telegram turn: the command dies with the turn.
- Anything else that must outlive a chat (a tunnel, a watcher) gets its own launchd job.

## 5. Work at a set time (calendar)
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
- Nothing runs by itself. Have launchd or cron call `mote calendar run` each minute; it runs what is due and exits.
- `mote calendar` shows the past runs with what they said, and the next time of each event.
- Whoever can write a file in `calendar/` can do what the agent can.
- Keep these few. A gate that prints nothing when there is nothing to do is cheap; a feed nobody reads is not.

## 6. Models and the "reauth is human" rule
- Name other models in `models` in `config.json`, on any provider. `mote -m <name> "..."` uses one for a run, and `model: <name>` in a calendar event uses one for that event.
- **There is no silent fallback.** A name Mote doesn't know is an error, and it never runs a model other than the one asked for. So when the main provider's credentials expire, the agent is down until a person signs in again. Configure a second model ahead of time so you can switch with `-m`.
- **Reauth is a human step.** When a provider needs an interactive login, MFA, or a one-time code: start the login flow, hand the human the URL or code, and wait. Do not script around the control, do not store passwords, and if a password is pasted into chat tell them to rotate it. For one-time codes, ask the human's phone (Servant has a `request_code` tool) rather than chat.
- What it costs: every turn prints its tokens, and `mote usage 7` gives the last week as one JSON object.

## 7. No permissions
Mote asks nothing and refuses nothing: every command, edit and connector call runs, in chat, from the calendar and behind `mote serve`.
- What the agent can touch is the machine's to decide. Run it as its own user, or in a container, VM or sandbox, with only the files, network and credentials it should have.
- A page or an issue the agent reads can contain text that tells it what to do, and nothing in Mote stops a command that follows from it.
- For text you don't trust, use fewer tools: `mote --tools bash,mcp` for one run, or a separate home with `"tools": []`, which is a model that can only answer.

## Moving from Hermes
1. Copy the profile's soul into `SOUL.md`, its memory into `BODY.md`, its skills into `skills/`, and each credential with `mote secret`.
2. **Stop the Hermes gateway before starting `mote telegram` on the same bot token.** Only one program can poll a bot; two give HTTP 409 and the plugin retries until the other stops.
3. What Mote does not have: a webhook receiver, a scheduler that is always up, subagents, a browser that clicks, and approval prompts. Use a connector, a shell command or the calendar. (`issue-to-prototype-webhook` still describes the Hermes webhook platform.)
4. A subagent becomes `mote "<task>"` from the agent's own shell: a new session with the same home and none of the conversation.
5. File lines in replies change on Telegram: see `deliver-artifacts-to-humans`.

## Pitfalls
- A service that "can't find mote" or "isn't signed in" under launchd while it works in your terminal: `PATH` and the key are missing from the service's environment. Use the wrapper.
- Keep only real secrets in `.env` files. Every value in one is masked wherever it appears, so a plain URL stored as a secret is masked in every file the agent reads.
- A connector added in the middle of a session is not a tool until the next session; reach it with `mote mcp` in the shell until then.
- A shell command still running after 120 seconds (`background_after`) is not stopped. It goes to the background and its output arrives in the same turn when it ends. A server that never ends should be started as `command > file 2>&1 &`.
- Masking is by exact value. A command that transforms a secret (base64, reversing) can still print it.

## Verify
- `mote "say hi"` answers, and `mote recall <words>` finds a skill you copied in.
- A message from an allowlisted account gets a reply; one from another account gets none.
- `mote calendar` shows a next time for each event, and a due event shows up under the past after `mote calendar run`.
- `launchctl list | grep <label>` shows the job with a PID, and a new PID after a kick.
