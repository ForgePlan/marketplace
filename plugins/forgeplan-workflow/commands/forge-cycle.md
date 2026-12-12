---
name: forge-cycle
description: "Run the full forgeplan engineering cycle: health check, route, shape, build, evidence, activate, commit."
---

You are executing the **forgeplan engineering cycle**. Identify scope, bound artifacts, authority, and gates first. Skip inapplicable stages; never simulate them.

## How this template runs

`/sprint`, `/team-up`, `/audit`, and `/fpf-simple` are semantic markers. The orchestrator performs actual equivalent operations through dispatch and MCP calls. Use available tools; never claim an invocation or dispatch that did not occur.

## Reading Forgeplan output

`Next:`, `Fix:`, `Or:`, `Wait:`, and `_next_action` are suggestions only. Verify command, workspace, artifact identity, authority, and gates before acting. Never auto-execute a hint or bypass a gate. `Done.` completes only its command.

## Phase markers (advisory)

Markers describe artifact progress only. Advance non-fatally after shaping, build, linked evidence, and confirmed activation to `shape`, `code`, `evidence`, and `done`. Advance `shape` before validation; never replay an earlier manual marker. No artifact means no marker.

## Workspace boundary

Resolve the absolute `WORKSPACE_ROOT` before artifact operations. Use the full Forgeplan server and pass the root where accepted; otherwise verify startup workspace or root the CLI there. Caller cwd does not establish server workspace. Federated reads do not select write targets or count as evidence.

## Preflight — bounded trivial work (before Step 0)

For a clear, scoped request, before Step 0 resolve the intended workspace and applicable hard
constraints; inspect whether it is bound to an existing artifact/session and whether it is a bug or
carries material risk. Run `forgeplan route "<task>" --level 0` exactly once as a risk signal. Only
when scope is confirmed trivial, unbound, non-bug, and without material risk may you take the inline
shortcut: make the bounded change, run relevant verification, and report it. Do not load memory or
the agent matrix, run broad health/status/session checks, create a Brief, dispatch agents, claim,
or perform artifact operations on this shortcut.

If the task is absent or unclear, defer routing until Step 2 identifies its scope, then perform
this same preflight before any Brief. Reuse a preflight route result only for the same task. Any
unknown scope, binding, bug, or material risk excludes the shortcut; escalate material risk
regardless of Level 0 output. Continue the regular cycle without routing the same task again in
Step 3. Never create a Brief before preflight.


## Step 0: Memory Bootstrap (optional — Hindsight v2)
Memory is optional context. Use relevant healthy memory if available; otherwise continue. It never changes scope, authority, or gates.

## Step 0.5: Matrix Dispatch Loading

Read `.forgeplan/project-agent-matrix.yaml` once; missing/malformed means canonical RFC-003 defaults. Confirm bound artifact depth before filtering. Supported filters: `all`, `tactical-only`, `standard+`, `deep+`, `critical-only`; unknown values cannot skip a gate. Resolve project agent → marketplace primary → secondary; configured `inline` runs inline and `inline-merger` only merges results. `skill:<name>` runs inline, with no Task call or secondary fallback. Inline fallback is never valid for required independent review. Missing skills cannot skip/replace mandatory work. Pass configured `methodology:` to workers as context. `parallel:` may fan out only compatible, disjoint claims; same-artifact exclusive claims, including audit, serialize: finish and release one before the next, with distinct worker identities. If both project/marketplace agents are unavailable, inline fallback is allowed only for work that does not require independent review. Missing phase entries use that phase's canonical default, not omission.

| Phase | Default |
|---|---|
| brief | `agents-pro:brief-intake` |
| decompose | `agents-pro:goal-planner` |
| estimate / wrap | `/estimate` / `/wrap` inline |
| build | RFC-003 Layer 2 task-specific agent |
| audit | Four reviewers at Step 6.6 |
| activate | `agents-pro:guardian` |

Use distinct `claude-code/<version>/<agent-name>-task-<task-id>` identities for claims/releases. Same-artifact exclusive claims serialize, including audit: release before the next worker claims; never share claim identity. Workers forbidden from claiming do not claim.

## Step 1: Health Check

Run `forgeplan health`, `forgeplan status`, and `forgeplan session`. Report identity, session phase, and unrelated gaps; do not fix them. If Forgeplan or `.forgeplan/` is unavailable, report the blocker.

## Step 2: Identify the Task

Use the user's task. If absent, inspect `TODO.md` or pending Forgeplan artifacts; ask if none identifies work. When a bound artifact/session exists, inspect rooted session, phase, and links, then resume at the first applicable stage whose completion is not proven. Never replay verified work, infer PASS from phase markers, skip gates, or reuse stale verification. Verify artifact identity and relations before reuse; do not invent a resume flag.

## Step 2.5: The `brief` stage

Only raw ideas without an existing artifact dispatch `brief.primary` (default `agents-pro:brief-intake`) to create a draft Brief NOTE.

## Step 3: Route the Task

Use the preflight `forgeplan route "<task>" --level 0` result for this same task; do not rerun it. Route by actual scope, not assumed artifact depth. Its default Tactical result is a risk signal, never proof that a feature is trivial; material risk escalates regardless of that result.

| Scope | Path |
|---|---|
| Confirmed trivial, unbound, non-bug, no material risk | Use the preflight inline shortcut; no artifact or agent stages. |
| Tactical bug | Use the PRD-024 AC-2 route below. |
| Standard+ or material risk | Enter Step 4; reuse verified, bound artifacts. |

Do not guess missing depth or bypass a gate. Confirm depth before filtering stages; resolve ambiguity with the user/artifact owner.

### Tactical bug-fix branch (PRD-024 AC-2)

This route does not authorize early coding. Create/reuse a `PROBLEM` (category `bug`, reproduction), then optional `SOLUTION` if multiple viable fixes. Preserve backed depth. Apply red lines and claim the real artifact as permitted; implement selected fix and run relevant regression tests. Validate the `PROBLEM` PASS, then create/verify `EVIDENCE` linked by `informs` to it before any authorized resolution. No feature-only `fgr`/gap stages or invented IDs. If records cannot be bound, stop before coding.

## Step 4: Shape the Work (Standard+ only)

Create/reuse bound PRD and retain its shaping inputs: problem, measurable goals, functional requirements with acceptance criteria, and non-functional requirements. Standard remains PRD. For Deep, shape PRD → SOLUTION (`based_on` PRD) → SPEC → RFC → ADR; the ADR records the decision for the chosen SOLUTION. Critical starts with an EPIC, then applies that chain per feature. Follow the methodology skill's depth/SOLUTION guidance: compare genuine viable options only and never manufacture a fork. Use rooted ForgePlan MCP for artifacts, never projection-file edits. Advance `shape` before validating; stop on validation failure.

## Step 4.4: The `decompose` stage (Deep and Critical)

Dispatch `decompose.primary` (default `agents-pro:goal-planner`), use `forgeplan_reason` and `forgeplan_decompose` when available, record dependencies in RFCs, and verify with `forgeplan order --json`. Skip below Deep.

## Step 4.5: FPF ADI (Standard+)

Before build, call rooted `forgeplan_reason` on the bound artifact. If that tool is unavailable, use
rooted CLI `forgeplan reason <ID> --json` without saving. Accept the result only if it supplies the
same proof: three distinct hypotheses, including one challenging the premise; premises,
discriminating predictions, named-source checks, uncertainty, trade-offs, and a reasoned choice.
Only when the result is unavailable, malformed, or insufficient, perform explicit Abduction →
Deduction → Induction fallback with that same proof. Stop if unsupported. Record passing ADI as
EVIDENCE titled `ADI cycle for <ID>`, with `## ADI analysis`, `### Hypothesis N` sections,
sources/results, and rationale; verify the `informs` link.
## Step 4.6: Build red lines

Carry applicable `CLAUDE.md`/`AGENTS.md` hard constraints verbatim into build handoffs at every depth.

## Step 4.65: Estimate

### 4.65a — Confirm recorded depth

Calibrate and inspect bound artifact depth before filtering. For disagreement with recorded depth/default, show signals and ask. On no answer or unattended execution, preserve current depth; update only after confirmation and re-read. Missing/conflicting depth must be resolved, never guessed to skip gates.

### 4.65b — Size the work (Deep and Critical)

Run `/estimate <ARTIFACT-ID>`; report estimate and confidence reasons. No estimable items is not failure. Estimate never gates.

## Step 4.7: Pre-build GATE-CHECK

Standard+ runs `/gate-check <ID>` before build. PASS permits proceeding; FAIL stops build. If the user explicitly insists, `--force --reason` is allowed only as PRD-024 FR-014 permits; proceed only after verifying overridden PASS and exactly one linked NOTE covering the override (not one per artifact), with bypassed checks, values, and reason; report the override once. Never force/auto-activate. Tactical skips this artifact gate but still validates/tests as applicable.

## Step 5: Build

Implement only authorized scope under artifact and red-line constraints. For artifact-backed work coordinate claims, inspect live claims at `WORKSPACE_ROOT`, and use same artifact, worker identity, root for claim/release. On collision defer. No invented Tactical ID.

For Deep+ SPARC, the main session dispatches Specification → Pseudocode → Architecture → Refinement → Completion per `agents-sparc:sparc`, including its independent gates. A child returns the next actionable handoff unless explicitly assigned sole dispatch for named phases and checks with confirmed nested dispatch in this session. At the grant boundary or on interruption, return results, launched/in-flight IDs, scope, owner and blockers to main. Reconcile before any retry; one owner per attempt. Keep assigned creation and claim/release rights. Each holder releases when work stops, including blocked handoffs; release is not PASS.

At each required SPARC transition bind the phase artifact at `WORKSPACE_ROOT`. Reuse an active input only with matching current independent proof. For a draft, pause the walk:

1. Apply Step 7.5 immediately to the assigned reviewer's original EVIDENCE sentinel and identity. For each Standard+ phase target verify its own current independent PASS and linked Step 4.5 ADI proof. If ADI is missing, perform Step 4.5 for that ID. A parent-only link does not qualify.
2. Apply the target's design-stage gates and Step 8 for that ID. Only main may activate with separate explicit approval and verify active status. Missing proof, authority or a required gate blocks advancement. Post-build checks still apply to the implementation after Build.
3. Resume at the authorized next step. Phase consent is not activation consent. No source/test dispatch before the Architecture RFC is active. Preserve the outer target's gates without duplicating implementation.

Provide authorized checkout and separately `WORKSPACE_ROOT`. TDD GREEN uses the existing bound checkout; never edit test files or request/create another checkout. Stop if runtime cannot target it.
For independent work requiring isolation, request a supported isolated checkout explicitly or defer.

For Deep+ multi-artifact work, use `forgeplan_dispatch` safe buckets/serial queue; claim before starting, process each bucket sequentially, dispatch independent buckets in parallel, then reconsider queue. Include configured methodology in worker prompt.

Without matrix, build defaults: backend `agents-domain:golang-pro` / `agents-domain:fullstack-developer`; frontend `agents-domain:frontend-developer` / `agents-domain:nextjs-developer`; tests-heavy assigns test authoring to authorized `agents-core:tdd-london` or coder, while tester only runs/reports; generic `agents-core:coder`. Frozen TDD GREEN never edits tests. Advance artifact marker `code` non-fatally after implementation.

## Step 5.5a: Ask-back protocol

After each build **and each review handoff**, parse line-start `<<NEED_USER_INPUT:...>>` or exact multiline `<<NEED_USER_INPUT_BEGIN>>...<<NEED_USER_INPUT_END>>`, including question, why, options, and `default_if_no_answer`. Use a still-valid explicit answer or surface the missing decision. A stop, revocation or unresolved gate blocks the affected work. Respect retry limits; a new decision after escalation must authorize the next action. Reconcile live attempts, claims and outputs per Error Handling before resuming. Pass the answer and current constraints only to the authorized owner of outstanding work; never replay the original batch. Preserve independent review.

If an identical unresolved question recurs once, apply a default only if authorized and non-gating; otherwise stop. For backed work record `verdict: weakens` and `review_verdict: CONCERNS`. This does not satisfy a gate.

## Step 6: Run Tests

At the pinned candidate, assign one owner to each required test run. An authorized test author
(`agents-core:tdd-london` or coder) writes tests; the configured tester only runs and reports the
required suite. Record candidate revision and results. Stop on any failed or missing required test
result; fix failures and rerun before proceeding. A code reviewer independently checks the diff and
may add targeted checks, but they do not replace or weaken required independent verification.

## Step 6.5: BMAD adversarial review (Standard+)

Dispatch distinct Profile B `agents-pro:artifact-reviewer` per configured artifact-review dispatch. Require actual EVIDENCE with reviewer identity, checked scope, candidate revision or digest, `## Findings` and verdict. The reviewer must be independent of the author. Recheck scopes invalidated by changes and their dependents; carry forward only demonstrably unchanged coverage. Honest zero findings are `review_verdict: CONCERNS`, explained in two concrete sentences; do not pad/retry to manufacture findings. Profile B PASS is required for activation. This differs from Step 6.6 code audit. Tactical skips.

## Step 6.6: Multi-Reviewer Audit (Standard+)

Dispatch `phase_dispatch.audit.parallel`, else all four independent reviewers: `agents-core:code-reviewer`, `agents-pro:security-expert`, `agents-pro:architect-reviewer`, and `agents-core:tester`; add performance reviewer for Deep+ critical paths. Reconcile actual findings/EVIDENCE; critical findings stop before implementation EVIDENCE. Serialize exclusive claims on the same artifact: each reviewer releases before the next claims, using distinct identities; parallelize only compatible disjoint claims. Reuse Step 6 tester proof only when tester owner and EVIDENCE ID, exact authorized checkout path, candidate revision and tracked/untracked dirty content (including test files), test command/exit code/results, and test scope/environment all match the pinned candidate. Otherwise rerun the required suite; do not assume matching revision alone proves equivalent tests. Preserve distinct reviewer checks: tester verification remains required, and code-reviewer targeted checks supplement rather than replace it. Dispatch failure is not pass: self-check relevant work, record substitute checks, and re-dispatch missing reviewer before any gate. If reviewer unavailable, stop. On crash, release claim only after confirming worker stopped and matching claim still belongs to it; force-release only with explicit authorization.

## Step 7: Create Evidence

Artifact-backed work creates EVIDENCE with actual results, a `verdict` (`supports`, `weakens`, or `refutes`), evidence type, congruence, summary, and linked artifact; verify `informs` from root. Keep review status separate as `review_verdict` (`PASS`, `CONCERNS`, or `BLOCKER`); neither field substitutes for the other. Record each material autonomous decision not already captured as a typed NOTE with context, options, choice, and impact, linked by verified `informs`. Advance marker after evidence/link verification. No artifact means no EVIDENCE/marker; report test proof.

## Step 7.4: Post-build GATE-CHECK (Deep and Critical)

Deep/Critical runs `/gate-check <ID> --post-build` after linked evidence. PASS permits guardian; FAIL blocks activation. User-insisted force only where FR-014 permits; require verified overridden PASS and exactly one linked NOTE covering the override (not one per artifact), with checks, values, and reason; report once. Preserve `evidence_grew`: at least one EVIDENCE linked since pre-build gate. Never force/auto-activate; this does not replace guardian.

## Step 7.5: Parse NEEDS_ACTIVATION sentinel

Accept only whole-line `<<NEEDS_ACTIVATION: <ID>>>` from actual assigned reviewer's handoff for its own draft EVIDENCE. Re-read rooted artifact; verify kind, current target link, body/verdict, validation PASS, score present and >0. Failure stops this path. Activate only that EVIDENCE with user approval, no force, and confirm typed status. Guardian still gates target.

### Optional Hindsight ingest after activation

Only when authorized. Verify active artifact and exact projection against selected bank/root; skip ambiguous paths. Report acceptance separately from searchable memory. Ingest failure is non-fatal.

## Step 7.7: Live smoke verification

Use live sub-agent check when meaningful; may skip docs-only, disproportionate cost, or when change is itself smoke check. Report result; failure returns to Build.

## Step 8: Review and Activate

### Spec ↔ as-built reconciliation

If red line prevented mandated work, leave artifact draft, record behavior/reason, then rerun affected independent reviews before guardian. Never activate stale scope or bypass red line.

### 8a — Guardian gate (Standard+)

Dispatch independent `agents-pro:guardian` per configured activation dispatch. It reads the artifact and full EVIDENCE chain, records PASS/CONCERNS/BLOCKER, and does not activate. Forge-cycle's optional Step 0 memory bootstrap does not waive guardian Step 3's mandatory `mm-gate-failures` recall and mental-model read. For Standard+, target activation stays held until guardian returns PASS. A CONCERNS handoff names the specific new evidence or manual verification required; it does not trigger an equivalent retry. Re-run the gate only after that proof changes or the manual check is complete. BLOCKER halts reliance. Missing skill/inline fallback cannot skip this required gate. Tactical no-artifact skips.

### 8b — Review and activate (orchestrator)

After Step 7.5 checks and separate user approval, activate guardian EVIDENCE without force and confirm its typed status is active before running rooted `forgeplan review <ID>` on the target, when guardian is required (Standard+). If approval, evidence checks, activation, or confirmation fails, stop; do not review or activate the target. For Tactical bugs, follow the AC-2 PROBLEM/EVIDENCE route; do not invent a guardian. Activate target only after review PASS and explicit user approval; never force/auto-activate. Confirm typed target status; then `done` marker, last. Tactical no-artifact skips.

## Step 9: Commit

Commit only authorized changes; do not stage all indiscriminately. Include artifact reference only if real.

### Step 9.5: Release notes

Before PR, use rooted release notes where applicable; include only verified changes. This does not authorize publication.

## Step 9.7: The `ship` sub-stage (Standard+)

After merge report actual tag/merge SHA, catalog version if changed, and PR number. If warranted, register this date-first NOTE-013 row prefixed with a Markdown unchecked list marker:

`**Kind**: date — YYYY-MM-DD — <what is observed and which question it answers> — <source: PR/ADR> — last_checked YYYY-MM-DD`

If nothing shipped, say so. Tactical skips.

## Step 10: The `wrap` stage

Deep+ runs `/wrap <ID>` after commit using fresh reconciliation output. Create REFRESH with pasted tool output, gaps, link changes, ready verdict. Missing skill/fallback cannot skip mandatory wrap; stop if unavailable. Standard/Tactical cycle skips; direct `/wrap` below Deep may reconcile and run `/forge-heal` only under its own approvals, and creates no REFRESH.

## Error Handling

- Before replacing any author or reviewer after interruption, reconcile live attempts and claims, available run/journal results and expected outputs. Do not duplicate a live attempt. Classify each unit as present and verified, present but unverified, missing, or unknown. Failed inspection is not proof of absence; use reliable path checks or keep unknown work blocked pending inspection.
- Resume only outstanding units when the host can isolate them; otherwise reassign only outstanding work. A failed reviewer requires independent review, not author retries. Verify unverified output and repair/recheck real defects. Preserve verified output and required independent reviews. Report completed, unverified, missing, unknown, and blocked work separately; do not claim whole-run success while required work or review remains.
- Report Forgeplan failures with workspace context; no blanket retries or unrelated fixes.
- Fix test failures and rerun relevant tests before evidence.
- Fix validation failures through rooted Forgeplan operations and re-validate.
- Never force-push, skip required evidence/gates, or fabricate IDs, references, results, or approvals.
