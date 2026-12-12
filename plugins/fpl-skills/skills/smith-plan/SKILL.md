---
name: smith-plan
description: |
  Task-planning skill. Takes one specific task, classifies it against the installed 14-row routing map, and returns a concise route or structured Plan as useful. It invokes the `smith` planning agent once; it never creates or mutates ForgePlan artifacts, executes the Plan, or dispatches its recommended agents.

  Triggers: "smith plan", "/smith-plan", "спланируй задачу", "plan this task", "how should we approach", "как подойти к задаче"
origin: forgeplan
---

# /smith-plan — per-task structured plan

You take ONE specific task from the user, apply the canonical 14-context routing map, and return either a concise route or an eight-section Markdown Plan using `templates/smith-plan.md` when planning adds value. A Plan is a conversation hand-off, not a ForgePlan artifact; it recommends agents and records evidence, risks, and reversibility without dispatching anyone.

`/smith-plan` is the per-task entrypoint: use it when the task is named. `/smith` handles broad status/routing, and `/smith-bootstrap` handles confirmed greenfield onboarding. The skill returns a Plan; the orchestrator alone may persist it after explicit user request. `/smith-plan` does not dispatch the planned agents.

Foundation: EPIC-002 (smith master-orchestrator) + CLAUDE.md «4-layer pipeline S10→S13». Routing brain: `plugins/fpl-skills/skills/smith/routing-map.md` (14 rows). Output format: `plugins/fpl-skills/templates/smith-plan.md`.

---

## Чтение ресурсов установленного пакета

Отталкивайтесь от реального файлового пути загруженного `SKILL.md`, после
разрешения symlink, а не от cwd проекта или строки `skill://smith-plan`.
Корень установленного `fpl-skills` находится на два каталога выше.

| Ресурс | Файловый путь относительно этого `SKILL.md` |
|---|---|
| Шаблон Plan | [../../templates/smith-plan.md](../../templates/smith-plan.md) |
| Шаблон выбора methodology | [../../templates/routing-decision.md](../../templates/routing-decision.md) |
| Routing map | [../smith/routing-map.md](../smith/routing-map.md) |
| Playbooks | [../smith/sections/](../smith/sections/) |

Разрешайте ссылки в абсолютные файловые пути и читайте обычным Read.
Переход за пределы skill через `../` в host-specific URI не используйте.
Установка должна сохранять общий `templates/` плагина; фиксированный cache path
и `${CLAUDE_PLUGIN_ROOT}` не требуются. В dispatch ниже подставляйте уже
разрешённые пути или содержимое шаблона, а не только его относительное имя.

## When to invoke

- **User has a specific task in mind** — "refactor the auth module", "audit our API gateway for OWASP issues", "fix the checkout race condition", "ship a fresh billing microservice". The task is named, the playbook is not.
- **Task is non-trivial (Standard+ depth)** — genuinely tactical fixes can use the compact Row 5 recommendation instead of a full Plan. Route by the actual work and applicable policy, not by an arbitrary dispatch-count threshold.
- A material methodology choice remains unresolved and the user wants a task-specific recommendation. Harmless overlap or an already-known route does not justify another planning pass.
- Use `/smith-plan` before `/forge-cycle` only when the user requests routing or a material route choice remains; do not add a preparation pass where the route is clear and policy requires none.
- **When `/autorun` needs a plan** — choose `/smith` for broad status/routing or `/smith-plan` for a named task, never invoke both for the same start.

Do NOT invoke `/smith-plan` for:

- **Read-only answers, non-project tasks, and low-risk bounded edits** that do not require independent review by policy — respond directly or do a focused check without an artifact/ticket. If Row 5 is explicitly requested or required, retain `coder` → `code-reviewer`.
- A session-start status report — use `/smith` status mode; `/smith-bootstrap` is for confirmed greenfield onboarding.
- A standing routing question without a concrete task — that is `/smith-routing` or a direct routing-map.md read.
- Activating or executing the Plan — that is the orchestrator's job after `/smith-plan` returns.

---

## Input contract

The task can be supplied by the user or the calling orchestrator. Use the actual request and available
project context; do not impose a minimum word count when the intent is clear. Ask only for information
that materially changes the route or execution constraints.

Optional context includes deadlines, stakeholders, affected artifacts, and an explicitly requested
methodology. Treat a preferred method as a user constraint: apply its full phases and gates when
requested and relevant; if it conflicts materially with the task or policy, explain the conflict and
ask a focused question rather than silently replacing it.

If the task's intent is unclear, ask only the focused question needed to identify the action,
affected surface, or material constraint.

---

## Procedure

### Step 1 — Parse the task description

Extract three tokens:

- **Verb** — the main action: refactor / audit / fix / ship / migrate / build / decide / discover / cleanup.
- **Object** — the thing being acted on: auth module / API gateway / payment service / etc.
- **Qualifier** — severity, scope, or constraint: production / typo / legacy / new / from scratch / under outage / etc.

Record these in a 3-line block before doing anything else. Verbs are the primary classifier signal in Step 3.

If the request is a read-only question, non-project task, or low-risk bounded edit without a
policy-mandated independent-review requirement, answer directly or perform a focused check rather
than producing a routed Plan. Do not create a ticket or artifact. Preserve the Row 5 `coder` →
`code-reviewer` sequence whenever that route is explicitly requested or required. Identify whether
the response is a status snapshot, routing explanation, compact recommendation, or conversational
Plan; do not imply persistence or authorization to dispatch. Reuse the current snapshot and valid
prior outputs; repeat preparation only when a material change or uncovered requirement warrants it.

### Step 2 — Capture rooted project state

Resolve absolute `WORKSPACE_ROOT` from the selected project and verify it against the host project
context; do not infer it from unverified cwd. Capture one compact rooted snapshot: ForgePlan startup root/initialization and health, plus the
board entries and dependency, claim, stale-validity, anomaly, git, or optional Hindsight context
that bears on this task. Use broad board summaries only when the user asks for general orientation.
Hindsight is optional and may be read only when configured and enabled for the selected project.

Use `workspace=WORKSPACE_ROOT` where supported. `forgeplan_health`, `forgeplan_stale`, and
`forgeplan_blindspots` lack that argument: verify ForgePlan startup-root equality or obtain a rooted
equivalent; otherwise report unavailable. Errors are unknown, not empty/greenfield/healthy. Stale
means expired `valid_until`; `stuck_draft` is an anomaly, not an age count. Never fabricate a
14-day count.

In an initialized workspace, require successful rooted health and board reads before planning.
Confirmed absent initialization plus existing code is Row 2 brownfield; only confirmed absent
initialization and no existing product code is greenfield. Failed reads establish neither.
Preserve only task-relevant checks: active pipeline, overlapping drafts/blocked items, relevant
prior attempts from optional recall, and git state. Reuse applicable active SPEC/ADR/RFC artifacts
and matching gate evidence only after checking scope, revision, dependencies, and required coverage.
Missing, stale, or mismatched evidence repeats only its affected gate. A dependency blocks only
the work that depends on it; do not repeat preparation when state and required coverage are unchanged.


### Step 3 — Classify against the full routing map

Apply task signals against the installed routing map's authoritative 14 rows; the heuristics below
are aids, not a substitute. Select one primary row. Preserve compatible secondary methods and ask
only when ambiguity materially changes scope, risk, order, or authority. For Rows 13 and 14, use
their matching sections when present. Follow an explicitly requested full methodology through all
applicable phases and gates.

### Step 4 — Read the verified row and playbook

Resolve the routing map, selected section, and shared plan template through the installed
`skill://smith-plan` package paths above. Read the full selected row and matching playbook when
needed. For a specific task, pass the row, relevant playbook, and only project-state details that
bear on this task. If the user asks for the full methodology, preserve all of its applicable phases,
gates, and prerequisites rather than compacting the route.
### Step 5 — Dispatch the `smith` agent

Pass the compact snapshot, verified absolute root, task tokens, resolved absolute template path,
and the verified context row with its full routing-map row and matching section content. Smith
applies that supplied row without re-classifying or re-reading it; if no verified row is supplied,
Smith classifies from the installed routing map. It reuses other successful reads and fetches only
missing or changed data.

```
Task(subagent_type="agents-pro:smith",
     prompt="<task, verb/object/qualifier, user context, WORKSPACE_ROOT, verified ForgePlan startup root, current snapshot including read errors, resolved absolute template path, verified context row with full routing-map row and matching section content. Apply supplied row without re-classifying/re-reading it; if no verified row is supplied, classify from the installed routing map. Reuse successful reads; require health + board in initialized workspaces; return one 8-section template Plan or applicable tactical/ask-back outcome. Orchestrator refreshes claims before each affected dispatch and fails closed if unknown.>")
```

Standalone or invalid-snapshot invocations independently verify the intended root before rooted reads.


### Step 6 — Receive smith's response

Smith returns the shared template's **eight sections** when a task Plan is useful: header table,
Context, Methodology routing decision, Dispatch sequence, Evidence requirements, Risks,
Reversibility, and Hand-off. A direct answer, educational explanation, status snapshot, or compact
recommendation is not an incomplete Plan. Evidence requirements remain a parseable checklist.
Propagate ambiguity sentinels without inventing an answer. Do not repeat this preparation or
request another Plan unless state changed, a required output/gate is missing, or the user changes scope.


### Step 7 — Return the appropriate response

For a planned task, output smith's filled template and a concise orchestrator-friendly preamble. For an applicable compact route or unresolved material ambiguity, preserve that response instead of forcing an eight-section Plan. A Plan is not persisted unless the user explicitly requests persistence and an authorized orchestrator agrees to do so.


> «Classified task as **<NN>-<context>**. Primary methodology: **<name>** (`routing-map.md` row <NN>). Dispatch sequence has **<N>** steps; first agent: **<agent-name>**. Read the Plan below, then confirm to dispatch or revise.»

After rendering, state that planning did not authorize execution and obtain explicit consent before
any dispatch. Immediately before each affected dispatch, the orchestrator must successfully refresh
claims rooted to `WORKSPACE_ROOT`; stop if unknown, route around live holders, and re-present/re-consent
if changed state changes the Plan. `run all` waives per-step pauses only, not consent, gates, or claim
refresh. Only the orchestrator activates after applicable independent guardian PASS; guardian never
activates. Recommend `/methodology-check` for each applicable Profile A artifact after draft and
before activation.


---

## Classification heuristics

Verb + qualifier signals → routing-map row. Pick one primary row; use the cases below as cues,
not automatic decomposition or escalation. Ask a focused question only when unresolved ambiguity
materially changes scope, risk, order, or authority. Keep compatible methods secondary when harmless.

| Signal | Context (routing-map row) |
|---|---|
| "from scratch" + no `.git` history / fresh repo | **01 greenfield** |
| "new project" / "bootstrap" / "ship a new service" (no existing system) | **01 greenfield** |
| "migrate legacy" / "modernise the monolith" / existing undocumented codebase | **02 brownfield** |
| "we just took over this repo" / "discover the existing system" | **02 brownfield** |
| "add feature X" / "new endpoint" + active PRD pipeline OR mature service | **03 feature** |
| "ship a feature" (existing service context) | **03 feature** |
| "fix bug" + Severity P0/P1 / "production bug" / "race condition" | **04 bug-fix-prod** |
| "fix typo" / "broken link" / "off-by-one" / "trivial" | **05 bug-fix-trivial** |
| "refactor X" / "clean up the code" / no behaviour change intended | **06 refactor** |
| "should we use X or Y" / "architectural choice" / "we need to decide" | **07 adr-decision** |
| "security audit" / "OWASP" / "STRIDE" / "secure this surface" | **08 security-audit** |
| "perf regression" / "slow" / "latency spike" / "DORA review" | **09 perf-audit** |
| "user research" / "discovery" / "JTBD" / "what should we build" | **10 pdlc-discovery** |
| "tech debt" / "cleanup sprint" / "pay down debt" / "DORA stability" | **11 tech-debt** |
| "outage" / "production down" / "live incident" / "SEV-1" | **12 incident** |

**Tie-breakers** (when two rows score equally):

- "refactor while migrating" → 06 (refactor) when the work preserves behaviour; 02 (brownfield) when it changes system seams or introduces bounded contexts. Ask only if that distinction materially changes scope, risk, order, or authority; do not decompose automatically.
- "bug in greenfield project" → 04 or 05 by severity, NOT 01 (greenfield is "first ever code"; if code exists, the bug rules win).
- "audit + fix" → choose the row for the requested work and applicable policy. Audit findings can inform the fix; do not require a second Plan or reroute unless a material scope, risk, ownership, or gate change makes a separate task necessary.
- Higher-risk row may resolve a real tie (e.g. 02 brownfield > 01 greenfield; 08 security > 03 feature); otherwise retain one primary row and keep compatible methods secondary, as in `smith` agent's routing map.

---

## Output contract

For a planned task, return the shared template's eight sections, including Reversibility and the
parseable Evidence checklist. Compact routes and focused clarification remain valid responses.
This is conversational output, not a ForgePlan artifact; persistence requires a separate explicit
user request and an authorized orchestrator action. On an incomplete Plan, request only the missing section using the same snapshot; do not
repeat successful state reads.


---

## Hand-off

The skill returns the Plan and stops; it does not dispatch Plan agents or create ForgePlan artifacts.
Planning consent is not execution consent. The orchestrator obtains explicit user consent before
execution. Before each affected dispatch, successfully refresh claims rooted to `WORKSPACE_ROOT`;
stop if unknown, route around live holders, and re-present/re-consent if claim changes alter the
Plan. No handoff or copy-paste command bypasses these checks. If Smith returned `NEED_USER_INPUT`,
propagate it and wait for the user's answer.

---

## Hard rules

1. **Never dispatch agents from the Plan directly.** The skill recommends; the orchestrator (or the human running the orchestrator) dispatches. This separation enforces ML-12 (ADI before action) and preserves smith's read-mostly contract.
2. **Use real marketplace agents.** Verify every recommended agent exists in the marketplace. The canonical routing-map row itself is sufficient evidence for agents explicitly named there, including Row 13's TDD master and Row 14's CANVAS coordinator, even if they are absent from its Agent index. Do not invent agents or shorten their names.
3. **When contexts overlap, distinguish harmless overlap from a material tie.** Keep one primary row and retain compatible secondary methods. Ask with `<<NEED_USER_INPUT>>` only if the unresolved choice changes scope, risk, order, or authority; never claim a routing-decision artifact was created.
4. **Always cite the routing-map row by number.** The Plan's `## Methodology routing decision` section MUST include a line like «Picked from `routing-map.md` row **<NN>** — <context-name>». Without the citation, the methodology choice is unverifiable.
5. **The "Why this methodology" rationale section is MANDATORY** in the Plan — not optional. One sentence linking task signals to the row's selection criteria. Skipping it makes the Plan look like a vending-machine output and erodes orchestrator trust.
6. **Tactical-depth tasks (row 05) bypass `/smith-plan`.** Recommend the one-line fast path to `agents-core:coder`, then `agents-core:code-reviewer`; do not render the full template. This is a recommendation, not dispatch consent. The orchestrator obtains explicit consent and successfully refreshes any affected claims before dispatch, failing closed if the refresh is unknown.
7. **Read-mostly contract** — the skill MUST NOT call `forgeplan_new`, `forgeplan_update`, `forgeplan_link`, or `forgeplan_activate`. Persistence is recommended-to-orchestrator only.

---

## Failure modes

| Failure mode | Response |
|---|---|
| **Missing material task detail** | Ask only the focused question needed to distinguish routes or satisfy a prerequisite. Do not reject a clear task merely because it is short, or ask unrelated boilerplate questions. |
| **Material routing ambiguity** | Ask a focused question via `<<NEED_USER_INPUT>>` only when the unresolved choice changes scope, risk, order, or authority. Keep harmless overlap under one primary row and note compatible secondary methods. Do not claim to create or persist a routing-decision artifact. |
| **Task contains distinct work items** | Split only when the items need different owners, gates, or sequencing. Recommend a suitable decomposition step and plan each material workstream; do not treat compatible methods or harmless overlap as separate tasks. |
| **smith agent returns NEED_USER_INPUT sentinel** | Propagate verbatim. Do NOT invent an answer on smith's behalf. The user (or orchestrator at next user-turn) breaks the ambiguity, then re-invokes `/smith-plan`. |
| **Health or board read unavailable** | In an initialized workspace, stop without producing a Plan. Report the actual failed/partial read as unknown; do not treat it as empty, healthy, or greenfield. Optional memory/git failures may be noted while continuing with valid health and board. |

---

## Examples

### Example A — Refactor

**User**: «Refactor the auth module to use OAuth2 instead of session cookies.»

Use canonical Row 6's full dispatch and evidence contract. Preserve its pre- and post-refactor
`architect-reviewer` gates. Follow native C4 rules: require native delivery only for decisions
spanning at least three modules when the author has not supplied a suitable current delivery;
never model twice.

### Example B — Security audit

**User**: «Audit our API gateway for security issues before the Q3 release.»

Use canonical Row 8's full security-review sequence and evidence requirements.

### Example C — Greenfield ship

**User**: «Ship a fresh payment microservice from scratch — no existing code, picking the stack from zero.»

Use canonical Row 1. Start with `agents-bmad:bmad-orchestrator`; do not dispatch coding before
the independent Implementation-Readiness gate passes.

**Shared dispatch invariants**: `research-analyst` is Profile C and returns synthesis to the
orchestrator; it does not create artifacts. Use the canonical row's stated gates and evidence.

---

## Integration

- `plugins/agents-pro/agents/smith.md` — the single planning agent invoked in Step 5; it receives the verified row/playbook and rooted snapshot, and returns a Plan or sentinel.
- `plugins/fpl-skills/skills/smith/routing-map.md` — single source of truth for all 14 contexts, methodology, and canonical dispatch rows.
- `plugins/fpl-skills/skills/smith/sections/NN-*.md` — matching playbooks, including `13-tdd-first.md` and `14-design-system.md`; read and pass the selected content in Step 4.
- `plugins/fpl-skills/templates/smith-plan.md` — authoritative eight-section output contract.
- `plugins/fpl-skills/templates/routing-decision.md` — ambiguity response template; no direct ForgePlan artifact creation.
- **Sibling skills**: `/smith` is the umbrella router; `/smith-bootstrap` handles confirmed greenfield; `/smith-routing` is educational.
- **Downstream consumers**: `/forge-cycle` and `/autorun` consume a Plan; autorun chooses `/smith` for broad routing or `/smith-plan` for a named task, never both. `agents-pro:guardian` checks the Evidence list and never activates.

---

## References

- **EPIC-002** — smith master-orchestrator initiative. Wave 1 produced the routing-map + sections + smith agent + templates; Wave 2 (this skill is part of Wave 2-B3) produces the four entrypoint skills.
- **`routing-map.md`** — `plugins/fpl-skills/skills/smith/routing-map.md`; 14 contexts and methodology guidance.
- **CLAUDE.md «4-Layer Pipeline (S10→S13)»** — methodology conveyor: FPF / BMAD / OpenSpec / Forgeplan + C4 architecture extension. Evidence requirements in the Plan derive from these layers.
- **CLAUDE.md «BMAD adversarial review discipline» + «FPF ADI discipline»** — define the EVID quality bar smith and `/smith-plan` enforce in Step 6.
- **`templates/smith-plan.md`** — the 8-section template the skill fills.
- **`templates/routing-decision.md`** — the mini-ADR template used on ambiguity.
- **ML-12 (mental model)** — ADI before action; do not dispatch sub-agents until investigation has survived empirical test. `/smith-plan` is the institutional embodiment of ML-12 at the per-task level.
- **BMAD-METHOD** — https://github.com/bmad-code-org/BMAD-METHOD (inspiration for smith's master-orchestrator role).
- **GitHub Spec Kit** — https://github.com/github/spec-kit (cited by row 01 greenfield).
- **SPARC** — https://github.com/ruvnet/sparc (cited by row 03 feature).
- **RIPER-5** — https://github.com/johnpeterman72/CursorRIPER (cited by row 04 bug-fix-prod).
