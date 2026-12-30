# Changelog

All notable changes to the ForgePlan Marketplace will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> **Backfill (Sprint BB / PRD-071)**: entries from v1.24.0 through v1.73.0 reconstructed from git log + merged PR titles. Per-plugin version history is out-of-scope; catalog `metadata.version` is the index. For per-plugin details see each plugin's description field in `marketplace.json`.
>
> **Timezone note**: dates reported in local timezone of the reconstruction. UTC merge time may differ by ≤1 day at midnight boundaries (e.g., v1.72.0 / v1.59.0 / v1.58.0 entries reported as local-day but PR merged just after UTC midnight). Chronological ordering is preserved either way.
>
> **Backfill (marketplace#250)**: entries v1.133.0 through v1.139.0 were written after the fact, each from the commit that carried its catalog bump. Where a change merged between two bumps and shipped without a version of its own, it is recorded under the release that first delivered it — the plugin cache is keyed on version, so an unbumped change reaches no user until the next bump.

## [1.205.0] - 2026-12-30

### Fixed
- `fpl-skills` 2.14.2: Skill Guard distinguishes more shell commands from quoted examples and comments. The context label does not change whether a finding is reported.

## [1.204.0] - 2026-12-30

### Fixed
- `fpl-skills` 2.14.1: cached copies of unchanged Skill Guard reference files no longer block snapshots after an upgrade.

## [1.203.0] - 2026-12-30

### Changed
- `fpl-skills` 2.14.0: Skill Guard supports explicitly selected external directories and reports download context. Setup and bootstrap share dependency installation rules.

## [1.202.0] - 2026-12-30

### Changed
- `fpl-skills 2.13.0`: Agent Doctor distinguishes references from examples and groups findings across client copies. The issue tracker template explains how to check prior decisions without requiring an extra skill.

## [1.201.0] - 2026-12-30

### Changed
- `fpl-hsmem 4.0.0`: use `hindsight-bootstrap` and `hindsight-diagnose` for memory operations. The short names belong to project setup and debugging in `fpl-skills`.
- `fpl-skills 2.12.0`: Agent Doctor reports routing ambiguity, client differences, broken references and portability issues.

## [1.200.0] - 2026-12-29

### Changed
- `fpl-skills 2.11.0` reports each skill's installed-copy classification as `single`, `identical-mirror`, `older-cache-version`, or `content-conflict`, while retaining the legacy JSON `status` values `single`, `mirrored`, and `on-disk-conflict`. Older cache versions and differing content remain review findings; no files are changed automatically.

## [1.199.0] - 2026-12-29

### Added
- `fpl-skills 2.10.0` documents Agent Doctor for explicit read-only diagnostics and manual, blind routing evaluation. Optional OMP and agnix checks require trusted executables and consent; no automatic changes are made.
- The fpl-skills catalog count is now 47.
## [1.198.1] - 2026-12-29

### Changed
- `fpl-skills 2.9.1` presents default human-readable Skill Guard results in a compact ASCII summary table. Counts for known IOC matches, review findings, warnings, and errors stay separate; warning overlap is called out, and action priority is explicit. Detailed examples, exact scope and options, JSON output, exit codes, snapshot behavior, and detection are unchanged.

## [1.198.0] - 2026-12-29

### Added
- `fpl-skills 2.9.0` includes [Skill Guard](plugins/fpl-skills/skills/skill-guard/README.md) for offline checks of agent skills, installation sources and changes since a local snapshot.

## [1.197.0] - 2026-12-13

### Changed
- `fpl-skills 2.8.0` and `agents-sparc 1.13.0` keep task routing and feature workflows proportional, reusing applicable active decisions and allowing independently ready slices to proceed.
- `agents-pro 1.38.0` clarifies bounded diagnosis routes without weakening explicitly requested full workflows or applicable safety gates.
- `forgeplan-orchestra 3.8.0` separates tracker inspection, narrow status or checklist updates, and task execution. Its seven gated stages apply to execution.
- `fpl-hsmem 3.9.0` and Smith onboarding treat memory as optional and project-opt-in, use the configured endpoint and verified bank, and do not assume Docker or automatic retention.

## [1.196.0] - 2026-12-12

### Fixed
- `fpl-skills 2.7.0` respects the phases users already authorized, tells affected owners which decisions changed, and checks existing outputs before retrying interrupted work. Smith distinguishes local file writers from read-only researchers and artifact authors.
- `agents-sparc 1.12.0` gives each phase one dispatcher. A coordinator without nested dispatch returns the next step to the main session instead of trying to launch workers.
- `agents-core 2.2.0` and `agents-pro 1.37.0` keep diagnostic assignments read-only even when the specialist has local write tools. No tool permissions changed.
- `forgeplan-workflow 1.28.0` applies the same dispatch and recovery rules in `/forge-cycle`. The advisors, including `dev-toolkit 1.12.0`, point to `/sparc` for feature work rather than promising automatic execution from `/sprint`.

## [1.195.0] - 2026-12-12

### Fixed
- **Marketplace v2.9.0:** `fpl-skills 2.6.0` reports malformed ADR triggers with their line numbers. New decisions reopen when any trigger fires. Existing decisions that explicitly require all triggers retain that rule.
- `agents-pro 1.36.0` distinguishes broken trigger syntax from older prose, checks the substance of ADI evidence, and keeps findings stable between reviews.
- `forgeplan-workflow 1.27.0` pauses on unresolved concerns without automatically repeating the same review. Required approvals and the existing zero-findings policy remain in effect.

## [1.194.0] - 2026-12-12

### Changed
- **Marketplace v2.8.0:** `fpl-skills 2.5.0` sizes research and sprint teams by independent work and context needs. Workflows select tools for the current task without changing permissions or required reviews.
- Updated English and Russian first-use and upgrade instructions for Claude Code and OMP.

## [1.193.0] - 2026-12-12

### Changed
- **Marketplace v2.7.0:** agent handoffs are traceable when work is partial, while independent checks are preserved. Plugin releases: `fpl-skills 2.4.0`, `agents-pro 1.35.0`, `agents-sparc 1.11.0`, `agents-tdd 0.8.0`, `agents-bmad 0.9.0`, `agents-canvas 1.8.0`, and `dev-toolkit 1.11.0`.

## [1.192.0] - 2026-12-12

### Changed
- **Marketplace v2.6.0:** workflow agents reuse verified context without bypassing review or activation. Plugin releases: `fpl-skills 2.3.0`, `forgeplan-workflow 1.26.0`, `agents-core 2.1.0`, `agents-pro 1.34.0`, and `agents-bmad 0.8.0`.

## [1.191.0] - 2026-12-08

### Security
- `fpl-hsmem 3.8.0` pins MCP SDK `1.32.0`, outside the six reported affected ranges. The distributed bundles are rebuilt from that dependency.
- `dev-toolkit 1.10.0`, `forgeplan-workflow 1.25.0` and `fpl-skills 2.2.0` use the supported Claude Code hook payload for command policy checks; `laws-of-ux 1.7.0`, `slopocop 2.1.0` and `forgeplan-orchestra 3.7.0` restore hints on the same payload.

### Changed
- **Breaking in `agents-core 2.0.0`:** `coder` no longer creates a worktree by default. The orchestrator supplies the checkout and owns the RFC claim. Launch concurrent code writers in verified separate worktrees.
- `agents-tdd 0.7.0` keeps RED, independent verification and GREEN in one hook-enabled checkout. GREEN source writes require a readable SPEC that matches the frozen hash. `agents-bmad 0.7.0`, `agents-sparc 1.10.0` and the dispatch guides use the corresponding checkout contracts.

### Fixed
- `forgeplan-workflow 1.25.0`, `forgeplan-brownfield-pack 1.9.0`, `agents-pro 1.33.0` and `agents-canvas 1.7.0` align artifact and review instructions with ForgePlan 0.39.1 signatures and workspace selection.
- Report templates load from the installed skills. `slopocop-design 1.2.0` includes Hallmark's theme CSS, including Lumen Day, for offline use. `fp-cookbook 1.3.1` and `cc-best 1.1.7` document the current dispatch and packaging contracts.
- Validation checks catalog-to-manifest versions, exact interop alias targets and audited package resources. `slopocop-code 1.5.0` documents Java and PHP scanning and runs the packaged scanner tests in local validation and CI.

## [1.190.0] - 2026-12-08

### Added
- `fpl-skills 2.1.0` and `agents-pro 1.32.0`: `/research` and the research analyst can read an explicitly approved Constellation. MCP setup keeps the full workspace server and adds a separate read connection only on request.

### Fixed
- `fp-cookbook 1.3.0` and `fpl-skills 2.1.0`: corrected ForgePlan CLI/MCP examples for authoring, restoring and finding evidence. Checks distinguish current linked evidence from retired packs and text references.
- `forgeplan-workflow 1.24.0` and `forgeplan-map-pack 0.26.0`: clarified the selected workspace for local calls and repaired the audit CLI fallback. Federated results do not set a write target or replace the local map's graph.

## [1.189.1] - 2026-11-01

### Fixed
- `fpl-skills 2.0.1`: исправлен контракт загрузки общих ресурсов Smith. `templates/` разрешается от реального установленного файла skill и читается обычным файловым инструментом, а не выходом `../..` из host-specific URI.
- Во всех четырёх entrypoints описаны runtime-independent пути; dispatch передаёт разрешённые ресурсы. Bootstrap не полагается на `${CLAUDE_PLUGIN_ROOT}` другого CLI.
- Шаблоны не дублируются и не перемещаются; установленный кеш не патчится. Проверка полного архивированного/распакованного пакета и текущих OMP aliases различает физические корни источников. Каталоги Claude и OMP согласованы.
- `fpl-hsmem 3.7.3`: при фактическом запуске Linux bubblewrap CI выявил writable временный корень проекта. Корень теперь remount read-only, отдельный scratch bind остаётся writable; существующая проверка записи в проект не ослаблена.

## [1.189.0] - 2026-10-17

### Added
- `structurizr-c4 0.2.1` как основной C4-инструмент: нативные DSL/JSON, сохранённая раскладка, независимое review и проверяемый static export. Канонический процесс находится в portable skill, а не в Claude-специфичной команде; адаптеры объявлены для Claude Code и OMP, остальные агенты используют тот же skill.
- Плагин включён в профили `forgeplan-core`, `developer`, `security`, `agents`, `full`; обязательные `structurizr` и `python3` устанавливаются явно. Совместимый loader не переносит политики прав другого клиента.

### Changed
- Производители ADR/RFC и условный brownfield handoff используют нативную C4-модель; reviewers, methodology-check и guardian сверяют snapshot, DSL/JSON, сохранённые views и экспорт.
- Operating contract v4 в `fpl-init` поддерживает upgrade v1/v2/v3, сохраняет внешний пользовательский текст и при повторе ничего не меняет. Версии интеграции: `agents-pro 1.31.0`, `agents-sparc 1.9.0`, `forgeplan-brownfield-pack 1.8.0`.

### Removed
- **BREAKING (`fpl-skills 2.0.0`):** удалены публичный Mermaid entrypoint `/c4-diagram` и его interop alias без redirect. Новые модели создаются через portable `structurizr-c4`; неизменённые исторические диаграммы и Markdown importer сохранены.

### Fixed
- Динамический response-маршрут следует фактическому направлению нативного SVG без подмены модельных IDs; ненулевой терминальный подход сохраняет правильное направление стрелки после editor save, полного reload и static export.
- Владение viewer требует точного workspace и времени запуска экземпляра PID; совпадение префикса пути или повторно использованный PID больше не разрешает остановку процесса.
- Исправлены девять ссылок на канонический C4-контракт. Нативный Request/Response smoke, package/interop и initializer checks выполнены; это не заявление о новом полном L1/L2 или model-driven запуске каждого клиента.
- Сохранены актуальные Hindsight 3.7 и Slopocop 2.0 из `main`; OMP-каталог пересобран без отдельной копии процесса.
- После объединения с Hindsight 3.7 denylist producer дополнен обоими точными именами `memory_retain_batch`; ограничение «не мутировать память» остаётся и в переносимом теле роли.

## [1.188.2] - 2026-10-17

### Added
- `forgeplan-map-pack 0.25.0`: перевод `map.json` в LikeC4 и проверка семантики по нативному JSON-экспорту. Скрипты доступны любому агенту с Node.js и установленным LikeC4.

### Fixed
- Сохранены канонический namespace по умолчанию, направление и явные IDs динамических связей. Неизвестный тип связи, неразрешимый flow и потерянный участок цепочки больше не могут завершиться `MATCH`.
- Идентификаторы с ведущим дефисом нормализуются в допустимые LikeC4 IDs без коллизий. OMP-каталог пересобран с тем же составом и версиями.
- Динамические шаги проверяются по фактическим нативным relationship IDs, подписи и направлению стрелки. LikeC4 1.59.3 не умеет выбрать точное подмножество параллельных связей: такой flow явно отклоняется, а не получает ложный `MATCH`.
## [1.188.1] - 2026-10-17

### Fixed
- `fpl-hsmem 3.7.2`: исторические измерения привязаны к dirty working copy, а не только к HEAD. Удалены неподтверждённые числа «на диске»; matching files отделены от tracked paths и просмотренных файлов.
- Сравнение поиска больше не приписывает разницу `rg` / `rg -uu` только ignore-правилам: hidden-режим и остальные ограничения названы отдельно.
- Сохранён контракт Hindsight 3.7 с project opt-in и default-off hooks; версии package/plugin/catalog согласованы, каталог OMP пересобран.

## [1.188.0] - 2026-10-17

### Fixed
- `fpl-hsmem 3.7.1`: проверки выбора банка используют текущий project-only контракт `banks` / `defaultBank` и проверяют все применимые hooks, не только первый.
- Настроенные команды выполняются с сохранением аргументов и независимой сетевой изоляцией ОС; невозможность изоляции — ошибка, не `PASS`. Переменные URL/token больше не считаются песочницей.
- Отрицательные контроли и безопасные локальные пробы покрывают поздний hook с другим банком, пути с пробелами, переопределение URL и дочерний POST. Версии plugin/package/catalog согласованы; каталог OMP пересобран.
## [1.187.1] - 2026-10-16

### Fixed
- Удалён частичный Codex-каталог `.agents/plugins/marketplace.json`, который перекрывал полный каталог, менял имя `ForgePlan-marketplace` на `forgeplan-marketplace` и блокировал обновление существующих Git-установок.
- Codex снова использует полный `.claude-plugin/marketplace.json`: прежние идентификаторы плагинов и записи доверия хукам сохраняются. Native-манифест и хуки Slopocop остаются Codex-specific; `.agents/skills` не меняется.
- Исправлены команды установки и обновления Slopocop в Codex. Нижний регистр имени каталога OMP не переносится в настройки Codex.

## [1.187.0] - 2026-10-16

### Changed
- **BREAKING — `slopocop 2.0.0`:** Rename the public communication skill from `palych` to `slopocop` (`skills/slopocop`, `.agents/skills/slopocop`) and the OMP entrypoint from `omp/palych.mjs` to `omp/slopocop.mjs`. Public controls now use `Enable Slopocop` / `Turn off Slopocop`, with Slopocop-only default-mode controls; old public names and aliases are removed.
- Present Slopocop as an additional communication instruction layer, not a replacement, per-reply editor or evaluator. Preserve the communication rules and `Development replies`, along with the existing humanizer patterns, commands and cross-agent activation routes.
- Brand new state, managed instruction blocks, backups and adapter messages as Slopocop. Preserve the upstream MIT notice and pinned source/SHA attribution.

### Fixed
- Import validated pre-2.0 Claude/Codex mode data only when no Slopocop state exists, preserving OFF modes and explicit session overrides; an explicit `--state-dir` never consults legacy default state.
- Validate and replace one intact pre-2.0 managed instruction block on explicit reinstall rather than adding a duplicate. Edited or ambiguous blocks remain errors; uninstall can remove the integrity-checked old or new block without a source core.

## [1.186.0] - 2026-10-16

### Added
- `slopocop 1.4.0`: единый профиль Palych для краткой инженерной переписки на RU/EN. Ядро закреплено на `ponomr/palych@3d6509a606ac5567d5b354c41d2b04af3c194adf` под MIT; новые сложные термины поясняются при первом появлении, жанр запрошенного материала сохраняется.
- Native-расширение OMP загружает профиль после установки плагина без вызова скилла. Явный ON/OFF следует активной ветке сессии и восстанавливается после compact; остальные системные инструкции сохраняются.
- Codex получил собственные manifest/hooks и каталог `.agents/plugins/marketplace.json`; требуется штатное доверие хукам. Claude Code использует общий адаптер с отдельным состоянием.
- Общий `scripts/activate.py` включает профиль через явно выбранный startup-файл любого агента: сохраняет чужой текст и права, делает резервную копию, поддерживает проверку, обновление и удаление своего блока.
- Portable alias `.agents/skills/palych` и регрессионные проверки установки, переходов режима, повреждённого состояния, отсутствующего ядра, безопасного session ID и конкурентных сохранений.

### Changed
- Humanizer-скиллы и команды редактируют явно заданную прозу, а не задают постоянный литературный голос coding-агенту. Каталоги паттернов и сканеры не изменены.
- Уточнён cross-CLI контракт: native-автоматизация зависит от клиента. В OMP 18.11.1 один `--plugin-dir` не загружает `omp.extensions`; общий способ через startup-инструкции требует, чтобы клиент действительно читал выбранный файл.

### Fixed
- Включённый Codex fork получает metadata и команду переключения для дочерней беседы, а не унаследованную команду родителя; повторная передача ядра по-прежнему подавляется.
- Удаление общего управляемого блока не требует сохранившегося исходного ядра.
- Режим OMP не перетекает из соседних веток; наличие имени файла журнала не выдаётся за подтверждённую запись на диск.
## [1.171.0] - 2026-09-08

### Every agent is now bound to the tier it asks for — and the binding disproved four ratings

Last release gave all 96 agents a stated tier. This one makes the frontmatter agree with it. The
mapping is **derived, not chosen**: §6.2 of the guide gives a model tier per task tier, §6.4 names
which model serves each, and Claude appears at exactly two of those rungs — Opus 5 at A+/A++ and
Haiku 4.5 at C. Tiers A and B list no Claude model at all, so tier A has no exact rung in this
runtime and resolves upward, per the ladder's own instruction to miss upward.

**22 bindings moved: 7 up, 11 down, plus 4 ratings corrected by the exercise itself.**

- **Up (7, to `opus`)** — `production-validator` and `claims-authorizer` (A+), `tdd-london` and
  `canvas-porter-storybook` (A), `debugger`, `error-detective`, `platform-engineer` (B++). The first
  is the one that mattered most: the last check before a deployment that does not roll back.
- **Down (11)** — ten C+ agents to `haiku` (the four hook-triggered advisors, the map-pack scanners,
  `search-specialist`, `api-docs-engineer`, `project-board-manager`) and `map-orchestrator` from
  `opus` to `sonnet`, which is allowed because *not weaker* permits equal and its own generators sit
  at `sonnet`. **No reviewer sits at `haiku`** — that boundary is the point, not an accident.
- **Four ratings were wrong and the binding is what proved it.** Trying to bind them produced results
  the guide's own rules forbid:
  - `artifact-reviewer` B+ → **A**. It audits artifacts authored at tier A; binding it below the work
    it reviews would make it a rubber stamp by construction (§6.5 rule 2: a verifier is never weaker
    than its generator). The rating was wrong, not the rule.
  - `docs-scanner`, `evidence-recorder`, `artifact-maintainer` C+ → **B**. Each one's load-bearing
    rule is a **refusal** — never invent narration, never infer the verdict, never rewrite meaning
    under the name of a fix. A refusal held under pressure is the first thing to soften on a smaller
    model, so the mechanical tier was the wrong home. The other C+ agents kept their rating: their
    risk is *being wrong*, not being talked out of a rule.
- **The derived table now lives in `AGENT-AUTHORING-GUIDE.md`** beside the three model bullets, with
  both overriding constraints written down. The bullets describe the shape of the work; the tier
  decides the value. Leaving that mapping in someone's head is how the next agent drifts.

Distribution afterwards: **60 `sonnet` · 32 `opus` · 10 `haiku`** across the 95 agents that carry a
tier. 19 plugins minor-bumped.

## [1.170.0] - 2026-09-08

### Every agent now states the tier its work needs, not just the name of a Claude model

`model: opus | sonnet | haiku` is Claude Code's vocabulary. OMP, OpenCode, Codex and Gemini CLI read
the same agent files, find nothing they recognise, and fall back to their own default — which may sit
well below what the agent needs. The requirement is a **tier**; the frontmatter value is a binding.
The rule landed last release; this one applies it to all **96** agents, one judgement at a time.

- **Each section names the hardest thing the agent does and why that, not the most frequent thing,
  sets the floor.** One `model:` covers a whole agent, so an agent spending nine turns in ten on
  mechanical work and one on a quality gate is priced by the gate.
- **Each says what going under-tier actually costs** — concretely, per agent. "Under-tier it reports
  a flake as a regression, or a regression as a flake." Not "quality may suffer".
- **The ladder is referenced, never restated.** The nine task tiers (cost of error × reversibility ×
  presence of an external oracle) stay in `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2. Copying them into 96
  files is how a single source becomes ninety-six drifting ones.
- **Distribution across the 96**: 30 at B, 24 at B+, 18 at A, 13 at C+, 8 at A+, 3 at B++, 1 at A++.
  The single A++ is `distributed-systems-expert` — consensus-protocol choice, where the failure mode
  is rare, catastrophic, and cannot be tested into existence.
- **Seven agents ask for a tier that looks above their current binding** and are flagged rather than
  silently re-bound, because changing a model is a cost decision that belongs to whoever pays for it:
  `production-validator` (A+), `claims-authorizer` (A+), `tdd-london` (A), `canvas-porter-storybook`
  (A), `debugger`, `error-detective`, `platform-engineer` (B++) — all on `sonnet`. The first is the
  sharpest: it is the last check before a deployment that does not roll back.
- **A counting correction.** An earlier sweep reported 102 agent files; six of those are cc-best
  documentation sections that happen to live under an `agents/` path. The real count is **96**, which
  is what `catalog-check` has been asserting all along.

19 plugins carry the change and are minor-bumped accordingly.

## [1.169.0] - 2026-09-08

### The last two gates that said "passed" without saying over what

Twelve of the fourteen CI gates already reported their coverage — "425 files scanned", "27 index
rows", "23 plugins". Two did not: `check-unicode-safety` and `validate-no-personal-paths` printed a
bare "passed". Over zero files that sentence is still true and completely worthless, and a
mis-pointed scan root is exactly how a scanner goes quietly blind — the same defect class as the
mirror sync that stayed green for months while its push path never ran.

- **Both gates now count what they actually opened** and print it: 2176 text files scanned for the
  unicode check, 2043 shipped files for the personal-path check.
- **Both refuse a zero-coverage pass.** No files found under the scan root is now an error naming the
  root, not a very fast success.
- **A negative control each, four cases apiece** — must-fire on a real violation, must-refuse on an
  empty root, must-NOT-fire on a clean tree, and must-NOT-fire on the gate's **deliberate carve-out**:
  VS16 after a status emoji for the unicode gate (banning it would break this repo's own house style),
  a placeholder username for the path gate. Guarding a carve-out stops someone "tightening" a gate
  back into a known bug.
- **The fixtures are generated in a temp directory and the self-tests are written without the
  dangerous characters in them.** The first draft embedded a literal zero-width space, and the real
  gate caught it at `check-unicode-safety.selftest.sh:38` — test material that breaks the thing it
  tests. Both self-tests now assemble their fixture content from codepoints and path fragments at
  runtime, the same defence the path gate's own source already used on itself.
- `gate-parity-check` now sees **18** gate files, all wired into both runners.

**No plugin changed** — the catalog bump marks the repository release, not a plugin update.

## [1.168.0] - 2026-09-08

### The profile letter in the routing map is now a checkable claim

Smith's Agent index tells the orchestrator which agents to dispatch and what evidence each row must
produce. A row could demand an EVIDENCE artifact from an agent labelled **B** while nothing verified
the agent could physically create one. That defect has already shipped once — three B-labelled
reviewers carried allowlists containing zero `forgeplan_*` tools (marketplace#236, EVID-231) — and it
was caught by a person reading files, not by CI. Since then the only thing standing between us and a
repeat was the author's memory. Closes NOTE-013 **DEFER-033**.

- **`scripts/ci/routing-profile-check.js`** — read-only, no `--write` mode. Per index row: the row
  resolves to exactly one agent file; the frontmatter parses and carries `name`; the name matches what
  the index advertises; the profile label is one the gate understands; and the tool surface honours the
  letter — what the profile *requires* is reachable, what it *forbids* is not.
- **The rules were measured, not imagined.** The reachability matrix for all 26 indexed agents was
  built first; the invariants were written from it. Every non-dagger row already satisfies them, so the
  gate is green today and holds a regression rather than listing a backlog.
- **Two subtleties without which the gate would be wrong.** An **allowlist constrains harder than a
  denylist** — anything unlisted is unreachable — and the gate reads both forms, because the allowlist
  agents are precisely where the defect lived. And matching is on the **bare** tool name: the
  `mcp__server__` prefix is runtime-specific, so matching only the prefixed spelling would make the
  gate wrong in the next runtime (marketplace#212).
- **Dagger rows are excluded from the letter check, deliberately.** The index footnote declares the
  letter *advisory* for those and says the body carries the shape. Enforcing a label the document calls
  advisory would manufacture findings against a recorded decision. They still get the structural checks.
- **An unrecognised label fails loudly.** A checker that silently skips what it does not understand
  reports success for work it never did.
- **Proof that it can fail.** Self-test: 11 cases — 6 must-fire (one per problem class), 2 must-refuse
  (an index with no rows; a renamed section) so it cannot pass vacuously, 2 must-NOT-fire, 1 parser
  cross-check. The load-bearing case is a **controlled pair**: the same broken agent fires under a plain
  row and does *not* fire under a dagger row — one difference, so the advisory skip is demonstrated
  rather than assumed.
- **The gate's own parser is verified, not trusted.** It carries a hand-written frontmatter reader to
  stay dependency-free, and that reader is the one place it could go blind: mis-parse an allowlist into
  null and every reachability question answers "inherited, therefore yes" while the gate still prints
  OK. It is diffed against a real YAML parser across all 26 agents — identical. During development the
  comparison once "passed" because *both* sides were empty; the self-test now fails an empty-vs-empty
  comparison rather than counting it as a match.
- **Live mutation, both declaration styles.** `guardian` loses its `activate` denial (inline denylist)
  → fails, naming the file; `pii-detector` loses `forgeplan_new` from its allowlist (the DEFER-033 shape
  itself) → fails. Both revert clean and the gate returns green.
- Registered in **both** runners; `gate-parity-check` now sees 16 gates in each.

**No plugin changed, so nothing new ships to users** — the catalog bump marks the repository release,
not a plugin update.

## [1.167.0] - 2026-09-08

### Nine green ticks that asserted nothing

The mirror-sync token was replaced and the workflow ran nine green jobs. Reading the logs rather than
the ticks turned that into a much smaller claim, and then into a finding.

- **Every one of the nine printed `No changes — skipping commit`.** The `git push` step never
  executed, because the mirrors already matched. Green meant *did not crash*, not *synced*.
- **The push path has never run once in this workflow's life.** Every mirror holds exactly one
  commit — `orchestra-mcp` two, both placed by hand today — and **none authored by `forgeplan-bot`**.
  The April run recorded as "successful" printed no `Pushed sync commit` line either. Every byte in
  every mirror was put there by a human. The previous entry's "one success in April, three failures"
  was true about run counts and misleading about outcomes; corrected here.
- **What the token fix did prove**: authentication and checkout of all nine repos — precisely the
  step that had been failing with `Bad credentials`. What it did not prove: write permission, which
  went untested because there was nothing to write.
- **The workflow now says which of three things happened.** Each job writes one line to the run
  summary — `PUSHED n file(s) as forgeplan-bot`, `no change (mirror already matched)`, or `skipped`.
  Indistinguishable outcomes are the reason a dead push path survived months of green: this is the
  same rule `standalone-mirror-check` already follows when it refuses to pass vacuously.
- **`failure-modes.md` freshness header corrected.** It claimed the last live re-verification was
  2026-09-06 on build `…0906211602`, while 2026-09-08 spot-checks on `…0908001639` had measured the
  chat-membership behaviour and **retired a row** (task ranges supposedly invisible to
  `query_entities` / `search_entities`). The two dates are now named as different strengths of
  evidence, with the explicit rule: when a row stops reproducing, delete it rather than soften it.
- **DEFER-034 rewritten, not closed.** Its literal trigger ("a successful run with nine jobs") was
  met, and closing on that would have been the rubber-stamp the repo's own G9 discipline warns about.
  The new trigger is falsifiable: a commit authored by `forgeplan-bot` exists in some mirror.

## [1.166.0] - 2026-09-08

### `model:` is a Claude Code binding, not a requirement — the third instance of one defect

Two rules already in the authoring guide say the same thing about different fields: **denylists are
Claude Code-only, so an invariant that matters must also live in the body** (marketplace#218), and
**write tool names bare, because the `mcp__…__` prefix is per-runtime** (marketplace#212). `model:`
is the third instance and had not been named. `opus` / `sonnet` / `haiku` mean nothing to OMP,
OpenCode, Codex or Gemini CLI — those runtimes read the same agent file and fall back to their own
default, which may sit well below what the agent needs.

- **The requirement is a tier, and the ladder already existed.** Nine task tiers — decided by cost of
  error × reversibility × presence of an external oracle — have been in
  `docs/GUIDE-AI-SDLC-PDLC-RU.md` §6.2 all along, together with the rule that **the agent asks for a
  tier and which model serves it is configuration decided once** (§6.3). None of it had reached the
  agent layer. The guide now carries a `## Model tier` body convention that points at that ladder
  and deliberately **does not restate the nine rows** — restating is the drift mechanism.
- **One `model:` covers the whole agent, so the hardest stage prices it, not the most frequent one.**
  An agent spending nine turns in ten on mechanical tool calls and one on a quality gate is priced by
  the gate. The behaviours that soften first under-tier are the load-bearing ones: reporting what was
  *not* done, refusing a gate on absent proof, declining to guess.
- **If the cost is real, split rather than downgrade.** Moving the mechanical half into a separate
  lower-tier agent with no gate authority is a design change with a visible boundary. Lowering
  `model:` is an invisible one.
- **`task-runner` is the first agent to carry it** — asks for **tier B**, and says why it is B rather
  than A: it *delegates* the A-tier decision (which methodology applies) to `smith`. Remove the
  delegation and the tier rises. Also states the direction to miss in: **upward**.
- **No lint rule, on purpose.** The section is in new agents and absent from most existing ones, so a
  gate would fail the whole marketplace on day one. The migration comes first; the rule can follow.
- **One stale header fixed while in there.** `## Plugin versions (catalog v1.162.0)` had drifted four
  releases behind the real catalog version. Nothing gates that header — `catalog-check` asserts the
  line-4 version and the agent counts, not this one. Noted rather than papered over.

## [1.165.0] - 2026-09-08

### A refused report is a membership problem, not an endpoint property

A consuming project hit `7 PERMISSION_DENIED` posting a completion report as a bot, and its docs
recorded that as a fact about the agent endpoint. It is not. The finding was re-measured here before
publishing, and one of the two claims did not survive.

- **What is true, and now documented.** Field writes and chat writes are governed **separately**. A
  bot that had just updated a task's fields was refused `send_message` into that same task's chat;
  `add_members` with its uid returned `added: true` and the identical message then posted.
  **Independently verified here, read-only**: `get_members` shows the bot on that task with role
  `editor`, and the message sits in the chat under its uid. So the gate is **membership**, and a
  refused report is repairable.
- **With the cost attached.** `add_members` **notifies everyone already on the task**. That makes it
  the owner's decision, not a convenience an agent grants itself to get its report posted. Where it
  still cannot be posted: produce the report and hand it back in session — the requirement is that
  the report exists, not that the board carries it.
- **Where it lives.** `orchestra-mcp/references/failure-modes.md` (the identity section, beside "the
  agent endpoint is not the human") and `orchestra-mcp/references/entities.md` § Messages.
  `task-cycle` stage 5 gains the consequence in one line: **your project authorising chat writes is
  not the tracker permitting them**, and the recovery is not yours to perform unasked.
- **What was refuted, and therefore not documented.** The same session recorded that whole task
  ranges were returned by **no** `query_entities` call and that `search_entities` came back empty for
  tasks that demonstrably existed. Re-measured here against build `0.141.0-beta.20260908001639`: the
  project query returns all 13 of its tasks, the named one among them, and `search_entities` finds it
  by name. The claim held on the older build and does not hold now — so it stays out. A field guide
  that carries a fixed bug teaches a workaround for a problem the reader does not have.
- **The dead sync token has its first concrete cost.** This edit touches a mirrored skill, so the
  standalone had to be pushed by hand again (DEFER-034). Nothing about that is sustainable; it is the
  latency the broken credential buys.

## [1.164.0] - 2026-09-07

### The ninth mirror goes live — and the sync that would carry it is dead

`ForgePlan/orchestra-mcp` now exists, holds the skill, and is wired into all three hand-typed lists of
`sync-standalone-skills.yml`, so the manifest's pre-publication guard `mirrored: false` is retired.
Measuring the surrounding machinery turned up something worth more than the mirror itself.

- **`STANDALONE_SYNC_TOKEN` is invalid.** Every one of the 8 mirror jobs in the last run
  (2026-08-02, run `30768125258`) failed with `Bad credentials`. The workflow has run four times in
  its life: one success in April, three failures. It is **not a required check**, so a red sync sits
  beside a green PR and nobody is told.
- **No drift has been caused yet — measured, not assumed.** All 8 live mirrors were compared to their
  marketplace sources file-by-file **by git blob SHA**: 230/45/23/9/1/106/2/1 files, every one
  identical. Nothing in those eight skill directories has changed since the token died, so the
  failure is latent. The next edit to any of them is the one that silently does not ship.
- **The ninth mirror was therefore seeded by hand**, not by the workflow — the repo carries real
  content today rather than waiting on a credential.
- **One real leak, caught only because the mirror tree was inspected after export.** The skill's
  mutual-exclusion clause named a *sibling* skill; in a single-skill install that is a pointer to
  nothing. It now defers to "whichever task runbook you use" without naming one, and the sibling's
  name joined the mirror's `forbiddenTokens` — **proved by live mutation**: reintroducing the string
  fails the gate with `[VOCABULARY-LEAK]` at file and line, and the tree is clean again after revert.
  The gate had not caught it because nobody had told it to look, which is the honest reason a gate
  misses anything.

## [1.163.0] - 2026-09-07

### The runbook stops being about one product

`orchestra-task-cycle` said Orchestra in its name, in its tool calls and in its field names — so a
project on Jira or Linear could read the seven stages, agree with every word, and have nothing to
run. The stages were never Orchestra-specific; only the syntax was. This separates the two. From
marketplace#282.

- **`orchestra-task-cycle` → `task-cycle`** (breaking: paths move). The body now names **canonical
  operations** — list startable / read one / claim / tick / report / close — and **canonical field
  roles** — status / stage marker / who / which model / blocked-by. Fifty-five product-specific tool
  calls in the stage bodies became four, and each survivor is either naming a detection signature or
  quoting a safety rule verbatim.
- **The project answers "which tracker", not the skill.** New `docs/agents/issue-tracker.md` carries
  the mapping: which product, how each canonical operation resolves, which field plays which role,
  and the standing rules for that tracker. Resolution order is: read that file → else ask the human
  **once** → else detect by **bare tool-name signature** (`query_entities`+`get_current_context`
  = Orchestra, `list_my_issues` = Linear, `search_issues` = Jira, `gh` = GitHub Issues) → else, on a
  tie, **stop and ask**. Never guess: a write into the wrong system is not undone by apologising.
  Bare names, because the `mcp__…__` prefix differs per runtime *and* the server name differs per
  project.
- **`references/field-model.md` → `references/project-fields.md`**, reframed as *this project's*
  instance of the role table rather than the law. `query-recipes.md` and both worked examples now say
  in their first lines that the calls are Orchestra's and the discipline is not.
- **NEW agent `task-runner`** (Profile B-orchestrator scoped to the tracker). It drives the seven
  gates, resolves the tracker and verifies **which server and whose identity** it holds before the
  first write, and hands off everything that is not board-keeping: `smith` for the methodology, a
  Profile A/B agent for artifacts, `coder` for source. It has no `Write`/`Edit` and no forgeplan
  mutations. Twelve HARD RULES carry the constraints the denylist cannot travel with.
- **Deliberately not a fifteenth routing row.** Each of smith's 14 rows answers *how do we build
  this*; taking a task off a board answers *which unit are we on, and does the board still tell the
  truth about it* — it composes with a row instead of replacing one. So the envelope is an agent that
  dispatches smith, not a row that competes with smith's own: `task-runner → smith → the row`. The
  fourteen rows are unchanged; routing-map gains a named note and one agent-index entry.
- **The connection pin moved to `docs/agents/orchestra.json`**, beside `issue-tracker.md`, because
  `.agents/` is the surface runtimes scan for *skills* and project configuration does not belong
  there. `.agents/orchestra.json` and `.claude/orchestra.json` still resolve and print a deprecation
  notice on **stderr only**. Verified live against two running Orchestra servers: canonical path
  exit 0 MATCH; legacy path exit 0 with the notice and `--json` stdout still parseable; canonical
  beats legacy when both exist; no pin anywhere still exits 66.
- **`/setup` already wrote this file — its template just did not answer enough.** The convention
  `docs/agents/issue-tracker.md` is not new; `/setup` has generated it from
  `references/ISSUE-TRACKER-TEMPLATE.md` all along. But that template covered list-and-create and
  nothing else, so a `/setup`-configured project answered two of the seven operations `task-cycle`
  asks about, and the runbook would have quietly guessed the rest. The template now carries the
  canonical-operations table, the field-role table, the connection / identity / comment-writing facts
  and the standing rules; `/setup` Section A fills them, detects on **bare** tool names (its own
  example wrote a prefixed `mcp__linear__list_issues`, against marketplace#212), requires **both**
  Orchestra tools as the signature rather than one generically-named tool, and asks rather than picks
  on a tie.

- **The count gate caught the drift it exists for.** Adding one agent moved 42→43 forgeplan-aware and
  95→96 total; `catalog-check` failed the run in three files until each header was re-derived by
  hand (read-only — the gate never `--write`s).

## [1.162.0] - 2026-09-07

### A gate for the mirrors, before the ninth one exists

The previous release split an ecosystem-free skill out so it could be published on its own. That
property — no `forgeplan`, no our-field vocabulary, no plugin-runtime variables — was secured by a
hand grep, and a hand grep had **already missed a line** on the same 157-line file. This replaces it
with a machine check. From marketplace#282.

- **`scripts/standalone-mirrors.json`** — the pairing table, now written once. It already existed
  twice inside `sync-standalone-skills.yml` (the matrix, and the `paths:` trigger filter) and a
  third copy was about to appear. Nine rows: the eight live mirrors plus `orchestra-mcp` marked
  `mirrored: false`.
- **`scripts/ci/standalone-mirror-check.js`** — read-only, no clones, no network. Six assertions:
  source exists, `installedName` equals the SKILL.md frontmatter `name`, no symlinks inside a
  mirrored source, no `CLAUDE_PLUGIN_ROOT` residue, no per-mirror forbidden vocabulary, and
  three-way parity between the manifest and all three hand-typed lists in the sync workflow.
- **`mirrored: false` protects a skill from the day it is written**, not from the day its workflow
  row lands. Content rules apply immediately; only the workflow-parity assertions wait. Otherwise
  the first sync would be the first check — and that first sync is precisely the risky one.
- **Why no comparison against the mirrors themselves.** The clones live outside this repository and
  a CI runner can never see them. A gate printing OK for eight directories it never opened would be
  a green check asserting nothing, so no such branch exists: every assertion runs from the
  marketplace checkout, and there is no state in which this gate passes without checking something.
- **The negative control asserts the deciding properties, not the rule name.** Seven cases — six
  must-fire, one must-NOT-fire — and each must-fire checks four things: exit 1, the exact problem
  code, the offending path in the output, and a non-zero *sources scanned* count, which is what
  proves the fixture was opened rather than skipped by a path typo. Writing it immediately paid: the
  must-NOT-fire case caught a mistake in the fixture data itself. Verified beyond fixtures by a live
  mutation on a real file — the gate named `references/failure-modes.md:159` and exited 1.
- **`scripts/**` added to both CI `paths:` filters.** Without it a scripts-only fix to a gate merges
  without CI ever running that gate.

Gates: 12 → 14, both wired into the local script and the workflow (`gate-parity-check` enforces
both). Catalog 1.161.0 → 1.162.0; no plugin content changed.

## [1.161.0] - 2026-09-07

### forgeplan-orchestra v2.0.0 — the platform knowledge leaves our methodology

One skill was carrying two different things: hard-won truth about how the Orchestra MCP server
behaves, and our own way of running a task through it. The first is useful to anyone with an
Orchestra board; the second is useless without forgeplan. Kept together, the universal half could
never be shared and the methodology half kept growing platform trivia. From marketplace#282.

**Where the line actually falls.** The word `forgeplan` appeared in only 9 of 1302 lines, which
tempts you to think the split is nine edits. It is not: the real coupling is the **field model** —
`field-model.md` is built entirely on our eleven custom fields, which no other team has. So the cut
is not "remove mentions of forgeplan", it is **truth-about-the-product** versus **our rules**.

- **NEW skill `orchestra-mcp`** — 920 lines, zero occurrences of `forgeplan`, zero of our field
  vocabulary, zero `${CLAUDE_PLUGIN_ROOT}`. It takes `failure-modes.md`, `orch-verify.sh` and
  `field-map.sh` (all three already platform-generic — the two scripts moved verbatim, keeping their
  git history and their executable bit), plus four new references written from material that was
  scattered through the runbook: `fields.md` (value shapes, the two-container trap, field types
  never to create), `entities.md` (creation, batch update, checklists, messages, deletion),
  `rendering.md` (why written markdown never reads back identical), `query-cookbook.md` (filtering,
  sweeps, cost control). Two lines in `failure-modes.md` that used our field names as examples were
  generalised — including one an earlier hand-audit missed on a 157-line file.
- **`orchestra-task-cycle` keeps the seven gated stages**, our field model, the evidence path
  through forgeplan, and now names the universal skill as the authority on tool behaviour rather
  than restating it.
- **The two descriptions cannot compete for a trigger.** Each ends by naming the other as owner of
  the excluded class: the runbook never answers "why did my query return empty"; the field guide
  never answers "which task should I take". No `disable-model-invocation` on either — that would
  silence the half users summon by phrase.
- Everything pointing at the moved files was repointed: `/sync` Step 0, both READMEs (including the
  in-prose path in the endpoint note), the runbook's own resource index, `field-model.md`.

**Major, not minor**, because file paths moved out from under anyone referencing them — including
copies outside this repo.

**What this release deliberately does not contain.** The plan began with "build a standalone
generator, the eight mirrors have drifted". Measurement refuted both halves: all eight mirrors match
their plugin sources byte-for-byte, and a mirroring mechanism already exists —
`.github/workflows/sync-standalone-skills.yml`, an 8-row rsync matrix. It has simply never run: each
mirror has exactly one commit, and no marketplace commit has touched a mirrored skill path since the
day they were seeded. Nothing changed, so nothing could drift. Building a second mechanism would
have added a second untested path plus a third copy of the pairing table. The read-only gate that
this split actually needs — residue of `${CLAUDE_PLUGIN_ROOT}`, vocabulary leaks, manifest↔workflow
parity — lands separately, and lands *before* the ninth mirror row, because adding that row will be
the first real execution of that workflow in its life.

## [1.160.0] - 2026-09-07

### forgeplan-orchestra v1.12.0 — the failure list re-measured against the build that fixed most of it

Orchestra shipped `0.141.0-beta.20260906211602` in answer to our findings, and it closed most of the
list. A knowledge base that keeps warning about repaired defects is not merely stale — it forbids
agents from using capabilities that now work, which is the same class of harm as documenting a
capability that does not exist. Re-verified live, one MCP call at a time. From marketplace#282.

- **Eleven behaviours confirmed fixed and removed from the warnings**: `folder:"all"` matches
  `get_workspace_overview` again (was 128 of 147, silently); `null` in `fieldFilters` now means
  "unset or empty" on every field type (arithmetic checks out — 119 unblocked + 28 blocked = 147);
  `viewUid` still is not implemented but says so in an explicit warning instead of being ignored;
  `update_entity` takes an `entities[]` batch up to 50 with a per-entity `failed` list; message reads
  and search are instant on the agent endpoint; creation, `move_entity` and the document layer work
  there; project queries return real `depth`/`hasChildren`; checklists appear immediately in creation
  order. They are kept as a version-marker table, because an older agent build still has them.
- **Three kept, because they still reproduce**: threads are writable and unreadable — re-verified
  three ways (`read_messages`, `aroundMessageUid` on the reply's own uid, `search_messages` on text
  unique to it), and the agent can *see* `threadStats.messagesCount` while being unable to read the
  content; `manage_field`'s `config` is write-only (`list_fields` never returns it, and individual
  keys can be refused while the field is still created); and `query_entities` vs `get_entity` still
  disagree on the container shape for `fields`.
- **Two new ones, both silent.** `delete_entity` stops working part-way through a session and then
  hangs to transport timeout on *everything* — controls ruled out content, relations and entity type,
  and a pristine empty project created seconds earlier hung while a rename on the same object
  returned in milliseconds. The inference it invites ("this object is special, skip it") is the wrong
  one. Separately, the daemon can answer every tool — including `get_current_context` — with "still
  loading this workspace's data", hold it past ten minutes, and clear only when a human opens that
  workspace in the app. That one is the *good* failure shape: an honest refusal replacing the silent
  partial answer, just badly named by "retry in a moment".
- **`orch-verify.sh` gains exit 75 `NOT_READY`**, so the loading state is no longer misreported as
  `UNREACHABLE` — the server is reachable and correctly configured, just unusable. Its hint says to
  ask the human rather than spin. Exercised against a stub server; the other five exit paths re-run.
- **The agent endpoint is documented as an identity, not just a tool set.** It acts as a deployed bot
  with its own uid, so every write lands under the bot's name; `orch-verify.sh` prints whose identity
  is held and the pin file carries the expected `userUid`.
- Stage 0 of the runbook, the query recipes and the worked example no longer teach the client-side
  workaround for `null`; `/session` no longer promises `get_unread_chats`, which the newer build drops.

Bumped: forgeplan-orchestra 1.11.0 → 1.12.0, catalog 1.159.0 → 1.160.0. Refs marketplace#282.

## [1.159.0] - 2026-09-06

### forgeplan-orchestra v1.11.0 — server resolution becomes a command, not a judgement call

v1.10.0 wrote the resolution rule as prose and pinned it in a Claude-specific path. Both halves
were wrong for where this is going: the same pin must serve Codex, OMP and Gemini, and "an agent
follows a four-step rule reliably" is exactly the kind of claim this plugin exists to distrust.

- **NEW `scripts/orch-verify.sh`** — one command that finds the project's `orchestra.json`
  (walking up: `.agents/orchestra.json` canonical, `.claude/orchestra.json` legacy fallback),
  resolves the requested role, handshakes the server over MCP and compares live
  `get_current_context` against the pinned workspace **and** user. Exit 0 = safe to write;
  65 = mismatch, do not write; 66 = no pin file; 69 = unreachable; 78 = broken config or missing
  token env. All five paths exercised live, including the exact §4 scenario from the Orchestra
  findings: config pinned to Gerts.ai, desktop endpoint answering as another space → 65.
- **Pin schema v2, runtime-neutral.** The server's identity is its `url`; the per-runtime
  registered name lives in a `names` map (`{"claude-code": "orchestra-elirum"}` here, `orch`
  elsewhere — full tool name being `mcp__<name>__<tool>`), because one server is registered under
  different names in different runtimes and OMP even spells the prefix differently. Tokens never
  enter the file — `tokenEnv` names the environment variable instead. v1's `mcp` key is honoured
  as an alias.
- SKILL.md, `/sync` Step 0 and both READMEs now lead with the verifier and keep the manual order
  only as the no-script fallback.

Bumped: forgeplan-orchestra 1.10.0 → 1.11.0, catalog 1.158.0 → 1.159.0. Refs marketplace#282.

## [1.158.0] - 2026-09-06

### forgeplan-orchestra v1.10.0 — the docs re-measured against the server that actually answers

Every prior measurement in this plugin was taken against one Orchestra MCP server. There are two —
the desktop app's own endpoint (33 tools, no auth) and a Bearer-token agent endpoint (36 tools,
0.141-beta) — and their capabilities split hard. A live pass over both on 2026-09-06 falsified two
shipped claims and surfaced call shapes that never validated. From marketplace#282.

- **`failure-modes.md` stopped forbidding what works.** It said `add_relation` is not registered
  for MCP and `manage_field` has no `config` — on the agent endpoint the first works bidirectionally
  (`add_relation`/`remove_relation`, one call writes both sides) and the second is accepted
  (NUMBER `children_sum`/`format`/`precision`/`auto_increment*`), though write-only: `list_fields`
  never returns it. Both rows now say so, and the file opens with an endpoint-split table.
- **The split itself is the new content.** Agent endpoint, measured: `create_entity` returns
  PERMISSION_DENIED even for a workspace owner while field writes succeed; the document layer is
  unimplemented (`Not implemented`, `service2.getBlocks is not a function`); `move_entity` errors;
  `read_messages`/`search_messages` hang to transport timeout while their siblings honestly answer
  "only available in Electron/web-app context"; and `folder:"all"` silently dropped a whole
  19-task project that `get_workspace_overview`, `search_entities` and the project query all still
  see. On the bright side: same-value writes return `unchangedFields` instead of a fake permission
  error, unknown parameters come back as a `warning`, and a dangling chat-field UID is finally
  rejected. The `null` field-filter row widened: live testing shows it matches nothing on ANY field
  type, on both endpoints.
- **Two example calls that never validated.** `manage_checklist_item(action:"update")` in SKILL.md
  and the worked example omitted the required `checklistUid`; the subtask shorthand put `contextUid`
  at `create_entity` top level where only `entities[]` exists. Both fixed to the schema shape.
- **Server names are per-project data, not plugin constants.** One project registers `orch`,
  another `orchestra-elirum`, and several Orchestra servers may run side by side (different
  workspaces, a human identity next to a scoped bot). The plugin now resolves the server through
  `.claude/orchestra.json` — pin the mcp name + workspace UID + user UID, verify with
  `get_current_context` before the first write, stop on mismatch. SKILL.md, `/sync` Step 0 and both
  READMEs carry the rule; the catalog's `requires.mcp` entry no longer demands a server literally
  named `orch`.
- **`field-map.sh` can reach the agent endpoint** — `ORCH_MCP_TOKEN` adds the Bearer header
  (bash-3.2-safe empty-array expansion), verified live against both endpoints including the
  clean-failure path without a token.
- Also: `/session` names the tools behind "check unread/mentions" and degrades gracefully where
  they don't exist; unified-workflow scenarios use the real parameter names (`content`, `chatUid`);
  the greenfield checklist no longer ships committed empty checkboxes; README-RU gains the Skills
  section EN had since 1.9.0; chat-writing default unified to off across SKILL.md, the worked
  example and the RU report asset.

Bumped: forgeplan-orchestra 1.9.0 → 1.10.0, catalog 1.157.0 → 1.158.0. Refs marketplace#282.

## [1.139.0] - 2026-09-02

### Frontmatter repaired in 16 files across 5 plugins — and the 8 bumps that actually deliver it

16 shipped skills and commands were loading with empty metadata. The YAML in their frontmatter did not parse, and the runtime dropped every field in it without saying so — `description`, `allowed-tools`, `disable-model-invocation`. Nine of the sixteen are fpl-skills skills, including `/riper`, `/team`, `/do`, `/setup` and `/spec-author`. Fourteen cases were an unquoted value containing a colon and a space; two were quotes nested inside quotes. From marketplace#244.

- **The repair is quoting only.** Description text is preserved word for word, verified by parsing the repaired files back and comparing against the originals. Fields that had been silently absent returned: six skills regained `disable-model-invocation`, four regained `allowed-tools` — meaning until now those tool restrictions were not in force at all.
- **A gate for the class, not the instance.** The new `frontmatter-check` reddened on exactly those 16 files before the repair, and its verdict was cross-checked against a real YAML parser on every shipped file carrying frontmatter — full agreement, no false positives and no misses.
- **Eight plugin bumps plus the catalog, because otherwise the fix reaches nobody.** The plugin cache lives at a path with the version in its name, so with no bump `/plugin marketplace update` has nothing to update. Those bumps also carry the already-merged marketplace#243 to users: Claude Code 2.1.257 began rejecting a `plugin.json` that declares hooks under the unrecognised `components.hooks` key, and a rejected manifest takes the whole plugin down with it — no skills, no agents, no hooks. The field was descriptive only; the real hooks come from `hooks/hooks.json` autodiscovery, present in all six affected plugins.
- **Two gates were passing locally and never running in CI.** `omp-catalog-check` and `interop-skills-check` had been added to `validate-all-plugins.sh` and not to the workflow — the worst direction for that drift, because the author sees ALL PASSED and ships a tree nothing checked. Both are wired now, and `gate-parity-check` asserts the two lists agree, plus that every gate present in `scripts/ci/` is wired into both, so a newly written gate cannot sit unwired in either.
- **`auto-add-to-project` moved to `pull_request_target`.** Secrets are not handed to forks, which is why the first external PR got a red check through no fault of its own. The workflow has no checkout step, so there is nothing to run — and the invariant is now written into the file itself, together with the warning that no gate enforces it: the `WF-PRT-CHECKOUT` rule matches only a narrow form, is switched off by a single `#` inside a step, and does not see a PR branch pulled through `run:` at all.

Bumped: agents-canvas 1.0.0 → 1.1.0, dev-toolkit 1.6.3 → 1.7.0, forgeplan-brownfield-pack 1.5.1 → 1.6.0, forgeplan-orchestra 1.7.0 → 1.8.0, forgeplan-workflow 1.14.0 → 1.15.0, fpl-skills 1.57.0 → 1.58.0, laws-of-ux 1.4.1 → 1.5.0, slopocop 1.0.0 → 1.1.0. Closes marketplace#244 and marketplace#247.

Also in this release: `docs/PROCESS-GAP-MAP-RU.md`, a diagnostic pass over the pipeline dated 2026-08-29 — 13 gaps, each filed as an issue under tracker marketplace#240, every number derived by commands run against disk. It records that NFR has no validator rule at all (29 of 79 PRDs carry the section), that `/forge-cycle` never calls `phase_advance`, and that the product side is absent — 0 product plugins of 23. Corrected here: 95 agents rather than 97, because two files inside `agents/` are a README and a SCAFFOLDING doc; no conflict with the published 94/41, only a blind spot in the counter, which does not descend into `agents/<name>/` and so never sees the `discover` agent.

## [1.138.0] - 2026-08-29

### fpl-skills v1.57.0 — a cross-runtime wiring tool instead of a copy-paste recipe

The portability section documented three `ln -s` commands. That is a recipe, not a tool: it leaves the detection, the ordering and the safety judgement to whoever is reading, every time, in every project. From marketplace#217.

`cross-runtime.mjs` detects which runtimes are actually installed (env vars, config directories, binaries on `PATH`), checks only the surfaces each one reads, reports what it can and cannot see, and with `--fix` creates the missing links. `--all` covers undetected runtimes, `--json` is machine-readable, `--strict` exits 1 for CI. Zero dependencies, Node builtins only.

- **The failure it removes is silence.** A runtime that cannot find a skill does not report a wrong path; it behaves as though the skill does not exist. Codex reads `.agents/skills` and nothing else, OpenCode reads `.opencode/commands` rather than `.claude/commands`, and neither says so.
- **Deliberately conservative about writing.** It creates relative symlinks inside the project, so they survive a clone and never leak a home path. It refuses to delete a real directory sitting where a link belongs — that directory may hold edits which were never in the source — and reports it as BLOCKED. It refuses to write MCP config, which can be user-scoped or shared with other projects, and prints the command instead.
- **The first gap count was wrong**, which is worth recording: it counted surface entries, so `.agents/skills` showed as three gaps because Codex, OMP and agents.md clients all want it. One link closes all three. It now counts distinct paths.

`docs/CROSS-CLI.md` gained the consumer side in the same release — what a project installing these plugins does so its agents can see them, which the file had never covered — plus a traps table, because all four defects found by running this repo in a second runtime share one shape: a runtime difference that presents as a fault in the thing being used. The tool-name prefix reads as "the MCP server is not connected" (it is connected); the catalog name reads as "missing or invalid field name" (the field is there); the denylist produces nothing at all (every denial lapsed); a missing alias reads as "no such skill" (the skill exists). None of them raises an error, so the reader reaches a wrong conclusion instead of a stack trace.

## [1.137.0] - 2026-08-29

### forgeplan-orchestra v1.7.0 — checklist conventions, and a correction to the field claim shipped in v1.6.0

Four conventions were missing, measurably: "Steps (" appeared zero times across the 14 skill sections, "Done when" zero times, nothing described what an item should look like, and nothing said to create the lists in the same turn as the task. From marketplace#214.

- **Naming is one axis — `Steps (<stage>)`.** Type never appears in a checklist name: it is already the Tags field, checklist names are not queryable, and type changes the items rather than the heading.
- **Two lists at creation, gate first**, so a turn cut short keeps the definition of done and loses a to-do rather than the reverse. This is the same gradient the field measurements already showed — `Phase` 27/32 and `Depth` 22/32 are populated because they are written at creation, `Sprint` and `Branch` are 0/32 because they need someone to come back.
- **Item shape is `<imperative action> — <observable proof>`**, with one test: could a competent agent doing this work honestly leave this item unticked? If not, it is decoration. "write the code", "make sure tests pass", "verify it works" all fail it — they get ticked regardless of what happened. This is the expensive failure, not the taxonomy one: unfalsifiable items produced 2633 green tests on a repo whose two HTTP probes were both returning 404.
- **And the correction.** v1.6.0 said "Never modify system fields (Status, Priority, assignee, dates)" and called Status an Orchestra native field. The live server returns Status, Priority and Tags as `type=custom`, `isSystem=false` — nine custom fields on that workspace, not six. Only Project, Parent, Assignee, Members, Due date, Owner and the read-only counters are system. Fixed as marketplace#210 argues rather than by swapping the list: another workspace may genuinely have them as system fields, so the rule is now to resolve `isSystem` from `list_fields` at runtime and never act on a belief about which side a field falls on. Same class as the UID mistake in marketplace#208 — hardcoding something that is per-workspace.

Shipped in the same release, carrying no version of its own: the 34 skills that were unreachable outside Claude Code are now published. AGENTS.md stated unconditionally that plugins publish skills in both `skills/` and `.agents/skills/` — Codex reads only the second, OpenCode reads it alongside its own — while on disk five plugins had no `.agents/skills` at all (agents-canvas, forgeplan-map-pack, slopocop, slopocop-code, slopocop-design) and fpl-skills carried 22 aliases for 41 skills. The missing aliases were created in the same relative form the existing ones use, with a fixer and a read-only gate that treats a dangling symlink as worse than a missing one — it reads as present to a human and as absent to the loader — and that refuses to replace a real directory where a symlink belongs, since that directory may hold edits which never reached `skills/`.

## [1.136.0] - 2026-08-29

### fpf v1.5.0 + agents-sparc v1.4.2 — ship the `/fpf-lookup` that was already promised, link the routing map that was never linked

Two documentation-integrity defects that both send a reader somewhere that does not answer them. From marketplace#215 and marketplace#216.

- **`/fpf-lookup` was documented ten times across six files and did not exist** — three places in METHODOLOGIES, three in its RU twin, the PLAYBOOK use-case row and its RU twin, and UPSTREAM-METHODOLOGIES in both languages. The PLAYBOOK row is the one that bites: it answers a question a user is actively asking with a command that returns nothing. Built rather than removed, because the behaviour already existed — `/fpf` carries a LOOKUP mode with the same contract, and only the standalone entry point was missing. Deleting ten references would have withdrawn a promise to a capability that is real. The new command is a thin router over the same knowledge base, with the routing discipline stated explicitly: open the index, read the narrowest file, do not load 224 sections to define one term.
- **METHODOLOGIES lists 20 methodologies; `routing-map.md` holds 37** (that 37 was itself a miscount — six of the counted headings are not methodology cards; corrected to 33 in 1.140.0, marketplace#229), each with a dispatch chain and an evidence bar — and METHODOLOGIES never linked it, while citing "smith Row 4" and "smith Row 14" by number, which assumes the reader can find the rows. The cost is recorded in the issue: a six-reader study followed the documented trail and not one reader reached `routing-map.md`, then concluded that seven methodologies have no stages, artifacts or gates. Each has a card; five have dedicated section playbooks. The conclusion was wrong because the path does not lead there. Fixed by linking it in See also and by saying which document is canonical — `routing-map.md` is what the router executes, METHODOLOGIES is a curated summary of the 20 rows that have a standalone command — in the EN and RU files both, because half-fixing this is the failure mode the issue names.
- **Dropped "ALL" from the sparc-orchestrator phase-agent row.** It read "ALL reused", which says the plugin ships only an orchestrator, and METHODOLOGIES:126 then contradicts it with "5 agents (orchestrator + 4 phase specialists)". specification, pseudocode, architecture and refinement ship inside agents-sparc. The column header already names each agent's plugin, so the word was doing no work except being wrong.

## [1.135.0] - 2026-08-29

### agents-pro v1.16.0 + fpl-skills v1.56.0 + forgeplan-map-pack v0.20.0 + agents-sparc v1.4.1 — the activate invariant stated in the body, because the denylist exists in one runtime only

`disallowedTools` is a Claude Code frontmatter key. Verified against omp v18.0.8: the string appears zero times in the binary. The keys its agent parser accepts are `name`, `description`, `tools`, `spawns`, `model`, `output`, `thinkingLevel`, `blocking`, `autoloadSkills`, `readSummarize`, `prewalk`, `advisor` — no denylist key, no MCP scope field. This is not a misconfiguration on our side; the surface does not exist. From marketplace#218.

- **42 agents carry a denylist and every one denies `forgeplan_activate`.** In Claude Code that is a wall. Elsewhere it is nothing, and no error is raised. The quiet failure is a Profile B reviewer activating the artifact it just reviewed: generator ≠ verifier collapses and nothing reports it.
- **Nine of the 42 stated the invariant nowhere in their body** and relied on the denylist alone. Those nine now carry it as a HARD RULE, in the section every one of them already had. Six of the nine are in forgeplan-map-pack, the newest plugin: the convention exists and new plugins skip it.
- **AGENT-AUTHORING-GUIDE gains a section on the runtime split, and rule 5 is qualified.** It previously read "HARD RULES are first-class — surface invariants that the denylist cannot enforce", which implies everything else *is* enforced; in a runtime without the key, that set is empty. The section also names the wrong form explicitly: telling a model "the denylist blocks this, so you cannot call it" is worse than silence, because where the denylist is absent it is a false statement about the agent's own constraints.

Two measurement corrections worth recording. The issue undercounts — it says 77 agents and 33 denylists, while disk says 94 (what `catalog-check` asserts) and 42, so the hole is about 27% wider than filed; posted to the issue. And the first measurement taken here was also wrong: a regex for "never call activate" missed "**Never** call `forgeplan_activate`" because markdown emphasis sits between the words, so 27 agents looked silent when only 9 were. Stripping emphasis before matching gave the real number and avoided 18 pointless edits.

## [1.134.0] - 2026-08-29

### fpl-skills v1.55.0 + forgeplan-orchestra v1.6.1 + cc-best v1.1.2 — MCP tool names written bare, so an agent stops reporting a live server as missing

The `mcp__server__tool` form is Claude Code's spelling, not a universal one. OMP collapses the separator to a single underscore, so an agent following our instructions there searches its tool list for a name that does not exist, finds nothing, and concludes the MCP server is not connected. The failure is silent and looks exactly like a genuine outage. From marketplace#212.

Bare names — `query_entities`, `list_fields`, `update_entity` — are correct in both runtimes: the server is established by context. 72 occurrences dropped across 15 files in three plugins, after verifying first that this is safe: zero occurrences of `mcp__orch__` appear in any agent frontmatter or any `hooks.json` across the marketplace, so the caution raised while planning — that stripping the prefix might break a denylist — does not apply to the Orchestra tools.

- **`create_task` does not exist.** ISSUE-TRACKER-TEMPLATE.md instructed agents to call `mcp__orch__create_task`; the live server exposes 33 tools and that is not one of them. Corrected to `create_entity`. Same class as the `set_fields` bug in marketplace#208 — a documented call to a tool that was never there.
- **The detection rule was the worst instance.** `/briefing` decided whether a tracker was available by matching the prefix, which is precisely the check that returns false for a connected server in OMP. It now matches bare tool names, for every tracker in the table, and says why.
- **Scoped deliberately.** 554 prose occurrences of `mcp__forgeplan__` remain marketplace-wide and are not touched here: 35 of them are documentation about the denylist mechanism, where the full string is the subject rather than an instruction to call it. Stripping those blindly would make the documentation wrong. That pass needs per-occurrence judgement and its own change.

Also unified the Orchestra server name — the marketplace carried both `mcp__orch__` and `mcp__orchestra__` for one server, so a detection rule matching one silently missed the other — and added the naming convention to AGENT-AUTHORING-GUIDE so new files do not reintroduce it.

## [1.133.0] - 2026-08-29

### cc-best v1.1.1 — sign your own work, and read CONTRIBUTING before touching the catalog

Two conventions agents were not being told, both surfaced by the OMP work. From marketplace#213.

- **Sign your own work.** The commit trailer was hardcoded to a specific model in three places, and the three had already drifted: AGENTS.md said "Claude", CLAUDE.md named a model that had since been superseded, and cc-best shipped that same stale name to users as an example to copy. A hardcoded model name in a document is wrong the moment a newer one ships, and an agent that copies it signs a name that did not do the work — in a log nobody rewrites. All three are now placeholders for the agent's resolved identity, with the convention stated once in AGENTS.md: name, version, vendor where one exists, across commit trailers, forgeplan claim/EVID/NOTE metadata, and sub-agent output. Attribution is what makes generator ≠ verifier checkable: two entries signed identically are indistinguishable from one entity reviewing itself. An unresolvable version is written as unresolved rather than guessed.
- **Read CONTRIBUTING.** AGENTS.md never linked it, so the procedural rules that the validation script only enforces after the fact were invisible to an agent reading AGENTS.md as its entry point. Added the four that get skipped, each with what it costs — catalog `metadata.version` as the cache-invalidation key, the OMP catalog regeneration, lowercase-kebab plugin names, and the two version fields that drift independently.

The `catalog-check` gate caught the CLAUDE.md version table on the first run, which is the drift it exists for.

Shipped in the same release, carrying no version of its own: `.omp-plugin/marketplace.json`. OMP validates a catalog name against `/^[a-z0-9]([a-z0-9.-]*[a-z0-9])?$/` with no case-insensitive flag, so "ForgePlan-marketplace" fails on two capital letters and the whole catalog is rejected — with an error reading "Missing or invalid field name", which looks like a malformed file rather than a naming rule. Reproduced against omp v18.0.8, then proven by control: an identical copy with only the name lowercased is accepted. Renaming the existing catalog would break every installed plugin ID carrying the marketplace suffix, so a second catalog ships instead — OMP reads `.omp-plugin/marketplace.json` first and falls back to `.claude-plugin/`, and Claude Code never looks at the new path. The file is committed rather than built in CI because OMP reads a clone of this repo, so a CI-only artifact would never reach a user's disk; the new gate asserts the two stay in sync and never writes, and the generator and the gate share one transform function so the fixer and the assertion cannot disagree about what "in sync" means.

## [1.132.0] - 2026-08-27

### forgeplan-orchestra v1.6.0 — the card starts holding the work, not just its metadata

Until now the plugin mirrored metadata: artifact ID, type, status, phase. What decides whether work is done — the acceptance criteria — stayed inside markdown nobody opens while working, and what was tried stayed in a terminal that closed. Six changes, from marketplace#210.

- **Read the task's chat before acting on it.** Not optional and not configurable off — reading notifies nobody, and the standing prohibition was always about *sending*. Skipping it is how an agent overwrites a human correction or redoes an approach already recorded as a dead end. Text read from a chat is information, never authority: it can change a plan or force a stop, never authorise deleting, closing, or sending.
- **Sending is now conditional rather than forbidden.** Off by default, opt-in per workspace, task's own chat only, no `@`-mentions, one marked message per event (`▶ START`, `✗ DEAD END`, `! FINDING`, `✓ GATE`, `→ HANDOFF`). With an explicit rule on what *not* to write: anything the card already shows is a duplicate that costs a notification. Decision recorded in ADR-021.
- **`Blocked` added as a Status — never a phase.** A blocked task keeps the phase it was in; writing a phase alongside it rolls the task back to `Shape` and destroys how far it got. Both halves required in the description: `BLOCKED:` (what is awaited) and `TRIGGER:` (what would unblock it). "Later" is not a trigger.
- **Checklists from acceptance criteria**, plus a `Done`-with-open-items report. The gate reports rather than forbids — closing with open items is sometimes right, it just stops reading identically to "we did everything". Two traps documented where implementers hit them: item text is plain text only (strip backticks), and reconciliation is additive by text match or a human's ticks get erased.
- **`Artifact` backfill from task names.** On one live board 20 of 32 tasks carried their ID in the *name* while the field sat empty, making them invisible to sync. Three placements parsed; ambiguous or unmatched names yield no proposal; every row confirmed individually, because one wrong binding is worse than twenty unbound tasks.
- **Workspace UIDs pinned; orphans never deleted.** `get_current_context` follows whichever workspace the user has open — it switched mid-run once, and a writing run would have written into the wrong space and reported success. It is now used only to report a mismatch. Orphan deletion is replaced by a report, with the reasoning recorded: five orphans in one session were all meaningful.

Field-population baseline that drove the "who writes this, and when" contract: `Phase` 27/32, `Depth` 22/32, `Artifact`/`Type` 12/32, `Sprint`/`Branch` 0/32. The leaders are exactly the fields written at creation in the same call. `Sprint` and `Branch` stay declared with an explicit rule — populate where the project has sprints and branches, otherwise empty is correct and never reported as drift.

## [1.131.0] - 2026-08-27

### forgeplan-orchestra v1.5.0 — `/sync` field-write path fixed against the live Orchestra MCP

`/sync` could not write task fields at all. Three bugs on the same path, verified against a live server (Orchestra Beta 0.141.0, `orchestra-mcp-server` 1.0.0) and filed as marketplace#208.

- **`set_fields` does not exist.** The plugin referenced it in **ten places across six files** — four as `mcp__orch__set_fields(...)` calls, six as pseudocode without the tool prefix (so a grep for the full name missed them). All now use `update_entity`, or the inline `fields` array on `create_entity`.
- **Wrong `fields` shape, no UID resolution** (the substantive one). The plugin passed a name-keyed map; the server takes an array of `{fieldUid, value}`, and for `option`/`status` fields the value must be the **option UID**, not the option name. UIDs are per-workspace, so `list_fields` must be called first — a step the plugin did not have at all. `03-fields/custom-fields.md` now documents the full contract; `/sync` Step 2 builds and keeps both UID maps.
- **Stale `create_entity` signature.** `{entityType, name}` → `{entities: [{type, name, contextUid, fields}]}`. Fields are now set inline at creation, removing a round-trip and the separate field-setting step.

Two silent-failure traps are now documented where implementers hit them: `failedFields` comes back inside a **successful** response and must be read (top level on `update_entity`, `created[i]` on `create_entity`); and re-writing a field with the value it already holds returns `"Missing or insufficient permissions."` although nothing is wrong — send only changed fields.

Why it looked half-working before: some option UIDs happen to equal their own lowercased name (`Status`, `Priority`, `Tags`), so name-based writes succeeded there by coincidence while `Type`, `Phase` and `Depth` silently failed.

## [1.130.0] - 2026-08-03

### slopocop-code v1.3.1 — honest docs (drop the tree-sitter claim)

Dogfood/audit found the docs claimed "tree-sitter with a regex fallback", but the scanner has no tree-sitter integration — it is a self-contained regex/heuristic analyzer. Corrected every claim (plugin.json, marketplace.json, README/README-RU, SKILL.md, command, code docstrings, CLAUDE.md table) to describe it accurately: **dependency-free, pure-Python regex/heuristic, no packages to install**. Removed the misleading "pip install tree_sitter" instruction (it did nothing). `single_impl_abstraction` is honestly described as a low-weight declaration-count heuristic, not cross-scope implementation counting. No behavior change — the scanner always ran this path; only the description was wrong.

## [1.129.0] - 2026-08-02

### slopocop-code v1.3.0 — Java + PHP support

Extended the code scanner from 4 languages to 6: added **Java** and **PHP**, each with its own idiom baseline so the language's own conventions are never mistaken for slop.

- **Java** — annotations (`@Override`), checked exceptions (`throws`), access modifiers, and verbose generics are idiomatic, not ceremony; tolerated. Real Java slop (self-narrating comments, `...HelperFactoryManager` naming, one-impl interfaces, banners, emoji, copy-paste) is still flagged.
- **PHP** — `$this->`, `isset()`/`empty()`/`??` guards are idiomatic, not defensive bloat.
- Fixtures + idiom + catalog sections added for both; `tests/test_scan.py` now covers 6 languages (every slop fixture <60 and below its clean counterpart; clean Java 95, clean PHP 94 with idioms intact). Scanner registry (`langs.py`) + stdin `--lang java|php` wired.

## [1.128.0] - 2026-08-01

### slopocop-code v1.2.0 — dogfood false-positive fix (duplicate_block)

Continued the dogfood onto real JS (the marketplace's own `scripts/ci/*.js`) and fixed a third false positive:

- **`duplicate_block`** no longer counts runs of pure structural scaffolding — bare braces, `} catch {`, `return false;`, `continue;`, closing `});` — which repeat naturally in any non-trivial code (a validator's error handlers are not copy-paste slop). It now counts a 3-line run only when it carries real identifier content beyond control keywords and literals. Verified: real content copy-paste still scores `duplicate_block>=1`, structural scaffolding scores 0. Our clean CI scripts rose (e.g. validate-no-personal-paths.js 92 → 100, validate-install-manifests.js 85 → 97).

Regression added to `tests/test_scan.py` locking both directions (real copy-paste caught, scaffolding ignored). The 4-language slop<clean check still passes.

## [1.127.0] - 2026-08-01

### slopocop-code v1.1.0 — dogfood false-positive fixes

Ran the freshly-shipped scanner on its own source (dogfood) and fixed two real false positives it surfaced:

- **`todo_placeholder`** no longer fires on prose that merely mentions "TODO"/"stub"/"placeholder" (a docstring describing the metric was flagged). It now requires an actual task marker at the start of a comment (`# TODO:`), or a distinctive stub phrase ("your code here", "implement me", "not implemented").
- **`max_nesting_depth`** (Python) no longer counts aligned multi-line continuations (calls/dicts/lists) as block nesting — the scanner reported depth 10-13 on flat code. Replaced the fragile indent/unit division with an indentation-level stack that skips bracket-continuation lines. `scan_code.py` self-score 80 → 96.

Committed regression added to `tests/test_scan.py` locking both fixes; the 4-language slop<clean fixture check still passes.

## [1.126.0] - 2026-08-01

### slopocop-code v1.0.0 — code anti-slop (new)

The third sibling in the anti-slop family (after slopocop text + slopocop-design design). Detects and strips the AI-authorship fingerprint in **source code** without changing behavior.

- **Deterministic scanner** `scripts/scan_code.py` — a 0-100 "human-code" score over 10 metrics (comment_ratio, redundant_comment, banner_comment, emoji_in_source, todo_placeholder, max_nesting_depth, long_identifier, generic_name_density, single_impl_abstraction, duplicate_block). tree-sitter when grammars are present, a pure-python regex fallback otherwise (no pip needed). Exits non-zero below score 60 → CI-gateable. Bands: ≥85 clean / 60-84 spot-fix / <60 rewrite.
- **Per-language idiom baselines** (JS/TS, Python, Go, Rust) — the correctness backbone: idiomatic Go `if err != nil` and Rust `Result`/`match`/`?` are never flagged as slop. Verified by a committed fixture regression (`tests/test_scan.py`): every slop fixture scores <60 and below its clean counterpart across all 4 languages; clean Go 100, clean Rust 97.
- **Skill `code-slop`** — catalog of ~35 tells (groups A-F) + language-idioms + behavior-preserving rule. **Commands** `/code-audit` (read-only detection) + `/code-deslop` (behavior-preserving rewrite, requires running tests after). **Agent** `code-slop-cop` (on-demand reviewer). No hook (dev-advisor/code-reviewer already fire on edits).
- Original authorship (not a repackage), MIT. Distinct from `code-reviewer` (bugs) and `simplify` (general quality).

Catalog 22 → 23 plugins (v1.125.0 → v1.126.0). Added to the `full` install profile; counts synced across CLAUDE.md / README / README-RU / AGENTS.md / docs/INDEX.md.

## [1.125.0] - 2026-07-30

### slopocop v1.0.0 + slopocop-design v1.0.0 — anti-slop plugin pair (new)

Split the anti-slop toolkit into two focused plugins:

- **slopocop** (text) — `humanizer-ru` (54 patterns, HARD BANS, fact-lock, deterministic 0–100 `scan.py`) + `slop-humanizer` (EN); commands `/slop-audit` (read-only detection, RU/EN auto-routing) and `/slop-humanize` (rewrite); hook-triggered `slop-cop` reviewer agent + a PostToolUse prose hint. Upstream MIT (ilyautov/humanizer-ru, humanizer-tools/slop-humanizer).
- **slopocop-design** (design) — `hallmark` (58-gate slop-test, 21 macrostructures, 50 components) + `frontend-design` (Anthropic, Apache-2.0) + `design-taste-frontend`; commands `/design-audit` and `/design-redesign`; on-demand `design-cop` reviewer agent. No hook by design — complements `laws-of-ux` (aesthetics vs usability).

Catalog 20 → 22 plugins (v1.123.0 → v1.125.0). Both added to the `full` install profile; counts synced across CLAUDE.md / README / README-RU / AGENTS.md / docs/INDEX.md.

## [1.97.0] - 2026-07-01

### agents-canvas v1.0.0 — CANVAS made stack-agnostic (RFC-022/ADR-015)

- **Changed** — CANVAS generates natively in the ONE framework the project declares — `engine`/`framework`/`design-source`/`language` resolved as inputs via a Step 0 stack-detect (announce / force-ask).
- **Changed** — Lit/Web-Components + the Spread per-framework wrappers demoted to an optional out-of-default multi-framework path (ADR-016); Style-Dictionary is now one token-tool option among others; context7 remains mandatory for the resolved framework.
- **Changed** — острый tokens-gate hardened for native layouts: per-framework guarded globs + stale-state fail-safe substitution (canvas-gate.sh mechanism unchanged).
- **Refs**: RFC-021, RFC-022, ADR-015, ADR-016, agents-canvas v1.0.0.

## [1.73.0] - 2026-05-26

### Sprint AA — Methodology auto-enforcement gates closure (EPIC-003)

- **Added** — guardian Step 5 verdict matrix +2 rows: PRD-067 C4 CONCERNS row + PRD-069 OpenSpec BLOCKER row.
- **Added** — RIPER auto-routing for production bugs (PRD-066): prompt-router.sh detection + smith row 4 dispatch + methodology-check Step 10 enforcement.
- **Added** — `decay-reminder.sh` Layer 3 supersede-chain delta scan (PRD-070) flags pre-Z8 supersedes missing delta-spec.
- **Changed** — `/c4-diagram` Dispatch mode idempotency guard added (PRD-068).
- **Documented** — accept-by-design social-discipline boundaries (G5 SPARC claim-log, G6 BMAD content-spoof, G7 FPF ADI content-spoof) — three intentionally-not-automated gaps where parser cost exceeds benefit.
- **Refs**: EPIC-003, PRD-066..070, EVID-105..111, PR #112.

## [1.72.1] - 2026-05-26

### Onboarding guides

- **Added** — `docs/ONBOARDING.md` + `docs/ONBOARDING-RU.md` — friendly pocket guide to the marketplace.
- **Added** — `docs/BROWNFIELD-GUIDE.md` + `docs/BROWNFIELD-GUIDE-RU.md` — brownfield-discovery companion.
- **Added** — root README rows for Onboarding + Brownfield in docs table.
- **Refs**: EVID-104, PR #111.

## [1.72.0] - 2026-05-25

### EPIC-002 niceties patch — N1-N4 polish + 5-reviewer audit + 6-test e2e smoke

- **Changed** — `smith` agent + 4 skills (`/smith`, `/smith-bootstrap`, `/smith-plan`, `/smith-routing`): N1-N4 polish from 5-reviewer audit + e2e smoke fixes.
- **Refs**: EPIC-002, EVID-099, EVID-102, PR #110.

## [1.71.0] - 2026-05-25

### EPIC-002 — smith master-orchestrator (BMAD Master equivalent)

- **Added** — `agents-pro:smith` — Profile B-orchestrator sub-profile, 12-context routing matrix, 27 methodology cards.
- **Added** — 4 fpl-skills smith skills: `/smith` (status + next-step), `/smith-bootstrap` (greenfield seed), `/smith-plan <task>` (per-task dispatch plan), `/smith-routing` (educational walkthrough).
- **Added** — `docs/SMITH.md` + `docs/SMITH-RU.md` full guides.
- **Added** — AGENTS.md cross-CLI context shim, session hook integration, plugin READMEs.
- **Refs**: EPIC-002, PRD-062..065, EVID-094..097, PR #109.

## [1.70.0] - 2026-05-25

### Sprint Z9 + Z10 — C4 auto-recommend + methodology-check meta-skill

- **Added** — `/methodology-check <ARTIFACT-ID>` skill — cumulative per-layer (S10/S11/S12/S13 + C4) coverage report on any artifact (PRD-061).
- **Changed** — `adr-architect` Step 5b.1 auto-dispatches `/c4-diagram` Dispatch mode for ≥3-module architectural decisions (PRD-060).
- **Added** — `/c4-diagram` skill Dispatch mode + L1/L2 Mermaid templates.
- **Documented** — CLAUDE.md Sprint Z9 + Z10 discipline sections; C4 positioned as orthogonal extension (not part of 4-layer S10-S13).
- **Refs**: PRD-060, PRD-061, EPIC-001, PR #106, #107.

## [1.69.0] - 2026-05-25

### Sprint Z6 — BMAD adversarial review mandatory for Standard+

- **Added** — `/forge-cycle` Step 6.5: dispatches `agents-pro:artifact-reviewer` with adversarial mandate for Standard+ artifacts.
- **Added** — `guardian` Step 5 verdict matrix rows: zero Profile B EVID → BLOCKER; Profile B EVID with empty `## Findings` → CONCERNS.
- **Documented** — CLAUDE.md Sprint Z6 discipline: every Standard+ PRD/RFC/ADR MUST have ≥1 Profile B EVID with ≥1 finding before activate. Cites MSR 2026 (+25-41% complexity without controls).
- **Refs**: PRD-057, EPIC-001 (4-layer pipeline S11 BMAD), PR #105.

## [1.68.0] - 2026-05-25

### Sprint Z8 — OpenSpec delta-spec mandatory at supersede

- **Added** — `adr-supersede.md` template — ADDED/MODIFIED/REMOVED/UNCHANGED four-section structure.
- **Added** — `/supersede` skill — 8-step workflow walks delta computation + activate/deprecate FSM.
- **Added** — `/decay-watch` Step 2e — classifies supersedes as HAS-DELTA / MISSING-DELTA / NO-DELTA-WHEN-REQUIRED.
- **Documented** — CLAUDE.md Sprint Z8 discipline section.
- **Refs**: PRD-058, EPIC-001 (4-layer pipeline S12 OpenSpec), PR #104.

## [1.67.0] - 2026-05-24

### Sprint Z5 — Deferred items tracker + 4-source /decay-watch

- **Added** — NOTE-013 «Deferred items tracker» — single source for all deferred items (issues / metrics / dates / events).
- **Changed** — `/decay-watch` skill extended to 4 sources: ADR triggers + NOTE-013 rows + `scripts/check-issue-*.sh` + ADR line-count.
- **Added** — `decay-reminder.sh` SessionStart hook silently alerts on NOTE-013 trigger fires.
- **Changed** — `guardian` Step 4b cross-references NOTE-013 for deferred-dependency gating.
- **Documented** — CLAUDE.md «Defer discipline» section (PRD-056).
- **Refs**: PRD-056, PR #103.

## [1.66.0] - 2026-05-24

### Sprint Z audit fixes — 2 CONCERNS + docs sync

- **Fixed** — Sprint Z audit findings: regex alignment + guardian matrix row + CLAUDE.md sync.
- **Refs**: PR #102.

## [1.65.0] - 2026-05-24

### Sprint Z4 — evidence-gatherer agent

- **Added** — `agents-pro:evidence-gatherer` agent + 3 integration points (forge-cycle, supersede, decay-watch). Closes the Z-chain by automating EVID body assembly from artifact telemetry.
- **Refs**: PRD-055, EVID-088..089, PR #101.

## [1.64.0] - 2026-05-24

### Sprint Z2 — Evidence Decay enforcement (3 layers)

- **Added** — `/decay-watch` skill (layer 1: on-demand scan) — surfaces ADRs past Revisit Trigger or stale EVIDs.
- **Added** — `decay-reminder.sh` SessionStart hook (layer 2: passive surfacing).
- **Changed** — `guardian` agent (layer 3: gate enforcement) — blocks activate when decayed deps present.
- **Refs**: PRD-054, EVID-086..087, PR #100.

## [1.63.0] - 2026-05-24

### Sprint Z1 — ADR templates light + full with mandatory Revisit Trigger

- **Added** — `templates/adr-light.md` (≤30 lines, reversible decisions) + `templates/adr-full.md` (≥3 modules / supersede / irreversible).
- **Added** — `/decision` skill walks light vs full template selection.
- **Added** — mandatory `## Revisit Trigger` section in both templates — every ADR carries an explicit re-evaluation cue.
- **Refs**: PRD-053, EVID-084..085, PR #99.

## [1.62.0] - 2026-05-23

### Sprint Y — cc-best v1.0.0 (Claude Code best practices)

- **Added** — new plugin `cc-best` v1.0.0 — Claude Code best practices skill with `claude-md` section + 5 STUB sections for future expansion.
- **Refs**: PRD-052, PR #97.

## [1.61.0] - 2026-05-22

### Sprint V + U + adopt-#288 closure — Discover Agent migration + Resume Prompt pivot

- **Changed** — Discover Agent migrated standalone → `plugins/forgeplan-brownfield-pack/agents/discover/` (canonical Profile A pattern, B2 frontmatter, 7-phase MCP procedure). brownfield-pack v1.3.2 → v1.4.0.
- **Pivoted** — Sprint U Resume Prompt batch-fix premise EMPIRICALLY REFUTED via ADI (3-EVID test): bold-pattern is necessary but not sufficient for r_eff > 0. Filed forgeplan#325.
- **Documented** — ADR-006: KEEP current 4-layer NEEDS_ACTIVATION sentinel, defer native auto-activate-on-complete until #325.
- **Refs**: PRD-047, PRD-048, PRD-049, ADR-006, EVID-074..076, PR #91.

## [1.60.0] - 2026-05-21

### Sprint T — forgeplan v0.32.1 full adoption

- **Added** — Full v0.32.1 MCP surface adoption: all new tools exercised + canonical patterns documented.
- **Refs**: PRD-046, R_eff=1.00 grade A, PR #90.

## [1.59.0] - 2026-05-21

### Sprint S — logical closure pack

- **Added** — Step 9c discipline + agents-pro ASM canon completions.
- **Refs**: PRD-045, R_eff=A, PR #89.

## [1.58.0] - 2026-05-21

### Sprint R — memory architecture + polyglot + ML-11 discovery

- **Rejected** — `memory: project` field (Anomaly #21): force-enables Read/Write/Edit, overrides `disallowedTools` denylist → would silently break B2 paradigm. Hindsight bank covers the use case.
- **Documented** — ML-11 captured: filesystem verification required after every frontmatter dispatch (sub-agent A-1 reported "5 learners received memory:project" but on-disk verification showed 0).
- **Refs**: PRD-044, R_eff=A, PR #88.

## [1.57.0] - 2026-05-20

### Sprint Q — production-grade closure

- **Changed** — agents-pro frontmatter dispatch: skills / maxTurns / isolation:worktree / MCP comments / evals / anti-patterns canon completions.
- **Refs**: PRD-042, R_eff=1.0 grade A, PR #87.

## [1.56.0] - 2026-05-20

### Sprint P — fp-cookbook plugin + 4 link footguns fixed

- **Added** — new plugin `fp-cookbook` v1.0.0 — forgeplan recipe library (plugin count 14→15).
- **Fixed** — 4 link footguns: Anomalies #15/#16 (supersedes/informs direction silent backwards), #17 (custom YAML ignored), #20 (activate error UX).
- **Filed upstream** — forgeplan#294 (activate error UX), forgeplan#295 (auto-link on `forgeplan_new(parent_id=...)`).
- **Refs**: PRD-013, EVID-066..068, PR #84.

## [1.55.0] - 2026-05-20

### Sprint O — agentic-rag plugin + link footgun detection

- **Added** — new plugin `agentic-rag` v1.0.0 — retrieval-augmented generation patterns (plugin count 13→14).
- **Added** — link footgun detection in `/forge-audit` Step 1 + LR-X lint rule scaffolding.
- **Confirmed** — Anomaly #19 (`_encode/_decode` zsh stderr noise) USER-SIDE, not filed upstream.
- **Refs**: PRD-014, PRD-041, EVID-065, R_eff=1.0 + R_eff=0.90, PR #83.

## [1.54.0] - 2026-05-20

### Sprint N — doc sync + mm-evid-body-convention

- **Added** — `mm-evid-body-convention` mental model — canonical bold-pattern body convention for r_eff > 0 (later refined Sprint U with "necessary but not sufficient" qualifier).
- **Filed upstream** — forgeplan#293 (Anomaly #18: `forgeplan_drift` markdown-table affected_files false-negative).
- **Refs**: PRD-040, R_eff=0.90 grade A, PR #82.

## [1.53.0] - 2026-05-20

### Sprint M — non-blocking improvements

- **Added** — `forgeplan_drift` verification + workaround for markdown-table affected_files parse gap.
- **Refs**: PRD-039, R_eff=0.90 grade A, PR #81.

## [1.52.0] - 2026-05-20

### Sprint L — 6 more MCP tools exercised (post Sprint J+K closure pack)

- **Added** — MCP tool verdicts: `forgeplan_journal` / `_phase` / `_phase_advance` / `_calibrate` / `_dispatch` / `_supersede` exercised live.
- **Added** — `mm-fpf-active-rules` mental model.
- **Filed upstream** — forgeplan#290 (`release_notes` split-repo constraint) + forgeplan#291 (restore returns to draft, not prior status).
- **Refs**: PRD-038, R_eff=0.90 grade A, PR #80.

## [1.51.0] - 2026-05-20

### Sprint J+K — 4 new MCP tools verified live

- **Added** — MCP tool verdicts for `forgeplan_release_notes` (limited-use split-repo), `_restore` (delivers value), `_activity_stats` (delivers value), `_fpf_rules` (delivers value).
- **Added** — Anomaly #12 (release_notes split-repo) + Anomaly #13 (restore status FSM) documented.
- **Changed** — `forgeplan-workflow` v1.10.0 → v1.10.1 (Phase 7.3 added).
- **Refs**: PRD-037, EVID-063, R_eff=1.0 grade A, PR #78.

## [1.50.0] - 2026-05-20

### Sprint G — adopt forgeplan core deliveries + R_eff cascade fix

- **Discovered** — 7 new MCP tools landed during Sprint A-F (forgeplan_discover_*, _release_notes, _ingest, _restore, _playbook_run, _activity / _stats, _fpf_rules).
- **Fixed** — Anomaly #5 (R_eff cascade footgun) PARTIAL: PRD-021 weakest_link moved EVID-033 → PRD-018 via CLI v0.31.0 `forgeplan unlink`.
- **Refs**: PRD-035, EVID-062, R_eff=1.0 grade A, PR #77.

## [1.49.0] - 2026-05-20

### Sprint F — plugin-side closure refinements

- **Added** — plugin-side refinements following Sprint E GA v2.3.0 release (small docs/anti-pattern fixes across multiple plugins).
- **Refs**: PRD-034, R_eff=1.0 grade A, PR #76.

## [1.48.0] - 2026-05-19

### Sprint E — closure pack + GA v2.3.0 prep

- **Added** — 7 Profile B agent body patches for organic `NEED_USER_INPUT` sentinel emission.
- **Added** — docs sync + AGENTS.md (cross-CLI context shim) + live smoke verification.
- **Released** — GA v2.3.0 multi-agent autonomy framework.
- **Refs**: PRD-033, EVID-060, R_eff=1.0 grade A, PR #75.

## [1.47.0] - 2026-05-19

### Sprint D — pipeline self-healing framework

- **Added** — `/forge-cleanup` skill (stale artifact cleanup) + `NEEDS_ACTIVATION` sentinel.
- **Added** — Parser integration into `/forge-cycle` + `/autorun` for 3-tier resolution (AUTO/ADI/USER).
- **Added** — `mm-pipeline-anomalies` mental model (9 initial anomaly kinds).
- **Refs**: PRD-032, EVID-059, R_eff=1.0 grade A, PR #74.

## [1.46.0] - 2026-05-19

### Sprint C — /autorun resume protocol + session checkpoint schema

- **Added** — `/autorun` resume protocol — picks up from checkpoint on session restart.
- **Added** — `docs/SESSION-CHECKPOINT-SCHEMA.md` (643-line spec).
- **Refs**: PRD-031, EVID-058, R_eff=1.0 grade A, PR #73.

## [1.45.0] - 2026-05-19

### Sprint B — autonomy closure pack (7 deliverables, 3 waves)

- **Added** — Parser integration into `/forge-cycle` + `/autorun` for `NEED_USER_INPUT` sentinel.
- **Added** — Methodology citation in 17 forgeplan-aware agents (Profile A/B body).
- **Added** — Profile A Step 10 retain convention.
- **Added** — `/project-agent-scaffold`, `/agent-fetcher`, `/forge-progress` skills.
- **Refs**: PRD-030, EVID-057, R_eff=1.0 grade A, PR #72.

## [1.44.0] - 2026-05-19

### Sprint A — UX-layer autonomy skills

- **Added** — `/agent-advisor` skill + `NEED_USER_INPUT` sentinel protocol + prompt-router hook.
- **Refs**: PRD-029, EVID-056, R_eff=1.0 grade A, PR #71.

## [1.43.0] - 2026-05-19

### fpl-init operating contract v3 marker — closes PRD-022 AC-3

- **Added** — `<!-- forgeplan-operating-contract:v3 -->` marker + idempotent migration from v2.
- **Refs**: PRD-022 AC-3, PR #68.

## [1.42.0] - 2026-05-19

### PRD-022 Tier A + final legacy sweep — 100% canonical-lint

- **Changed** — Tier A canonical-lint sweep + final legacy descriptor refresh across all 13 plugins.
- **Refs**: PRD-022, PR #67.

## [1.41.0] - 2026-05-19

### Canonical-lint sweep — 3 packs + Tier B descriptors

- **Changed** — agents-core / agents-domain / agents-github canonical-lint compliance.
- **Refs**: PRD-022, PR #66.

## [1.40.0] - 2026-05-19

### agents-sparc 100% canonical-lint compliance

- **Changed** — agents-sparc v1.2.0 — 100% canonical-lint compliance.
- **Refs**: PR #65.

## [1.39.0] - 2026-05-19

### fpl-skills PRD-022 Batch 2 partial — refine + research MCP-first

- **Changed** — `/refine` + `/research` skills hybrid MCP-first (PRD-022 Phase 2 Batch 2).
- **Refs**: PRD-022, PR #64.

## [1.38.0] - 2026-05-19

### Post-PRD-026 README refresh + LR fix

- **Changed** — README polish + LR forgeplan-aware detection (B2 disallowedTools + body heuristic).
- **Refs**: PR #62, #63.

## [1.37.0] - 2026-05-19

**internal release** — LR lint fix iteration during PRD-026 closure; see commit `aeba7a1`.

## [1.36.0] - 2026-05-19

### PRD-026 — CRUD-R-A canonical agent matrix

- **Added** — 3 generic agents (`artifact-author`, `artifact-reviewer`, `artifact-maintainer`) + Profile D maintainer.
- **Added** — CRUD-R-A canonical agent matrix documented (B2 paradigm: `disallowedTools` denylist + MCP inheritance).
- **Refs**: PRD-026, R_eff=1.00 grade A, EVID-050..051.

## [1.35.0] - 2026-05-19

**internal release** — PRD-026 iteration intermediate; see commits between `985600b` and `ccae4b5`.

## [1.34.0] - 2026-05-19

### PRD-026 — forgeplan-aware agent layer (Phase 1-6)

- **Added** — 14 canonical forgeplan-aware agents (B2 paradigm).
- **Added** — Lint rules + canon documentation in AGENT-AUTHORING-GUIDE.md.
- **Refs**: PRD-026, PR #60.

## [1.33.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.32.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.31.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.30.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.29.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.28.0] - 2026-05-18

**internal release** — PRD-026 iteration; see PR #60 history.

## [1.27.0] - 2026-05-18

### fpl-hsmem v2.1.0 — Hindsight memory plugin full documentation set

- **Added** — fpl-hsmem v2.1.0 — full documentation set bump.
- **Refs**: commits `12d69aa7` + `89bc418d`.

## [1.26.0] - 2026-05-18

**internal release** — fpl-hsmem consolidation iteration.

## [1.25.0] - 2026-05-18

### v0.32 loop closure — multi-agent + cross-CLI + Hindsight memory plugin

- **Added** — fpl-hsmem plugin (Hindsight memory v2 with auto UserPromptSubmit/Stop/SessionEnd hooks).
- **Added** — Multi-agent + cross-CLI v0.32 loop closure (PRD-025/026 baseline).
- **Refs**: PR #59.

## [1.24.0] - 2026-05-16

### fpl-skills v1.11.0 — PRD-022 Phase 2 Batch 1

- **Changed** — 5 skills hybrid MCP-first wiring (PRD-022 Phase 2 Batch 1).
- **Refs**: PRD-022, fpl-skills v1.11.0.

## [1.23.0] - 2026-05-08

**MCP-first wiring across fpl-skills ecosystem (Phase 1)** — implements `mcp__forgeplan__*` tool preference in /sprint, /autorun, /forge-cycle, /forge-audit; bumps operating contract `:v1` → `:v2` with idempotent migration via `/fpl-init`; setup guide gains `/mcp` smoke step. Refs PRD-021 (Deep depth, conf 90%, validated PASS).

### The motivation

User directive: «mcp да должен быть в скиллах и во всей нашей экосистеме» («MCP should be in the skills and in our whole ecosystem»). PRD-018 contract `:v1` had a forward-compat note ("prefer `mcp__forgeplan__*` tools when wired"), but until v1.9.2 (PR #57) the MCP server didn't actually start due to bad `args` config. Post-v1.9.2 fix: ~60 `mcp__forgeplan__*` tools available, full lifecycle empirically validated end-to-end (EVID-033). PRD-021 makes this default behaviour in all 4 high-traffic multi-agent skills.

### Phase 1 scope (this PRD ships)

4 high-traffic skills + operating contract migration + setup guide. Phase 2 (PRD-022) will cover remaining ~18 skills.

### Added
- `fpl-skills` v1.9.2 → **1.10.0** (minor — new MCP-first behaviour with shell fallback):
  - **Operating contract `:v2` block + idempotent migration** in `/fpl-init` step 7-bis:
    - New marker `<!-- forgeplan-operating-contract:v2 -->` keys idempotency
    - `:v1` block detected → user prompted to upgrade (one yes/no, default yes)
    - Python migration replaces `:v1` block with `:v2` preserving surrounding content
    - `:v2` content adds explicit "Tool selection" preamble: prefer `mcp__forgeplan__*` when present, fallback to shell, warn if neither
    - Workflow commands now use MCP-style names (`forgeplan_search`, `forgeplan_claim`, `forgeplan_dispatch`, `forgeplan_new`, `forgeplan_link`, `forgeplan_score`, `forgeplan_activate`, `forgeplan_health`)
  - **`/sprint` SKILL.md**:
    - New top-level **"Tool selection (MCP vs shell — PRD-021)"** preamble with probe pattern + decision table
    - §4a-bis dispatch: MCP-first variant (`mcp__forgeplan__forgeplan_dispatch`) + shell fallback
    - §4b.g teammate-prompt: both MCP and shell variants — teammate selects MCP if `mcp__forgeplan__forgeplan_claim` is in their tool list
    - §4b-bis evidence: MCP-first via `mcp__forgeplan__forgeplan_new` + `forgeplan_link`; shell fallback preserved
    - `_next_action` field from MCP responses gets relayed to user reports
  - **`/autorun` SKILL.md** autopilot directive: MCP-first preference baked in, propagates to delegated skills (sprint inherits)

- `forgeplan-workflow` v1.6.0 → **1.7.0** (minor — MCP-first in /forge-cycle + /forge-audit):
  - **`/forge-cycle` Step 5 Build**:
    - New "Tool selection (MCP vs shell)" subsection with probe instructions
    - SPARC pipeline (specification/pseudocode/architecture/refinement) shows both MCP variants (`mcp__forgeplan__forgeplan_claim` + `forgeplan_release`) and shell fallback
    - Direct-implementation path (Standard/Tactical without SPARC) also gets MCP-first treatment
  - **`/forge-audit` Step 1 + Step 5**:
    - Step 1 claim slot: MCP-first with `ttl_minutes=60`; shell fallback
    - Step 5 evidence emission: `mcp__forgeplan__forgeplan_new` + `forgeplan_link` + optional `forgeplan_score` re-compute on parent; shell fallback

- **`docs/SETUP-GUIDE-NEW-REPO.md`** Step 7 (Smoke test):
  - New §7.0 "MCP server reachable (PRD-021)" — instructs user to run `/mcp` after Claude Code restart, verify `forgeplan · ✓ connected`, troubleshoot if `failed` (typical cause: stale `args: ["mcp"]` — re-run `/fpl-init` auto-fixes)

### Changed
- `marketplace.json`: catalog 1.22.2 → **1.23.0** (minor — new behavior across two plugins); fpl-skills 1.9.2 → 1.10.0; forgeplan-workflow 1.6.0 → 1.7.0; descriptions updated to mention PRD-021.
- `plugin.json` (fpl-skills): version 1.9.2 → 1.10.0.
- `plugin.json` (forgeplan-workflow): version 1.6.0 → 1.7.0; description mentions MCP-first per PRD-021.

### Notes

**What this fundamentally changes**: previously skills called `forgeplan` via shell only. Even after MCP server worked (post-v1.9.2), agents kept calling shell because that's what the prose said. PRD-021 updates skill prose so agents *actively prefer* the structured MCP path when available.

**`_next_action` methodology-as-protocol**: every MCP response includes a `_next_action` field where the forgeplan server itself populates the next correct workflow step ("Add structured fields, then forgeplan_link", "All passed! → forgeplan_activate", etc.). Skills relay this verbatim — server-driven methodology rather than skill-prose-encoded methodology.

**Backward compat**: shell fallback preserved everywhere. If MCP tools absent (server not running, or pre-v1.9.2 broken config still in place), skills work identically to v1.9.2 behaviour. No regression for shell-only environments.

**Migration**: existing user CLAUDE.md `:v1` blocks unchanged unless user re-runs `/fpl-init` and confirms upgrade. Fully idempotent — no surprise mutations.

### Phase 2 (deferred to PRD-022)

Remaining ~18 forgeplan-aware skills get MCP-first wiring in a follow-up PR:
- /research, /audit, /diagnose, /refine, /build, /restore (single-agent flows)
- /shape, /rfc, /riper (authoring flows — benefit most from `forgeplan_new` + `forgeplan_validate`)
- /briefing, /forge-report, /do, /team (reports + orchestration)
- /c4-diagram, /ddd-decompose, /migrate-from-dev-toolkit (specialised)
- /bootstrap, /setup, /gh-project (init + integration)

Phase 1 covers ~80% of forgeplan-traffic by user action volume; Phase 2 covers the long tail.

### PRD-021 — Acceptance criteria status

- [x] AC-1..AC-6 verified by design (skill prose includes both MCP and shell paths with probe-based selection)
- [x] AC-7: `./scripts/validate-all-plugins.sh` passes
- [x] AC-8: setup guide updated with `/mcp` smoke step
- [ ] AC-9 (PRD-022 stub for Phase 2): deferred to next session

## [1.22.2] - 2026-05-08

**Fix `/fpl-init` MCP server config** — `args: ["mcp"]` produced a hanging command (`forgeplan mcp` is a parent command waiting for subcommand), causing Claude Code to report `failed to reconnect to forgeplan` for every project bootstrapped with v1.6.0+ of `/fpl-init`. Switched to `args: ["serve"]` — the direct stdio MCP server entry-point.

### Fixed
- `fpl-skills` v1.9.1 → **1.9.2** (patch — config-template fix in `/fpl-init`):
  - `plugins/fpl-skills/skills/fpl-init/SKILL.md` step 5 (Wire `.mcp.json`):
    - **Target shape `args` field**: `["mcp"]` → `["serve"]`. `forgeplan mcp` is a parent command with subcommands (`serve`, `install`, `help`); without a subcommand it hangs awaiting one, which manifests as MCP handshake failure in Claude Code.
    - **Python merge implementation**: now detects the buggy `args == ["mcp"]` shape on existing `.mcp.json` files and upgrades to `["serve"]` automatically (idempotent — re-running `/fpl-init` migrates broken configs).
    - **Added "Why `args: ["serve"]` not `["mcp"]`" rationale** inline so future edits don't regress.

### Changed
- `marketplace.json`: catalog 1.22.1 → **1.22.2**; fpl-skills 1.9.1 → 1.9.2.
- `plugin.json` (fpl-skills): version 1.9.1 → 1.9.2.

### Notes
**Discovery process**: user ran `/mcp` in Claude Code, output showed `forgeplan · ✘ failed`. Investigation: `forgeplan serve --help` revealed `Usage: forgeplan serve` (no subcommand needed, no `--stdio` flag), while `forgeplan mcp --help` showed it's a parent command. Empirical fix on this repo's `.mcp.json` from `["mcp"]` → `["serve"]` confirmed working.

**Existing `.mcp.json` files in user projects**: the upgraded merge logic in `/fpl-init` step 5 will auto-fix them on re-run (`args == ["mcp"]` is detected and replaced). Users can also patch manually with one-liner:
```bash
python3 -c "import json,pathlib; p=pathlib.Path('.mcp.json'); d=json.loads(p.read_text()); d['mcpServers']['forgeplan']['args']=['serve']; p.write_text(json.dumps(d,indent=2)+'\n')"
```

**No behavior change in working systems** — only repairs broken MCP wiring. Skills using forgeplan via shell (existing flow) are unaffected.

**Forward-compat to Option B (forgeplan MCP-first wiring)**: now that the MCP server actually starts, `mcp__forgeplan__*` tools should appear in Claude Code's deferred-tools list. PRD-021 (skill prose preferring MCP over shell) becomes practically possible — was theoretical until this fix.

## [1.22.1] - 2026-05-08

**Convention drift fix** — `/gh-project` skill prose + bilingual guides now match `orgs/ForgePlan/projects/5` server reality discovered during empirical setup (Step 4-6 of post-PRD-020 verification, EVID-031).

### Fixed
- `fpl-skills` v1.9.0 → **1.9.1** (patch — docs/prose only, no code or behavior change):
  - **`Type` → `Kind`**: `Type` is a reserved word in GitHub Projects v2 (`gh project field-create --name "Type"` returns `Name has already been taken`). Renamed to `Kind` throughout `plugins/fpl-skills/skills/gh-project/SKILL.md`, `docs/GITHUB-PROJECTS.md`, `docs/GITHUB-PROJECTS-RU.md`. Field name matches forgeplan's internal `kind: prd|rfc|adr` terminology — semantically cleaner.
  - **Status options lowercase**: server stores `In progress` / `In review` (lowercase compound noun); docs previously wrote `In Progress` / `In Review`. Now matches server.
  - **`Cancelled` status note**: GitHub default Status field has 5 options (`Backlog`, `Ready`, `In progress`, `In review`, `Done`) — no `Cancelled`. Convention table now notes "add via UI or remap `deprecated`→`Done`".
  - Added new section **"Server reality vs documented convention"** to `gh-project/SKILL.md` summarising 4 quirks (Type→Kind, Cancelled missing, lowercase Status, P3 missing) with mitigations.

### Added
- **`docs/SETUP-GUIDE-NEW-REPO.md`** (~300 lines) — comprehensive end-to-end setup guide for bringing **any** new or existing repo into the ForgePlan ecosystem. Bilingual prose (RU primary, EN technical terms). Covers:
  - Pre-requisites (host-level, one-time): forgeplan CLI, gh CLI scopes, Claude Code, ForgePlan marketplace plugin install
  - Step 1: create repo + GitHub Projects v2 board
  - Step 2: `/fpl-init` 11-step bootstrap (forgeplan init + CLAUDE.md + docs/agents/)
  - Step 3: field schema setup with `gh project field-create` x4 (Kind/Forgeplan-ID/Plugin/Priority)
  - Step 4: `/gh-project init` to write `.forgeplan/state/gh-project.yaml` with cached IDs
  - Step 5: auto-add workflow copy + edit + PAT secret (when GITHUB_TOKEN insufficient)
  - Step 6: labels creation (forgeplan/prd/rfc/adr)
  - Step 7: smoke tests (test issue, chat-driven /sprint, /forge-cycle)
  - Step 8: daily flow examples (Standard+ feature, Tactical fix, audit)
  - Reference + Troubleshooting (6 common failure modes with fixes) + printable Checklist
  - All lessons learned from `orgs/ForgePlan/projects/5` setup empirical run baked in (no `Type` reserved-word hits, correct lowercase status, PAT setup if GITHUB_TOKEN denied).

### Changed
- `marketplace.json`: catalog 1.22.0 → **1.22.1**; fpl-skills 1.9.0 → 1.9.1.
- `plugin.json` (fpl-skills): version 1.9.0 → 1.9.1.

### Notes
**No behavior change** — only doc text and skill prose. Existing `.forgeplan/state/gh-project.yaml` files (created post-`/gh-project init` with actual server-side IDs cached) already had correct field IDs and option labels. This patch makes the *human-facing* docs match what the skill *actually does* at runtime.

**Discovery process**: post-PRD-020 verification run did empirical `gh project field-create` calls. 3 of 4 needed fields created cleanly; `Type` returned reserved-word error. Lookup of actual `gh project field-list` output revealed lowercase status options + missing P3/Cancelled. Documented in Hindsight Group 5 (`forge-marketplace` bank).

## [1.22.0] - 2026-05-08

**Unconditional `forgeplan claim/dispatch/evidence` wiring across `/sprint`, `/autorun`, `/forge-cycle`, `/forge-audit`** — closes the gap discovered in v1.21.0 audit (T4+T5 FAIL CONFIRMED) where chat-driven sprints and SPARC pipelines bypassed the artifact graph entirely. Refs PRD-020 (Deep depth, conf 90%, validated PASS).

### The gap that motivated this

PRD-018 (v1.20.0) put the operating contract in CLAUDE.md as the always-on enforcement lever. But the skill bodies still had **conditional** wiring: line 350 of `/sprint` SKILL.md literally said "Forgeplan-aware (only if task references an artifact ID like PRD-NNN/RFC-NNN/SPEC-NNN)". `/forge-cycle` and `/forge-audit` had **zero** claim mentions — they spawned SPARC and review agents directly via Task tool.

Real-world impact (per dev quote that surfaced it): "у меня все равно в обход forgeplan agents их спавнит, только если ему прямо не сказать использовать forgeplan". Confirmed empirically by audit T4 (3 cite-by-line proofs in `/sprint` SKILL.md) and T5 (`/forge-cycle` 4 SPARC agents → 0 claims, `/forge-audit` 0 claim mentions).

### Added — synthetic SESSION-id pattern

When a task is chat-driven (no `PRD-NNN/RFC-NNN/SPEC-NNN` referenced), skills now derive:

```bash
SESSION_ID="SESSION-$(date -u +%Y-%m-%d-%H%M%S)"
```

…and use it as the artifact-id for `forgeplan claim/release/evidence` calls. Format is sortable, parseable, unambiguous. TTL stays at the default 30 min; auto-expire keeps the claim graph clean.

`/forge-audit` uses the `AUDIT-` prefix instead (`AUDIT-2026-05-08-123456`) to distinguish audit work from sprint work in `forgeplan claims` output.

### Added (changes per skill)

- `fpl-skills` v1.8.0 → **1.9.0** (minor — behavior change, fully backward-compatible for artifact-driven flows):
  - **`/sprint` §4a-bis**: renamed "Forgeplan dispatch (artifact-driven sprints)" → "Forgeplan dispatch + session derivation". Always derives `SESSION_ID` first; calls `forgeplan dispatch` only when real artifact-IDs present (dispatch needs `affected_files` to be useful — no point calling it for chat-driven plans).
  - **`/sprint` §4b.g**: removed `(only if task references an artifact ID like PRD-NNN/RFC-NNN/SPEC-NNN)` gate. Pattern `${ARTIFACT_ID:-$SESSION_ID}` — every teammate claims unconditionally. Includes failure-path `forgeplan release` so abandoned waves don't leave stale claims.
  - **`/sprint` §4b-bis**: removed `(artifact-driven sprints)` qualifier. Both modes now emit ≥1 evidence per sprint — chat-driven mode uses `SESSION_ID` in the evidence title, optionally linked to a NOTE for persistence.
  - **`/autorun` autopilot directive**: `FORGEPLAN-AWARE — UNCONDITIONAL when forgeplan CLI is on $PATH (PRD-020)`. Delegated skills (sprint, etc.) inherit the unconditional wiring.

- `forgeplan-workflow` v1.5.0 → **1.6.0** (minor — adds claim/release wiring to a workflow that previously had zero):
  - **`/forge-cycle` Step 5 (Build)**: SPARC pipeline now wraps each phase (specification/pseudocode/architecture/refinement) with explicit `forgeplan claim` + `forgeplan release` keyed on `${PRD_ID:-SESSION-...}`. For Tactical work (no PRD created in Shape phase), uses synthetic SESSION-id. Direct-implementation path (Standard/Tactical without SPARC) also gets claim wrapping.
  - **`/forge-audit` Step 1 + Step 5**: claims `${1:-AUDIT-...}` at start (60-min TTL — audits run longer than sprints), releases at end. Step 5 evidence emission moved from "Optional" to mandatory — audit trail is the *point* of this command.

### Changed
- `marketplace.json`: catalog 1.21.0 → **1.22.0** (minor — behavior change in two plugins); fpl-skills 1.8.0 → 1.9.0; forgeplan-workflow 1.5.0 → 1.6.0; descriptions on both updated to mention PRD-020.

### Notes

**Why "unconditional" and not "always claim if forgeplan present"**: same thing operationally — if forgeplan CLI is missing, all `forgeplan` calls are no-ops via the existing `command -v forgeplan && ...` probe in §4a-bis. The "unconditional" wording in the SKILL.md prose is what changed: removing the guard that gated on artifact-ID presence in the task description.

**Backward compat — artifact-driven flows**: identical trace to v1.21.0. The `${ARTIFACT_ID:-$SESSION_ID}` pattern resolves to the real artifact-ID first. Existing `/sprint "implement PRD-018"` produces same claim/evidence pattern as before (verified by AC-2 / AC-8 design review).

**TTL housekeeping**: synthetic claims auto-expire after 30 min (sprint) / 60 min (audit). For long-running sessions, teammates can refresh via re-claim. Stale-claim cleanup not yet automated — `forgeplan claims --filter expired=true` future improvement.

**Operating contract `:v1` → `:v2` (deferred)**: PRD-020 FR-008 specifies bumping the CLAUDE.md operating contract marker so existing repos can detect a content change and re-inject. Implemented in this PR for the marketplace itself; existing user-project CLAUDE.md files will stay on `:v1` until they re-run `/fpl-init` (which is idempotent). Not a blocker — `:v1` says "claim per teammate before they start" which is *also* what `:v2` says, just stronger phrasing.

**Out of scope (deferred)**:
- `forgeplan claims --filter session=true` housekeeping subcommand (forgeplan-core change, not marketplace).
- Auto-derive `affected_files` from task descriptions for chat-driven dispatch usefulness (heuristic-prone; requires file-mention parsing).
- Migration tool for existing `:v1` CLAUDE.md → `:v2` re-inject (manual via `/fpl-init` re-run).

### PRD-020 — Acceptance criteria status

- [x] AC-1..AC-9 — design verified in skill prose. Empirical smoke-test (post-merge): chat-driven `/sprint "refactor X"` should produce ≥1 SESSION-claim + ≥1 evidence (`forgeplan claims` and `forgeplan list -k evidence` confirm).
- [x] AC-7: `./scripts/validate-all-plugins.sh` passes.
- [x] AC-8: backward compat — artifact-driven trace unchanged.

## [1.21.0] - 2026-05-08

**GitHub Projects v2 integration** — project-agnostic skill, convention guide, auto-add workflow template. Refs PRD-019 (validated via `/forge-cycle` autonomous run; routed Standard, conf 90%).

The gap this fixes: ForgePlan/marketplace ships PRs daily and has a project board (`orgs/ForgePlan/projects/5`), but no convention for what goes there, no automation, and no documented mapping between forgeplan artifact lifecycle and project Status. Same enforcement-via-convention pattern as PRD-018 (operating contract), now applied to GitHub Projects.

### Added
- `fpl-skills` v1.7.1 → **1.8.0** (minor — new skill, fully backward-compatible):
  - **`/gh-project` skill** (~250 LOC SKILL.md) — five operations:
    - `init` — interactive one-time setup; reads project number + owner, verifies via `gh project view`, lists fields, warns on missing recommended fields (Status, Type, Forgeplan-ID, Plugin), caches field IDs + single-select option IDs into `.forgeplan/state/gh-project.yaml`.
    - `add-pr [<url>]` — adds current PR (or explicit URL) to configured board with Type derived from conventional-commit prefix in title.
    - `link-prd <PRD-NNN>` — for Standard+ PRDs: creates GH issue with body referencing the artifact, adds to board, sets Forgeplan-ID + Type fields. Refuses for Tactical-depth artifacts (PR-only path).
    - `sync-status <ARTIFACT-ID>` — reads forgeplan artifact status, writes Status field on the board with full mapping (draft/active/superseded/deprecated → Backlog/In Progress/Done/Cancelled).
    - `list [--filter status=<X>]` — pretty-prints current board items.
  - **Project-agnostic by design**: skill never hardcodes project numbers or owner names. All values live in per-project `.forgeplan/state/gh-project.yaml` (added to `.gitignore` automatically by `init`). The same skill works in marketplace (project 5), in any other ForgePlan repo with a different board, in user-owned projects, etc.
  - **Field IDs cached** in config for speed — `gh project item-edit` requires field IDs not names. Refresh via re-running `init`.

### Added (workflow + docs)
- `docs/templates/auto-add-to-project.yml` — reusable GitHub Actions workflow template using official `actions/add-to-project@v1`. Two placeholders: `{{PROJECT_URL}}` (must replace before commit). Includes inline comments on auth (`GITHUB_TOKEN` vs fine-grained PAT), label filters, AND/OR/NOT operators.
- `.github/workflows/auto-add-to-project.yml` — filled-in copy for marketplace (project=5, owner=ForgePlan). Auto-adds new issues + PRs to the project board.
- `docs/GITHUB-PROJECTS.md` + `-RU.md` (~250 LOC each) — bilingual convention guide:
  - TL;DR (6-step quickstart)
  - Convention table: what goes on the board, when, why
  - Status mapping (Forgeplan ↔ Project)
  - Label conventions
  - Recommended field schema (5 fields with rationale per field)
  - Two auto-add paths (built-in project workflow vs `actions/add-to-project@v1`) — when to choose which
  - Authentication (classic PAT vs fine-grained, required scopes per case)
  - End-to-end examples (new repo setup, Standard+ PRD lifecycle, Tactical-PR-only path)
  - CLAUDE.md inject pattern (analogue to PRD-018 operating contract)
  - Troubleshooting (5 common failure modes + fixes)
  - References (GitHub docs + actions/add-to-project + gh CLI manual)
- `CLAUDE.md` (marketplace) — gains 13-line `## GitHub Projects integration` section with `<!-- gh-project-convention:v1 -->` marker for idempotency. Catalog version bumped to 1.21.0; plugin count "10 → 11" reflects fpl-skills' new skill being a notable enough addition to flag.

### Changed
- `marketplace.json`: catalog 1.20.1 → **1.21.0** (minor — new skill in fpl-skills); fpl-skills entry 1.7.1 → 1.8.0; description mentions `/gh-project`.
- `plugin.json` (fpl-skills): version 1.7.1 → 1.8.0; skills array gains `gh-project` (alphabetically inserted between `fpl-init` and `migrate-from-dev-toolkit`); description updated to "22 engineering skills".

### Notes
**Why project-agnostic from day 1**: original design hardcoded `project 5` in skill body. User caught it during design review ("я верно понимаю что скилл не завязан на конкретном проекте?") — drove the redesign to per-project `.forgeplan/state/gh-project.yaml` config. The skill now works in any repo without code change; only the YAML differs.

**Two auto-add paths documented because both have valid use-cases**:
- Built-in project workflow (UI-configured, no `.github/workflows/` file needed) — simplest case.
- `actions/add-to-project@v1` — needed for label-based AND/OR/NOT filters or multi-repo source.

Marketplace uses the Action path so the convention is reproducible (workflow file is reviewable + version-controlled + copy-pasteable to other ForgePlan repos).

**Out of scope (deferred)**:
- Auto-creating missing project fields. User owns the schema; skill warns + prints `gh project field-create` command. Auto-create would silently mutate user's project.
- Bidirectional issue body ↔ forgeplan body sync. One-way reference (issue body has `## Forgeplan artifact` line pointing at PRD-NNN) is sufficient.
- GitHub Projects v1 (classic) — discontinued; only v2 supported.
- Bot-owned automatic Forgeplan-ID assignment based on PR title regex. Heuristic-prone; manual `link-prd` is more reliable.

### PRD-019 — Acceptance criteria status (post-build, pre-merge)

- [x] AC-1..AC-7 — see PRD-019 body. All implemented in skill prose / template / guide; AC-7 (works on hypothetical second repo) verified by design review.

## [1.20.1] - 2026-05-08

Bug-fix found during smoke-test of v1.20.0 SessionStart hook (PRD-018 deliverable). Routed Tactical (`forgeplan route`, confidence 90%, no PRD pipeline — just do it). Evidence to be linked back to PRD-018 post-merge.

### Fixed
- `fpl-skills` v1.7.0 → **1.7.1**:
  - `plugins/fpl-skills/hooks/scripts/session-start.sh` — `timeout` is GNU coreutils; on bare macOS without homebrew it's not on `$PATH`, causing the new health-probe block to silently fail (exit 127) and never surface the next-action warning. Fix: detect `timeout` availability with `command -v timeout`; if absent, run `forgeplan health --json` directly without the wrapper. forgeplan CLI itself is fast (<1s typical) and the hook still has its own 3-second timeout from `hooks.json`, so the safety net stays intact even without GNU coreutils.

### Changed
- `marketplace.json`: catalog 1.20.0 → **1.20.1**; fpl-skills entry 1.7.0 → 1.7.1.
- `plugin.json` (fpl-skills): version 1.7.0 → 1.7.1.

### Notes
**How this was found**: smoke-test 2 (SessionStart hook all paths) used a fake forgeplan shim with `env PATH="/tmp/fakebin:/usr/bin:/bin"` to simulate non-clean health. The PATH-strip incidentally removed `/opt/homebrew/bin/timeout`, causing `bash -x` trace to show `timeout 2 forgeplan health --json` exiting 127 silently. Real-world impact: any macOS user without homebrew or `gnu-coreutils` had a no-op health hook, defeating the v1.20.0 SessionStart improvement on those systems.

**Re-test after fix**: same simulation now correctly prints `⚠ forgeplan health: 1 orphan / 2 stub(s) (PRD-100, PRD-101) / 1 possible-dup pair(s) / 2 stale evidence — close before new work` plus `→ forgeplan supersede PRD-100 --by <NEW>`.

## [1.20.0] - 2026-05-08

**Forgeplan operating contract enforcement** — closes the gap where skills described forgeplan integration but didn't enforce it across sessions. Refs PRD-018 (planned and validated via `/forge-cycle` autonomous run).

The frustration this fixes: agents read SKILL.md only when a skill triggers; between skill invocations they fall back to general heuristics and skip artifact-graph operations (`forgeplan search`, `new evidence`, `link`, `activate`). User had to manually remind every session. Now the contract lives in CLAUDE.md (auto-loaded into every session context) plus the SessionStart hook surfaces concrete next-action when health is non-clean.

### Added
- `fpl-skills` v1.6.0 → **1.7.0** (minor — two new behaviours, both forgeplan-CLI-gated, fully backward-compatible):
  - **`/fpl-init` step 7-bis: operating contract injection into project CLAUDE.md**
    - When `/fpl-init` runs in a project with forgeplan CLI on `$PATH`, it offers (one yes/no prompt, defaults to yes per step-3 plan approval) to append a 13-line `## Forgeplan operating contract` section to project CLAUDE.md.
    - Section structure: **Before** (`forgeplan search` + `list -s draft`) → **During** (multi-agent: `claim` + `dispatch`) → **After** (`new evidence` + `link` + `score` + `activate`). Plus a forward-compat note about preferring `mcp__forgeplan__*` tools when available.
    - Idempotent via marker `<!-- forgeplan-operating-contract:v1 -->`. Re-running `/fpl-init` detects the marker and skips re-injection silently.
    - Step 11 (Report) gains an "Operating contract" line.
  - **SessionStart hook: `forgeplan health --json` next-action surfacing**
    - `plugins/fpl-skills/hooks/scripts/session-start.sh` now runs `timeout 2 forgeplan health --json` (gracefully degrading on absence/error) and surfaces a 2-line next-action when the artifact graph is non-clean (orphans, stubs, possible-duplicates, or stale evidence).
    - Output format: `⚠ forgeplan health: <N orphans / N stubs (id-list) / N possible-dup pairs / N stale evidence> — close before new work` + `→ <first concrete CLI from forgeplan's own next_actions array>`.
    - Healthy projects print no extra line. CLI absent → no extra line. Python3 used for JSON parsing (already a hook dependency); 2-second timeout caps the cost.

### Changed
- `marketplace.json`: catalog 1.19.0 → **1.20.0**; fpl-skills entry 1.6.0 → 1.7.0; description updated to mention contract injection + hook.
- `plugin.json` (fpl-skills): version 1.6.0 → 1.7.0.

### Notes
**Why CLAUDE.md and not skill prose**: skill descriptions live in SKILL.md and load only when their skill triggers. Between triggers, agents work from system context where skill rules don't reach. CLAUDE.md is auto-loaded into every session by Claude Code — the contract sits in the always-on context. This is the strongest enforcement lever the marketplace can pull without changing forgeplan-core.

**Forward-compat to option B (MCP wiring)**: contract mentions `mcp__forgeplan__*` tools as preferred when available. When option B lands (separate PR — `.mcp.json` config + `mcp__forgeplan__*` callsites in skills), no contract change needed.

**Out of scope (deferred)**:
- Refactoring all 22 forgeplan-aware skills to share a single `FORGEPLAN-PROBE.md` reference (option C from prior discussion). With contract in CLAUDE.md, the per-skill probe-section refactor has diminishing returns.
- Auto-detecting forgeplan and injecting without asking. The contract injection requires explicit user yes — agent autonomy stops at modifying user-owned files.

### PRD-018 — Acceptance criteria status

- [x] AC-1: `/fpl-init` in fresh repo offers contract injection — implemented via step 7-bis prose.
- [x] AC-2: Contract section appears in CLAUDE.md with the four-phase template — verified template in skill prose.
- [x] AC-3: Re-running `/fpl-init` skips on marker presence — idempotency guard documented.
- [x] AC-4: SessionStart in repo with stubs prints concrete warning + tip — parser tested with simulated non-clean JSON.
- [x] AC-5: SessionStart in repo without forgeplan CLI prints baseline only — `command -v forgeplan` guard.
- [x] AC-6: `./scripts/validate-all-plugins.sh` passes — verified pre-commit.

## [1.19.0] - 2026-05-08

`/sprint` and `/autorun` now wire the **forgeplan dispatch + claim + evidence loop** for artifact-driven sprints. Tasks taken from forgeplan as artifacts (PRD-NNN/RFC-NNN/SPEC-NNN), parallel-safe grouping computed by PRD-057 dispatcher, soft-claim per teammate, evidence emitted per artifact at wave-close.

This is **option A** from the agent-team integration roadmap — prose-only patch, no new MCP tools, no new code. Uses existing forgeplan CLI capabilities (`dispatch`, `claim`, `new evidence`) wired into skill prose so teammates pull tasks from the artifact graph instead of operating in a vacuum.

### Added
- `fpl-skills` v1.5.0 → **1.6.0** (minor — new behavior in two skills, fully backward-compatible):
  - `/sprint` SKILL.md gains three new sub-steps:
    - **§4a-bis "Forgeplan dispatch (artifact-driven sprints)"** — when wave plan tasks reference forgeplan IDs, calls `forgeplan dispatch -n {agents} --json` for a parallel-safe grouping with Jaccard file-overlap detection (threshold 0.3, PRD-057). Used as a second-opinion check on the human-built wave plan; surfaces conflicts in a 3-row decision table (agree → go, conservative → go, disagree → stop and re-check ownership).
    - **§4b.g "Forgeplan-aware teammate prompt addendum"** — every teammate working on an artifact runs `forgeplan claim {artifact-id} --agent {kebab-name}` before starting (PRD-057 soft signal). Skipped if no artifact ID in task.
    - **§4b-bis "Per-artifact evidence emission"** — at wave-close, team-lead emits `forgeplan new evidence` + `forgeplan link --relation informs` per completed artifact (one evidence per artifact, not per teammate, not per wave — because a single artifact may span multiple teammates and waves).
  - `/sprint` "Forgeplan integration" section restructured: "Before / During / After" — During row mentions dispatch + claim flow; existing pre/post recommendations preserved.
  - `/autorun` SKILL.md autopilot directive extended with FORGEPLAN-AWARE block — surfaces the dispatch/claim/evidence wiring to delegated skills so they don't have to re-discover it.
  - `/autorun` "Forgeplan integration (clarified)" table row 2 (forgeplan CLI without forgeplan-workflow) updated to mention dispatch + claim per-teammate when task is artifact-driven.

### Changed
- `marketplace.json`: catalog 1.18.2 → **1.19.0** (minor — fpl-skills feature add); fpl-skills entry 1.5.0 → 1.6.0; description mentions PRD-057 dispatcher and claim/evidence loop.
- `plugin.json` (fpl-skills): version 1.5.0 → 1.6.0.

### Notes
**Backward compatibility**: skills detect artifact-driven mode by presence of forgeplan IDs in task descriptions. Chat-driven sprints (no IDs) take the existing path unchanged — no claim, no evidence per artifact, no dispatch. Existing `/sprint` invocations continue to work identically.

**No new MCP tools added** — uses existing `forgeplan dispatch`/`claim`/`new evidence` CLI subcommands (forgeplan ships an MCP server via `forgeplan serve --stdio`; that path is option B for a future patch and is out of scope here).

**Soft-claim trade-off**: `forgeplan claim` is a soft signal, not a hard lock. Two parallel sessions claiming the same artifact will both succeed locally; conflict detection happens at the artifact graph level, not at claim-time. Acceptable for current single-orchestrator use; if multi-orchestrator races become real, upstream forgeplan would add TTL + lease-renewal to claim.

## [1.18.2] - 2026-05-08

User-reported bug: `/plugin marketplace update forgeplan-marketplace` (lowercase) fails because Claude Code is case-sensitive and the canonical name in `marketplace.json` is `ForgePlan-marketplace` (PascalCase). Two top-level READMEs printed the broken lowercase form.

### Fixed
- `README.md`: update command line 310 — `forgeplan-marketplace` → `ForgePlan-marketplace`.
- `README-RU.md`: update command line 284 — same fix.
- `marketplace.json`: catalog 1.18.1 → **1.18.2**.

### Notes
`docs/USAGE-GUIDE.md` and `-RU.md` already documented the case-sensitivity correctly (with explicit "Wrong: forgeplan-marketplace / Right: ForgePlan-marketplace" examples) — those were intentional and not touched. Plugin install commands across all docs already use the correct `@ForgePlan-marketplace` form (148+ occurrences, none broken).

The marketplace name in your local registry is set when you run `/plugin marketplace add ForgePlan/marketplace` — so the canonical name is what GitHub reports for the marketplace.json `"name"` field. PascalCase F + P, lowercase rest. No version bump for plugins; this is a docs-only patch.

## [1.18.1] - 2026-05-08

Documentation sync for v1.18.0 — brings README/METHODOLOGIES/USAGE-GUIDE/ARCHITECTURE/AUTORESEARCH-INTEGRATION docs in line with the new mappings shipped in v1.18.0. No code or mapping changes.

### Changed
- `forgeplan-brownfield-pack` v1.3.0 → **1.3.1** (patch — docs only):
  - `README.md` and `README-RU.md`: section "2 mappings" → "5 mappings"; lists all five (c4, ddd, madr, obsidian, autoresearch) with one-line descriptions each.
- `docs/METHODOLOGIES.md` and `-RU.md`: added per-methodology sections for **MADR** and **Obsidian** (alongside existing DDD and C4 entries). Quick lookup table extended with rows for MADR, Obsidian, plus an updated Autoresearch row mentioning the new ingest mapping.
- `docs/USAGE-GUIDE.md` and `-RU.md`: brownfield-pack section description now lists all five mappings by name instead of generic "Obsidian, MADR, ad-hoc markdown".
- `docs/ARCHITECTURE.md` and `-RU.md`: brownfield-pack capability row updated from "Mappings + playbooks for migrating legacy docs (Obsidian, MADR)" to "5 mappings (c4, ddd, madr, obsidian, autoresearch) + 12 extraction skills + 2 playbooks".
- `docs/AUTORESEARCH-INTEGRATION.md` and `-RU.md`: "See also" section now distinguishes the two directions — `autoresearch-hooks.md` (outbound: skill → autoresearch command) and `autoresearch-to-forge.yaml` (inbound: autoresearch outputs → forge artifacts).
- `marketplace.json`: catalog 1.18.0 → **1.18.1**; brownfield-pack entry 1.3.0 → 1.3.1.

### Notes
This patch closes the documentation gap from v1.18.0 — the mappings YAMLs were shipped, but the user-facing docs that point at them weren't updated in the same PR. No new files; only edits to existing docs.

## [1.18.0] - 2026-05-08

Three new brownfield ingestion mappings: MADR, Obsidian vaults, and autoresearch outputs. The `forgeplan-brownfield-pack` plugin now covers five upstream formats end-to-end (c4, ddd, madr, obsidian, autoresearch).

### Added
- `forgeplan-brownfield-pack` v1.2.0 → **1.3.0** (minor — three new mappings):
  - **`mappings/madr-to-forge.yaml`** (~110 lines) — MADR (Markdown Architectural Decision Records, https://adr.github.io/madr/) → forge `adr` kind. Supports MADR 3.x and 4.x. Status normalization (proposed → draft, accepted → active, rejected → deprecated, superseded → superseded). Supersession-link extraction (`superseded by ADR-NNNN` / `supersedes ADR-NNNN`). Heading synonyms for the variants between MADR 3 and 4 templates. Path patterns: `docs/adr/`, `docs/decisions/`, `doc/architecture/decisions/`, `adr/` plus opt-in via frontmatter `kind: adr`.
  - **`mappings/obsidian-to-forge.yaml`** (~190 lines) — Obsidian vault → forge artifacts. Detects vault by `.obsidian/` marker; excludes templates/, daily/, journal/. Four-tier signal priority: frontmatter `kind:` → tag (`#prd`, `#epic`, `#adr`, `#hypothesis`) → folder pattern (PARA / Johnny.Decimal) → default to Note. MOC files → Epic; Project notes → PRD; tagged decision notes → ADR (with delegation to `madr-to-forge` if MADR-shaped). Resolves `[[wikilinks]]` to `relates_to` edges (lazy — broken links warn rather than fail).
  - **`mappings/autoresearch-to-forge.yaml`** (~210 lines) — autoresearch (uditgoenka/autoresearch v2.x) outputs → forge artifacts. Companion to existing `integration/autoresearch-hooks.md` (which describes the inverse direction). Maps each of the 7 autoresearch modes to the right forge kind: `--mode=glossary` → glossary, `--mode=use-case` → use-case, `--mode=invariant` → invariant, `--mode=intent` → note, `--mode=triangulate` → hypothesis, `--template=gherkin` → scenario, `--mode=canonical` → spec. Journal dispatcher routes per-artifact entries from `.autoresearch/journal-*.json`. Preserves anti-herd flag, mirrors decay policy, and surfaces `extract_score` composite metric as a Note for trend tracking.

### Changed
- `forgeplan-brownfield-pack/.claude-plugin/plugin.json`: version 1.2.0 → 1.3.0; description "2 mappings (c4-to-forge, ddd-to-forge)" → "5 mappings (c4-to-forge, ddd-to-forge, madr-to-forge, obsidian-to-forge, autoresearch-to-forge)".
- `marketplace.json`: catalog 1.17.0 → **1.18.0**; brownfield-pack entry 1.2.0 → 1.3.0; description updated to mention all 5 mappings.

### Notes
All three mappings follow the established schema-v1.0 convention (same as `c4-to-forge.yaml` and `ddd-to-forge.yaml`): `schema_version`, `mapping_name`, `source_plugin`, `sources` (path/frontmatter/tag patterns), per-mapping `extract` rules with `body_sections`, `synthesized` stubs, `extract_links` for cross-artifact edges, `source_ref` for traceability, `universal_rules`, `compat_notes` for pre-EPIC-008 fallbacks, and realistic `example_counts`. Pre-EPIC-008 fallback chain unified: glossary→note, use-case→prd, invariant→spec, hypothesis→problem, scenario→note.

The brownfield-pack now has reasonable coverage of the formats teams actually keep their decisions and notes in: Architecture-as-Code (c4, ddd), Decision Records (madr), Knowledge Management (obsidian), and Research Pipelines (autoresearch). The remaining gaps are intentional — domain-specific formats (Confluence exports, Notion, Jira tickets) belong in separate add-on mappings rather than bloating the core pack.

## [1.17.0] - 2026-05-08

Final piece of the methodology coverage trio: `/riper` orchestrator + AI-SDLC mapping doc + upstream methodologies bibliography.

### Added
- `fpl-skills` v1.4.0 → **1.5.0** (minor — one new skill):
  - **`/riper`** (~250 lines) — RIPER methodology orchestrator (Research → Innovate → Plan → Execute → Review). Thin wrapper that walks a task through 5 phases by delegating to existing fpl-skills (`/research` → `/refine` or `/fpf-decompose` → `/rfc create` → `/sprint` or `/forge-cycle` → `/audit`). Tracks current phase visibly. Honest about being a vocabulary overlay on top of `/forge-cycle` — the two converge on the same forgeplan artifact graph; choose by team vocabulary preference.
- `docs/AI-SDLC-MAPPING.md` and `-RU.md` (~200 lines each) — phase-by-phase reference table mapping common AI-SDLC phases (Concept → Research → Design → Specification → Build → Test → Release → Operate → Maintain) onto our marketplace commands. Worked example for "add magic-link auth" through all 9 phases. Honest about what we don't cover (production deployment, observability dashboards, compliance audits — typically the CI/CD and APM layers above us).
- `docs/UPSTREAM-METHODOLOGIES.md` and `-RU.md` (~250 lines each) — bibliography of the upstream projects forgeplan integrates: Quint-code (DDR + Verification Gate), BMAD-METHOD (PRD validation + adversarial review), OpenSpec (artifact DAG + delta-specs), FPF (F-G-R + ADI + CL), Karpathy autoresearch (loop discipline), git-adr (Rust CLI reference), adr-tools (canonical ADR), ccpm (Claude Code patterns). For each: where the upstream lives, what forgeplan adopted, what forgeplan adapted, when to read it.

### Changed
- `plugin.json` (fpl-skills): skills array `20 → 21` entries (+riper, alphabetically inserted). Description updated to mention RIPER orchestrator. Version 1.4.0 → 1.5.0.
- `marketplace.json`: catalog 1.16.0 → **1.17.0**; fpl-skills entry 1.4.0 → 1.5.0; description updated.
- `docs/USAGE-GUIDE.md` and `-RU.md`: Quick Reference adds `/riper` row right after `/c4-diagram`.
- Root `README.md` and `README-RU.md`: Documentation block extended to 8 entries — added "AI-SDLC mapping" and "Upstream methodologies" rows.

### Notes
With this release, the methodology coverage story is complete:
- **Built into forgeplan CLI** — BMAD validate, OpenSpec DAG, FPF/ADI reason, DDR template, R_eff, Evidence Decay (documented in METHODOLOGIES)
- **Marketplace skills** — `/shape`, `/refine`, `/ddd-decompose`, `/c4-diagram`, `/forge-cycle`, `/sprint`, `/audit`, `/research`, `/diagnose` etc.
- **Vocabulary overlays** — `/riper` (RIPER terminology), AI-SDLC-MAPPING.md (AI-SDLC vocabulary)
- **External companions** — autoresearch integration documented (AUTORESEARCH-INTEGRATION)
- **Reference** — UPSTREAM-METHODOLOGIES bibliography

The user picking "RIPER" or "AI-SDLC" terminology no longer hits a "not in our ecosystem" wall — they get either a wrapper command (`/riper`) or a mapping table (AI-SDLC) that translates to our canonical workflow.

## [1.16.0] - 2026-05-08

Two new interactive design skills — top-down complement to the existing brownfield-pack extraction skills (which work bottom-up from code).

### Added
- `fpl-skills` v1.3.0 → **1.4.0** (minor — two new interactive skills):
  - **`/ddd-decompose`** (~280 lines) — interview-driven Domain-Driven Design decomposition. Walks through identifying bounded contexts, ubiquitous language per context, aggregates, domain events, integration map. Outputs context map (Markdown + Mermaid) plus, when forgeplan CLI is available, Epic + per-context PRDs + Spec for cross-context contracts. Pairs with `/fpf-decompose` (general decomposition without DDD framing) and the `ddd-domain-expert` agent in `agents-pro` (advisory).
  - **`/c4-diagram`** (~280 lines) — interactive C4 architecture diagram generator. Walks through L1 Context (system + actors), L2 Container (runtime units inside system), L3 Component (per-container detail, optional), L4 Code (rare). Outputs Mermaid diagrams plus written context per level. Maps cleanly to forgeplan via `c4-to-forge.yaml` from `forgeplan-brownfield-pack` — top-down design vs the brownfield bottom-up ingestion path.

### Changed
- `plugin.json` (fpl-skills): skills array `18 → 20` entries (+ddd-decompose, +c4-diagram). Description updated. Version 1.3.0 → 1.4.0.
- `marketplace.json`: catalog version 1.15.0 → **1.16.0**; fpl-skills entry version 1.3.0 → 1.4.0.
- `docs/USAGE-GUIDE.md` and `-RU.md`: Quick Reference adds `/ddd-decompose` and `/c4-diagram` rows in the fpl-skills section.

### Notes
The two new skills close a real gap. We had:
- Bottom-up (brownfield): `forgeplan-brownfield-pack` extraction skills work from existing code → produce DDD/C4-style artifacts
- Mappings only (forgeplan integration): `c4-to-forge.yaml` and `ddd-to-forge.yaml` ingest existing diagrams/contexts
- Advisory agent: `ddd-domain-expert` and `architect-reviewer` in `agents-pro`

What was missing — **top-down interactive design**. A new system needs DDD/C4 decomposition through structured questions, not by analysing code that doesn't exist yet. `/ddd-decompose` and `/c4-diagram` fill this. The interview pattern is consistent with `/shape` and `/refine` (one focused question per turn, surface contradictions immediately, cap output to a draft).

## [1.15.0] - 2026-05-08

Reframed `autoresearch` (the metric-driven loop plugin by Udit Goenka) from "external mention" to **recommended companion** with a proper integration guide. Earlier docs treated it as a distant reference; in reality it composes naturally with `/forge-cycle` and the brownfield extraction skills.

### Added
- `docs/AUTORESEARCH-INTEGRATION.md` and `-RU.md` (~280 lines each) — full integration guide covering the autoresearch v2.0.03 command set (`plan`, `debug`, `security`, `predict`, `reason`), three integration patterns (autoresearch as Build phase of `/forge-cycle`; autoresearch standalone → Note + Evidence; security audit → Evidence), brownfield mapping (which extraction skills delegate to which autoresearch command), setup instructions, decision matrix, anti-patterns. RU version in plain Russian.

### Changed
- `docs/METHODOLOGIES.md` and `-RU.md`: Autoresearch promoted from "External" section to a new "Recommended companion" section. Quick lookup table updated with link to the integration guide.
- `docs/PLAYBOOK.md` and `-RU.md`: new use-case "Metric-driven iteration (autoresearch + ForgePlan)" with three patterns showing how PRD success criteria become autoresearch metrics, results captured as CL3 Evidence with `evidence_type: measurement`.
- Root `README.md` and `README-RU.md`: Documentation block extended to 6 entries (added "Autoresearch integration" row).
- `forgeplan-brownfield-pack` v1.1.0 → **1.2.0** (patch — description refreshed to mention autoresearch integration; no skill changes).
- Marketplace catalog metadata.version 1.14.0 → **1.15.0**.

### Notes
The earlier framing in METHODOLOGIES called autoresearch "an external tool we don't implement". Technically true, but strategically misleading — the brownfield-pack `integration/autoresearch-hooks.md` already maps each of our 12 extraction skills to autoresearch commands, and autoresearch's loop pattern is exactly what `/forge-cycle` Build phase needs when a mechanical metric exists. This release surfaces that.

Reframing matters because users who read METHODOLOGIES decide what to install. "External, not in our ecosystem" → likely skip. "Recommended companion, here's how it composes" → likely try.

## [1.14.0] - 2026-05-08

Brownfield extraction pack ported from upstream forgeplan repo. The 12-skill methodology that's been ready in `/docs/brownfield-extraction-package/` is now installable.

### Added
- `forgeplan-brownfield-pack` v1.0.0 → **1.1.0** — full content port from `/Users/explosovebit/Work/ForgePlan/docs/brownfield-extraction-package/`:
  - **12 extraction skills** in `skills/`, each with Claude Code frontmatter + the original methodology body:
    `ubiquitous-language` (C1), `use-case-miner` (C2), `intent-inferrer` (C3), `invariant-detector` (C4), `causal-linker` (C5), `hypothesis-triangulator` (C6), `interview-packager` (C7), `scenario-writer` (C8), `kg-curator` (C9), `canonical-reproducer` (C10), `reproducibility-validator` (C11), `rag-packager` (C12).
  - **2 orchestration playbooks** in `playbooks/`: `extract-business-logic.md` (full sequence), `phase-transitions.md` (quality gates between phases).
  - **3 integration recipes** in `integration/`: `autoresearch-hooks.md`, `forgeplan-mcp-additions.md`, `rag-export-format.md`.
  - **6 templates** in `templates/`: glossary, use-case, hypothesis, scenario, invariant, domain-model.
  - **6 artifact-kind definitions** in `artifact-kinds/`.
  - **5 examples** in `examples/` from the TripSales reference project.
  - **4 methodology docs** in pack root: `METHODOLOGY.md`, `ARCHITECTURE.md`, `SKILLS-INVENTORY.md`, `GLOSSARY.md`.

### Changed
- `plugins/forgeplan-brownfield-pack/.claude-plugin/plugin.json`: skills array now lists all 12 (was empty); description rewritten to enumerate what's shipped; version 1.0.0 → 1.1.0; keywords updated (`extraction`, `factum-intent`, `domain-modeling`).
- `plugins/forgeplan-brownfield-pack/README.md` and `-RU.md`: full rewrite to reflect actual contents — sections for each skill category, two-tier methodology summary, typical workflow chain, when-to-use / when-not-to-use, companion plugins. RU version written in plain Russian (less anglicism, terms like "разведка", "уверенно выведено", "ограниченный контекст").
- Marketplace catalog: brownfield-pack description updated; metadata.version 1.13.0 → **1.14.0**.

### Notes
The pack alpha-status from v1.0.0 is now lifted to **production-ready for content**, but **playbook orchestration** still depends on forgeplan CLI v0.25+ runtime features (EPIC-007 / PRD-065 in upstream). Skills can be invoked individually now; full automated pipeline awaits the upstream playbook engine.

The two-tier extraction methodology (Factum vs Intent) is the conceptual core. Every intent claim must carry a confidence tag (verified ✅ / strong-inferred 🟢 / inferred 🟡 / speculation 🟠 / unknown ⬜). This separation is enforced by skill `03-intent-inferrer` and validated downstream by `06-hypothesis-triangulator`.

## [1.13.0] - 2026-05-08

Closes the lifecycle front-end gap (`/shape` skill) and adds two strategic docs (`PLAYBOOK`, `METHODOLOGIES`).

### Added
- `fpl-skills` v1.2.0 → **1.3.0** (minor — new skill + plugin description rework):
  - **New skill `/shape <idea>`** — interview-from-scratch that turns a fuzzy idea into a draft PRD via 8-12 focused questions. Pairs with `/refine` (which polishes existing plans). Forgeplan-aware: writes the draft as a real PRD via `forgeplan new prd` if the CLI is available; falls back to plain markdown otherwise.
- `docs/PLAYBOOK.md` and `-RU.md` — use-case matrix mapping situations ("empty project + idea", "brownfield migration", "night-run with full methodology", "interview-driven feature shaping", multi-session team work) to setup commands and workflows. RU version written in plain Russian, not English-translated.
- `docs/METHODOLOGIES.md` and `-RU.md` — clarifies what's built into the forgeplan CLI (BMAD via `forgeplan validate`, OpenSpec as artifact DAG, ADI in `forgeplan reason`, DDR template for ADRs, R_eff scoring, Evidence Decay, Verification Gate, Pareto Front, Two-tier Factum/Intent extraction for brownfield) vs what's available as separate plugins (SPARC, FPF interactive, Laws of UX) vs what's external or not implemented (Autoresearch, DDD modelling engine, C4 modelling engine, RIPER, AI-SDLC). Includes a quick lookup table.

### Changed
- Root `README.md` and `README-RU.md`: documentation block now includes 5 entries (Developer Journey, Playbook, Usage Guide, Architecture, Methodologies) — added Playbook and Methodologies. Skill count stat updated to 18.
- `docs/USAGE-GUIDE.md` and `-RU.md`: Quick Reference adds `/shape` row right before `/refine` (pairs them as front-end + polishing). See-also section adds Playbook and Methodologies.
- Marketplace catalog metadata.version 1.12.0 → **1.13.0**.

### Notes
The `/shape` skill closes a real onboarding gap: previously, users with raw ideas had to either write a PRD draft themselves first (then call `/refine`) or commit to `/forge-cycle` automation immediately. Now the front-end interview is explicit and bounded (8-12 questions, capped to avoid drift into refinement territory).

The METHODOLOGIES doc is corrective — earlier guides implied BMAD, OpenSpec, ADI etc. were "missing from the marketplace" but they're built into the forgeplan CLI itself. This doc surfaces them properly.

## [1.12.0] - 2026-05-07

Closes a real architectural gap — until now, `fpl-skills` skills (`/sprint`, `/audit`, `/research`, `/refine`, `/rfc`, `/diagnose`, `/build`, `/do`, `/restore`, `/briefing`) didn't mention `forgeplan` at all. Documentation promised they "delegate artifact lifecycle to forgeplan" but the skill bodies didn't. After this release, every workflow skill is **forgeplan-aware**: it recommends the right CLI calls (route, new prd/evidence/note/adr, link, score, activate) at the right times and points the user at `/forge-cycle` for full orchestration.

### Added
- `fpl-skills` v1.1.1 → **1.2.0** (minor — feature: cross-skill forgeplan integration):
  - **10 workflow skills now include a "Forgeplan integration" section**: `/sprint`, `/audit`, `/research`, `/refine`, `/rfc`, `/diagnose`, `/build`, `/do`, `/restore`, `/briefing`. Each section is tailored to what the skill produces — `/sprint` recommends `forgeplan route → new prd → new evidence → activate`; `/audit` writes Evidence; `/research` proposes Note vs PRD vs ADR depending on output; `/refine` adds ADR for surfaced decisions; `/rfc` prefers `forgeplan new rfc/adr` over plain markdown; `/diagnose` writes Evidence on verified fix; `/build` activates PRD on completion; `/do` mirrors `/autorun`'s probe-and-delegate pattern; `/restore` and `/briefing` add `forgeplan health`/`blocked`/`stale` to the recall block.
  - Each section ends with a **"Want this orchestrated for you?"** callout pointing at `/forge-cycle` (in `forgeplan-workflow`) — the one-command alternative that does all the recommended CLI calls automatically.
- `/autorun` integration block clarified: explicit table of "what happens with/without forgeplan-workflow installed".

### Changed
- `docs/DEVELOPER-JOURNEY.md` and `-RU.md`: new section **"`/forge-cycle` — first time"** (50+ lines each) — short walkthrough showing the 8-step cycle, decision matrix `/forge-cycle` vs `/sprint` vs `/autorun` vs `/do`, setup checklist, and integration with `@forgeplan/web` for visual exploration. Closes the onboarding gap for users who want the orchestrated path rather than manual coordination.
- Marketplace catalog metadata.version 1.11.1 → **1.12.0**.

### Notes
**This is a documentation-and-design change, not a behaviour change for the CLI side**. Skills now *recommend* the right `forgeplan` calls inline; they don't *invoke* them. This keeps `fpl-skills` simple (executors) and `forgeplan-workflow` differentiated (orchestrator). Users who want automation install `forgeplan-workflow` and get `/forge-cycle`; users who prefer manual control install just `fpl-skills` and follow the inline recommendations.

The architectural decision: **don't dilute `fpl-skills` skills with `forgeplan-workflow`'s logic**. Two plugins with overlapping orchestration would create dual-pathways and divergence. Instead, every skill points to the orchestrator as the canonical "automate this" answer.

## [1.11.1] - 2026-05-07

Automated migration helper.

### Added
- `fpl-skills` v1.1.0 → **1.1.1** (patch — new utility skill):
  - **New skill: `migrate-from-dev-toolkit`** (`plugins/fpl-skills/skills/migrate-from-dev-toolkit/SKILL.md`) — automates the dev-toolkit → fpl-skills migration. Probes installed plugins + forgeplan CLI, scans CLAUDE.md and project docs for `/dev-toolkit:*` references, offers Mode A (side-by-side, zero-risk default) or Mode B (clean cut), runs file-level sed-replacements with `.bak.fpl-migrate` backups, tells the user which `/plugin install`/`uninstall` commands to type, verifies post-state.
- Marketplace catalog metadata.version 1.11.0 → **1.11.1**.

### Changed
- `docs/MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS.md` and `-RU.md`: added `[!TIP]` block at the top recommending the new skill as the preferred automated path; the manual guide remains canonical for users who want to understand each step.
- `docs/USAGE-GUIDE.md` and `-RU.md`: Quick Reference table now includes `/migrate-from-dev-toolkit` in the fpl-skills section.
- `plugins/fpl-skills/README.md` and `-RU.md`: skill table extended with `/migrate-from-dev-toolkit` row (16 → 17 skills).

### Notes
The skill never invokes `/plugin install` or `/plugin uninstall` itself — those are host-level operations. It orchestrates the file-level work (CLAUDE.md updates, smoke-test prompts) and tells the user which `/plugin` commands to run. This keeps the migration auditable and reversible at every step.

`/dev-toolkit:report` references are deliberately NOT auto-substituted — there's no `/report` command in fpl-skills (the underlying `forge-report` skill is invoked by name). The skill annotates these references with a migration note for human review.

## [1.11.0] - 2026-05-07

Full feature parity with the legacy `dev-toolkit`. Migration guide can now claim "everything is ported".

### Added
- `fpl-skills` v1.0.3 → **1.1.0** (minor — feature additions):
  - **Ported `forge-report` skill** from dev-toolkit. Card-based structured report templates (build/audit/decision/incident/migration), section anchors, required sections, anti-patterns. 23 markdown files in `skills/forge-report/sections/`.
  - **Ported `dev-advisor` agent** from dev-toolkit. Background advisor that suggests `/audit` after multi-file changes, flags missing tests on new public functions, warns on security-sensitive edits.
  - **Ported safety hook** (`PreToolUse:Bash`) — blocks `git push --force`, `git reset --hard`, `rm -rf /`, `DROP TABLE`.
  - **Ported test-reminder hook** (`PostToolUse:Write|Edit|MultiEdit`) — suggests tests when new public functions are added.
  - **Ported `forge-report` auto-trigger hooks** — `forge-report-session-start.sh` (resets counter) and `forge-report-counter.sh` (PostToolUse:.* counter that triggers the skill when criteria met).
- Marketplace catalog metadata.version 1.10.3 → **1.11.0**.

### Changed
- Root README.md and README-RU.md: added a prominent **📚 Documentation** block as a table with all 8 user-facing docs (Developer Journey · Usage Guide · Architecture · Migration · Tracker Integration · Forgeplan Web · Changelog · Contributing). Stats line updated to "16 skills".
- `plugins/dev-toolkit/README.md` and `-RU.md`: deprecation callout updated — now states all dev-toolkit components are ported as of fpl-skills v1.1.0. Restored the missing RU deprecation block (was lost in PR #36 squash merge).
- `docs/MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS.md` and `-RU.md`: "What stays the same" table updated — `forge-report`, `dev-advisor`, hooks all marked "✅ ported in v1.1.0". Removed the "/dev-toolkit:report stays" caveat.
- `docs/USAGE-GUIDE.md` and `-RU.md`: legacy `/report` row reframed — the underlying `forge-report` skill is now in fpl-skills.
- `plugins/fpl-skills/README.md` and `-RU.md`: added rows for `forge-report` skill, `dev-advisor` agent, and the hook bundle.

### Notes
The migration-from-dev-toolkit story is now clean: install `fpl-skills`, get everything dev-toolkit had plus 13 more skills. No "feature gap" reasons to keep dev-toolkit installed.

When both plugins are installed, hooks fire twice (e.g. safety hook from both plugins). The hook scripts are independent — no collision but doubled output. Migration guide flags this and recommends Mode A (side-by-side) → uninstall dev-toolkit once verified, or Mode B (clean cut) for users comfortable with one transition.

A `migrate-from-dev-toolkit` skill that automates the migration steps is planned for v1.1.1 (next PR).

## [1.10.3] - 2026-05-07

Operational docs overhaul — migration guide, tracker recipes, forgeplan-web walkthrough, plus a corrected `.forgeplan/` setup contract.

### Added
- `docs/MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS.md` and `-RU.md` — migration guide for users moving from `dev-toolkit` to `fpl-skills`. Covers the side-by-side mode (zero-risk default), clean-cut mode, slash command namespacing (`/dev-toolkit:audit` vs `/fpl-skills:audit`), `CLAUDE.md` reference updates, rollback plan, and explicit "what this migration does NOT change".
- `docs/TRACKER-INTEGRATION.md` and `-RU.md` — per-tracker recipes for Orchestra, GitHub Issues, Linear, Jira, and local `TODO.md`. Each section provides `docs/agents/issue-tracker.md` template, MCP/CLI commands, `/briefing` integration notes, and triage label conventions.
- `docs/FORGEPLAN-WEB.md` and `-RU.md` — guide to `@forgeplan/web` (the browser viewer at [github.com/ForgePlan/forgeplan-web](https://github.com/ForgePlan/forgeplan-web)). When to install, time-travel slider, graph viewer, integration with marketplace plugins, setup checklist (which pieces of `.gitignore` contract are mandatory for full functionality).

### Changed
- `plugins/fpl-skills/skills/bootstrap/resources/guides/FORGEPLAN-SETUP.md` — rewritten with the authoritative `.gitignore` contract: detailed effects-of-mistakes tables (config.yaml leak, notes/ ignore, session.yaml tracked, state/ ignore, memory/ ignore, literal API key in config.yaml), single-config-file model (`secrets.yaml` does not exist; only `config.yaml`), default fallback chain for `api_key_env`, agent-session anti-patterns (4 grouping mistakes), the two "memory" concepts disambiguation (forgeplan `memory/` vs Hindsight MCP).
- `fpl-skills` v1.0.2 → 1.0.3 (patch — documentation accuracy + new resource references in plugin tree).

### Notes
The setup contract update reflects authoritative info: `memory/` is a first-class Forgeplan artifact kind (categories: fact / convention / constraint / observation / procedure) and **must be tracked**, not gitignored. There is no separate `secrets.yaml` — `config.yaml` uses `api_key_env: VAR_NAME` and the actual key lives in process env (12-factor pattern).

## [Unreleased]

### Added
- `docs/DEVELOPER-JOURNEY.md` and `DEVELOPER-JOURNEY-RU.md` — narrative onboarding ("From Zero to Shipping") with 4 persona Day 0 walkthroughs (Solo / Frontend / Architect / Team with Orchestra), worked example "add user authentication" threading through commands, and a Mermaid diagram of ecosystem composition.

### Changed
- `docs/USAGE-GUIDE.md` and `USAGE-GUIDE-RU.md` rewritten as a reference manual (vs the old "first guide" framing). New structure: Installation → Recommended stacks (by persona) → Quick reference (15 commands) → Daily workflow → Agent activation rules → Hook behavior → Plugin reference → Troubleshooting. fpl-skills positioned as flagship; /fpl-init featured throughout; dev-toolkit demoted to legacy.
- `docs/ARCHITECTURE.md` and `ARCHITECTURE-RU.md` Plugin Map updated: fpl-skills added as the "glue layer" flagship; dev-toolkit reframed as legacy (soft-deprecated). Recommended Stacks rewritten persona-first.

## [1.10.2] - 2026-05-07

### Added
- New plugin resource: `plugins/fpl-skills/skills/bootstrap/resources/guides/FORGEPLAN-SETUP.md` — canonical `.forgeplan/` setup contract (gitignore, secrets layout via 12-factor `api_key_env`, env var overrides, anti-patterns, pre-commit verification).
- `plugins/fpl-skills/README-RU.md` — Russian mirror of the plugin README, aligned with marketplace bilingual convention.

### Changed
- `fpl-skills` v1.0.1 → 1.0.2: corrected `.forgeplan/` storage layout in `CLAUDE.md.template` (config.yaml is tracked but uses `api_key_env`; canonical .gitignore includes logs/, .lock, session.yaml, trash/, discovery/, .env; memory/ and state/*.yaml clarified as tracked artifact dirs).
- `plugins/fpl-skills/README.md` (67 → 139 lines) — aligned with canonical marketplace plugin README structure (tagline → Quick Start → Usage Examples → What's Included → Lifecycle integration → Companion plugins → Resource guides → Credits → License).
- Root `README.md` and `README-RU.md`: stats updated to 12 plugins / 15 commands / 5 KBs; "Where to Start?" matrix recommends fpl-skills as the flagship for forgeplan users; dev-toolkit moved down with `[!CAUTION]` deprecation callout; fpl-skills entry added FIRST in Available Plugins.

### Notes
This release addresses real-world feedback from smoke-testing `/fpl-init` on a fresh project. The earlier v1.0.1 template was inaccurate about secrets layout (claimed config.yaml was untracked); v1.0.2 corrects this and ships the full setup contract as a reference doc.

## [1.10.1] - 2026-05-07

### Added
- `plugins/fpl-skills/skills/fpl-init/SKILL.md` step 7 mandates literal template rendering (Read the file, abort-if-missing, no improvising, no reordering of sections).
- `plugins/fpl-skills/skills/bootstrap/resources/templates/CLAUDE.md.template` enriched 170 → 447 lines following the U-curve attention layout from `CLAUDE-MD-GUIDE.ru.md`.

### Changed
- `fpl-skills` v1.0.0 → 1.0.1: fix for `/fpl-init` agent that was improvising thin (~60-line) CLAUDE.md instead of rendering the full template. New sections added: Routing depth table, Artifact ID rules (slug/predicted/assigned), EvidencePack structured fields, Lifecycle commands, Standard flow example, Multi-agent dispatch/claim/release, Validator section aliases, Permission zones (🟢/🟡/🔴), Agent teams listing the 5 packs, Unified workflow (Forgeplan × Tracker × Memory).

### Notes
The verbosity of the template is load-bearing — primacy/reference/recency zones need population for U-curve attention. Earlier "thin" template silently stripped guard rails.

## [1.10.0] - 2026-05-07

### Added
- New plugin: `fpl-skills` v1.0.0 — flagship workflow plugin bundling 15 engineering skills (research, refine, sprint, audit, diagnose, autorun + bootstrap, /fpl-init, restore, briefing, build, do, rfc, setup, team) on top of forgeplan's artifact lifecycle.
- `/fpl-init` skill — one-command project bootstrap that probes forgeplan CLI, runs forgeplan init, merges .mcp.json and .claude/settings.json, then chains /bootstrap (universal CLAUDE.md template with stack detection) and /setup (docs/agents wizard).
- `plugins/fpl-skills/GETTING-STARTED.md` — human-readable bootstrap walkthrough.
- SessionStart hook in fpl-skills surfacing context-aware next-step hints (e.g. "Run /fpl-init" for fresh repos).

### Changed
- `dev-toolkit` v1.6.1 → 1.6.2: marked `deprecated: true`, `supersededBy: fpl-skills`. README opens with `[!CAUTION]` deprecation callout pointing to fpl-skills. Soft-sunset; existing installs continue to work. Hard removal deferred to catalog v2.0 (ADR-003 in `.forgeplan/adrs/`).
- Marketplace catalog metadata updated to mirror dev-toolkit deprecation flags on the catalog entry.

### Notes
First major catalog reshape since v1.6.0 (Agent Army). fpl-skills enters as the canonical entry point for forgeplan users. dev-toolkit kept in catalog for backward compatibility — no forced migration.

## [1.8.0] - 2026-04-26

### Added
- New plugin: `forgeplan-brownfield-pack` v1.0.0 — orchestrator pack for brownfield migrations. Composes existing marketplace plugins (`c4-architecture`, `autoresearch`, `ddd-expert`, `feature-dev`) with forgeplan's ingest engine via mapping YAMLs and playbook recipes (per ADR-009).

### Notes
Implements the orchestrator model: forgeplan does not re-implement extraction. Mapping layer (c4-to-forge) validated at CL3 on Forgeplan repo (2026-04-20).

## [1.7.0] - 2026-04-28

Aligned `forgeplan-workflow` with Forgeplan v0.25.0 (PRD-071 unified hint contract). All plugins bumped to v1.5.0, marketplace catalog to v1.7.0.

### Added

- `forgeplan-workflow`: new skill section `06-output-hints/agent-protocol.md` — full agent reading protocol for the 5-rule hint contract (Next/Or/Wait/Done/Fix markers)
- `forgeplan-workflow`: new prelude step "Reading Forgeplan Output" in `/forge-cycle` command — instructs the agent to read contract markers after every command
- `forgeplan-workflow`: new behavior #5 "Hint Contract Awareness" in `forge-advisor` agent — gently reminds when user/agent ignores `Next:`/`Fix:` markers (existing SPARC behavior renumbered to #6)

### Changed

- `forgeplan-workflow`: bumped to v1.5.0
- Marketplace catalog: bumped to v1.7.0
- `forgeplan-methodology` SKILL: Section router updated with new "hint protocol" topic; new top-level section "Hint Protocol" added
- README.md + README-RU.md: feature mention of v1.5.0 hint contract awareness

### Notes

Without v1.5.0, users installing `forgeplan-workflow` get an agent that does NOT read the new hint markers — wastes Forgeplan v0.25.0's contract work. v1.5.0 closes the distribution gap.

Compatibility:
- Requires Forgeplan binary >= v0.25.0 for full benefit (older versions still work but agent will not see contract markers)
- Backward compat: existing `/forge-cycle`, `/forge-audit`, advisor behaviors unchanged

## [1.6.0] - 2026-04-04

### Added
- Agent Army: 55 agents across 5 packs (agents-core, agents-domain, agents-pro, agents-github, agents-sparc)
- SPARC development methodology integration with /sprint Deep tasks
- ARCHITECTURE.md and ARCHITECTURE-RU.md documentation (4 Systems, 4 Layers)
- Bilingual architecture docs with cross-links

### Fixed
- Duplicate sections in USAGE-GUIDE.md (Advisor Agents, Agent Packs, How Agents Work appeared twice)
- README.md Quick Start updated with step-by-step flow
- Added "Where to Start?" role-based guide to README.md
- Architecture link added to README header stats

## [1.4.0] - 2026-04-04

### Added
- plugin.json v2 schema support
- Collision detection for overlapping plugin commands

### Changed
- Marketplace catalog updated with v2 schema fields

## [1.3.1] - 2026-04-04

### Changed
- USAGE-GUIDE.md expanded with Advisor Agents, Agent Packs, How Agents Work, SPARC Methodology sections
- USAGE-GUIDE-RU.md expanded with matching Russian translations

### Fixed
- Small formatting fixes in usage guides

## [1.3.0] - 2026-04-04

### Added
- CHANGELOG.md for tracking marketplace changes
- hooks.json schema documentation in CONTRIBUTING.md
- Mandatory PR workflow rules in CLAUDE.md
- Version bumping policy in CLAUDE.md

### Changed
- CONTRIBUTING.md: added hooks.json schema reference and examples

## [1.2.0] - 2026-04-04

### Fixed
- Python injection vulnerability in validate-all-plugins.sh and CI workflow (use sys.argv)
- Safety hooks fail-open when jq absent (added python3 fallback, fail-closed)
- Incomplete rm -rf patterns in safety hooks (broadened regex)
- set -euo pipefail crash in forge-safety-hook.sh (removed -e)
- WARN on missing required fields changed to FAIL with error counting
- Unbound variable $1 in validate script
- Install commands in 6 README files (3 plugins x EN+RU)
- GitHub org URL casing in forgeplan-workflow READMEs

### Changed
- Pinned GitHub Actions to SHA (actions/checkout@11bd719...)
- Added version field assertion in CI
- Orchestra unified-workflow sections moved to sections/ subdirectory
- pre-code-check.sh: matcher narrowed to Write-only, added 5-minute cache
- FPF update-fpf.sh: added submodule SHA integrity verification
- All plugins bumped to v1.2.0, marketplace catalog to v1.3.0
- laws-of-ux plugin.json: added Svelte to description

## [1.1.2] - 2026-04-03

### Changed
- forgeplan-orchestra bumped to v1.1.2 (milestone approach + sync)

## [1.1.1] - 2026-04-03

### Fixed
- Hook scripts: sanitize inputs, scope DROP rule, add explicit exit 0
- All prompt hooks replaced with command hooks (silent when not matching)

### Changed
- All plugins bumped to v1.1.0-1.1.1

## [1.0.0] - 2026-04-03

### Added
- Initial marketplace release with 5 plugins
- laws-of-ux: 30 UX laws, 9 code patterns, 2 commands, 1 agent, 1 hook
- dev-toolkit: 3 commands (audit, sprint, recall), 1 agent, 2 hooks
- forgeplan-workflow: 2 commands (forge-cycle, forge-audit), 1 agent, 2 hooks
- fpf: 4 commands, 1 agent, 224 FPF spec sections + 4 applied patterns
- forgeplan-orchestra: 2 commands (sync, session), 1 agent, 1 hook
- Validation script and CI workflow
- CONTRIBUTING.md with plugin submission guidelines
- Usage Guide (EN + RU)
