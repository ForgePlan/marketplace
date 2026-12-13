---
name: riper
description: 'RIPER methodology orchestrator — Research → Innovate → Plan → Execute → Review — the FOURTH instance of the AD/AID-PDLC sub-cycle contract (ADR-010 / RFC-018). Drives a bug / scoped change / investigation in an EXISTING active system through five modes, MAIN-SESSION-orchestrated (hook-gate=No → no dispatched master, no hook), with a mandatory independent C4 verifier at every mode gate and — uniquely — a dedicated C4+C6 on the non-freezable Research product (a Research NOTE + an `## Pinned revision` EVID + a Plan-gate pin-freshness re-check): RIPER is the first instance to exercise ADR-010''s conditional-freeze path end-to-end. Each phase delegates to existing fpl-skills (/research, /refine or /fpf-decompose, /rfc create, /sprint or /forge-cycle, /audit) with explicit phase tracking. **MCP-first per PRD-022 Tier A** — forgeplan artifact creation uses `mcp__forgeplan__forgeplan_new` + `_link` + `_validate` when MCP is available; CLI fallback (`bash forgeplan ...`) only when MCP server not connected. Triggers (EN/RU) — "riper", "research innovate plan execute review", "/riper", "пройди riper", "RIPER цикл", "production bug", "investigate before fixing".'
origin: forgeplan
disable-model-invocation: true
allowed-tools: Read Write Edit Bash(test *) Bash(forgeplan *) Bash(command *) Bash(grep *) Bash(ls *)
---

# riper — RIPER methodology orchestrator

Walks a task through the five RIPER phases — **Research → Innovate → Plan → Execute → Review** — by delegating to the right existing fpl-skill at each phase, with explicit progress tracking. RIPER is not a separate engine; it's a vocabulary overlay on top of skills you already have.

> **`/riper` is the contract-conformant methodology for a bug / scoped change / investigation in an EXISTING active system** (smith Row 4 — "investigate before you touch"). For a clean new feature use `/sparc` (Row 3); for greenfield use `/bmad` (Row 1); for plain forgeplan-vocabulary orchestration with no Research-gate use `/forge-cycle`. The vocabulary-overlay delegation below is how each mode is *executed*; the contract section is what makes this an ADR-010 instance (mandatory per-gate C4 + the non-freezable Research C4+C6) — which `/forge-cycle` does NOT have.

---

## The ADR-010 contract this instantiates (RFC-018)

RIPER is the **fourth instance** of the AD/AID-PDLC sub-cycle contract (ADR-010); peers are `/tdd` (RFC-012), `/bmad` (RFC-013), `/sparc` (RFC-016). The ADR-012 **hook-gate** asks: does this methodology warrant a *fail-closed PreToolUse hook* binding human/out-of-band edits (as TDD's test-immutability and BMAD's no-code-before-plan do)? For RIPER the answer is **hook-gate=No**: there is **no dispatched master agent and no fail-closed hook** — the **MAIN SESSION orchestrates** the walk, dispatching each mode agent + each C4 verifier as a separate isolated context and ensuring each gate's EVID is recorded before the next mode. Activation occurs only where lifecycle policy requires it and only by the authorized lifecycle owner after applicable gates and authorization; R_eff alone is not activation authorization. (A dispatched orchestrator subagent cannot nest-dispatch the mode agents — proven in the SPARC dogfood, EVID-165 — so hook-gate=No instances have no dispatched executor; the main session is it.)

| Contract | RIPER instance |
|---|---|
| **C1 Entry** | A scoped bug / change / investigation against an EXISTING active system (Row 4). Refuse greenfield (→ `/bmad`) and a clean new feature (→ `/sparc`); don't advance a mode whose input isn't ready (Plan requires the Research C6 EVID=SUFFICIENT **and a fresh pin**). |
| **C2 Master** | the MAIN SESSION (hook-gate=No). This skill is the codified walk contract; the main session is the dispatcher. |
| **C3 Mode agents** | Research=`research-analyst` (+`debugger`/`error-detective` for bugs) → Innovate=`research-analyst`+`adr-architect` → Plan=`adr-architect`/`specification` → Execute=`coder` (optionally the TDD sub-cycle) → Review=`evidence-recorder`. |
| **C4 Verifier** | mandatory, independent (different fresh context each — the addition over canonical RIPER, which has none): **Research-gate=`artifact-reviewer`** (the novel one — see below); Plan-gate=`architect-reviewer` (+`system-dev` for large blast-radius); Execute-gate=`tester`+`code-reviewer`. |
| **C5 Enforcement** | hook-gate=No — no hook. Phase-ordering (no `coder` dispatch until the Plan RFC is `active`) + the **Deviate-Return-to-Plan** rule + a read-only Research agent (structural for `research-analyst`; social for the write-capable bug agents — see the enforcement note). |
| **C6 Exit** | each gate emits an EVIDENCE carrying its C4 verdict + identity; the Research gate's EVID carries a `## Pinned revision` section (the C6 record for the non-freezable Research NOTE); the Review EVIDENCE is the terminal exit. Only the authorized lifecycle owner activates, after applicable gates and required authorization; never activate on R_eff alone or by virtue of the Profile A/B author or reviewer role. |

### Per-mode HARD constraints (name them; enforce socially + at the tool layer)

- **Research** — gather information ONLY; **forbidden**: suggestions, plans, code, specs. The Research agent returns observations/findings; the authorized orchestrator records the mandatory Research NOTE.
- **Innovate** — explore approaches; ideas ONLY; **forbidden**: binding specs, code.
- **Plan** — produce or reuse the applicable Plan RFC; **forbidden**: any code, even examples. The independent Plan fitness gate applies even when an existing RFC is reused. The human approves the plan and scope; the authorized main session activates it, and no code dispatch begins until the Plan RFC is active and human-approved.
- **Execute** — implement the approved result within its scope. **Deviate-Return-to-Plan:** return to Plan when requirements, authorization, significant risk, or a shared contract changes. Ordinary implementation choices within approved scope do not restart Research or Plan. If an observed blocker requires a new prerequisite, state which completion criterion it enables; keep adjacent improvements as follow-ups. If evidence disproves a diagnosis, reassess or remove the speculative change; never add fallback machinery by default.
- **Review** — validate Execute against Plan; **forbidden**: changes; flag every deviation.

**Enforcement is NOT uniform (be honest about it):** `research-analyst` is Profile C (denies Write/Edit/Bash — read-only Research is *structural* at the tool layer). But the bug-Research agents are NOT: `debugger` is write-capable (`tools:[Read,Write,Edit,Bash,Glob,Grep]`) and `error-detective` has Bash. When a bug-Research dispatch uses them, "Research gathers info only" is **social discipline + Deviate-Return-to-Plan + the Research C4 unbias check** (which flags a NOTE showing premature edits or a leaked solution), NOT tool-layer-structural. State this residual risk; do not over-claim "structural".

### The non-freezable Research C4+C6 (RIPER's contract contribution — the first end-to-end conditional-freeze exercise)

Research produces a **standalone NON-FREEZABLE product** — a Research NOTE (`kind="note"`, title `Research: <task>`: problem restated; files read + rationale; observations; open questions; explicit "no solution proposed"). **Who records it (EVID-172 F2):** `research-analyst` is Profile C (denies `forgeplan_new`) — it investigates read-only and *returns the synthesis*; the **orchestrator (or a Profile A agent) records** that synthesis as the NOTE via `forgeplan_new`. The NOTE is never absorbed by any later artifact (unlike SPARC's Pseudocode, which the RFC absorbed → SPARC could co-locate its C4+C6). So Research gets a **dedicated standalone gate**:

1. **C4** — `artifact-reviewer` (a different context from the `research-analyst` producer) reviews the NOTE → verdict **SUFFICIENT / INSUFFICIENT / BIASED** on four checks: (a) **coverage** — right files/modules read vs the problem; (b) **unbiasedness** — no leaked solution, no premature source edits during Research; (c) **sufficiency** — does evidence support the next decision? For an architectural decision governed by FPF ADI, keep its ≥3-hypothesis floor; do not expand research just to reach three hypotheses when a bounded diagnosis is already supported; (d) **no missing context** — names known-relevant unread areas. A bounded diagnosis is sufficiently supported when the user's original symptom is reproduced, evidence discriminates the cause, a bounded fix is identified, and relevant verification is available. Reuse valid existing evidence. Record unavailable reproduction or verification as a limitation, not certainty.
2. **C6** — the C4 EVIDENCE body carries a **`## Pinned revision`** section: the exact NOTE id + a **body-content hash** (the basis is defined in step 3) + the verdict. *This EVID, not a frozen artifact, is what "pins the reviewed revision"* (ADR-010's conditional-freeze wording — no freeze step for a non-freezable product).
3. **Plan-gate PIN-FRESHNESS re-check (MUST):** before dispatching Plan, the main session (or `/methodology-check`) **re-reads the Research NOTE, recomputes its body-content hash, and compares it to the hash in the C6 `## Pinned revision`. On mismatch the pin is STALE → Plan is REFUSED until a fresh C4+C6 cycle re-pins the current NOTE.** This is a read-time comparison, not a hook (hook-gate=No-compatible), and closes the TOCTOU between pin-time and Plan-gate-time. **Hash basis (MUST — EVID-172 F1):** hash the NOTE's **body content — the sections from the first `##` onward — explicitly EXCLUDING forgeplan's mutable frontmatter/metadata (status / R_eff / `updated_at` / links).** Do NOT hash the rendered projection file: forgeplan regenerates it (its sha256 flips) on UNRELATED graph events — e.g. activating an informing EVID re-scores the NOTE and rewrites its metadata — so a whole-file pin gives **false-stale** and spuriously refuses Plan on every downstream activation/link/score. Worked recipe (the demonstrated-stable basis in EVID-172): `awk '/^## /{p=1} p' Research-NOTE.md | shasum -a 256`.
4. **Re-research invalidates the pin:** amending the NOTE (re-entry from Review) requires a NEW C4+C6 before Plan may proceed.

### Execute → TDD delegation (optional)

When the change is test-critical, Execute may delegate to the **TDD sub-cycle** (`/tdd`, RFC-012) so the failing tests are independently frozen before GREEN — fail-closed test-immutability without RIPER owning a hook (the contract composes: instance #4 nests instance #1 at Execute).

### hook-gate=No boundary — autonomous RIPER is an ACCEPT-BY-DESIGN gap, NOT an enforced invariant

hook-gate=No is load-bearing on a **human at the Plan→Execute gate**. `/autorun` runs without approval checkpoints (its `human_required` does not list Plan→Execute), so a Row-4 bug driven autonomously would skip that gate. RIPER does **not** close this with a per-RIPER hook (canonical RIPER has none); instead it is a **named accept-by-design social-discipline gap** (the G5/G6/G7 family — see marketplace CLAUDE.md «Social-discipline boundaries»; the skip signal is semantic, not structurally parseable, and the Execute C4 chain still catches a bad fix at Audit). The stronger mitigation — an `/autorun`-side refuse/escalate guard for RIPER Row-4 — is a tracked follow-up (NOTE-013 DEFER-016), NOT a RIPER hook. **Do not run RIPER fully autonomously expecting the hook-gate=No guarantee to hold; the human Plan-approval gate is the guarantee.**

---

## Phase mapping

| RIPER phase | Delegates to | Output |
|---|---|---|
| **R**esearch | RIPER-scoped, observation-only findings via [`/research <topic>`](../research/SKILL.md) | Orchestrator-recorded Research NOTE + independent C4 verdict SUFFICIENT and pinned body hash; no standalone REPORT.md by default |
| **I**nnovate | [`/refine <plan>`](../refine/SKILL.md) OR [`/fpf-decompose`](../../../fpf/skills/fpf-knowledge/SKILL.md) OR [`/ddd-decompose`](../ddd-decompose/SKILL.md) (DDD-flavoured) | Ideas and decisions needed for this task; create only artifacts required by policy |
| **P**lan | [`/rfc create`](../rfc/SKILL.md), reusing an applicable RFC when appropriate | Approved active Plan RFC plus independent Plan gate |
| **E**xecute | [`/sprint`](../sprint/SKILL.md) for the approved build slice | Code + tests + required verification evidence; never the full `/forge-cycle` lifecycle |
| **R**eview | [`/audit`](../audit/SKILL.md) | Multi-expert findings, decision to ship or revise |

The skill does not duplicate downstream phase logic. Execute delegates only the scoped build slice; it must not start `/forge-cycle` end-to-end, which would repeat routing, planning, evidence and activation workflow.

---

## When to use

- Your team uses RIPER terminology and you want one orchestrator command that maps to it.
- You want explicit phase tracking visible during the run (a kind of progress bar across the cycle).
- User explicitly invokes `/riper` or asks "do this with RIPER", "пройди RIPER".

## When NOT to use

- The task is NOT a bug/investigation needing Research-before-touch — a clean new feature is `/sparc` (Row 3), greenfield is `/bmad` (Row 1), and plain forgeplan-vocabulary orchestration with no Research-gate is `/forge-cycle`. (`/riper` adds the mandatory per-gate C4 + the non-freezable Research C4+C6 that those do not have — use it when that investigation discipline is the point, not just for the vocabulary.)
- The task is single-phase (just code review, just research) — call that skill directly.
- The task is fully open-ended exploration — use `/research` standalone.

---

## Process

### 1. Orient

```bash
pwd
test -d .forgeplan && echo "forgeplan workspace" || echo "no forgeplan"
command -v forgeplan
```

### 2. Applicability, goal and plan

State the user's current requested result, observable completion condition, scope, and exclusions in the plan or hand-off; carry them forward on resume, updating them if the user revises the request. Before loading the full workflow, check project relevance, risk, authorization, and applicable accepted inputs. Smith is advisory; do not require a Smith plan, formal artifact, or new approval solely because work is in a project directory or is non-trivial. A user-requested full RIPER run uses every phase and mandatory independent gate below.

Before widening diagnosis, spawning an adjacent task, or adding a formal artifact, identify the observed blocker and which completion criterion it enables. If it is only an improvement, keep it as a follow-up, not a prerequisite. Reuse applicable approved inputs and allow independently ready work to proceed while unrelated work is blocked.

Show the user the planned phase chain before starting:

```
RIPER cycle plan for "<task>":

  R — Research      → /research "<topic>"
  I — Innovate      → /refine + /fpf-decompose
  P — Plan          → /rfc create
  E — Execute       → scoped build slice via /sprint or an authorized coder
  R — Review        → /audit (independent reviewers required by applicable policy)

Stops on applicable safety boundaries (push to main, secrets, deploys).

Proceed only with authorization for the requested full workflow. If it is not already established, request that authorization. Human approval of the Plan RFC and scope is always required before Execute.
```

Non-trivial production defects always remain Row 4, with full RIPER as the default. A bounded route may omit other RIPER phases only when project policy explicitly permits it, sufficient evidence is already available, and neither the user nor policy requests/requires full RIPER; that route remains Row 4 but is not a full RIPER run. In every route, the Research NOTE must receive independent C4 verdict SUFFICIENT, its body hash must be pinned, and freshness must be checked before Plan or code; chat context and existing RFCs never waive this. A full RIPER run completes all five phases and mandatory gates, including Plan review, human approval, and an active Plan RFC before Execute.

### 3. Execute phase by phase

For each phase:

- **Announce**: `▶ Phase 1: Research — requesting RIPER-scoped, observation-only findings from /research <topic>`
- **Run** the delegated skill
- **Capture** the findings for the authorized orchestrator; record an artifact path or ForgePlan ID only when that orchestrator creates or reuses the required Research NOTE
- **Report** the result and gate outcome before the next mode. Continue under the existing authorization unless an applicable approval gate is reached, authorization is missing, or a material scope/risk/commitment change needs the user's decision.

If user says no — stop, capture progress so far, exit cleanly. The skill is **resumable** — re-running picks up where it left off.

### 4. Track and report

Maintain a phase tracker in chat:

```
[██████████░░░░░░░░░░░░░░] 2/5 phases complete

  ✓ Research      Research NOTE + independent C4 SUFFICIENT; `## Pinned revision` matches current body hash
  ✓ Innovate      <actual decisions needed for the requested result>
  ▶ Plan          RFC review pending; human approval required before activation/Execute
  ⏳ Execute       pending
  ⏳ Review        pending
```

### 5. Final report

After all 5 phases:
The final report must compare the user's current acceptance condition with observed implementation and verification evidence. State what is proven, what remains blocked, and which artifacts/gates were completed; completed agents or documents alone do not prove the requested result.

```
RIPER cycle complete for "<task>".

  R   Research    → Research NOTE + independent C4 SUFFICIENT; pinned body hash verified fresh before Plan
  I   Innovate    → <actual decisions needed for the requested result>
  P   Plan        → <applicable RFC> (independent C4 PASS; human-approved and active before Execute)
  E   Execute     → <actual change and relevant verification result>
  R   Review      → <actual independent verdict and unresolved findings>

Acceptance check: <user's observable completion condition> — <evidence that it is met, or the remaining gap>

Artifacts actually created or updated for this task, if any:
  <artifact ID> → <observed status and task-relevant result>

Next: gh pr create (you do this; the skill stops here for safety).
```

---

## Forgeplan integration (MCP-first per PRD-022)

Create only the artifacts required by the requested result, the applicable project policy, and the RIPER contract. Do not create a duplicate artifact when an applicable one can be reused. For every Row 4 route, the Research NOTE and its independent pinned C4+C6 EVID are mandatory. For a full RIPER run, the Plan artifact and gate requirements remain mandatory even when an existing RFC is reused as input. Detect MCP availability before any artifact write; use the authorized surface.

### Per-phase artifact creation

| Phase | MCP path (preferred) | CLI fallback |
|---|---|---|
| Research | The authorized orchestrator records the mandatory Research NOTE; the independent C4 EVID pins its body revision. Reuse an existing NOTE only if it is the current Research output and meets the gate. | Same requirement; use only where CLI writes are authorized. |
| Innovate | Record only artifacts required by scope/policy; reuse applicable active decisions and do not manufacture a PRD/ADR. | Same requirement; use only where CLI writes are authorized. |
| Plan | Produce/reuse the applicable Plan RFC; complete its independent fitness gate and approval before Execute. Existing RFCs are inputs, not a bypass of these gates. | Same requirement; use only where CLI writes are authorized. |
| Execute | Record required implementation and verification evidence for the requested result. | Same requirement; use only where CLI writes are authorized. |
| Review | Complete the mandatory independent Review gate and record its verdict. | Same requirement; use only where CLI writes are authorized. |

### After all phases

Link or score only artifacts that exist and only when the relationship or score is required by the task and applicable policy. The main-session orchestrator follows the applicable lifecycle and user authorization; R_eff alone is not activation authorization.

### Relationship to `/forge-cycle`

`/forge-cycle` (in [`forgeplan-workflow`](../../../forgeplan-workflow/README.md)) orchestrates the generic forgeplan lifecycle (Route → Shape → Build → Evidence → Activate). For ordinary work the artifact graphs overlap. But since RFC-018, `/riper` is **NOT merely a vocabulary relabel of `/forge-cycle`** — the contract-conformant path adds two things `/forge-cycle` lacks: a **mandatory independent C4 verifier at every mode gate** (generator≠verifier) and the **dedicated non-freezable Research C4+C6 + Plan-gate pin-freshness re-check**. Pick `/riper` for a bug/investigation where Research-before-touch discipline is the point; pick `/forge-cycle` for plain orchestration where it is not.

---

## Decision: `/riper` vs `/forge-cycle` vs `/autorun`

| Command | Phase names | When to pick |
|---|---|---|
| `/riper` | Research → Innovate → Plan → Execute → Review | Full methodology for a bug/scoped-change/investigation in an active system (Row 4); every phase and mandatory C4/C6 gate applies. A bounded route, where policy explicitly allows one, is not RIPER. |
| `/forge-cycle` | Route → Shape → Build → Evidence → Activate | Default generic orchestration; forgeplan's native vocabulary; no Research-gate |
| `/autorun` | Same as `/forge-cycle` (delegates to it) | Unattended overnight runs (no checkpoints) — **do NOT run RIPER work autonomously: hook-gate=No depends on the human Plan→Execute gate (DEFER-016)** |

`/forge-cycle` and `/autorun` share an engine; `/riper` is the contract instance with the extra C4 gates + the conditional-freeze Research gate. Difference is **methodology discipline + interactivity**, not just vocabulary.

---

## Anti-patterns

- ❌ **Reimplementing phase logic in this skill.** Use an available permitted research method. Repairing `/research` is methodology-maintenance work and requires separate authorization, unless a demonstrated indispensable blocker prevents the requested result and the user authorizes that repair. Report a genuinely missing capability or keep a workflow improvement as a follow-up; do not delay the product fix to repair the workflow.
- ❌ **Running both `/riper` and `/forge-cycle` on the same task.** They produce overlapping artifacts. Pick one.
- ❌ **Skipping Review at the end.** RIPER's loop closure is the Review phase. Without it, the loop is incomplete and the methodology contract isn't honoured.
- ❌ **Using RIPER vocabulary in commit messages or PRD bodies.** The artifacts go into forgeplan which uses native vocabulary. Translate at the artifact boundary.
- ❌ **Skipping the mandatory C4 at any mode gate, or treating the Research NOTE as optional.** Since RFC-018, all five phases, the independent C4 at each mode gate, and the Research C4+C6 pin plus Plan-gate freshness re-check are required for a full RIPER run. Chat context or an existing RFC may be reused but never waives these gates. A narrower permitted route is not a RIPER run.
- ❌ **Running RIPER fully autonomously (e.g. via `/autorun`) and assuming hook-gate=No holds.** It depends on a human at the Plan→Execute gate; autonomous use is a named accept-by-design gap (DEFER-016/017), not an enforced invariant.

---

## Companion skills

- [`/forge-cycle`](../../../forgeplan-workflow/) — equivalent orchestrator with forgeplan's native phase names
- [`/autorun`](../autorun/SKILL.md) — unattended overnight variant
- [`/do`](../do/SKILL.md) — interactive variant of `/autorun`
- [`/research`](../research/SKILL.md), [`/refine`](../refine/SKILL.md), [`/rfc`](../rfc/SKILL.md), [`/sprint`](../sprint/SKILL.md), [`/audit`](../audit/SKILL.md) — phase-level skills called by `/riper`

For methodological context: see [`docs/METHODOLOGIES.md`](../../../../docs/METHODOLOGIES.md) — RIPER vs forgeplan's lifecycle.
