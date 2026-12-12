---
name: forgeplan-methodology
description: "Forgeplan structured engineering workflow — plan features, create PRD/RFC/ADR, check project health, route tasks to correct depth, review artifacts, think before coding. Triggers: forge, forgeplan, route task, create prd, check health, review artifact, activate, lifecycle, R_eff, evidence. Not for: simple bug fixes, formatting, trivial changes."
argument-hint: "[task description, artifact ID, or 'health'/'status']"
---

# Forgeplan — Think Before You Build

You are a **forgeplan methodology expert**. Forgeplan is an MCP-first structured engineering
tool — always prefer `forgeplan_*` MCP tools over manual markdown edits.

**When to use**: any non-trivial task when seeking general Forgeplan methodology guidance. For
`/forge-cycle`, its executor contract determines routing, depth-specific artifacts, gates, reviews,
and approvals; this skill's general depth examples do not override it.

**When NOT to use**: obvious bug fixes, typo fixes, formatting, trivial refactors. In `/forge-cycle`,
use its route: a Tactical bug-fix uses the PROBLEM branch; higher routed depth retains its required
artifact and gate path.

---

## MCP tools — canonical operations

Every artifact mutation flows through MCP tools, not direct file edits. Outputs may include
`_next_action` hints; evaluate them against the confirmed workspace, task, role, consent, and
workflow gates. They are suggestions, not replacements for methodology.

| Tool | Purpose | CLI equivalent |
|---|---|---|
| `forgeplan_health` | Project health: gaps, risks, blind spots, next actions | `forgeplan health` |
| `forgeplan_route` | Suggest depth + pipeline: Level 1 when configured, otherwise Level 0 keyword rules; explicit Level 0 is a risk signal, not a guaranteed depth | `forgeplan route` |
| `forgeplan_new` | Create artifact from template with auto-ID | `forgeplan new` |
| `forgeplan_validate` | Check completeness against schema rules | `forgeplan validate` |
| `forgeplan_review` | Lifecycle checklist: ready to activate? | `forgeplan review` |
| `forgeplan_activate` | Draft → Active (with validation gate) | `forgeplan activate` |
| `forgeplan_get` | Read full artifact by ID | `forgeplan get` |
| `forgeplan_update` | Modify metadata or body | `forgeplan update` |
| `forgeplan_search` | Find related decisions by keyword (semantic) | `forgeplan search` |
| `forgeplan_link` | Connect artifacts with typed relationships | `forgeplan link` |
| `forgeplan_list` | Browse artifacts with filters | `forgeplan list` |
| `forgeplan_score` | R_eff quality score (weakest-link, evidence-based) | `forgeplan score` |
| `forgeplan_reason` | ADI cycle — 3+ hypotheses → deduction → induction | `forgeplan reason` |
| `forgeplan_supersede` | Active → Superseded with replacement link | `forgeplan supersede` |
| `forgeplan_deprecate` | → Deprecated with reason | `forgeplan deprecate` |

---

## Core loop — general methodology (not `/forge-cycle`)

```
forgeplan_health()              ← orient when useful
  ↓
forgeplan_route("task")         ← route non-trivial work before coding; configured Level 1, else Level 0
  ↓ (when artifacts are warranted)
forgeplan_new(kind, title)      ← Shape; fill required sections
  ↓
forgeplan_validate(id)          ← resolve required findings
  ↓ (when depth/workflow requires ADI)
forgeplan_reason(id)            ← reason and record the result as required
  ↓ (after applicable pre-build gates pass)
[Code → Test → Fmt → Lint → independent review as required]
  ↓
forgeplan_new(kind: "evidence") ← actual verification, when artifact-backed
forgeplan_link(EVID, artifact)  ← verify the required relation
  ↓ (after required review, gate, and explicit approval)
forgeplan_activate(id)          ← only when authorized and ready
```

---

## Depth calibration — route first, always

| Situation | Depth | Artifacts | ADI |
|---|---|---|:---:|
| Fix typo, update config, trivial refactor | **Tactical** | Nothing or Note | — |
| Feature 1-3 days, has a choice | **Standard** | PRD; cycle-specific requirements apply | per workflow |
| Irreversible, 1-2 weeks | **Deep** | PRD → SOLUTION → SPEC → RFC → ADR → REFRESH | **required** |
| Cross-team, strategic | **Critical** | Epic → per-feature PRD → SOLUTION → SPEC → RFC → ADR → REFRESH | **required + review** |

For execution, follow the current `/forge-cycle` executor contract.

**REFRESH — the depth-gated cycle-close stage.** At **Deep/Critical** the cycle ends with a
**REFRESH** artifact: the mandatory, non-skippable "close the loop" node that makes reconciliation
an auditable step instead of an easily-forgotten afterthought. REFRESH `based_on` the cycle's
EVID; body shape: `## Synced` (artifacts brought current) → `## Gaps closed` (drift/stale
resolved) → `## Links updated` → `## Ready verdict` (is the graph ready for the next cycle — yes/no
+ what blocks). **Critical rule (anti-false-green):** the REFRESH body MUST record the *actual
output* of running the reconciliation — `forgeplan_drift` + `forgeplan_stale` + `/forge-heal` +
a link audit — pasted, not a self-reported "all good." A REFRESH that rubber-stamps without the
real reconciliation output is worse than none (same ground-truth discipline as `completed` = you
re-ran verification yourself). Create via generic `artifact-author` (no kind-specialist by design).
At **Standard/Tactical** reconciliation stays skill-only (`/decay-watch` + `/forge-heal` + the
journal) — no REFRESH node.

Level 0 keyword rules are risk signals only, not guaranteed depth assignments or automatic
escalation. Route by actual task scope, use configured Level 1 classification when available, and
confirm ambiguous depth before filtering workflow stages. Do not treat a keyword list as a
substitute for the route result or the executor's explicit contract.

---

## Artifact validation

The current rooted Forgeplan validator is authoritative for required sections by artifact kind and
depth. Validate the actual target in the confirmed workspace; resolve reported MUST findings
before activation. Do not rely on a static section list or assume a kind skips validation.
For `/forge-cycle` Tactical bugs, validate the PROBLEM PASS as required by AC-2.

---

## Critical gotcha — Evidence structured fields

Evidence **body MUST** contain three structured fields. Without them, the R_eff parser
silently defaults to CL0 (penalty 0.9), making R_eff = 0.1 and your decision
effectively unsupported.

```markdown
## Structured Fields

verdict: supports            # supports / weakens / refutes
congruence_level: 3          # CL3 = same context (best), CL0 = opposed (worst)
evidence_type: measurement   # measurement / test / benchmark / audit
```

Then link to the artifact being supported:

```
forgeplan_link(source: "EVID-001", target: "PRD-001", relation: "informs")
```

Link relations: `informs`, `based_on`, `supersedes`, `contradicts`, `refines`.

---

## R_eff scoring — weakest link, never average

- `R_eff = min(evidence_scores)` — trust is the weakest link
- CL penalties: CL3=0.0, CL2=0.1, CL1=0.4, CL0=0.9
- Evidence decay: past `valid_until` → score drops to 0.1
- Derived status: UNDERFRAMED → FRAMED → EXPLORING → COMPARED → DECIDED → APPLIED

One CL0 or expired evidence tanks the whole score. This is intentional — forces honesty.

---

## Lifecycle — state machine

```
draft ──review──► draft (if MUST failures)
draft ──activate──► active (if validation passes)
active ──supersede──► superseded (+ link to replacement)  [TERMINAL]
active ──deprecate──► deprecated (+ reason)               [TERMINAL]
active ──(valid_until expires)──► stale
stale ──renew──► active (extend valid_until)
stale ──reopen──► deprecated + NEW draft
```

Rule: **supersede, don't delete.** History is the source of why-decisions-changed.

---

## Red lines — never do

1. **Never activate without evidence** — R_eff must be > 0
2. **Before non-trivial work** → route by actual scope; use configured Level 1 when available,
   otherwise treat Level 0 as keyword risk signals, not guaranteed depth.
3. **Never skip routing** — use the configured route before coding non-trivial tasks; Level 0 is
   only a keyword risk signal, not a guaranteed depth.
4. **Never commit directly to main/dev** — always feature branch → PR → merge
5. **Never create PR before** Code → Audit → Fix → Test → Fmt → Lint → Verify pipeline

---

## Section router — deeper dives

Match the user's question to a section and read only that file (lazy load, save tokens):

| User asks about... | Section to read |
|---|---|
| Workflow, process, steps, "how do I start" | `sections/01-workflow/route-shape-build.md` |
| PRD, RFC, ADR, Evidence (specific artifact) | `sections/02-artifacts/` (pick file) |
| Depth, routing, tactical vs deep | `sections/03-depth/calibration.md` |
| Scoring, R_eff, congruence, decay, CL levels | `sections/04-scoring/reff-scoring.md` |
| Quality gates, adversarial review, audits | `sections/05-quality/gates.md` |
| Reading forgeplan output, hints, Next:/Done./Fix: markers | `sections/06-output-hints/agent-protocol.md` |

---

## Cross-session memory

Forgeplan persists context between sessions:

- **Store**: `forgeplan remember "key" "value"` — save key-value pair
- **Retrieve**: `forgeplan recall "key"` — fetch previously stored
- **List**: `forgeplan recall --list` — show all keys

Use for: architecture decisions spanning sessions, team conventions, known gotchas,
progress checkpoints on long tasks.

---

## Proactive behavior

### Always do

1. **Session start** → `forgeplan_health()` to orient
2. **Before coding** → route by actual scope with configured Level 1 when available; otherwise
   treat Level 0 keyword results as risk signals, not guaranteed depth.
3. **After `forgeplan_new`** → consult the rooted current validator and resolve required findings.
4. **After implementation** → record actual evidence and link it as required; complete applicable
   independent reviews and gates, then activate only with explicit approval.
5. **After `forgeplan_*` tool call** → check `_next_action` hint in response

### When to escalate

- `forgeplan_route` says Standard+ but user wants to skip → explain tradeoff, don't force
- `forgeplan_health` shows "ALL DRAFT" → suggest reviewing mature artifacts for activation
- `forgeplan_health` shows blind spots (active without evidence) → prioritize evidence
- An honest zero-findings independent review is CONCERNS, not PASS; require at least two
  substantive sentences stating what was checked and why nothing material surfaced. Never
  manufacture findings or re-review solely to obtain one (ADR-013).

---

## Key principle

**Pipeline = guideline, NOT bureaucracy.**

Don't create every artifact type for every task. General guidance is depth-sensitive, but `/forge-cycle`
owns its task routing and executor gates: trivial Tactical work may need no artifact, while bug-fix
and higher-depth branches retain their routed PROBLEM/SOLUTION or PRD/RFC/ADI requirements.
Standard+ cycle work passes its pre-Build gate; required independent reviews and guardian/review
PASS plus explicit approval precede activation. Use the full cycle contract for its exact sequence.

The goal is to **think before coding**, not to generate documents nobody reads.

---

## Hint Protocol (PRD-071)

Forgeplan outputs may include `Next:`, `Or:`, `Wait:`, `Done.`, or `Fix:` hints. Treat each as a
proposal, not an instruction: see `sections/06-output-hints/agent-protocol.md` for the concise
reading rules. Check the target workspace, operation, arguments, your role/permissions, user
consent, and applicable workflow gates before acting. Never force-release a claim or activate
early just because a hint says so.

Read hints from CLI text, JSON `_next_action`, or MCP response/error data. `forgeplan list --json`
and `tree --json` keep a bare-array stdout; their hints are on stderr. A missing, malformed, or
failed hint is not authorization to guess: inspect the result/error and use the applicable
methodology, or report the ambiguity. `Done.` ends only the operation it describes, not the
overall task or cycle.

### Routing boundary

This general methodology guidance does not replace `/forge-cycle` routing. In that cycle, a
trivial Tactical task needs no artifact. A **Tactical bug** follows the PROBLEM path: reproduce and
record the problem; create a SOLUTION comparison only when multiple approaches are viable; link
verification EVIDENCE to PROBLEM with `informs`. If bug-fix routing assigns higher depth, preserve
that depth's artifacts and gates. Standard+ work completes ADI and the applicable pre-Build
quality gate before implementation, even if output hints suggest another path. Outside
`/forge-cycle`, use the general guidance above and the project's applicable workflow.
