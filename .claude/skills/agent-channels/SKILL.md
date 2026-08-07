---
name: agent-channels
description: Running this repo's agent over Telegram or Discord with persistent sessions, a cron registry, and per-agent isolation — plus what to decide before turning it on. Load before enabling a channel, adding an agent workspace, or scheduling a prompt.
---

# Agent channels

Mechanism comes from the **ClaudeClaw blueprint** by Jay / RoboLabs
([github.com/robonuggets/claudeclaw](https://github.com/robonuggets/claudeclaw),
CC BY 4.0) — channels, multi-agent workspaces, crons, and memory. Read it there
for how; this file is about whether, and about the parts that fail silently.

Nothing here is enabled by default. There is no bot, no token, and no
`--channels` flag in this template.

## Decide these before turning it on

**A channel is a remote input to a session that may be running with permission
prompts off.** Whoever can message the bot can drive an agent that can write and
push. An allow list authenticates the sender, not the instruction. If you run
unattended, the guard hook and the deny list are the only barriers, and neither
of them knows the difference between you and someone who got hold of your bot.

**A channel is an export path.** Anything the agent can read, it can now relay
to a third-party messaging service. Whatever rules govern what leaves this repo —
licence terms, customer data, embargoed material — a chat message is subject to
them and no static check can see it.

**Anything uncertain gets less scrutiny on a phone.** A claim delivered to a
chat window, with no diff and no reviewer, is where a wrong answer is most likely
to be believed. If the agent can discuss anything factual, the uncertainty
belongs in the message, not in a document someone could go read.

**Bun.** The channel plugins run on Bun, not Node. That is a new runtime on
every machine that runs an agent.

Record the answers in `decisions/register.toml` rather than deciding them twice.

## Isolation is what goes wrong

For a second agent, three things must all be true, and each fails silently:

1. Its own `TELEGRAM_STATE_DIR` (or `DISCORD_STATE_DIR`) — without it, agents
   share a bot token and answer as each other.
2. Env vars set in `.claude/settings.local.json`, **not** the shell. Shell
   variables do not reach the MCP subprocess.
3. `.mcp.json` must be `{"mcpServers": {}}` — a channel entry there means two
   processes polling one bot.

`scripts/scaffold-agent.sh --check` asserts all three. Run it before launching.

## Keep tokens out of the tree

Tokens live in `.claude/settings.local.json` or `.claude/<platform>/.env`, both
gitignored along with the state directories. Secret scanners generally do not
match bot tokens, so those ignore rules are the only thing between a token and
your remote. Write the allow list *before* first launch, not after.

## Crons

Claude Code crons are session-only and expire after seven days, so
`cron-registry.json` is the durable list and startup recreates it. Everything in
it ships disabled — a registry read on startup will recreate whatever it finds,
on a machine that may be running unattended.

Schedule reporting and hygiene. Do not schedule anything that commits, pushes,
publishes, or spends real money: those are one config edit away from happening
every day at 9am with nobody watching.
