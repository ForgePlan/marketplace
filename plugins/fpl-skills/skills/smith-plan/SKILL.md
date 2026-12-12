---
name: smith-plan
description: |
  Task-planning skill. Takes one specific task, classifies it against the installed 14-row routing map, and renders the shared Plan template. It invokes the `smith` planning agent once; it never creates or mutates ForgePlan artifacts, executes the Plan, or dispatches its recommended agents.

  Triggers: "smith plan", "/smith-plan", "спланируй задачу", "plan this task", "how should we approach", "как подойти к задаче"
origin: forgeplan
---

# /smith-plan — per-task structured plan

You take ONE specific task from the user, classify it into the canonical 14-context routing map, dispatch the `smith` agent for a routing recommendation, and render an 8-section Plan via `templates/smith-plan.md`. The Plan is a **hand-off artifact** — it names which agents to dispatch in which order, what evidence each must produce, what risks to mitigate, and how to back out.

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
- **Task is non-trivial (Standard+ depth)** — Tactical-level fixes (one-line typos, README polish) skip `/smith-plan` and go straight to `coder` + `code-reviewer`. `/smith-plan`'s overhead only pays off when ≥3 dispatches are likely.
- **Multiple methodologies plausibly apply** — user wants the routing reasoning recorded, not just an answer. E.g., "is this RIPER-5 or just `/forge-cycle`?" → run `/smith-plan` to get the rationale written down.
- **Before invoking `/forge-cycle`** — `/smith-plan` chooses the methodology; `/forge-cycle` enforces it. Running them in this order is cheap insurance against the methodology being wrong.
- **When `/autorun` needs a plan** — choose `/smith` for broad status/routing or `/smith-plan` for a named task, never invoke both for the same start.

Do NOT invoke `/smith-plan` for:

- Tactical fixes (row 5 of routing-map) — process overhead exceeds the work.
- A session-start status report — use `/smith` status mode; `/smith-bootstrap` is for confirmed greenfield onboarding.
- A standing routing question without a concrete task — that is `/smith-routing` or a direct routing-map.md read.
- Activating or executing the Plan — that is the orchestrator's job after `/smith-plan` returns.

---

## Input contract

The user (or the orchestrator that invokes the skill) MUST provide:

1. **A task description** (1–3 sentences). Verbs are load-bearing: "refactor", "audit", "fix", "ship", "migrate", "discover", "decide between X and Y". The classifier extracts the verb + object + qualifier.

The user MAY additionally provide:

2. **Additional context** — constraints ("must ship by EOQ", "no downtime"), stakeholders ("payments team owns this surface"), affected artifacts ("supersedes ADR-005").
3. **A preferred methodology** — if the user has a hunch ("I think this is a BMAD job"), record it as the *initial hypothesis* but verify against routing-map before committing.

If the task description is missing or fewer than 5 words, do not guess: ask 3 clarifying questions (see Failure modes).

---

## Procedure

### Step 1 — Parse the task description

Extract three tokens:

- **Verb** — the main action: refactor / audit / fix / ship / migrate / build / decide / discover / cleanup.
- **Object** — the thing being acted on: auth module / API gateway / payment service / etc.
- **Qualifier** — severity, scope, or constraint: production / typo / legacy / new / from scratch / under outage / etc.

Record these in a 3-line block before doing anything else. Verbs are the primary classifier signal in Step 3.

### Step 2 — Capture rooted project state

Resolve absolute `WORKSPACE_ROOT` from the selected project and verify it against the host project
context; do not infer it from unverified cwd. Capture one compact rooted snapshot: ForgePlan
startup root/initialization, health, full board, blocked items, stale expired-validity items,
anomalies, blindspots, live claims, git, and optional Hindsight recall.

Use `workspace=WORKSPACE_ROOT` where supported. `forgeplan_health`, `forgeplan_stale`, and
`forgeplan_blindspots` lack that argument: verify ForgePlan startup-root equality or obtain a rooted
equivalent; otherwise report unavailable. Errors are unknown, not empty/greenfield/healthy. Stale
means expired `valid_until`; `stuck_draft` is an anomaly, not an age count. Never fabricate a
14-day count.

In an initialized workspace, require successful rooted health and board reads before planning.
Confirmed absent initialization plus existing code is Row 2 brownfield; only confirmed absent
initialization and no existing product code is greenfield. Failed reads establish neither.
Preserve the task-specific checks below: active pipeline, overlapping drafts/blocked items,
relevant prior attempts from optional recall, and git state.


### Step 3 — Classify against the full routing map

Apply task signals against the installed routing map's authoritative 14 rows; the heuristics below
are aids, not a substitute. Pick exactly one verified row. For Row 13, read `sections/13-tdd-first.md`;
for Row 14, read `sections/14-design-system.md`. If two rows genuinely tie, use the routing-decision
path rather than guessing.

### Step 4 — Read the verified row and playbook

Resolve the routing map, selected section, and shared plan template through the installed
`skill://smith-plan` package paths above. Read the full selected routing-map row and matching
section content for every row, including 13 and 14; pass both contents to Smith with the snapshot.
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

Smith returns the shared template's **eight sections**: header table, Context, Methodology routing
decision, Dispatch sequence, Evidence requirements, Risks, Reversibility, and Hand-off. Evidence
requirements remain a parseable checklist. Propagate ambiguity sentinels without inventing an
answer.


### Step 7 — Render the Plan to the user

Output smith's filled template verbatim, plus a one-paragraph orchestrator-friendly preamble:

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

Verb + qualifier signals → routing-map row. Pick exactly one; if two tie, escalate (see Failure modes).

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

- "refactor while migrating" → 06 (refactor) wins if behaviour-preserving; 02 (brownfield) wins if seams + new bounded contexts emerge. If genuinely both → decompose via `goal-planner` first (see Failure modes).
- "bug in greenfield project" → 04 or 05 by severity, NOT 01 (greenfield is "first ever code"; if code exists, the bug rules win).
- "audit + fix" → 08/09 wins for the audit phase; the fix phase reruns `/smith-plan` for a new context (often 06 refactor or 03 feature).
- Higher-risk row always wins on tie (e.g. 02 brownfield > 01 greenfield; 08 security > 03 feature). Same single-row rule as `smith` agent's `routing-map.md`.

---

## Output contract

The user receives the Plan using the shared template's eight sections, including Reversibility and
the parseable Evidence checklist, plus the recommended next action and optional persistence
guidance. On an incomplete Plan, request only the missing section using the same snapshot; do not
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
3. **When the task is ambiguous (2+ contexts plausible) — produce a routing-decision artifact, do NOT guess.** Use `plugins/fpl-skills/templates/routing-decision.md` and return that instead of a Plan. The user breaks the tie.
4. **Always cite the routing-map row by number.** The Plan's `## Methodology routing decision` section MUST include a line like «Picked from `routing-map.md` row **<NN>** — <context-name>». Without the citation, the methodology choice is unverifiable.
5. **The "Why this methodology" rationale section is MANDATORY** in the Plan — not optional. One sentence linking task signals to the row's selection criteria. Skipping it makes the Plan look like a vending-machine output and erodes orchestrator trust.
6. **Tactical-depth tasks (row 05) bypass `/smith-plan`.** Recommend the one-line fast path to `agents-core:coder`, then `agents-core:code-reviewer`; do not render the full template. This is a recommendation, not dispatch consent. The orchestrator obtains explicit consent and successfully refreshes any affected claims before dispatch, failing closed if the refresh is unknown.
7. **Read-mostly contract** — the skill MUST NOT call `forgeplan_new`, `forgeplan_update`, `forgeplan_link`, or `forgeplan_activate`. Persistence is recommended-to-orchestrator only.

---

## Failure modes

| Failure mode | Response |
|---|---|
| **Task description too vague** (<5 words OR no verb extractable) | Stop. Ask 3 clarifying questions: (1) What is the main action — refactor, ship, fix, audit, decide? (2) Which artifact / surface / module is affected? (3) Is this production-critical / has a deadline / depends on a specific outcome? Do NOT guess. |
| **Two contexts equally apply** | Do NOT pick one arbitrarily. Produce a routing-decision artifact via `plugins/fpl-skills/templates/routing-decision.md` listing both contexts as M1/M2, optionally M3 = «lightweight default». Return the routing-decision to the user for tie-breaking. Re-run `/smith-plan` after decision lands. |
| **Task spans 2+ contexts** (e.g., "refactor the auth module while migrating to OAuth2") | Decompose first. Recommend dispatching `agents-pro:goal-planner` to split the task into sub-tasks, then re-run `/smith-plan` per sub-task. Do NOT try to render a single multi-context Plan — that violates the single-row rule. |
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
