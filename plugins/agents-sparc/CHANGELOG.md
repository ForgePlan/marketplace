# Changelog

All notable changes to `agents-sparc` are documented here.

## [1.12.0] — 2026-12-12

### Fixed
- `/sparc` assigns one dispatcher per phase. A coordinator that cannot launch workers hands the next phase to the main session. Independent checks and activation approvals still apply.

## [1.10.0] — 2026-12-08

### Fixed
- Refinement delegates an enforced-TDD run to the TDD orchestrator in one checkout. Ordinary red-green-refactor remains separate.
- Specification and architecture keep their claims and artifact operations in the selected workspace.

## Release notes migrated from the plugin manifest — 2026-09-10

Until this file existed, every release appended its notes to the `description` field in
`.claude-plugin/plugin.json`. That field is what a user reads when browsing the marketplace, and it
had grown into a changelog — for this plugin, 2732 characters of it. The text below is that field,
**preserved verbatim** at the moment it was moved here; the manifest now carries a description of
what the plugin is and when to use it, per `CONTRIBUTING.md`.

Nothing was rewritten or summarised on the way across. Entries are in the order they had accumulated,
which is not strictly chronological — releases were appended wherever the previous author put them.

---

v1.3.2: ADR-012 internal codename rendered hook-gate (was a Russian codename) in shipped artifacts — sparc-orchestrator + /sparc skill; terminology only, no behavior change. v1.5.2: pseudocode and refinement document their constraint model — the tools: allowlist omits every forgeplan tool, a stronger guarantee than a denylist; 'no denylist' is not 'unconstrained' (marketplace#236). v1.3.1: /sparc skill Step 2 reframed - hook-gate=No means the MAIN SESSION orchestrates the walk (dispatches phase agents directly); a dispatched sparc-orchestrator subagent cannot nest-dispatch (it is a planner/guardrail, not an executor) - per the RFC-016 live dogfood (EVID-165). SPARC development methodology agents: orchestrator with quality gates, plus 4 phase specialists (specification, pseudocode, architecture, refinement/TDD). v1.3.0: THIRD instance of the AD/AID-PDLC sub-cycle contract (ADR-010 / RFC-016) — sparc-orchestrator finished to a contract-conformant Profile B-orchestrator (disallowedTools denylist + Task-dispatch + C1-C6 framing; closes the LR-8 tools allowlist / EVID-153 F2) + NEW /sparc skill (5-phase master-coordinated walk: Specification→Pseudocode→Architecture→Refinement→Completion, mandatory per-gate independent C4, Pseudocode-absorption, Refinement→TDD delegation). hook-gate=No — no hook, no lib, no init. v1.2.2: refinement notes enforced-TDD delegation (RFC-012) — RED test-writing delegates to agents-tdd:coder-tdd and GREEN to agents-core:coder; refinement retains refactor-after-green. v1.2: ALL 5 agents canonical-lint compliant — sparc-orchestrator + pseudocode + refinement migrated to model=opus|sonnet, hex colors, bilingual EN/RU/Triggers descriptions (legacy lint warnings eliminated). 100% of agents-sparc pack passes LR-1..LR-3. specification + architecture remain forgeplan-aware Profile A (PRD-026 Phase 3 batch 1). v1.6.0: Каждый агент пакета получил секцию `## Model tier`: какой ЯРУС нужен его работе и почему ярус задаёт самая трудная стадия, а не самая частая. Там же сказано, что значение `model:` во фронтматтере — привязка Claude Code, а не требование: в OMP/OpenCode/Codex/Gemini этих имён нет, надо подставить модель своего яруса и при промахе промахиваться ВВЕРХ. Лестница ярусов — `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2, здесь она не пересказывается. Memory-denylist fix: the relay grew 13 -> 27 tools and every agent denylist kept naming the old three, so document_delete (irreversible, cascades to every fact from a document), bank_config_set, memory_invalidate, mental_model_clear and directive_delete became reachable by every memory-restricted agent. All denylists completed from one source (fpl-hsmem MEMORY_WRITE_TOOLS) and held there by a new CI gate with a 4-case self-test.
