---
name: team
description: |
  EN: Guidance for multi-agent collaboration; use when parallelizing work, not for serial tasks.
  RU: Правила командной работы агентов; для параллельных задач, не для последовательных.
  Triggers: "create agent team", "run agents in parallel", "team up", "split work across agents", "распараллель", "запусти команду агентов", "/team-up".
origin: forgeplan
---

# Agent Team Orchestration

The base layer for running multi-agent teams in Claude Code. Defines the iron
rules for coordination, mode selection (Agent Teams vs sub-agents), file
ownership, and recipes for typical tasks. Other multi-agent skills
([`research`](../research/SKILL.md), [`audit`](../audit/SKILL.md),
[`sprint`](../sprint/SKILL.md)) reference this skill — the shared rules live here.

---

- Choose team coordination only after checking that the task has independent work that benefits from parallel execution, is explicitly requested, or is a dependency of a workflow whose contract requires it. A simple question, one-file change, or serial task does not become a team task just because this skill is available.
- If the request is ambiguous in a way that changes scope, risk, or whether delegation is authorized, clarify that point before creating a team. Otherwise make the smallest reasonable routing decision and proceed; do not make users answer unnecessary process questions.
- When a team is warranted, select the smallest topology that meets the task: Agent Teams for shared coordination when the required capabilities are available; independent sub-agents only as a permitted fallback. Respect the called workflow's minimum reviewer count, independent-verification gate, and explicit full-audit requirements; adaptive routing must not weaken them.

## Capability and Authorization Check

Before any delegation or tool call, identify the specific operation needed and select only the capabilities needed for it, considering the agent's role/profile and the caller's authorization. A tool existing in the environment does not grant permission to use it.

- Check capability availability only after deciding a team is useful. Do not run generic tool discovery for a simple or serial request.
- Distinguish **absent** (the capability is not exposed), **unavailable** (it is exposed but cannot currently be used, e.g. a failed service), and **denied** (authorization or policy refused it). State which happened; do not describe these as interchangeable.
- Never retry a denied operation through another tool, CLI, identity, or route. Use an allowed alternative only when it performs the same task within the same authorization; otherwise stop the affected step and escalate to the authorized owner/user.
- Avoid duplicate reads/searches/calls when a sufficient, current result is already available. Do not probe multiple equivalent MCPs or retry successful operations for reassurance.

### Shared decisions and handoffs

When a shared interface, acceptance criterion or exception changes, the parent
orchestrator names the decision it replaces and sends the same authoritative delta to
all affected owners. A handoff carries forward current constraints, exceptions and
unresolved conflicts; workers should not guess which of two contradictory instructions
is authoritative. State whether each blocker affects implementation, verification,
admission or release, and pause only work it actually blocks.

For example, if Run received R1 allowing a local admission exception and Manifest
later requires real old/new builds, send both owners R2 explicitly superseding that
exception. If the generator interface is already defined, missing archives may block
admission or verification without blocking implementation of that interface's input
checks. If the shared interface itself is undefined, its consumers remain blocked;
unrelated ready work can continue.

## When to Use

- The task is naturally parallel (research across multiple sources, review of
  multiple packages).
- A single task's context is too big for one agent — split it by domain.
- The user says "распараллель", "запусти команду", "team up".
- Used as a dependency by other skills (audit, research, sprint).

## When Not to Use

- The task is linear and fits in one context — single-thread is faster.
- A change in one file / one function — coordination costs more than the work.
- No independent blocks of work — every step depends on the previous one.
- A simple question or request can be answered directly without delegation.

---

## Iron Rules (breaking any = failure)

1. **`TeamCreate` is the preferred spawn path only when available and authorized.** Use a permitted sub-agent route when it is absent or unavailable; a denial is not permission to bypass it.
2. **Team-lead = coordination ONLY.** Doesn't write code, doesn't edit files,
  doesn't run tests. Its job is spawn → monitor → verify → report → next wave.
3. **Teammates do the assigned work.** Each in its own process, with its own context.
4. **Additional work → a NEW teammate** when independent and useful. Never load unrelated work onto an existing one.
5. **Before creating a team, check for existing teams only if the platform exposes that capability and only as needed.** Ask the user before `TeamDelete`.
6. **One file = one agent per wave.** Otherwise — conflicts and lost code.

---

## Mode Selection (only after deciding a team is warranted)

Choose a mode from actual available, authorized capabilities; do not assume a generic `ToolSearch` or any particular tool exists. Select only the discovery needed to establish the required spawn/coordination functions.

### Mode A: Agent Teams (preferred when suitable)

**Signal**: authorized team creation, agent dispatch, and coordination capabilities are available.

Use the platform's actual interfaces and follow their schemas. Do not invoke unexposed capabilities or exceed role permissions.

### Mode B: Independent sub-agents (permitted fallback)

Use only when the necessary agent-dispatch capability is available and authorized, and the task can be split without shared-team coordination.

No shared context — each agent needs a bounded brief with relevant context, ownership, acceptance criteria, and verification instructions.

**Rule**: Do not downgrade an explicit workflow contract. If it requires a particular team topology or independent gates and that cannot be met, stop and escalate rather than silently substitute.

---

## Adaptive Workflow

1. **Route first**: decide whether the request needs direct handling, one specialist, serial workflow, or parallel team. Honor user intent and named skills.
2. **Clarify only consequential ambiguity**: ask before delegation when scope, risk, or authorization would change; otherwise proceed with a minimal reasonable interpretation.
3. **Discover only what the selected route needs**: inspect relevant task inputs and capabilities, not every TODO, memory source, code area, or integration by default.
4. **Delegate narrowly**: assign disjoint ownership and the specific role-appropriate tools, context, acceptance criteria, and checks each worker needs.
5. **Preserve gates**: retain explicit approval, independent review, full audit, and escalation requirements of the selected workflow. Never skip or shrink them for convenience.
6. **Synthesize and close**: verify work at the assigned gate, report missing/failed/denied capabilities accurately, and clean up only resources created for the task.

---
## Workflow (5 Steps)

### Step 1: Scope and route

Determine whether delegation is useful and authorized before gathering context. Direct questions and serial tasks stay in the current context. Clarify only consequential ambiguity; do not make discovery or team creation a prerequisite for simple work.

### Step 2: Gather task-relevant context

Read only sources needed for the assigned work: relevant requirements, code, docs, or known issues. Memory, TODOs, trackers, and reference implementations are optional inputs, not mandatory sweeps. Prefer existing sufficient results; avoid duplicate searches or MCP calls.

### Step 3: Choose the smallest authorized topology

Select actual available capabilities needed to coordinate the task. Use shared team coordination when independent work benefits from it; use an authorized independent sub-agent route only when suitable. Check tools only as needed for this decision. Record whether a required capability is absent, unavailable, or denied. A denial must not be bypassed through another interface.

### Step 4: Dispatch bounded work

On re-entry reconcile live attempts, claims, journal and expected outputs before assigning work. Preserve verified results, block unknowns and wait for live attempts. Assign only confirmed missing work, repairs and outstanding verification, keeping reviewers independent. If the host can only resume the entire author batch, reassign just the outstanding units instead.

For each worker, provide the relevant context, task and acceptance criteria, role-appropriate capabilities, verification expectations, and exclusive file ownership. Keep one writer per file per wave. Do not assign access beyond the worker's role or authorization. The existing recipes below are examples, not mandatory headcount; retain any explicit audit minimums or independent gates from the invoked workflow.

### Step 5: Synthesize and close

Check actual deliverables and required independent gates, synthesize results, report unresolved blockers and capability failures precisely, and clean up only resources created for the task. Escalate authorization or design questions to the appropriate owner; do not improvise a bypass.

---
## Team Recipes (examples, not defaults)

Use only a recipe that matches the actual task. The headcounts are planning ranges, not mandates; explicit audit or workflow contracts take precedence.

| Recipe | When warranted | Typical split |
| --- | --- | --- |
| **Review Squad** | User or workflow explicitly requires independent multi-angle review | Required reviewers by audit contract |
| **Feature Build** | Independent layers can be implemented in parallel | Backend / frontend / tests, only if disjoint |
| **Bug Hunt** | Competing hypotheses can be tested independently | One bounded hypothesis per worker |
| **Research** | Distinct sources or domains need parallel exploration | One source/domain per worker |
| **Full-Stack Sprint** | E2E feature has parallelizable components | Schema / API / UI, respecting dependencies |
| **Refactor Wave** | Packages can be changed independently | One package per worker |

If work is sequential, small, or directly answerable, use no team.

---


## Teammate Prompt Template

Every teammate gets the same template, filled in with specifics:

```
You are {role} on team "{team-name}".

=== TASK-RELEVANT CONTEXT (include only what this role needs) ===

- Requirements / RFC / SPEC: {relevant path or "none"}
- Project rules and build commands: {relevant source}
- Existing implementation / examples: {only relevant paths}
- Optional memory, TODO, tracker, library docs: {include only if useful and available}

Do not perform a broad discovery sweep by default. Do not repeat a sufficient current read/search or MCP call.

=== CAPABILITIES AND AUTHORIZATION ===

Required operations: {specific operations}
Capabilities granted to this role: {only needed, authorized capabilities}
If a needed capability is absent, unavailable, or denied, report which; never route around a denial through another tool, CLI, identity, or interface. Escalate authorization questions to the authorized owner.

=== DISPATCH BINDING (required before any write) ===
Parent artifact: {real RFC/SPEC ID, or "none — chat coordination only"}
Authorized claim owner: {outer orchestrator identity}
Physical checkout_root: {verified absolute path unique to this teammate when concurrent}
ForgePlan workspace: {verified absolute path}

For a real parent, the authorized outer orchestrator confirms one implementation claim before dispatching writers, including repairs. If acquisition is refused or unconfirmed, block writes and report the owner and disposition. Never bypass via shell or reclassify the work as chat-only. If no real parent exists from the outset, coordinate without inventing an artifact.

Once writes and integration are complete, hand off the integrated revision and outstanding checks. The orchestrator releases its implementation claim at that point, not at wave close. Review-only recovery does not acquire a writer claim. If implementation is incomplete or interrupted, its owner retains, renews or explicitly reassigns the claim. Confirm release before another authorized role claims the same artifact. No teammate releases another role's claim. Release is not verification.

Confirm each actual checkout/workspace binding before edits. Never guess a worktree path or use an MCP startup default. Assign every writable file to exactly one writer per wave. Concurrent writers require distinct verified checkouts or serialization; every read, write and check stays in the assigned checkout. Name one authorized integration owner and checkout; the team lead coordinates only, and final checks run against the integrated revision.

Reports preserve evidence, approval decisions, retries and blockers while deduplicating repeated findings. Use a concise excerpt, state omitted scope, and give an accessible path/artifact ID for the full report at the same revision. Independent verification checks actual files/diff and runs assigned checks; a summary alone is not verification.

=== YOUR FILES (strict ownership) ===

NEW:
- {path1} (~{LOC})
- {path2} (~{LOC})

MODIFY:
- {path3} (~{LOC} delta)

READ-ONLY (study, don't edit):
- {path4} (depends on it)

=== YOUR TASKS ===

{task list — 5-6 concrete items, not one giant task}

=== PROJECT RULES ===

Follow CLAUDE.md. Plus, specifically for this work:
- {rule 1 — extracted from project's CLAUDE.md or RFC}
- {rule 2}
- {rule 3}

=== AFTER COMPLETION ===

Report back with:
- Files created / modified (paths + LOC)
- Tests written
- Any blockers / issues / discovered tech debt
- Whether type-check / build / tests pass

Update TODOs, docs, memory, or artifacts only when the task requires it and the responsible role is authorized to do so. Never create follow-up work or persist memory merely because a team was used.
```

---

## Team Closeout

After assigned work finishes:

1. **Synthesize** deliverables, cross-checking unique claims against the actual work where required.
2. **Preserve required independent review and audit gates**; do not treat team consensus as a substitute.
3. **Update task artifacts, docs, or memory only when in scope and authorized.**
4. **Clean up** only resources created for this task, following platform rules and any required approval.

---

## File Ownership (iron rule)

> **One file = one agent per wave.** Otherwise — race condition in the repo.

### Rules

1. **One file = one agent** — two agents NEVER edit the same file in parallel.
2. **Dependencies via waves** — if B depends on A's file, B goes in the **next**
   wave.
3. **Shared types** (index.ts, types.ts) — one agent creates, others only read;
   barrel exports get added by the last agent in the wave.
4. **On conflict** — stop and ask the user: merge manually, revert one side, or
   redo. **Never** revert silently.

### Ownership Table (mandatory in the plan)

```
| Agent      | Files (NEW/MODIFY)              | Read-only deps |
| ---------- | ------------------------------- | --------------- |
| agent-1    | shared/types.ts (NEW)           | —               |
| agent-2    | features/users/store.ts (NEW)   | shared/types.ts |
| agent-3    | features/users/page.tsx (NEW)   | features/users/store.ts |
```

If two agents in the same wave share a file in the `Files` column — stop, replan.

---

## Recipes (details)

### Recipe 1: Review Squad (3 agents)

Used by [`audit`](../audit/SKILL.md) — see there for details.

Minimum: security-reviewer + perf-reviewer + test-reviewer. Each studies its own
angle, then cross-validates.

### Recipe 2: Feature Build (3 agents)

backend-dev + frontend-dev + test-writer. Backend and tests can run in parallel
(if the contract is fixed); frontend goes after backend types.

### Recipe 3: Bug Hunt (4 agents)

Agents test plausible competing explanations and try to falsify them. Use only as many hypotheses as the evidence supports; there is no minimum quota. Preserve evidence, approval decisions, retries and blockers when consolidating reports.

### Recipe 4: Research (3 agents)

Codebase-analyst + reference-analyst + architect (synthesizer). Details in
[`research`](../research/SKILL.md).

### Recipe 5: Refactor Wave

One agent per package/module. Plus an integration-tester that runs typecheck +
tests after each milestone.

---

## Anti-Patterns (avoid!)

| Anti-Pattern | Why it's bad | Do this instead |
|---|---|---|
| Two teammates editing one file | Conflicts, lost code | Strict file ownership, separate waves |
| `Task()` directly in Mode A | No coordination, no shared context | `TeamCreate` whenever available |
| Team-lead writing code | Role mixing | Team-lead = coordination only |
| Extra work to existing teammate | Context overload | New teammate per new task |
| Skip memory_recall (when memory exists) | Re-doing past decisions | Recall as the first step |
| Read full TODO (>1000 lines) | Context overflow | offset/limit or sub-task |
| Web browsing for library docs | Slow, noisy | Context7 MCP |
| >5 teammates | Token explosion | 2-4 — sweet spot |
| Skip saving learnings | Unnecessary memory noise or unauthorized write | Retain only when task scope requires it and the responsible role is authorized |
| One giant task per teammate | No checkpoints | 5-6 small tasks |
| Not cross-checking TODO vs code | TODO can lie | Triangulate (TODO + memory + grep) |

---

## Cleanup Checklist

Once the team finishes:

- [ ] Save teammate learnings to memory only if task scope requires it and the responsible role is authorized.
- [ ] All teammates marked completed.
- [ ] Shutdown requests sent to all.
- [ ] All shutdowns confirmed.
- [ ] `TeamDelete()` called (Mode A).
- [ ] Update TODO files only if task scope requires it and the responsible role is authorized.
- [ ] Update KNOWN-ISSUES.md only if bugs were found and the task calls for it.
- [ ] Update the relevant RFC only if task scope requires it and the responsible role is authorized — see [`rfc`](../rfc/SKILL.md).
- [ ] Changes ready for review (diff inspected).

---

## Related Skills

- [`research`](../research/SKILL.md) — research recipe (5 agents).
- [`audit`](../audit/SKILL.md) — review squad (4-6 experts).
- [`sprint`](../sprint/SKILL.md) — wave-based execution on this foundation.
- [`do`](../do/SKILL.md) — meta-orchestrator, picks among these skills.
- [`rfc`](../rfc/SKILL.md) — update RFC after the team finishes.
