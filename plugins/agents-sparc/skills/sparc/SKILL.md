---
name: sparc
description: |
  EN: Run SPARC for one feature in an active system; main-session dispatch by default, independent gates required. Not greenfield or brownfield modernization.
  RU: SPARC для одной фичи в активной системе; по умолчанию фазы запускает главная сессия, независимые гейты обязательны. Не для greenfield или модернизации legacy.
  Triggers: "sparc", "/sparc", "run SPARC", "single feature", "SPARC pipeline", "запусти SPARC", "одна фича", "проведи через SPARC"
---

# /sparc — the five-phase feature walk (Specification → Pseudocode → Architecture → Refinement → Completion)

`/sparc` guides one feature from specification through implementation and independent review. The main
session owns dispatch by default; `sparc-orchestrator` provides the phase and gate contract and returns a
handoff when invoked as a subagent. It is the **third instance** of the AD/AID-PDLC sub-cycle contract (ADR-010); the siblings are
`/tdd` (RFC-012, the Build stage) and `/bmad` (RFC-013, the greenfield arc). SPARC is the
**single-feature-in-an-active-system** methodology; the five phase agents already exist — the only finished
piece is the phase/gate contract (`sparc-orchestrator`, Profile B-orchestrator).

## When to use SPARC vs the neighbours

| Use… | When | Primary |
|---|---|---|
| **`/sparc`** (this) | **A single, well-scoped feature in an EXISTING active system** — spec → completed feature | SPARC |
| `/bmad` (Row 1) | **Greenfield** — a brand-new product/service, idea → shipped, full Analyst→QA arc | BMAD |
| `/smith` Row 2 → Strangler | **Brownfield** modernisation of a legacy system | Strangler Fig + DDD |
| `/tdd` (Row 13) | **Build-stage** test-first enforcement on an existing active SPEC/RFC | TDD |

If the task is a brand-new product → use `/bmad`. If it's modernising legacy → route via `/smith` (Strangler).
If it's pure test-first on an already-active SPEC → `/tdd`. SPARC's **Refinement phase may itself delegate to
`/tdd`** when the feature is test-critical (the contract composes — instance #3 nests instance #1). The
`sparc-orchestrator` refuses to start when the signal is not a single-feature-in-an-active-system
(Precondition C1).

## Setup and enforcement

SPARC has no dedicated hook or state file, so no SPARC-specific initialization is needed. Phase ordering
requires an active Architecture RFC before source/test work is dispatched. When test immutability matters,
delegate Refinement to the existing TDD hook-gate. These enforcement choices do not determine who owns
dispatch; by default that is the main session.

### Approval validity under material change

Before each phase dispatch and the separate activation step, recheck that the relevant approval
covers the current contract and scope. A material change to requirements, acceptance criteria,
deliverables, or affected slices invalidates prior execution approval only for the work it changes;
obtain renewed approval for those affected phases/gates before proceeding. Activation approval is
separate and must also cover the current artifact contract and scope. A prior `run all` does not
authorize execution under a revised contract or scope. Keep unaffected approvals and completed
gates when their inputs remain valid; renew only the affected authority and repeat only invalidated
work.

### Reuse existing work and progress independent slices

Before creating or dispatching a phase, inspect applicable active SPEC/ADR/RFC inputs and any
matching gate EVIDENCE already supplied or available in the verified workspace. Reuse an existing
artifact only when its scope covers this feature/slice, its active status and revision are verified,
its dependencies are satisfied, and its acceptance coverage matches the current requirements.
Reuse gate evidence only when it identifies the same scope and artifact revision, has a passing
independent verdict, and covers the required checks. Stale, absent, mismatched, or incomplete
evidence means repeat only the affected gate; revise dependent outputs and re-run their affected
gates as needed. Do not re-run completed preparation or gates without a material state change or
uncovered requirement.

Track slices by their actual dependencies. A blocked prerequisite holds only the slice and later
steps that depend on it; proceed with independently ready slices when their own active inputs and
required gates are satisfied. Do not impose a global freeze unless a concrete shared invariant
requires it. If one does, name the invariant and the slices it constrains; otherwise keep unrelated
slices moving. This reuse does not remove any phase or independent check required by a full SPARC
request or applicable policy.

## The contract this runs (ADR-010 C1-C6)

| Element | In SPARC |
|---|---|
| **C1 Entry** | A feature scoped against an EXISTING active system; the master refuses otherwise (greenfield → `/bmad`, brownfield → Strangler, Build-only → `/tdd`), and won't advance a phase whose input isn't `active`. |
| **C2 Master** | Main session owns phase and C4 dispatch by default. `sparc-orchestrator` returns an actionable handoff as a subagent; delegated dispatch requires explicit authorization and confirmed capability in this runtime/session. It never activates. Phase agents retain assigned artifact creation and claim/release rights. |
| **C3 Phases** | `specification` → `pseudocode` → `adr-architect` if needed, then `architecture` → `coder` then `refinement` (or enforced `/tdd`) → `evidence-recorder`. |
| **C4 Verifiers** | mandatory, independent, at EVERY gate: `artifact-reviewer`/`architect-reviewer` (Validate-spec); `architect-reviewer` (+`system-dev`) (RFC fitness + Pseudocode-absorption); `tester`+`code-reviewer` (Refine). |
| **C5 Enforcement** | **hook-gate=No — no hook.** Harness phase-ordering + Refinement delegates to the TDD hook-gate (RFC-012). |
| **C6 Exit** | Each gate records its C4 verdict and identity in EVIDENCE; Completion EVIDENCE is terminal. Only the main session activates after required gates and explicit consent; phase agents retain assigned artifact creation and claim/release rights. |

## Procedure

When `/sparc` is invoked, the main session is the sole phase-dispatch owner by default:

### Step 1 — context + precondition

1. Snapshot state: `forgeplan_health`, the active parent PRD/system, `git status`, and (if Hindsight is wired) `memory_recall("project context")`.
2. Confirm the task is a **single feature in an existing active system**. If it's a brand-new product → `/bmad`; if brownfield → `/smith` Row 2 (Strangler); if Build-stage test-first only → `/tdd`. Do not start SPARC otherwise.
3. Pick the **scale tier**: MICRO (bug-fix-sized — may use the bounded light path) / STANDARD (a normal feature — all five phases) / SYSTEM (a large feature — all phases + `system-dev` at the Architecture gate). If the user explicitly requests the full SPARC methodology, use STANDARD or SYSTEM and retain every applicable phase and gate even for a small feature.

### Step 2 — assign one dispatcher and walk the phases

The main session owns dispatch by default and follows the `sparc-orchestrator` contract. A delegated route
requires explicit assignment and confirmed nested-dispatch capability in this exact runtime/session;
otherwise the subagent returns a usable next-phase handoff. One owner handles each attempt; each phase/gate
launches once per attempt, while corrected retries remain allowed. On ownership transfer or recovery, report
launched/in-flight task IDs, blocker, owner and exact scope; reconcile before relaunch. Do not infer host
support. Delegate only the named phases and checks. At the scope boundary or loss of capability,
return results and in-flight IDs to main, which owns all remaining dispatch. Do not retry unknown
attempts or rerun authors when only an independent review was interrupted. The phase walk is:

```
specification → [C4 Validate-spec: architect-reviewer or artifact-reviewer] → pseudocode unless MICRO
  → adr-architect if needed → architecture → [C4 RFC fitness and absorption if P ran: architect-reviewer (+system-dev for SYSTEM)]
  → coder then refinement (or /tdd instead if test-critical) → [C4 tester then code-reviewer]
  → evidence-recorder (C6)
```

Give each phase and verifier a fresh context. Carry the approved scope, checkout, workspace and required inputs. For Pseudocode, pass the complete notes and SHA-256 inline or supply the permitted path at an immutable Git revision, retrieval route and digest. Architecture and its independent reviewer must each inspect and verify them when P ran. Block decisions if required material is missing or unreconciled.

For ordinary Refinement, main confirms the implementation claim before `coder`. Hand the change to `refinement` in the same checkout; do not run two implementations. For `/tdd`, use its own claim and freeze sequence. Confirm release before same-artifact reviewer claims. Require both independent checks to pass on the same non-empty source change. Return defects to the producer and repeat affected checks after correction. Replace a missing review, not the author. Stop for user input after three failures of a phase or gate. Completion records verdicts, verifier identities and acceptance coverage, not deployment authority.

### Step 3 — walk the gates with the user

After each phase, present the result and next action. By default, obtain user approval before executing the next phase; an explicit "run all" authorization permits the approved phase sequence without repeated execution prompts. This phase-execution approval is separate from review PASS and separate from artifact activation approval. A gate PASS never authorizes activation, and activation approval never authorizes an unapproved next phase.

### Step 4 — lifecycle duty (main session only)

At each gate, only the main session activates after applicable checks and explicit user consent, then verifies active status before dependent dispatch. Preserve assigned creation and claim/release rights. Forward the reviewer's original `<<NEEDS_ACTIVATION: ID>>` line unchanged and identity separately; apply `/forge-cycle` Step 7.5 at that handoff, not after implementation. Stop on a missing prerequisite. Surface a line-start `<<NEED_USER_INPUT:...>>` or `<<NEED_USER_INPUT_BEGIN>>` / `<<NEED_USER_INPUT_END>>` block with question, why, options and `default_if_no_answer`; silence leaves the path blocked.

## What makes SPARC different from just running the agents by hand

- **Independent review at EVERY gate.** Canonical SPARC gates Specification and Architecture with a
  *self-checklist*; the instance makes an independent different-context C4 review mandatory at Spec, Arch, and
  Refine — generator≠verifier at every handoff. This is the methodology's real value, not decoration.
- **Traceable excerpts.** Every excerpt names source ID/path and immutable revision/digest, marks its exact included and omitted scope, and carries the authorized full-source locator and retrieval route whether or not opening the full source is needed. A digest verifies bytes, not historical retrieval: an artifact ID read from a rooted live workspace does not select an old revision. For live-only sources, verify the digest when opened; if the required revision is not retrievable or the digest differs, say so and block affected decisions. Independent reviewers inspect mandatory originals themselves.
- **Refinement→TDD delegation.** When the feature is test-critical, Refinement hands off to the `/tdd`
  hook-gate so the tests are independently frozen before GREEN — fail-closed test-immutability without a new hook.
- **Pseudocode's conditional-freeze handled honestly.** Pseudocode is a non-freezable intermediate; its
  C4+C6 are co-located at the Architecture gate (the architect-reviewer certifies the algorithm was carried
  into the RFC; the Arch-gate EVID pins it under `## Pseudocode-absorption`).

## Bounded scale

MICRO scope may skip Pseudocode and use a light Spec only when a full SPARC walk was not explicitly
requested. It does not skip independent Refine review or the active Architecture RFC requirement. No
gate may be bypassed.

## HARD RULES

1. **Single feature in an active system only.** Greenfield → `/bmad`; brownfield → Strangler; Build-only → `/tdd`. The master refuses otherwise (Precondition C1).
2. **Dispatch has one owner per attempt; activation belongs to the main session.** Delegate only with explicit authorization and confirmed capability. Preserve phase authors' and reviewers' assigned creation and claim/release rights.
3. **Every phase gate is an independent context** (generator≠verifier). The C4 reviews at Spec, Arch, and Refine are mandatory, not optional — this is the upgrade over unenforced SPARC.
4. **No source/test until the Architecture RFC is active.** Phase ordering enforces SPARC's "no code before design"; this is not a fail-closed hook.
5. **Pseudocode is non-freezable** — its review is co-located at the Architecture gate (`## Pseudocode-absorption`); never run it as production logic without that certification.

## Related

- `sparc-orchestrator` agent — phase/gate contract and optional explicitly authorized delegated dispatcher (`agents/sparc-orchestrator.md`).
- `/tdd` (RFC-012) — the Build-stage sibling instance; SPARC's Refinement delegates to it for test-immutability.
- `/bmad` (RFC-013) — the greenfield sibling; `/smith` — the master-of-masters router (SPARC is Row 3).
- RFC-016 (the SPARC instance), ADR-010 (the contract), ADR-012 (the hook-gate → hook-gate=No, no new hook/state).
