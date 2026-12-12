---
name: do
description: 'Meta-orchestrator — takes a natural-language task, classifies it (research / docs / feature / review / bug / refactor / status), builds a pipeline from other skills (research → write-doc → wave-sprint → audit), shows the plan, and executes with approval checkpoints. Use when the user wants "do X" without naming a specific skill. **MCP-first by delegation** (per PRD-022 Tier B): does not call forgeplan directly — delegates to sub-skills (research, refine, sprint, audit, briefing) that are themselves MCP-first with CLI fallback; the orchestration layer is forgeplan-agnostic. Triggers (EN/RU) — "do X", "implement and document", "research and write RFC", "сделай", "разберись и реализуй", "проведи ревью ветки", "/do".'
origin: forgeplan
---

# Task Orchestrator

A "meta-command": takes any task phrasing and assembles a pipeline from other
skills. Doesn't do the work itself — delegates. Goal: remove the mental overhead
of "which skill do I call?"; the user says *what*, the orchestrator decides *how*.

---

## Project context (load only what the selected task needs)

`/do` routes requests to an appropriate existing skill or a small pipeline. Read configuration sources only when they materially inform the requested work:

- `@docs/agents/paths.md` — relevant when a task needs locating project artifacts
- `@docs/agents/build-config.md` — relevant when a task needs build/test/lint commands
- `@docs/agents/issue-tracker.md` — relevant when the task uses the configured tracker
- `@CONTEXT.md` — relevant when domain terms need clarification

Do not make checking for these files, searching TODOs, recalling memory, or broad source discovery mandatory for a simple question or bounded request. If the task needs context, inspect the smallest relevant sources first; reuse sufficient current results instead of repeating searches or MCP calls.
---

## When to use

- User described a task in one sentence and didn't name a specific skill.
- The task obviously needs multiple steps (research + RFC, research + sprint + audit, etc.).
- User said: "сделай", "разберись", "проведи ревью", "реализуй и задокументируй".

## When NOT to use

- A specific skill clearly fits and the user named it — call it directly.
- Trivial task (read file, fix typo) — don't orchestrate, just do it.
- Single-shot research / single-shot audit — call the skill directly.

---

## Workflow

### Phase 1: UNDERSTAND — classify and route

Parse `$ARGUMENTS` into the requested outcome, scope, risk, and any named skill or workflow. Route to the smallest sufficient path:

| Category | Signals | Default route |
|---|---|---|
| **research** | "разберись", "изучи", "что есть", "сравни" | Focused research → report; parallelize only when sources/domains are independent and volume warrants it |
| **documentation** | "напиши RFC", "сделай guide", "доку", "ADR" | Correct documentation workflow; research only where needed |
| **feature** | "добавь", "реализуй", "implement" | Existing plan/spec workflow or focused plan → implementation; team only for useful independent work |
| **review** | "ревью", "review", "проверь код", "аудит" | Required audit/review workflow, preserving its full scope, reviewer count, and independent gates |
| **bug** | "баг", "не работает", "сломалось" | Diagnose to the level needed; use parallel hypotheses only when competing explanations justify it |
| **refactor** | "рефакторинг", "refactor", "migrate" | Relevant plan and implementation workflow; parallelize only disjoint work |
| **analysis** | "анализ", "gap analysis", "state of" | Focused analysis → report |
| **status** | "статус", "что сделано", "прогресс" | Focused status lookup → report; no fixed number of agents |
| **simple / bounded** | Direct question, one-file task, clear single operation | Answer or perform directly; no pipeline, broad discovery, or team by default |

Multiple outcomes may combine when the user requested them (for example, feature + documentation). A named skill or explicit workflow takes precedence over this default routing.

### Phase 2: CLARIFY ONLY CONSEQUENTIAL AMBIGUITY

Ask one focused question only when the ambiguity changes scope, risk, authorization, deliverable, or the workflow's required gates. Otherwise state a minimal reasonable interpretation and proceed. Never ask the user to select among routine process options that can be resolved from the request and available context.

### Phase 3: SELECT CAPABILITIES AND PLAN

For each needed operation, select only the tools/capabilities required, appropriate to the task, role/profile, and explicit authorization. Tool availability is not authorization. Check capability availability only when the selected route needs a capability; do not inventory tools for direct tasks.

- **Absent**: capability is not exposed. **Unavailable**: exposed but currently unusable. **Denied**: authorization or policy refused it. Report the observed state accurately.
- Never bypass a denial through a different tool, CLI, identity, MCP server, or workflow. Escalate to the authorized owner; proceed with other independently authorized work where possible.
- Avoid duplicate MCP calls and repeated reads/searches when a sufficient current result already exists. Do not retry a successful call merely for reassurance.
- Preserve explicit workflow requirements: full audits stay full, minimum independent reviewers remain, and approval/security gates are not weakened by adaptive routing. If required capabilities or authorization are missing, stop that gated action and escalate rather than substituting a weaker process.

Build a visible plan only for material multi-step work, consequential approval boundaries, or when the user requested a plan. Show the outcome, necessary steps, relevant approval gates, and any required team; do not force a pipeline-approval question for a simple request. Obtain approval where the selected workflow or user authorization requires it.

For implementation, include the project's applicable hard constraints (for example, relevant `CLAUDE.md` / `AGENTS.md` rules) before assigning work. Give each delegate a bounded task, required context, acceptance criteria, role-appropriate authorized capabilities, verification expectations, and exclusive file ownership. Parallelize only independent work; simple questions and serial tasks do not require a team.

### Phase 4: EXECUTE AND HAND OFF

Before any redispatch after an interrupted parent run, reconcile live attempts and
claims, the run journal, and every expected output in the authorized checkout. Verify
current proof against the required acceptance criteria; completed and verified units
stay closed, while an inaccessible or otherwise unknown unit stays blocked. Do not
redispatch an author for that unit unless inspection confirms missing work or an actual
defect requiring a repair. Redispatch only that isolated unit when the host supports
it; never replay a whole author batch or launch a duplicate while an attempt or claim is
live. The authorized claim owner retains, renews, releases or explicitly reassigns the
claim. Then follow the applicable workflow's detailed recovery section; for its own
agent-failure handling, use **Error handling → Team agent fails** below.

Run only the selected steps. Give delegates only authorized outstanding work, distinguishing missing output, repairs and pending independent review. Identify results to preserve and blockers. Pass concise, relevant summaries rather than raw tool output. Report observed results at each required gate; never invent completion or skip a requirement.

---

## Pipeline Templates

### Template A: FOCUSED RESEARCH → REPORT

**For**: "разберись", "изучи", "what's the status", "сравни"

```
1. Research only the sources/domains needed. Delegate in parallel only when independent exploration materially helps.
2. Synthesize evidence, gaps, and conflicts; verify unique consequential claims.
3. Deliver the requested report. Save memory only when requested or required by an authorized workflow.
```

### Template B: RESEARCH → WRITE-DOC (when needed)

**For**: "write RFC", "make a guide", "report"

```
1. Research only what the requested document requires.
2. Select the correct document type and use [`rfc`](../rfc/SKILL.md) as a format/authoring reference. For this pre-approval stage, prepare the complete draft in the response or transient working context only; do not invoke any RFC persistence operation (`forgeplan_new`, `forgeplan_update`, CLI create/update, or file write).
3. Present the full draft and obtain explicit user approval to approve, edit, or reject it. Only after approval, invoke the RFC workflow to persist the approved draft, using its MCP-first route and subsequent required validation/linking steps.
```

### Template C: PLAN → IMPLEMENT (when requested)

**For**: "add", "implement", "реализуй"

```
1. Read the applicable spec/plan and only the implementation context it needs.
2. Select the suitable route: [`sprint`](../sprint/SKILL.md) when multiple independent tasks merit waves; otherwise the appropriate direct/specialist workflow. Do not start implementation or dispatch workers during route selection.
3. Show the implementation plan, file ownership, dependencies, and constraints; obtain explicit user approval before implementation or dispatching a development team.
4. Only after approval, execute the approved route: implement directly or dispatch the approved bounded tasks to the selected workflow.
5. After implementation, present the actual diff summary and verification results and obtain explicit user approval at the final review checkpoint before closing the material pipeline.
6. Add docs or update artifacts only when requested, required, and authorized.
```

### Template D: FULL AUDIT (code review)

**For**: "ревью", "review", "аудит"

```
1. Establish the full requested review scope and the appropriate audit targets.
2. Delegate to [`audit`](../audit/SKILL.md) with its full required reviewer count (4-6 agents) and independent verification; do not reduce scope or headcount through adaptive routing.
3. Cross-validate and prioritize Critical > High > Medium > Low findings.
4. Deliver the complete requested audit report. Persist findings only when required and authorized.
```

### Template E: BUG INVESTIGATION

**For**: "bug", "doesn't work", "investigate"

```
1. Inspect the reported behavior and the smallest relevant evidence. Read known-issue sources or memory only when relevant and accessible.
2. Test competing hypotheses in parallel only when doing so is useful and authorized; otherwise diagnose serially.
3. Confirm the root cause, then use the appropriate fix/test workflow. Documentation or memory updates are conditional on scope and authorization.
```

### Template F: LIGHTWEIGHT STATUS CHECK

**For**: "status", "what's done", "progress"

Check the relevant status source directly and report what it shows. Use parallel lookup only if independent sources genuinely need checking; do not spawn a fixed number of agents or search TODO, code, and memory by default.

---

## Decision Logic (template selection)

Combine templates only for outcomes the user requested. Use the smallest sufficient route, with the explicit audit and security gates above preserved. A simple, direct request uses no template pipeline.

If a consequential ambiguity remains, ask a focused question about the outcome or scope. Do not ask the user to choose routine implementation mechanics or an agent count.

---

## Approval Checkpoints

For every **material multi-step pipeline**, `/do` must pause and obtain explicit user approval at the checkpoints that apply to its selected steps. This is `/do`'s own requirement, even when a delegated skill does not independently require the same pause:

| Checkpoint | When | What we show |
|---|---|---|
| **Pipeline approval** | Before executing any material multi-step pipeline | Proposed steps, outcome, required tools/team, and approval points |
| **Research review** | After a research step and before proceeding | Summary findings, gaps, and whether to continue |
| **Draft review** | Before any RFC/guide/document draft is persisted; first prepare a no-write draft, then show the full draft | Approve, edit, or reject; persist only after explicit approval |
| **Implementation plan** | Before any implementation or development-team dispatch | Plan, file ownership, dependencies, acceptance criteria |
| **Final review** | After implementation and verification, before closing the pipeline | Actual diff summary, checks/results, and remaining gaps |

Wait for the user's explicit answer at each applicable checkpoint. "Yes"/"давай" continues; "stop" aborts; "change X" adjusts and retries that step. A request to skip one checkpoint does not waive later checkpoints. The simple/direct exemption is separate: answer or perform a genuinely simple, bounded, single-step request directly without inventing a material pipeline or asking pipeline-approval questions. Any approval or authorization still required for the direct action itself remains in force.

Never treat approval as granted for an action that was denied. Stop the denied operation and escalate to the authorized owner; do not route around the denial.

## Context passing between steps

- Pass concise, relevant summaries and enough provenance to verify consequential claims; avoid dumping raw output.
- Reuse existing current results rather than repeating reads, searches, or MCP calls.
- Save intermediate files only when the task needs durable handoff or the selected workflow requires them; do not create reports or retain memory by default.

---

## Error handling

| Situation | Action |
|---|---|
| Capability absent | State that it is not exposed; continue only through an authorized, suitable alternative. |
| Capability unavailable | State the observed failure; retry only if safe and permitted, otherwise escalate or report the blocked step. |
| Operation denied | Stop that operation. Never retry through another tool, CLI, identity, MCP server, or workflow; escalate to the authorized owner. |
| Team agent or review dispatch fails | Reconcile attempt IDs, claims, journal and expected outputs before replacement. Wait for live attempts and block unknowns, including failed inspections. Preserve verified and integrated work; independently verify unverified outputs. Resume only isolated outstanding units or reassign just those units. Retry authors only for confirmed gaps or repairs; recheck defects independently. Replace a missing reviewer, not the author. Report completed, unverified, missing, unknown and blocked work separately. Keep ownership intact and do not claim whole-run success while required work remains. |
| Research yields no evidence | Report the scope actually checked and the result; widen only if needed and authorized. |
| Draft rejected | Apply the requested feedback within the authorized scope. |
| Verification fails | Report the exact failure; fix only when assigned and authorized, then rerun the relevant check. |
| Pipeline delayed or blocked | Report the blocker and affected step; do not silently skip a required gate. |

---

## Integration with related skills

The orchestrator doesn't implement logic itself — it delegates:

| Step | Delegates to | How |
|---|---|---|
| RESEARCH | [`research`](../research/SKILL.md) | Focused scope; parallel coverage only when warranted |
| WRITE-DOC | [`rfc`](../rfc/SKILL.md) | RFC format and lifecycle as required |
| PLAN+EXECUTE | [`sprint`](../sprint/SKILL.md) | Only for suitable multi-task parallel work |
| BUILD from existing plan | [`build`](../build/SKILL.md) | IMPLEMENTATION-PLAN-driven |
| REVIEW / AUDIT | [`audit`](../audit/SKILL.md) | Full audit; 4-6 reviewers and independent gates |
| TEAM ops | [`team`](../team/SKILL.md) | Adaptive routing and authorized capabilities |
| BRIEFING / RECALL | [`briefing`](../briefing/SKILL.md) / [`restore`](../restore/SKILL.md) | Only when requested or needed by the task |

---

## Examples

### "design webhooks v2 and write an RFC"

```
Categories: research + documentation
Pipeline, only if needed: inspect relevant requirements → prepare a full no-write RFC draft → show the draft and wait for explicit approval → only then invoke [`rfc`](../rfc/SKILL.md) persistence and its MCP-first validation/linking workflow
Before approval, do not call RFC create/update tools or CLI commands and do not write the draft to a file.
```

### "what's the status on SSO SAML?"

```
Categories: status
Template: F
Read the relevant status source and report it. No team or broad discovery unless independent sources need checking.
```

### "add SCIM provisioning — full cycle"

```
Categories: feature + documentation
Template: C + B
Use existing spec/plan and relevant implementation context. Use [`sprint`](../sprint/SKILL.md) only if parallel work is useful; preserve its approval, ownership, test, and review requirements. For the requested guide, follow Template B: draft without writes, obtain explicit approval, then invoke [`rfc`](../rfc/SKILL.md) to persist and complete its MCP-first validation/linking workflow.
```

### "security review of the current branch"

```
Categories: review
Template: D — full audit
Review the full requested branch scope through [`audit`](../audit/SKILL.md), retaining all 4-6 reviewers and independent verification. Deliver the complete findings; no memory or issue-file updates unless required and authorized.
```

---

## Tips

1. Be specific about the requested outcome.
2. Keep the route proportionate to the work; direct questions and simple tasks need no team.
3. Use only task-needed tools and relevant context, respecting role boundaries and explicit authorization.
4. Reuse sufficient current results; avoid duplicate searches and MCP calls.
5. Preserve every explicit audit, verification, approval, and escalation gate.

---

## Related skills

- [`research`](../research/SKILL.md) — focused research when needed.
- [`rfc`](../rfc/SKILL.md) — write-doc step.
- [`sprint`](../sprint/SKILL.md) — suitable multi-task implementation.
- [`build`](../build/SKILL.md) — when an IMPLEMENTATION-PLAN exists.
- [`audit`](../audit/SKILL.md) — full independent review.
- [`team`](../team/SKILL.md) — adaptive team coordination.
- [`restore`](../restore/SKILL.md) — context recovery when needed.
- [`briefing`](../briefing/SKILL.md) — task-tracker briefing when requested.

## Anti-patterns

- Do not force a pipeline, discovery pass, team, or approval checkpoint onto a simple request.
- Do not weaken explicit full-audit reviewer counts, independent checks, or escalation requirements.
- Do not use a capability beyond the caller/agent's authorization or route around a denial.
- Do not repeat successful reads, searches, or MCP calls for reassurance.
- Do not make memory retention or cleanup side effects mandatory when out of scope.

---

## Forgeplan integration

Use ForgePlan only when the requested work needs its artifact lifecycle. Do not probe integrations or invoke MCP merely because the user said "do".

If the user names a suitable skill, use that skill directly and honor its workflow. Do not route a named skill through `/forge-cycle` just to reach it.

When ForgePlan is needed, identify the available and authorized route once, using existing session/project context where sufficient. Prefer this order:

1. `/forge-cycle` when available and suitable for the requested full lifecycle, provided it can honor every applicable `/do` approval pause.
2. When `/forge-cycle` is absent, delegate to the appropriate MCP-first workflow skill (`research`, `rfc`, `sprint`, `audit`, or another task-matched skill) and let it execute its full delegated MCP route.
3. Use a CLI route only when the applicable delegated MCP workflow is absent or unavailable and the CLI operation is available and authorized.

| Observed state | Behaviour |
|---|---|
| Named suitable skill is available and authorized | Invoke it directly; preserve its complete workflow and gates, including `/do`'s applicable approval pauses. |
| `/forge-cycle` is available, suitable, and can honor `/do`'s pauses | Delegate to `/forge-cycle "<task>"`, explicitly carrying each applicable `/do` approval pause and waiting for user approval before crossing it. |
| `/forge-cycle` is available but cannot honor an applicable pause | Do not delegate the whole cycle. Delegate only bounded steps that can stop at the required gate, then return to `/do` for the user's approval before continuing. |
| `/forge-cycle` is absent; appropriate delegated MCP skill is available and authorized | Delegate to that skill for its full MCP-first route before considering CLI, while explicitly carrying applicable `/do` approval pauses. If it cannot pause, delegate only a bounded pre-gate step and resume through `/do` after approval. |
| Applicable MCP workflow is absent or unavailable; CLI is available and authorized | Use only the artifact operations required by scope and follow their lifecycle and approvals. Do not create a default pipeline for a simple request. |
| Required capability is absent or unavailable | Report the observed state; continue only independently authorized work, and escalate if a required gate is blocked. |
| An operation is denied | Stop that operation and escalate to the authorized owner. Do not try another tool, CLI, identity, MCP server, or workflow to achieve the denied effect. |

Never infer authorization from availability. A CLI fallback is valid only when the MCP route is genuinely absent or unavailable and the CLI is authorized; it must never evade a denial.

### Why `/do` differs from `/autorun`

- `/do` follows approval checkpoints required by the user or selected workflow; it does not pause at every phase by default.
- `/autorun` follows its own authorization and gate contract; `/do` must not use it to bypass a denied operation or required approval.

Use `/do` when interactive checkpoints are useful or required. Use `/autorun` only when its unattended workflow is explicitly appropriate and authorized.

### Want this orchestrated for you?

When `forgeplan-workflow` is installed, `/do` may delegate to `/forge-cycle` only
when it is suitable for the requested lifecycle and can honor every applicable approval
pause. Otherwise delegate only the bounded steps that can stop at the required gate.
Installation alone does not make delegation automatic. If it is not installed, tell the
user that `/forge-cycle` is unavailable; do not make installation a prerequisite for
using `/do`.

```
/plugin install forgeplan-workflow@ForgePlan-marketplace
/reload-plugins
```
