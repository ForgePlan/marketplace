# Section 15 — Constellation: read across projects

Constellation reads ForgePlan artifacts from a named set of registered `.forgeplan/` directories. It does not search arbitrary source code, merge workspaces, or change which project owns an artifact. Introduced in 0.39.0; this workflow was exercised with 0.39.1. Use 0.39.1 or later and verify the actual tool schemas before use.

## Choose the surface

| Intent | Surface |
|---|---|
| Find, score, validate or update artifacts in one project | Ordinary `forgeplan_*` on the `full` server (`forgeplan serve`), or ordinary CLI in that workspace |
| Read the selected workspace's index and inspect vector readiness | `forgeplan_constellation_get`, `forgeplan_constellation_search`, `forgeplan_constellation_status` on `full`; these are not federated |
| Read explicitly approved projects together | `constellation_*` on a separate `forgeplan serve --profile constellation-read` connection; CLI counterpart: `forgeplan constellation` |

Federated search is lexical. It needs no embedding model or LLM key. The read profile accepts no raw workspace path and exposes no artifact-write tools. Its registry is `~/.forgeplan/constellations.yaml` **of the server process**; connect it only where that registry's sources are appropriate for the client. A read-only profile limits operations, not disclosure of the artifacts it can read.

## Read a named group

1. Discover the tools actually attached to the session. Use their runtime-exposed names, not an assumed `mcp__…` prefix. Call `constellation_open` with the approved `constellation` name, then `constellation_sources(handle=scope_handle)` to confirm the source IDs and required/optional roles. Do not register directories or silently use the active group when the intended group is unknown.
2. Call `constellation_search(query=…, scope_handle=…)` or `constellation_pack(task=…, scope_handle=…)`. For a known artifact in a pack, pass its source-qualified identifier in `seeds`. Use `constellation_graph` for declared edges or `constellation_impact(id=…)` for incoming dependencies. These are bounded views, not local lifecycle decisions.
3. Read the selected hit with `constellation_get(id="KEY@src:<source ID suffix>", scope_handle=…)`: take the canonical key and entire `source_id` from the hit and join them with `@`. A bare display ID can return `ambiguous`, even with a successful transport or exit code. Cite key, source ID, returned relative path and version. Do not guess identity from `path: "."` or a display ID.
4. Check the **decoded payload** for `error`, `result`, `failures`, `partial` and `truncated` as applicable. A required-source outage normally refuses the query. Use `strict: false` (CLI: `--allow-partial`) only when incomplete coverage is acceptable; report what failed. Even a `found` result on a partial read does not prove uniqueness. For a pack, check `source_complete`, `traversal_complete`, `delivery_complete` and `next_cursor` separately. A page is not the whole result; if `insufficient_budget`, raise the permitted budget or narrow the request rather than treating missing units as absent.
5. Close each acquired handle with `constellation_close(handle=…)`, including on failure. Handles are scoped to one server process. If a live scope expires when content changes, open a fresh scope and rerun the read explicitly; do not present new data as the old result.

For reproducible evidence, first open a scope and call `constellation_snapshot(handle=…)`. Check `pinned` and `skipped`, then use `snapshot_handle` **instead of** `scope_handle`. Search in that snapshot to obtain its own source IDs before a qualified get. Snapshots show committed Git content, not uncommitted changes. A workspace outside Git cannot supply pinned data; it is not read live as a substitute. Report unavailable revisions or expired handles rather than falling back to HEAD. Close the snapshot separately from the scope.

## CLI fallback and write boundary

CLI reads use the active group. Check `forgeplan constellation list` and `forgeplan constellation sources` before using `forgeplan constellation search 'query' --json`, `get 'KEY@src:…' --json`, or `pack 'task' --json`. If that group is not the authorized one, report the mismatch; do not switch a shared registry just to make the fallback work. `forgeplan constellation snapshot` creates a CLI snapshot ID usable with `--snapshot`; an MCP handle is not that ID.

Any artifact writes still use `full` or ordinary CLI in an independently confirmed workspace. A federated hit is not permission to write there. Do not pass an unqualified federated ID directly to a claim, update, score gate, or activation. If explicitly asked to write a cross-project link, verify both endpoints: `link` writes `KEY@source` in the **source artifact's** workspace only. Check the resolved target in the federated graph; a recorded edge may be unresolved. Do not treat federated context as a replacement for locally linked evidence or change Orchestra/Hindsight scope to match it.

[ForgePlan 0.39.1 release](https://github.com/ForgePlan/forgeplan/releases/tag/v0.39.1) · [Upstream reference](https://github.com/ForgePlan/forgeplan/blob/v0.39.1/website/src/content/docs/docs/reference/constellation.md)
