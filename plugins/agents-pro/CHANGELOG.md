# Changelog

All notable changes to `agents-pro` are documented here.

## [1.37.0] — 2026-12-12

### Fixed
- Smith points to the SPARC execution contract. Domain, analysis and platform specialists distinguish read-only investigation from assigned local edits and leave ForgePlan writes to authorized roles.

## [1.33.0] — 2026-12-08

### Fixed
- Smith distinguishes expired evidence from old drafts and uses the selected workspace for claim checks.

## Release notes migrated from the plugin manifest — 2026-09-10

Until this file existed, every release appended its notes to the `description` field in
`.claude-plugin/plugin.json`. That field is what a user reads when browsing the marketplace, and it
had grown into a changelog — for this plugin, 3997 characters of it. The text below is that field,
**preserved verbatim** at the moment it was moved here; the manifest now carries a description of
what the plugin is and when to use it, per `CONTRIBUTING.md`.

Nothing was rewritten or summarised on the way across. Entries are in the order they had accumulated,
which is not strictly chronological — releases were appended wherever the previous author put them.

---

Professional specialist agents: security experts, architecture reviewers, creative tools, research analysts, infrastructure engineers, plus pipeline-canonical roles. v1.23.0: injection-analyst and pii-detector lose Write/Edit — a B-labelled reviewer that can edit sources is not a reviewer (marketplace#236, EVID-231; the label was advisory, the allowlist now backs it). v1.22.0: guardian gains the discovery-discipline row (ADR-023 D4 / marketplace#239 item 4): a Standard+ PRD with absent/empty Non-Goals or no user-job statement → CONCERNS — structural presence check only, never a judgement of discovery quality (ADR-009 line). v1.21.0: guardian's denylist finally contains forgeplan_activate — the body declared activation forbidden three times while the frontmatter permitted it, making the activation gate the one Profile B agent structurally able to activate (EVID-231; the LR-8 lint only fires on agents that already deny activate, so it silently skipped the gap). v1.14.0: marketplace#165/#166/#167 agent hardening - architect-reviewer + guardian get a StructuredOutput-precedence HARD RULE (under a Workflow schema the terminal StructuredOutput call wins over the EVIDENCE-writing default) + a mandatory finally-release on every exit path (a crashed reviewer never leaks its claim) + an orchestrator pre-dispatch/sweep note; smith pre-flight reads forgeplan_claims + activity_stats + journal for a health digest and never routes onto a live-claimed artifact (HARD RULE 11). v1.12.0: RFC-011 FR-3 — ground-truth verification clause (Step 4.5 + HARD RULE + ## Ground-truth verification EVID section) added to 5 Profile B reviewers (security-expert, architect-reviewer, system-dev, evidence-recorder, artifact-reviewer) + guardian gate row; empty git diff on a claimed change is a BLOCKER even when tests are green (PROB-002 / ADR-009 / ML-13). v1.11.0: EPIC-003 / Sprint AA PRD-067/069 — guardian Step 5 verdict matrix +2 new rows: C4 CONCERNS (≥3-module ADR without docs/c4 file, Sprint Z9 PRD-060 implementation) + OpenSpec BLOCKER (supersede without ## Delta-spec, Sprint Z8 PRD-058 activation gate). Closes G2+G4 methodology auto-enforcement gaps. v1.10.1: EPIC-002 niceties patch. v1.10.0: EPIC-002 PRD-062 — new `smith` master-orchestrator agent (Profile B-orchestrator). v1.9.4: Sprint Z9 — adr-architect C4 dispatch. v1.9.3: Sprint Z7 — guardian ADI BLOCKER row. v1.20.0: artifact-author stops sending EPIC creation to an agent that does not create EPICs — `goal-planner` is the EPIC's consumer (it decomposes a parent into RFCs), not its author, and the CRUD-R-A CREATE row now names which kinds have a specialist and which four do not (marketplace#234). v1.26.0: Каждый агент пакета получил секцию `## Model tier`: какой ЯРУС нужен его работе и почему ярус задаёт самая трудная стадия, а не самая частая. Там же сказано, что значение `model:` во фронтматтере — привязка Claude Code, а не требование: в OMP/OpenCode/Codex/Gemini этих имён нет, надо подставить модель своего яруса и при промахе промахиваться ВВЕРХ. Лестница ярусов — `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2, здесь она не пересказывается. v1.27.0: Каждый агент пакета получил секцию `## Model tier`: какой ЯРУС нужен его работе и почему ярус задаёт самая трудная стадия, а не самая частая. Там же сказано, что значение `model:` во фронтматтере — привязка Claude Code, а не требование: в OMP/OpenCode/Codex/Gemini этих имён нет, надо подставить модель своего яруса и при промахе промахиваться ВВЕРХ. Лестница ярусов — `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2, здесь она не пересказывается. Memory-denylist fix: the relay grew 13 -> 27 tools and every agent denylist kept naming the old three, so document_delete (irreversible, cascades to every fact from a document), bank_config_set, memory_invalidate, mental_model_clear and directive_delete became reachable by every memory-restricted agent. All denylists completed from one source (fpl-hsmem MEMORY_WRITE_TOOLS) and held there by a new CI gate with a 4-case self-test.
