# AGENTS.md — ForgePlan Marketplace

> **Cross-CLI primary context file.** This file is the root context for AI agents across CLIs: Claude Code (Anthropic), Gemini CLI (Google), OpenAI Codex CLI, Goose (Block), and any other client that follows the [agents.md](https://agents.md) standard.
>
> This file is the **source of truth** for project conventions. `CLAUDE.md` points back to this file for Claude Code back-compat.

## Project overview

**Repo**: [ForgePlan/marketplace](https://github.com/ForgePlan/marketplace)
**Catalog version**: see `.claude-plugin/marketplace.json`
**Plugins**: 24 (workflow plugins + agent packs)
**Project board**: [orgs/ForgePlan/projects/5](https://github.com/orgs/ForgePlan/projects/5)

ForgePlan marketplace is a catalog of plugins for AI coding agents with a central `forgeplan` MCP server that delivers an **artifact-driven SDLC pipeline**.

## Repository map

**[`docs/INDEX.md`](docs/INDEX.md)** is the single navigation map — where every plugin / agent / skill / hook / doc / forgeplan artifact lives, with a "how to find X" lookup. Quick orientation: plugins in `plugins/<name>/` (catalog: `.claude-plugin/marketplace.json`); agents in `plugins/<pack>/agents/`; skills in `plugins/<plugin>/skills/<skill>/SKILL.md`; smith routing in `plugins/fpl-skills/skills/smith/routing-map.md`; guides in `docs/`; **forgeplan artifacts live in the parent workspace `../.forgeplan/`, not this repo** (via forgeplan MCP/CLI).

## Architecture canonical reference

Read these in order to understand the pipeline:

1. **PRD-024** (Full SDLC Pipeline with Quality Gates) — foundation
2. **PRD-025** (Multi-agent multi-CLI pipeline with Hindsight v2) — extensions
3. **RFC-002** (Canonical pipeline architecture)
4. **RFC-003** (Multi-agent multi-CLI architecture — 4 layers)
5. **ADR-005** (Keep `/forge-cycle` and `/autorun` as distinct orchestrators)
6. **NOTE-004** (Gas Town / Ruflo prior research)
7. **NOTE-005** (Multi-CLI ecosystem May 2026)

All artifacts live in `.forgeplan/` (PRD / RFC / ADR / EVID / NOTE structure).

## Smith — master orchestrator

**Smith** is the master orchestrator of the ForgePlan ecosystem — the canonical first point of contact when an agent (or a human via an agent) does not yet know which methodology, dispatch chain, or pipeline depth applies to the work in front of them. Smith inspects repository state and user intent, applies a **14-row routing matrix** (greenfield, brownfield, feature, bug, refactor, architecture decision, security audit, performance audit, product discovery, tech-debt cleanup, live incident, hotfix, TDD test-first, design-system→code), and recommends a specialist-agent dispatch sequence plus evidence requirements per the 4-layer S10–S13 pipeline. Smith is the ForgePlan ecosystem's equivalent of BMAD's "Master" persona — a Profile B-orchestrator agent that **never writes code or activates artifacts**; it routes and recommends. Smith lives in `plugins/agents-pro/agents/smith.md` (the agent) plus `plugins/fpl-skills/skills/smith/` (the 14-row brain) and is reachable from any CLI that honours AGENTS.md.

> **Complete workflow reference**: For end-to-end context on how smith fits into the idea-to-delivery cycle, see [Process Reference (EN)](docs/process-from-idea-to-delivery-EN.md) / [Process Reference (RU)](docs/process-from-idea-to-delivery-RU.md). Covers all 5 agent profiles (CRUD-R-A), the 10 artifact kinds, the 4-layer pipeline (S10-S13), and how smith routing integrates with the build/audit cycle.

### When to invoke smith

- At **session start** when unsure what to do next — smith reads `forgeplan_health` + recent journal and proposes the next action.
- For a **fresh repository** with no artifacts yet — invoke `/smith-bootstrap` to seed Brief / PRD / first ADR via the greenfield row of the routing map.
- For a **specific task** of any depth — invoke `/smith-plan <task description>` and smith picks the matching row, names the methodology, and lists the dispatch sequence.
- For **learning the methodology surface** — invoke `/smith-routing` to inspect the 14 routing rows + 33 methodology cards without committing to a task.
- When the existing entry points (`/forge-cycle`, `/autorun`) do not fit — e.g. cross-context work, ambiguous depth, methodology mismatch — smith disambiguates first.
- **Trigger phrases** (English): `smith`, `what's next`, `scrum master`, `master orchestrator`, `which methodology`, `take charge`, `captain mode`. The agent file at `plugins/agents-pro/agents/smith.md` also registers bilingual Russian triggers per the agent-frontmatter exception in the Language policy section below — those triggers exist in the agent file, not here.

### The 14 routing rows smith routes

The full table — primary methodology + dispatch sequence + evidence requirements — lives in `plugins/fpl-skills/skills/smith/routing-map.md`. Compact summary:

| # | Context | One-liner |
|---|---|---|
| 1 | Greenfield | Fresh project bootstrap — BMAD-METHOD + Spec Kit |
| 2 | Brownfield | Legacy modernisation — Strangler Fig + DDD + ACL |
| 3 | New feature | Add capability to existing service — SPARC + Hexagonal |
| 4 | Production bug (non-trivial) | Disciplined RCA — RIPER-5 + 5 Whys |
| 5 | Trivial hotfix | Tactical fast-path — typo, off-by-one, broken link |
| 6 | Refactoring | Safe restructure — Branch-by-Abstraction + Mikado |
| 7 | Architecture decision | Irreversible choice — FPF ADI + ADR/MADR + C4 |
| 8 | Security audit | Threat coverage — OWASP Top 10 2025 + STRIDE/ASTRIDE |
| 9 | Performance audit | Falsifiable baseline — DORA + SRE + perf-budget |
| 10 | Product discovery (PDLC) | What to build — JTBD + Lean + Double Diamond |
| 11 | Tech debt cleanup | Pay-down sprint — A3 + Fishbone + ADR-supersede |
| 12 | Live incident response | Outage handling — Incident Command + blameless post-mortem |
| 13 | TDD test-first feature | Test-first discipline — TDD RED→GREEN→REFACTOR + fail-closed test-gate |
| 14 | Design-system → code | Pencil design → native single-framework code + Storybook — CANVAS + tokens-before-code hook-gate |

Smith **picks exactly one row** per task — methodology cocktails are forbidden. If the situation sits between two rows, smith emits the `<<NEED_USER_INPUT>>` sentinel with ≥3 hypotheses on which row to pick (FPF ADI discipline per Sprint Z7/PRD-059). Only in autonomous-mode incidents where the ambiguity blocks a live response does smith pick the higher-risk row (brownfield > greenfield, audit > feature) and record the deviation in its Plan output. The single-row rule prevents the common failure mode where teams blend BMAD + SPARC + Spec Kit "to cover all bases" and end up with artefacts that match no community pattern — none of the three communities recognise the output as their canonical shape.

### How smith works internally

1. **Intake** — read user intent (free-form text from `/smith-plan` or session start), call `forgeplan_health` + `forgeplan_session` for current state, infer context tags (greenfield vs brownfield, depth, urgency).
2. **Route** — match intake against the 14 rows in `routing-map.md`; on ambiguity, dispatch FPF ADI (`forgeplan_reason`) to surface ≥3 candidate rows + recommend one.
3. **Recommend** — emit a structured plan: chosen row, primary + secondary methodology, dispatch sequence (named agents, in order), evidence requirements per S10–S13 layer.
4. **Hand off** — the orchestrator (Claude Code session, `/forge-cycle`, `/autorun`, or a human) executes the plan; smith does **not** dispatch agents itself unless explicitly asked, because Profile B-orchestrator's role is to recommend, not to mutate state.

Example output shape (abbreviated):

```text
Row chosen: 3 — New feature in existing service
Primary methodology: SPARC (Specification → Pseudocode → Architecture → Refinement → Completion)
Secondary: Hexagonal Architecture + JTBD framing
Dispatch sequence:
  1. brief-intake (Profile A) → Brief NOTE
  2. specification (Profile A) → PRD
  3. architecture (Profile A) → RFC
  4. goal-planner (Profile A) → task DAG
  5. coder (Profile C-coder) → source files
  6. code-reviewer (Profile B) → EVID with ≥1 finding
  7. tester (Profile B) → tester EVID
  8. guardian (Profile B-gate) → activation verdict
Evidence required: PRD + ADI EVID (≥3 hypotheses) + BMAD EVID with ≥1 finding + tester EVID
```

### Methodologies smith knows

Thirty-three methodologies are catalogued in `routing-map.md` with cards covering one-sentence definition, when it shines, when NOT to use, and a primary source link. Grouped:

- **AI-coding workflows**: BMAD-METHOD, SPARC, RIPER-5, GitHub Spec Kit, FPF ADI (Abduction → Deduction → Induction), CANVAS (design-system → code, hook-gate=Yes, instance #5).
- **Architecture lenses**: C4 Model, Domain-Driven Design, Event Storming, Clean Architecture, Hexagonal Architecture (Ports & Adapters), ADR / MADR.
- **Brownfield patterns**: Strangler Fig, Branch-by-Abstraction, Anti-Corruption Layer.
- **Root-cause / bug-fix**: 5 Whys, Fishbone (Ishikawa), A3 Problem Solving, Blameless post-mortem.
- **Security**: OWASP Top 10 2025, STRIDE, ASTRIDE (AI-specific threats).
- **Lifecycle / ops**: DORA metrics, SRE error-budgets, Incident Command System.
- **PDLC / product**: Jobs-To-Be-Done (JTBD), Lean Startup, Double Diamond.

Every row of the routing map cites a primary methodology + 1–2 secondary methodologies; smith never invents combinations not present in the table.

### Primary C4 modelling across runtimes

For new or amended C4 architecture, use the portable **`structurizr-c4`** skill and the [canonical delivery contract](plugins/structurizr-c4/skills/structurizr-c4/references/forgeplan.md). Architecture decisions affecting ≥3 modules require native L1+L2 delivery before the ADR/RFC body is finalized; an explicit C4 request also uses this contract. Choosing a full ADR for another reason does not widen that threshold.

Claude Code dispatches `structurizr-c4:structurizr-architect` (commands: `/structurizr-c4:c4-build`, `/structurizr-c4:c4-review`). Other runtimes use their native worker with the installed portable skill, discovered through `.agents/skills/structurizr-c4`; a repository alias alone is not installation. See [Cross-CLI setup](docs/CROSS-CLI.md#primary-c4-in-each-runtime).

The architecture-scoped producer writes the assigned native model/report, not product source or ForgePlan artifacts. Profile A links the actual report into the ADR/RFC; independent Profile B reviewers check the current model snapshot. Reuse a suitable delivery instead of dispatching twice. Mermaid is not a fallback for new C4; historical diagrams and non-C4 diagrams remain valid in their own scope. Missing runtime/browser verification leaves C4 incomplete, not satisfied.

### Cross-CLI portability

Smith's manifest is declared here in AGENTS.md so non-Claude-Code CLIs (Codex, Gemini, Goose, Cursor) can discover it via the [agents.md](https://agents.md) standard. Each CLI invokes smith through its own dispatch primitive:

- **Claude Code**: `Task(subagent_type="agents-pro:smith", ...)` via the Agent tool.
- **Gemini CLI**: equivalent dispatch via the Gemini agent SDK; the routing-map skill loads via `.agents/skills/smith/` interop directory.
- **Codex CLI**: dispatch via Codex's agent invocation; AGENTS.md is read natively per `codex-rs/core/src/agents_md.rs`.
- **Goose / Cursor**: dispatch via their respective agent layers; the routing-map skill is portable Markdown.

The 14-row routing table is **CLI-agnostic** — it names methodologies and Profile-A / B / C / D agent roles, not Claude-specific primitives. Each CLI maps the Profile names to its own dispatch model.

### References

- `plugins/agents-pro/agents/smith.md` — the smith agent itself (Profile B-orchestrator master agent, 368 lines).
- `plugins/fpl-skills/skills/smith/routing-map.md` — the 14-row routing table + 33 methodology cards + agent index.
- `plugins/fpl-skills/skills/smith/SKILL.md` — the main entry skill (loader + index).
- `plugins/fpl-skills/skills/smith-bootstrap/SKILL.md` — greenfield bootstrap dispatch path.
- `plugins/fpl-skills/skills/smith-plan/SKILL.md` — per-task planning skill.
- `plugins/fpl-skills/skills/smith-routing/SKILL.md` — routing-table inspection skill.
- `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` — Profile A / B / B-orchestrator / C / C-coder / D canonical definitions.
- **BMAD-METHOD source**: https://github.com/bmad-code-org/BMAD-METHOD — the "Master persona" concept smith adapts.
- **AGENTS.md source**: https://agents.md — the Linux Foundation cross-CLI manifest standard (Dec 2025).

## Cross-CLI compatibility

> **Full recipe: [`docs/CROSS-CLI.md`](docs/CROSS-CLI.md)** — per-client MCP wiring, the
> `.agents/skills` interop path (producer *and* consumer side), what is Claude-Code-native by design,
> and the four portability traps that all fail silently. Read it before concluding that
> something in this marketplace does not work in your runtime; three of the four traps
> present as "it is broken" when the actual answer is "that runtime spells it differently".

The marketplace is **CLI-agnostic** via the MCP standard:

### MCP server registration

Any CLI with an MCP client can connect to the forgeplan MCP server.

**Canonical wiring command** — `forgeplan mcp install`. It is the supported, idempotent, smart-merge way to register the forgeplan MCP server with any major CLI. Prefer this over editing the JSON config by hand:

```bash
# Claude Code (project-scope — wiring travels with the repo)
forgeplan mcp install --client claude --scope project

# Claude Code (user-scope — every project sees forgeplan, host-personal)
forgeplan mcp install --client claude --scope user

# Cursor / Windsurf
forgeplan mcp install --client cursor   --scope project
forgeplan mcp install --client windsurf --scope project

# Dry-run (recommended on a populated .mcp.json the first time)
forgeplan mcp install --client claude --scope project --dry-run
```

Smart-merge preserves existing entries (`hindsight`, `orch`, any other MCP servers). Re-running is safe — already-correct configs are no-ops.

**Where the command writes** — the resulting block in `.mcp.json` (Claude Code) / `settings.json` (Gemini) / `config.toml` (Codex):

```jsonc
// Claude Code: .mcp.json (project scope) or ~/.claude.json (user scope)
{ "mcpServers": { "forgeplan": { "command": "forgeplan", "args": ["serve"], "transport": "stdio" } } }
```

```jsonc
// Gemini CLI: ~/.gemini/settings.json
{ "mcpServers": { "forgeplan": { "command": "forgeplan", "args": ["serve"] } } }
```

```toml
# Codex CLI: ~/.codex/config.toml
[mcp_servers.forgeplan]
command = "forgeplan"
args = ["serve"]
```

For multi-CLI environments, per-client `forgeplan mcp install` is the **terminal supported path** — one run per client target (ADR-025: cross-CLI settles as compliance with open standards; no one-call generator is a commitment of this marketplace). `forgeplan mcp-manifest`, if the upstream ever ships it, is a convenience — verify availability with `forgeplan mcp --help`; as of forgeplan 0.32.1 the sub-commands are `serve` and `install` only.

**Used by**: `/smith-bootstrap` Step 0b (active runner, calls `mcp install --scope project` automatically when `.mcp.json` lacks the forgeplan block) and `/fpl-init` Step 5 (same primitive).

### Skills interop directory

Plugins publish skills in two locations:
- `plugins/<name>/skills/` — Claude Code path (existing)
- `plugins/<name>/.agents/skills/` — interop alias (agentskills.io standard) — one symlink per skill, pointing at `../../skills/<name>`

Any CLI with agentskills.io support loads skills from `.agents/skills/`. **Codex reads only
that path**, and OpenCode reads it alongside its own — so a skill missing from it is
invisible in those runtimes, with no error anywhere.

That silence is why this is gated rather than trusted. When the gate was added the
convention had drifted badly: five plugins had no interop directory at all, and the
flagship plugin carried 22 aliases for 41 skills. 34 skills were unreachable and nothing
was looking.

| | |
|---|---|
| Add a skill, then run | `node scripts/gen-interop-skills.js` |
| CI asserts it with | `interop-skills-check` (present, symlink, resolving, no stale entries) |

The gate treats a **dangling** symlink as worse than a missing one: it reads as present to
a human and as absent to the loader. A real directory where a symlink belongs is reported
rather than replaced — it may hold edits that never reached `skills/`.

### Agent identity

Each CLI exposes an environment variable for identity detection:
- Claude Code: `CLAUDECODE=1`
- Codex CLI: `CODEX_SANDBOX=*`
- Gemini CLI: `AGENT_CLIENT=gemini` (per ACP) or `GEMINI_CLI=1`
- OMP: `OMPCODE`
- OpenCode: `OPENCODE`

Identity format: `<cli_name>/<version>/<task_id>` is written into claim / EVID / NOTE metadata.

#### Sign your own work — with what you actually are

Every agent that writes to this repository states its own identity: the model or agent
**name**, its **version**, and its **vendor** where one exists. This applies to commit
trailers, to `claim` / EVID / NOTE metadata, and to any artifact recording who produced a
result.

**Write what you actually are, not what an example says.** The examples in this repository
are shape, not content. An agent that copies a model name out of a document signs someone
else's name — and the document is stale the moment a new model ships. This has already
happened here: two files disagreed on the trailer, and the more specific one named a model
that had been superseded.

| Surface | Shape | What goes in it |
|---|---|---|
| Commit trailer | `Co-Authored-By: <name> <version-or-context> <email>` | Your resolved model identity at the time of the commit |
| Forgeplan claim / EVID / NOTE | `<cli_name>/<version>/<task_id>` | The host CLI, its version, the task |
| Sub-agent output | the agent's declared `name` from its frontmatter | Which specialist produced this, not "an agent" |

Why it is load-bearing rather than etiquette:

- **Attribution is the audit trail.** `generator != verifier` (see the ground-truth section
  below) can only be checked if both sides are named. Two entries signed identically are
  indistinguishable from one entity reviewing itself.
- **Version explains behaviour.** When a run produces a result nobody can reproduce, the
  first useful question is which model produced it. An unversioned signature makes that
  unanswerable.
- **A wrong name is worse than none.** A trailer naming a model that did not do the work is
  a false record in an immutable log.

If you cannot resolve your own version, say so — `Claude Code (version unresolved)` is
honest and greppable. Do not substitute a plausible-looking one.

### MCP vs CLI parameter semantics (load-bearing safety convention)

**Critical safety rule for any agent calling `mcp__forgeplan__*` tools** — the `body` parameter of `forgeplan_update` (and other body-accepting MCP tools) is a **literal string only**. It does NOT parse the `@/path/to/file.md` syntax that the CLI variant supports.

Confirmed silent-data-loss bug on forgeplan 0.32.1 (filed as [forgeplan#350](https://github.com/ForgePlan/forgeplan/issues/350)): calling `mcp__forgeplan__forgeplan_update(id=X, body="@/path/file.md")` writes the literal 30-character string `@/path/file.md` to the artifact body, overwriting whatever content was there. The MCP call returns `Updated successfully`, the agent gets no error, the user notices on the next `forgeplan_get`.

**Safe pattern for agents** — when MCP tools accept `body` / `content` / similar large-text fields:

1. Use your host CLI's file-read primitive (`Read` in Claude Code, `read_file` in Cursor / Codex, equivalent in Gemini) to load the file content into memory.
2. Pass the loaded content as a literal string in the MCP call.

CLI shell calls (`forgeplan update <ID> --body @file.md`) **do** parse `@filepath` and work correctly. The asymmetry is the bug. Until forgeplan#350 is fixed, treat the two surfaces as having different semantics for `--body` / `body=`:

| Surface | `--body @file.md` / `body="@file.md"` | Safe alternative |
|---|---|---|
| CLI shell (`forgeplan update`) | Reads file, writes content ✓ | Use as-is |
| MCP (`forgeplan_update`) | Writes literal string ✗ DATA LOSS | Read file via host, pass content as string |

Profile A and Profile D agents that mutate artifact bodies via MCP are most exposed — those agents are the canonical writers of PRD / RFC / ADR / EVID body sections.

### Ground-truth verification discipline (PROB-002 / RFC-011 / ADR-009)

**Critical safety rule for any reviewer agent on any CLI** — the principle is **generator ≠ verifier**: the entity that produced an outcome never verifies its own work, and a reviewer never trusts the worker's "done" claim. It checks the claim against frozen external ground truth it reads itself.

1. **Verify the side-effect against ground truth, never a self-report.** Code → the git object store (`git diff base..head`). Forgeplan mutation → the stored artifact body (`forgeplan_get`, confirm the claimed section is actually present). The transcript ("done", "tests passed") is supplementary, not proof.
2. **Empty diff on a claimed change = fail (BLOCKER).** A green suite with an empty `git diff` is **vacuous green** — a suite stays green when nothing changed; that is a null result, not a pass. Holds even when scanners are clean.
3. **Run git probes under `bash --noprofile --norc`** to sidestep rc-hook stderr noise and `set -u` footguns. Resolve the repo root with `git -C <cwd> rev-parse --show-toplevel` — never assume `$CLAUDE_PROJECT_DIR` (or any CLI's project-dir env var) is itself a git repo; in this workspace the marketplace repo is a child directory and the workspace root is not a git repo.
4. **The reviewer pastes the proof; the gate re-checks it.** Profile B reviewers record the literal probe commands + output in a `## Ground-truth verification` EVID section; `guardian` BLOCKS any code-claiming EVID lacking that section or showing `DELTA=EMPTY`. This is the enforceable form of ML-13. Full procedure (variants A / A' / A'' + EVID template): `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` § "Profile B Step 4.5 — Ground-truth verification clause". Miniature proof: `sandbox-verify/r3-reviewer-groundtruth-smoke.sh`.

**Worktree isolation — verified truth**: git worktree isolation works and is **not coder-only** — standalone subagents, Workflow runs, and AgentTeams teammates all receive isolated worktrees (verified: 14 isolated agent worktrees in a real project). Only the `isolation: worktree` frontmatter declaration is coder-specific; the runtime guarantee is general. The real multi-agent risks are worktree **leak** (stale worktrees accumulate — prune them) and **assuming isolation without verifying** (always confirm `git worktree list` differs from main — assume-without-verify is the same failure class as trust-the-self-report).

Reference: PROB-002, RFC-011 (FR-3), ADR-009. Related: Claude Code issue [#44035](https://github.com/anthropics/claude-code/issues/44035).

## Git workflow

**CRITICAL: feature branches + PR only. Direct push to `main` and `dev` is forbidden.**

```
feature-branch → push → PR → CI pass → merge
```

### Branches

| Branch | Purpose | Protection |
|---|---|---|
| `main` | Production | PR + 1 review + CI strict |
| `dev` | Integration | PR + CI |
| `feat/*`, `fix/*`, `chore/*`, `docs/*` | Working branches | None |

### Commit format

```
type(module): description

Refs: PRD-XXX, EVID-XXX

Co-Authored-By: <your actual model name and version> <noreply@anthropic.com>
```

Types: `feat`, `fix`, `docs`, `audit`, `chore`

The trailer is a **placeholder for your real identity**, not a string to copy. Fill it with
the model you actually are — see "Sign your own work" above. An agent that pastes the
literal example signs a name that may belong to a different model, in a log that cannot be
rewritten.

## Forgeplan integration

Pipeline tools available via MCP (`mcp__forgeplan__*`):

- **Artifacts**: `new`, `update`, `link`, `validate`, `activate`, `supersede`, `deprecate`
- **Coordination**: `claim`, `release`, `claims`, `dispatch`
- **Quality**: `score`, `fgr`, `gaps`, `blindspots`, `coverage`, `drift`
- **AI-powered**: `reason` (FPF ADI), `decompose` (PRD→RFC), `generate`, `calibrate`, `estimate`
- **State**: `session`, `phase`, `phase_advance`, `journal`
- **Discovery**: `search`, `list`, `get`, `graph`

66 tools in total. Per-pipeline-phase mapping — see RFC-003 Layer 2 (Agent Pack Dispatch Matrix).

## Memory integration (`fpl-hsmem`)

Long-term memory across sessions, 27 MCP tools. The server sends usage `instructions` at handshake,
so a runtime that reads them gets the causal chain without this section. What follows is for
runtimes that do not.

**The boundary that matters — and it separates THREE layers, not two.** An earlier version of this
section said "never ask code search why", which was wrong in a way worth naming: ADRs, RFCs and PRDs
are *files in the repository*. They are found by the same search tools, they are versioned with the
code, and they outrank memory. The rule sent agents past a ratified written answer to go asking a
layer with no clock and no provenance.

| Layer | Holds | Reach for it |
|---|---|---|
| **Sources** | what won | "where is it, right now" |
| **Recorded decisions** (`.forgeplan/`, ADR/RFC/PRD, PR bodies) | reasons that got as far as "decided" | "why is it like this" — **first** |
| **Memory** | the long tail: discussions that decided nothing, rejected options, lessons | "why" when no record exists; "what did we try that failed" |

Four rules, each paid for:

- **Ask the recorded decisions before you ask memory.** If memory answers a "why" and no artifact
  exists, that is a signal the decision should be written down — not that memory did the job.
- **Never answer a "where is it" question from memory.** Memory is a snapshot of a past
  conversation. The easy failure is a path that no longer exists; the expensive one is a path that
  is still valid while the claim about it is stale — the coordinate checks out and confirms
  nothing. Verify in two steps: does the location exist, and does the claim still match the code.
- **An empty result from an index-backed search is not proof of absence.** Trigram indexes yield
  false *negatives* when stale — a symbol added after the last index build is simply not found, and
  the exit code is indistinguishable from an honest "no such thing". Reproduced live. Before
  concluding something is gone, repeat without the index.
- **Do not verify with the layer you searched with.** Re-running the same index returns the same
  snapshot. And when layers disagree, **the code wins**.

**Three reads, not interchangeable.** `memory_recall` ranks by meaning — the only one that finds a
fact you cannot name. `memory_list` enumerates by structured filter — the only one that yields the
*id* you need in order to correct anything. `memory_reflect` writes a conclusion over many facts
and takes about a minute; never use it to look something up. Picking wrong does not look like a
mistake, it looks like an empty bank.

**Correcting a wrong fact** is five steps, and the last two are the ones that get skipped:
`memory_list` → `memory_get` → `memory_invalidate` with a stated reason (reversible; the text stays
readable) → `memory_retain` the correction in full → `memory_reconsolidate` (a derived belief does
not notice its premise was retired) → `memory_operations` (a retain that failed is invisible
everywhere else — a conversation that never became memory looks exactly like one that did).

**Before writing, know which bank you are in.** More than one config can name it, and when two
disagree nobody is told: the project's memory silently splits. `memory_get_current_bank` reports
the id and `memory_status` reports where it came from. One project, one declared bank id, named in
exactly one file.

**Agents that do not write memory must deny the whole write set**, not the three tools that
existed when their denylist was written — `plugins/fpl-hsmem/src/lib/tool-names.ts`
(`MEMORY_WRITE_TOOLS`) is the list, and `scripts/ci/memory-denylist-check.js` enforces it. Reads
are deliberately never restricted: an agent that cannot ask which bank it is in cannot avoid the
failure above.

Skills: `/fpl-hsmem:audit-bank` (posture, read-only), `/fpl-hsmem:correct-memory` (the workflow
above), `/fpl-hsmem:memory-setup` (what a project should install), `/fpl-hsmem:hindsight-diagnose`,
`/fpl-hsmem:status`. Agent: `memory-curator`.

## Three orchestrator entrypoints

1. **`/forge-cycle <task>`** — reactive methodology enforcer. Per-task invocation, full pipeline to completion, halts on conflicts.
2. **`/autorun <task>`** — autonomous long-running. Upfront briefing → multi-hour run → FPF for conflict resolution → NOTE artifacts as audit trail.
3. **`forgeplan playbook run <name>`** — declarative customization. YAML playbook (SPEC-003) for per-domain workflows.

All three drive the full pipeline (Phase 1 → 10); the **entry phase is determined by smart resume** from the artifact graph state.

## Validation

Always before opening a PR:

```bash
./scripts/validate-all-plugins.sh          # All plugins
./scripts/validate-all-plugins.sh plugin-name  # One plugin
```

### Read CONTRIBUTING.md before changing the catalog

**[`CONTRIBUTING.md`](CONTRIBUTING.md)** carries the procedural rules that the validation
script only *enforces* after the fact. Read it when adding a plugin, bumping a version, or
touching `.claude-plugin/marketplace.json`. The ones agents forget:

| Rule | Why it bites |
|---|---|
| Bump the catalog `metadata.version` on every plugin change | It is the cache-invalidation key. Without it `/plugin marketplace update` delivers nothing and the user sees a stale plugin with a new version number nowhere. |
| Run `node scripts/gen-omp-catalog.js` after any catalog edit | OMP reads `.omp-plugin/marketplace.json` first. A stale copy means OMP installs the previous catalog while Claude Code installs the current one. |
| Plugin names are lowercase kebab | OMP rejects the entire catalog over one capital letter, with an error that names the wrong cause (#213). |
| Bump `version` in **both** `plugin.json` and `marketplace.json` | They drift independently and nothing else catches it. |

The `omp-catalog-check` and `catalog-check` gates fail the build when these are skipped —
but they assert, they never fix. Running the generator is the author's job.

## CI

**Workflow**: `.github/workflows/validate-plugins.yml`
**Job name**: `validate`
**Triggers**: push to `main`/`dev`, PR to `main`/`dev`

Checks: marketplace.json valid JSON, plugin.json required fields, v2 optional fields, command collisions, marketplace completeness, hooks.json valid JSON, SKILL.md YAML frontmatter.

## Security

- **Secret scanning**: enabled
- **Push protection**: enabled
- **Dependabot**: enabled

## Brownfield discovery

### Discover Agent (`plugins/forgeplan-brownfield-pack/agents/discover/`)

Brownfield codebase onboarding via the 7-phase MCP discovery protocol. Migrated from a standalone agent into the `forgeplan-brownfield-pack` plugin in Sprint V (PRD-048, v1.4.0). Pre-migration version archived at `agents/_archive/discover-pre-sprint-v/`.

Dispatch: `Task(subagent_type="forgeplan-brownfield-pack:discover", ...)`.

## Quick reference

```bash
# Workflow
git checkout -b feat/my-feature
git push -u origin feat/my-feature
gh pr create
gh pr merge --merge --admin

# Pipeline
/forge-cycle "task description"          # Reactive methodology enforcer
/autorun "long-scope task"                # Autonomous long run
forgeplan playbook run feature-dev-standard --yes "task"  # Declarative

# Forgeplan
forgeplan health                          # Project overview
forgeplan list --status active            # Active artifacts
forgeplan get PRD-025                     # Read artifact
forgeplan session                         # Current pipeline phase

# Validation
./scripts/validate-all-plugins.sh

# Cross-CLI setup — per-client, and per-client is the terminal supported path (ADR-025)
forgeplan mcp install --client claude --scope project    # one client at a time
```

## Conventions

- **PascalCase** for ForgePlan ecosystem directories (e.g. `~/Work/ForgePlanMarketplace`)
- **Markdown** for all docs, YAML for playbooks/configs
- **Artifact IDs** PRD-NNN / RFC-NNN / ADR-NNN / EVID-NNN / NOTE-NNN — uppercase, zero-padded

## Language policy (international project)

This is an **international project**. The default language for all artifacts — code, configuration, documentation, commit messages, branch names, PR titles and bodies, issue titles and bodies, comments in source files, error messages, agent system prompts, skill bodies, hook scripts — is **English**.

**Russian is permitted only in files explicitly suffixed `.ru.md` or `-RU.md`** (and their internal contents). These are intentional Russian-language siblings of English documents (e.g. `ONBOARDING-RU.md` next to `ONBOARDING.md`, `SMITH-RU.md` next to `SMITH.md`).

### Hard rules

- **Commit messages**: English only. No quoted Russian fragments, even when documenting a user request — translate the quote.
- **Branch names**: English only (slug from English description).
- **PR titles and bodies**: English only.
- **GitHub issue titles and bodies**: English only.
- **Source code, scripts, configs, CI workflows**: English only (identifiers, strings, comments).
- **Markdown files NOT ending in `.ru.md` / `-RU.md`**: English only.

### Narrow exceptions (do not expand)

- **Bilingual agent frontmatter** in `plugins/agents-*/agents/*.md` MAY contain a Russian description paragraph and Russian trigger phrases — required for cross-language prompt matching (a Russian-speaking user typing a Russian command must still reach the right agent). The English paragraph and English triggers are mandatory; the Russian additions are additive.
- **Hook scripts** (`plugins/*/hooks/scripts/*.sh`) MAY include Russian patterns inside regex alternations for the same reason — they classify user prompts and must cover the bilingual surface.
- **Anti-pattern teaching examples** in `CLAUDE.md` "User-facing communication style" section MAY quote Russian text — those examples exist specifically to teach the model how *not* to write Russian. Touching that section requires preserving the quoted Russian.
- **forge-report templates** (`plugins/*/skills/forge-report/sections/01-templates/*.md`) — pre-existing baseline; produces RU-language reports for the project owner. Not retroactively cleaned; new templates should ship English-first with optional `*-ru.md` siblings.

### Going forward

Any new file, commit, PR, or issue created on or after **2026-05-27** is held to the Hard rules above. The pre-2026-05-27 baseline (commit history that already contains Russian quotes, the bilingual agent files, the forge-report templates) is grandfathered — it cannot be retroactively cleaned without `git push --force`, which the Git workflow forbids. The grandfather is documented here so reviewers know not to chase historical violations during audits.

If you must reference a Russian-language user request in a commit message or PR body, **translate the quote into English** and (optionally) mention "(translated from Russian)" once. Example:

- WRONG: a commit message that quotes the user's Russian phrase verbatim.
- RIGHT: `Closes user feedback: "guardian agent should check and report this" (translated from Russian)`

---

> **For Claude Code users**: `CLAUDE.md` in the same directory is a Claude-specific overlay on top of this file. It contains conventions specific to Claude Code (hooks settings.json formats, skill directory structure, etc.). On disagreement with this file — `AGENTS.md` is the source of truth for cross-CLI concerns; `CLAUDE.md` is the source of truth for Claude Code specifics.
>
> **For Gemini CLI users**: you can create `GEMINI.md` as a symlink to this file for a Gemini-specific overlay.
>
> **For Codex CLI users**: this file is read natively via `codex-rs/core/src/agents_md.rs`. Hierarchical scope (`child_agents_md`) is supported.
