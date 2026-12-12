---
name: smith
description: |
  Master-orchestrator entry-point. Reads project state (forgeplan_health, memory_recall, git), classifies context (1 of 14: greenfield / brownfield / feature / bug-fix / refactor / decision / audit / discovery / tech-debt / incident), applies methodology routing matrix, returns a structured Plan and recommends specialist-agent dispatches. Calls the `smith` agent for the planning + the routing-map.md for the brain. Default behaviour: status + recommend next step. Sub-modes via args: `bootstrap` (greenfield onboarding), `plan <task>` (per-task plan), `routing` (educational walkthrough), `status` (current state only).

  Triggers: "smith", "/smith", "кузнец", "что дальше", "куда идём", "возьми управление", "scrum master", "master orchestrator", "captain mode", "оркеструй", "take charge"
origin: forgeplan
---

# /smith — master orchestrator entry-point

`/smith` is the strategic entry-point for the ForgePlan ecosystem. It inspects the current project
state, classifies the request against the 14-context routing matrix, and recommends a route and
specialist-agent sequence.

Smith is a planner, not an executor. It never dispatches planned agents or mutates ForgePlan
artifacts. The orchestrator obtains explicit user consent before execution, then dispatches one
agent at a time unless the user chooses `run all`; that choice waives per-step pauses only.

Foundation: EPIC-002 «Smith master-orchestrator + routing matrix» — Wave 1 (agent body + routing
map + sections + templates), Wave 2 (this entry-point skill + sub-skills).

---

## Чтение ресурсов установленного пакета

`templates/` ниже — общий каталог **плагина**, не подкаталог `skills/smith/`.
Возьмите фактический файловый путь загруженного `SKILL.md` из ответа loader и
разрешите symlink (`realpath`), включая загрузку через `.agents/skills/`.
От каталога этого файла `../..` ведёт в установленный корень `fpl-skills`.

| Ресурс | Файловый путь относительно этого `SKILL.md` |
|---|---|
| Шаблон Plan | [../../templates/smith-plan.md](../../templates/smith-plan.md) |
| Шаблон handoff | [../../templates/smith-handoff.md](../../templates/smith-handoff.md) |
| Полный набор шаблонов | [../../templates/SMITH-TEMPLATES.md](../../templates/SMITH-TEMPLATES.md) |
| Routing map | [routing-map.md](routing-map.md) |
| Playbooks | [sections/](sections/) |

Нормализуйте нужный путь и передайте **абсолютный файловый путь** обычному Read.
Не добавляйте `../..` к `skill://smith`: URI именованного skill не является
файловым путём к корню плагина. Не используйте cwd проекта, фиксированную версию
кеша или обязательную `${CLAUDE_PLUGIN_ROOT}`. Весь установленный пакет должен
содержать общий `templates/`; копия одного каталога skill его не заменяет.
В дочерний dispatch передавайте разрешённые пути или содержимое ресурсов,
а не неоднозначное `templates/smith-plan.md`.

## When to invoke

- At **session start** when the user is unsure what to do next — "что дальше?", "where are we?",
  "what's on the plate?".
- On a **fresh repo** (no `CLAUDE.md`, no `.git`, no `forgeplan` init) — `/smith` auto-routes to
  greenfield bootstrap.
- When a task is **non-trivial** and methodology routing matters — feature build, refactor,
  architecture decision, security audit, performance audit, live incident, tech-debt sprint.
- When existing `/forge-cycle` or `/autorun` **doesn't fit** the situation — e.g. a bug-fix
  workflow (RIPER-5 + 5 Whys) that the canonical Build-pipeline isn't shaped for, or an incident
  where ICS is the right primary methodology, not BMAD adversarial review.
- When the user **explicitly invokes** smith by name — "smith", "кузнец", "scrum master",
  "captain mode", "take charge", "оркеструй", "возьми управление".
- Before launching a **multi-sprint epic** where the team needs to agree on the methodology
  primary + dispatch order before any code is written.

Do NOT invoke `/smith` for:

- Tactical one-line fixes (typo, link rename) — just do them; smith is overhead for sub-Standard
  scope. The routing matrix Row 5 explicitly bypasses smith for trivial hotfixes.
- Executing a known dispatch — if you already know which agent to call (`adr-architect`,
  `specification`, `coder`), call it directly. Smith picks WHICH; it doesn't replace any.
- Activating an artifact — orchestrator + `guardian` agent only. Smith **never** calls
  `forgeplan_activate`.

---

## Modes (args routing)

`/smith` dispatches into one of six modes depending on the args supplied. Default (no args) is the
status-plus-recommend flow.

| Args | Mode | Sub-skill / agent | One-line behaviour |
|---|---|---|---|
| (none) | **default** | captures a rooted snapshot, then dispatches `smith` | returns a Plan or applicable bootstrap/tactical outcome |
| `status` | **status-only** | rooted snapshot only | facts without a recommendation |
| `bootstrap` | **greenfield** | `/smith-bootstrap` | fresh-project onboarding |
| `plan <task>` | **task-plan** | `/smith-plan <task>` | task-specific Plan |
| `routing` | **educational** | `/smith-routing` | methodology walkthrough |
| `handoff` | **end-of-session** | renders `templates/smith-handoff.md` | session-close summary |

Planning an invocation does not authorize dispatch or execution. The orchestrator obtains explicit
user consent before acting on a Plan; `run all` waives per-step pauses only.

---

### Step 1 — Capture one rooted invocation snapshot

Resolve absolute `WORKSPACE_ROOT` from the selected project, then independently verify it against
the host's workspace/project context before accepting or replacing a snapshot. Never derive a
replacement root from an unverified cwd. Capture one compact snapshot: verified root, ForgePlan
startup root and initialization, health, active board, blocked items, stale items, anomalies,
blindspots, live claims, git, and optional Hindsight recall.

Use `workspace=WORKSPACE_ROOT` for supported full-server reads. `forgeplan_health`,
`forgeplan_stale`, and `forgeplan_blindspots` do not accept that argument: verify the ForgePlan
startup root matches `WORKSPACE_ROOT`, or obtain an equivalent read from that root; otherwise
report unavailable. Never mix roots. Failed or partial reads are unknown, not empty, greenfield,
or healthy.

### Step 2 — Establish the project route

Require successful rooted health and board reads before planning in an initialized workspace.
Confirmed absent initialization plus existing code is Row 2 brownfield; only confirmed absent
initialization and no existing product code can route to `/smith-bootstrap`. Failed or uncertain
reads establish neither case.

### Step 3 — Dispatch Smith with this snapshot

Pass the snapshot, absolute verified `WORKSPACE_ROOT`, and resolved resource paths to the agent.
Reuse successful current-invocation data; fetch only missing or changed results. Standalone agent
invocations and invalid snapshots verify the intended absolute root independently before rooted reads.

```
Task(subagent_type="agents-pro:smith", prompt="""
  WORKSPACE_ROOT: <absolute path, independently verified>
  ForgePlan startup root: <verified path or unavailable>
  Current-invocation snapshot: <health, board, blocked, stale(valid_until), anomalies,
    blindspots, live claims, git, optional Hindsight recall; preserve errors as unknown>
  User intent: <verbatim request>
  Routing map, plan template, and relevant playbook: <resolved absolute paths>
  Reuse successful snapshot reads. Require health + board in an initialized workspace.
  Return an 8-section Plan or applicable compact bootstrap/tactical outcome. Orchestrator refreshes
  claims before affected dispatch; fail closed if unknown, route around live holders, and re-consent
  if changed state alters the Plan. Smith never claims or dispatches.
""")
```

### Step 4 — Review, consent, and dispatch

For an 8-section Plan, check every section, including reversibility and the parseable Evidence
checklist. If incomplete, ask Smith to repair only the missing section using the same snapshot.
For a bootstrap or tactical outcome, preserve that outcome; do not request an 8-section Plan.
Obtain consent before dispatch. `run all` waives per-step pauses only, not consent, review gates, or
claim refresh. Immediately before each affected dispatch, successfully refresh claims or stop. Route
around live holders and re-present/re-consent if changed state changes the Plan. Never force-sweep
absent or expired claims. Only the orchestrator activates after applicable independent guardian PASS;
guardian never activates. Recommend `/methodology-check` for each applicable Profile A draft before
activation.


## Procedure (status mode)

Status mode returns a rooted snapshot without dispatching Smith or recommending work. Reuse the
current-invocation snapshot when supplied; otherwise use the rooted-read procedure above. Include
health, board, blocked items, expired-validity stale items, `stuck_draft` anomalies, blindspots,
claims, git and optional memory. Failures remain unknown, not empty or healthy.


---

## When to delegate vs do directly

`/smith` is a router; most invocations should end with a delegation, not a direct answer. Use this
table to decide:

| Situation | What `/smith` does |
|---|---|
| Greenfield repo | Auto-delegate to `/smith-bootstrap` only after root and fresh-project status are confirmed |
| User explicitly named a task | Delegate to `/smith-plan <task>`; that skill captures the rooted snapshot |
| Vague «what to do» | Default mode — capture snapshot, route, return Plan or bootstrap/tactical outcome |
| Educational «explain methodology X» | Delegate to `/smith-routing` with the methodology |
| User wants snapshot only | `/smith status` — rooted facts only, no Plan |
| User wants session-close summary | `/smith handoff` — render `templates/smith-handoff.md` |
| Single-task in-flight, blocked on decision | Default mode — surface the blocker and recommend a suitable gate |
| Live production incident | Default mode routes to Row 12; preserve incident-response ordering and gates |

---

## Hard rules

1. Never write source files or mutate ForgePlan/Hindsight state.
2. Obtain user consent before dispatch. `run all` waives per-step pauses only.
3. Smith never activates. Only the orchestrator activates after applicable independent guardian
   PASS; guardian itself never activates.
4. Cite the chosen routing-map row and methodology. Pick exactly one of 14; on genuine ambiguity,
   use the ask-back protocol.
5. A bare `/smith` returns the default result; tactical Row 5 exits with a direct fast-path
   recommendation and no Plan.
6. Require successful health and board reads rooted to verified `WORKSPACE_ROOT` before planning
   in an initialized workspace. Errors are unknown, not empty or greenfield.
7. Reuse the current snapshot; fetch only missing/changed data. Standalone or invalid-snapshot
   cases independently verify the intended absolute root before rooted reads.
8. Distinguish stale expired-validity items from `stuck_draft` anomalies; never fabricate a draft
   age/count. Never route on a live claim; the orchestrator refreshes claims before each affected
   dispatch and fails closed if unknown. Re-consent if changed state changes the Plan.
9. Preserve mode boundaries, agent/tool restrictions, and independent gates.


---

## Integration points

- **`plugins/agents-pro/agents/smith.md`** — dispatched in Procedure Step 3; reads the supplied snapshot, classifies, and returns a Plan. Step 4 reviews completeness and consent before execution.
- **`plugins/fpl-skills/skills/smith/routing-map.md`** — authoritative 14-row routing map; Smith reuses supplied verified row content and reads only what is missing.
- **`plugins/fpl-skills/skills/smith/sections/`** — matching playbooks, read or supplied when needed.
- **`plugins/fpl-skills/templates/smith-plan.md`** — shared eight-section Plan contract.
- **Sibling sub-skills**: `/smith-bootstrap` (confirmed greenfield), `/smith-plan` (specific task), `/smith-routing` (methodology walkthrough).
- **`/forge-cycle`** executes one confirmed task; `/autorun` chooses either `/smith` for broad routing or `/smith-plan` for a named task, never both in the same start. Both consume an already-produced Plan without repeating successful state reads.
- **`/forge-progress`** is an independent progress view. `/methodology-check <ID>` audits one artifact before activation.

---

### Example 1 — vague «what next»

```
User: что делать дальше?
/smith
→ Capture one current snapshot rooted to verified `WORKSPACE_ROOT`.
→ Return a grounded Plan or applicable compact outcome; the orchestrator obtains consent before execution.
```
### Example 2 — explicit bootstrap

```
User: /smith bootstrap
→ Delegate to `/smith-bootstrap`; do not run the default Plan flow.
```

### Example 3 — brownfield trigger phrase

```
User: smith, мы тут с легаси, помоги разобраться.
/smith
→ Capture the rooted snapshot; require successful health and board reads.
→ If they confirm existing code and absent ForgePlan initialization, route to Row 2.
→ Otherwise classify only from verified state. Obtain consent and refresh claims before dispatch.
```

### Example 4 — educational walkthrough

```
User: /smith routing для bug fix
→ Args=routing. Default mode skipped.
→ Delegate to /smith-routing skill with context=bug-fix.
→ /smith-routing explains: Row 4 (non-trivial production bug, RIPER-5 + 5 Whys + blameless
  post-mortem) vs Row 5 (trivial hotfix, tactical fast-path). Walks user through how to tell
  which applies and what each dispatch sequence looks like.
→ No Plan generated; this is educational only.
```

---

## References

- **`routing-map.md`** (in this skill package) — authoritative routing matrix and methodology references. Smith uses the supplied verified row when available.

- **`smith` agent** — `plugins/agents-pro/agents/smith.md`. Profile B-orchestrator. Reads the
  routing map and produces the Plan.
- **BMAD-METHOD** — [github.com/bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD).
  Smith is the ForgePlan analogue of the BMAD Master persona.
- **EPIC-002** — «Smith master-orchestrator + routing matrix» (forgeplan artifact, created
  during Wave 1; ID assigned post-Wave-2 sync).
- **AGENT-AUTHORING-GUIDE.md** — `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` Profile
  B-orchestrator section. Canonical reference for the denylist + dispatch contract that smith
  follows.
- **CLAUDE.md** (repo root) — 4-Layer Pipeline (S10→S13) and BMAD adversarial review discipline
  cited by every methodology row in the routing map.
- **Sibling skills**: `/smith-bootstrap`, `/smith-plan`, `/smith-routing` (Wave 2 deliverables).
