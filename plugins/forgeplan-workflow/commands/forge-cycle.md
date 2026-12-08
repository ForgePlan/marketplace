---
name: forge-cycle
description: "Run the full forgeplan engineering cycle: health check, route, shape, build, evidence, activate, commit."
---

You are executing the **forgeplan engineering cycle** — a structured workflow that takes a task from idea to committed code with full traceability.

Follow these steps in order. Do NOT skip steps. If a step fails, stop and report the issue.

---

## How this template actually runs (read this first)

This template uses `/sprint`, `/team-up`, `/audit`, `/fpf-simple` as semantic markers — **they are NOT auto-invoked inline by this template**. The orchestrator (main Claude / CLI session) reads each phase and performs the **equivalent operation manually**:

| Template reads | Orchestrator does |
|---|---|
| `/sprint <task>` (Phase 2 — wave plan) | Drafts wave-based plan as structured TaskList + dispatches sub-agents per wave |
| `/team-up <task>` (Phase 3 — build) | Dispatches multiple coder/specialist sub-agents in parallel via Task() |
| `/audit <task>` (Phase 4 — review) | Dispatches code-reviewer / security-expert / architect-reviewer / tester sub-agents in parallel |
| `/fpf-simple <task>` (Phase 1c — FPF decision) | Generates 3 hypotheses → deduces consequences → applies WLNK + reversibility → chooses (no separate skill invocation) |

When you see those tokens anywhere in this template, treat them as "**execute the equivalent sub-agent dispatch + MCP calls**" — orchestrator does the equivalent inline. If you DO want to literally invoke them as skills (when supported by your CLI), check `~/.claude/plugins/marketplaces/` for whether each is installed and use the Skill tool — but the **canonical execution path is direct orchestrator action**.

This template can be invoked by Claude Code, Gemini CLI, Codex CLI, or any other AI tool — the semantics travel via this contract, not via tool-specific slash-command resolution. Each CLI reads this file and performs its own equivalent dispatch; no CLI auto-chains slash commands from within a loaded template.

---

## Reading Forgeplan Output (v0.25.0+)

After **every** `forgeplan` command in this cycle, read the contract marker:

- `Next: <command>` → run it as the next step
- `Fix: <command>` → run it to recover from error
- `Or: <command>` → use only if primary `Next:` blocks
- `Wait: <condition>` → retry after condition
- `Done.` → step complete, move on

JSON consumers read `_next_action` field. List/tree `--json` puts hint on stderr (bare array on stdout for jq compat).

Full reference: [`forgeplan-methodology` skill section 06](../skills/forgeplan-methodology/sections/06-output-hints/agent-protocol.md).

**Don't paraphrase or substitute placeholders** — execute the command exactly.

---

## Phase markers (advisory layer)

Every artifact carries a lifecycle **phase** (`shape → validate → adi → code → test → audit → evidence → done`) alongside its `status`. The phase is advisory — nothing blocks on it — but `/forge-cleanup`, `/forge-heal` and `/forge-insight` read it, and an artifact sitting at `status=active` with an early-cycle phase is reported there as a `phase_mismatch` finding. Until this cycle started moving the marker itself, those repair skills were fixing drift the main pipeline produced.

Advance the marker at four points:

| After | Advance to | Marks |
|---|---|---|
| Step 4 — Shape the Work | `shape` | artifact body written |
| Step 5 — Build | `code` | implementation landed |
| Step 7 — Create Evidence | `evidence` | EVID created and linked |
| Step 8 — Review and Activate | `done` | cycle closed on this artifact |

**Every advance is non-fatal.** Wrap it in `try`/`except` (MCP) or append `|| true` (shell). A marker that fails to move — server unreachable, tool absent from this binary, no state file behind the id — is one logged line, not a stopped cycle. Never abort a step because the phase did not advance.

**No artifact, no marker.** Tactical work that created no PRD has nothing to mark; skip the advance rather than inventing an id.

### Ordering hazard — do not "fix" this ordering back (forgeplan#330)

`forgeplan_validate` writes the phase marker itself, and on an already-activated artifact it drags `done` back to `validate` ([forgeplan#330](https://github.com/ForgePlan/forgeplan/issues/330)). Two placements below look wrong and are deliberate:

1. **Step 4 advances to `shape` BEFORE `forgeplan validate`, not after.** Validate then carries the marker forward on its own (`shape → validate`). Advancing after validate would write the marker backwards and leave a regression in the phase history.
2. **The `done` advance in Step 8 is the last phase-touching call of the cycle.** Do not run `forgeplan validate` on the artifact after activation — #330 resets it to `validate` and hands `/forge-heal` exactly the `phase_mismatch` finding this wiring exists to prevent. If a post-activation re-validate is genuinely unavoidable, re-issue `forgeplan_phase_advance(to="done")` immediately after it.

---

## Workspace boundary

Resolve the intended ForgePlan workspace before the first artifact call, store its absolute path as `WORKSPACE_ROOT`, and carry it into worker handoffs. Use the `full` server and supply `workspace` to each tool that accepts it. Otherwise verify its startup workspace or use the CLI rooted to the confirmed workspace. The caller's cwd is not the server's cwd. An optional federated read can inform design; it does not select the target of writes, count as linked evidence, or alter the project's gates.

## Step 0: Memory Bootstrap (optional — Hindsight v2)

If `mcp__hindsight__memory_status` is available, probe the project memory bank for context:

```python
# Check availability
if has_tool("mcp__hindsight__memory_status"):
    status = mcp__hindsight__memory_status()
    if status.healthy:
        # List mental models with project knowledge
        models = mcp__hindsight__mental_model_list()

        # Read methodology stack if exists
        for model in models:
            if model.id == "mm-pipeline-methodology":
                methodology_ctx = mcp__hindsight__mental_model_get("mm-pipeline-methodology")
                # Use methodology_ctx для dispatch decisions in Step 5

            if model.id == "mm-agent-selection":
                agent_ctx = mcp__hindsight__mental_model_get("mm-agent-selection")
                # Use agent_ctx для specialist selection
```

**Graceful degradation**: if Hindsight not available — proceed без memory context. Pipeline still functional (NFR-014 PRD-025).

Reference: RFC-003 Layer 3 (Hindsight v2 Integration). Per PRD-025 FR-022.

---

## Step 0.5: Matrix Dispatch Loading (PRD-026 Phase 6 — FR-041, FR-047)

Load `.forgeplan/project-agent-matrix.yaml` **once** at start of the cycle. The matrix is the source of truth for per-phase agent dispatch (PRD-026 Journey 3, AC-2). When the matrix is absent or malformed, the orchestrator falls back to canonical RFC-003 Layer 2 defaults — existing behaviour is preserved (FR-048 backward-compat).

### Fallback chain (FR-047) — the contract

For every pipeline phase below (`brief`, `shape`, `decompose`, `design`, `estimate`, `gate`, `build`, `audit`, `evidence`, `activate`, `wrap`), the orchestrator resolves the agent through this 4-tier chain in order:

| Tier | Source | When it fires |
|:---:|---|---|
| 1 | **Project-scoped agent** — `primary:` starts with `.claude/agents/<name>.md` | Project committed an override; dispatch via `Task(subagent_type=...)` pointing at the local file |
| 2 | **Marketplace primary** — `primary:` is a pack ref like `agents-pro:guardian` | No project override; dispatch the marketplace pack agent |
| 3 | **Marketplace secondary** — `secondary:` value from matrix | Primary unavailable / not installed |
| 4 | **Inline orchestrator** — handled directly by `/forge-cycle` | Both primary and secondary unavailable, OR sentinel `inline` / `inline-merger`. Log a warning and proceed |

`skill:<name>` does not enter this chain at all — it is not a dispatch. See the sentinel table below.

The matrix may also set:
- `parallel:` (audit phase only) → spawn the listed agents in a single message with multiple `Task` calls, then merge their EVIDENCE artifacts before `activate`.
- `depth_filter:` ∈ `{all, tactical-only, standard+, deep+, critical-only}` → if the current task's depth doesn't qualify, **skip the phase silently**.
- `methodology:` ∈ `{fpf, sparc, goap, tdd-london, tdd-classical, bdd, wbs, c4, checklist, none}` → informational; passed to the dispatched agent as context.

**Sentinels** (special `primary` values, not agent IDs):
- `inline` — orchestrator handles the stage directly; no agent dispatch.
- `inline-merger` — orchestrator merges parallel reviewer verdicts (used for `audit.primary`).
- `skill:<name>` — orchestrator runs the named skill **in its own context**: no `Task` call, no isolated context, no fallback to `secondary` (a skill is either installed or it is not — see the miss row below). Used by `estimate` → `/estimate` (Step 4.65b) and `wrap` → `/wrap` (Step 10). A skill that goes on to dispatch an agent says so in its own body; the matrix does not model that.
- `none` methodology — no formal methodology applies.

| `primary` prefix | How the orchestrator acts on it | On a miss |
|---|---|---|
| `.claude/agents/…` / `pack:agent` | `Task(subagent_type=…)` | fall through to `secondary`, then inline |
| `skill:<name>` | invoke `/<name>` inline | **say the skill is missing and continue** — never silently skip the stage, and never substitute an agent for it |
| `inline` / `inline-merger` | orchestrator does the work | n/a |

### Load + parse the matrix (read once, dispatch many)

```bash
# Step 0.5 — Matrix dispatch loading.
# Note: project-config.yaml is read FRESH by /autorun (per-operation) and by
# guardian (per-dispatch). Forge-cycle reads project-agent-matrix.yaml ONCE
# for the whole cycle. See "YAML freshness model" in AGENT-AUTHORING-GUIDE.md.
MATRIX_PATH=".forgeplan/project-agent-matrix.yaml"

if [ ! -f "$MATRIX_PATH" ]; then
    echo "info: no $MATRIX_PATH — using canonical RFC-003 Layer 2 defaults"
    MATRIX_AVAILABLE=0
else
    # Validate matrix parses
    if python3 -c "import yaml; yaml.safe_load(open('$MATRIX_PATH'))" 2>/dev/null; then
        MATRIX_AVAILABLE=1
        echo "✓ matrix loaded: $MATRIX_PATH"
        # Optional: surface project_name / domain / language for orchestrator log
        python3 -c "
import yaml
m = yaml.safe_load(open('$MATRIX_PATH'))
print(f\"  project: {m.get('project_name','?')}, domain: {m.get('domain','?')}, lang: {m.get('language','?')}\")
"
    else
        echo "warn: $MATRIX_PATH exists but doesn't parse; falling back to defaults"
        MATRIX_AVAILABLE=0
    fi
fi
```

Hold the parsed YAML in memory for the rest of the cycle — **do not re-read per phase**.

### Per-phase dispatch resolver

```python
# Resolve dispatch for a phase (called once per phase by the orchestrator)
def resolve_phase_dispatch(matrix, phase, current_depth):
    """Returns (primary_agent, secondary_agent, parallel_list, methodology, skip).

    skip=True means depth_filter excludes this phase.
    """
    if not matrix:
        return None, None, None, None, False  # fall back to RFC-003 defaults
    phase_cfg = matrix.get("phase_dispatch", {}).get(phase, {})
    if not phase_cfg:
        return None, None, None, None, False
    # Depth filter
    depth_filter = phase_cfg.get("depth_filter", "all")
    if not _depth_qualifies(current_depth, depth_filter):
        return None, None, None, None, True  # skip
    return (
        phase_cfg.get("primary"),
        phase_cfg.get("secondary"),
        phase_cfg.get("parallel"),
        phase_cfg.get("methodology", "none"),
        False,
    )

def dispatch_kind(primary):
    """How to act on a resolved `primary`. Called before any Task call."""
    if primary is None:
        return "default"           # no matrix entry — RFC-003 Layer 2 default
    if primary.startswith("skill:"):
        return "skill"             # run /<name> inline; no Task, no secondary fallback
    if primary in ("inline", "inline-merger"):
        return "inline"
    return "agent"                 # .claude/agents/... or pack:agent

def _depth_qualifies(depth, filter_):
    order = {"tactical": 1, "standard": 2, "deep": 3, "critical": 4}
    cur = order.get(depth.lower(), 0)
    if filter_ == "all":
        return True
    if filter_ == "tactical-only":
        return cur == 1
    if filter_ == "standard+":
        return cur >= 2
    if filter_ == "deep+":
        return cur >= 3
    if filter_ == "critical-only":
        return cur == 4
    return True  # unknown filter — be permissive
```

### Identity tag preservation

Matrix dispatch **does not change identity semantics**. Every spawned agent — whether project-scoped, marketplace primary, marketplace secondary, or inline — still claims/releases with the canonical identity tag:

```
claude-code/<version>/<agent-name>-task-<task-id>
```

Examples: `claude-code/2.1/guardian-task-phase8-audit-001`, `claude-code/2.1/coder-task-phase7-build-003`. Per PRD-025 FR-019.

### Audit phase — parallel fan-out + EVIDENCE merge

When `phase_dispatch.audit.parallel` is set, spawn **all listed agents in a single message** (multiple `Task` tool uses concurrently). Each reviewer writes its own EVIDENCE artifact via `forgeplan_new(kind="evidence")`. After all fan-out subagents finish, the orchestrator (sentinel `inline-merger`) consolidates verdicts and links the merged set to the parent PRD/RFC before handing off to `activate`. See Step 6.5 below for the canonical 4-reviewer fan-out shape; `parallel:` overrides that default list when set.

Reference: PRD-026 FR-041 (matrix as dispatch source), FR-047 (fallback chain), FR-048 (backward-compat); EVID-047 (Pipeline integration confirmed).

---

## Step 1: Health Check

Run `forgeplan health` to check the project state.
- If blind spots are reported, fix them before proceeding (missing README, no tests, stale artifacts, etc.).
- If forgeplan is not installed or `.forgeplan/` does not exist, tell the user and stop.

Alongside it, read the two one-glance tools that existed all along and were invoked by nothing on
the pipeline path (marketplace#263):

```bash
forgeplan status      # workspace identity: project, artifact total, created — cheap sanity anchor
forgeplan session     # methodology session phase (idle/routing/shaping/coding/evidence/pr)
```

If `session` reports a phase that contradicts what this cycle is about to do (e.g. `coding` while
you are about to shape), say so before proceeding — a stale session phase is usually a previous run
that died mid-cycle, and `/autorun --list-sessions` will know more. Neither tool gates; both are
one line of context each in the final report.

## Step 2: Identify the Task

Determine what to work on:
- If the user provided a task description, use that.
- Otherwise, check `TODO.md` or `forgeplan list --status pending` for the next item.
- If nothing is found, ask the user what they want to build.

## Step 2.5: The `brief` stage — raw idea becomes a Brief NOTE

**Runs only when the task arrived as a raw idea** — a sentence, a pasted message, a "can we..." —
with no existing artifact behind it. A task that already points at an artifact (or at code with an
artifact) skips this step; a Brief for something already shaped is paperwork.

Dispatch per `phase_dispatch.brief.primary` (default `agents-pro:brief-intake`, `depth_filter: all`):

```python
Task(subagent_type="agents-pro:brief-intake",
     prompt=f"Intake this raw idea into a structured Brief NOTE via forgeplan MCP: {raw_idea}. "
            f"Surface hidden assumptions (forgeplan_reason) before finalising. Leave it in draft.")
```

The Brief NOTE is the input Step 4 shapes into a PRD. Until marketplace#233's verification sweep,
this stage was the only Profile A stage filtered `all` in the matrix — and the one stage no step
ever invoked (EVID-231): the agent existed, the wiring did not.

## Step 3: Route the Task

Run `forgeplan route "<task description>"` to determine the appropriate depth level.
- **Tactical**: Small fix, no artifact needed. Skip to Step 5 (Build).
- **Standard**: Needs a PRD. Continue to Step 5.
- **Deep**: Needs PRD + RFC. Continue to Step 5, also create RFC.
- **Critical**: Needs PRD + RFC + ADR. Continue to Step 5, create all artifacts.

## Step 4: Shape the Work (Standard+ only)

Create the PRD:
```bash
forgeplan new prd "<task title>"
```

Open the created PRD file and fill in these sections:
- **Problem Statement**: What problem does this solve?
- **Goals**: 2-3 measurable goals.
- **Functional Requirements**: Specific requirements with acceptance criteria.
- **Non-Functional Requirements**: Performance, security, maintainability constraints.

Advance the phase marker to `shape` — **before** the validate call below, per the ordering hazard above (forgeplan#330). Non-fatal:

```python
try:
    mcp__forgeplan__forgeplan_phase_advance(
        id=PRD_ID, to="shape",
        reason="/forge-cycle Step 4 — artifact body filled"
    )
except Exception as e:
    print(f"phase marker not advanced to shape (non-fatal): {e}")
```

Shell fallback:
```bash
forgeplan phase-advance PRD-XXX --to shape --reason "Step 4 — artifact body filled" || true
```

Validate the PRD:
```bash
forgeplan validate PRD-XXX
```

If depth is Deep+, also create RFC with `forgeplan new rfc "<title>"` and fill architectural decisions.
If depth is Critical, also create ADR with `forgeplan new adr "<title>"` for the key decision record.

Run the same `shape` advance for every artifact this step created — the RFC at Deep+, the ADR at Critical. Each artifact carries its own marker.

## Step 4.4: The `decompose` stage — PRD breaks into sibling RFCs (Deep and Critical)

At Deep+ the single hand-created RFC from Step 4 is usually not enough — the work wants a set of
sibling RFCs with an order. Dispatch per `phase_dispatch.decompose.primary` (default
`agents-pro:goal-planner`, `depth_filter: deep+`):

```python
Task(subagent_type="agents-pro:goal-planner",
     prompt=f"Decompose {PRD_ID} into a coherent set of sibling RFC tasks. "
            f"Run forgeplan_reason first, then forgeplan_decompose as the primary path; "
            f"create the RFCs in draft via MCP, linked to the parent. "
            f"State the execution ORDER and why — which RFCs block which.")
```

Two things this step exists to keep honest:

- **`forgeplan_decompose` gets called on the pipeline path.** Before this step it was named in
  agent bodies and cookbooks and invoked by nothing the cycle runs (EVID-231).
- **The order is stated, not implied.** goal-planner's DAG used to evaporate — RFCs landed, their
  ordering lived only in the dispatch transcript. Have the agent record the order in each RFC body
  (a "Blocked by: RFC-NNN" line), and check it later with `forgeplan order --json` — the
  topological-order tool nothing was invoking.

At Standard and below this step is skipped silently per the depth filter — and there is nothing to
decompose: Step 4 creates an RFC only at Deep+, so a Standard task carries just the PRD.

## Step 4.5: FPF ADI mandatory dispatch (Standard+ depth — Sprint Z7 PRD-059)

Per S10 FPF design discipline (EPIC-001 4-layer pipeline). MSR 2026 measures **+25–41% complexity gap** in AI-assisted projects without structured design hypothesis cycles — this step forces ≥3 competing hypotheses before any Standard+ artifact can proceed to Build.

> **Depth filter**: skip this step entirely for `tactical` depth tasks (no artifact created). For `standard`, `deep`, `critical` → MANDATORY before Step 5.

### Procedure

```python
# Step 4.5 — FPF ADI mandatory dispatch (Standard+ only)
depth = forgeplan_get(ARTIFACT_ID).get("depth", "tactical")

if depth in ("standard", "deep", "critical"):
    # 1. Dispatch forgeplan_reason (MCP primitive) — wraps FPF ADI cycle
    #    Returns: hypotheses list + deductive predictions + inductive evidence check + recommendation
    adi_result = mcp__forgeplan__forgeplan_reason(id=ARTIFACT_ID)

    # 2. Parse output — count distinct hypothesis sections
    #    Hypotheses are delimited by "### Hypothesis", "### H1/H2/H3", or "**Hypothesis N**" patterns
    import re
    hypothesis_count = len(re.findall(
        r'(?:^###\s+Hypothesis\s*\d*|^###\s+H\d+\b|^\*\*Hypothesis\s+\d+)',
        adi_result.get("body", ""),
        re.MULTILINE | re.IGNORECASE
    ))

    # 3. FPF Abduction minimum threshold = 3
    #    Rationale: 2 hypotheses always collapse to false dichotomy.
    #    The 3rd hypothesis is structurally the most interesting
    #    (often: «do nothing», «in-process alternative», «scope reduction»).
    if hypothesis_count < 3:
        # Re-dispatch with explicit ADI nudge
        adi_result = mcp__forgeplan__forgeplan_reason(
            id=ARTIFACT_ID,
            prompt=(
                "Generate at least 3 distinct hypotheses with deductive predictions. "
                "Hypothesis 1 = primary design direction. "
                "Hypothesis 2 = strongest alternative. "
                "Hypothesis 3 = 'do nothing / in-process alternative' or scope reduction. "
                "Each hypothesis MUST have: abductive premise, deductive prediction, "
                "inductive evidence check (F+G+R)."
            )
        )
        # Re-count after nudge; if still <3 — surface as CONCERNS and continue
        hypothesis_count = len(re.findall(
            r'(?:^###\s+Hypothesis\s*\d*|^###\s+H\d+\b|^\*\*Hypothesis\s+\d+)',
            adi_result.get("body", ""),
            re.MULTILINE | re.IGNORECASE
        ))
        if hypothesis_count < 3:
            print(f"warn: ADI returned {hypothesis_count} hypothesis sections (< 3 required); "
                  "record as CONCERNS in ADI EVID body and continue")

    # 4. Record ADI output as EVIDENCE artifact
    #    Body MUST document: which 3+ hypotheses were considered, which was chosen, why
    adi_evid = mcp__forgeplan__forgeplan_new(
        kind="evidence",
        parent_id=ARTIFACT_ID,
        title=f"ADI cycle for {ARTIFACT_ID} — {hypothesis_count} hypotheses, chosen H<N>"
    )
    mcp__forgeplan__forgeplan_update(
        id=adi_evid["id"],
        body=format_adi_evid_body(
            artifact_id=ARTIFACT_ID,
            hypotheses=adi_result,  # paste full ADI output
            chosen_hypothesis="H<N>",
            rationale="<why this hypothesis — F+G+R Trust Calculus score; deductive prediction matches goal>"
        )
    )
    # parent_id auto-links via forgeplan#295; manual link as fallback:
    mcp__forgeplan__forgeplan_link(
        source=adi_evid["id"],
        target=ARTIFACT_ID,
        relation="informs"
    )

    ADI_EVID_ID = adi_evid["id"]

    # 5. Gate: Step 5+ proceeds ONLY after ADI EVID exists
    #    guardian (Step 7.5 / activation gate) enforces this at activation time.
    #    See guardian.md Step 5 — «Step 4b/4.5: Standard+ artifact has no ADI EVID → BLOCKER»
    print(f"✓ ADI EVID {ADI_EVID_ID} created — {hypothesis_count} hypotheses documented. Proceeding to Step 5.")

else:
    # tactical depth — skip ADI dispatch
    ADI_EVID_ID = None
    pass
```

**Shell fallback** (when MCP not available):
```bash
# Interactive FPF ADI path — use /fpf-reason skill:
# 1. Invoke /fpf-reason (fpf plugin) with the PRD/RFC body as input
# 2. Document ≥3 hypotheses in the PRD body under a «## FPF ADI» section
# 3. forgeplan new evidence "ADI cycle for PRD-XXX" --parent PRD-XXX
# 4. Fill EVID body with chosen hypothesis + rationale

forgeplan new evidence "ADI cycle for ${ARTIFACT_ID}"
# Fill: ## Hypotheses (≥3), ## Chosen, ## Rationale, ## Deductive Prediction
forgeplan link EVID-NNN ${ARTIFACT_ID} --relation informs
```

**Why 3 hypotheses (not 2)**:
- 2 hypotheses = false dichotomy (A vs B, both framed to favour A)
- 3rd hypothesis structurally breaks the framing: «what if we do nothing?», «what if we scope down?», «what if the problem is wrong?»
- FPF Abduction minimum: you need at least one hypothesis that challenges the premise of the other two

**Why MANDATORY (not optional)**:
- Audit 2026-05-25 (EPIC-001): S10 FPF at ~30% adoption — the weakest layer
- Opt-in discipline = absent discipline (Z-sprint meta-lesson from Z1-Z5 chain)
- MSR 2026: +25-41% complexity gap is highest at the design layer (before code is written)

**Enforcement chain**:
- `/forge-cycle` Step 4.5 dispatches ADI (here)
- `guardian` Step 5 verdict matrix enforces at gate time (BLOCKER if no ADI EVID)
- CLAUDE.md «FPF ADI discipline» section defines the workspace-level policy

Reference: PRD-059, EPIC-001 (4-layer pipeline S10), `/fpf-reason` skill (fpf plugin) as interactive alternative.

---

## Step 4.6: Bake project red lines into the Build dispatch (marketplace#169)

Before Step 5 spawns any build agent, fold the project's hard constraints —
host-isolation, allow-lists, primitive-ownership, or any other MUST-NOT
rule from `CLAUDE.md`/`AGENTS.md` "Hard rules"/"Red lines" — **verbatim**
into the Step 5 dispatch prompt. This lets the design/build agent catch a
spec-vs-constraint violation (e.g. the PRD mandates a server endpoint a
read-only-proxy rule forbids) at design time and propose the
constraint-respecting alternative, instead of shipping the violation and
discovering it at Step 6.5/6.6 review.

## Step 4.65: The `estimate` stage — record the depth, then size the work

Two parts. The depth runs at every depth because the gate reads it; the effort estimate runs at
Deep and Critical only (`phase_dispatch.estimate.depth_filter: deep+`).

### 4.65a — Record the depth

**Without this part every tier in `quality-gates.yaml` except `standard` is unreachable.**

`depth` defaults to `standard` from `.forgeplan/config.yaml` and is reflected back for every
artifact of every kind — measured on six artifacts of six kinds, all `standard`, including EVIDENCE
and NOTE. So `standard` means "nobody decided" as often as it means "someone chose Standard".
`forgeplan calibrate` computes a real signal (it suggests Deep for ADR-022) that nothing was
recording.

```bash
forgeplan calibrate <ARTIFACT-ID>          # → Current / Suggested / Signals
forgeplan update <ARTIFACT-ID> --depth <tactical|standard|deep|critical>
```

Show the suggestion and its signals, then record a depth — **with confirmation, and do not escalate
unattended.**

Measured 2026-09-03: `calibrate` suggested **Deep for 4 of 4** artifacts probed (ADR-022, PRD-024,
RFC-002, NOTE-013) and Tactical or Standard for none. Auto-applying it moves the whole graph onto
the strictest tier in one pass — which is how a gate that was meant to catch unready work starts
blocking work that is ready.

| Situation | What this step does |
|---|---|
| depth already recorded, calibrate agrees | leave it, say so, continue |
| depth already recorded, calibrate disagrees | show both, ask; on no answer keep the recorded one |
| depth is the untouched `standard` default | show the suggestion and ask |
| under `/autorun` | **keep the existing depth**, log the suggestion as an observation. Escalating a tier without a human is the autonomy equivalent of `--force`, and `/autorun` does not `--force` the gate |

Leaving the default in place has a concrete cost, not a theoretical one: a bug-fix PROBLEM card
gets Standard thresholds (`formality ≥ 0.6`) when PRD-024 AC-2 says a Tactical bug-fix needs only
`validate` PASS plus a linked EVID. That is the whole bug-fix branch failing a gate meant for
feature work.

`--depth critical` is accepted even though `forgeplan update --help` lists only three values.

### 4.65b — Size the work (Deep and Critical)

```
/estimate <ARTIFACT-ID>
```

The skill runs `forgeplan estimate --json` and reports per-item complexity, hours across the five
grades, and — this is the part worth reading — the `confidence_reasons` behind the confidence
figure, paired with a current R_eff snapshot. "Confidence 60%" is not actionable; "60% — no RFC
phases" names the missing thing and the hint carries the command that fixes it.

| Result | What this step does |
|---|---|
| a number with its reasons | record it in the report; continue to Step 4.7 |
| no estimable items | say so and continue — an artifact with no FR table is a finding about the artifact, not a reason to stop the cycle |

**The estimate never gates.** Step 4.7 is the gate; this feeds it a number. A cycle has never been
blocked for being large, and this step does not start.

## Step 4.7: GATE-CHECK — pre-build (the `gate` stage, PRD-024 FR-006)

**This is the transition RFC-002 INV-1 calls the only mechanism to move from `design` to `build`.**
Until marketplace#237 it was the order of the paragraphs in this file, which is not a mechanism.

Run before Step 5 spawns any build agent:

```
/gate-check <ARTIFACT-ID>
```

It reads the artifact's depth, loads thresholds from `.forgeplan/quality-gates.yaml` (falling back
to the shipped template), and returns PASS or FAIL with each failed check named alongside its
measured value and a concrete fix.

| Verdict | What this step does |
|---|---|
| PASS | continue to Step 5 |
| FAIL | **do not spawn a build agent.** Report the failed checks to the user with the fixes, and go back to Step 4 to strengthen the artifact |
| FAIL, user insists | `/gate-check <ID> --force --reason "<why>"` — the skill records a NOTE naming which checks were bypassed and their values, then returns PASS marked `overridden`. Relay the override in the final report; an override nobody sees is the gate not having run. **The skill has already written that NOTE** — do not add a second one under "Autonomous decisions logging" below for the same override |

**Skip only at Tactical depth** — its `must` list is a single `validate_errors_max: 0`, which Step 4
already satisfies. At Standard and above the gate is not optional.

Never treat a FAIL as advice. A gate whose failure the next step ignores is a paragraph.

## Step 5: Build

Implement the code changes according to the PRD requirements.

**Forgeplan-aware spawning (UNCONDITIONAL + MCP-FIRST — PRD-020 + PRD-021)**: every sub-agent claims the artifact before starting and releases on completion. For Tactical work without a created PRD, derive `SESSION_ID="SESSION-$(date -u +%Y-%m-%d-%H%M%S)"` and use it as the artifact-id below.

### Tool selection (MCP vs shell)

Probe once at start of Step 5: list available tools via `ToolSearch query="select:mcp__forgeplan__forgeplan_claim"`. If schema returns — **MCP path** (preferred); else **shell fallback**. MCP returns typed dicts + `_next_action` server hint for relay.

**For Deep+ tasks with agents-sparc installed**, SPARC methodology with per-phase claim/release.

> **Dispatch source of truth (PRD-026 FR-041)**: the specific agent for each SPARC sub-phase is `<dispatched per phase_dispatch.<phase>.primary, fallback chain applied>` — see Step 0.5. The hardcoded `agents-sparc:*` references below are the canonical RFC-003 Layer 2 defaults used when `.forgeplan/project-agent-matrix.yaml` is absent.

**MCP-first**:
```python
ARTIFACT_ID = PRD_ID or f"SESSION-{datetime.utcnow().strftime('%Y-%m-%d-%H%M%S')}"

# Phase 1 — Specification
mcp__forgeplan__forgeplan_claim(id=ARTIFACT_ID, agent="sparc-specification/v1", note="Step 5 — Specification phase")
# spawn `specification` agent for requirements and acceptance criteria
mcp__forgeplan__forgeplan_release(id=ARTIFACT_ID, agent="sparc-specification/v1")

# Phase 2 — Pseudocode
mcp__forgeplan__forgeplan_claim(id=ARTIFACT_ID, agent="sparc-pseudocode/v1", note="Step 5 — Pseudocode phase")
# spawn `pseudocode` agent for algorithm design
mcp__forgeplan__forgeplan_release(id=ARTIFACT_ID, agent="sparc-pseudocode/v1")

# Phase 3 — Architecture
mcp__forgeplan__forgeplan_claim(id=ARTIFACT_ID, agent="sparc-architecture/v1", note="Step 5 — Architecture phase")
# spawn `architecture` agent
mcp__forgeplan__forgeplan_release(id=ARTIFACT_ID, agent="sparc-architecture/v1")

# Phase 4 — Refinement
mcp__forgeplan__forgeplan_claim(id=ARTIFACT_ID, agent="sparc-refinement/v1", note="Step 5 — Refinement phase")
# spawn `refinement` agent for TDD + implementation
mcp__forgeplan__forgeplan_release(id=ARTIFACT_ID, agent="sparc-refinement/v1")

# Phase 5 — Completion: integration and docs (no separate claim)
```

**Shell fallback**:
```bash
ARTIFACT_ID="${PRD_ID:-SESSION-$(date -u +%Y-%m-%d-%H%M%S)}"

forgeplan claim "$ARTIFACT_ID" --agent sparc-specification/v1 --note "Step 5 — Specification phase"
# spawn `specification` agent
forgeplan release "$ARTIFACT_ID" --agent sparc-specification/v1

# (repeat pattern for pseudocode, architecture, refinement)
```

Use `sparc-orchestrator` to coordinate phases. Fall back to direct implementation if agents-sparc is not installed — but **still claim the artifact** before direct work and release after.

**For Standard/Tactical tasks**, implement directly with claim wrapping (MCP-first; shell fallback otherwise):

```python
# MCP-first
ARTIFACT_ID = PRD_ID or f"SESSION-{datetime.utcnow().strftime('%Y-%m-%d-%H%M%S')}"
mcp__forgeplan__forgeplan_claim(id=ARTIFACT_ID, agent="forge-cycle/v1", note="Step 5 — direct implementation")
# Write clean, well-structured code following project conventions.
# Add or update tests to cover the new functionality.
# Run the project's test suite and ensure all tests pass.
mcp__forgeplan__forgeplan_release(id=ARTIFACT_ID, agent="forge-cycle/v1")
```

### Step 5.5: Parallel build dispatch (Deep+ depth, multi-artifact work)

For Deep+ tasks with multiple artifacts (RFC has N sub-tasks), use **parallel subagent dispatch** per RFC-003 Layer 1:

```python
# 1. Compute parallel-safe work plan
plan = mcp__forgeplan__forgeplan_dispatch(
    agents=3,           # N subagents
    status="draft",
    kind="rfc",
    workspace=WORKSPACE_ROOT,
)
# Returns: { buckets, serial_queue, reasoning }

# 2. Pre-claim on behalf of subagents (orchestrator-on-behalf-of pattern)
for i, bucket in enumerate(plan.buckets):
    task_id = f"phase6-build-{SESSION_ID}-{i}"
    mcp__forgeplan__forgeplan_claim(
        id=bucket.artifact_id,
        agent=f"claude-code/2.1/{task_id}",
        note=f"Phase 6 Build bucket {i}",
        ttl_minutes=60
    )

# 3. Spawn N parallel subagents in SINGLE message
# (Multiple Task tool calls в одном response для параллели)
# Each Task() goes to subagent_type matching bucket skills
# Examples: agents-core:coder, agents-domain:typescript-pro, agents-core:tester

# 4. On subagent completion — orchestrator или subagent releases claim
# Force-release escape hatch if subagent crashes:
# mcp__forgeplan__forgeplan_release(id=..., agent=..., force=true)
```

Reference: RFC-003 Section 1.2 (Subagent spawn pattern), PRD-025 FR-017.

**Agent dispatch matrix** для Build phase — `<dispatched per phase_dispatch.build.primary, fallback chain applied>` (PRD-026 FR-041). The canonical RFC-003 Layer 2 defaults when matrix absent:
- Backend tasks → `agents-domain:golang-pro` / `agents-domain:fullstack-developer`
- Frontend tasks → `agents-domain:frontend-developer` / `agents-domain:nextjs-developer`
- Tests-heavy → `agents-core:tester` + `agents-core:tdd-london`
- Generic → `agents-core:coder`

Full matrix: RFC-003 Layer 2 (Agent Pack Dispatch Matrix) — superseded by `.forgeplan/project-agent-matrix.yaml` when present.

**Why MCP-first (PRD-021)**: typed dicts + `_next_action` field on every response = methodology-as-protocol. Server tells client what's the correct Shape→Validate→Code→Evidence→Activate next-step. Skills relay these hints to reports instead of hardcoding next steps in prose.

**Why unconditional (PRD-020)**: prior to v1.6.0 of forgeplan-workflow, /forge-cycle spawned SPARC agents directly via Task tool with zero forgeplan claim wiring. Now every SPARC phase is visible in `forgeplan_claims`.

### Phase marker → `code`

Once the implementation is in the tree — direct, parallel-dispatched, or through the SPARC phases above — advance the marker. Non-fatal:

```python
try:
    mcp__forgeplan__forgeplan_phase_advance(
        id=ARTIFACT_ID, to="code",
        reason="/forge-cycle Step 5 — implementation landed"
    )
except Exception as e:
    print(f"phase marker not advanced to code (non-fatal): {e}")
```

Shell fallback:
```bash
forgeplan phase-advance "$ARTIFACT_ID" --to code --reason "Step 5 — implementation landed" || true
```

Skip the advance when `ARTIFACT_ID` is a derived `SESSION-*` id — there is no artifact behind it to mark.

## Step 5.5a: Ask-back protocol handling (PRD-029)

Subagents dispatched in Step 5 (Build) may emit a `<<NEED_USER_INPUT:...>>` sentinel when they hit a knowledge gap that cannot be resolved from existing artifacts. This is not an error — it is the ask-back protocol (PRD-029). The orchestrator must detect, surface, and re-dispatch; never ignore sentinels silently.

**Detection**: after each subagent returns, scan the output for `^<<NEED_USER_INPUT:` or `^<<NEED_USER_INPUT_BEGIN>>` (line-start anchor prevents false positives from literal mentions in PRD bodies).

**Parser** (apply to every subagent return in Step 5 and Step 6.5):

```python
def parse_subagent_return(text):
    # Multi-line variant (question + why + options + default_if_no_answer)
    multi = re.search(
        r'^<<NEED_USER_INPUT_BEGIN>>\n(.*?)\n<<NEED_USER_INPUT_END>>',
        text, re.MULTILINE | re.DOTALL)
    if multi:
        return parse_multi_line(multi.group(1))  # yaml-like block

    # Single-line variant (preferred for short questions)
    single = re.search(r'^<<NEED_USER_INPUT:\s*(.+?)>>', text, re.MULTILINE)
    if single:
        return {"question": single.group(1).strip()}

    return None  # no ask-back; continue normally
```

**Surface**: call `AskUserQuestion` with the extracted question text; use `default_if_no_answer` as the recommendation hint (description field).

**Re-dispatch**: invoke the same subagent with its original prompt plus:
```
## User answer to ask-back
Question: {extracted question}
Answer: {user's response}
```

**Anti-loop guard**: if the same subagent emits the same question 2 times in one session, apply `default_if_no_answer` (or skip with a warning if absent), record an EVIDENCE artifact with `verdict=CONCERNS` noting "Anti-loop guard triggered for {agent}: {question}", and continue — never block the pipeline indefinitely.

Full protocol spec: `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` — section "Subagent ask-back protocol (PRD-029)".

---

## Step 6: Run Tests

Execute the project's test suite:
- Detect the test framework (jest, pytest, phpunit, go test, cargo test, etc.).
- Run the full suite or the relevant subset.
- All tests must pass before proceeding.

## Step 6.5: BMAD adversarial review (Standard+ depth)

Per S11 BMAD quality-gate discipline (Sprint Z6 — PRD-057). MSR 2026 empirically measures **+25–41% complexity gap** in AI-generated artifacts without adversarial controls. This step enforces ≥1 concrete finding per Profile B reviewer before `forgeplan_activate` is allowed.

> **Depth filter**: skip this step entirely for `tactical` depth tasks (no artifact created). For `standard`, `deep`, `critical` → MANDATORY.

### Procedure

```python
# Step 6.5 — BMAD adversarial review (Standard+ only)
depth = forgeplan_get(ARTIFACT_ID).get("depth", "tactical")

if depth in ("standard", "deep", "critical"):
    # 1. Dispatch Profile B artifact-reviewer with adversarial mandate
    review_result = Task(
        subagent_type="agents-pro:artifact-reviewer",
        description="BMAD adversarial review — find ≥1 concrete issue",
        prompt=f"""BMAD adversarial review of {ARTIFACT_ID}.

Your mandate: find AT LEAST 1 concrete weakness, risk, or gap.
Zero findings = reviewer was not adversarial enough; re-dispatch will follow.

Check:
- Acceptance criteria completeness and measurability
- Non-goals that should be goals (scope gaps)
- Missing NFRs (performance, security, scalability thresholds)
- Vague requirements without numeric targets
- Risk items missing mitigations
- Dependency assumptions not validated

Return EVIDENCE with ## Findings section containing ≥1 finding.
Cite MSR 2026 (+25–41% complexity finding) as motivation for adversarial depth.
"""
    )

    # 2. Parse reviewer EVID; check for ## Findings section
    reviewer_evid_id = extract_evid_id(review_result)
    reviewer_evid = forgeplan_get(reviewer_evid_id)
    has_findings = "## Findings" in reviewer_evid.get("body", "")
    findings_non_empty = bool(
        re.search(r'## Findings\s*\n+\S', reviewer_evid.get("body", ""))
    )

    if not findings_non_empty:
        # 3. Re-dispatch with explicit adversarial nudge
        review_result = Task(
            subagent_type="agents-pro:artifact-reviewer",
            description="BMAD adversarial re-review — specifically look for issues",
            prompt=f"""Re-review {ARTIFACT_ID}. Prior reviewer returned zero findings — this is insufficient.

Specifically look for:
X) Any acceptance criteria that are not SMART (not time-bound or not measurable)
Y) Any FR that leaks implementation detail (mentions a technology instead of a capability)
Z) Any risk row without a concrete mitigation owner

Even one finding is required. If the artifact is genuinely exceptional, explain why in
## Findings with ≥2 sentences. Default expectation: ≥1 actionable finding.
"""
        )
        reviewer_evid_id = extract_evid_id(review_result)

    # 4. Link reviewer EVID before proceeding to Step 7
    # (auto-linked if reviewer used parent_id; otherwise link manually)
    forgeplan_link(source=reviewer_evid_id, target=ARTIFACT_ID, relation="informs")

    # 5. guardian (Step 8) will enforce: zero Profile B EVID with verdict=PASS → BLOCKER
    # (see guardian.md Step 5 — "Step 4b: Standard+ artifact has zero linked Profile B EVID
    #  with verdict=PASS in audit chain → BLOCKER — Sprint Z6 PRD-057")
else:
    # tactical depth — skip adversarial review
    pass
```

**MSR 2026 finding** (motivation): McKinsey/Stanford Mixed-Methods Review 2026 reports AI-assisted teams exhibit +25–41% higher specification complexity gaps than human-only teams when no structured adversarial review is present. Mandatory ≥1 finding closes the "confident incompleteness" failure mode where an AI generates a plausible-sounding artifact with no reviewer challenging it.

**Enforcement chain**:
- `/forge-cycle` Step 6.5 dispatches reviewer (here)
- `guardian` Step 5 verdict matrix enforces at gate time (BLOCKER if no Profile B EVID with verdict=PASS)
- CLAUDE.md «BMAD adversarial review discipline» section defines the workspace-level policy

Reference: PRD-057, EPIC-001 (4-layer pipeline S11).

---

## Step 6.6: Multi-Reviewer Audit (Standard+ depth)

Per RFC-003 Layer 2 + PRD-025 FR-018, spawn **parallel reviewers** in a single message для cross-validation.

> **Dispatch source of truth (PRD-026 FR-041)**: when `.forgeplan/project-agent-matrix.yaml` defines `phase_dispatch.audit.parallel`, use that list (`<dispatched per phase_dispatch.audit.parallel, fallback chain per agent>`). Otherwise use the canonical 4-reviewer default shown below. The orchestrator (sentinel `inline-merger`) merges EVIDENCE artifacts before `activate`.

```python
# Single message, 4 parallel Agent calls (Claude Code Task tool)
reports = parallel_spawn([
    Agent(
        subagent_type="agents-core:code-reviewer",
        description="Logic + style review",
        prompt=f"Review {ARTIFACT_ID} linked code. Check: logic issues, style, dead code, naming."
    ),
    Agent(
        subagent_type="agents-pro:security-expert",
        description="Security audit",
        prompt=f"Security audit {ARTIFACT_ID}: OWASP top 10, secrets exposure, injection vectors, auth flows."
    ),
    Agent(
        subagent_type="agents-pro:architect-reviewer",
        description="Architecture review",
        prompt=f"Review {ARTIFACT_ID} architecture vs linked RFC. Check: SOLID, coupling, layer violations."
    ),
    Agent(
        subagent_type="agents-core:tester",
        description="Test coverage review",
        prompt=f"Review test coverage {ARTIFACT_ID}: coverage%, edge cases, integration tests."
    ),
])

# Aggregate findings; surface critical immediately
consensus = synthesize_findings(reports)
critical = [f for f in consensus if f.severity == "CRITICAL"]
```

For Deep+ depth, add `agents-pro:performance-engineer` для perf-critical paths.

If critical findings — halt и address before Step 7. If clean — proceed to Step 7 with consolidated audit findings ready for EVID body.

### Resilience: self-verify + claim-sweep on reviewer crash (marketplace#169)

If a Step 6.5/6.6 reviewer dispatch crashes outright (not "zero findings" —
an actual failure, e.g. a Workflow `StructuredOutput` retry-cap exceeded),
the orchestrator does two things, not one: (1) **self-verify** — re-run the
relevant checks itself (tests/lint/diff read) rather than proceeding to
Step 7 on an unverified claim, recording the substitute verification in the
EVID body; (2) **sweep the claim** — if the crashed reviewer held a
`forgeplan_claim`, `forgeplan_release --force` it before continuing; don't
wait for TTL. See `AGENT-AUTHORING-GUIDE.md` "Claim hygiene" for the
agent-side + orchestrator-side halves of this discipline.

## Step 7: Create Evidence

Create an evidence artifact linking implementation to the PRD (MCP-first):

```python
# MCP-first
evid = mcp__forgeplan__forgeplan_new(
    kind="evidence",
    title=f"<brief description of what was built>"
)
mcp__forgeplan__forgeplan_update(
    id=evid["id"],
    body=format_evidence_body(reports_from_step_6_5)
)
mcp__forgeplan__forgeplan_link(
    source=evid["id"],
    target=PRD_ID,
    relation="informs"
)
```

Shell fallback:
```bash
forgeplan new evidence "<brief description of what was built>"
```

Fill in the evidence with structured fields:
- **verdict**: PASS or FAIL
- **congruence_level**: CL3 (same-context) typical; CL1-CL2 for cross-context
- **evidence_type**: test_result | code_review | manual_verification
- **linked_artifact**: PRD-XXX
- **summary**: Brief description of what was verified and how.

### Autonomous decisions logging (mail-as-beads pattern per NOTE-004)

If at any step the orchestrator или a subagent made an **autonomous decision** (без explicit user input — e.g. FPF-resolved conflict, automatic agent fallback, gate-check override), record as a typed NOTE:

```python
mcp__forgeplan__forgeplan_new(
    kind="note",
    title=f"Autonomous decision: <short summary>"
)
# Body содержит:
# - Context: what triggered decision
# - Options considered: list
# - Chosen: + reasoning (FPF justification if applicable)
# - Impact: which artifact affected
mcp__forgeplan__forgeplan_link(
    source=NOTE_ID, target=PRD_ID, relation="informs"
)
```

Reference: NOTE-004 (mail-as-beads pattern from Gas Town), PRD-025 FR-027.

### Phase marker → `evidence`

Once the EVID exists and is linked, advance the artifact this cycle is driving — the PRD/RFC/ADR. The EVID is a leaf record and needs no marker of its own. Non-fatal:

```python
try:
    mcp__forgeplan__forgeplan_phase_advance(
        id=PRD_ID, to="evidence",
        reason=f"/forge-cycle Step 7 — {evid['id']} created and linked"
    )
except Exception as e:
    print(f"phase marker not advanced to evidence (non-fatal): {e}")
```

Shell fallback:
```bash
forgeplan phase-advance PRD-XXX --to evidence --reason "Step 7 — EVID-NNN created and linked" || true
```

## Step 7.4: GATE-CHECK — post-build (Deep and Critical only, PRD-024 FR-006)

After the EVID exists and is linked, before activation is considered:

```
/gate-check <ARTIFACT-ID> --post-build
```

Question answered: does the build match what was specified, and may it be activated?

**Deep and Critical only.** `quality-gates.yaml` has no `post_build` section for Tactical or
Standard, and the skill says so rather than inventing thresholds for a depth the config
deliberately omits.

The decisive check here is `evidence_grew` — at least one EVID linked since the pre-build gate ran.
A build that produced no new evidence has been asserted, not verified.

| Verdict | What this step does |
|---|---|
| PASS | continue to Step 7.5 |
| FAIL | do not proceed to activation. Report which check failed; usually the fix is a missing or unlinked EVID |
| FAIL, user insists | `--force --reason` as in Step 4.7, recorded the same way |

This does **not** replace `guardian`. Guardian is the activation gate and reads the whole evidence
chain; this reads thresholds. Where they overlap, guardian is stricter and later, and a PASS here
is not permission to skip it.

## Step 7.5: Parse NEEDS_ACTIVATION sentinel (Sprint D — PRD-032)

After subagents (especially Profile B reviewers) complete in Steps 6.5–7, scan their
return values for the `<<NEEDS_ACTIVATION:` sentinel at the start of a line. Pattern:

```python
# Pseudo-code — runs after each subagent return in Steps 6.5 and 7
import re

def parse_needs_activation(return_text):
    match = re.search(r'^<<NEEDS_ACTIVATION:\s*(EVID-\d+)>>', return_text, re.MULTILINE)
    if match:
        return match.group(1)
    return None

artifact_id = parse_needs_activation(subagent_return)
if artifact_id:
    # Re-verify R_eff before activating (false-positive guard)
    score = mcp__forgeplan__forgeplan_score(id=artifact_id)
    if score.r_eff > 0:
        # Interactive mode (/forge-cycle): confirm with user before activating
        confirm = AskUserQuestion(
            f"Reviewer signalled {artifact_id} is complete (R_eff={score.r_eff}). Activate now?",
            options=["yes", "no — I'll review first"]
        )
        if confirm == "yes":
            mcp__forgeplan__forgeplan_activate(id=artifact_id)
            # Phase 6.5.1: Auto-ingest activated artifact into Hindsight bank
            # (Sprint S — PRD-045 / Sprint R HIGH gap closure)
            # Activated artifacts become semantic-searchable for future sub-agents.
            try:
                artifact = mcp__forgeplan__forgeplan_get(id=artifact_id)
                kind = artifact.kind  # prd / rfc / adr / evid / spec / epic / note
                projection_path = f".forgeplan/{kind}s/{artifact_id}-*.md"
                mcp__plugin_fpl-hsmem_hindsight__document_ingest_file(
                    path=projection_path,
                    tags=[kind, "active", "auto-ingest"]
                )
            except Exception as e:
                # Non-fatal — log and continue. Activation succeeded; ingest is bonus persistence.
                print(f"Hindsight ingest skipped (non-fatal): {e}")
    else:
        # R_eff=0 means drift — surface to user for investigation
        AskUserQuestion(
            f"{artifact_id} claimed complete but R_eff=0 — possible drift. Investigate?",
            options=["yes — show details", "skip for now"]
        )
```

This closes Anomaly #7 from the Sprint A+B+C anomaly log: EVIDs stuck in draft because
Profile B agents are physically denied `forgeplan_activate` per `disallowedTools`.
The sentinel lets reviewers SIGNAL completion; the orchestrator performs the activate.

### Phase 6.5.1 — Auto-ingest activated artifact (Sprint S PRD-045)

Immediately after `forgeplan_activate` succeeds, the orchestrator calls
`document_ingest_file` to ingest the artifact projection (`.forgeplan/<kind>s/<ID>-*.md`)
into the Hindsight bank with tags `[<kind>, "active", "auto-ingest"]`. This closes the
HIGH-priority gap identified in `docs/HINDSIGHT-OPTIMIZATION-SPRINT-R.md`:

- Pre-Sprint S: 70+ activated PRDs in workspace, 79 documents in bank → most active PRDs
  NOT ingested → future sub-agents cannot semantic-search over PRD bodies via Hindsight
- Post-Sprint S: every newly-activated artifact auto-ingests. Backlog catch-up requires
  one-time bootstrap (`/fpl-hsmem:bootstrap`).

Failure mode is **non-fatal** — activation already succeeded; ingest is persistence-layer
bonus. A `try/except` around the ingest call ensures forge-cycle doesn't fail because
Hindsight server is unavailable.

Cross-reference: `AGENT-AUTHORING-GUIDE.md` Profile B Step 9b (sentinel convention),
`<<NEED_USER_INPUT>>` precedent from Sprint A (PRD-029), `/autorun` NEEDS_ACTIVATION
sentinel section (autopilot variant — auto-activates without confirmation).

## Step 7.7 (Phase 6.7): Live smoke verification (Sprint F — PRD-034 / Anomaly #11)

Before declaring Sprint done + commit, **dispatch at least 1 live sub-agent** that exercises the changes you just shipped. This is **encouragement, not enforcement** — but skipping it accumulates declared-vs-wired gaps (the Sprint A-E meta-lesson — see `docs/SPRINT-A-E-RETROSPECTIVE.md`).

> Discipline check label: **Phase 6.7 — Live smoke verification**

**When to skip**:
- Sprint scope is purely additive documentation (no behavioural change)
- Live smoke would consume disproportionate tokens/time vs the change size
- The change IS itself a live smoke verification of prior work

**When to do it**:
- New skill or hook added — dispatch a sub-agent that uses it
- Agent body patched — dispatch that agent with a representative task
- Orchestrator parser added — emit a test sentinel and verify parser fires
- Sentinel convention extended — verify organic emission

**Outcome shape**:
- GREEN: sub-agent behaviour matches Sprint claim → commit
- YELLOW: minor issues found but not blocking → fix inline OR record as follow-up EVID
- RED: Sprint claim doesn't match reality → STOP, return to Step 5 Build

**Meta-lesson** (from Sprint A-E retrospective): "declared ≠ wired ≠ verified live". Sprint A through D wrote documentation; Sprint E live-smoke (W2-F) was the first time NEEDS_ACTIVATION sentinel actually fired in production. Without that smoke, Anomaly #10 (declared-vs-wired gap) would have persisted indefinitely.

Cross-reference: `docs/SPRINT-A-E-RETROSPECTIVE.md` "Patterns that worked" section #5 (audit-driven closure) + Meta-lesson ML-1.

## Step 8: Review and Activate

### 8a — Guardian gate (Standard+; the dispatch the matrix always promised)

The matrix names `agents-pro:guardian` as `activate.primary`, and until marketplace#233's
verification sweep this file promised guardian in prose while never dispatching it — the last
reviewer before activation existed as a sentence (EVID-231). Dispatch it:

```python
Task(subagent_type="agents-pro:guardian",
     prompt=f"Pre-activation gate on {ARTIFACT_ID}. Read the artifact and its FULL EVIDENCE "
            f"chain (every linked reviewer EVID). Render PASS / CONCERNS / BLOCKER as an "
            f"EVIDENCE artifact linked informs. You do not activate — the orchestrator does.")
```

| Guardian verdict | This step does |
|---|---|
| PASS | continue to 8b |
| CONCERNS | dispatch a fixer for the named findings, re-run the relevant Profile B reviewer, then re-gate |
| BLOCKER | **halt the cycle.** The artifact stays draft; report the blocker |

Guardian cannot activate — `forgeplan_activate` is on its denylist — so the separation is
structural, not narrated. Tactical depth skips this (matrix `depth_filter: standard+`); a Tactical
change with no artifact has nothing to gate.

### 8b — Review and activate (orchestrator)

First, activate **guardian's own EVID** from 8a — guardian is Profile B and cannot activate
anything, so its gate record lands in draft too (Sprint A-E anomaly #1 / `mm-draft-hygiene`,
reappearing at every new Profile B call site). A gate verdict sitting in draft weighs nothing in
the chain the next gate reads.

Then run the review process:
```bash
forgeplan review PRD-XXX
```

If the review passes, activate the artifact:
```bash
forgeplan activate PRD-XXX
```

### Spec ↔ as-built reconciliation gate (marketplace#169)

If Step 5 correctly omitted something the PRD/RFC mandated because it
conflicted with a red line (per Step 4.6), do NOT activate yet. Append an
"As-Built Reconciliation" section to the artifact body (`forgeplan_update`)
marking the forbidden mandate superseded-by-build + the reason, THEN run
`forgeplan review` / `forgeplan activate`. An artifact whose invariants
still claim the forbidden surface while the shipped code correctly doesn't
is a silent lie in the graph; re-adding the forbidden surface to satisfy
the stale spec is the wrong fix.

### Phase marker → `done`

After `forgeplan activate` succeeds, close the cycle on the artifact. Non-fatal:

```python
try:
    mcp__forgeplan__forgeplan_phase_advance(
        id=PRD_ID, to="done",
        reason="/forge-cycle Step 8 — reviewed and activated"
    )
except Exception as e:
    print(f"phase marker not advanced to done (non-fatal): {e}")
```

Shell fallback:
```bash
forgeplan phase-advance PRD-XXX --to done --reason "Step 8 — reviewed and activated" || true
```

If this step did not actually activate — review failed, or the reconciliation gate above is holding — leave the marker where it is. `done` means activated.

**This is the last phase-touching call of the cycle.** Steps 9 / 9.5 commit and open the PR; they must not re-run `forgeplan validate` on the artifact, because forgeplan#330 resets `done` to `validate`. If something downstream re-validates anyway, re-issue this advance immediately after it.

## Step 9: Commit

Stage all changes and commit using conventional commit format:
- `feat: <description>` for new features
- `fix: <description>` for bug fixes
- `refactor: <description>` for refactoring
- `docs: <description>` for documentation
- `test: <description>` for test-only changes

Include the PRD reference in the commit body: `Refs: PRD-XXX`

### Step 9.5: Auto-generate changelog before PR (Sprint J — PRD-037)

Before `gh pr create`, query the forgeplan artifact graph for a changelog block. Prefer MCP-first; CLI fallback when MCP not connected.

**MCP path** (preferred):
```python
mcp__forgeplan__forgeplan_release_notes(
    since="v<previous-tag>",   # omit for auto-detect latest tag
    until="HEAD",              # default
    draft=False                # quality gate: only active artifacts / r_eff > 0
)
```

**CLI fallback**:
```bash
forgeplan release-notes --since v<previous-tag> --until HEAD
```

The tool returns a Keep-a-Changelog–shaped structured payload (Added/Changed/Fixed/Security buckets), classified by artifact kind: PRD→Added, PROB→Fixed, EVID-on-security→Security, RFC/ADR→Changed. Quality gate (default): only `status==active` or `r_eff>0` artifacts included.

**Use as PR body baseline**: paste the structured output as the "What's changed" section of `gh pr create --body`, then optionally append hand-curated context. This eliminates per-PR hand-writing of changelog blocks.

**Anti-pattern**: do not pass `draft=True` for production releases — that bypasses the quality gate and includes incomplete artifacts.

Cross-reference: `plugins/fpl-skills/skills/progress-dashboard/SKILL.md` includes a "Recent release notes" panel reading from this same tool.

## Step 9.7: The `ship` sub-stage (Standard, Deep and Critical)

The pipeline's shipping act, made a recorded act (ADR-024). Runs after the merge lands — a ship
record for an unmerged change is a promise, not a record. **Skip at Tactical** — the depth bound is
written in the sub-stage's own carriers (RFC-002 Conditional sub-stages row + Depth modifiers,
Tactical row), not inherited from any stage: a Step in this executor inherits nothing (DD-10).

Two actions, both cheap:

1. **Fix what shipped.** One block in the final report: the git tag or merge SHA, the catalog
   `metadata.version` if this cycle bumped it, and the PR number. This step calls no forgeplan
   tool — the changelog was already produced at Step 9.5 and this step only references it
   (the changelog tool is invoked in exactly one section of this file — Step 9.5, its MCP call and
   its CLI fallback; EVID-243 N2).
2. **Register the observation window.** If this cycle shipped something whose behaviour should be
   watched (a threshold that might block honest work, a hook with a fail-open risk, a renamed
   surface), write ONE row into NOTE-013, exactly in the parseable form — date FIRST, tail
   mandatory, kind always `date` (event/metric rows surface as PENDING and are never forced — DD-8):

   ```
   - [ ] **Kind**: date — YYYY-MM-DD — <что наблюдаем и какой вопрос закрываем> — <source: PR/ADR> — last_checked YYYY-MM-DD
   ```

   `/decay-watch` Step 2b sweeps these rows every session start; the date row auto-fires. An
   observation that lives only in the shipping cycle's chat log is not an observation (ADR-024
   Decision п.2 — observe is a registration, not a stage).

No SHIP NOTE artifact is created — the record lives in the final report and, when an observation is
registered, in NOTE-013. A cycle that shipped nothing (docs-only, artifact-only) states that in one
line and moves on.

## Step 10: The `wrap` stage — close the cycle (ADR-020)

The last stage. Answers *is this cycle actually closed, or does it only look closed*.

```
/wrap <ARTIFACT-ID>
```

The skill runs the reconciliation — `forgeplan drift`, `forgeplan stale`, `forgeplan health`,
`/forge-heal`, and a link audit — and reports what they returned. `drift` and `stale` take no
artifact ID; they are workspace-wide, and the skill filters their output down to this cycle's
artifacts rather than passing an argument the tool ignores.

| Depth | What happens |
|---|---|
| Deep, Critical | reconciliation **plus** a REFRESH artifact `based_on` the cycle's EVID, carrying `## Synced` / `## Gaps closed` / `## Links updated` / `## Ready verdict` |
| Standard, Tactical | **`/forge-cycle` skips this step entirely** — `wrap.depth_filter` is `deep+`, and a filtered stage is skipped silently (Step 0.5). The skill's Standard branch — same reconciliation, reported, no artifact — is for a direct `/wrap` call. At these depths the cycle's reconciliation is `/decay-watch`, `/forge-heal` and the journal (ADR-020) |

**So this step, like `/estimate` at 4.65b, runs only when a depth above Standard was actually
recorded.** `default_depth` is `standard` and Step 4.65a will not escalate unattended, so on an
untouched graph both stages are built and idle. That is the intended trade — an auto-escalating
depth arms the strictest gate tier for everything (EVID-228) — but "the stage executes" is true
conditionally, and the condition is a human deciding the depth.

Run it **after** Step 9 commits: `forgeplan drift` compares artifacts against the code they claim,
and before the commit that comparison is measuring a working tree nobody else can see.

**The REFRESH body carries pasted tool output, never a self-reported "all good."** That is the whole
value of the node — a REFRESH that rubber-stamps manufactures a "cycle closed" signal nothing else
in the graph will contradict. Guardian (CLAUDE.md G9) can check the four sections are present and a
verdict exists; it cannot tell pasted output from convincing prose. That half is on whoever's
identity is on the artifact. If a reconciliation step could not run, write **that**, with the error.

The REFRESH is created via generic `agents-pro:artifact-author`. There is no kind-specialist for
REFRESH and that is deliberate (ADR-020) — the reconciliation is done by the existing skills; this
records their real output and the verdict.

## Error Handling

- If `forgeplan` commands fail, check `forgeplan health` output and report the issue.
- If tests fail, fix the code and re-run before creating evidence.
- If validation fails, fix the artifact and re-validate.
- Never force-push or skip the evidence step.
