---
name: build
description: |
  EN: Implements an existing research plan; use when IMPLEMENTATION-PLAN.md and its summary are ready, not for planning or research.
  RU: Реализует готовый план исследования; нужен IMPLEMENTATION-PLAN.md и summary, не для планирования или исследования.
  Triggers: "build from research", "execute IMPLEMENTATION-PLAN", "implement based on research report", "имплементируй по research", "выполни план", "/build".
origin: forgeplan
---

# Build from Research

Turns a finished research report with `IMPLEMENTATION-PLAN.md` into real code.
Does not do research itself — it expects the artifacts to already exist. Builds
on [`team`](../team/SKILL.md).

---

## Project Context (read first)

If `/setup` has been run in the project, concrete commands and paths live in:

- `@docs/agents/build-config.md` — build/test/lint/typecheck commands (the
  primary input for this skill)
- `@docs/agents/paths.md` — where research reports live and where new code goes

Check via `test -f docs/agents/build-config.md`. If present — use those commands
instead of the pnpm/cargo examples below. If not — auto-detect via
`package.json` / `Cargo.toml` / `go.mod` / `pyproject.toml` / `Makefile`.

Never hardcode pnpm/cargo/npm — pick the runtime by project files.

---

## When to Use

- [`research`](../research/SKILL.md) finished and saved `IMPLEMENTATION-PLAN.md`.
- An external research-pack with a finished plan (phases, files, acceptance
  criteria) was received.
- The user said: "build from research/reports/X", "выполни план",
  "имплементируй по research-у".

## When Not to Use

- Research not done yet — start with [`research`](../research/SKILL.md).
- No plan, only an idea — use [`sprint`](../sprint/SKILL.md) (it does its own
  research).
- Code review needed — use [`audit`](../audit/SKILL.md).

---

## Prerequisites

`$ARGUMENTS` = path to the research report directory. Inside it MUST contain:

| File | Purpose |
|---|---|
| `IMPLEMENTATION-PLAN.md` | Phases + file ownership + LOC estimates + acceptance criteria |
| `00-SUMMARY.md` (or `SUMMARY.md`) | Executive summary + ADRs |
| `CONTINUATION-PROMPT.md` | (optional) Stage-by-stage prompts, useful for long pipelines |

If `IMPLEMENTATION-PLAN.md` is missing — tell the user, suggest:

- Run research first ([`research`](../research/SKILL.md)).
- Or build the plan manually ([`sprint`](../sprint/SKILL.md), Step 2).

---

## Process

### Step 0: Validate Input

```bash
# verify the directory and required files exist
ls "$ARGUMENTS/"
test -f "$ARGUMENTS/IMPLEMENTATION-PLAN.md" || echo "missing"
test -f "$ARGUMENTS/00-SUMMARY.md" || test -f "$ARGUMENTS/SUMMARY.md" || echo "missing"
```

If `$ARGUMENTS` is not provided — show the available research directories:

```bash
find . -maxdepth 4 -name "IMPLEMENTATION-PLAN.md" -path "*/research/*" 2>/dev/null
ls research/reports/ 2>/dev/null
```

### Step 1: Read the Plan

```
Read("$ARGUMENTS/IMPLEMENTATION-PLAN.md")
Read("$ARGUMENTS/00-SUMMARY.md")
Read("$ARGUMENTS/CONTINUATION-PROMPT.md")  # if present
```

Extract:

- **Phases**: name, priority (P0/P1/P2), effort, dependencies.
- **Team composition**: which agents are needed.
- **File ownership map** — each agent has its own files.
- **Acceptance criteria** — how we'll know a phase is done.

### Step 2: Present to the User

```markdown
## Build Plan from: {research-dir}

### Available Phases

| Phase | Name | Priority | Effort | Dependencies |
|---|---|---|---|---|
| 1 | {from PLAN} | P0 | 2 weeks | None |
| 2 | {from PLAN} | P0 | 3 weeks | None |
| 3 | ... | P1 | ... | Phase 2 |

### Team Composition

| Role | subagent_type | Phases |
|---|---|---|
| backend-dev | general-purpose | 1, 2 |
| frontend-dev | general-purpose / nextjs-developer | 1, 3 |
| test-writer | general-purpose | All |

### Which phases do we build?

- "all" — all sequentially
- "1,2" — specific ones
- "parallel 1,2" — in parallel (if no deps)
- "1" — only one
```

**Wait for the user's choice.**

### Step 3: Prepare Context

For each selected phase from `IMPLEMENTATION-PLAN.md`, extract:

- Task list (file paths, LOC estimates, test counts).
- Acceptance criteria.
- File ownership map.
- Dependencies on other phases.

Combine with:

- `00-SUMMARY.md` — ADRs, key decisions.
- The matching stage from `CONTINUATION-PROMPT.md` (if present).
- Deep domain reports (e.g. `02-architecture.md`, `04-api-design.md`).

### Step 4: Spawn the Implementation Team

`TeamCreate(team_name="build-{topic}")`. Structure — as in
[`team`](../team/SKILL.md).

#### Allocation

- **backend-dev**: schema, stores, services, workers.
- **frontend-dev**: pages, hooks, components.
- **agent-dev** (if planned work involves agents/orchestration): executor,
  messaging.
- **test-writer**: tests for all layers.

The authorized outer orchestrator supplies the real parent artifact (if any), implementation claim owner, absolute physical `checkout_root`, absolute ForgePlan `workspace`, and exclusive files. Verify the actual checkout/workspace binding before writes; never guess a worktree path. Concurrent writers require distinct verified checkouts or serialization. Designate one authorized integration owner and checkout; final checks run against the integrated revision. When a real parent exists, the outer orchestrator must confirm its implementation claim before dispatching writers; refusal or uncertainty blocks the task and must not be reclassified as chat-only or bypassed through shell. When no real parent exists from the outset, no claim is required. The outer orchestrator owns release after complete handoff, or retain/renew/reassignment on incomplete, blocked, crashed or interrupted exits. Before a same-artifact role-specific claim, confirm the parent claim was released; role-specific claims remain with their authorized owners. Never release/sweep another role's claim. Never invent an artifact or claim.

Reports distinguish concise excerpts from full records, name omitted scope, and provide an accessible path/artifact ID for the full version at the same revision. Independent verification reads the actual integrated checkout and diff and runs relevant checks itself.
(Names are illustrative. Actual roster depends on what's in the plan.)

#### Teammate prompt

```
You are {role} implementing Phase {N} of "{topic}".

## Required Reading (in this order)

1. {project root}/CLAUDE.md — project rules, conventions, build commands
2. {research-dir}/00-SUMMARY.md — research summary + ADRs
3. {research-dir}/IMPLEMENTATION-PLAN.md — YOUR tasks in Phase {N}
4. {research-dir}/{relevant detail report}.md — domain context (if present)

## Your Tasks (from PLAN, Phase {N})

{paste task table from IMPLEMENTATION-PLAN}

## Acceptance Criteria

{paste from PLAN}

## Project Rules

Follow CLAUDE.md. Plus, specifically:
- {rule 1 — extracted from PLAN or CLAUDE.md}
- {rule 2}
- {rule 3}

## Your Files (strict ownership)

NEW:
- {paths from PLAN file ownership map}

MODIFY:
- {paths}

READ-ONLY (study, don't edit):
- {paths}

## Verification

After completing all tasks:
- Run project's typecheck (e.g., `npm run typecheck`, `pnpm -r exec tsc --noEmit`, `mypy`, `cargo check`)
- Run project's tests for affected packages
- Run project's build for affected packages

Report failures, do not declare done while red.

## After completion

Report back with:
- Files created / modified (paths + LOC)
- Tests added (count, what they cover)
- Verification results (typecheck/tests/build)
- Any blockers or discovered tech debt
- Updated TODO entries (mark [x] for done, add [ ] for gaps)
```

#### Bake project red lines into the prompt (marketplace#169)

If the project has hard constraints — host-isolation, a read-only-proxy
allow-list, primitive-ownership boundaries, or any other rule a phase MUST
NOT violate — paste them **verbatim** into every teammate's "## Project
Rules" block, not just "follow CLAUDE.md". A teammate that reads the raw
constraint text at spawn time can catch a spec-vs-constraint violation
**before writing code** (e.g. the plan calls for a server endpoint the
project's read-only-proxy rule forbids) instead of after a failed build.
Pull the constraints from `CLAUDE.md` / `AGENTS.md` "Hard rules" / "Red
lines" sections if present; ask the user once if none are recorded.

### Step 5: Monitor & Coordinate

- Track task completion (TaskList).
- When backend-dev finishes stores → unblock frontend-dev for hooks.
- When test-writer needs types → wait for backend.
- Handle blockers, replan tasks if needed.
**Teammate crashes or times out:** do not ship unverified. Read the actual diff in the authorized checkout and independently rerun affected checks; record which check ran and its result. The authorized outer orchestrator owns the implementation parent claim, while each role-specific claim stays with its authorized owner. On crash, that claim owner retains/renews or explicitly reassigns it; the next role waits until the current owner releases before claiming the same artifact. Never release or sweep another role's claim. Keep approvals, retries and blockers in the consolidated report; deduplicate findings without dropping their supporting evidence or status.

**Before Step 6:** the designated integration owner merges/applies every completed writer's changes into the assigned integration checkout and records the integrated revision. Step 6 checks run against that checkout and revision. If integration or a required check fails, keep dependent phases blocked; an evidence report or evidence-operation failure cannot mark them ready.

### Step 6: Verify

Commands depend on the stack (read `CLAUDE.md` or
`package.json/Cargo.toml/pyproject.toml`):

```bash
# JavaScript/TypeScript monorepo:
pnpm -r exec tsc --noEmit
pnpm --filter "{affected-pkgs}" build
pnpm --filter "{affected-pkgs}" test

# Python:
mypy {affected-modules}
pytest {affected-tests}

# Rust:
cargo check --all
cargo test {affected-crate}

# Adapt under project's actual commands.
```

All three are mandatory: typecheck, build, test. If anything is red — don't
declare the phase done.

### Step 7: Evidence disposition

When authorized by the caller and permitted by the applicable autonomy/approval gate, record one EvidencePack for a verified build and link it to a real parent PRD/RFC/SPEC. For chat-only work with no real parent, use one session-level EvidencePack without inventing a SESSION ID or linking it to a synthetic artifact. Evidence creation is not authorization to activate; obtain explicit user approval before activation. If MCP/CLI is unavailable or the operation is refused, report the exact limitation rather than creating a placeholder.

Enumerate distinct touched artifacts from the implementation plan, teammate reports, and commit references. Deduplicate repeated findings without dropping supporting evidence, approvals, retries or blocker state. The EvidencePack must name the source revision, acceptance criteria covered when applicable, checks actually run and outcomes, and unresolved blockers. Include `## Structured Fields` with observed `verdict`, `congruence_level`, and `evidence_type`; do not assert a verdict, measurement or pass that was not observed. Handoff excerpts state omitted scope and provide an accessible path/artifact ID to the complete report at the same revision. Independent reviewers inspect the actual integrated checkout/diff and run assigned checks.

If a partial outcome is authorized for recording, state failures and limitations explicitly. A red build is not complete.
### Step 8: Update Docs

1. **TODO files** — `[x]` for completed, `[ ]` for gaps.
2. **KNOWN-ISSUES.md** — if bugs were discovered along the way.
3. **RFC** (if present) — `Implementation Log` + `Sprint Insights`. See
   [`rfc`](../rfc/SKILL.md).
4. **Memory** (if available):

   ```
   memory_retain("# Build: {topic} — Phase {N} Complete (YYYY-MM-DD)
   Implemented: {list}
   Tests: {count} passing
   Gaps remaining: {list}
   Key decisions: {ADRs from research}")
   ```

#### Spec ↔ as-built reconciliation (marketplace#169)

If the parent PRD/RFC mandated something a project red line forbade — and
the team correctly omitted it (per the prompt-baked rule above) — the job
is not done by omission alone. Before the parent artifact is activated
(Step 7's activation prompt), append an "As-Built Reconciliation" section
to its body marking the forbidden mandate superseded-by-build, with the
reason. An artifact whose invariants still claim the forbidden surface
while the code correctly doesn't ship it is a silent lie in the graph —
the next reader (human or agent) trusts the stale mandate. Re-adding the
forbidden surface "to satisfy the spec" is the wrong fix; reconciling the
spec is the right one.

### Step 9: Cleanup

Shutdown teammates → `TeamDelete()`. See cleanup checklist in
[`team`](../team/SKILL.md).

---

## Phase Selection Strategies

### Parallel phases

If `IMPLEMENTATION-PLAN.md` has phases without dependencies:

```
Phase 1 (frontend) + Phase 2 (backend) → parallel
Phase 3 (depends on Phase 2) → sequential after Phase 2
```

### Incremental build

For large plans (7+ phases):

```
Session 1: Phase 1 + 2 (foundation)
Session 2: Phase 3 + 4 (features) — use CONTINUATION-PROMPT Stage 2
Session 3: Phase 5 + 6 (advanced) — Stage 3
Session 4: Phase 7 (UI polish) — Stage 5
```

Each session — its own TeamCreate, to keep token usage from ballooning.

### Single-phase focus

Quick iteration on one phase:

```
build research/reports/{dir} --phase 1
```

---

## Anti-patterns

| Anti-Pattern | Why | Do this instead |
|---|---|---|
| Build without reading research | Missing context, wrong patterns | ALWAYS read 00-SUMMARY + relevant detail reports |
| Ignore ADRs | Counter to research decisions | Follow ADRs as law |
| All phases at once | Context overflow | 2-3 phases per session |
| No verify after each | Cascade failures | typecheck + test after every phase |
| Frontend before backend types | Types out of sync | Backend → types → frontend |
| Skip TODO/RFC update | Knowledge lost | Step 8 is mandatory |
| ⛔ Treat evidence as automatic | Bypasses authorization and user review | Record only when authorized; use a real parent or an unlinked chat-session EvidencePack, never invent artifacts or activate implicitly |

---

## Related Skills

- [`research`](../research/SKILL.md) — produces `IMPLEMENTATION-PLAN.md`.
- [`team`](../team/SKILL.md) — foundation.
- [`sprint`](../sprint/SKILL.md) — alternative when there's no plan yet.
- [`audit`](../audit/SKILL.md) — runs after the build.
- [`rfc`](../rfc/SKILL.md) — update RFC.
- [`do`](../do/SKILL.md) — chains research → build → audit.

---

## ForgePlan integration

`/build` uses ForgePlan only for caller-authorized operations. The authorized outer orchestrator owns the implementation parent claim. Role-specific agents may manage separate claims only when their own contract authorizes it; those claims remain with their owners, same-artifact claims are serialized, and no agent releases another role's claim. With a real parent, link authorized EvidencePacks to it; chat-only builds may record one unlinked session-level EvidencePack without inventing a SESSION ID or surrogate artifact. If evidence creation/linking is unavailable or refused, report the exact failure.

Evidence reports include source revision, actual checks and results, acceptance criteria, blockers, approvals and relevant evidence. Excerpts identify omitted scope and provide an accessible full report at the same revision. Independent verification checks actual files/diff and runs assigned checks.

### Before `/build`

The plan should identify its real parent PRD/RFC/SPEC when one exists. If it does not, report the gap; do not create a surrogate artifact.

If an authorized caller requests incremental evidence updates across sessions, update the existing real EVID only when that operation is permitted. Preserve its revision history and report what changed; never create a surrogate artifact.

### Want this orchestrated for you?

`/forge-cycle` (in [`forgeplan-workflow`](../../../../plugins/forgeplan-workflow/README.md)) coordinates the full build/evidence/activation process under its own authorization and approval gates when starting from a task description.
