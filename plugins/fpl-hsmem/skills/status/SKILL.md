---
name: status
description: |
  A thirty-second read of one memory bank: which bank, who chose it, how much is in it, and whether
  anything is silently broken. The first thing to run when memory "feels off" — most such feelings
  turn out to be the session reading one bank while something else writes to another.
  EN: Quick health + statistics for the active bank. Use for "is memory working", "what bank am I
  on", "how many memories". NOT an audit — it does not look at privacy posture or failed jobs; that
  is /fpl-hsmem:audit-bank.
  RU: Быстрая проверка здоровья и статистика активного банка. Для вопросов «память работает?»,
  «в каком мы банке?», «сколько там записей». НЕ аудит — приватность и упавшие задачи не смотрит,
  это /fpl-hsmem:audit-bank.
  Triggers: "memory status", "is memory working", "what bank", "how many memories", "hindsight health",
  "статус памяти", "память работает", "в каком банке", "сколько воспоминаний", "проверь hindsight"
hindsight-tools: [memory_status, memory_get_current_bank, mental_model_list, memory_operations]
allowed-tools: mcp__hindsight__memory_status, mcp__plugin_fpl-hsmem_hindsight__memory_status, mcp__hindsight__memory_get_current_bank, mcp__plugin_fpl-hsmem_hindsight__memory_get_current_bank, mcp__hindsight__mental_model_list, mcp__plugin_fpl-hsmem_hindsight__mental_model_list, mcp__hindsight__memory_operations, mcp__plugin_fpl-hsmem_hindsight__memory_operations
---

# Hindsight status

Quick health check and statistics for the active Hindsight bank.


## Model tier

**This skill asks for tier C.**

Reads three tools and prints what they said. No judgement, no irreversible step,
and the oracle is immediate — the numbers either match the bank or they do not. Give this the
cheapest model that can read a table.

`model:` values like `opus` / `sonnet` / `haiku` are Claude Code names, not the
requirement. On another runtime substitute whatever serves this tier there, and when you cannot
tell, miss **upward**. Saving cost means giving a skill less work, not a weaker model.

## Steps

1. This skill has no file or shell access. Do not claim to have inspected `.hindsight.json`,
   `.hindsight-disabled`, or environment opt-outs. Call the declared Hindsight tools when they are
   available. If they are absent, report the client as unavailable and configuration as
   unverifiable; delegate config and opt-out checks to `/fpl-hsmem:hindsight-diagnose`.
2. Call `memory_get_current_bank`, then `memory_status`, and `mental_model_list` when available.
   Use the configured default bank unless the user has specified an intended bank; for an intended
   bank, confirm it is allowed and pass that same bank to each bank-scoped call. Report only
   successfully returned fields. Treat allowlist membership and bank existence as separate from
   verified access; require returned stats, privacy data, or page data as evidence of an upstream read.
   A tool response with `Stats: UNAVAILABLE` and `Privacy: UNKNOWN` alone is not proof of a bank read.
3. If a tool is absent or calls fail, distinguish only what the observed result establishes.
   The client deliberately exposes no tools for missing, disabled, or invalid configuration, so
   their cause cannot be separated from an unavailable client here. Preserve redacted tool
   diagnostics; do not infer a missing bank from a refusal or a refusal from an absent bank.
   Do not infer Docker or localhost from a generic connection failure.
4. Report an empty bank as a count, not a malfunction: `autoRetain` defaults to false and further
   conversation turns do not guarantee it will fill. Do not enable hooks as a diagnostic step.
5. Check `memory_operations` only when a reported operation is relevant to the user's concern.
   Summarize findings in plain English and give one relevant next action.

## Output shape

```
Hindsight: <verified | unavailable | inactive/unverifiable (client tools absent)>
Bank:      <bank-id or not resolved> (<N> memories, <M> documents when available)
Stats:     <counts when returned | UNAVAILABLE>
Privacy:   <Masking, raw transcript storage, audit fields as returned by memory_status;
            UNKNOWN for fields unavailable or failed>
Pages:     <list of mental_model names, "none yet", or unavailable>
Endpoint:  <configured/unverified | configured; compatible bank response verified | omit>

<what the observed results establish and, when needed, one next action>
```

Treat stats and privacy independently: a successful `memory_status` may still report
`Stats: UNAVAILABLE`; never convert unavailable stats to zero. Report each available privacy
field (masking, raw transcript storage, audit) from the status response; mark only unavailable
or failed fields `UNKNOWN`. Mark bank access verified only when there is evidence of a successful
upstream bank read: returned stats, privacy data, or page data. A tool response with
`Stats: UNAVAILABLE` and `Privacy: UNKNOWN` alone is not proof of a bank read. Keep endpoint
compatibility, allowlist membership, and bank existence distinct from verified read access. An
actual bank read establishes bank access and the client's gated API compatibility, not a separate
`/health` result, retention success, or a full privacy audit. Keep endpoint configuration distinct
from verified bank access. Never print tokens, token-file contents, raw configuration, or
secret-bearing command output.

## Remediation hints

- Missing configuration or explicit opt-out: no remediation unless the user wants memory in this
  project. If they do, explain the project opt-in and ask them to choose an existing endpoint and
  bank; do not wire it silently.
- Invalid configuration: report the single redacted diagnostic and identify the invalid field or
  rule. Never echo the configuration.
- Unreachable or incompatible configured endpoint: check that endpoint and API compatibility
  (`>=0.10.2` and `<0.11.0`). Suggest deployment-specific checks only after the user-selected
  endpoint is known. Do not create a replacement server.
- Refused bank: check the project `banks` allowlist and whether the bank exists on the configured
  server; do not widen the allowlist or create a bank.
- Empty bank with `autoRetain: false`: report that it is empty; manual curation or separately
  authorized retention is a distinct choice, not a request to wait for more turns.
