# Worked example (Orchestra) — file a new task

The calls below are Orchestra's; the discipline they carry — verify the target and identity, search
first, write only the requested creation, then read the result back — is the tracker-independent
part.

This example files a task only. It does not claim, assign, start, or execute the new task.

## Verify the target and check for a duplicate

Resolve the intended project identity and creation-time field/option UIDs from the project's
configuration or live field metadata before writing. Do not infer the destination from the shell's
current directory. Then search for an existing task before creating:

```js
search_entities({ query: "semantic compiler", types:["task"],
  projectUid:"<intended project uid>" })
```

If an existing task matches, report it and stop; do not create a duplicate or claim that work has
started. If the target project or required field values cannot be verified, stop before writing. After
creation, read the task back with `get_entity` and confirm it is the intended entity with the
expected creation-time fields; don't infer success only from the create response.

## Create with every field inline

```js
create_entity({ entities: [{
  type: "task",
  name: "H3 — Semantic compiler to the MVS artifact set",
  contextUid: "<Hub project uid>",
  description: "<markdown, see assets/task-description.md>",
  fields: [
    { fieldUid:"<Area>",      value:"<Hub option uid>" },
    { fieldUid:"<Role>",      value:"<Implementer option uid>" },
    { fieldUid:"<Depth>",     value:"<Critical option uid>" },
    { fieldUid:"<Phase>",     value:"<Shape option uid>" },
    { fieldUid:"<Priority>",  value:"<High option uid>" },
  ],
}]})
```

Notes on this call:

- `Status` is omitted — `backlog` is the default, and setting it explicitly comes back in
  `failedFields` as already-held. Omitting it avoids the false alarm.
- `Artifact` and `Type` are omitted because no Hub-local RFC exists yet. `Type` is set **only**
  alongside `Artifact`.
- `Executor` and `Model` are omitted by design — they are pickup-time fields.
- Read `failedFields` **inside `created[0]`**, not at top level. `update_entity` puts it top-level;
  `create_entity` puts it per entity.

## Add the requested dependency only

If a dependency was part of the user's requested task filing, set it and verify it; do not infer or
add dependencies that were not requested or established:

```js
update_entity({ entityUid:"<H3 uid>", fields:[
  { fieldUid:"<BlockedBy>", value:["<H2 uid>","<S2 uid>"] },
]})
```

Chat-dataType values are **not validated**. A wrong UID persists as a dangling reference and never
appears in `failedFields`. Read it back:

```js
get_entity({ entityUid:"<H3 uid>", includeFieldsMetadata:true })
```

Each entry must show a `displayValue` naming a real task. A bare UID is a dangling reference.

## Create the requested gate checklist

Only attach a checklist when the user requested one or the project's filing policy requires it.
Use the user's acceptance outcomes; do not replace or rewrite an existing checklist. If one already
exists, read it and preserve its authored items, adding only missing requested items.

```js
manage_checklist({ action:"create", entityUid:"<H3 uid>", name:"Steps (gate)", items:[
  { text:"Emits manifest.json, ontology.nt.zst and runtime-schema.json.zst" },
  { text:"manifest.json validates against the schema frozen in S2" },
  { text:"Every artifact has its sha256 recorded in the manifest" },
  { text:"Same package lock in produces an identical snapshot checksum out" },
]})
```

Create `Steps (gate)` first, in the filing turn. If the turn is cut short, keeping the definition of
done and losing a to-do beats the reverse.

Item text is **plain text only** — markdown and mentions land literally, backticks and all. Strip
backticks from artifact IDs. Item order is creation order and permanently so; the MCP input exposes
no reorder parameter.

## Verify the attach

```js
get_entity({ entityUid:"<created H3 uid>", includeFieldsMetadata:true })
```

Confirm the returned task's identity, project, status, and fields. Then verify the checklist attach:

```js
get_checklists({ entityUid:"<created H3 uid>" })
```

A checklist create issued immediately after task creation has been observed to return success and
leave zero checklists. Read it back. If absent, retry the attach once and read it back again; report
whether task creation succeeded and whether checklist attachment succeeded. Do not create another
task to compensate for a missing checklist.

## Filing a whole wave

`create_entity` takes an array, and `prevUid` / `nextUid` / `toStart` place each task among its
siblings. Filing a wave in one call keeps the board reading top-to-bottom as the dependency order.

## A step that is really a subtask

A checklist item tracks a step of one piece of work. Something with its own status, its own
executor and its own gate is a **subtask**:

```js
create_entity({ entities:[{ type:"task", name:"H3.1 — runtime-schema compiler",
  contextUid:"<H3 task uid>", description:"…", fields:[ … ] }]})
```

`contextUid` pointing at a *task* rather than a project is what makes it a subtask.
