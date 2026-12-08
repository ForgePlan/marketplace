---
name: forgeplan-cookbook
description: |
  ForgePlan CLI and MCP tool reference for artifact lifecycle, search, scoring, pipeline health, agent dispatch and Constellation multi-project reads. Route by intent to the right interface, owner profile and example. Includes safety guidance for MCP body parameters and incomplete federated results.

  Triggers: "forgeplan tool reference", "which forgeplan command", "forgeplan-cookbook", "/forgeplan-cookbook", "forgeplan cli vs mcp", "constellation", "federated artifact search", "федерации ForgePlan"
origin: forgeplan
---

# forgeplan-cookbook — tool reference for agents and humans

A working agent often knows **what** it wants to do (create a PRD, score the graph, find blind spots) but not **which forgeplan tool name** to call. This cookbook is the router. It is loaded lazily — start with this index, then read one section deeper when you have a use-case match.

## What is and isn't here

- **Is**: a task-oriented index of ForgePlan CLI and MCP operations. Some older recipes were written against 0.32.1; the Constellation workflow was verified with 0.39.1.
- **Is not**: an exhaustive tool census or a schema reference. Discover tools and their parameter schemas in the active MCP client, or run `forgeplan <cmd> --help`.

## Surface picker — MCP vs CLI

For artifact lifecycle work in one workspace, prefer the `full` MCP server and its `forgeplan_*` tools. Use the CLI for scripting or when that profile is unavailable. CLI and MCP parameters and response shapes can differ; check [`14-mcp-safety`](sections/14-mcp-safety-warnings.md) before writes.

For explicitly scoped reads across projects, use the separate `constellation-read` MCP profile or the `forgeplan constellation` CLI. Neither changes the target of an ordinary lifecycle operation.

If neither is available (no MCP wiring, no `forgeplan` on `$PATH`) — escalate to the user. Do not invent intermediate state.

## Section index

| Section | Coverage | Tool count |
|---|---|---:|
| [`01-lifecycle`](sections/01-lifecycle.md) | CRUD + lifecycle transitions (new / get / update / delete / activate / supersede / deprecate / link / unlink / restore / undo_last) | 11 |
| [`02-discovery-and-search`](sections/02-discovery-and-search.md) | Find existing artifacts (list / search / graph / order / journal) | 5 |
| [`03-quality-gates`](sections/03-quality-gates.md) | Validate, score, review, calibrate depth, estimate effort | 5 |
| [`04-pipeline-health`](sections/04-pipeline-health.md) | Anomalies, blind spots, blocked, orphans, contradictions, coverage, decay, drift, stale, health, status | 11 |
| [`05-session-and-phase`](sections/05-session-and-phase.md) | Methodology session phase (idle/routing/.../pr) + artifact lifecycle phase (shape/.../done) | 4 |
| [`06-ai-driven-commands`](sections/06-ai-driven-commands.md) | Commands that require an LLM provider (reason / generate / decompose / capture / route) | 5 |
| [`07-multi-agent-coordination`](sections/07-multi-agent-coordination.md) | Claim / release locks + parallel-safe dispatch (claim / claims / release / dispatch) | 4 |
| [`08-brownfield-discovery`](sections/08-brownfield-discovery.md) | Brownfield protocol (discover_*, hypothesis_*, interview_packet_*) | 7 |
| [`09-activity-and-audit`](sections/09-activity-and-audit.md) | Activity log query + workspace init / export / import / ingest | 6 |
| [`10-fpf-knowledge-base`](sections/10-fpf-knowledge-base.md) | FPF (First Principles Framework) KB query + rule introspection | 5 |
| [`11-playbooks`](sections/11-playbooks.md) | Declarative YAML orchestration (PRD-065 / SPEC-003) | 4 |
| [`12-plugins-registry`](sections/12-plugins-registry.md) | Installed plugin detection + doctor health-check + info | 3 |
| [`13-release-notes`](sections/13-release-notes.md) | Generate Keep-a-Changelog notes from git refs | 1 |
| [`14-mcp-safety-warnings`](sections/14-mcp-safety-warnings.md) | Known bugs + safe patterns + filed upstream issues | n/a |
| [`15-constellation`](sections/15-constellation.md) | Scoped multi-project reads, Git snapshots, graph, impact and ContextPack | 9 read-profile tools |

## Quick router — by intent

| If you want to… | Read |
|---|---|
| Create a new PRD / RFC / ADR / EVID / NOTE | [`01-lifecycle`](sections/01-lifecycle.md) + [`06-ai-driven`](sections/06-ai-driven-commands.md) (for `generate` shortcut) |
| Find an existing artifact by topic | [`02-discovery-and-search`](sections/02-discovery-and-search.md) |
| Find artifacts across approved projects or pin a reproducible snapshot | [`15-constellation`](sections/15-constellation.md) |
| Check if a PRD is ready to activate | [`03-quality-gates`](sections/03-quality-gates.md) `validate` + `review` + [`14-mcp-safety`](sections/14-mcp-safety-warnings.md) before mutating body |
| Score the project graph | [`03-quality-gates`](sections/03-quality-gates.md) `score` |
| Diagnose project health | [`04-pipeline-health`](sections/04-pipeline-health.md) `health` + `anomalies` + `blindspots` |
| Know "where am I" in the methodology | [`05-session-and-phase`](sections/05-session-and-phase.md) `session` |
| Generate ADI hypotheses | [`06-ai-driven`](sections/06-ai-driven-commands.md) `reason` (requires LLM key, see also smith-bootstrap Step 1b) |
| Decompose a big PRD into RFCs | [`06-ai-driven`](sections/06-ai-driven-commands.md) `decompose` |
| Coordinate N parallel sub-agents | [`07-multi-agent-coordination`](sections/07-multi-agent-coordination.md) `dispatch` + `claim` chain |
| Onboard a legacy codebase | [`08-brownfield-discovery`](sections/08-brownfield-discovery.md) `discover_start` |
| Audit what an agent did over the last 24h | [`09-activity-and-audit`](sections/09-activity-and-audit.md) `activity` + `activity_stats` |
| Look up an FPF rule or section | [`10-fpf-knowledge-base`](sections/10-fpf-knowledge-base.md) |
| Run a declarative workflow | [`11-playbooks`](sections/11-playbooks.md) |
| Verify which plugins are installed | [`12-plugins-registry`](sections/12-plugins-registry.md) |
| Generate release notes | [`13-release-notes`](sections/13-release-notes.md) |

## Ownership matrix — who calls what

The CRUD-R-A profiles (see `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md`) define which operations agents may perform. Client tool permissions help enforce those rules; a mounted tool is not authorization.

| Operation | Owner profile | Tool examples |
|---|---|---|
| CREATE (new artifact) | Profile A | `forgeplan_new`, `forgeplan_generate` |
| READ (any) | Any | `forgeplan_get`, `forgeplan_list`, `forgeplan_search` |
| UPDATE (body / metadata) | Profile A (own kind), Profile D (cross-kind metadata) | `forgeplan_update` |
| LINK | Profile A | `forgeplan_link`, `forgeplan_unlink` |
| ACTIVATE / SUPERSEDE / DEPRECATE | Orchestrator (not agents) | `forgeplan_activate`, `forgeplan_supersede`, `forgeplan_deprecate` |
| REVIEW (read + emit EVID) | Profile B | `forgeplan_validate`, `forgeplan_score`, `forgeplan_review` |
| GATE | Profile B-gate (guardian) | reads everything, mutates nothing |
| RESEARCH | Profile C | read-only set: `forgeplan_search`, `forgeplan_get`, `forgeplan_graph` |
| SOURCE MUTATION | Profile C-coder | `Write` / `Edit` on source files; **never** calls forgeplan tools |

## Reference docs

- `forgeplan --help` and `forgeplan constellation --help` — authoritative CLI commands for the installed binary.
- Discover the named MCP server and tools actually exposed by the client; do not infer availability from a fixed count or tool prefix.
- `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` — Profile A / B / C / D / D-orchestrator definitions + `disallowedTools` patterns.
- `AGENTS.md` `## Cross-CLI compatibility` — MCP registration + canonical wiring command.
- `forgeplan reason --help` — explicit list of which commands need LLM (only `reason`, `generate`, `decompose`, `capture`, `route` LLM-mode).

## When NOT to use this cookbook

- You already know the tool name and only need the argument schema → call the tool directly; its description carries the schema.
- You are writing source code in the user's project → that is Profile C-coder territory; forgeplan tools are not relevant.
- You are debugging a forgeplan bug → file upstream at [ForgePlan/forgeplan/issues](https://github.com/ForgePlan/forgeplan/issues). Three filed 2026-05-27: [#348](https://github.com/ForgePlan/forgeplan/issues/348), [#350](https://github.com/ForgePlan/forgeplan/issues/350), [#351](https://github.com/ForgePlan/forgeplan/issues/351).

## Anti-patterns

- ❌ Reading every section "to be thorough" — load only the section matching your intent. Agentic RAG, not exhaustive recall.
- ❌ Re-implementing what a forgeplan tool already does (e.g., manually parsing artifact frontmatter when `forgeplan_get` returns typed dict).
- ❌ Treating MCP and CLI as identical surfaces. Section [`14`](sections/14-mcp-safety-warnings.md) lists 3 documented asymmetries; expect more to surface over time.
- ❌ Skipping the [`14-mcp-safety`](sections/14-mcp-safety-warnings.md) section before writing artifact bodies. The `@filepath` data-loss bug is silent and consequential.

---

**Verification scope**: 0.39.1 smoke-tested for Constellation and its MCP profiles. Historical examples retain their original scope; verify their parameters against the running server or CLI.
