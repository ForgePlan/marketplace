---
name: research
description: Deep multi-agent research on a topic — parallel scout agents cover source code, design docs/RFCs, TODO/status files, reference implementations, persistent memory. Each agent gets a bounded domain and its own context. Use when the topic is large (auth chain, competitor comparison, gap-analysis for a feature) and one agent/context isn't enough. When forgeplan is reachable, **MCP-first** plug-in to artifact graph — recommends `mcp__forgeplan__forgeplan_new` (note/prd/adr/rfc) + `mcp__forgeplan__forgeplan_link` + `mcp__forgeplan__forgeplan_validate` for outputs; CLI fallback when MCP not connected. Triggers (EN/RU) — "deep research", "explore X across the project", "compare our X with Y", "gap analysis for X", "разберись", "изучи", "сравни", "глубокий research", "что есть по теме X", "/research".
origin: forgeplan
---

# Multi-Agent Deep Research

Research question(s) by independent, non-overlapping slices chosen for this task.
Delegate only when splitting materially improves coverage, parallelism, or independent
verification; do simple factual lookups inline. Builds on [`team`](../team/SKILL.md)
when coordination is warranted — all applicable team rules remain in force.

---

## Project context (read first)

If `/setup` ran in the project, paths and terminology are pinned in:

- `@docs/agents/paths.md` — where RFCs, TODOs, ADRs, and source code live
- `@docs/agents/issue-tracker.md` — which tracker (Orchestra/GitHub/Linear/local) and how to query it
- `@CONTEXT.md` — domain glossary (use when phrasing queries)

Check with `test -f docs/agents/paths.md`. If the files exist, hand their contents
to each teammate inside the prompt. If not, fall back to auto-detection (glob
`**/docs/`, `**/RFC-*.md`, `**/TODO*.md`).

Never assume project-specific paths — either read `docs/agents/*.md` or glob in
the current session.

---

## When to use

- Topic is large or unfamiliar; need a full overview (auth chain, queue architecture, RAG pipeline).
- Comparison: "our approach vs reference implementations".
- Gap analysis before a feature: what exists, what's missing, where docs drifted from code.
- User said: "разберись", "изучи", "сравни", "что у нас по теме X", "deep research".

## When NOT to use

- Pinpoint question "where is function X?" — plain grep is faster.
- All sources sit in one module (1 package, 1 file) — orchestration overhead isn't worth it.
- You need a change plan — that's [`sprint`](../sprint/SKILL.md).

---

## Architecture: task-dependent research slices

Choose slices from the sources and questions that actually matter; the following are
examples, not a required roster or fixed count:

| Possible slice | Searches | Does NOT touch |
|---|---|---|
| **code** | Relevant implementation, tests, and behavior-affecting config | Docs, references, memory |
| **docs** | RFCs, design docs, guides, ADRs, READMEs | Source code, TODOs |
| **status** | TODOs, project status, known issues, recent completion notes | Source code, design docs |
| **references** | Relevant examples, vendor/reference projects, external library docs | Internal implementation |
| **knowledge** | Available project memory, research notes, decision records | Source code, references |

Use only slices that have distinct useful sources and questions. Skip unavailable sources;
do not invent domains. Merge small or overlapping slices, and add another only when it
covers a genuinely independent question. A simple lookup or a question confined to one
small source set is usually answered inline, without a team.

---

## Lightweight mode and delegation

For narrow questions, answer inline when the relevant source can be checked directly.
For a bounded diagnosis, stop expanding research when the requested symptom has been
reproduced, evidence discriminates the cause, a bounded fix is identified, and relevant
verification is available; reuse valid evidence instead of researching merely to fill an
alternatives quota. If reproduction or verification is unavailable, report that limitation.
Delegate only independent slices that materially improve coverage, parallelism, or
verification. Do not select a fixed number of agents based on scope labels or file-count
thresholds. A user-requested full research or team workflow remains supported, as do
applicable project-mandated prerequisites and independent gates.

Use the coordination mechanism required by [`team`](../team/SKILL.md) and the available
runtime when coordination is warranted. An explicit user request to use a team remains
in force even when the task seems simple; still keep the team proportional and assign
independent slices. Preserve all required approval, verification, and review gates.

---

## Process

### Step 0: Validate input

`$ARGUMENTS` is the topic. If empty:

```
What to research? Examples:
- "auth chain architecture"
- "что у нас сделано по webhooks"
- "сравни наш queue с n8n и trigger.dev"
- "SSO SAML integration patterns"
```

### Step 0a: Decide whether artifact reads are cross-project

Keep ordinary ForgePlan reads in the current workspace unless the task explicitly names a cross-project scope. For an approved named Constellation and an available `constellation-read` server (verified with 0.39.1), open the named scope with `constellation_open`, confirm sources with `constellation_sources`, then use `constellation_search`, `constellation_get` or a bounded `constellation_pack`. Use `constellation_snapshot` for committed Git evidence when reproducibility is required. Resolve a duplicate ID using the key and `source_id` from the same scope or snapshot. Close all handles after reading.

Keep source ID, returned relative path and version with each finding. Report errors, failed or skipped sources, partial/truncated results and incomplete pack coverage; none proves absence. Share those citations and excerpts with scouts rather than assuming their client can use the same handles. If the read profile is unavailable, the CLI fallback is appropriate only after verifying that its active group is the approved one. Otherwise state the gap and keep local findings labeled as local. Do not create, switch or widen a registry during research.

### Step 1: Recall (quick memory check)

If memory is available and permitted for this task, check it once for relevant context.
Share only useful results with slices that need them.

### Step 2: Classify — keywords + source slices

Extract a few useful search terms when they help retrieval; do not force a keyword list
for an obvious lookup. Identify which independent source slices are relevant and what
question each will answer. Answer simple factual lookups inline; do not delegate merely
to fill a roster.

### Step 3: Choose whether and how to delegate

If independent slices justify delegation, assign each one a clear scope, explicit
non-goals, relevant context, and a distinct output. Use the coordination required by
the team contract when a team is warranted. Otherwise, research inline. Each worker
receives only the topic, context, sources, and output format needed for its slice.

### Step 4: Synthesize

When research is complete:

1. Synthesize only the findings actually gathered; do not expect a fixed set of reports.
2. Cross-reference applicable sources:
   - Source code vs TODOs (code is the source of truth).
   - RFCs vs implementation (note gaps).
   - Internal implementation vs references, when relevant.
   - Memory vs current state, when memory was used.
3. Identify conflicts — where sources disagree.
4. Distinguish checked facts, unavailable sources, and unresolved gaps.
5. Synthesize findings for handoff; use a standalone report format only for a direct `/research` request or when separately requested/required.

### Step 5: Deliver findings or report

When `/research` is delegated as the Research phase of `/riper`, return bounded, observation-only findings to the orchestrator. Do not produce recommendations, a plan, implementation, a standalone `REPORT.md`, or a separate report artifact by default; the orchestrator records the mandatory Research NOTE and arranges its independent C4+C6 pin. Produce a separate report only when the user explicitly requests one or applicable policy requires it.

For a direct, standalone `/research` request, deliver a report using the adaptable outline below, including only relevant findings and sources.

For a direct, standalone `/research` request only, if memory is available and permitted, retain a concise synthesis of the findings and gaps:

```
memory_retain("# Research: {topic} — Summary (YYYY-MM-DD)
Scope: {inline research or delegated independent slices}
Key findings: ...
Gaps: ...
Recommendations: ...
Key files: ...")
```

### Step 7: Cleanup

If you created a team, shut down only its teammates. Before `TeamDelete()`, ask the user
and follow the team contract; do not delete a team inline or one you do not own. If you
did not create a team, there is nothing to clean up.

---

## Optional researcher prompt templates

### Code-researcher (subagent_type: Explore)

```
You are a SOURCE CODE research agent.
Search ONLY source code — no docs, no reference projects, no memory.

TOPIC: "{$ARGUMENTS}"
KEYWORDS: {$KEYWORDS}
MEMORY CONTEXT: {$MEMORY_RECALL_RESULTS}

=== SCOPE ===
- Primary code dirs (check CLAUDE.md or look in usual places: src/, packages/, services/, apps/, lib/)
- Tests (*.test.ts, *.spec.ts, __tests__/)
- Configs that affect behavior

=== STRATEGY ===
1. Glob "**/README.md" in main code folders — find relevant modules.
2. Grep keywords across source — find implementations.
3. Read public API surface (index.ts, mod.rs, __init__.py) of relevant modules.
4. Check tests — which scenarios are covered, which aren't.
5. Note configs (env example, package.json scripts) if they affect behavior.

=== OUTPUT ===

## Source Code: {topic}

### Modules / Packages
| Module | Key Files | Tests | What It Does |

### Patterns
- pattern: where, how it works

### Gaps (NOT implemented)
- missing piece: expected location, why we know it's missing

### Key Files (top 10)
| File | Lines | Relevance |
```

### Doc-researcher (subagent_type: Explore)

```
You are a DOCS & DESIGN research agent.
Search ONLY documentation — RFCs, design docs, ADRs, guides, READMEs. No source code, no TODOs.

TOPIC, KEYWORDS, MEMORY CONTEXT — same as above.

=== SCOPE ===
- docs/, doc/, documentation/
- RFC-*.md, ADR-*.md, DESIGN-*.md
- README.md (top-level + per-package)
- Guides, runbooks, architecture overviews

=== STRATEGY ===
1. Find index/TOC: docs/INDEX.md, docs/README.md, RFC-INDEX.md.
2. Locate related RFCs/ADRs by topic. Read them (use offset/limit if large).
3. Extract: status, key decisions, open questions, dependencies.
4. Find guides matching keywords. Note: patterns, configurations, examples.

=== OUTPUT ===

## Docs & Design: {topic}

### Related RFCs / ADRs
| ID | Title | Status | Key Decisions |

### Decision History
- decision: source, rationale, date

### Guides
| Guide | Key Info | Relevance |

### Known Issues
- related bugs/issues with refs
```

### Status-researcher (subagent_type: Explore)

```
You are a STATUS & TODO research agent.
Search ONLY TODO files and project status docs to determine "what's done, what's left".

TOPIC, KEYWORDS — same.

=== SCOPE ===
- TODO.md, TODO_*.md, **/docs/TODO.md
- KNOWN-ISSUES.md, BUGS.md, ROADMAP.md
- Recently completed sections / changelogs

=== STRATEGY ===

TODO files are often LARGE (1000+ lines). NEVER read them whole.
1. Grep keywords in TODO files — find sections.
2. Read relevant sections with offset/limit (±50 lines around match).
3. Extract: [x] done items, [ ] remaining, "Gaps", "Backend endpoints needed".
4. CROSS-CHECK with source code:
   For each [x] done item, quick-verify with grep/glob — does the code actually exist?
   Mark verified vs unverified.

=== OUTPUT ===

## Status: {topic}

### Done [x] (verified in code)
| Item | Location |

### Done [x] (claimed but NOT found in code)
| Item | TODO ref | Where we expected to find it |

### Remaining [ ]
| Item | TODO ref | Phase / Priority |

### Timeline (from TODO dates)
- date: what was done
```

### Reference-researcher (subagent_type: Explore)

```
You are a REFERENCE IMPLEMENTATION research agent.
Search ONLY reference projects — sources/, vendor/, examples/, plus Context7 for library docs.

TOPIC, KEYWORDS — same.

=== STRATEGY ===
1. Read sources/SOURCES-REFERENCE.md or sources/README.md (if exists).
2. Pick 3-5 most relevant reference projects.
3. For each:
   - Grep keywords inside that project.
   - Read main entry points and architecture docs.
   - Focus on PATTERNS, not implementation details.
   - Note pros / cons / tradeoffs.
4. Context7 (for libraries):
   mcp__context7__resolve-library-id(libraryName="...", query="...")
   mcp__context7__query-docs(libraryId="...", query="...")

=== OUTPUT ===

## Reference: {topic}

### Projects Analyzed
For each (top 3-5):

#### {Project}
- Approach: how they solve it
- Key architecture: structure, patterns
- Key files: 2-3 most important paths
- Pros: ...
- Cons: ...
- Relevance to our project: ...

### Industry Patterns
| Pattern | Used By | Pros | Cons |

### Best Fit
- Recommended approach: ...
- Adaptations needed: ...
```

### Knowledge-researcher (subagent_type: Explore)

```
You are a KNOWLEDGE BASE research agent.
Search persistent memory and accumulated research notes.

TOPIC, KEYWORDS — same.

=== STRATEGY ===
1. Memory (Hindsight or whatever's configured):
   memory_recall("{topic}")
   memory_recall("{kw1} architecture")
   memory_recall("{kw2} decisions")
   memory_recall("{kw1} bugs known issues")
   memory_reflect("What patterns emerge for {topic}?")

   If memory is not configured — skip and say so explicitly in output.

2. Research directory (if exists):
   research/, research/projects/, research/architecture/, research/reports/
   Glob, Grep, Read relevant files.

3. Decision logs:
   docs/decisions/, ADR/, decisions.md.

=== OUTPUT ===

## Knowledge: {topic}

### From Memory
| Memory | Date | Key Info |

### Past Decisions
- decision: rationale, source

### Research Documents
| Document | Path | What It Contains |

### Patterns & Insights
- pattern 1: where observed, significance

### Contradictions
- Memory says X, but code/research says Y

### Knowledge Gaps
- what we don't know yet
```

---

```markdown
# Research Report: {topic}

**Date**: YYYY-MM-DD
**Research mode**: {inline or delegated; name only the slices actually used}

---

## Executive Summary

2-3 sentences: what we found, what exists, what's missing.

## Findings

Include only applicable sections (for example: Code, Docs, Status, References,
Accumulated Knowledge). Clearly distinguish checked facts, unavailable sources,
and unresolved gaps.

## Code vs Docs Alignment
| Item | In Code? | In Docs? | Status |
| ---- | -------- | -------- | ------ |
| feature | Yes/No | RFC-XXX/TODO | Aligned / Gap / Stale |

## Gaps & Opportunities

1. gap — where, impact, suggested approach

## Recommendations

1. recommendation with rationale

## Sources Consulted

List every file, document, reference, or memory source actually checked, with useful
source-qualified citations.
```

---

## Tips for the leader

1. Check memory first only when available, permitted, and useful.
2. Use search terms when they improve retrieval; simple lookups need none.
3. Share relevant context only with slices that need it.
4. Keep delegated scopes independent; combine overlapping or small questions.
5. Synthesize across applicable sources, surfacing conflicts and uncertainty.
6. Save findings only when permitted and useful.
7. Verify TODO claims against code when both apply.

---

## Related skills

- [`team`](../team/SKILL.md) — base rules (Mode A/B, cleanup, file ownership).
- [`audit`](../audit/SKILL.md) — research → audit for quality checks.
- [`sprint`](../sprint/SKILL.md) — after research → plan + wave execution.
- [`rfc`](../rfc/SKILL.md) — research often ends in an RFC.
- [`do`](../do/SKILL.md) — orchestrator chains research → write-doc → build.

## Anti-patterns

- **Don't delegate a simple lookup** unless the user explicitly requests a team.
- **Don't split scope loosely** — overlapping slices duplicate work.
- **Don't trust TODOs alone** — verify in code when relevant.
- **Synthesize only applicable findings**; do not require a fixed roster of reports.
- **Don't `TeamDelete` silently** — follow the applicable team contract and user approval.

---

## Forgeplan integration (MCP-first per PRD-022)

For artifact lifecycle work, discover the required tools on the `full` MCP connection for the intended workspace. The optional Constellation read connection does not provide writers. Use the CLI fallback if the full tools are unavailable and the intended write workspace is independently confirmed.

### After standalone `/research <topic>` completes

A direct, standalone `/research` request writes a report to `research/reports/<topic>/REPORT.md`. For a cross-project read, record source-qualified citations there. When `/research` is delegated as RIPER's observation-only Research phase, return findings to the orchestrator instead; it records the mandatory Research NOTE, and no standalone report file or artifact is produced by default. Persist any other artifact only in the explicitly confirmed target workspace; don't pick it from a search result or assume a display ID is locally unique. Detect `forgeplan_new` on `full` before using the MCP path:

**MCP path (preferred)**:

- **Background context for an existing artifact** → `mcp__forgeplan__forgeplan_new(kind="note", title="<takeaway>")` + `mcp__forgeplan__forgeplan_link(source=NOTE-NNN, target=PRD-MMM, relation="informs")`
- **New initiative warranting a PRD** → `mcp__forgeplan__forgeplan_new(kind="prd", title="<title>")` (or `forgeplan_generate` for LLM-fill from report) + `mcp__forgeplan__forgeplan_validate(id=PRD-NNN)`
- **Architecture decision surfaced** → `mcp__forgeplan__forgeplan_new(kind="adr", title="<decision>")` (or dispatch `adr-architect` agent via Task tool)
- **Comparison/evaluation captured** → `/refine` next to formalise → `mcp__forgeplan__forgeplan_new(kind="rfc", title="<scope>")` if deep change

**CLI fallback (only when MCP unavailable)**:

- `forgeplan new note "<takeaway>"` + `forgeplan link NOTE-NNN PRD-MMM --relation informs`
- `forgeplan new prd "<title>"` + `forgeplan validate PRD-NNN`
- `forgeplan new adr "<decision>"`
- `forgeplan new rfc "<scope>"`

Without an artifact link, the research is ephemeral — `mcp__forgeplan__forgeplan_list` (or `forgeplan list` fallback) won't surface it; future readers won't find it via semantic search.

### Want this orchestrated for you?

Install [`forgeplan-workflow`](../../../../plugins/forgeplan-workflow/README.md). `/forge-cycle "<task>"` runs research as part of its Shape phase and creates the PRD automatically via MCP-first wiring.
