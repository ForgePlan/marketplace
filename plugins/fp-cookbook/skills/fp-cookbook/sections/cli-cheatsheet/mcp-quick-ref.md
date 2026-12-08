# Forgeplan MCP Tools Quick Reference

Common operations on the `full` profile, checked against ForgePlan 0.39.1. Discover each tool's schema and actual prefixed name in your MCP client.

For explicitly scoped multi-project reads, use the separate `constellation-read` profile. See [the Constellation cookbook section](https://github.com/ForgePlan/marketplace/blob/main/plugins/fpl-skills/skills/forgeplan-cookbook/sections/15-constellation.md); the tools below still operate in one selected workspace.

## Core CRUD

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_get` | `id` | `forgeplan_get(id="PRD-026")` |
| `forgeplan_list` | `status`, `kind`, `workspace` | `forgeplan_list(status="active", kind="prd")` |
| `forgeplan_search` | `query`, `kind` | `forgeplan_search(query="R_eff cascade")` |
| `forgeplan_delete` | `id` | `forgeplan_delete(id="NOTE-OLD")` |

## Artifact authoring

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_generate` | `kind`, `description` | `forgeplan_generate(kind="prd", description="Specify an export format")` |
| `forgeplan_capture` | `decision`, `context` | `forgeplan_capture(decision="Keep workspace selection explicit")` |
| `forgeplan_import` | `data`, `force` | Pass the JSON bundle from `forgeplan_export` as `data`; this writes artifacts |
| `forgeplan_ingest` | `source`, `mapping`, `dry_run` | Preview a mapping against a source file with `dry_run=true` |

## Lifecycle

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_validate` | `id` | `forgeplan_validate(id="PRD-013")` |
| `forgeplan_activate` (Profile B denied) | `id` | `forgeplan_activate(id="PRD-013")` |
| `forgeplan_deprecate` | `id`, `reason` | `forgeplan_deprecate(id="ADR-002", reason="No longer used")` |
| `forgeplan_supersede` | `id`, `by` | `forgeplan_supersede(id="ADR-004", by="ADR-005")` |
| `forgeplan_restore` | `id`, optional `target_status` | `forgeplan_restore(id="NOTE-007")` restores the receipt's prior status by default |

## Links

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_link` | `source`, `target`, `relation` | `forgeplan_link(source="EVID-069", target="PRD-013", relation="informs")` |

## Analysis

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_score` | `id` | `forgeplan_score(id="PRD-033")` → R_eff + grade |
| `forgeplan_drift` | — | `forgeplan_drift()` checks affected files across the workspace |
| `forgeplan_stale` | — | `forgeplan_stale()` lists expired `valid_until` dates |
| `forgeplan_health` | — | `forgeplan_health()` |
| `forgeplan_graph` | `brownfield_only`, `workspace` | `forgeplan_graph()` for the workspace graph |
| `forgeplan_coverage` | — | `forgeplan_coverage()` for module coverage in the workspace |
| `forgeplan_blindspots` | — | `forgeplan_blindspots()` |

## Dispatch & workflow

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_dispatch` | `agents`, `status` | `forgeplan_dispatch(agents=4, status="active")` |
| `forgeplan_phase` | `id` | `forgeplan_phase(id="PRD-NNN")` — advisory lifecycle |
| `forgeplan_phase_advance` | `id`, `to` | `forgeplan_phase_advance(id="PRD-NNN", to="audit")` |
| `forgeplan_route` | `description` | `forgeplan_route(description="add plugin")` |
| `forgeplan_order` | — | `forgeplan_order()` for the workspace order |
| `forgeplan_estimate` | `id` | `forgeplan_estimate(id="PRD-NNN")` |

## Audit & activity

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_activity` | `since_hours`, `tool`, `status`, `limit` | `forgeplan_activity(since_hours=24)` |
| `forgeplan_activity_stats` | `since_hours` | `forgeplan_activity_stats(since_hours=24)` → p95 latency |
| `forgeplan_journal` | `kind` | `forgeplan_journal(kind="adr")` — decision timeline |

## FPF integration

| Tool | Key params | Example |
|------|-----------|---------|
| `forgeplan_fpf_check` | `id` | `forgeplan_fpf_check(id="PRD-NNN")` |
| `forgeplan_fpf_rules` | `summary` | `forgeplan_fpf_rules(summary=true)` — list active rules |
| `forgeplan_fpf_list` | — | List all FPF artifacts |
| `forgeplan_fpf_search` | `query` | `forgeplan_fpf_search(query="blind spot")` |
| `forgeplan_fpf_section` | `id` | `forgeplan_fpf_section(id="B.3")` |
