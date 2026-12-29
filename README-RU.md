[English](README.md) | [Русский](README-RU.md)

<p align="center">
  <img src="assets/cover-slim.png" alt="ForgePlan — From Raw Idea To Proven Decision" width="100%" />
</p>

# ForgePlan Marketplace

Официальный маркетплейс плагинов ForgePlan для Claude Code и OMP: UX, воркфлоу, инженерные и developer-инструменты.

**24 плагина** | **45 marketplace-aware агентов (98 всего)** | **80+ скиллов** | **9+ баз знаний**

## Получите безопасный первый результат

Выберите безопасный пример для своего клиента. Оба читают справочные материалы плагинов, не запускают аудит и не записывают артефакты.

**Claude Code** — выполните команды в Claude Code; `/laws-of-ux:ux-law` поставляется плагином `laws-of-ux`:

```text
/plugin marketplace add ForgePlan/marketplace
/plugin install laws-of-ux@ForgePlan-marketplace
```

При запросе выберите **User**, чтобы плагин был доступен во всех проектах, или **Project**, чтобы поделиться установкой в этом репозитории. Если команда сразу недоступна, перезагрузите плагины или откройте новую сессию Claude Code перед её запуском:

```text
/laws-of-ux:ux-law fitts
```

**OMP** — используйте переносимый скилл `structurizr-c4`. Команды установки выполните в терминале:

```bash
omp plugin marketplace add ForgePlan/marketplace
omp plugin install --scope project structurizr-c4@forgeplan-marketplace
```

Откройте новую сессию OMP, вызовите скилл и попросите объяснение без изменения файлов:

```text
/skill:structurizr-c4
Объясни уровни C4, не записывая и не изменяя файлы.
```

Команды `/plugin` принадлежат Claude Code, `omp plugin` — CLI OMP. `/laws-of-ux:ux-law` поставляется плагином `laws-of-ux`; OMP открывает переносимый скилл `structurizr-c4` командой `/skill:structurizr-c4`.


## 📚 Документация

| Гайд | Когда читать |
|---|---|
| 👋 [Онбординг](docs/ONBOARDING-RU.md) | **Читай первым** — карманный гайд, дружелюбный тон, от нуля до автономного диспатча агентов за 30-60 минут. Настройка Hindsight + справочник команд + матрица «когда ты нужен» |
| 🚧 [Brownfield-гайд](docs/BROWNFIELD-GUIDE-RU.md) | Спутник онбординга — для существующих кодбейзов, Discover Agent, Strangler Fig + DDD + ACL с конкретными примерами |
| 🚀 [Developer Journey](docs/DEVELOPER-JOURNEY-RU.md) | Расширенный 30-минутный walkthrough от нуля до первой зашипованной функциональности, с 4 ролевыми walkthrough |
| 🧭 [Smith — мастер-оркестратор](docs/SMITH-RU.md) | Карта маршрутизации: 14 контекстов × 33 методологий. Когда и как звать `/smith` — BMAD-мастер, который сам подбирает воркфлоу под задачу |
| 🏭 [Гайд: AI-PDLC и AI-SDLC](docs/GUIDE-AI-SDLC-PDLC-RU.md) | Настольная книга по обеим петлям: стадии, семь профилей ролей, четыре слоя гейтов, разделение контекстов (генератор ≠ верификатор), маршрутизация методологий **и ярусы моделей** — какую задачу какой модели отдавать |
| 📋 [Памятка по сценариям](docs/PLAYBOOK-RU.md) | Какую команду запустить под какую задачу (пустой проект, brownfield, ночной прогон, …) |
| 📖 [Руководство](docs/USAGE-GUIDE-RU.md) | Справочник: 18 команд, хуки, правила активации агентов, разбор частых проблем |
| 🏛 [Архитектура](docs/ARCHITECTURE-RU.md) | Четырёхслойная ментальная модель — Orchestra (где) · Forgeplan (что) · FPF (как думать) · SPARC (как кодить) |
| 🔬 [Методологии](docs/METHODOLOGIES-RU.md) | Что встроено в forgeplan (BMAD, OpenSpec, ADI, F-G-R, DDR, Verification Gate) и что внешнее |
| 🔁 [Autoresearch — интеграция](docs/AUTORESEARCH-INTEGRATION-RU.md) | Сочетание `uditgoenka/autoresearch` (циклы под мерой) с жизненным циклом `/forge-cycle` |
| 🧭 [AI-SDLC соответствие](docs/AI-SDLC-MAPPING-RU.md) | Фаза-к-фазе карта для тех кто пришёл из терминологии AI-SDLC (Concept → Research → Design → Build → Test → Release → Operate → Maintain) |
| 📚 [Upstream-методологии](docs/UPSTREAM-METHODOLOGIES-RU.md) | Библиография — указатели на Quint-code, BMAD, OpenSpec, FPF, autoresearch Карпатого, git-adr, ccpm, adr-tools |
| 🚚 [Миграция: dev-toolkit → fpl-skills](docs/MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS-RU.md) | Безопасный переход (side-by-side или clean-cut, с rollback-планом) |
| 🗂 [Интеграция трекеров](docs/TRACKER-INTEGRATION-RU.md) | Recipes для Orchestra · GitHub Issues · Linear · Jira · локальный TODO |
| 🌐 [Forgeplan Web](docs/FORGEPLAN-WEB-RU.md) | Браузерный viewer — time-travel слайдер + граф артефактов + health dashboard |
| 📜 [Changelog](CHANGELOG.md) | История релизов |
| 🤝 [Contributing](CONTRIBUTING.md) | Добавление нового плагина в маркетплейс |

## Быстрый старт

Пример безопасного первого запуска приведён в начале README. Подробности настройки — в [гайде по OMP и другим CLI](docs/CROSS-CLI.md).

### Обновление

Обновление Marketplace обновляет каталог, но **не** установленные плагины. В Claude Code выполните `/plugin marketplace update ForgePlan-marketplace`, затем нажмите **Update** напротив `laws-of-ux` в интерфейсе `/plugin`. В OMP обновите каталог и сначала проверьте обновление проекта в dry-run:

```bash
omp plugin marketplace update forgeplan-marketplace
omp plugin upgrade --dry-run --scope project structurizr-c4@forgeplan-marketplace
omp plugin upgrade --scope project structurizr-c4@forgeplan-marketplace
omp plugin doctor
```

Для обновления используйте тот же scope, что и при установке. Проверьте установленную версию в менеджере плагинов клиента.

### Проверка

Откройте новую сессию и проверьте установленную версию в менеджере клиента. Пример справки: `/laws-of-ux:ux-law fitts` в Claude Code; в OMP вызовите `/skill:structurizr-c4` и попросите: «Объясни четыре уровня C4, не изменяя файлы». Для контрибьюторов: `./scripts/validate-all-plugins.sh` и [проверки перед PR](CONTRIBUTING.md).

### Миграция

Пользователям `dev-toolkit`: переходите на `fpl-skills`, если у вас установлен `forgeplan`; иначе можно оставить `dev-toolkit` или выбрать отдельные плагины. В [гайде по миграции](docs/MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS-RU.md) описаны параллельная установка, замена и откат.

Подробнее: [онбординг](docs/ONBOARDING-RU.md) · [каталог плагинов](#доступные-плагины) · [проверки перед PR](CONTRIBUTING.md).

## С чего начать?

> **Впервые здесь?** Выберите строку, которая подходит вам. Каждая строка — готовый набор, не нужно читать весь каталог.

| Ваша роль | Установить | Зачем |
|-----------|-----------|-------|
| **Я хочу мастер-оркестратор** | **fpl-skills + agents-pro** | Начни с `/smith` — маршрутизирует 14 контекстов на 33 методологий |
| **Пользователь Forgeplan (рекомендуется)** | **fpl-skills** | Одна установка, 47 скиллов, полный цикл route → ship |
| Любой разработчик (без forgeplan) | dev-toolkit + agents-core | Универсальные инструменты, без CLI зависимости |
| Фронтенд | fpl-skills + laws-of-ux + agents-domain | UX + агенты фреймворков |
| Архитектор | fpl-skills + structurizr-c4 + fpf + agents-pro + agents-sparc | Мышление + SPARC + нативный C4 |
| Многосессионная работа / команда | fpl-skills + forgeplan-orchestra | Координация + Inbox Pattern |
| Brownfield миграция | fpl-skills + structurizr-c4 + forgeplan-brownfield-pack | Legacy-ингест + нативный C4/DDD/research analyses |
| Всё сразу | Все 24 плагина | Полная экосистема |

## Доступные плагины

### [structurizr-c4](plugins/structurizr-c4/)

Основной инструмент C4 для новой/обновляемой архитектуры: переносимый скилл `structurizr-c4`, нативные исходники Structurizr и сохранённая раскладка, происхождение данных и проверенный static export. Поставка и независимая приёмка определены в [едином контракте ForgePlan](plugins/structurizr-c4/skills/structurizr-c4/references/forgeplan.md). Mermaid не является fallback; исторические и не-C4 диаграммы сохраняются.

```text
/plugin install structurizr-c4@ForgePlan-marketplace
/structurizr-c4:c4-build
```

Claude Code получает полный плагин (`targets: ["claude-code"]`), включая настоящий subagent `structurizr-c4:structurizr-architect` и команду producer-side `/structurizr-c4:c4-review`. Codex/OMP используют переносимый скилл после явной установки в свой discovery path; необязательный Codex TOML adapter автоматически не регистрируется. См. [Cross-CLI setup](docs/CROSS-CLI.md#primary-c4-in-each-runtime). Для полной проверки нужны `structurizr`, `python3` и браузер; подключение плагина не устанавливает системные пакеты. Модели создаются в проекте-потребителе. Самопроверка producer не заменяет независимый Profile B review. Статус стабильности остаётся beta.


### [fpl-skills](plugins/fpl-skills/)

> [!TIP]
> **Флагман — рекомендуется пользователям forgeplan.** Бандл из 47 инженерных скиллов поверх forgeplan lifecycle. Заменяет `dev-toolkit` (мягко-deprecated).

Полный цикл **route → shape → build → audit → activate** в одной установке. `/fpl-init` разворачивает проект одной командой.

| Компонент | Что получаете |
|-----------|-------------|
| `/fpl-init` | Развёртка проекта одной командой: forgeplan init, MCP wiring, CLAUDE.md, docs/agents/ |
| `/research`, `/refine`, `/rfc` | Discovery → планирование → формализация |
| `/sprint`, `/do`, `/autorun`, `/build`, `/team` | Execution (интерактивно, автопилот, multi-agent) |
| `/audit`, `/diagnose` | Multi-expert ревью + 6-фазный debug loop |
| `/restore`, `/briefing`, `/setup`, `/bootstrap` | Сессионные и проектные хелперы |
| **SessionStart hook** | Context-aware подсказка следующего шага (статус, /fpl-init для новых репо) |

> [!WARNING]
> Требует CLI [`forgeplan`](https://github.com/ForgePlan/forgeplan) в `$PATH`.

```bash
/plugin install fpl-skills@ForgePlan-marketplace
```

Руководства Skill Guard: [English](plugins/fpl-skills/skills/skill-guard/README.md) / [русский](plugins/fpl-skills/skills/skill-guard/README-RU.md). Руководства Agent Doctor по read-only диагностике скиллов и маршрутизации: [English](plugins/fpl-skills/skills/agent-doctor/README.md) / [русский](plugins/fpl-skills/skills/agent-doctor/README-RU.md).

---

### Smith — мастер-оркестратор

> [!TIP]
> **BMAD-мастер экосистемы ForgePlan.** Рекомендует методологию и последовательность dispatch для 14 контекстов (greenfield, brownfield, audit, sprint, refactor, supersede, …). Зови `/smith`, когда понимаешь цель, но не знаешь, какую команду запустить.

Smith — Profile B-orchestrator агент с четырьмя скиллами. Он читает задачу и рекомендует методологию из routing-map для 14 контекстов (BMAD, OpenSpec, FPF ADI, C4, SPARC и др.) и последовательность диспатча. Сам он ничего не запускает: основная сессия решает, выполнять ли рекомендацию.

| Компонент | Где |
|---|---|
| Агент `smith` | `plugins/agents-pro/agents/smith.md` |
| Скиллы `/smith` (×4) | `plugins/fpl-skills/skills/smith*/` |
| Routing map (14 контекстов) | `plugins/fpl-skills/skills/smith/routing-map.md` |

Полный гайд: [`docs/SMITH-RU.md`](docs/SMITH-RU.md).

```bash
# Ставим оба плагина, затем зовём:
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install agents-pro@ForgePlan-marketplace
# В сессии:
/smith   # опиши задачу; Smith выберет методологию + цепочку скиллов
```

---

### [dev-toolkit](plugins/dev-toolkit/) — deprecated

> [!CAUTION]
> **Superseded by [`fpl-skills`](plugins/fpl-skills/).** Новые установки — на `fpl-skills`. Существующие `dev-toolkit` продолжают работать — soft-sunset до catalog v2.0.

Универсальный инженерный тулкит — аудит, спринт-планирование и восстановление контекста сессии. Без зависимости от CLI.

| Компонент | Что получаете |
|-----------|-------------|
| `/audit` | Мульти-экспертный обзор кода (4 агента: логика, архитектура, безопасность, тесты) |
| `/sprint` | Волновой спринт: разбивка на фазы, параллельные агенты |
| `/recall` | Восстановление контекста из git + CLAUDE.md + память (Hindsight/mem0/forgeplan) |
| **Dev Advisor** | Предлагает аудит после изменений, напоминает о тестах |
| **Safety hook** | Блокирует `git push --force`, `rm -rf /`, `DROP TABLE` |
| **Test reminder** | Обнаруживает новые публичные функции без тестов |

**Поддерживает:** JavaScript/TypeScript, Python, Rust, Go, Java, Ruby, PHP, C#

```bash
/plugin install dev-toolkit@ForgePlan-marketplace
```

---

### [laws-of-ux](plugins/laws-of-ux/)

> 30 законов UX для код-ревью фронтенда с практическими рекомендациями.

Проверка HTML/CSS/JS/React/Vue кода по психологическим принципам из [lawsofux.com](https://lawsofux.com/) Джона Яблонски.

| Компонент | Что получаете |
|-----------|-------------|
| `/ux-review` | Полный UX-аудит всех frontend файлов |
| `/ux-law [имя]` | Поиск любого из 30 законов |
| **UX Reviewer** | Автоактивация для frontend задач |
| **Auto-hints** | UX-подсказки при редактировании .html/.css/.jsx/.tsx/.vue |
| **База знаний** | 30 законов + 9 файлов code patterns (agentic RAG) |

| Категория | Законов | Примеры |
|-----------|:-------:|---------|
| Эвристики | 4 | Закон Фиттса (44px цели), Закон Хика (макс 7 пунктов навигации) |
| Когнитивные | 10 | Закон Миллера (7±2 чанка), Когнитивная нагрузка, Эффект Ресторфф |
| Гештальт | 6 | Близость (пропорции отступов), Сходство (единообразие токенов) |
| Принципы | 10 | Порог Доэрти (400мс), Закон Якоба, Закон Постеля |

```bash
/plugin install laws-of-ux@ForgePlan-marketplace
```

---

### [fpf](plugins/fpf/)

> [First Principles Framework](https://github.com/ailev/FPF) — усилитель мышления для структурированного рассуждения. Анатолий Левенчук, доработано ForgePlan.

Одна команда `/fpf` направляет к нужному режиму — декомпозиция, оценка, рассуждение или справка.

| Компонент | Что получаете |
|-----------|-------------|
| `/fpf` | Роутер: `/fpf decompose`, `/fpf evaluate`, `/fpf reason`, `/fpf lookup` |
| `/fpf-decompose` | Разбивка систем на bounded contexts, роли, интерфейсы |
| `/fpf-evaluate` | Сравнение альтернатив с F-G-R скорингом и Trust Calculus |
| `/fpf-reason` | ADI цикл: 3+ гипотезы → проверка → вывод |
| **FPF Advisor** | Предлагает FPF при задачах архитектуры/решений |
| **База знаний** | 224 секции FPF спецификации + 4 гайда (agentic RAG) |

```bash
/plugin install fpf@ForgePlan-marketplace
```

---

### [forgeplan-workflow](plugins/forgeplan-workflow/)

> Структурированный инженерный воркфлоу для пользователей [forgeplan](https://github.com/ForgePlan/forgeplan).

Автоматизация полного dev-цикла: маршрутизация → PRD → сборка → аудит → evidence → активация.

| Компонент | Что получаете |
|-----------|-------------|
| `/forge-cycle` | Полный цикл: health → route → shape → build → evidence → activate |
| `/forge-audit` | Мульти-экспертный обзор (6 параллельных агентов) |
| **Forge Advisor** | Предлагает маршрутизацию до кода, evidence после реализации |
| **Quality hooks** | Safety hook + проверка PRD перед редактированием кода |
| **База знаний** | Agentic RAG: воркфлоу, артефакты, глубина, R_eff, quality gates |

> [!WARNING]
> Требуется `forgeplan` CLI — приватное приложение, доступ через администратора проекта.

```bash
/plugin install forgeplan-workflow@ForgePlan-marketplace
```

---

### [forgeplan-orchestra](plugins/forgeplan-orchestra/)

> Объединённый воркфлоу: артефакты Forgeplan + [Orchestra](https://orch.so) трекинг задач + Claude Code AI.

Двунаправленная синхронизация, Session Start Protocol с Inbox Pattern, база знаний методологии.

| Компонент | Что получаете |
|-----------|-------------|
| `/sync` | Двунаправленная синхронизация: артефакты Forgeplan ↔ задачи Orchestra |
| `/session` | Session Start Protocol: health + inbox + задачи + синтез + следующее действие |
| **Orchestra Advisor** | Предлагает синхронизацию при создании/активации артефактов |
| **Unified Workflow KB** | Agentic RAG: архитектура, настройка, плейбук, конфиги (Solo/Team/Medium) |

> [!WARNING]
> Требуется `forgeplan` CLI + Orchestra MCP сервер (`orch`).

```bash
/plugin install forgeplan-orchestra@ForgePlan-marketplace
```

---

### [cc-best](plugins/cc-best/)

> Справочник по экосистеме Claude Code — agentic-RAG гайд по CLAUDE.md, плагинам, агентам, хукам, MCP и анти-паттернам. Синтезирует 47+ находок из аудитов маркетплейса ForgePlan.

Все 6 секций написаны: `claude-md`, `plugins`, `agents`, `hooks`, `mcp`, `anti-patterns`.

```bash
/plugin install cc-best@ForgePlan-marketplace
```

---

### [fp-cookbook](plugins/fp-cookbook/)

> Практический сборник рецептов forgeplan CLI — 26 рецептов: init, разбор PRD, потоки EVID, направления связей, фиксы R_eff cascade, полиглот-паттерны.

```bash
/plugin install fp-cookbook@ForgePlan-marketplace
```

---

### [agentic-rag](plugins/agentic-rag/)

> Методологический скилл для написания скиллов в формате agentic RAG — SKILL.md как роутер + `sections/_index.md` + файлы контента (~30-50 строк каждый). 6 секций: when-to-use, structure, description-craft, content-quality, templates, distribution.

```bash
/plugin install agentic-rag@ForgePlan-marketplace
```

---

### [slopocop](plugins/slopocop/)

> Slopocop — дополнительный слой ясной инженерной переписки (скилл `slopocop`); `humanizer-ru` и `slop-humanizer` отдельно редактируют заданный RU/EN-текст. Слой загружается native-интеграциями OMP/Claude/Codex либо управляемым блоком startup-инструкций другого клиента, не заменяет существующие инструкции и не запускает редактор или оценщик на каждую реплику. Редакторские `/slop-audit`, `/slop-humanize` и ревьюер `slop-cop` остаются Claude-native. [Активация, команды включения/отключения Slopocop и требования](plugins/slopocop/README-RU.md#рабочая-переписка).

```bash
/plugin install slopocop@ForgePlan-marketplace
```

```bash
omp plugin marketplace add ForgePlan/marketplace
omp plugin install slopocop@forgeplan-marketplace
```

---

### [slopocop-design](plugins/slopocop-design/)

> Слоп-полицейский для **дизайна** — пара к slopocop. Не даёт интерфейсу выглядеть сгенерированным: `hallmark` (slop-test на 58 гейтов, 21 макроструктура, 50 компонентов) + `frontend-design` (Anthropic) + `design-taste-frontend`. Команды `/design-audit` (ранжированные находки, без правок) и `/design-redesign` (свежая подача с сохранением роутов/копи/логики), плюс агент-ревьюер `design-cop`. Дополняет `laws-of-ux` (эстетика против юзабилити).

```bash
/plugin install slopocop-design@ForgePlan-marketplace
```

---

### [slopocop-code](plugins/slopocop-code/)

> Слоп-полицейский для **кода** — третий брат. Находит и снимает отпечаток ИИ-авторства в исходниках (комментарии-пересказы, защитная обвязка на пустом месте, абстракции с одной реализацией, generic-имена, баннер-комментарии, эмодзи, копипаст-блоки) **без изменения поведения** — для JS/TS, Python, Go и Rust. Даёт детерминированный сканер human-code 0-100 (`scan_code.py`, tree-sitter с regex-fallback, вешается на CI) с **идиом-базлайнами на язык**, чтобы идиоматичный Go `if err != nil` и Rust `Result`/`match` не считались слопом. Команды `/code-audit` (только детект) и `/code-deslop` (рерайт с сохранением поведения), плюс агент-ревьюер `code-slop-cop`. Отличается от `code-reviewer` (баги) и `simplify` (общее качество) — бьёт по машинному отпечатку и даёт счёт для CI.

```bash
/plugin install slopocop-code@ForgePlan-marketplace
```

---

## Пакеты агентов

Восемь специализированных пакетов с 77 готовыми агентами для Claude Code.

Установка любого пакета: `/plugin install <имя-пакета>@ForgePlan-marketplace`

| Пакет | Агентов | Специализация | Install |
|-------|:-------:|--------------|---------|
| [agents-core](plugins/agents-core/) | 11 | debugger, code-reviewer, planner, tester, TDD, production-validator | `agents-core` |
| [agents-domain](plugins/agents-domain/) | 11 | TypeScript, Go, React, Next.js, Electron, mobile, WebSocket | `agents-domain` |
| [agents-pro](plugins/agents-pro/) | 30 | security, architecture, creative, research, infrastructure | `agents-pro` |
| [agents-github](plugins/agents-github/) | 7 | PR, issues, releases, multi-repo, workflows | `agents-github` |
| [agents-sparc](plugins/agents-sparc/) | 5 | SPARC: spec → pseudo → architecture → refinement | `agents-sparc` |
| [agents-tdd](plugins/agents-tdd/) | 4 | TDD instance #1 (RFC-012): tdd-orchestrator + RED/GREEN агенты + test-validator | `agents-tdd` |
| [agents-bmad](plugins/agents-bmad/) | 1 | BMAD instance #2 (RFC-013): bmad-orchestrator persona-walk + no-code-before-plan gate | `agents-bmad` |
| [agents-canvas](plugins/agents-canvas/) | 8 | CANVAS instance #5 (RFC-021): design-system→code (`/canvas`, hook-gate=Yes) — canvas-coordinator master + tokens-before-code gate + 7 role agents (incl. canvas-storybook-validator). v1.0.0 стек-агностичен (RFC-022 / ADR-015): генерируется нативно в единственном заявленном фреймворке проекта; Lit/Web-Components + Spread/обёртки под конкретный фреймворк — опциональны (ADR-016) | `agents-canvas` |

---

## Brownfield-разведка

### [discover](plugins/forgeplan-brownfield-pack/agents/discover/)

> Онбординг brownfield-проектов — структурированный анализ с приоритетом источников через канонический 7-фазный MCP-протокол разведки. Код первым, документация последней.

Перенесён из standalone-агента в плагин `forgeplan-brownfield-pack` в Sprint V (PRD-048, v1.4.0). Агент в плагине следует каноническому паттерну Profile A и оборачивает MCP-интерфейс `forgeplan_discover_*`.

| Режим | Для | Что происходит |
|-------|-----|----------------|
| `default` | <100K LOC | Один агент, 7-фазная MCP-разведка (~15-30 мин) |
| `--deep` | 100K-2M LOC | Pass 1 + Pass 2 углубления (планируется; multi-session) |
| `--full` | 2M+ LOC | Pass 1 + Pass 2 + Pass 3 синтез (планируется) |

**7 фаз**: detect → structure → code → git → tests → docs → synthesize
**3 уровня доверия**: Код (T1) > Тесты (T2) > Документация (T3)

Запуск: `Task(subagent_type="forgeplan-brownfield-pack:discover", ...)`.
Подробнее: [plugins/forgeplan-brownfield-pack/agents/discover/README.md](plugins/forgeplan-brownfield-pack/agents/discover/README.md). Версия до миграции лежит в архиве `agents/_archive/discover-pre-sprint-v/`.

---

## Как это работает

Каждый плагин использует **agentic RAG** — агент навигирует по иерархии секций, подгружая только нужный контент (~300 строк за раз), а не загружая всю базу целиком.

```
SKILL.md (роутер)
  → sections/01-heuristics/_index.md → specific-law.md
  → sections/02-cognitive/_index.md  → specific-law.md
  → sections/05-code-patterns/       → конкретные CSS/HTML/JS правила
```

## Альтернатива: только Skill (через skills.sh)

Если нужна только база знаний без команд, агентов и хуков:

```bash
# Laws of UX:
npx skills add ForgePlan/loux -g

# First Principles Framework:
npx skills add ForgePlan/fpf -g
```

Standalone-репо **автоматически зеркалируются** из маркетплейса — тот же контент, короткая команда установки. Issues и PR — в этот маркетплейс-репо.

> Старый алиас `ForgePlan/laws-of-ux-standalone` всё ещё работает, но устарел — используйте `ForgePlan/loux`.

### Плагин vs Skill — что включено

| | Плагин (маркетплейс) | Skill (npx) |
|---|:---:|:---:|
| База знаний (законы / FPF spec) | Да | Да |
| Файлы code patterns | Да | Да |
| Slash-команды (`/ux-review`, `/fpf`, ...) | Да | Нет |
| Reviewer / advisor агенты | Да | Нет |
| Auto-hint хуки | Да | Нет |

## Обновление

Получить последние версии плагинов:

```bash
/plugin marketplace update ForgePlan-marketplace
```

## Участие в разработке

Хотите добавить плагин? См. **[CONTRIBUTING.md](CONTRIBUTING.md)** — структура плагина, CI/CD валидация и процесс подачи.

## Лицензия

MIT

---

Создано [ForgePlan](https://github.com/ForgePlan)
