---
name: servant-stack
description: Self-host Servant (open-source team messaging with agents) with Mote as its agent, connect your coding agent via its MCP, and hand work to reviewers in threads.
---

# Servant stack (self-host, MCP, reviewer handoff)

**When to use:** standing up github.com/slavingia/servant for a team; letting Mote/Claude Code/Codex read and post in Servant; shipping something a person must look at (design, QA, content, sign-off) and you'd rather tell them in a chat than make them open GitHub.

Servant is a Node server (no npm deps), an Expo phone/web app, an optional Mac app, an optional relay for a stable address, and an MCP server. Read the repo's `docs/how-to-setup.md` first, then `AGENTS.md`, `docs/agent.md` and `docs/mcp.md`, before improvising; they are current, this skill is the workflow.

## 1. Self-host
1. Prereqs: Node 22.13 or newer, a Mac or Linux box that stays on, and Mote installed on it (see `mote-stack`).
2. Clone and install: `git clone https://github.com/slavingia/servant ~/code/servant`. The server has no npm dependencies: `cd ~/code/servant/server && node server.mjs` starts it on 127.0.0.1:8787. For a durable install use `deploy/mac/install.sh` (launchd; `--public-url`, `--project-repo` and `--port` set the address, first project and port) or `deploy/linux` (systemd).
3. Server data lives in `server/data/` (or `$SERVANT_DATA_DIR`): gitignored, holds the transport key, databases, `config.json`. Back it up; never commit or paste it.
4. Agent: Servant starts Mote itself, one process for each reply. There is no agent server to run beside it, no port, and no key between the two. In the server's `config.json`:
   ```json
   "agent": { "command": "/full/path/to/mote", "home": "~/servant-agent", "envFile": "~/.config/servant/model.env" }
   ```
   Give `command` as a full path (a launchd or systemd service has no shell `PATH`; the installers write it for you). `envFile` is a mode-600 file holding only the model's key. Check the home answers before restarting the worker: `MOTE_HOME=~/servant-agent mote "say hello"`. The server then logs `agent: <command> with its home at <home>`.
   Owners always get the full agent (shell, files, connectors, memory). With `"agentAccess": "limited"`, members get a home with no tools and no memory: a model that can only answer. Prove the restriction: ask a member's agent to run a shell command; it must be unable to, and the session must show no tool call.
5. Public address: use a **named** tunnel (cloudflared) or the relay, not a quick tunnel, otherwise every restart breaks paired phones. Set `publicUrl` in `config.json`. Keep tunnel credentials mode 600 in a private dir.
6. Invite people with the CLI (`node server/server.mjs invite`), a link that expires; people type their own name when joining.
7. Phone builds and OTA: see the repo's `scripts/` and `docs/`; keep bundle ids, team ids and store settings in env vars, not source.

## 2. Connect your coding agent through the MCP
1. `cd ~/code/servant/app && npm ci --ignore-scripts` (the encryption libraries), then `cd ../mcp && npm ci`.
2. Link as a device: `node src/index.ts link "<workspace link>" "<device label>"`. It blocks until a human approves on their phone (You -> Link a computer). Run it in the background and read its log for the `servant://link-device?...` URL and the code; give both to the owner. The workspace link is any Servant invite link, or the owner's JSON with both `server` and `serverKey`. Never mint owner access to skip the tap.
3. Register it. Claude Code: `claude mcp add servant -- node ~/code/servant/mcp/src/index.ts`. Mote: add it to `~/.mote/mcp.json` under `mcpServers` (`"servant": {"command": "node", "args": ["<full path>/mcp/src/index.ts"]}`), then check with `mote mcp servant whoami '{}'`. A new session has the tools.
4. Tools: `whoami`, `list_people`, `list_conversations`, `read_messages`, `read_thread`, `send_message` (reply in a thread via the root message id), `open_dm` (one id = DM, several = group), `create_channel`, `search`, `ask_agent`, `request_code`, agent-chat helpers.
5. Posts show as the owner with the device label (flagged "posted by agent" on current servers). Say only what is true: "pushed", not "live"; never post secrets, tokens or invite links.
6. No MCP tools in a session (a script, a calendar event)? `node mcp/src/handoff.ts help`: it reads and posts in conversations (`post <conversation> "..." --attach a.png b.png`), updates a release checklist, and lists replies since an ask. For anything else use the MCP client library from a node script (Node 22 strips types; `npx tsx` fails on top-level await). Message objects carry `id`, not `seq`. Thread roots are message ids.
7. Before building any messaging helper, `git fetch && git log origin/main -8` and grep: it probably already exists.

## 3. Hand work to reviewers in Servant, not GitHub
Rule: the person who must act should never have to open GitHub to learn what you're asking.
1. **Resolve who owns which step** from the project's release/stage roster (reviewers per stage: build, design, QA/accessibility, content, sign-off). Read it fresh each time.
2. **Where to post**, in order: the feature's channel if more than one person needs it (name the person per ask); else one group chat of exactly the people with a step (reuse it, never start a second); else a DM for a one-person ask. Never a general channel for review asks. Don't send the same ask to a DM and a channel.
3. **When**: when there is something actionable now. Design as soon as there are real pixels (captures of the real component, light and dark, each state; never mock-ups). Content as soon as the wording exists (every string in the message). QA when a build exists (build number plus where to install). Not when a PR opens; not for progress.
4. **Message shape** (read on a phone by someone who hasn't seen the code):
   - First line: feature and release.
   - Numbered steps for *them*, and what "done" looks like.
   - How to get it (build number + install source, or a link, or attached screenshots, max 4 per post).
   - What is known not to work yet.
   - A date if there is one.
   - "Reply here with what you find; if it's right, say so and I'll tick your stage."
   - No PR numbers as the only reference, branch names, file paths, hashes, internal hostnames, or real user data. A GitHub link may be added "for reference" only.
5. **Read before posting** (`read_messages`) so you don't repeat an ask or miss a reply. Quiet hours: avoid late evening/early morning unless urgent.
6. **Keep the release checklist true.** Set your own cell to `doing` when you start; set a reviewer's cell to `done` only with their words in the thread (quote them in the note); `blocked` plus note when they found a problem, then tell them in the same thread what changed and what to recheck. Mark a release shipped only after the owner confirms.

## 4. The review loop (replies are input, not notifications)
1. After each ask, log it (conversation id, feature, who) so you can later list replies since.
2. At the start of any session touching the feature, read the logged threads first.
3. Turn each reply into a change (or a short reason it can't be done), make it, capture new pixels.
4. Answer in the same thread: feature + release, numbered behaviour changes in plain words, new strings verbatim, what the pictures show (max 4), 1-2 specific questions, "if this is right, say so and I'll mark your step done". New wording caused by a design change is a separate ask to the content owner.
5. Update their cell; tell the owner in one or two lines what came back and what changed.

## Pitfalls
- More than 4 attachments per message is rejected; split the post. A failed post may only show a stack trace; check for `posted <id>`.
- Don't use the agent's own `@agent` mention unless you want Servant's built-in agent to act.
- A person's ask in their *private* agent chat cannot be answered from your session; reply in a DM with them. Channel asks get a threaded reply under the original message.
- Session titles like `servant_ch_<id>_<n>` end in a message number that is **not** part of the channel id.
- A stale checkout may lack newer subcommands (e.g. code requests) and exit 0 with empty output. `git log --oneline | grep -i <feature>` first.
- Notification policy: put real notifications where people actually read them (an agent DM), and keep housekeeping out of the owner's replies.
- Photos of colleagues' chats or personal remarks never go into a shared issue tracker.

## Verify
- `whoami` returns your linked account; `list_conversations` shows the channel/DM you'll post to.
- After posting, re-read the thread and confirm the message and attachments are there; report conversation name plus one line of what was asked.
- Member agent restriction test passes (section 1.4).
