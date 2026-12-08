# agents-tdd

Enforced test-driven development: a master orchestrator plus RED/GREEN/verify phase agents, backed by a fail-closed Claude PreToolUse gate. Independent contexts share one explicitly bound checkout so GREEN sees the same tests and frozen SPEC the verifier certified.

This pack is the **first concrete instance of the AD/AID-PDLC sub-cycle contract** (ADR-010) — the reusable shape every forgeplan methodology (BMAD / SPARC / RIPER / DDD / TDD) follows. The TDD build mandate is RFC-012.

For how the TDD sub-cycle sits inside the full pipeline, see the [Process Reference (EN)](../../docs/process-from-idea-to-delivery-EN.md) / [(RU)](../../docs/process-from-idea-to-delivery-RU.md).

## Installation

```bash
/plugin install agents-tdd@ForgePlan-marketplace
```

## The TDD sub-cycle (contract C1–C6)

```
[C1 entry gate]  PRD + SPEC active, SPEC has #### Scenario blocks
      |
      v  tdd-planner ........ scenarios -> test PLAN (what to assert), language-neutral
      v  coder-tdd .......... plan -> failing tests (RED), in the stack's engine
      v  tdd-test-validator . independent verifier: tests correct? cover every scenario?
      |        FAIL -> back to coder-tdd ;  PASS -> FREEZE the oracle
      v  coder (agents-core) . code to pass the FROZEN tests (GREEN); cannot edit tests
      v  lint each change
[C6 exit]  EVIDENCE-out carries the validator PASS verdict -> forgeplan Audit -> Activate
```

Each phase uses a **separate context** (generator ≠ verifier, ADR-009) in the **same managed checkout**. The test author never certifies its own tests. The GREEN coder must not edit tests; the installed hook denies classified test writes.

## Agents (4)

Legend: ⚙ = forgeplan-aware (B2 paradigm — see [AGENT-AUTHORING-GUIDE.md](../fpl-skills/AGENT-AUTHORING-GUIDE.md)).

| Agent | Profile | Description |
|-------|:-------:|-------------|
| `tdd-orchestrator` ⚙ | B-orchestrator | Master — dispatches the four phases via `Task`, enforces a blocking quality-gate between every phase, writes the per-branch state file. Coordinates, never executes. Peer of `smith` / `sparc-orchestrator`. |
| `tdd-planner` ⚙ | A (Creator) | Language-NEUTRAL — reads the frozen `#### Scenario` blocks and produces a test PLAN (cases, what-to-assert, edge cases, RED-first) as a forgeplan artifact. Writes no code, picks no language. |
| `coder-tdd` ⚙ | C-coder (tests) | RED test-writer — turns the plan into failing tests in the stack's engine (read from `stack.json`). Valid RED = compiles AND ≥1 assertion executes AND fails on the assertion (never a compile/collection error). |
| `tdd-test-validator` ⚙ | B-gate | Independent verifier — certifies every scenario is covered, RED is valid, tests are not tautological, assertion strength is adequate, no mock gaps. Binary PASS/CONCERNS/BLOCKER + EVIDENCE. A different context from `coder-tdd`. |

The GREEN phase reuses **`agents-core:coder`** (Profile C-coder) — it is not duplicated here. `agents-core:coder` carries a TDD GREEN-phase discipline section (never edit tests; emit `TEST_BUG:` instead).

Choose the checkout before starting the hook-enabled session. Isolation remains optional: create one worktree for the whole cycle, then launch there. Do not use a new worktree for GREEN or call `EnterWorktree` midway; `CLAUDE_PROJECT_DIR` remains the session's original root. Every phase receives absolute `checkout_root`, `workspace`, `state_file` and local `spec_path`. Coder no longer has automatic worktree isolation. Its claim stays with the authorized outer orchestrator; no tool grants are broadened.

## Enforcement (the gate)

`hooks/tdd-gate.sh` is a fail-closed PreToolUse hook (registered in `hooks/hooks.json` for `Write|Edit|MultiEdit|Bash`). It reads the per-branch phase state and enforces:

| Phase | test files | source files |
|-------|-----------|--------------|
| `tdd-plan` | deny | deny |
| `tdd-red` | allow | deny unless content carries a `STUB:TDD` marker |
| `tdd-green` | **deny** | allow only with a valid frozen hash and readable local SPEC whose normalized hash still matches |

Block mechanism: `permissionDecision: deny` or fail-closed `exit 2`. Missing managed state, malformed binding, checkout/branch mismatch and missing oracle data cannot silently disable the gate. Direct file targets and recognized Bash write patterns are inspected; this is **not arbitrary-shell filesystem isolation**. Other runtimes need a verified equivalent adapter before claiming enforced TDD.

The oracle is a **normalized full-file SHA-256 of the SPEC** (not a scenario-only hash), stamped at validator PASS. GREEN direct writes require that local file to remain readable and unchanged; a remote artifact reference is not a substitute.

## Skill

- **`/tdd`** — the entry point the orchestrator uses to run the C1–C6 flow end to end (precondition check → planner → RED → validate+freeze → GREEN → lint → EVIDENCE-out).

## Configuration

| File | Role |
|------|------|
| `.forgeplan/tdd/stack.json` | Per-project language binding (derived from a stack-ADR): `test_command`, `test_file_glob`, `source_file_glob`, `red_confirm`, `lint_command`. The hook reads this; one `coder-tdd` is parameterized by it rather than N per-language agents. |
| `.forgeplan/tdd/state-<branch>.json` | Per-branch phase state. The orchestrator uses the `tdd-lib.sh` shell helpers; the hook reads it. |
| `.forgeplan/tdd/active.json` | Managed checkout root and state basename, initialized together with state before dispatch. Missing pointed state fails closed. Remove the binding only after `done` and handoff, before changing branches; retain branch state. |

## Usage

Start the hook-enabled session from the chosen checkout, then dispatch the master:

```
Task({ subagent_type: "agents-tdd:tdd-orchestrator",
       prompt: "Drive SPEC-NNN through TDD. checkout_root: <absolute physical root>; workspace: <absolute ForgePlan workspace>; spec_path: <absolute local SPEC>. Keep all phases in this checkout; request the authorized outer orchestrator's GREEN claim after C4." })
```

The master initializes the managed binding/state in one setup invocation and passes their absolute
paths to each phase. See `/tdd` for the full dispatch and failure contract.

Or route through `smith`: a "TDD-first feature" context (routing-map row) dispatches this sequence.

## Versions

See the [plugin manifest](.claude-plugin/plugin.json) for the packaged version and the
[changelog](CHANGELOG.md) for checkout and recovery changes.

## License

MIT
