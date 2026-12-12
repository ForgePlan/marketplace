[English](ARCHITECTURE.md) | [Русский](ARCHITECTURE-RU.md)

# Архитектура ForgePlan: 4 системы, 4 уровня

## Обзор

Экосистема ForgePlan состоит из 4 взаимодополняющих систем, каждая из которых работает на своём уровне:

```
Orchestra    — ГДЕ задача?         (tracking, sync, inbox)
Forgeplan    — ЧТО делать?         (PRD, evidence, lifecycle)
FPF          — КАК думать?         (decompose, evaluate, reason)
SPARC        — КАК кодить?         (spec -> pseudo -> arch -> refine -> complete)
```

Никаких пересечений. Каждая система делает одно дело хорошо.

---

## Уровень 1: Orchestra (Отслеживание задач)

**Назначение**: Отслеживать ГДЕ задачи находятся в pipeline.

| Поле | Значения |
|------|----------|
| Status | Backlog -> To Do -> Doing -> Review -> Done |
| Phase | Shape -> Validate -> Code -> Evidence -> Done |

**Инструменты**: `/sync`, `/session`, Orchestra MCP server

---

## Уровень 2: Forgeplan (Жизненный цикл проекта)

**Назначение**: Определить ЧТО строить и отслеживать прогресс через методологию.

**Цикл**: Route -> Shape -> Build -> Audit -> Evidence -> Activate

| Этап | Что происходит | Артефакт |
|------|---------------|----------|
| Route | Определить глубину задачи (Tactical/Standard/Deep) | - |
| Shape | Описать что строим | PRD |
| Build | Реализовать код | Code |
| Audit | Проверить качество | Findings |
| Evidence | Задокументировать что построено/проверено | Evidence |
| Activate | Отметить PRD как завершённый | - |

**Инструменты**: `forgeplan health`, `forgeplan route`, `forgeplan new prd`, `/forge-cycle`, `/forge-audit`

---

## Уровень 3: FPF (Структурированное мышление)

**Назначение**: КАК думать над сложными проблемами.

| Режим | Когда использовать | Результат |
|-------|--------------------|-----------|
| `/fpf decompose` | Разбить систему на ограниченные части | Context table + Mermaid diagram |
| `/fpf evaluate` | Сравнить альтернативы с доказательствами | F-G-R scores + decision matrix |
| `/fpf reason` | Отладить или проанализировать проблему | 3+ гипотезы -> проверка -> заключение |
| `/fpf lookup` | Найти концепцию FPF | Определение + примеры |

**База знаний**: 224 секции спецификации FPF + 4 applied patterns

---

## Уровень 4: SPARC (Структурированное кодирование)

**Назначение**: КАК кодить фичу через 5 последовательных фаз.

### Фазы SPARC

```
S — Specification    -> Что строить? Требования, ограничения, критерии приёмки
P — Pseudocode       -> Как строить? Алгоритмы, структуры данных, сложность
A — Architecture     -> Где строить? Дизайн системы, компоненты, Mermaid диаграммы
R — Refinement       -> Как улучшить? TDD red-green-refactor, оптимизация
C — Completion       -> Свидетельство проверок и покрытия критериев приёмки
```

### Независимые гейты фаз

SPARC идёт по порядку и имеет три независимых гейта: Specification, Architecture и Refinement. Независимый ревьюер проверяет S; независимый ревьюер Architecture проверяет RFC и подтверждает поглощение псевдокода (отдельного гейта Pseudocode нет). После работы кодера над Refinement фазу R независимо проверяют `tester`, затем `code-reviewer`. На Completion `evidence-recorder` записывает свидетельство; отдельного гейта C нет. В режиме MICRO Pseudocode пропускается. По умолчанию диспетчеризацию выполняет основная сессия; координатор передаёт handoff между фазами. Вложенная диспетчеризация допустима только при явном разрешении, ограниченном скоупе и подтверждённой поддержке хоста.

### Агенты

Плагин `agents-sparc` предоставляет 5 агентов:
- `sparc-orchestrator` — координирует все фазы, обеспечивает quality gates
- `specification` — специалист по анализу требований
- `pseudocode` — специалист по проектированию алгоритмов
- `architecture` — специалист по дизайну систем
- `refinement` — специалист по TDD и оптимизации кода

---

## Как они работают вместе

### SPARC vs Forgeplan

Нет конфликтов. Разные уровни:

| | Forgeplan | SPARC |
|--|----------|-------|
| Уровень | Управление проектом (ЧТО) | Разработка кода (КАК) |
| Цикл | Route->Shape->Build->Audit->Evidence | Spec->Pseudo->Arch->Refine->Complete |
| Артефакты | PRD, RFC, ADR, Evidence | Code, tests, diagrams |
| Скоуп | Весь жизненный цикл проекта | Один спринт/фича |

### Поток интеграции

```
Forgeplan:  Route -> Shape (PRD) -> BUILD <- SPARC живёт здесь -> Audit -> Evidence
                                      |
SPARC:                    Spec -> Pseudo -> Arch -> Refine -> Complete
                                      |
Agents:              specification  pseudocode  architecture  refinement
                       agent         agent        agent        agent
```

### Конкретный пример

```
1. Выберите одну фичу в существующей активной системе; задайте её границы.
2. Запустите /sparc. Основная сессия запускает каждую фазу и проверку.
   Координатор возвращает ей следующее задание. Сам он запускает только
   явно порученные этапы при подтверждённой поддержке вложенных запусков.
3. S: независимое ревью требований. После активации спецификации
   P описывает алгоритм (кроме MICRO), затем A создаёт RFC.
4. Независимый рецензент проверяет RFC и учёт алгоритма, если P выполнялась.
   После обязательных проверок и отдельного явного согласия только основная
   сессия активирует каждый черновик и проверяет его статус перед переходом.
5. R: с активным RFC диспетчер запускает coder и затем refinement в одном
   рабочем дереве либо выбирает /tdd вместо этой пары. Независимые проверки:
   tester, затем code-reviewer. C: evidence-recorder записывает результаты.
   /sprint не запускает SPARC автоматически.
```

### SPARC + Orchestra

Orchestra отслеживает задачи. SPARC — это КАК задача выполняется:

```
Orchestra: Task "OAuth" Status=Doing, Phase=Code
                |
Forgeplan: PRD-010 active, Build phase
                |
SPARC:     Specification -> Pseudocode -> Architecture -> Refinement
                |
Orchestra: Task "OAuth" Status=Review, Phase=Evidence
```

---

## Карта плагинов

| Система | Плагин(ы) | Заметки |
|---------|----------|---------|
| **Связующий слой** | **fpl-skills** | **Флагман**: 44 скилла, композящих Forgeplan + FPF + SPARC + (опционально) UX. Включает `/fpl-init` для one-shot развёртки проекта. Заменяет dev-toolkit для пользователей forgeplan. |
| Orchestra | forgeplan-orchestra | `/sync` и `/session` для multi-session координации. |
| Forgeplan | forgeplan-workflow | `/forge-cycle` и `/forge-audit` — узкий forgeplan-only loop (альтернатива broader bundle fpl-skills). |
| FPF | fpf | Структурное мышление: decompose / evaluate / reason / lookup. Пара к `/refine` и `/diagnose` из fpl-skills. |
| SPARC | agents-sparc | Явный `/sparc` для одной фичи в существующей активной системе; три независимых гейта S/A/R, диспетчеризация основной сессией по умолчанию. |
| TDD | agents-tdd | Pack методологии enforced-TDD: tdd-orchestrator + RED/GREEN агенты + fail-closed PreToolUse gate. |
| BMAD | agents-bmad | Pack greenfield-методологии BMAD: bmad-orchestrator проводит по аркам персон (Analyst → PM → Architect → SM → Dev → QA) + no-code-before-plan gate. |
| CANVAS | agents-canvas | Pack методологии design-system→код (инстанс #5): canvas-coordinator (Profile B-orchestrator) мастер + tokens-before-code hook-gate + ролевые агенты. v1.0.0 stack-AGNOSTIC — генерирует нативно в ЕДИНСТВЕННОМ фреймворке, который объявляет проект, через Step-0 stack detect (Lit/Web-Components + Spread-обёртки = опциональный out-of-default multi-framework путь, ADR-016). Роутинг = smith Row 14. |
| UX | laws-of-ux | `ux-reviewer` агент + `/ux-review` + auto-hint hook при правке frontend-файлов. |
| Агенты | agents-core / agents-domain / agents-pro / agents-github | Специализированные сабагенты, которые `/audit`, `/sprint` и др. композят при необходимости. |
| Универсальный тулкит (legacy) | dev-toolkit | Soft-deprecated, superseded by fpl-skills. Используй только если CLI forgeplan недоступен. |
| Brownfield ингест | forgeplan-brownfield-pack | 5 карт соответствия (c4, ddd, madr, obsidian, autoresearch) + 12 скиллов извлечения + 2 playbooks для миграции legacy-кода и доков в forgeplan-граф. |
| Память | fpl-hsmem | Cross-session память Hindsight: 13 MCP-инструментов + 3 auto-hook'а (recall / retain / force-retain) + 5 вспомогательных скиллов. Bank на проект. |
| Reference (cookbook) | fp-cookbook | Практические рецепты forgeplan CLI — getting-started, troubleshooting, reference. |
| Reference (написание скиллов) | agentic-rag | Скилл-методология написания скиллов в формате agentic-RAG (роутер + секции + контент-файлы). |
| Reference (Claude Code) | cc-best | Opinionated agentic-RAG гайд по CLAUDE.md, плагинам, агентам, hooks, MCP и анти-паттернам. |

Команда установки: `/plugin install <plugin-name>@ForgePlan-marketplace`.

---

## Рекомендуемые стеки

| Роль | Плагины |
|------|---------|
| 🟢 Forgeplan user / соло-dev | `fpl-skills` |
| 🎨 Frontend | `fpl-skills` + `laws-of-ux` + `agents-domain` |
| 🏛 Архитектор / тех-лид | `fpl-skills` + `fpf` + `agents-sparc` + `agents-pro` |
| 👥 Multi-session / команда | `fpl-skills` + `forgeplan-orchestra` |
| 🏚 Brownfield миграция | `fpl-skills` + `forgeplan-brownfield-pack` |
| 🔧 Любой разработчик (без forgeplan) | `dev-toolkit` + `agents-core` (legacy) |
| Полный стек (все системы) | все 23 плагина |

Per-persona Day 0 walkthroughs — см. [DEVELOPER-JOURNEY-RU.md](DEVELOPER-JOURNEY-RU.md).
