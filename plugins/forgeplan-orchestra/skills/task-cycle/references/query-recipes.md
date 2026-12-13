# Query recipes — this project's board

The two questions a dependency-ordered board exists to answer, plus the sweeps worth running at
session start. Written against Orchestra, because that is the tracker this project runs; the
questions are the tracker-independent part, the call syntax is not. Resolve every UID at runtime
first.

`fieldFilters` accepts **CHAT-dataType fields**, which is what makes `Blocked by` pay off. Matching
is OR-within-field, AND-across-fields. `null` matches "unset or empty" — including a multi-value
field holding `[]`.

## What can start right now

```js
query_entities({ repoType:"project", repoUid:"<project uid>", limit:50, offset:0,
  includeFields:["<Status uid>","<BlockedBy uid>","<Area uid>","<Role uid>","<Executor uid>"] })
```

Advance `offset` by the number returned until the project result is complete. Cross-check totals
against a second project-scoped query; report gaps instead of assuming the first page is the board.
For open work, an explicit blocked status or an unresolved dependency blocks pickup. Report ready
only for unclaimed tasks in an eligible status with no outstanding blockers. Verify ambiguous
references and unknown states before classifying. A `null` dependency filter alone misses explicit
blocks and excludes the tasks needed for a blocked-work report.

## What unblocks when a task lands

```js
query_entities({ repoType:"folder", repoUid:"all",
  fieldFilters:{ "<BlockedBy uid>": "<the task uid>" }, output:"uids" })
```

The reverse dependency lookup — the impact set of finishing something.

## Session-start sweeps

```js
// overdue across every project
query_entities({ repoType:"folder", repoUid:"expired" })

// what closed recently
query_entities({ repoType:"folder", repoUid:"recently_completed" })

// the whole board by phase, counts precomputed
query_entities({ repoType:"folder", repoUid:"all",
  groupBy:["<Phase uid>"], includeFields:["<Area uid>","<Artifact uid>"] })

// stale: filed, untouched for 14 days
query_entities({ repoType:"folder", repoUid:"all",
  dateFilters:{ last_activity:{ to:"<iso timestamp>" } },
  sort:[{ fieldUid:"last_activity", direction:"asc" }], output:"uids" })
```

Undocumented but implemented and unit-tested folder ids: `all`, `archived`, `expired`, `today`,
`recently_completed`, `favorite`, `assigned_to_me`. (`assigned_to_me` resolves against the MCP
session user, which is useless where `Assignee` is never set.)

`repoUid: "checklists"` exists in the SDK but the MCP serializer returns `null` for anything that is
not a Chat — assume a board-wide checklist query does **not** work until someone probes it.

## Protocol compliance audits

```js
// Candidates with no discussion messages
query_entities({ repoType:"folder", repoUid:"all",
  numericFilters:{ messages_count:{ eq:0 } }, output:"uids" })
```

A count does not establish whether a completion report exists. Reports may stay in the session.
A non-zero count means the discussion has content to read before starting.

```js
// tasks whose chat has content — read before touching any of these
query_entities({ repoType:"folder", repoUid:"all",
  numericFilters:{ messages_count:{ gt:0 } }, output:"uids" })
```

## Cost control

- `output:"counts"` returns `totalCount` + `filteredCount` with no entity walk — the cheapest
  possible question.
- `output:"uids"` returns only IDs.
- `includeFields:[...]` allowlists the per-entity field map; `[]` omits field values entirely.
- Omitting `includeFields` returns every field on every entity — expensive on a full board.

## Filterable system fields

The repo is built with `includeHidden: true` specifically so agents can filter and sort read-only
system fields: `last_activity`, `messages_count`, `last_message_time`, `due_date`, `created_at`,
`completed_at`, `parent_uid`, `project_uid`.

## Integrity check after writing dependencies

Chat-dataType values are not validated. After any `Blocked by` write, read the field back and
confirm each entry resolved:

```js
query_entities({ repoType:"folder", repoUid:"all",
  includeFields:["<BlockedBy uid>"] })
// every entry must show a displayValue naming a real task.
// a bare UID with no displayValue is a dangling reference.
```
