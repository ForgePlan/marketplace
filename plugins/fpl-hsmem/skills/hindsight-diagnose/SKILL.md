---
name: hindsight-diagnose
description: |
  The full diagnostic when memory is not doing what it should: server reachable, bank resolved as
  intended, hooks actually firing, config not overridden somewhere you forgot, and jobs completing.
  Written to distinguish the failure modes that look identical from the outside — a dead server and
  an empty bank both return nothing.
  EN: Six-step integration diagnostic with a remediation per finding. Use for "recall never fires",
  "retain seems broken", "I do not see memory happening", or before changing settings. NOT a
  content audit — whether the bank is worth having is /fpl-hsmem:audit-bank.
  RU: Диагностика интеграции в шесть шагов, с лечением на каждую находку. Для «recall не срабатывает»,
  «retain не сохраняет», «память вообще не работает» или перед правкой настроек. НЕ аудит содержимого
  — стоит ли этот банк держать, отвечает /fpl-hsmem:audit-bank.
  Triggers: "memory isn't working", "recall never fires", "retain is broken", "diagnose hindsight",
  "hooks not running", "память не работает", "recall не срабатывает", "retain сломан",
  "диагностика hindsight", "хуки не запускаются"
hindsight-tools: [memory_status, memory_get_current_bank, mental_model_list, memory_operations, bank_config_get]
extra-tools: [Bash, Read]
allowed-tools: mcp__hindsight__memory_status, mcp__plugin_fpl-hsmem_hindsight__memory_status, mcp__hindsight__memory_get_current_bank, mcp__plugin_fpl-hsmem_hindsight__memory_get_current_bank, mcp__hindsight__mental_model_list, mcp__plugin_fpl-hsmem_hindsight__mental_model_list, mcp__hindsight__memory_operations, mcp__plugin_fpl-hsmem_hindsight__memory_operations, mcp__hindsight__bank_config_get, mcp__plugin_fpl-hsmem_hindsight__bank_config_get, Bash, Read
---

# Diagnose Hindsight integration

Run a structured six-step diagnostic. Report expected inactive states separately from failures.
Keep it read-only: do not enable hooks, change registrations, or create banks.


## Model tier

**This skill asks for tier C for the checks, B for the diagnosis.**

Running the six checks is mechanical. The
value is in distinguishing failures that look identical from outside — a dead server and an empty
bank both return nothing, and reporting the wrong one sends someone to fix the wrong thing.

`model:` values like `opus` / `sonnet` / `haiku` are Claude Code names, not the
requirement. On another runtime substitute whatever serves this tier there, and when you cannot
tell, miss **upward**. Saving cost means giving a skill less work, not a weaker model.

## Step 1 — Configuration and server reachability

Use the canonical project resolver: nearest `.hindsight.json` from cwd, bounded by the git
toplevel; outside a repository, the walk stops at `$HOME`, and outside both only cwd is checked.
`$HOME/.hindsight.json` is never read. Check `.hindsight-disabled` in cwd or beside the resolved
config and `HINDSIGHT_DISABLED` values `1`, `true`, `yes`, or `on` (case-insensitive). Missing
config or explicit opt-out is expected inactivity: make no network request or bank call. No tools
may also mean invalid config or unavailable client; do not infer which without evidence. Invalid
config has one redacted diagnostic. Never print raw config, tokens, token-file contents, or
secret-bearing output.

For a valid opted-in config, the resolved endpoint is its configured `url`, overridden only by
`HINDSIGHT_URL`. Report API compatibility only when the response establishes the supported range
(>=0.10.2 and <0.11.0). Verify bank access only with evidence of a successful upstream read
(returned stats, privacy data, or successful page data); a tool response alone does not establish
bank access or compatibility.
A verified upstream read does not establish a separate `/health` result.
When specifically diagnosing reachability, `/health` and `/version` may be checked read-only.
A failed request does not establish a local or Docker deployment. Report only a safe endpoint
(with credentials and sensitive URL components omitted); do not suggest deployment-specific
fixes until the selected endpoint is known. Do not create or substitute a server.

## Step 2 — Bank resolution

- Call `memory_get_current_bank` when available. If absent, report the client/configuration as
  unavailable or unverifiable; do not infer missing, disabled, or invalid configuration from that
  alone.
- Compare the resolved bank with the user's intended bank/current project context, not only
  `defaultBank`. Use `defaultBank` when no intended bank is specified. Confirm any intended bank
  is in the configured `banks` allowlist, and pass that same bank to every bank-scoped call.
- Distinguish client refusal (not allowed) from a bank absent from the configured server and from
  endpoint/network failure. Never infer one from another.
- Missing/disabled configuration is inactive, not a bank-resolution failure. If configured
  metadata says the bank is refused, check the project allowlist and server bank list; do not
  widen the allowlist or create a bank.

## Step 3 — Bank content and response fields

- Call `memory_status` and `mental_model_list` for the selected intended/default bank; pass the
  same bank to each bank-scoped call. Report counts only when returned; otherwise `Stats:
  UNAVAILABLE`, never zero by assumption.
- Report each returned privacy field (masking, raw transcript storage, audit); mark a field
  `UNKNOWN` only when unavailable or failed. Verify bank access only with evidence of a successful
  upstream read: returned stats, privacy data, or successful page data. A tool response with
  `Stats: UNAVAILABLE` and `Privacy: UNKNOWN` alone is not proof. A successful read does not prove
  separate `/health`, retention success, or a full privacy audit.
- Zero memories may be expected in a new or intentionally curated bank. With `autoRetain: false`,
  do not suggest waiting for more turns or enabling automatic retention as diagnosis.
  - Mental models = 0 → either new bank, or user hasn't created any
    (suggest `mental-model` skill)

## Step 4 — Hook policy and optional state

Inspect `autoRecall` and `autoRetain` only in the project config; both default to false. Retain
state is under `${CLAUDE_PLUGIN_DATA}/state` when set, otherwise `~/.hindsight/state`. Missing
`turns.json` and `retention.json` is normal when auto-retain is off. State files do not prove recall
works.

Only inspect hook registration or state when relevant and already authorized. In Claude plugin
mode, registration belongs to the plugin; in direct Codex/OMP mode, it belongs to that host's
configuration. Do not enable hooks, alter registrations, or infer success from a recent mtime.
Use `memory_operations` for a relevant retention result. A bank's existence does not authorize
enabling hooks.

## Step 5 — Config resolution

Use Step 1's canonical resolver and configuration result; do not independently rediscover or
reinterpret configuration. Distinguish endpoint configuration from a verified compatible API
response and bank access. Verify bank access only with evidence of a successful upstream read
(returned stats, privacy data, or successful page data); `Stats: UNAVAILABLE` plus
`Privacy: UNKNOWN` alone is not proof. Report stats and privacy independently, preserving
`UNAVAILABLE` and per-field `UNKNOWN`. `HINDSIGHT_API_KEY` is used only with a
`HINDSIGHT_URL` override. Report `config_file`, `default_bank`, `allowed_banks`, and
`token_source` only when returned by `memory_get_current_bank` or safely inspected. Never print
credentials, raw config, token values, token-file contents, or secret-bearing output.

## Step 6 — Opt-out result

Step 1 checks `.hindsight-disabled` and `HINDSIGHT_DISABLED` values `1`, `true`, `yes`, or `on`
(case-insensitive) before any network request. If an opt-out is present, report it and stop without
calling the server. Do not remove the marker, activate the integration, or enable hooks as
remediation.

## Final summary

```
Hindsight diagnostic
─────────────────────
Server:     <verified compatible bank response | unavailable | inactive/unverifiable>
Endpoint:  <configured/unverified | configured; compatible bank response verified | unknown>
Bank:       <selected intended/default bank | not resolved> (<allowed | refused | absent | unknown>)
Stats:      <counts | UNAVAILABLE>
Privacy:    <Masking, raw transcript storage, audit fields as returned;
             UNKNOWN only for unavailable/failed fields>
Hooks:      <active|inactive|unknown> (state files: <found|missing|not checked>)
Opt-out:    <yes|no|unknown>

<verdict: "Everything looks correct" | "Issues: ..." | "Fix path: ...">
```

If issues are found, propose **one concrete action** the user can take
next, not a list of every possibility.
