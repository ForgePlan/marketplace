# Worked example (Orchestra) — take a task, work it, close it

A full pass through the seven stages on one real task, in Orchestra. The **stages and their gates**
are the tracker-independent part; every call below is Orchestra's, and on another tracker only the
syntax changes. Field UIDs are shown as placeholders because they are per-workspace and must be
resolved at runtime.

## Inspection only — no execution requested

For “what is blocked?” or “what is ready?”, inspect and report; do not enter CLAIM or write anything.
Resolve field and option UIDs at runtime. Keep blocked tasks in the project query.

```js
query_entities({ repoType:"project", repoUid:"<intended project uid>",
  includeFields:["<Status>","<BlockedBy>","<Executor>","<Area>","<Role>","<Phase>"],
  offset:0, limit:50 })
```

Advance `offset` by the number returned until all pages are covered. For open work, either an
explicit Blocked status or an unresolved dependency blocks pickup. Only report an unclaimed task
as ready if its status permits pickup and all dependencies are resolved. Report unknown states or
incomplete coverage explicitly. Cross-check totals through the project's second configured query
route, report task names and blockers, then stop. No claim, status change, checklist edit, task
creation or message.


## 0 — ORIENT

Use the connected server's `list_fields` schema. This example uses `entityUid`. Older hosts
and the bundled `field-map.sh` use `contextUid` for the scope instead; use that helper only
with a matching schema. Do not send both keys.

```js
list_fields({ entityUid: "<intended project uid>", targetType: "task" })
```

Build two maps from the response: field name → `uid`, and per option field, option name → option
`uid`. Resolve these first, then query the intended project. Page through results with successive
`offset` values and the supported `limit` until its result set is covered. Treat a task as blocked
when its status is explicitly Blocked or it has an unresolved dependency. An unblocked task is not
necessarily ready: if status is Doing or unknown, report its actual state rather than calling it
startable.

```js
query_entities({ repoType:"project", repoUid:"<intended project uid>",
  includeFields:["<Status>","<BlockedBy>","<Executor>","<Area>","<Role>","<Artifact>"],
  offset:0, limit:50 })
```

→ `S1 — Approve R1–R7, freeze and activate RFC-001` is unblocked, Area System, Role Guardian.

**Gate 0 passed:** S1 is the right task — nothing blocks it and every Hub and Runtime wave waits on it.

## 1 — READ

```js
get_entity({ entityUid:"<S1 uid>", includeFieldsMetadata:true })
```

→ `Done when`: owner has read R1–R7 and accepted or corrected; corrections applied before
activation. The owner must approve the required gates and activation; the task-runner does not
self-authorize artifact activation. An authorized orchestrator performs `forgeplan activate RFC-001`
only after those gates pass, then verifies that its status reads active.

```js
read_messages({ entityUid:"<S1 uid>" })
```

Follow the returned `nextPage` until `complete` is true. For each message with replies, read the
thread using `threadUid` set to that parent message UID, and follow its pagination until complete.
Ask a human only about replies the adapter cannot expose.

```js
get_checklists({ entityUid:"<S1 uid>" })
```

→ `Steps (gate)`, three items, none ticked.

**Gate 1 passed:** the acceptance criteria are known and the chat did not change them.

## 2 — CLAIM

Before execution, verify the identity of the Orchestra server/runtime and that it is the intended
project/workspace. For this plugin, use the configured verifier before the first write:

```bash
${CLAUDE_PLUGIN_ROOT}/skills/orchestra-mcp/scripts/orch-verify.sh [role] [--json]
```

Stop on a non-zero result. The user's request to inspect or file a task alone is not authorization
to execute or claim it.

```js
update_entity({ entityUid:"<S1 uid>", fields:[
  { fieldUid:"<Status>",   value:"<Doing option uid>" },
  { fieldUid:"<Phase>",    value:"<Code option uid>" },
  { fieldUid:"<Executor>", value:"<CC option uid>" },
  { fieldUid:"<Model>",    value:"<Opus option uid>" },
]})
```

Inspect `updatedFields`, `unchangedFields`, and `failedFields` individually. A permission error does
not prove the field already held the requested value. Read back the task with
`get_entity({ entityUid:"<S1 uid>", includeFieldsMetadata:true })` and compare the actual fields
before deciding whether the claim succeeded or whether any retry is appropriate.

**Gate 2 passed:** the board shows Doing, and names the runtime and model.

## 3 — WORK

Do the work. Tick each outcome item as its proof exists. Keep one checklist item per meaningful
acceptance outcome or milestone, not per search, read, tool call, or small edit. Record ownership,
a real blocker, a handoff, and completion promptly. If adjacent completed milestones can be recorded
together by a supported tracker update without hiding a meaningful transition, combine those fields;
still inspect the result for each field.


First read the checklist and confirm proof exists for each item being ticked:

```js
get_checklists({ entityUid:"<S1 uid>" })
```

This host supports batching adjacent proven item outcomes, up to 50 actions in one call. The `items`
array is exclusive of the top-level `action`; each item carries its own action:

```js
manage_checklist_item({ checklistUid:"<Steps (gate) uid>", items:[
  { action:"update", itemUid:"<item 1 uid>", isChecked:true },
  { action:"update", itemUid:"<item 2 uid>", isChecked:true },
]})
```

Inspect the returned `items` and `failed` outcomes, then read the checklist back with
`get_checklists`. Repair only failed items whose proof exists; do not re-submit successful items.
On older hosts that do not support `items`, use one `manage_checklist_item` call per item.

Add only missing, authorized acceptance outcomes. Preserve existing items and ticks.

For example, after a completed milestone, status and phase may be submitted together:

```js
update_entity({ entityUid:"<S1 uid>", fields:[
  { fieldUid:"<Status>", value:"<Doing option uid>" },
  { fieldUid:"<Phase>", value:"<Evidence option uid>" },
]})
```

If the response reports Status in `updatedFields` but Phase in `failedFields`, read the task back:

```js
get_entity({ entityUid:"<S1 uid>", includeFieldsMetadata:true })
```

Report the partial state accurately. Reconcile only the failed field after resolving its reason;
do not re-submit fields already reported updated or overwrite unrelated fields. A combined call is
not an all-or-nothing guarantee.


```js
manage_checklist_item({ action:"add", checklistUid:"<Steps (gate)>",
  text:"R3 trust-store rotation reviewed - overlap window stated in the RFC" })
```

**Gate 3 passed:** every item is ticked, or has a stated reason it is not.

## 4 — EVIDENCE

The task-runner prepares evidence and confirms all required gates; it does not activate the artifact.
Only the authorized orchestrator, with owner approval and passing gates, may activate it:

```bash
forgeplan activate RFC-001
forgeplan get RFC-001        # verify status reads active
```

Artifacts go through the forgeplan CLI or MCP. Writing under `.forgeplan/` is blocked by a
fail-closed hook, by design.

**Gate 4 passed:** each `Done when` line has something openable behind it.

## 5 — REPORT

Send a message only when the user explicitly authorizes notifying the task discussion and both
workspace policy and tracker permissions allow it. Without that
authorization, return the report in the session; do not call `send_message`.

```js
send_message({ entityUid:"<S1 uid>", content:
`## Что сделано
R1–R7 приняты без правок. \`forgeplan activate RFC-001\` выполнен — статус active, R_eff 1.00.

## Что не сделано
Схемы (S2) и фикстуры (S3) не тронуты — это отдельные задачи, теперь разблокированы.

## На что смотреть
H1 и R4 стали startable. R4 обязан определить миграцию локальной истории \`ontologyVersion\`
(RFC-001 R7) — если это пропустить, у Runtime останутся две семантические идентичности.` })
```

Even when chat writing is enabled by project policy, send only with the user's explicit
authorization. Post only in the task's own discussion. Channels, groups and DMs are never written.

**Gate 5 passed:** the report names what was not done.

## 6 — CLOSE

```js
update_entity({ entityUid:"<S1 uid>", fields:[
  { fieldUid:"<Status>", value:"<Status Done option uid>" },
  { fieldUid:"<Phase>",  value:"<Phase Done option uid>" },
]})
```

No `Branch` — this task was not branch-scoped.

```js
get_entity({ entityUid:"<S1 uid>", includeFieldsMetadata:true })
```

Confirm the actual Status and Phase values, then read the checklist and verify its items:

```js
get_checklists({ entityUid:"<S1 uid>" })
```

A rejected write is not evidence that the requested value was already present; if the readback
disagrees, report the failed close and reconcile only the fields that remain wrong.

**Gate 6 passed:** status, phase and checklist agree with reality.

## Blocked instead

Had the owner been unavailable:

```js
update_entity({ entityUid:"<S1 uid>", fields:[
  { fieldUid:"<Status>", value:"<Blocked option uid>" },
]})
```

`Phase` is **not** written — a blocked task keeps the phase it had. Writing one alongside `Blocked`
rolls it back to `Shape` and destroys the record of how far it got.

The description then states both halves:

```
BLOCKED: waiting on owner review of R1–R7
TRIGGER: owner accepts or supplies corrections in the task chat
```

"Later" is not a trigger.
