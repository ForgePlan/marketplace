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

Resolve the plan directory from the request or the authorized handoff. If unclear,
show the available research directories and ask which plan to use. Check that the
plan and a summary are readable. Distinguish an absent file from an inaccessible
directory or failed inspection; report the latter and stop, don't restart research.

### Step 1: Read the Plan

```
Read("$ARGUMENTS/IMPLEMENTATION-PLAN.md")
Read("$ARGUMENTS/00-SUMMARY.md")  # or the resolved SUMMARY.md
Read("$ARGUMENTS/CONTINUATION-PROMPT.md")  # if present
```

Extract:

- **Phases**: name, priority (P0/P1/P2), effort, dependencies.
- **Team composition**: which agents are needed.
- **File ownership map** — each agent has its own files.
- **Acceptance criteria** — how we'll know a phase is done.

### Step 2: Resolve Phase Selection

First resolve the selected phases, order, scope and permission from the current request
and still-valid earlier instructions. Do not present a choice menu when these are clear.
An explicit execution request for a stated scope authorizes that work; “all” means all
phases in this plan, while a numbered subset means only those phases. Use the requested
order. If execution is authorized but order is unspecified, proceed sequentially when
that is sufficient; parallelism is optional, not a reason to pause.
If a prerequisite is outside the selection and incomplete, block its dependents.
Ask about that prerequisite only; do not silently add it or skip it.

If selection, scope or permission is genuinely missing or ambiguous, present the plan's
available phases and ask one focused question. A planning or recommendation request is
not execution authorization. Silence, a recommendation or elapsed time never grants
permission. A prior decision remains effective on resumption and is carried into later
handoffs; later prompts do not replace it unless they explicitly change it. If the user
revokes authorization, stop the affected work; do not ask them to approve it again.
Ask only about a material scope or risk change that still needs a decision. Continue to
apply required authorization for destructive actions, paid services and deployment.

When needed, ask only for the missing decision. If the phase selection is already
clear and only order is unspecified, proceed sequentially when sufficient; parallelism
is optional. For example:
- “Execute all phases” → execute the plan sequentially unless another order is specified.
- “Execute phases 1 and 2 sequentially” → execute only phases 1 and 2.
- “Help me decide which phases” → recommend a selection and explain dependencies; stop at planning.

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

### Step 4: Coordinate Implementation

On re-entry, **before allocating work**, reconcile the interrupted run as in Step 5.
Derive a remaining-work list from the approved plan. Exclude verified units and
live attempts, block unknowns, and route review-only work to independent reviewers.
If no author work remains, skip writer setup and dispatch.

Use the coordination approach from [`team`](../team/SKILL.md). Create a team when
parallel coordination is useful or explicitly requested; for serial work, assign one
authorized worker as the sole writer and integration owner. Use `TeamCreate` only when
available and appropriate to the host; follow the team skill's supported fallback
when it is unavailable.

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
Authorized scope: {selected phases, order, assigned slice, limits and pending approvals}.
Current decisions: {applicable constraints and exceptions, what they replace, unresolved conflicts}.

## Required Reading (in this order)

1. {project root}/CLAUDE.md — project rules, conventions, build commands
2. {research-dir}/00-SUMMARY.md — research summary + ADRs
3. {research-dir}/IMPLEMENTATION-PLAN.md — YOUR tasks in Phase {N}
4. {research-dir}/{relevant detail report}.md — domain context (if present)

## Your Tasks (from PLAN, Phase {N})

{only assigned outstanding tasks or confirmed repairs; prior outputs to preserve}
The full plan is context, not permission to redo finished work.

## Acceptance Criteria

{paste from PLAN}

## Project Rules

Follow CLAUDE.md. Plus, specifically:
- {rule 1 — extracted from PLAN or CLAUDE.md}
- {rule 2}
- {rule 3}

Carry this scope into handoffs. Stop affected work on revocation. Report material
changes in scope or risk to the parent before proceeding.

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
- Proposed progress updates and unresolved gaps for the parent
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
lines" sections if present. Ask only if a material constraint remains unclear.

### Step 5: Monitor & Coordinate

- Track task completion (TaskList).
- When backend-dev finishes stores, unblock frontend-dev only after the producer's
  changes are integrated and the required checks pass on the integrated revision.
- If tests depend on backend types, wait for the same integration and checks.
- Handle blockers, replan tasks if needed. When a shared interface, acceptance
  criterion or exception changes, name the decision it supersedes and send the same
  authoritative delta to every affected owner; carry current decisions and unresolved
  conflicts through reassignment and handoff. State what stage a blocker affects:
  implementation, verification, admission or release. A missing runtime input may
  block admission while implementation proceeds against a defined interface; an
  undefined interface or real safety dependency blocks the affected implementation.
  Pause only dependent work and let unrelated ready work continue.

**Recovery after parent interruption, worker crash or timeout:** before dispatch,
reconcile live attempts and claims, available journal and stage results, and each
expected output in the authorized checkout against current acceptance criteria.
Do not duplicate live work. Preserve already integrated changes; check what still
needs applying rather than replaying a patch.

- Keep verified outputs. Verify unverified ones; repair and recheck actual defects.
- Retry authors only for confirmed missing work or assigned repairs. A failed inspection
  means unknown, not missing. Block that unit until a reliable inspection succeeds.
- Resume only if the host can isolate outstanding units; otherwise reassign just those
  units. A failed reviewer needs an independent review, not another author run.

Inspect the actual diff independently and rerun affected checks. Only the claim owner
may retain, renew, release or explicitly reassign its claim. Wait for release before
another role claims the same artifact. Report completed, unverified, missing, unknown
and blocked work separately, including approvals, retries and check results. Do not
declare completion while any required work or review remains.

**Before Step 6:** the designated integration owner integrates outstanding changes exactly once in the assigned checkout and records the integrated revision. Step 6 checks run against that checkout and revision. If integration or a required check fails, keep dependent phases blocked; an evidence report or evidence-operation failure cannot mark them ready.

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

Report completed work and gaps. Update project TODOs, known issues or an RFC
implementation log only within the assigned scope and through an authorized owner.
Use the project's memory policy and opt-in; tool availability is not consent.

#### Spec ↔ as-built reconciliation (marketplace#169)

If the parent PRD/RFC mandated something a project red line forbade — and
the team correctly omitted it (per the prompt-baked rule above) — the job
is not done by omission alone. Block activation until an authorized owner
reconciles the requirement through the applicable artifact workflow. Record the
approved change and reason under "As-Built Reconciliation".
An artifact whose invariants still claim the forbidden surface
while the code correctly doesn't ship it is a silent lie in the graph —
the next reader (human or agent) trusts the stale mandate. Re-adding the
forbidden surface "to satisfy the spec" is the wrong fix; reconciling the
spec is the right one.

### Step 9: Cleanup

For a team created for this run, follow [`team`](../team/SKILL.md) cleanup after
handoff. Ask before `TeamDelete`; skip it for serial or teamless runs.

---

## Phase Selection Strategies

These examples never override Step 2. Carry the approved scope, order and remaining
work across sessions. A fresh request to plan only suspends execution even if an
earlier request authorized it.

### Parallel phases

When parallel execution is authorized and dependencies permit it:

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

For each session, choose coordination appropriate to the work and host. Create a team
only when parallel coordination is useful or explicitly requested; serial work does
not require `TeamCreate`.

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
| Starting dependent work before its prerequisites pass | Invalid results | Respect the selected scope and order; continue after each required gate |
| Skipping phase verification | Cascade failures | Run the required Step 6 checks on the integrated revision |
| Unblocking consumers on a writer's completion alone | Unintegrated or unchecked producer output can invalidate dependent work | Integrate the producer changes and pass required checks on that revision before unblocking consumers |
| Omit gaps from the handoff | Knowledge lost | Report gaps and route authorized updates per Step 8 |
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
