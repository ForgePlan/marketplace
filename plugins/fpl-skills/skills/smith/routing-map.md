# Smith Routing Map

> The single-page brain of `/smith`. Every context that smith handles maps to a primary methodology + secondary methodologies + dispatch sequence + evidence requirements.
> Last updated: 2026-06-01 (Row 4 reframed as the explicit RIPER instance — RFC-018 / ADR-010 #4; hook-gate=No main-session walk + non-freezable Research C4+C6. the ADR-012 gate is rendered **hook-gate** in all shipped artifacts (the original Cyrillic internal codename is retained only in the immutable graph decision records). Row 3 = SPARC #3, RFC-016.).

## How to read this map

Smith is a master-orchestrator agent: when invoked, it inspects the user's
intent and the current repository state, picks **exactly one** row from the
table below, and follows that row's recipe. The row tells smith four things:
(1) which **primary methodology** governs the work (the heaviest body of
practice that shapes outputs — e.g. BMAD-METHOD for greenfield, Strangler
Fig for brownfield modernisation), (2) which **secondary methodologies**
support that primary (architecture lens, decision-recording style, audit
template), (3) which **dispatch sequence** of agents to fire in order, and
(4) what **evidence artefacts** must exist before activation (per the
4-layer S10–S13 pipeline in this repo's CLAUDE.md).

Smith uses one row when a route is clear; this avoids mixing incompatible
methodologies merely to "cover all bases." Where multiple rows appear to fit,
ask one focused question only if the answer changes the requested result,
scope, risk, or commitment. Resolve harmless overlap locally. Do not invent
three routing options to satisfy FPF ADI; its ≥3-hypothesis floor remains
binding for real architectural decisions and other cases required by policy.
**Applicability and readiness:** Smith's route is advisory, not a global
execution freeze. First identify the requested result, observable completion
condition, project relevance, scope, risk, authorization, and accepted inputs
already available. Do not require a Smith plan, new formal artifact, or
approval solely because work is non-trivial or occurs in a project directory.
Reuse applicable active decisions/specs; a blocked slice does not block an
independent ready slice unless a concrete dependency or shared invariant makes
it unsafe. Preserve explicit requests for a full methodology and all applicable
project-mandated gates. At a handoff or scope change, state the result and
condition being carried forward; justify any new prerequisite by naming the
observed blocker and the criterion it enables. Keep unrelated improvements as
follow-ups. Smith resolves harmless overlap locally and asks the user only when
alternatives materially change scope, risk, commitment, or outcome.



Every dispatch sequence respects the canonical 5 agent profiles documented
in `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md`: **Profile A** (Creator,
denies file-write + `forgeplan_activate`), **Profile B** (Reviewer, denies
file-write + activate + claims + memory_retain), **Profile C** (Read-only,
denies all mutations), **Profile C-coder** (source files, denies forgeplan
mutations only), **Profile D** (Maintainer, denies `forgeplan_new` + file
writes + activate). When a row lists "specification (Profile A)", smith
dispatches the actual agent from `plugins/agents-sparc/agents/` or
`plugins/agents-pro/agents/` — see the **Agent index** at the bottom of
this file for the canonical names and source plugins.

---

## The 14 routing rows

| # | Context | Trigger phrases (EN / RU) | Primary methodology | Secondary | Dispatch sequence (agents) | Evidence required | Why this combo |
|---|---|---|---|---|---|---|---|
| 1 | Fresh project (greenfield) | "new project", "from scratch", "bootstrap", "новый проект", "с нуля" | BMAD (RFC-013 instance) + GitHub Spec Kit | AGENTS.md scaffold + ADR/MADR + C4 L1+L2 | **Master-coordinated sub-cycle (RFC-013, ADR-010 instance #2):** dispatch the agents-bmad master — bmad-orchestrator (B-orchestrator) walks → brief-intake (A, Analyst) → specification (A, PM) → [C4 architect-reviewer Validate-PRD] → adr-architect (A) → architecture (A, Architect) → [C4 architect-reviewer RFC fitness] → goal-planner (A, Scrum-Master → story RFCs) → [C4 guardian Implementation-Readiness → unlock dev] → coder (C-coder, Dev) ⇄ tester (B) + code-reviewer (B) (QA, bounded) → evidence-recorder (retro). A fail-closed bmad-gate blocks any source/test write until readiness PASSes (no-code-before-plan). | PRD + RFC + ≥1 ADR + ≥3-hyp ADI EVID + BMAD adversarial EVID with ≥1 finding + the 3 mandatory C4 EVIDs (Validate-PRD / RFC-fitness / readiness) + C4 L1+L2 diagrams | Spec-driven shines when there is no legacy gravity; BMAD's analyst-PM-architect-dev split maps cleanly onto our Profile A creator chain; AGENTS.md gives cross-CLI portability from day one. **BMAD (Row 1) vs SPARC (Row 3) vs TDD (Row 13) vs Strangler (Row 2) — disambiguator:** pick Row 1 (BMAD) for a **brand-new product/service, idea→ship, full Analyst→QA arc**; Row 3 (SPARC) for a **single feature in an existing active system**; Row 13 (TDD) for **Build-stage test-first on an already-active SPEC**; Row 2 (Strangler) for **brownfield modernisation**. Rule of thumb: *new system from a raw idea → Row 1; one feature in a live system → Row 3; brownfield → Row 2.* Run `/bmad-init` once, then `/bmad`. |
| 2 | Brownfield modernisation | "legacy", "modernize", "rewrite the monolith", "легаси", "переписать монолит" | Strangler Fig + Domain-Driven Design + Anti-Corruption Layer | Event Storming + Branch-by-Abstraction + ADR-supersede with delta-spec | discover (A) → research-analyst (C) → ddd-domain-expert (C-coder, read-only domain analysis; returns findings to main orchestrator) → adr-architect (A) → goal-planner (A) → coder (C-coder) → tester (B) → architect-reviewer (B) → guardian (B-gate) | discover findings + orchestrator-persisted DDD NOTE + ADR (boundary decisions, supersede chain) + PRD (modernisation plan) + ADI EVID + BMAD EVID | Risk-averse incremental replacement preserves the cashflow of running legacy while bounded contexts surface the seams; ACL keeps the new code semantically clean against legacy noise |
| 3 | New feature in existing service | "add a feature", "build a new endpoint", "новая фича", "добавить функционал" | SPARC (RFC-016, ADR-010 #3) — Specification → Pseudocode → Architecture → Refinement → Completion | Hexagonal Architecture + JTBD framing + Ground-truth verification (generator≠verifier) | Recommend `/sparc` (hook-gate=No). Main session dispatches by default: specification (A) → [independent Validate-spec] → pseudocode (C-coder; notes only, optional for MICRO) → adr-architect (A, if required) + architecture (A) → [independent RFC fitness + Pseudocode-absorption if P ran; add system-dev for SYSTEM] → after active RFC, coder + refinement (C-coder; use /tdd if test-critical) → [independent tester then code-reviewer] → evidence-recorder (B). A child `sparc-orchestrator` returns a handoff unless explicitly assigned sole dispatch with confirmed nested capability. Only the main session activates after gates and explicit activation consent. | SPEC/PRD + required independent C4 EVIDs + Completion EVID; Standard+ ADI (≥3 hypotheses) and adversarial EVID per ADR-013; ADR + C4 L1+L2 if ≥3 modules | Single feature in an active system. For new products use BMAD (Row 1), modernization Strangler (Row 2), Build-only test-first on an active SPEC TDD (Row 13). |
| 4 | Bug fix — production, non-trivial | "production bug", "race condition fix", "data corruption", "intermittent failure", "баг в проде" | RIPER (RFC-018 instance, ADR-010 #4) — Research → Innovate → Plan → Execute → Review + evidence-based 5 Whys | ADR for architectural cause; incident post-mortem only when policy/user requires it; ground-truth verification | **Dispatch:** Non-trivial production defects remain Row 4. Default to full `/riper`; a bounded route may omit other phases only when project policy explicitly permits it, sufficient evidence is already available, and no user or policy request requires full RIPER. Regardless of route, produce/reuse the Research NOTE, obtain independent C4 verdict **SUFFICIENT**, pin its body hash and verify freshness before Plan or code. A full RIPER run completes every phase and mandatory gate; reuse an applicable RFC/ADR/SPEC but do not skip Plan fitness C4, human approval, or active Plan RFC before Execute. Research uses the smallest relevant source set and stops when the original symptom is reproduced, evidence discriminates the cause, a bounded fix is identified, and relevant verification is available; do not research merely to fill a hypothesis quota. Ordinary in-scope choices continue; return to Plan for changed requirements, authorization, significant risk, or shared contract. Retain applicable Standard+ S10 ADI (≥3 genuine hypotheses), S11/ADR-013, and architecture/security gates. Add agents or prerequisites only when needed to satisfy a criterion; name the observed blocker and criterion, otherwise keep it as follow-up. No separate post-mortem NOTE by default. | Row 4 Research NOTE + independent C4/C6 EVID with verdict SUFFICIENT, pinned body hash, and freshness check before Plan/code. For full RIPER: all five phases and mandatory C4 gates, independent Plan fitness C4, human-approved active Plan RFC before Execute, required Execute/Review verification; add applicable S10/S11/ADR-013 and architecture/security evidence. A permitted bounded route omits only phases policy allows and retains the pinned Research. | This route investigates a non-trivial production defect with no active user-facing degradation. A small or one-line patch is not proof of triviality; classify by impact and risk. Row 5 is only for demonstrably low-consequence tactical fixes. Active degradation routes to Row 12 (`/incident`) first; a later fix may return to Row 4. Do not add a post-mortem NOTE or adjacent documentation by default. Explicit full-method requests retain every RIPER phase and gate. The human Plan→Execute gate is required for full RIPER; do not run it autonomously. |
| 5 | Bug fix — trivial / hotfix | "typo", "off-by-one", "broken link", "хотфикс", "опечатка" | Tactical fast-path (no formal methodology) | None — depth=Tactical | coder (C-coder) → code-reviewer (B) | code-reviewer EVID with PASS verdict (no PRD/ADR — tactical is scoped to S12+S13 only per /methodology-check) | Use only for demonstrably contained, low-consequence corrections; a keyword or short patch alone does not establish triviality. Material production impact stays in Row 4 regardless of patch size. |
| 6 | Refactoring | "refactor", "clean up the code", "рефакторинг", "почистить код" | Branch-by-Abstraction + Mikado Method | DDD bounded-context check + Clean Architecture layering | research-analyst (C) → code-analyzer (C-coder capability, read-only assignment) → architect-reviewer (B, pre-refactor) → adr-architect (A) → goal-planner (A) → coder (C-coder) → architect-reviewer (B, post-refactor) → tester (B) → guardian (B-gate) | ADR (target architecture) + PRD (refactor plan) + ADI EVID (≥3 hyp: refactor-now / strangler / leave-alone) + pre/post architect-reviewer EVID + BMAD EVID | Refactoring without an end-state ADR drifts into yak-shaving; Mikado walks dependencies safely; pre/post architect-reviewer prevents "I made it different, not better" |
| 7 | Architecture decision | "we need to decide", "choose between X and Y", "architectural choice", "выбрать между", "архитектурное решение" | FPF ADI (Abduction → Deduction → Induction) + ADR/MADR | C4 L1+L2 (if ≥3 modules) + OpenSpec delta-spec (if supersedes) | research-analyst (C) → adr-architect (A) → structurizr-c4:structurizr-architect (C-coder, architecture-scoped; if ≥3 modules and author has not supplied suitable native delivery) → architect-reviewer (B) → guardian (B-gate) | ADR (full template, ≥3 modules → mandatory native C4 delivery + report) + ADI EVID with ≥3 hypotheses (including "do nothing") + BMAD EVID with ≥1 finding | ADI is the canonical thinking primitive for irreversible decisions per CLAUDE.md S10; the 3rd hypothesis ("do nothing / scope reduction") is the most often skipped and the most often correct |
| 8 | Security audit | "security review", "OWASP", "secure this", "проверь безопасность", "аудит безопасности" | OWASP Top 10 2025 + STRIDE threat modelling | ASTRIDE for AI-specific threats + ADR for mitigation decisions | research-analyst (C) → security-expert (B) → injection-analyst (B) → pii-detector (B) → adr-architect (A, for mitigations) → guardian (B-gate) | EVID (security-expert + injection-analyst + pii-detector, all Profile B with PASS/CONCERNS/BLOCKER) + ADR (for any mitigation that changes architecture) + BMAD EVID | OWASP gives the checklist coverage; STRIDE forces threat-model reasoning; AI-specific apps need ASTRIDE (Prompt-injection, Model-theft, etc.) which STRIDE alone misses |
| 9 | Performance audit | "slow", "latency spike", "perf review", "тормозит", "оптимизация" | DORA metrics + SRE error-budget framing + Performance budget per page/endpoint | Profiling-first ADR + 5 Whys for regressions | performance-engineer (B) → research-analyst (C) → code-analyzer (C-coder capability, read-only assignment) → adr-architect (A, for arch changes) → coder (C-coder) → tester (B, regression) → guardian (B-gate) | EVID (perf baseline + post-change measurement) + ADR (only if architectural change) + tester EVID (regression bench) + BMAD EVID | Perf without baseline is theatre; DORA + perf-budget gives a falsifiable target; SRE's error-budget framing prevents "optimise everything" sprawl |
| 10 | Product discovery (PDLC) | "what should we build", "discovery", "user research", "что строить", "исследование пользователей" | Jobs-To-Be-Done (JTBD) + Lean Startup (Build-Measure-Learn) | Double Diamond (Discover-Define-Develop-Deliver) + Event Storming for domain | **Entry: `/discover-product`** (ADR-023 D2; jtbd/assumptions — sub-modes) — the skill runs the Double Diamond walk in the main session, creates HYP (CLI-only) / PROBLEM / discovery NOTE itself; dispatches: research-analyst (C — synthesis TO the orchestrator; **the NOTE's writer is the skill/orchestrator**, the agent cannot persist) → **artifact-reviewer (B — C4 for the discovery NOTE + PROBLEM**, ADR-012 Inv. 3) → specification (A, PRD) → architect-reviewer (B, PRD fitness) → guardian (B-gate). Manual chain brief-intake (A) → research-analyst (C) → goal-planner (A) → specification (A) only when the skill is unavailable | PROBLEM (validated, or labelled «assumption, unvalidated») + discovery NOTE (sources pinned) + HYP artifacts moved via hypothesis_promote + PRD (non-empty Non-Goals + JTBD job statement — guardian checks structurally, ADR-023 D4) + artifact-reviewer C4 EVID + ADI EVID + BMAD EVID | JTBD reframes features as outcomes (the customer hires a milkshake for the morning commute); Lean's MVP loop matches our smallest-shippable-EVID rhythm; Double Diamond gives a vocabulary the design team already speaks |
| 11 | Tech debt cleanup | "tech debt", "cleanup sprint", "technical debt backlog", "техдолг", "уборка кода" | A3 Problem Solving (Toyota) + Fishbone (Ishikawa) root-cause | Branch-by-Abstraction + ADR-supersede for old decisions | code-analyzer (C-coder capability, read-only assignment) → research-analyst (C) → architect-reviewer (B) → adr-architect (A) → goal-planner (A) → coder (C-coder) → tester (B) → guardian (B-gate) | NOTE (A3 sheet: problem / current / target / actions) + ADR (any superseded decisions, with delta-spec) + PRD (cleanup plan with measurable end-state) + BMAD EVID | A3 forces a single-page articulation of WHY this debt is now worth paying — most tech-debt sprints fail because the team can't justify the trade-off out loud; Fishbone catches the systemic vs local distinction |
| 12 | Live incident response | "production down", "incident now", "outage", "sev-1", "p0", "лежит прод", "инцидент" — **граница с Row 4 бинарная: деградация для пользователей ПРЯМО СЕЙЧАС → эта строка (`/incident`); дефект без активной деградации → Row 4 (`/riper`). Пересечение выигрывает эта строка — outage И есть прод-баг (EVID-243 N6, ADR-024 D4a)** | Incident Command System + 5 Whys (post-incident) + Blameless post-mortem | SRE runbook + error-budget recharge decision | **Phase 1 (during fire):** error-detective (C) → debugger (C-coder capability, read-only assignment) → platform-engineer (C-coder capability, read-only assignment) → coder (C-coder, hotfix) → tester (B, smoke). **Phase 2 (post-fire):** research-analyst (C, RCA + 5 Whys — read-only synthesis TO the orchestrator; its denylist forbids creating anything) → specification (A, writes the post-incident PRD from that synthesis) → adr-architect (A, only if systemic) → guardian (B-gate, on the post-incident PRD only) | Phase 1: NOTE (incident timeline) + tactical hotfix (no PRD during fire). Phase 2: PRD (lessons + actions) + ADR (if systemic cause) + BMAD EVID on the post-incident PRD + post-mortem `## Revisit Triggers` section parseable for /decay-watch | During the fire, methodology is "stop the bleeding"; after the fire, blameless post-mortem + 5 Whys produce the artefacts; the gate runs on the **post-incident PRD**, not the hotfix itself |
| 13 | TDD-first feature (tests frozen before code) | "TDD", "test-first", "write the tests first", "enforced TDD", "red-green", "тесты сначала", "TDD-фича", "сначала тесты потом код" | Enforced-TDD sub-cycle (AD/AID-PDLC contract instance — ADR-010) | Spec-Driven Development light path (frozen `#### Scenario` oracle) + Hexagonal Architecture + Ground-truth verification (generator≠verifier) | **Precondition (C1): PRD + SPEC active, SPEC has `#### Scenario`s.** Then dispatch via the agents-tdd master: tdd-orchestrator (B-orchestrator) drives → tdd-planner (A, scenarios→test plan) → coder-tdd (C-coder, plan→failing tests = RED) → tdd-test-validator (B-gate, C4: tests correct? cover every scenario? valid RED? not vacuous? — FAIL→back to coder-tdd, PASS→freeze SPEC hash) → coder (C-coder, GREEN: code to pass FROZEN tests, may NOT edit tests) → code-reviewer (B) → tester (B) → guardian (B-gate) | active PRD + active SPEC (with `#### Scenario`s) before C1; tdd-test-validator EVID with PASS verdict + the frozen normalized SPEC hash (C4/FR-6) before GREEN; tester EVID + code-reviewer EVID + BMAD EVID on the implementation; the C6 EVIDENCE-out MUST embed the C4 PASS verdict + validator identity (ADR-010) | Writing the tests IS the act of design ("Design is TDD"): the frozen SPEC scenarios are declarative design, the tests are executable design, the code realizes them. The RED author (coder-tdd) is a different context from the GREEN implementer (coder) so the implementer cannot weaken the tests to pass — the anti-self-grading control (generator≠verifier, ADR-009/ADR-010); a fail-closed PreToolUse gate makes test-immutability structural, not prompt-level. First instance of the reusable sub-cycle contract (RFC-012 implements ADR-010). **TDD (Row 13) vs SPARC (Row 3) — disambiguator:** pick Row 13 when an **active SPEC with `#### Scenario`s already exists** and the goal is to *implement* it test-first (the scenarios are the frozen oracle ready to drive tests); pick Row 3 (SPARC) when the design is **not yet specified** — Pseudocode/Architecture still need working out before any test can be written. Rule of thumb: *SPEC-with-scenarios already active → Row 13; design still open → Row 3, then Row 13 once its SPEC is active.* If both could apply, the explicit test-first triggers above ("tests first", "enforced TDD", "тесты сначала") select Row 13. |
| 14 | Design-system → code (Pencil/Figma → Storybook → native framework code) | "design system to code", "Pencil to Storybook", "port the design to components", "token pipeline", "design tokens to code", "дизайн-система в код", "перенести дизайн в компоненты", "Pencil в Storybook" | CANVAS (RFC-021 instance, ADR-010 #5; **hook-gate=Yes** by the ADR-012 hook-gate test — a fail-closed `canvas-gate` PreToolUse hook denies `Write`/`Edit` to `packages/design-system/**` + the resolved framework package until the tokens RFC is `active`, the direct analogue of BMAD's no-code-before-plan; 4th narrow B-orchestrator master, within the ADR-012 ceiling) | The project's own token tool (Style-Dictionary is one option) producing a single tool-agnostic `tokens.json` → CSS-custom-properties contract mirroring the Pencil variables + the project's own FRAMEWORK, resolved as an INPUT at Step 0 (detected from AGENTS.md/CLAUDE.md/package.json → announced, or force-asked if undeclared) — Web Components/Lit is ONE selectable target, used only when the project's declared stack IS Web Components, not the canon + Storybook (renderer matching the resolved framework) + visual-regression (Playwright/Chromatic) + Storybook a11y/axe + `/laws-of-ux:ux-review` + conditional-freeze for the non-freezable Pencil products (reuses RIPER's pin pattern) | **Master-coordinated sub-cycle (RFC-021, ADR-010 instance #5; hook-gate=Yes → dedicated master + fail-closed hook):** dispatch the agents-canvas master — canvas-coordinator (B-orchestrator) walks the whole pipeline via `Task` → **Step 0: resolve the project's framework** (detect from AGENTS.md/CLAUDE.md/package.json → announce the detected framework, or force-ask if none is declared; CANVAS then generates NATIVELY in that one framework for the rest of the run — Web Components/Lit only when that IS the declared stack) → Capture=canvas-designer (A, Pencil snapshot + Design NOTE, NON-FREEZABLE) → **[C4 Audit: canvas-guardian (C) DS conventions + C4 Norm-check: canvas-tester (B) traceability vs PRD/ADR/EVID → EVID + C6 pin of the snapshot]** → Vectorize=canvas-porter-storybook (A, authors the tokens RFC + story specs + visual oracle + port manifest, NON-FREEZABLE) → **[Gate V (C4): agents-core:tester (B) + agents-pro:architect-reviewer (B) CERTIFY the tokens RFC → master activates it + sets `tokens_active=true` → canvas-gate unlocks code]** → Assemble=canvas-coder (C-coder, NATIVE code in the resolved single framework + stories + visual-regression tests) → **[Gate Storybook (C4): canvas-storybook-validator (C reviewer + EVID) vs the Pencil oracle ONLY + Gate Code (C4): agents-core:code-reviewer (B) + agents-core:tester (B) + /laws-of-ux:ux-review]** → Retro=agents-pro:evidence-recorder (B). **Default pipeline stops here — native single-framework, no wrappers (5 phases: Capture-Audit-Norm-check-Vectorize-Assemble).** The fail-closed `canvas-gate.sh` hook physically blocks any canvas-coder/human write to a guarded glob until the master sets `tokens_active=true` (post Gate-V PASS + tokens-RFC activation) — hook-gate=Yes binds human/out-of-band edits, not just dispatched agents. **OPTIONAL, out-of-default multi-framework path (future ADR-016):** only if the project explicitly opts in to a multi-framework wrapper pass, Spread=canvas-porter-framework (C-coder, **×5 PARALLEL fan-out** — one agent per framework package React/Vue/Svelte/Angular/Solid, file-disjoint ownership, git-worktree isolation, all `blockedBy` the code-gate, FR-9) → **[Gate Parity (C4): agents-core:code-reviewer (B) + agents-core:tester (B)]** runs after Gate Code and before Retro. | Pencil Design NOTE (non-freezable) + its `## Pinned revision` C4+C6 pin (Audit PASS + Norm-check PASS) + the tokens RFC active before any code write + the mandatory C4 EVIDs (Audit / Norm-check / Gate-V tokens-certify / Storybook-gate / Code-gate tester+code-reviewer+ux-review) + BMAD adversarial EVID with ≥1 finding (+ Parity-gate EVID + dogfood EVID [5 concurrent worktrees, disjoint subtrees] required only for the optional out-of-default multi-framework Spread path) | A design-system → code port has no methodology otherwise — the build forks the single tokens contract the moment someone writes a component value before the tokens are agreed, and there is no structural stop; CANVAS makes the port a contract-conformant sub-cycle with a fail-closed tokens-before-code gate (binds humans + agents — hook-gate=Yes), an independent Storybook-vs-design validator (generator≠verifier vs the coder), and a `/laws-of-ux:ux-review` pass at the code gate. By default CANVAS generates NATIVELY in the project's own resolved framework (Step 0); Web Components/Lit is one selectable target, not the canon. **CANVAS is a proper name, not a literal acronym of the default pipeline** — the default is 5 phases (Capture-Audit-Norm-check-Vectorize-Assemble, i.e. C-A-N-V-A); the 6th letter (Spread — multi-framework wrappers) names an OPTIONAL, out-of-default extension tracked for a future ADR-016. **CANVAS (Row 14) vs SPARC (Row 3) vs BMAD (Row 1) vs RIPER (Row 4) vs `/laws-of-ux` one-shot — disambiguator:** Row 14 (CANVAS) for **porting an existing design system to Storybook + native framework code** (the design IS the spec; the work is token-fidelity + conventions + [optionally] parity); Row 3 (SPARC) for **a feature whose work is logic/behaviour design**, not a visual port; Row 1 (BMAD) for a **greenfield product, idea→ship**; Row 4 (RIPER) for **a production bug in an existing system**; a one-shot **`/laws-of-ux:ux-review`** for a **heuristic UX audit of existing UI** with no port/tokens pipeline. Rule of thumb: *design-system→code port → Row 14; feature logic → Row 3; just audit existing UI → /laws-of-ux alone.* Run `/canvas-init` once, then `/canvas`. |

---

> **Wider context**: For complete process reference on how these 14 routing rows map to the artifact lifecycle and 5-role agent dispatch, see [Process Reference (EN)](../../../../docs/process-from-idea-to-delivery-EN.md) / [(RU)](../../../../docs/process-from-idea-to-delivery-RU.md).

### Deliberately not a row — the task-board envelope

Working a task off a board (take it, claim it, keep its checklist honest, close it or block it with
a trigger) is **not a fifteenth row**, and adding it as one would be a category error. Every row
above answers *how do we build this*; smith picks exactly one and commits. Taking a task off a board
answers *which unit of work are we on and does the board still tell the truth about it* — and it
composes with a row rather than competing with one. You take the task **and** you build it under
SPARC, or under RIPER, or under CANVAS.

So the envelope is an agent, not a row: **`task-runner`** (`forgeplan-orchestra`, Profile
B-orchestrator scoped to the tracker) uses the seven `task-cycle` stages — orient, read, claim,
work, evidence, report, close — only when the user asks it to execute a task. For inspection or
reporting, it reads and reports without claiming, dispatching, or changing tracker state. Within
task execution, create/update only the task records and fields needed for that requested work,
and only where the tracker policy permits; no general project-file, changelog, or unrelated
tracker edits. At WORK, invoke Smith only when a real methodology-routing choice is needed;
otherwise use the directly applicable bounded route when project policy permits it. Resolve the
tracker from `docs/agents/issue-tracker.md`, never from a hardcoded product name, so the envelope
can wrap Orchestra, Jira, Linear or GitHub Issues.

Read the arrow as: **`task-runner` → (when routing is needed) smith → the row → its dispatch sequence.**
Smith is advisory, not a prerequisite for every task. Nothing in the fourteen rows changes.

## Methodology cards

Each methodology referenced in the table above. Five lines per card: one-sentence definition, when it shines, when NOT to use, and source link.

### BMAD-METHOD

- One sentence: Multi-role spec-driven framework that splits greenfield work across **Analyst → PM → Architect → Dev → QA** personas, with each persona producing one canonical artefact.
- When it shines: Clean greenfield projects where role specialisation pays off and there is no legacy gravity to fight.
- When NOT to use: Brownfield modernisation (the Analyst persona has nothing to discover); tactical bug fixes (overhead exceeds value).
- Source: https://github.com/bmad-code-org/BMAD-METHOD

### SPARC

- One sentence: Five-phase iterative methodology — **Specification → Pseudocode → Architecture → Refinement → Completion** — designed for AI-assisted feature development.
- When it shines: Adding a new feature inside an existing service where iteration on the spec is cheap and tests anchor the refinement loop.
- When NOT to use: Architectural decisions (no SPARC phase for irreversible choices); incident response (no time for Pseudocode).
- Source: https://github.com/ruvnet/sparc

### RIPER-5

- One sentence: Five-mode operating discipline — **Research → Innovate → Plan → Execute → Review** — with strict mode-gating to prevent premature implementation.
- When it shines: Non-trivial production bug investigations in an existing system; the Row 4 Research NOTE must have an independent C4 verdict SUFFICIENT and a fresh pinned body hash before Plan or code, including on an explicitly policy-permitted bounded route.
- When NOT to use: Demonstrably low-risk tactical corrections (Row 5); greenfield work (no extant code to research). A short patch or keyword alone does not make work trivial. RIPER does not require an additional incident post-mortem NOTE by default; use incident/post-incident process when applicable or requested.
- Source: https://github.com/johnpeterman72/CursorRIPER

### Enforced-TDD sub-cycle

- One sentence: Build-stage sub-cycle that turns an active SPEC's `#### Scenario`s into a test plan, then failing tests (RED), which an **independent** validator certifies before the oracle is frozen and a **different** agent writes the code (GREEN) — with a fail-closed PreToolUse gate denying the implementer any test-file write.
- When it shines: Implementing an already-active, scenario-bearing SPEC where the expensive failure is an implementer quietly weakening a test until it passes; anywhere SPARC's Refinement or RIPER's Execute is test-critical and delegates here.
- When NOT to use: Design still open (no SPEC, or a SPEC with no `#### Scenario`s — do SPARC first); trivial hotfixes; exploratory spikes where nobody yet knows what to assert.
- Source: RFC-012 — instance #1 of the ADR-010 sub-cycle contract; `plugins/agents-tdd/` (`/tdd-init` once, then `/tdd`). Kent Beck, *Test-Driven Development: By Example* (2002).

### CANVAS

- One sentence: Master-coordinated design-system → code walk — **Capture → Audit → Norm-check → Vectorize → Assemble** — that turns a Pencil design into one `tokens.json` → CSS-custom-properties contract plus native components in the project's own framework, with a fail-closed hook blocking design-system source until the tokens RFC is active.
- When it shines: Porting an approved Pencil design system to tokens + Storybook + code, where the dominant failure is the single token contract forking the moment someone hardcodes a value before the tokens are agreed.
- When NOT to use: Feature logic (SPARC), greenfield products (BMAD), bug hunts (RIPER); a one-shot heuristic UX audit of existing UI (`/laws-of-ux:ux-review` alone); no approved design intent and no `.pen` file — CANVAS refuses.
- Source: RFC-021 + RFC-022 / ADR-015 (framework resolved as a Step-0 input) — instance #5 of the ADR-010 sub-cycle contract, warranted by the ADR-012 hook-gate test; `plugins/agents-canvas/` (`/canvas-init` once per branch, then `/canvas`).

### GitHub Spec Kit

- One sentence: Spec-first project scaffolding that emits `spec/`, `plan/`, `tasks/` folders backed by `.specify/` config and AGENTS.md cross-CLI shim.
- When it shines: Greenfield projects that will be consumed by multiple CLIs (Claude Code, Cursor, Codex) — AGENTS.md is its native artefact.
- When NOT to use: Tactical fixes; legacy codebases (Spec Kit assumes you author the spec before any code exists).
- Source: https://github.com/github/spec-kit

### Spec-Driven Development (light path)

- One sentence: author a forgeplan SPEC where `#### Scenario` (GIVEN/WHEN/THEN) is the PRIMARY, frozen, reviewed oracle; the per-language coder turns each scenario into a test (TDD) and may not edit it. The conformance corpus + cross-language equivalence is an OPTIONAL `## Conformance Vectors` enrichment (pure algorithmic cores / multi-language only), not the spine.
- When it shines: feature & greenfield work (Rows 1, 3) — pin intent + make it testable before code, on the project's chosen language. Skill: `/spec-author` (authoring loop); template: NOTE-020; worked example: SPEC-001. NOT Row 2 as primary — brownfield primary is Strangler Fig; `/spec-author` applies there only for a net-new bounded context within the modernisation.
- When NOT to use: tactical fixes (Row 5); do NOT impose the heavy conformance corpus by default (ADR-008 demoted it to optional).
- Source: OpenSpec + GitHub Spec Kit shape adapted to the forgeplan SPEC kind. Decision: ADR-008 (supersedes ADR-007). Optional heavy add-on tracked as ForgePlan/marketplace#129.

### FPF ADI (Abduction → Deduction → Induction)

- One sentence: Three-step reasoning cycle that requires **≥3 hypotheses** (including a "do nothing" alternative) before committing to an architectural choice.
- When it shines: Any Standard+ PRD/RFC/ADR per S10 of the 4-layer pipeline — irreversible decisions where false dichotomy is the dominant failure mode.
- When NOT to use: Decisions with two genuinely binary options and zero ambiguity (rare in practice; if you find one, double-check it's not a false binary).
- Source: `plugins/fpf/skills/fpf-knowledge/SKILL.md` (this repo) + https://github.com/ForgePlan/marketplace

### Domain-Driven Design (DDD)

- One sentence: Strategic design methodology that surfaces **bounded contexts** and a **ubiquitous language** before tactical patterns (Aggregates, Repositories, Events) are picked.
- When it shines: Brownfield modernisation (contexts surface the legacy seams); new services with non-trivial domain complexity.
- When NOT to use: CRUD apps where the domain is "rows in a table"; algorithmic work where the domain is "this one function".
- Source: Eric Evans, *Domain-Driven Design* (2003); https://www.domainlanguage.com/ddd/

### C4 Model

- One sentence: Four-level architecture diagram methodology — **Context (L1) → Container (L2) → Component (L3) → Code (L4)** — that pairs naturally with full ADRs.
- When it shines: Any ADR touching ≥3 modules (per CLAUDE.md Sprint Z9 rule); cross-team architecture reviews where shared vocabulary matters.
- When NOT to use: Single-service decisions (L1 is overkill); class-level design (L4 belongs in code comments).
- Source: Simon Brown, https://c4model.com
- Primary tooling: portable skill `structurizr-c4`; Claude worker `structurizr-c4:structurizr-architect`. Reuse a suitable delivery returned by the ADR/RFC author; dispatch only when it is missing or stale. In other clients use a native worker with this skill, never a skill name as `Task.subagent_type`.
- Delivery and acceptance: [canonical ForgePlan C4 contract](../../../structurizr-c4/skills/structurizr-c4/references/forgeplan.md). Native workspace, saved layout, source evidence, checked static export and the actual navigation report are required; new C4 has no Mermaid fallback. The producer never records its own independent verdict.

### Event Storming

- One sentence: Collaborative domain-discovery workshop that uses sticky notes to surface **domain events**, **commands**, **aggregates**, and **bounded contexts** in a single session.
- When it shines: Brownfield discovery where the domain experts know things the code can't tell you; product discovery before any code is written.
- When NOT to use: Solo work (it needs ≥3 participants to function); incident response (it needs hours, not minutes).
- Source: Alberto Brandolini, https://www.eventstorming.com

### Strangler Fig

- One sentence: Brownfield replacement pattern that grows the new system **around** the legacy until the legacy can be safely retired branch-by-branch.
- When it shines: Risk-averse modernisation where a big-bang rewrite would burn cashflow.
- When NOT to use: Greenfield (nothing to strangle); legacy systems where the legacy is already on fire (use incident response first).
- Source: Martin Fowler, https://martinfowler.com/bliki/StranglerFigApplication.html

### Branch-by-Abstraction

- One sentence: Refactoring technique that introduces an **abstraction layer** between callers and the implementation, swaps the implementation behind it, then deletes the abstraction.
- When it shines: Refactoring where the old and new must coexist on `main` for weeks; modernisation steps inside a Strangler Fig.
- When NOT to use: Trivial refactors (overkill); short-lived feature branches (just use a feature branch).
- Source: Paul Hammant, https://martinfowler.com/bliki/BranchByAbstraction.html

### Anti-Corruption Layer (ACL)

- One sentence: DDD tactical pattern that wraps an external/legacy bounded context in a **translation layer** so domain terms don't leak into the new system.
- When it shines: Brownfield modernisation where the legacy data model is semantically incompatible with the new domain.
- When NOT to use: Internal-only refactors (no external context to corrupt); short-lived integrations (the layer becomes legacy itself).
- Source: Eric Evans, *Domain-Driven Design* Ch. 14; https://learn.microsoft.com/en-us/azure/architecture/patterns/anti-corruption-layer

### ADR / MADR

- One sentence: **Architecture Decision Record** format (and its **Markdown Any Decision Record** evolution) — a one-page document capturing context, decision, consequences for any irreversible choice.
- When it shines: Any decision that future-you will need to re-read in 6 months; supersede operations (with OpenSpec delta-spec per S12).
- When NOT to use: Easily-reversible decisions (don't ADR the colour of a button); decisions already captured in a PRD's Non-Goals section.
- Source: Michael Nygard 2011, https://github.com/joelparkerhenderson/architecture-decision-record; MADR: https://adr.github.io/madr/

### SOLUTION artifact (depth-gated)

- One sentence: the canonical forgeplan **SOLUTION (SOL)** artifact — "compare ≥2 genuinely-distinct approaches → recommend one" — sitting between the PRD (what's required) and the design layer (Spec/RFC/ADR = how it's structured); SOL `based_on` PRD, ADR is the architectural decision **for** the chosen SOL.
- When it shines: **Deep/Critical** depth where the "which approach" fork is real and worth a first-class, linkable node distinct from the eventual ADR (brownfield strangler-vs-rewrite, refactor-now-vs-later, build-vs-buy). Body: `## Options` → `## Comparison` → `## Recommendation` → `## Risks & trade-offs`. Created via generic `artifact-author` (Profile A — no kind-specialist by design).
- When NOT to use: **Standard/Tactical** — there the approach-comparison already lives in the FPF-ADI EVID (≥3 hypotheses) + the ADR's `## Considered Options`; a standalone SOL is bloat. Also skip (even at Deep) a *fake* fork — if only one approach is viable, say so in `## Recommendation` rather than manufacture alternatives (same anti-manufacturing rule as BMAD `## Findings`).
- Relationship to FPF ADI: ADI is the *reasoning* (hypotheses → evidence → pick); SOL is the *materialized artifact* of that pick at Deep/Critical. At Standard the ADI EVID carries it; at Deep/Critical it graduates to its own SOL node so the approach choice is traceable independently of the architecture decision that realizes it.

### REFRESH artifact (depth-gated cycle-close)

- One sentence: the canonical forgeplan **REFRESH** artifact — the **cycle-close reconciliation node** that closes the loop at the end of a Deep/Critical cycle (sync artifacts, close drift/stale gaps, update stale links, verdict "ready for the next cycle"), `based_on` the cycle's EVID.
- When it shines: **Deep/Critical** cycle-close, where multiple artifacts + gaps accumulate and "close the loop" is otherwise easy to skip. Materializing it makes reconciliation a **non-skippable, auditable step** with a single anchor per cycle — the scattered skills (`/decay-watch`, `/forge-heal`, the journal) *do* the work but don't guarantee the cycle was closed. Body: `## Synced` → `## Gaps closed` → `## Links updated` → `## Ready verdict`. Created via generic `artifact-author` (no kind-specialist by design).
- Anti-false-green rule: the REFRESH body MUST record the *actual output* of running `forgeplan_drift` + `forgeplan_stale` + `/forge-heal` + a link audit — pasted, not a self-reported "all good." A rubber-stamp REFRESH is worse than none (same ground-truth discipline as `completed` = you re-ran verification yourself). If a gap can't be closed this cycle, the `## Ready verdict` says NO + names the blocker (which becomes the next task).
- When NOT to use: **Standard/Tactical** — reconciliation stays skill-only (`/decay-watch` + `/forge-heal` + the journal); a REFRESH node there is ceremony that duplicates the journal.

### OWASP Top 10 2025

- One sentence: Industry-standard checklist of the ten most common web application security risks, refreshed annually.
- When it shines: Any security audit of a web-facing service; pre-launch security review.
- When NOT to use: Non-web threats (use STRIDE); AI-specific threats (use ASTRIDE).
- Source: https://owasp.org/Top10/

### STRIDE / ASTRIDE

- One sentence: Threat-modelling taxonomy — **Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege** — with ASTRIDE adding AI-specific threats (Adversarial inputs, Model-theft, Training-data poisoning).
- When it shines: System-design security reviews where you need to reason about threats per data-flow boundary.
- When NOT to use: Code-level audits (use OWASP/CWE); compliance-driven work (use the actual framework).
- Source: Microsoft STRIDE https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats; ASTRIDE https://arxiv.org/abs/2403.13309

### DORA Metrics

- One sentence: Four research-grounded delivery metrics — **deployment frequency, lead time, change failure rate, MTTR** — that correlate with high-performing engineering organisations.
- When it shines: Performance/process audits where you need a falsifiable baseline.
- When NOT to use: Single-feature work (DORA is org-level); pre-product teams (no deployments yet to measure).
- Source: Forsgren et al., *Accelerate* (2018); https://dora.dev

### SRE (Site Reliability Engineering)

- One sentence: Google-originated discipline that frames reliability as an **error budget** — a quantified amount of unreliability the team can spend on feature work.
- When it shines: Performance audits; incident-response prioritisation; arguing with PMs about "stability vs features".
- When NOT to use: Pre-product teams (no SLO to defend); throwaway internal tools.
- Source: Beyer, Jones, Petoff, Murphy, *Site Reliability Engineering* (2016); https://sre.google/books/

### 5 Whys

- One sentence: Toyota-originated root-cause technique — keep asking "why?" five times to walk from symptom to systemic cause.
- When it shines: Production bug RCA; incident post-mortems; any "why did this slip past review?" investigation.
- When NOT to use: Open-ended discovery (use Event Storming); design decisions (use FPF ADI).
- Source: Taiichi Ohno (Toyota Production System); https://en.wikipedia.org/wiki/Five_whys

### Fishbone (Ishikawa)

- One sentence: Cause-and-effect diagram that branches root causes into six standard categories — **Method, Machine, Material, Measurement, Mother-nature, Manpower**.
- When it shines: Tech-debt cleanup where you need to separate systemic from local causes; quality investigations.
- When NOT to use: Linear causal chains (5 Whys is faster); decisions (it's a diagnostic, not an evaluator).
- Source: Kaoru Ishikawa (1968); https://asq.org/quality-resources/fishbone

### A3 Problem Solving

- One sentence: Toyota one-page problem-statement template — **Background / Current state / Target state / Analysis / Countermeasures / Plan / Follow-up** — fits literally on A3 paper.
- When it shines: Tech-debt cleanup sprints; multi-team coordination where everyone needs to fit the problem in their head.
- When NOT to use: Trivial problems (overkill); discoveries (no target state yet).
- Source: John Shook, *Managing to Learn* (2008); https://www.lean.org/lexicon-terms/a3-thinking/

### Blameless post-mortem

- One sentence: Incident-review practice that separates **what happened** (a system fact) from **who did it** (a person), so the team learns instead of hides.
- When it shines: A live incident's post-incident phase (Row 12), or another incident when project policy or the user requests it.
- When NOT to use: A bounded non-incident production bug fix (Row 4) does not require a separate post-mortem NOTE by default; use the incident process for active user-facing degradation.
- Source: John Allspaw, https://www.etsy.com/codeascraft/blameless-postmortems/

### Mikado Method

- One sentence: Refactoring technique — start with the goal, hit the first compile/test failure, file it as a prerequisite, walk backward through prerequisites until you find a leaf-change that's safe to make, then unwind the tree.
- When it shines: Brownfield refactoring with deep coupling; "I want to change X but Y, Z, W also need to change first" situations.
- When NOT to use: Greenfield (no prerequisites yet); trivial single-file refactors (Mikado overhead exceeds change).
- Source: Daniel Brolund & Ola Ellnestam, *The Mikado Method* (2014); https://pragprog.com/titles/dlmikado/the-mikado-method/

### Jobs-To-Be-Done (JTBD)

- One sentence: Product discovery framing — users don't buy products, they **hire** them for **jobs** they need done in a specific context.
- When it shines: PDLC discovery; feature prioritisation; arguing with stakeholders about "what should we build".
- When NOT to use: Engineering-only decisions (no user context); incident response.
- Source: Clayton Christensen, https://hbr.org/2016/09/know-your-customers-jobs-to-be-done

### Lean Startup

- One sentence: Hypothesis-driven product methodology centred on the **Build-Measure-Learn** loop and the **Minimum Viable Product** concept.
- When it shines: Pre-product discovery; feature experiments where the cost of building the full feature exceeds the cost of learning.
- When NOT to use: Mature products with known users; safety-critical systems (you can't ship a "minimum viable" cardiac pacemaker).
- Source: Eric Ries, *The Lean Startup* (2011); http://theleanstartup.com

### Double Diamond

- One sentence: Design Council framing — two diamonds (**Discover → Define**, then **Develop → Deliver**) marking divergence-then-convergence at problem and solution levels.
- When it shines: Product discovery with a design team; cross-functional kickoffs where the team needs a shared vocabulary.
- When NOT to use: Engineering-internal decisions; tactical work.
- Source: UK Design Council, https://www.designcouncil.org.uk/our-resources/the-double-diamond/

### Hexagonal Architecture (Ports & Adapters)

- One sentence: Application-architecture style that isolates the **domain core** behind **ports** (interfaces) implemented by **adapters** (driving and driven).
- When it shines: New features inside an existing service where you want to keep the feature testable in isolation; ACL implementations.
- When NOT to use: CRUD apps where the domain is trivial; algorithmic libraries (no ports to define).
- Source: Alistair Cockburn (2005), https://alistair.cockburn.us/hexagonal-architecture/

### Clean Architecture

- One sentence: Robert Martin's layering rule — **dependencies point inward** toward the domain core, with frameworks at the outermost ring.
- When it shines: Refactoring where the team needs an unambiguous layering convention to fight knee-jerk dependencies.
- When NOT to use: Functional codebases (the layering doesn't map); small services (overkill).
- Source: Robert C. Martin, *Clean Architecture* (2017); https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html

### Incident Command System

- One sentence: Emergency-response framework — **Incident Commander, Operations Lead, Communications Lead, Scribe** — adapted from FEMA for technical outages.
- When it shines: Multi-team production incidents where uncoordinated swarming makes things worse.
- When NOT to use: Single-engineer hotfixes (the structure is overhead for one person).
- Source: FEMA ICS adapted by PagerDuty, https://response.pagerduty.com

### Ground-truth verification (generator ≠ verifier)

- One sentence: Cross-cutting reviewer discipline — **the entity that generated an outcome never verifies it**; the reviewer checks the worker's "done" claim against frozen external ground truth (the git object store, or the stored forgeplan artifact body) read in a clean shell, never against the worker's transcript.
- When it shines: **Every Build row and every Audit row in the table above** — any time a Profile B reviewer (`code-reviewer`, `tester`, `security-expert`, `architect-reviewer`, `artifact-reviewer`, `system-dev`, `evidence-recorder`) is dispatched to gate work a coder/writer self-reported as complete. An empty `git diff` on a claimed change is a **BLOCKER** even when the test suite is green (vacuous green: a suite stays green when nothing changed).
- When NOT to use: Read-only research dispatches that make no completion claim (Profile C scouts); nothing was asserted, so there is no claim to verify against ground truth.
- Cross-reference: this is the canonical **Step 4.5** clause — see `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` § "Profile B Step 4.5 — Ground-truth verification clause" (variants A / A' / A'' + the `## Ground-truth verification` EVID template). It is the enforceable form of ML-13.
- Source: PROB-002 (incident) + RFC-011 (architecture, FR-3) + ADR-009 (decision: generator ≠ verifier) — this repo's `.forgeplan/`. Miniature proof: `sandbox-verify/r3-reviewer-groundtruth-smoke.sh`.

---

## Agent index

Quick alphabetical lookup of every agent named in the 14 rows above, plus `task-runner` from the
task-board-envelope note under the table. Each entry: **name** (source plugin) — Profile — one-line
description.

| Agent | Plugin | Profile | One-liner |
|---|---|---|---|
| **adr-architect** | `agents-pro` | A | Creates full or light ADRs; obtains native C4 delivery for ≥3-module decisions, reusing a suitable supplied workspace/report before dispatching the producer. |
| **architect-reviewer** | `agents-pro` | B | Audits architectural fitness of a draft against parent PRD/RFC; pre/post for refactors. |
| **artifact-author** | `agents-pro` | A | Generic Profile A creator for any artifact kind when no kind-specialist fits. |
| **artifact-maintainer** | `agents-pro` | D | Maintains existing artifacts in-place (typo fixes, link updates) without creating new ones. |
| **artifact-reviewer** | `agents-pro` | B | Generic Profile B adversarial reviewer; produces EVID with ≥1 finding per S11 BMAD. |
| **brief-intake** | `agents-pro` | A | Interviews user, produces structured Brief NOTE; canonical first step for greenfield + features. |
| **code-analyzer** | `agents-pro` | C-coder | Can write local files, but Smith assigns read-only analysis; returns findings to the orchestrator, which persists any NOTE. |
| **code-reviewer** | `agents-core` | B | Line-level adversarial code review; mandatory Profile B EVID for any code-touching artifact. |
| **coder** | `agents-core` | C-coder | General product-source writer; uses the checkout chosen by the orchestrator. Specialized writers do not inherit its product-source permissions. |
| **ddd-domain-expert** | `agents-pro` | C-coder | Can write local files, but Smith assigns domain analysis only; returns bounded-context findings to the orchestrator, which persists any NOTE. |
| **debugger** | `agents-core` | C-coder | Can write local files, but Smith assigns read-only diagnosis; returns repro steps and hypotheses to the orchestrator, which persists any NOTE. |
| **platform-engineer** | `agents-pro` | C-coder | Can write local files, but Smith assigns read-only incident triage; returns infrastructure signals to the orchestrator, which persists any NOTE. (No `devops-troubleshooter` agent exists in marketplace — that role lives in `cicd-automation` / `incident-response` skill packs, not as a subagent.) |
| **discover** | `forgeplan-brownfield-pack` | **A** | 7-phase MCP brownfield discovery; canonical entry for any "legacy" trigger. Body declares Profile A (creator: `forgeplan_discover_finding` + `forgeplan_new`); an earlier row here said "Body declares Profile B", which the body never did. |
| **error-detective** | `agents-core` | C | Read-only stack-trace + log analyser; first responder for production bugs. |
| **evidence-recorder** | `agents-pro` | B | Records assigned verdicts and observations, including SPARC Completion. |
| **goal-planner** | `agents-pro` | A | Produces task DAG from PRD/RFC; precedes coder dispatch. |
| **guardian** | `agents-pro` | B-gate | Last reviewer before activation; renders binary PASS/CONCERNS/BLOCKER verdict. |
| **injection-analyst** | `agents-pro` | B | Profile B reviewer specialised in injection vulnerabilities (SQL, prompt, command); allowlist-backed since 2026-09-05 (forgeplan EVID surface, activate denied by omission). |
| **performance-engineer** | `agents-core` | B | Profile B perf reviewer; produces baseline + post-change benchmark EVIDs (templates/perf-baseline.md); allowlist-backed since 2026-09-05. |
| **pii-detector** | `agents-pro` | B | Profile B reviewer for PII exposure surfaces; allowlist-backed since 2026-09-05 (forgeplan EVID surface, secrets stay masked in EVID bodies). |
| **research-analyst** | `agents-pro` | **C** | Returns a synthesis of external research / prior art / codebase reconnaissance **to the orchestrator**. Cannot persist it — the denylist forbids `forgeplan_new`/`update`/`link`. To keep a finding, the orchestrator dispatches a Profile A agent after it. |
| **security-expert** | `agents-pro` | B | Profile B adversarial security reviewer; STRIDE/OWASP/ASTRIDE coverage. |
| **specification** | `agents-sparc` | A | SPARC phase-1 specification authoring; produces PRD-shaped artifacts. |
| **architecture** | `agents-sparc` | A | SPARC phase-3 architecture authoring; produces RFC-shaped artifacts. |
| **sparc-orchestrator** | `agents-sparc` | B-orchestrator | Returns the next handoff or dispatches under explicit delegation on a capable host. Never activates. |
| **pseudocode** | `agents-sparc` | C-coder | SPARC phase-2 local pseudocode author; may write only assigned pseudocode files, never ForgePlan artifacts or product source. |
| **refinement** | `agents-sparc` | C-coder | Writes assigned source and tests only. For enforced TDD the dispatcher uses `/tdd` instead. |
| **structurizr-architect** | `structurizr-c4` | C-coder | Writes only assigned architecture model/report/layout/export files; no product source, infrastructure or ForgePlan mutations; uses portable `structurizr-c4`. |
| **system-dev** | `agents-pro` | B | Staff-level cross-Epic / long-horizon reviewer; pairs with guardian for system-wide go/no-go. |
| **task-runner** | `forgeplan-orchestra` | B-orchestrator (tracker) | The task-board envelope, not a row — uses `task-cycle`'s seven stages only for requested task execution. Inspection/reporting is read-only; execution permits only scoped tracker create/update under tracker policy. At WORK, invokes Smith only for an actual routing need; otherwise uses a directly applicable bounded route when policy permits. No source files or ForgePlan mutations. |
| **tester** | `agents-core` | B | Profile B test-coverage reviewer; produces tester EVID with coverage % vs `min_test_coverage` gate. |

`tools:` allowlists constrain an agent more narrowly than inherited tools plus `disallowedTools`: on a host that enforces the allowlist, anything omitted is unreachable. The four disputed specialists have local `Write`/`Edit` capability and therefore carry C-coder labels, but Smith's assignments remain task-scoped: `debugger`, `code-analyzer`, and `platform-engineer` are read-only investigators in these routes; `ddd-domain-expert` returns domain findings rather than persisting a ForgePlan NOTE. The orchestrator owns persistence and lifecycle. The labels describe reachable tool powers, not permission to exceed the dispatched task. See marketplace#236. In non-Claude runtimes, Claude frontmatter constraints may not apply unless the body restates them; see `docs/CROSS-CLI.md` and marketplace#218. Bash remains exposed where present and does not itself authorize indirect mutation.

Notes:

- All Profile A/B/D agents enforce LR-8 lint (Sprint W): they must deny `Write`, `Edit`, `NotebookEdit` plus `forgeplan_activate` (and Profile B additionally denies `forgeplan_reason` and `memory_retain`). The claim-tool split runs the OTHER way than an earlier revision of this line stated — measured against every agent frontmatter on disk (marketplace EVID-231): **Profile B denies the plural read `forgeplan_claims`** (exploration is Profile A/orchestrator territory, AGENT-AUTHORING-GUIDE §claim-hygiene) **and keeps the singular `forgeplan_claim`/`release`** — a reviewer must claim its artifact (Step 1) and release it in the finally-clause (Step 10). Smith (B-orchestrator) is the mirror image: denies `claim`/`release`, keeps plural `claims` for its pre-flight sweep. Read-only agents (research-analyst, coder-tdd) deny the singular claim because they never own work items.
- `coder` remains the general product-source `C-coder`; specialized `structurizr-architect` is restricted to assigned architecture model/report/layout/export files, not product source or infrastructure. The authorized orchestrator owns C-coder artifact claims. Writers sharing a checkout run sequentially.
- Skills (e.g. `structurizr-c4`, `methodology-check`, `decision`, `supersede`) are invoked by agents but are not themselves agents; use the real `structurizr-c4:structurizr-architect` worker for Claude dispatch.
- CANVAS's 7 role agents (`canvas-coordinator` master + `canvas-designer`, `canvas-guardian`, `canvas-tester`, `canvas-porter-storybook`, `canvas-coder`, `canvas-porter-framework`, `canvas-storybook-validator`) ship in the `agents-canvas` plugin — named inline in Row 14 and specified in RFC-021; they are not re-listed in the table above. `canvas-porter-framework` is dispatched only on the OPTIONAL, out-of-default multi-framework Spread path (future ADR-016) — the default pipeline (native single-framework, 5 phases) never dispatches it.

---

## Parallel dispatch & orchestration discipline

A master (smith, or a sub-cycle master like `canvas-coordinator` / `bmad-orchestrator`) that fans work out to several agents owns four invariants: **correct order**, **no same-file races**, **per-agent isolation**, and **generator ≠ verifier on every gate**. This section is the single cross-cutting reference for how to dispatch in parallel without breaking any of them. It uses the CANVAS Spread fan-out (Row 14 / RFC-021 FR-9 — the OPTIONAL, out-of-default multi-framework path) as a worked example, but applies to every multi-agent row above.

### Workflow tool vs AgentTeams — pick the primitive

| Primitive | Use when | Shape |
|---|---|---|
| **Workflow tool** (`parallel()` / `pipeline()`) | File-disjoint, long-running work with a fixed task graph known up front — e.g. the CANVAS Spread fan-out (one wrapper package per agent; OPTIONAL out-of-default multi-framework path). `parallel()` for the disjoint siblings, `pipeline()` for the serial gate chain. | The master declares the DAG; the harness schedules. Best when tasks are independent units with clear inputs/outputs. |
| **AgentTeams** (team-lead + teammates) | Coordinated work where the lead supervises, re-dispatches on findings, and the membership/plan evolves mid-run — e.g. a sprint/wave with a reviewer loop. | The team-lead is the orchestrator (Profile B-orchestrator); teammates are the workers. The lead owns the task graph, dispatches, gates, and never edits product files itself. |

Either way the master is the **team lead** — it routes and gates, it does not write product code (Profile B-orchestrator denylist — see `plugins/fpl-skills/AGENT-AUTHORING-GUIDE.md` § "Profile B-orchestrator").

### Sequencing — `blockedBy`, never fire-and-forget

Correct order is encoded as **`blockedBy` task dependencies**, not implied by dispatch order:

- A phase task is `blockedBy` its predecessor's **gate** task — the next phase starts only after the prior phase's C4 gate returns PASS.
- Parallel siblings are all `blockedBy` the same upstream gate; the downstream gate is `blockedBy` **all** of them (CANVAS optional Spread path: the 5 Spread tasks are `blockedBy` the code-gate PASS; Gate Parity is `blockedBy` all 5).
- **Gate chains stay serial.** A generator and its verifier are never run concurrently — the verifier reads the generator's frozen-or-pinned output in a fresh context (generator ≠ verifier, ADR-009/ADR-010). Serial phases that each consume the prior's output (CANVAS Capture → Vectorize → Assemble) are never parallelised.

### Strict file ownership — no two agents touch one file

Parallel fan-out is safe **only where the work is file-disjoint**. Each agent owns a disjoint file set (CANVAS optional Spread path: each `canvas-porter-framework` owns its own `packages/canvas-<framework>/` subtree). No two agents ever write the same file; if two units would touch one file, they are not siblings — sequence them with `blockedBy` instead. This is the same per-task file-ownership rule that governs sprint/wave dispatch.

### Isolation differs by writer kind

- **Concurrent code writers need separate, verified Git worktrees.** Select isolation explicitly at dispatch when the runtime supports it; otherwise launch workers from separately prepared worktrees. Verify the actual checkout and base before any writes. If isolation is unavailable, run serially. For the optional CANVAS Spread path, seed each worktree's own CANVAS state before its writer runs (FR-6).
- **Stateful stage chains stay in one checkout.** For enforced TDD, start the hook-enabled session from the chosen physical root and keep it through RED, verification and GREEN. Separate contexts do not imply separate working trees.
- **Doc / markdown / agent / skill writers run WITHOUT a worktree — on-branch (off-branch-leak rule).** A documentation or config writer dispatched into an isolated worktree writes its file off the working branch, and the change silently fails to land where the orchestrator expects (the "off-branch leak"). So markdown/agent/skill authors write **on the current branch**, staying race-free via **strict per-file ownership** (each owns distinct files) + **no git operations inside the writer** (the writer only edits; the orchestrator stages and commits). This is the inverse of the CODE-writer rule and is project canon for plugin-build doc work.

### Each agent in its own context

Every dispatch — generator or verifier — runs in a **fresh isolated context** (no shared mutable state between siblings). This is what makes generator ≠ verifier real: the verifier cannot inherit the generator's assumptions, and parallel siblings cannot interfere through shared memory.

### Cited canon (already in the repo)

- **Sprint/wave file-ownership** — each wave is independent parallel work under strict per-file ownership; dependent tasks go in the next wave (the `/sprint` + `/wave` discipline).
- **Explicit checkout binding** — the `isolation` field in `AGENT-AUTHORING-GUIDE.md` is optional, not a promise made by `agents-core:coder`.
- **`AGENT-AUTHORING-GUIDE.md` § "Profile A Step 11 — Declare `affected_files` for parallel dispatch"** — declaring `affected_files` is the input that lets `forgeplan_dispatch` bucket work into file-disjoint parallel siblings (no overlap → safe siblings; overlap → serial queue).
- **Ground-truth checkout verification** — verify the worker's physical Git top-level and intended base; check the resulting diff in that checkout, not a self-report (PROB-002 / RFC-011 / ADR-009).

---

## Evidence quality bar

Per CLAUDE.md (Sprint Z6 + EPIC-001 S11 BMAD layer), every Profile B EVID must satisfy three rules. Smith verifies these before letting `guardian` render its gate verdict.

1. **A `## Findings` section MUST exist with ≥1 line item.** Zero findings is not acceptable — it reads identically to "the reviewer didn't look". If after an adversarial pass the reviewer genuinely sees no gap, the section must contain one line stating so **plus ≥2 sentences** explaining what was specifically checked and why no gap was found. Default expectation is ≥1 finding.

2. **Verdict must be one of `PASS`, `CONCERNS`, `BLOCKER`** (no soft "looks good", no qualified "PASS with caveats" — those are CONCERNS). The verdict tag governs the orchestrator's next move: `PASS` → activate, `CONCERNS` → dispatch fixer + re-review, `BLOCKER` → halt pipeline, artifact stays draft.

3. **Cited methodology link MUST be present in the EVID body** — either the methodology name + source URL (from the cards above), or the canonical short-form `EPIC-001 4-layer pipeline S11` for adversarial reviews. Methodology-less EVIDs are CONCERNS.

For Standard+ artifacts, smith additionally checks the S10 FPF ADI EVID (≥3 hypotheses, including "do nothing") and — for any ADR touching ≥3 modules — the [native C4 delivery contract](../../../structurizr-c4/skills/structurizr-c4/references/forgeplan.md): resolve the actual `docs/c4/<ARTIFACT-ID>.md` report to DSL/JSON/evidence/review/static export, and require an independent review matching the current snapshot and required L1+L2 view keys. A Markdown file, legacy Mermaid diagram, stale JSON or unverified render alone does not satisfy C4. Missing runtime/skill/browser is a named gap, not a fallback; remediation is producer plus fresh independent review.

Tactical artifacts (row 5: trivial hotfix) are scoped to S12+S13 only; S10/S11 are marked N/A by `/methodology-check` and smith does not gate on them. The cost-of-process must scale with the risk-of-change — smith is explicit about which row is tactical so the team doesn't pay S10/S11 overhead twice.

---

## Routing map version

| Field | Value |
|---|---|
| Sprint | EPIC-002 Wave 1B |
| Catalog version at write | v1.71.0 |
| Forgeplan-aware agent count at write | 42 denylist-carriers (of 95 agents — the catalog-check definition) + 3 allowlist-backed Profile B reviewers (rows 8-9, 2026-09-05); every Agent index profile is checked against the declared tool surface by `routing-profile-check.js` |
| Rows | 14 (row 13 = TDD-first feature, RFC-012/ADR-010 — agents-tdd dispatch; row 14 = CANVAS design-system→code, RFC-021/ADR-010 — agents-canvas dispatch) |
| Methodology cards | 33 |
| Agent index coverage | `scripts/ci/routing-profile-check.js` reports the number of checked agents. |
| Last sync with CLAUDE.md | 2026-12-13 (marketplace#236 profile and SPARC dispatch reconciliation) |
