[English](AI-SDLC-MAPPING.md) | [Русский](AI-SDLC-MAPPING-RU.md)

# AI-SDLC соответствие — типичные фазы ↔ команды ForgePlan

Справочная таблица для тех кто пришёл из терминологии AI-SDLC (AI Software Development Lifecycle). AI-SDLC — не одна каноничная методология; разные источники по-разному организуют фазы. Этот документ сопоставляет **наиболее распространённый** набор фаз с командами нашего маркетплейса — чтобы знать что вызывать на каждой фазе.

> **Суть**: ForgePlan и маркетплейс fpl-skills покрывают полный цикл AI-SDLC. Имена фаз разные; работа та же самая. Используй эту таблицу когда нужна именно AI-SDLC терминология (требования команды, контракты, комплаенс).

---

## Соответствие по фазам

| Фаза AI-SDLC | Что происходит | Команды ForgePlan | Артефакты forgeplan |
|---|---|---|---|
| **Concept / Idea** | Выявление потребности, грубые требования | [`/shape <idea>`](../plugins/fpl-skills/skills/shape/SKILL.md) | Черновик PRD |
| **Research / Discovery** | Существующие практики, альтернативы, разбор пробелов | [`/research <topic>`](../plugins/fpl-skills/skills/research/SKILL.md) | `research/reports/<topic>/REPORT.md`, опционально Note |
| **Design / Architecture** | Доменное моделирование, архитектура, решения | [`/refine <plan>`](../plugins/fpl-skills/skills/refine/SKILL.md), [`/ddd-decompose`](../plugins/fpl-skills/skills/ddd-decompose/SKILL.md), [`structurizr-c4`](../plugins/structurizr-c4/skills/structurizr-c4/SKILL.md), [`/fpf-decompose`](../plugins/fpf/) | PRD, RFC, ADR, Spec; нативная C4-модель/layout, evidence и static export; DDD context map |
| **Specification** | Формальные API-контракты, схемы, спецификации поведения | [`/rfc create`](../plugins/fpl-skills/skills/rfc/SKILL.md), `forgeplan new spec` | RFC, Spec |
| **Build / Implementation** | Код, тесты, рабочее ПО | [`/sprint`](../plugins/fpl-skills/skills/sprint/SKILL.md), [`/forge-cycle`](../plugins/forgeplan-workflow/), [`/autorun`](../plugins/fpl-skills/skills/autorun/SKILL.md), [`/do`](../plugins/fpl-skills/skills/do/SKILL.md), [`/build`](../plugins/fpl-skills/skills/build/SKILL.md) | Код + тесты; Evidence по завершении |
| **Test / Verification** | Мульти-экспертный обзор, отладка, контроль качества | [`/audit`](../plugins/fpl-skills/skills/audit/SKILL.md), [`/diagnose <bug>`](../plugins/fpl-skills/skills/diagnose/SKILL.md), [autoresearch](AUTORESEARCH-INTEGRATION-RU.md) | Evidence (verdict + congruence_level + evidence_type) |
| **Release / Deploy** | Активация артефакта, подготовка коммита, выпуск | `forgeplan activate <id>`, `gh pr create` | Активированный PRD, conventional commit с `Refs:` |
| **Operate / Monitor** | Здоровье продакшена, слепые пятна, устаревшие решения | [`/restore`](../plugins/fpl-skills/skills/restore/SKILL.md), [`/briefing`](../plugins/fpl-skills/skills/briefing/SKILL.md), `forgeplan health`, `forgeplan stale` | Дневные сигналы, оповещения о слепых пятнах, триггеры по `valid_until` |
| **Maintain / Evolve** | Обновление существующих решений, замена артефактов | `forgeplan supersede <id> --by <new>`, `forgeplan deprecate <id>`, [`/refine`](../plugins/fpl-skills/skills/refine/SKILL.md) над существующим PRD/RFC | Переходы lifecycle, refresh-заметки |

C4 следует [единому нативному контракту поставки](../plugins/structurizr-c4/skills/structurizr-c4/references/forgeplan.md): ограниченный architecture-файлами producer пишет модель/отчёт, Profile A добавляет фактическую ссылку в ADR/RFC, а независимые Profile B reviewers проверяют текущий snapshot. Claude Code использует `/structurizr-c4:c4-build`; другие runtime вызывают установленный переносимый скилл через своего worker ([setup](CROSS-CLI.md#primary-c4-in-each-runtime)). Mermaid не является fallback для C4; не-C4 context maps не меняются.

---

## Карта покрытия

| Фаза AI-SDLC | Покрытие |
|---|---|
| Concept / Idea | ✅ `/shape` (интервью с нуля) |
| Research / Discovery | ✅ `/research` (5 параллельных агентов) |
| Design / Architecture | ✅ `/refine` + `/ddd-decompose` + `structurizr-c4` + `/fpf-decompose` (интерактивное проектирование и нативное C4-моделирование) |
| Specification | ✅ `/rfc create` + `forgeplan new spec` |
| Build / Implementation | ✅ `/sprint` (интерактивно), `/forge-cycle` (с оркестрацией), `/autorun` (без участия), `/do` (с контрольными точками), `/build` (из готового плана) |
| Test / Verification | ✅ `/audit` (4-6 ревьюеров), `/diagnose` (6-фазная отладка), [autoresearch](AUTORESEARCH-INTEGRATION-RU.md) (цикл под мерой) |
| Release / Deploy | ✅ `forgeplan activate` (lifecycle артефактов); 🟡 `gh pr create` (мы не катим в прод — это CI/CD) |
| Operate / Monitor | ✅ `/restore`, `/briefing`, `forgeplan health` со стороны forgeplan; 🟡 продакшен-наблюдаемость вне нашей зоны |
| Maintain / Evolve | ✅ Lifecycle-команды (`supersede`, `deprecate`, `renew`); уточнение существующих артефактов |

---

## Сквозной пример по фазам AI-SDLC

Рабочий пример для «**добавить magic-link аутентификацию в нашу SaaS**»:

```
Фаза 1 — Concept
  /shape "magic-link auth для нашей SaaS"
  → черновик PRD-NNN (проблема, целевые пользователи, объём MVP, риски)

Фаза 2 — Research
  /research "паттерны magic-link auth React + Express"
  → research/reports/auth/REPORT.md (исследование 5 агентов)

Фаза 3 — Design
  /refine PRD-NNN
  → доработанный PRD; ADR на «почему magic-link, а не OAuth»
  /ddd-decompose
  → ограниченные контексты: Identity, Session, Notification
  /structurizr-c4:c4-build
  → нативная L1 Context + L2 Containers модель, сохранённый layout, evidence, проверенный static export

  → после ревью, проверок и явного согласия основная сессия активирует PRD-NNN и проверяет статус

Фаза 4 — Specification
  /sparc "добавить вход по magic-link в действующий SaaS по активному PRD-NNN"
  → S: описать формат токена и эндпоинты; независимое ревью → активная SPEC
  → P: описать алгоритм; A: создать RFC
  → независимый рецензент проверяет RFC и учёт алгоритма → активный RFC
  → при каждом переходе основная сессия ждёт обязательных проверок и отдельного
    явного согласия на активацию черновика, затем проверяет активный статус

Фаза 5 — Build
  → R: при согласованном запуске и активном RFC диспетчер назначает coder и затем
    refinement в одном рабочем дереве либо выбирает /tdd вместо них

Фаза 6 — Test
  → R независимо проверяют tester и затем code-reviewer; evidence-recorder фиксирует результат C
  /audit
  → 4 ревьюера; 2 HIGH findings → разрешены
  → forgeplan new evidence с verdict: supports, congruence_level: 3

Фаза 7 — Release
  forgeplan score PRD-NNN  → R_eff = 0.85
  gh pr create --base main

Фаза 8 — Operate
  Ежедневно: /briefing (есть слепые пятна?) + /restore (состояние ветки)

Фаза 9 — Maintain
  Через 6 месяцев когда истекает valid_until у ADR:
  forgeplan renew ADR-NNN --reason "<переоценка>" --until <дата>
  ИЛИ
  forgeplan supersede ADR-NNN --by ADR-MMM (принят новый подход)
```

Весь цикл использует **один общий граф артефактов**. Выход каждой фазы попадает в граф; ничего не выбрасывается.

---

## Как пометить запуск как «AI-SDLC compliant»

Если команда или комплаенс-фреймворк требуют явной маркировки фаз AI-SDLC:

1. Используй `/forge-cycle` (или `/autorun`) для исполнения — он производит артефакты forgeplan на каждой фазе
2. В коммитах и заголовках PR ставь префикс с фазой AI-SDLC: `[Phase 5: Build] feat(auth): add magic-link flow`
3. Добавляй frontmatter поле `ai_sdlc_phase: build` в PRD/RFC если конвенции команды этого требуют (forgeplan принимает пользовательские поля frontmatter без отказа в validation)
4. В Evidence ставь `evidence_type` соответственно: `code_review` для фазы 6, `measurement` для autoresearch-циклов, `manual_verification` для человеческой приёмки

Граф артефактов остаётся каноническим (в нативной терминологии forgeplan); метки AI-SDLC — overlay.

---

## Что мы не покрываем

- **Развёртывание в продакшен на конкретные платформы** (AWS, GCP, Kubernetes) — это слой CI/CD, вне маркетплейса
- **Живые observability-дашборды** (Grafana, Datadog, Sentry) — мы подсвечиваем слепые пятна со стороны forgeplan; здоровье продакшена — для твоего APM
- **Комплаенс-аудиты** (SOC2, ISO 27001) — мы производим прослеживаемые артефакты которые **поддерживают** комплаенс-аудиты, но не выполняют их

Это типично что AI-SDLC-фреймворк добавляет поверх dev-работы; маркетплейс покрывает dev-сторону.

---

## См. также

- [DEVELOPER-JOURNEY-RU.md](DEVELOPER-JOURNEY-RU.md) — повествовательное знакомство (4 персоны, включая «Архитектор / тех-лид» которая близка к AI-SDLC ролям)
- [PLAYBOOK-RU.md](PLAYBOOK-RU.md) — карта сценариев; AI-SDLC сценарии ложатся на «полная автоматика» и «ночной прогон»
- [METHODOLOGIES-RU.md](METHODOLOGIES-RU.md) — что встроено в forgeplan и что внешнее (AI-SDLC — это **vocabulary overlay**, не отдельный движок)
- [UPSTREAM-METHODOLOGIES-RU.md](UPSTREAM-METHODOLOGIES-RU.md) — указатели на upstream-методологии которые интегрирует forgeplan (BMAD, OpenSpec, FPF, Quint-code)
