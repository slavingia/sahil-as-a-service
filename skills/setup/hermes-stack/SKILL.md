---
name: hermes-stack
description: Install Hermes Agent, run its gateway as a launchd service, lock down Telegram, restart safely, add webhooks and model fallback.
---

# Hermes stack (install, gateway, Telegram, webhooks, fallback)

**When to use:** setting up Hermes Agent (Nous Research) on a Mac you own; adding a person to the Telegram bot; "the bot stopped answering"; reacting to GitHub/CI/payment events with a local agent run; keeping the agent alive when one model provider's credentials expire.

Docs are the source of truth for flags: https://hermes-agent.nousresearch.com/docs. This skill is the operating experience on top.

## 1. Install and first run
1. Install per the docs, then check: `hermes --version && hermes config show`.
2. Pick a model/provider: `hermes config set model.provider <provider>` and `hermes config set model.default <model>`. Put API keys in `~/.hermes/.env`, never in chat. (The webhook secret below is the one value that lives in config.yaml; keep that file mode 600.)
3. Smoke test: `hermes chat -Q -q "say hi"`.
4. Keep everything under `~/.hermes/` (config.yaml, .env, skills/, scripts/, logs/, cron/). Back up `config.yaml` and `.env` before editing by hand.

## 2. Gateway as a launchd service
1. `hermes gateway install` creates the LaunchAgent (label usually `ai.hermes.gateway`). Check: `launchctl list | grep hermes` and `ps aux | grep 'gateway run' | grep -v grep`.
2. Logs: `~/.hermes/logs/gateway.log` (inbound messages, auth blocks, errors), `agent.log` (per-call token counts).
3. Health: if you enabled the API server, `curl -s localhost:<port>/health`.
4. Anything that must outlive a chat session (watchers, tunnels, listeners) belongs in its own launchd job, not a `terminal(background=true)` child: those die with the session and with every gateway restart.

## 3. Telegram, allowlist first
1. Create the bot with BotFather, put `TELEGRAM_BOT_TOKEN` in `~/.hermes/.env`.
2. **Set `TELEGRAM_ALLOWED_USERS` (comma-separated numeric IDs) before anything else.** `*` means anyone who finds the bot can drive an agent with your shell. Related: `TELEGRAM_GROUP_ALLOWED_USERS`, `TELEGRAM_GROUP_ALLOWED_CHATS`.
3. Adding someone: don't ask them for an ID. Their blocked attempt is logged:
   `grep 'Blocked unauthorized user' ~/.hermes/logs/gateway.log | tail`
   Confirm the ID with the person out of band (they tell you the time they messaged, or their username matches) before granting: whoever messaged last is not necessarily them.
   Append the ID to the env line with a tiny python replace (assert the old line is present, assert the new ID is not), then `grep -E '^TELEGRAM_ALLOWED_USERS=' ~/.hermes/.env`.
4. Restart to apply (env is read at startup), see section 4.
5. Symptom "they replied to something the agent never saw" is nearly always an allowlist block, not message loss.

## 4. Restarting safely
- The gateway cannot be restarted from a command running inside its own session: SIGTERM kills the very command. Do it from outside, or self-schedule a kick:
  1. Write `~/.hermes/scripts/kick-gateway.sh` with `launchctl kickstart -k "gui/$(id -u)/ai.hermes.gateway"`, `chmod +x`.
  2. Schedule it as a one-shot no-agent cron job about a minute out. launchd brings the gateway back.
  3. Verify a new PID and that a trivial terminal command returns output.
- **A restart kills every child of the old gateway.** Never kick while background builds or delegated agents are running; they die silently with 0-byte output.
- A restart also rotates any quick-tunnel URL (see section 5).
- Don't `sleep` for 90 s to "wait for reconnect": your next message interrupts it. Report state and let the human ping again.

## 5. Webhooks: events in, local agent run out
Flow: `source --POST--> public URL (tunnel) --> localhost:8644 gateway webhook platform --> agent run with your prompt`.
1. Enable in **config.yaml** (the `.env` flag alone is not read):
   ```bash
   hermes config set platforms.webhook.enabled true
   hermes config set platforms.webhook.extra.port 8644
   hermes config set platforms.webhook.extra.secret "$(python3 -c 'import secrets;print(secrets.token_hex(32))')"
   ```
2. **Grant the route real tools.** Webhook runs default to a restricted toolset (no terminal/file/gh), so the agent answers "I don't have tools". Set `platform_toolsets.webhook` to a real YAML list (`- hermes-cli`). `hermes config set` stores a list as a *string*; fix the one line by hand, then validate with the Hermes venv python + yaml. Only do this when the prompt is fixed AND it allowlists the event sender: HMAC authenticates the source (GitHub), not the person who wrote the issue. See `issue-to-prototype-webhook`.
3. Subscribe: `hermes webhook subscribe <name> --events "issues" --secret "<secret>" --prompt "$PROMPT"`. The prompt supports `{dot.notation}` payload refs. It must be fully self-contained: the run has no chat history, so bake in repo, rules, exact steps, an "only act if action==opened, else reply SKIP" guard, and "verify every side effect from command output, report real errors".
4. Run the gateway, expose it: `cloudflared tunnel --url http://localhost:8644` (quick tunnel URLs are **ephemeral**; for durability use a named tunnel with a hostname you own, and a launchd job for it). Register the hook on the source (GitHub: `gh api -X POST repos/<owner>/<repo>/hooks --input hook.json`, content_type json, same secret).
5. No public URL option (once: `gh extension install cli/gh-webhook`): `gh webhook forward --events=issues,issue_comment --repo=<owner>/<repo> --url=http://127.0.0.1:<port>/` (needs `admin:repo_hook`). An unclean exit leaves a stale hook that blocks the next start; have the wrapper delete it first. Events sent while it is down are lost.
6. Subscription edits hot-reload (`~/.hermes/webhook_subscriptions.json`); toolset/platform changes need a gateway restart.
7. Debounce and dedupe: GitHub redelivers on restart. Key work on delivery/comment id, debounce bursts (e.g. 60 s), re-read items from the API just before acting.
8. Headless runs hang on the dangerous-command approval prompt because nobody can approve. Give webhook runs a narrow job and pre-approved commands.

## 6. Model fallback and the "reauth is human" rule
- Configure a second provider so one expired credential doesn't take the agent down:
  `fallback_providers: [{provider: <other-provider>, model: <model>}]` in config.yaml. Probe each model/region with a real request before calling it available.
- **Reauth is a human step.** When a provider needs an interactive login, MFA, or a one-time code: start the login flow in the background, hand the human the URL/code, wait. Do not script around the control, do not store passwords, and if a password is pasted into chat tell them to rotate it. For one-time codes, ask the human's phone (Servant has a `request_code` tool) rather than chat.
- Keep sessions token-frugal: lower `compression.threshold`, grep skills/logs instead of dumping them. `grep "API call #1:" ~/.hermes/logs/agent.log | tail` shows input tokens and cache ratio.

## Pitfalls
- `hermes config get` doesn't exist; use `config show`. `hermes tools` needs a TTY.
- `config.yaml`/`.env` may be protected from file tools; use `hermes config set` or a shell python snippet (back up first).
- After any cron `update` or hand edit of `jobs.json`, check the job's stored prompt isn't a truncated preview.
- Fewer scheduled jobs beat more. When failures pile up, offer removal over repair.
- Terminal returning empty output for everything after weeks of uptime: check the gateway's open file descriptors (`lsof -p <pid> | wc -l`); a socket leak can exhaust select(). Restart via the kick.
- "Not responding to my Telegrams" triage, one batch: process alive? inbound lines in gateway.log? `Failed to send` / ConnectError? `curl https://api.telegram.org/` vs github.com. Inbound present + send failures = outbound network is blocked, not a Hermes bug. Inbound absent = allowlist or gateway down. A gateway stuck in a reconnect loop for days: kick it.

## Verify
- `launchctl list | grep hermes` shows the job with a PID; `gateway.log` shows a fresh start line after a kick.
- A message from an allowlisted account appears as `inbound message`; one from another account appears as `Blocked unauthorized user`.
- `hermes webhook list` shows the route; the source's delivery list shows 200s; the *real* side effect (comment, PR, release) exists, not just the agent's claim.
