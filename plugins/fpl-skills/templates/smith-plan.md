# Smith Plan Template

> Use only when the user requests a plan or applicable policy requires one; Smith is advisory, not a prerequisite for routine work. If used, Smith fills this in and returns it to the orchestrator as the hand-off.
> **Hard limit**: ≤500 lines. Include all 8 sections in a plan that is actually warranted; this template does not require creating a plan.

---

# Smith Plan: <one-sentence task title>

| Field | Value |
|---|---|
| Status | Draft |
| Date | YYYY-MM-DD |
| Context-type | <one of 14 (per routing-map.md): greenfield / brownfield / feature / bug-fix-prod / bug-fix-trivial / refactor / adr-decision / security-audit / perf-audit / pdlc-discovery / tech-debt / incident / TDD-first feature / design-system → code (CANVAS)> |
| Methodology-primary | <e.g., FPF / BMAD / OpenSpec / C4 / SRE / ADI / SPARC> |
| Methodology-secondary | <e.g., FPF (if primary is BMAD) / none> |

## Context

<Requested result and observable completion condition, with relevant scope/exclusions, authorization, project relevance and risk. Name the concrete constraint that makes a structured plan useful; cite a task/artifact ID only when applicable. Carry this statement through handoffs/resumes and update it when the user revises the request.>

## Methodology routing decision

Picked from `routing-map.md` row: **<row identifier or context-type → methodology mapping>**.

- **Why this row applies**: <one sentence linking task signals to the row's selection criteria>
- **Routing-map reference**: [`routing-map.md#<anchor>`](../skills/smith/routing-map.md)
- **Fallback**: if primary methodology hits a blocker, smith re-routes to **<secondary>** with EVID linking the pivot rationale.

## Dispatch sequence

Numbered steps only for work that needs dispatch. Run steps in dependency order, but allow independently ready slices to proceed; a blocked slice does not freeze unrelated work without a concrete dependency or shared invariant. Reuse accepted inputs and applicable active artifacts.

1. **Step 1**
   - **Agent**: `<plugin>:<agent-name>` (e.g., `agents-pro:brief-intake`)
   - **Profile**: <A / B / C / C-coder / D>
   - **Produces**: <artifact-kind — brief / prd / rfc / adr / evid / code-diff / note>
   - **Why this position**: <one line — why this must come before step 2>

2. **Step 2**
   - **Agent**: `<plugin>:<agent-name>`
   - **Profile**: <A / B / C / C-coder / D>
   - **Produces**: <artifact-kind>
   - **Why this position**: <one line>

3. **Step 3**
   - **Agent**: `<plugin>:<agent-name>`
   - **Profile**: <A / B / C / C-coder / D>
   - **Produces**: <artifact-kind>
   - **Why this position**: <one line>

<Add steps 4..N as needed. Typical plan is 3-7 steps. If >10 steps, consider splitting into sub-plans.>

## Evidence requirements

Parseable checklist of criteria applicable to this requested result and governing policy. Do not make unrelated improvements or example artifacts prerequisites. Mark an item complete only after checking its evidence; guardian and activation gates apply only where required by policy and scope.

- [ ] **Applicable gate/artifact**: <required by this result or policy; state the acceptance condition and why it is a prerequisite>
- [ ] **Applicable decision**: <include only when a real decision is in scope; use the governing decision standard>
- [ ] **Applicable verification**: <independent or focused check required by policy and risk; name what it verifies>
- [ ] **Requested result**: <observable completion condition; do not treat completed process documents as proof of delivery>

## Risks

Bullet list. Each risk has a mitigation. If a risk has no mitigation, surface it as an open question, not a risk.

- **Risk**: <one-line risk statement>
  - **Mitigation**: <concrete action — agent, gate, or fallback that prevents it>
- **Risk**: <one-line risk statement>
  - **Mitigation**: <concrete action>
- **Risk**: <one-line risk statement>
  - **Mitigation**: <concrete action>

## Reversibility

<One paragraph. How to back out if this plan turns out wrong. Identify the **point of no return** (which step makes rollback expensive), the **rollback artifact** (which ADR/EVID supersedes if reverted), and the **escape hatch** (manual fix, supersede, or full revert). If the plan is irreversible by design, state that explicitly and cite the ADR that locks it in.>

## Hand-off back to orchestrator

Smith has produced a plan. Orchestrator should now:

1. **Confirm scope and authorization** — use the stated requested result and completion condition. Dispatch only within user authorization; if no explicit request or approval covers the action or sequence, obtain it. Approval to create or review a plan alone does not authorize its execution. One approval may cover the listed sequence; obtain fresh consent if a material change to scope, risk, commitment, outcome, or a claim change alters the Plan.
2. **Claim where required** — successfully refresh live claims rooted to `WORKSPACE_ROOT` before each affected dispatch; this read is not a lock. If refresh fails or is unknown, stop affected dispatch. If refreshed claims change the Plan, re-present it and obtain explicit consent before proceeding. The authorized claim owner claims the scoped artifact before work. A collision defers that work, not independent ready slices. Smith never claims.
3. **Dispatch and check** — dispatch only work required by the result and policy, after applicable gates pass. Verify applicable criteria; if a step fails, identify its blocker rather than restarting completed preparation.
4. **Before activation** — require applicable independent guardian PASS and `/methodology-check` for each applicable Profile A artifact after draft. Guardian reports a verdict; only the orchestrator activates.

Smith does NOT execute steps. Smith plans only when planning is requested or warranted; otherwise it may recommend the directly applicable bounded route without making Smith itself a gate. The orchestrator dispatches. Applicable independent gates, including any required ADI, remain in force.

---

## How to use this template

1. Invoke `/smith` when a real routing choice or requested plan requires it; routine bounded work may take a directly applicable route when policy permits.
2. Dispatch only within user authorization. If no explicit request or approval covers the action or sequence, obtain it; approval to create or review a plan alone does not authorize execution. One approval can cover the listed sequence, so do not prompt again for each step unless a material scope, risk, commitment, outcome, or claim change alters the Plan and requires renewed consent. Before each affected dispatch, successfully refresh rooted claims and let the authorized owner claim as required; if a changed request materially changes the goal, update the plan and obtain consent again.
3. Check applicable evidence and gates; before activation, require applicable guardian PASS and `/methodology-check` for each applicable Profile A draft. The orchestrator alone activates.
4. If a material requirement, authorization, risk or shared contract changes, revise the plan. Ordinary implementation choices within scope do not require a full reroute.
