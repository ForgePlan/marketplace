# Changelog

All notable changes to `forgeplan-workflow` are documented here.

## [1.28.0] — 2026-12-12

### Fixed
- `/forge-cycle` checks partial results before retrying work and uses one SPARC dispatcher. The advisor points to `/sparc` for a feature in an existing system.

## [1.25.0] — 2026-12-08

### Fixed
- Use the supported Claude Code command payload in the safety hook.
- Match ForgePlan 0.39.1 reasoning, evidence and artifact calls. Keep the claim owner and selected workspace explicit.

## Release notes migrated from the plugin manifest — 2026-09-10

Until this file existed, every release appended its notes to the `description` field in
`.claude-plugin/plugin.json`. That field is what a user reads when browsing the marketplace, and it
had grown into a changelog — for this plugin, 3751 characters of it. The text below is that field,
**preserved verbatim** at the moment it was moved here; the manifest now carries a description of
what the plugin is and when to use it, per `CONTRIBUTING.md`.

Nothing was rewritten or summarised on the way across. Entries are in the order they had accumulated,
which is not strictly chronological — releases were appended wherever the previous author put them.

---

Structured engineering workflow for forgeplan users. v1.21.0: ADR-024 wave 1 — NEW Step 9.7 «The ship sub-stage (Standard, Deep and Critical)»: fixes what shipped (tag/catalog version/merge SHA) and registers the observation window as a parseable date-row in NOTE-013; Phase 7.3 absorbed by Step 9.5 and deleted (same tool, same call, plus a 'Phase' heading inside a 'Step' — the ADR-022 register collision in the executor's own headings); the changelog tool is now invoked in exactly one section (POST-2 holds mechanically: 2 hits, both in Step 9.5). v1.20.0: Step 1 reads forgeplan status + session — two one-glance tools no pipeline path ever invoked; a stale session phase now gets said out loud instead of silently contradicting the cycle (marketplace#263). v1.19.0: the last two unwired stages get steps — Step 2.5 dispatches brief-intake when a task arrives as a raw idea, Step 4.4 dispatches goal-planner with forgeplan_decompose at Deep+ (the tool was named everywhere and invoked nowhere on the pipeline path), and Step 8a actually dispatches guardian before activation — the matrix named it activate.primary while the executor ran review+activate inline and promised guardian only in prose (EVID-231). Provides /forge-cycle (full SDLC cycle) and /forge-audit (multi-expert review), methodology knowledge base, quality gate hooks. Requires forgeplan CLI. v1.18.0: the pipeline's last two unexecuted stages now run - Step 4.65 grew a second half that calls /estimate at Deep+ (the depth half already existed; the effort half never did), and a new Step 10 runs /wrap after the commit, because `forgeplan drift` before the commit measures a working tree nobody else can see. Step 0.5 documents the `skill:<name>` sentinel and states what it does on a miss: say the skill is missing and continue - never silently skip the stage, never substitute an agent for it (marketplace#233, #234). v1.13.0: /forge-cycle codifies the autonomous build-workflow discipline (marketplace#169) - Step 4.6 bakes the project's hard constraints verbatim into the Build dispatch prompt (catch spec-vs-constraint violations at design time), a spec-as-built reconciliation gate before Step 8 activation (an omitted-by-redline PRD/RFC mandate must be reconciled in the artifact body first), and a self-verify + claim-sweep discipline when a Step 6.5/6.6 reviewer dispatch crashes outright. v1.12.0: Sprint Z7 PRD-059 — /forge-cycle Step 4.5 FPF ADI mandatory for Standard+ (≥3 hypotheses required; guardian BLOCKER when no ADI EVID). v1.11.0: Sprint Z6 PRD-057 — /forge-cycle Step 6.5 BMAD adversarial review mandatory for Standard+ (guardian BLOCKER when zero Profile B EVID). v1.10: PRD-034 Sprint F — /forge-cycle template clarified (Anomaly #1 fix) + Phase 6.7/Step 7.7 live-smoke discipline check (Anomaly #11 wiring). v1.9.1: forge-advisor agent canonical-lint compliant. v1.22.0: Каждый агент пакета получил секцию `## Model tier`: какой ЯРУС нужен его работе и почему ярус задаёт самая трудная стадия, а не самая частая. Там же сказано, что значение `model:` во фронтматтере — привязка Claude Code, а не требование: в OMP/OpenCode/Codex/Gemini этих имён нет, надо подставить модель своего яруса и при промахе промахиваться ВВЕРХ. Лестница ярусов — `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2, здесь она не пересказывается. v1.23.0: Каждый агент пакета получил секцию `## Model tier`: какой ЯРУС нужен его работе и почему ярус задаёт самая трудная стадия, а не самая частая. Там же сказано, что значение `model:` во фронтматтере — привязка Claude Code, а не требование: в OMP/OpenCode/Codex/Gemini этих имён нет, надо подставить модель своего яруса и при промахе промахиваться ВВЕРХ. Лестница ярусов — `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2, здесь она не пересказывается.
