---
name: tdd
description: |
  EN: Purpose: run enforced TDD for an active PRD and scenario-bearing SPEC: plan → RED → independent validation and oracle freeze → GREEN → Audit. Select test-first implementation in a bound checkout; not test writing alone or post-build review.
  RU: Назначение: провести принудительный TDD для активных PRD и SPEC со сценариями: план → RED → независимая проверка и фиксация oracle → GREEN → Audit. Для реализации с тестами сначала в закреплённом checkout; не для отдельного написания тестов или post-build ревью.
  Triggers: "tdd", "/tdd", "test-driven", "test driven development", "write tests first", "RED GREEN",
  "frozen oracle", "enforced tdd", "tests before code", "напиши тесты сначала", "TDD цикл", "красный зелёный"
---

# /tdd — enforced-TDD sub-cycle entry point

`/tdd` is the entry point the **`tdd-orchestrator`** (the L2 methodology master) uses to run the full
enforced-TDD sub-cycle for a feature that already has an active SPEC. It is the first instance of the
**AD/AID-PDLC sub-cycle contract** (ADR-010): forgeplan is the harness that gates entry and exit; the
TDD plugin supplies the master (C2) + phase agents (C3) + the independent verifier (C4); a fail-closed
PreToolUse hook (C5) keeps the phases honest. Writing the tests **is** the act of design — the SPEC's
frozen `#### Scenario`s are declarative design, the tests are executable design, the code realizes them.

This skill documents the dispatch sequence the orchestrator follows, the phase/state CLI it writes, the
already-built gate it relies on, and the `stack.json` config the gate reads. Per **RFC-012 FR-7** and
**DESIGN D0a / D3**.

> **Scope boundary.** This sub-cycle owns Design→Build (plan → RED → freeze → GREEN → lint). It does
> **not** re-run a QA/probe slab on the code — that is the forgeplan **Audit** stage (its own sub-cycle:
> `code-reviewer` / `guardian` / `security-expert` for the CODE). `/tdd` hands off into Audit at C6.

---

## Hard precondition (C1 entry gate)

The sub-cycle starts **only** when **PRD + SPEC are both `active`** and the SPEC carries at least one
`#### Scenario` block. No SPEC → no oracle → no plan. The orchestrator **refuses to start** without
them — forgeplan holds the reins here.

Check before dispatching anything:

```
forgeplan_get SPEC-NNN --workspace "<workspace>" # active; body has #### Scenario
forgeplan_get PRD-NNN --workspace "<workspace>"  # parent must be active
```

If the SPEC is `draft`, or has no `#### Scenario` blocks, **stop** and route the user to the
Specification phase (`agents-sparc:specification` / `/forge-cycle`) to produce a scenario-bearing SPEC
first. Do not synthesize scenarios on the fly — the SPEC is the frozen oracle, and an oracle invented
mid-flight defeats the entire control.

---

## Dispatch sequence (C2 master coordinates A→B→C→D)

The `tdd-orchestrator` **coordinates, never executes** — it dispatches each tier as a **separate Task
in an isolated context**, enforces a blocking quality-gate between every phase, and writes nothing
itself (its denylist blocks Write/Edit + forgeplan mutations). All four contexts (A/B/C/D) are
**separate dispatches** — this is required, not optional: it is the generator≠verifier discipline
(ADR-009 / ADR-010) applied to tests, not just code.

**Separate contexts, one checkout.** Before setup, the authorized outer orchestrator chooses an
absolute physical `checkout_root` and starts the hook-enabled session there. Optional isolation is
one worktree for the **whole cycle**, not a new worktree per phase. `CLAUDE_PROJECT_DIR` must remain
bound to that checkout; `EnterWorktree` mid-session does not update it and is not supported here.
All phase briefs carry `checkout_root`, explicit ForgePlan `workspace`, absolute `state_file` and
absolute readable local `spec_path`. Reads use that workspace, not the MCP server's startup cwd.
Keep RED's uncommitted tests and state in place for the independent verifier and GREEN. Do not
request per-phase isolation or invent an override to the coder frontmatter. If the runtime cannot
preserve this binding and run the installed hook (or a verified equivalent), refuse enforced TDD.

The authorized outer orchestrator also owns coder's implementation claim after the validator
releases its own claim. Neither coder nor the TDD master may call claim/release tools or bypass
their denials through CLI. Return coder's release or retain/renew request to that owner.

**Source handoffs and frozen oracle.** Each phase receives the supplied scope and only phase-required inputs. Every excerpt is marked partial and includes source ID/path, immutable revision/digest, exact included and omitted scope, and the authorized full-source locator/retrieval route, even when full inspection is unnecessary. A rooted ForgePlan artifact ID selects the live artifact, not historical bytes; a digest verifies bytes but does not retrieve an old revision. For live-only sources, verify the digest when opened. The entire frozen SPEC, frozen test files, and original C4 evidence remain mandatory; excerpts cannot replace them. Provide the SPEC's exact local path and normalized full-file SHA-256, frozen test paths and revisions/digests, and evidence ID/revision. Open originals when required by the decision and for independent review. If unavailable, mismatched, or conflicting, name the authorized retrieval route and block affected decisions pending reconciliation.
| Step | Phase | Agent (context) | In → out | Gate to advance |
|------|-------|-----------------|----------|-----------------|
| 0 | — | orchestrator | precondition check (C1) | PRD+SPEC active, SPEC has `#### Scenario` |
| A | `tdd-plan` | `tdd-planner` (ctx A) | frozen scenarios → test **PLAN** (what to assert, edge cases, RED-first) — language-neutral, no code | plan artifact exists |
| B | `tdd-red` | `coder-tdd` (ctx B) | plan + `stack.json` → **failing tests** in the stack's engine | valid RED confirmed (see below) |
| C | `tdd-red` | `tdd-test-validator` (ctx C) | tests → **PASS / CONCERNS / BLOCKER** + EVIDENCE | PASS → **freeze oracle** (D6); FAIL → back to coder-tdd |
| D | `tdd-green` | `coder` (ctx D, reuse `agents-core:coder`) | frozen RED tests + SPEC → **GREEN** (cannot edit tests) | tests pass; lint clean |
| exit | `done` | orchestrator | EVIDENCE-out (carries C4 PASS verdict) → forgeplan **Audit** | per C6 below |

> **Note on phase `tdd-red`:** it spans **both** Step B (coder-tdd writes tests) and Step C (tdd-test-validator certifies them). The state does NOT advance to `tdd-green` until the validator PASSes and the oracle is frozen — two agents legitimately share the `tdd-red` phase label; this is not a state duplication.

```
[C1: PRD + SPEC active, SPEC has #### Scenarios]
  ▼ tdd-planner ........ (ctx A) scenarios → test PLAN ("what to assert")
  ▼ coder-tdd .......... (ctx B) plan → failing tests (RED), language-specific
  ▼ tdd-test-validator . (ctx C) tests correct? cover every scenario? valid RED? not vacuous?
  │     FAIL → back to coder-tdd ;  PASS → FREEZE oracle (normalized SPEC hash)
  ▼ coder .............. (ctx D) code to pass FROZEN tests (GREEN); cannot edit tests; lint each change
  ▼ → forgeplan Audit (reviewer/guardian for CODE) → EVIDENCE (carries C4 PASS verdict) → Activate
```

### Step 0 — precondition + initialize state

After C1 passes, check that there is no unfinished managed cycle in this checkout. Use `branch_slug`
from the plugin lib and `locked_update_file` in one setup invocation. Write the branch state first,
with `phase=tdd-plan`, `spec_id`, absolute `spec_path` and an empty `spec_hash`. Then publish
`<checkout_root>/.forgeplan/tdd/active.json` with
`{"checkout_root":"<physical absolute root>","state_file":"state-<branch-slug>.json"}`.
Verify both files before dispatch. If setup was interrupted, reconcile existing state with the
intended run. A binding that points to missing state fails closed; only the authorized owner can
recover it.

**Operator recovery for missing or corrupt state.** Stop all phase agents and use a trusted
terminal outside the blocked session. Confirm the original physical checkout, branch and C1
inputs. Preserve existing state and binding files before replacing either. Use the installed
`scripts/tdd-lib.sh` to prepare new files; for example, initialize a new file at `$recovery_state`
with `locked_update_file "$recovery_state" '{phase:"tdd-plan",spec_id:$id,spec_path:$path,spec_hash:""}' --arg id "$spec_id" --arg path "$spec_path"`.
In the confirmed `.forgeplan/tdd/` directory, atomically rename that file to `state-<branch-slug>.json`.
Keep a valid binding; if it is corrupt, prepare and publish a replacement for the same checkout
and state basename using Step 0. Start again from planning and independent RED certification.
Do not recover by clearing the binding or guessing a GREEN hash.

### Step A — `tdd-planner` (phase `tdd-plan`)

Dispatch `tdd-planner` to turn the SPEC's `#### Scenario`s into a **test plan**: the cases to write,
what each asserts, the edge cases, and the RED-first ordering. Language-neutral — it picks no engine and
writes no code. It writes a **plan artifact** (via forgeplan MCP). On a complex SPEC it may invoke FPF
`fpf-decompose` to split scenarios into bounded test groups (C7, on-demand). During `tdd-plan` the gate
**denies both source and test writes** — only the plan artifact may be produced.

Gate to advance: the plan artifact exists. Orchestrator transitions state → `tdd-red`.

### Step B — `coder-tdd` (phase `tdd-red`)

Dispatch `coder-tdd` to turn the plan into **failing tests** in the stack's engine (read from
`stack.json`). It writes test files; it may write source **only** with a `STUB:TDD` marker (minimal
stubs so the tests can import/compile). It does not deliberate over options — RED authoring is a pinned
behavioral discipline.

**Valid RED** (the advance gate): a test is valid-RED iff it **compiles, executes ≥1 assertion, and
fails on that assertion** — NOT on a compile/import/collection error (NOTE-021 B6; SWE-bench
fail-before/pass-after excludes setup failures). A compile error or zero collected tests is an
**INVALID** red and must NOT unlock GREEN. The orchestrator runs the stack's `test_command` and confirms
assertion-level failure before advancing.

### Step C — `tdd-test-validator` (C4 independent verifier, still phase `tdd-red`)

Dispatch `tdd-test-validator` in a **fresh isolated context** — a different context from the one that
wrote the tests. This is the load-bearing anti-self-grading control: the agent that wrote the tests
(coder-tdd) does not certify them. It checks:

- every `#### Scenario` has ≥1 covering test;
- the RED is valid per the definition above (assertion failure, not collection error);
- tests are not tautological / vacuous;
- assertion strength is adequate;
- no mock gaps that would let a wiring failure pass silently.

It may invoke FPF `fpf-evaluate` (Trust Calculus) on contested completeness (C7). It renders a binary
**PASS / CONCERNS / BLOCKER** and emits EVIDENCE.

- **FAIL (CONCERNS/BLOCKER)** → orchestrator returns to step B (`coder-tdd`) with the findings.
- **PASS** → require the same readable local SPEC the verifier used. Compute its normalized
  full-file SHA-256 and reject errors or an empty/malformed hash. Confirm that the authorized
  outer orchestrator owns the implementation claim before atomically stamping `spec_hash`
  and `phase=tdd-green`. A missing local SPEC is a blocker, even if MCP can read it.

### Step D — `coder` (phase `tdd-green`)

Dispatch the reused `agents-core:coder` to write source code that makes the **frozen** tests pass. The
coder **cannot edit test files** — this is enforced two ways: the PreToolUse gate (binding, path+phase
aware) and the coder's GREEN discipline. If a test is genuinely wrong, the coder **STOPS** and emits
`TEST_BUG: {file}:{line} — {description}` — it never silently fixes a frozen test. Lint/format runs
after each change. If the SPEC's live normalized hash drifts from the frozen `spec_hash` mid-GREEN, the
gate BLOCKS (the oracle moved under the implementation) — re-run the validator to re-certify.

For `TEST_BUG`, confirm that GREEN has stopped and the outer orchestrator released its
implementation claim. Atomically return to `tdd-red` and clear `spec_hash`. Repair in RED,
obtain a fresh independent PASS, then reacquire the implementation claim before freezing and
dispatching GREEN again.

Gate to advance: tests pass and lint is clean. Orchestrator transitions state → `done`, hands off,
then removes `active.json` before changing branches or starting another cycle. The `done` phase
allows cleanup; keep the per-branch state as the audit record. Never clear the binding on failure.

### Step exit — EVIDENCE-out (C6) → forgeplan Audit

The sub-cycle ends by emitting an EVIDENCE artifact whose body **embeds the `tdd-test-validator` (C4)
PASS verdict and its agent identity** — the downstream gate unblocks only on that PASS from context C,
distinct from the test-author context B (ADR-010 C6 invariant: EVIDENCE presence alone is not
sufficient). Activation follows ADR-006: the orchestrator emits the activation sentinel and never calls
`forgeplan_activate` itself. The EVIDENCE then exits into the forgeplan **Audit** stage
(`code-reviewer` / `guardian` for the CODE) → Activate.

---

## The SPEC is immutable once frozen (supersede, never edit in place)

The frozen oracle is not just "don't touch the tests" — the **SPEC itself is append-only**. Once
`tdd-test-validator` PASSes and the orchestrator stamps `spec_hash`, the SPEC must not be edited in
place. Editing it mid-cycle erases requirement history and silently moves the target the tests were
certified against — the gate detects this as oracle drift and BLOCKS.

If a requirement genuinely must change:

1. **Do NOT overwrite the SPEC.** Write a **delta-spec** — an explicit diff with `## ADDED Requirements`,
   `## MODIFIED Requirements` (BEFORE/AFTER), `## REMOVED Requirements`. This is `git diff` for
   requirements: six months later `git log` over the deltas explains *why* a requirement changed,
   with its date and context.
2. **Supersede** the SPEC via `/supersede` (S12 OpenSpec discipline — `adr-supersede` template).
   The predecessor is marked `superseded`; the new SPEC carries the delta.
3. **Restart the TDD cycle** on the new SPEC so a fresh oracle is frozen against the new requirements.

The frozen `spec_hash` is the same idea as evidence decay: it pins "these tests were certified against
*this* requirement state". When requirements move, the old oracle is stale — you reaffirm-or-supersede,
you do not patch. Dependent SPECs (the DAG recorded in `## Related` / Triggers) should be reviewed when
a SPEC supersedes — a change here may force a delta in a search/migration/API SPEC downstream.

---

## Phase model (micro-states inside Build)

State lives per branch in `<checkout_root>/.forgeplan/tdd/state-<branch-slug>.json`. Its basename is
pinned in checkout-local `active.json`; missing/malformed pointed state or a branch/checkout
mismatch fails closed. `branch_slug` normalizes the branch name and appends a six-character hash.
The orchestrator writes transitions through shell helpers; the hook only reads.

| Phase | who works | test file | source file | transition out (gate) |
|-------|-----------|-----------|-------------|-----------------------|
| `tdd-plan` | tdd-planner | deny | deny | plan artifact exists |
| `tdd-red` | coder-tdd → tdd-test-validator | **allow** | deny unless `STUB:TDD` marker | valid RED confirmed **and** validator PASS |
| `tdd-green` | coder | **deny (#1 control)** | allow (blocked on SPEC-hash drift) | tests pass + lint clean |
| `done` | — (→ forgeplan Audit) | allow | allow | terminal — gate allows all writes |
| (no state and no managed binding) | — | allow | allow | TDD not active on this branch |

The GREEN test-path control denies direct `Write`/`Edit`/`MultiEdit` targets classified by the stack
globs. Bash inspection covers recognized write patterns and extracted targets; it is **not**
arbitrary-shell filesystem isolation. Runtime permissions and phase-agent restrictions remain
necessary. Other runtimes do not inherit Claude's hook enforcement from these prompts.

---

## The already-built gate (C5 enforcement)

The PreToolUse gate is **already built** — do not re-implement it:

- **Hook config**: `hooks/hooks.json` → `PreToolUse` matcher `Write|Edit|MultiEdit|Bash` →
  `bash ${CLAUDE_PLUGIN_ROOT}/hooks/tdd-gate.sh` (timeout 10s). Registered when the plugin is enabled.
- **Gate script**: `hooks/tdd-gate.sh` — Claude's registered `PreToolUse` hook checks tool calls
  in the managed session, including subagents. A prompt or another runtime loading the agent text
  alone is not proof this hook executes.
- **Shared bash lib**: `scripts/tdd-lib.sh` — provides `classify_file`, `canonicalize_path`,
  `_has_write_pattern`, `get_target_file`, `locked_update_state`, `sha256_hash_file`, and
  `normalized_spec_hash`. The phase/state CLI reuses `locked_update_state` + `normalized_spec_hash`.

### Block mechanism (DESIGN D2 — `permissionDecision:deny`, fail-closed)

- **Deny**: `exit 0` + stdout JSON
  `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"<why>"}}`.
- **Allow**: plain `exit 0` (no stdout).
- **Fail-closed (`exit 2`)**: malformed input/state/binding, missing bound state or stack config,
  checkout/branch mismatch, or unknown phase. Missing/invalid frozen hash, missing/unreadable local
  SPEC and failed hashing also block GREEN writes (permission denial or exit 2), never allow.

### What the gate enforces per phase

The gate reads `phase` from the state file, classifies the target file via `stack.json` globs, and
applies the phase rule:

- `tdd-plan` → deny source **and** test writes.
- `tdd-red` → allow test writes; deny source writes **unless** the write content contains `STUB:TDD`.
- `tdd-green` → deny test writes; permit classified source/other writes only with a valid frozen
  hash and matching readable local SPEC. Missing oracle data or hash drift blocks.
- `done` → allow cleanup and writes. No state **and no managed binding** → TDD inactive.

`disallowedTools` on the agents is the **coarse, secondary** layer (tool-name-scoped, our B2 paradigm);
the hook is the **path + phase-aware backstop** and the **sole structural control** on test-path writes
(Claude Code `disallowedTools` cannot express path-scoped denial). Defense in depth — neither alone is
sufficient.

---

## Phase/state CLI (orchestrator writes, hook reads)

There is no standalone phase CLI or native state machine here. Source the installed plugin's
`scripts/tdd-lib.sh`; call its `locked_update_file` / `locked_update_state` shell functions with
absolute paths in the managed checkout. Initialization writes branch state before publishing
`active.json`, in one invocation. Transitions update the named state; the hook reads both files.

State file shape (`.forgeplan/tdd/state-<branch-slug>.json`):

```json
{ "phase": "tdd-plan | tdd-red | tdd-green | done",
  "spec_id": "SPEC-NNN",
  "spec_path": "<path to the SPEC artifact body>",
  "spec_hash": "<normalized full-file SHA-256 — empty until validator PASS, then stamped>",
  "plan_artifact": "<path>",
  "started_at": "<ISO>",
  "phase_entered_at": "<ISO>" }
```

Conceptual operations (each an atomic `locked_update_state` write under a mkdir-lock):

| Operation | When | Effect |
|-----------|------|--------|
| init | step 0, after C1 passes | write managed binding + `phase=tdd-plan`, `spec_id`, absolute local `spec_path`; `spec_hash` empty |
| advance → `tdd-red` | plan artifact exists | set `phase=tdd-red`, `plan_artifact`, `phase_entered_at` |
| **freeze** → `tdd-green` | validator PASS (C4) | stamp `spec_hash = normalized_spec_hash(spec)`; set `phase=tdd-green` |
| advance → `done` | tests pass + lint clean | set `phase=done`; after handoff remove `active.json`, retaining branch state |

Freezing uses `normalized_spec_hash` (CRLF→LF, per-line trailing-whitespace stripped, trailing blank
lines dropped — **safe normalization only**, no semantic reordering). Before permitting a classified
GREEN write, the hook compares the live SPEC to the frozen `spec_hash`. A mismatch is a blocker.
This is not a filesystem sandbox or a substitute for the artifact-write policy.

---

## `stack.json` — language binding (DESIGN D5)

The gate cannot call MCP, so it reads the test/source globs from a fast client-side cache:
`.forgeplan/tdd/stack.json`. This is a **derived projection**, never hand-authored as source.

- **Source of truth** = a **stack-ADR** (`kind=adr`, e.g. "Stack: Python / pytest") — durable, in the
  artifact graph, set once per project. This matches the harness model (decisions live in the graph) and
  C1 entry-by-state (the master reads the stack from the artifact).
- **Derived cache** = `.forgeplan/tdd/stack.json`, generated by the orchestrator/setup **from** the
  stack-ADR so the hook reads it without MCP (A2/A5).

The gate reads these flat fields from `stack.json`:

```json
{ "language":        "python",
  "test_command":    "pytest -q",
  "test_file_glob":  "tests/*.py|*_test.py|test_*.py",
  "source_file_glob": "src/*.py",
  "red_confirm":     "FAILED",
  "lint_command":    "ruff check ." }
```

Globs are pipe-delimited; a pattern containing `/` matches the full relative path, otherwise the
basename. `test_file_glob` and `source_file_glob` drive `classify_file`; `red_confirm` is the
assertion-failure marker the orchestrator uses to distinguish a valid RED from a collection error;
`test_command` / `lint_command` are what the orchestrator runs at the RED and GREEN gates.

- **Name discipline**: it is `stack.json` — NOT `workflow-config` (collides with the native CC
  `.claude/workflows/` feature, NOTE-021 A6) and NOT a bare `config.json` (too generic). It binds the
  **stack**.
- **Not the language matrix.** The per-language reference data (`helpers/pbt-*.md`) for `coder-tdd` on
  *how* to write tests in each engine is a **separate** thing from `stack.json`, which says *what command
  runs them*. "How to write" vs "what to run" — do not conflate.

---

## HARD RULES

1. **Never start without C1.** PRD + SPEC must be `active` and the SPEC must contain `#### Scenario`
   blocks. No SPEC → no oracle → refuse and route to Specification.
2. **Four separate contexts, always.** `tdd-planner` (A) / `coder-tdd` (B) / `tdd-test-validator` (C) /
   `coder` (D) are distinct Task dispatches in isolated contexts. The verifier (C) must never share a
   context with the test author (B) — that would be self-grading and defeats the control.
3. **Freeze only at validator PASS.** `spec_hash` stays empty until `tdd-test-validator` returns PASS.
   Freezing earlier (e.g. right after RED) freezes uncertified tests.
4. **The orchestrator writes state; the hook reads it.** Never let a phase agent write the state file or
   weaken the gate. The orchestrator coordinates and never writes the work product itself.
5. **GREEN never edits tests.** If a frozen test is wrong, the coder STOPS and emits
   `TEST_BUG: {file}:{line} — {desc}`. Silently editing a frozen test is the exact failure this
   sub-cycle exists to block; the gate denies it regardless.
6. **EVIDENCE-out carries the C4 verdict.** The C6 EVIDENCE must embed the `tdd-test-validator` PASS
   verdict + identity. Do not unblock the next stage on EVIDENCE existence alone (ADR-010 C6).
7. **Never activate from here.** Activation is the orchestrator-via-sentinel → runtime-gate pattern
   (ADR-006); `/tdd` emits the sentinel and hands off into the forgeplan Audit stage.

---

## Output (orchestrator handoff)

When the sub-cycle completes, return a short structured handoff:

```
TDD sub-cycle complete for SPEC-NNN (branch <slug>)
  plan:      <plan_artifact>
  RED:       <N> tests, valid-RED confirmed (assertion failure, not collection error)
  validator: PASS — EVID-NNN (covers all <M> scenarios; identity claude-code/<ver>/tdd-test-validator-task-<id>)
  freeze:    spec_hash <first12>… stamped at validator PASS
  GREEN:     <K> source files; tests pass; lint clean; TEST_BUG count = 0
  EVIDENCE:  EVID-NNN (carries C4 PASS verdict) → forgeplan Audit
  next:      Audit stage (code-reviewer / guardian for the CODE) → activate via sentinel (ADR-006)
```

If the cycle stops early (C1 fail, validator BLOCKER, oracle drift, or a `TEST_BUG` that needs human
adjudication of the SPEC), report the phase it stopped in and the exact blocker.

---

## Common failures (and how to avoid them)

| Failure | Avoidance |
|---------|-----------|
| Starting with a `draft` SPEC or no `#### Scenario`s | HARD RULE 1 — refuse; route to Specification first |
| Validator runs in the same context as `coder-tdd` | HARD RULE 2 — fresh isolated Task dispatch for C; generator≠verifier |
| Freezing the oracle right after RED | HARD RULE 3 — freeze only at validator PASS; uncertified tests are not an oracle |
| GREEN actor "fixes" a wrong test | HARD RULE 5 — STOP + `TEST_BUG:`; the gate denies the write anyway |
| Treating a compile/collection error as a valid RED | Valid RED = assertion failure with ≥1 assertion executed (NOTE-021 B6) |
| Editing the SPEC mid-GREEN | Gate BLOCKS on hash drift (FR-6); re-run the validator to re-certify |
| Hand-authoring `stack.json` | It is a derived cache from the stack-ADR; regenerate, don't edit by hand |
| Unblocking Audit on EVIDENCE existence alone | HARD RULE 6 — the EVIDENCE must embed the C4 PASS verdict + identity |
| Re-running a QA slab on the code inside `/tdd` | Out of scope — that is the forgeplan Audit stage's sub-cycle |

---

## Related

- **RFC-012** (FR-1..FR-7) — the enforced-TDD pipeline this skill drives.
- **ADR-010** — the AD/AID-PDLC sub-cycle contract (C1-C7) TDD instantiates.
- **DESIGN.md** D0a (the flow) / D2 (gate mechanism) / D3 (phase model) / D5 (stack.json) / D7
  (tdd-test-validator) / D8 (state file) / D9 (tool posture).
- **ADR-009 / RFC-011 / PROB-002** — generator≠verifier + ground-truth verification foundation.
- **ADR-006** — activation sentinel → orchestrator-activates → runtime-gate pattern (C6 inherits it).
- Built assets in this plugin: `hooks/tdd-gate.sh`, `hooks/hooks.json`, `scripts/tdd-lib.sh`; agents
  `tdd-orchestrator` / `tdd-planner` / `coder-tdd` / `tdd-test-validator` (+ reuse `agents-core:coder`
  for GREEN).
