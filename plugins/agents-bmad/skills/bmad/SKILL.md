---
name: bmad
description: |
  EN: Purpose: guide a new product from brief through PRD, architecture, story RFCs, implementation, and QA with independent gates. Select greenfield work; not a single existing-system feature (SPARC) or brownfield modernization (Strangler).
  RU: Назначение: провести новый продукт от brief через PRD, архитектуру, story RFC, реализацию и QA с независимыми гейтами. Для greenfield; не для одной фичи в существующей системе (SPARC) или модернизации legacy (Strangler).
  Triggers: "bmad", "/bmad", "run bmad", "greenfield project", "new product from scratch", "idea to ship",
  "bmad pipeline", "запусти bmad", "greenfield с нуля", "от идеи до релиза", "новый продукт"
---

# /bmad — the greenfield persona walk (Analyst → PM → Architect → SM → Dev → QA)

`/bmad` runs the **BMAD methodology** as a master-coordinated sub-cycle: the `bmad-orchestrator` walks
the personas from a raw idea to a shipped feature, gating every handoff with an independent reviewer and
blocking any application-code write until the plan is done. It is the **second instance** of the
AD/AID-PDLC sub-cycle contract (ADR-010); the first is `/tdd` (RFC-012). BMAD is the full **greenfield
arc**; the personas map onto existing forgeplan-aware agents — the only new piece is the master.

## When to use BMAD vs the neighbours

| Use… | When | Primary |
|---|---|---|
| **`/bmad`** (this) | **Greenfield** — a brand-new product/service, idea → shipped, full Analyst→QA arc | BMAD |
| `/smith` Row 3 → SPARC | A single well-scoped feature **in an existing active system** | SPARC |
| `/tdd` (Row 13) | **Build-stage** test-first enforcement on an existing active SPEC/RFC | TDD |
| `/smith` Row 2 → Strangler | **Brownfield** modernisation of a legacy system | Strangler Fig + DDD |

If the task is a single feature or a bug, do **not** use BMAD — it's the whole-arc methodology. Route via
`/smith` instead. The `bmad-orchestrator` refuses to start when the signal is not greenfield (Precondition C1).

## Prerequisite — run `/bmad-init` once

The no-code-before-plan gate needs `.forgeplan/bmad/stack.json` to know what counts as a source/test
file. Run `/bmad-init` once per project before the first `/bmad` cycle (it auto-detects the stack and
initialises the per-branch state). Without it the gate is dormant (allows everything) — `/bmad-init`
turns enforcement on.

## The contract this runs (ADR-010 C1-C6)

| Element | In BMAD |
|---|---|
| **C1 Entry** | A greenfield signal; the master refuses otherwise, and won't advance a stage whose input isn't `active`. |
| **C2 Master** | `bmad-orchestrator` (opus, Profile B-orchestrator) — walks the personas, writes nothing, activates nothing. |
| **C3 Personas** | `brief-intake` (Analyst) → `specification` (PM) → `adr-architect`+`architecture` (Architect) → `goal-planner` (Scrum-Master) → `coder` (Dev) → `evidence-recorder` (retro). |
| **C4 Verifiers** | mandatory, independent: `architect-reviewer` (Validate-PRD, then RFC fitness); `guardian` (Implementation-Readiness); `tester`+`code-reviewer` (Dev↔QA). |
| **C5 Enforcement** | `bmad-gate.sh` PreToolUse — no source/test write until phase=implementation AND dev_unlocked. |
| **C6 Exit** | each handoff emits EVIDENCE carrying its C4 verdict + identity; the retro EVIDENCE is the terminal exit; the orchestrator activates. |

## Procedure

When `/bmad` is invoked, the main session runs this:

### Step 1 — context + precondition

1. Snapshot state: `forgeplan_health`, `git status`, and (if Hindsight is wired) `memory_recall("project context")`.
2. Confirm the task is genuinely **greenfield**. If it's a single feature → tell the user to use `/smith` Row 3 (SPARC); if brownfield → Row 2 (Strangler). Do not start BMAD on a non-greenfield task.
3. Confirm `.forgeplan/bmad/stack.json` exists; if not, run `/bmad-init` first.

### Step 2 — dispatch the master

```
Task(subagent_type="agents-bmad:bmad-orchestrator",
     prompt="""
       Greenfield brief (verbatim): <the user's idea>.
       Run the BMAD persona walk per RFC-013 / ADR-010 C1-C6. Verify Precondition C1 (greenfield).
       Walk: brief-intake → specification → [C4 architect-reviewer Validate-PRD] →
             adr-architect → architecture → [C4 architect-reviewer RFC fitness] →
       goal-planner → [C4 guardian inspects pinned draft stories once against active PRD + named governing RFC; readiness EVID informs and is claim-anchored to that RFC] → outer session activates readiness EVID, then each separately approved story after its own prechecks → master verifies pinned inputs unchanged (no second readiness inspection) → set implementation phase + unlock-dev →
             coder ⇄ tester+code-reviewer (bounded) → evidence-recorder (C6).
       Write phase transitions via the bmad-lib.sh CLI; reuse setup state and never re-run `init`. Once the governing project RFC exists, pin its ID + revision in the master handoff and verify both against the rooted artifact (the state field may remain empty). Emit NEEDS_ACTIVATION sentinels; never activate.
       task-id: <id>
     """)
```
Each dispatch names the supplied scope and phase-required inputs. **Every excerpt** is labeled partial and includes its source ID/path, immutable revision/digest, exact included and omitted scope, and exact authorized full-source locator/retrieval route—even when the recipient need not open the full source. A rooted ForgePlan artifact ID selects the live artifact, not historical bytes; a digest verifies bytes but does not retrieve an old revision. For live-only sources, verify the digest when opened. Open full sources when decisions depend on omitted content and for independent review of mandatory originals. If unavailable or mismatched, state the authorized retrieval route/owner and block affected decisions. Preserve the phase-specific drafted Brief, PRD, ADR/RFC, story RFC, readiness evidence and QA inputs/gates described above; summaries never replace originals.

### Step 3 — walk the gates with the user

The master returns a structured handoff after each phase (or pauses at a gate). The default is **ask
after each phase** — present the gate verdict and the next persona, and let the user confirm or redirect.
The user can opt into "run all" for autonomous execution, but that does not waive explicit activation approvals, genuine EVID linkage/gate checks, typed-active confirmation, or master re-reads.

### Step 4 — activation duty (orchestrator, not the master)

The verifier must emit a whole-line `<<NEEDS_ACTIVATION: EVID-NNN>>`; forward that exact line unchanged and list target IDs separately. A missing, malformed, or error-associated marker authorizes no activation; stop and resolve the gate. The marker is a request, never authority. In ordinary mode, the outer session checks rooted workspace, genuine EVID linkage, score, and required gates/reviews; obtains explicit approval, activates the EVID first without force, confirms typed `active`, then separately gates, approves, activates, and confirms each target's transition. In BMAD readiness mode, the active governing RFC is context only, never an activation target. Activate only the linked readiness EVID after its own checks and approval, confirm typed `active`, then readiness ends. Each pinned draft story is a separate target with its own gates and approved draft→active transition and typed-active confirmation. Before implementation, the master verifies the pinned workspace and unchanged substantive reviewed inputs plus current versions/status of active PRD, governing RFC, readiness EVID, and every story; it does not repeat the readiness inspection. Stop on any failure. The master never advances or activates on `<<NEED_USER_INPUT>>`: including after three failed retries, stop, present the specific blocker to the user, and await their direction. `run all` never waives these checks or approvals.

## What makes BMAD different from just running the agents by hand

- **The gate.** The guardian inspects pinned draft stories once against the active PRD and named governing RFC. After readiness EVID and separately approved stories pass the outer session's activation checks, the master verifies the same rooted inputs and versions remain current before unlocking dev.
- **Mandatory independent validation.** BMAD's own discipline ("validate with a different context") becomes
  three mandatory C4 gates (Validate-PRD, RFC fitness, Readiness) — generator≠verifier at every handoff.
- **One coordinated arc.** The master tracks phase + the Dev↔QA attempt count in `.forgeplan/bmad/state-…`,
  so the arc is a single auditable flow, not a pile of ad-hoc dispatches.

## Escape hatches (bounded, audited)

- **Architectural spikes:** write throwaway code under `.bmad-scratch/` (gitignored) — the gate always
  allows it, even during solutioning. It is never the committed feature.
- **Legitimate non-feature edit during the long planning arc:** set a logged override —
  `BMAD_GATE_OVERRIDE=1` (env) or `bash scripts/bmad-lib.sh set-override <slug> true` — recorded in state
  for audit. Never use the override to write actual feature code early; that defeats C5.

## HARD RULES

1. **Greenfield only.** Not greenfield → route via `/smith` (Row 2 brownfield / Row 3 single-feature). The master refuses otherwise.
2. **`/bmad-init` first.** No `stack.json` → the gate can't classify files → no enforcement.
3. **The master coordinates and owns phase transitions; personas produce; only the outer orchestrator activates.** `NEEDS_ACTIVATION` is a request, never proof of activation.
4. **Every handoff has an independent context.** The three C4 validations remain mandatory; activation additionally requires genuine linked verifier EVID/gate, explicit approval, no force, and typed-active confirmation.
5. **No readiness circularity.** The guardian inspects draft stories once against the active PRD and named governing RFC, before readiness-EVID activation and without requiring active stories. The outer session then activates the genuine passing readiness EVID first, followed by each separately approved story only after its own pre-activation checks. The master verifies pinned inputs and current versions/statuses without repeating the inspection; any mismatch or failed check keeps dev locked.

## Related

- `bmad-orchestrator` agent — the master this skill dispatches (`agents/bmad-orchestrator.md`).
- `/bmad-init` — one-time setup (writes `stack.json`, inits state).
- `hooks/bmad-gate.sh` + `scripts/bmad-lib.sh` — the C5 enforcement layer.
- `/tdd` (RFC-012) — the sibling instance (Build-stage); `/smith` — the master-of-masters router.
- RFC-013 (the BMAD instance), ADR-010 (the contract), RFC-012 (the TDD instance it mirrors).
