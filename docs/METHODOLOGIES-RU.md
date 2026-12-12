[English](METHODOLOGIES.md) | [Русский](METHODOLOGIES-RU.md)

# Методологии — что встроено, а что внешнее

Справка для тех кто спрашивает: «А BMAD поддерживается? А OpenSpec? А RIPER?». Короткий ответ: **большинство известных методологий уже встроены в CLI forgeplan** — отдельные плагины не нужны. Этот документ показывает где живёт каждая.

---

## Встроено в CLI `forgeplan` (работает прямо сейчас)

Эти методологии — часть ядра forgeplan. Отдельно ставить не нужно: они срабатывают когда ты вызываешь `forgeplan validate`, `forgeplan reason`, `forgeplan score` и подобные.

### BMAD — проверка PRD по правилам

**Что это**: рабочий процесс из 13 шагов для написания PRD со встроенными правилами проверки и состязательным ревью (ревьюер ОБЯЗАН найти хотя бы одну проблему; ноль найденного — значит ревью не было достаточно тщательным).

**Где в forgeplan**:
- `forgeplan validate <id>` — проверяет полноту артефакта по правилам BMAD для каждого вида
- Quick Flow vs Full Path — глубина проверки подстраивается под сложность
- Специализация ревьюеров — разные роли (безопасность, архитектура и т.д.)

**Видишь это когда**: запускаешь `/forge-cycle` (на шаге 4 — Shape — встроена BMAD-проверка), или явно вызываешь `forgeplan validate PRD-NNN`.

### OpenSpec — конвейер артефактов

**Что это**: способ организовать артефакты как направленный граф без циклов (Proposal → Specs → Design → Tasks) с **delta-спеками** (только изменения: ADDED / MODIFIED / REMOVED) вместо полного переписывания на каждой итерации. Унаследовано от исходного проекта OpenSpec.

**Где в forgeplan**:
- Граф артефактов — у каждого артефакта известны родители и дети
- Delta-спеки — `forgeplan supersede` / `forgeplan deprecate` работают через эту модель
- Свои схемы для каждого вида артефакта

**Видишь это когда**: вызываешь `forgeplan graph` (mermaid-граф на выходе), или когда supersede-ишь старый артефакт новым.

### FPF — Framework первых принципов (First Principles Framework)

**Что это**: фреймворк структурного мышления авторства Анатолия Левенчука. 224 раздела спецификации: декомпозиция, оценка, рассуждение. Включает **F-G-R Trust Calculus** (Formality / Granularity / Reliability) и **цикл ADI** (Abduction → Deduction → Induction).

**Где в forgeplan**:
- `forgeplan reason <id>` — оборачивает ADI для любого артефакта (для глубины Deep+ обязательно перед активацией)
- Отдельный плагин `fpf` в этом маркетплейсе — интерактивные `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup`

**Видишь это когда**: route определил глубину Deep → `/forge-cycle` вызывает `forgeplan reason` → 3+ гипотезы, для каждой — предсказания, потом проверка фактами.

### ADI — Abduction → Deduction → Induction

**Что это**: цикл порождения гипотез из FPF. Дано наблюдение — порождаем минимум 3 объяснения (абдукция), выводим проверяемые предсказания (дедукция), сверяем с фактами (индукция). Защищает от тоннельного зрения.

**Где в forgeplan**:
- Встроено в `forgeplan reason` (обязательно для активации Deep+)
- `/fpf-reason` для разовых вызовов
- Используется `/diagnose` для порождения гипотез о причине бага

### DDR — Detailed Decision Record

**Что это**: расширенный ADR с инвариантами, планом отката, сроком действия (`valid_until`), пред- и пост-условиями. Из методологии Quint-code. Структура из четырёх компонент: Постановка → Решение → Обоснование → Последствия.

**Где в forgeplan**:
- ADR создаваемые через `forgeplan new adr` для глубины Deep+ используют шаблон DDR
- Verification Gate (5-точечная проверка) — часть закрытия DDR

**Видишь это когда**: в ADR есть секции «Инварианты» и «План отката» — это и есть DDR-стиль.

### R_eff — расчёт надёжности

**Что это**: доверие-к-решению = **min(оценок_evidence)** с поправками на CL. Слабейшее звено, никогда не среднее. Самое слабое доказательство определяет надёжность всего артефакта.

**Формула**: `R_eff = min(evidence_score - CL_penalty)`, где CL — уровень соответствия контексту (CL3 = 0.0, CL2 = 0.1, CL1 = 0.4, CL0 = 0.9).

**Где в forgeplan**:
- `forgeplan score <id>` считает R_eff
- Активационный шлюз: требует R_eff > 0 (иначе останов)
- Видно в отчётах `forgeplan health`

### Угасание evidence (Evidence Decay)

**Что это**: у каждого Evidence есть срок жизни (`valid_until`). Истёкший Evidence получает оценку 0.1 — слабый, но не нулевой. Постепенный эпистемический долг: чем дольше истёк, тем меньше доверия.

**Где в forgeplan**:
- Срок задаётся при создании evidence
- `forgeplan health` подсвечивает артефакты с устаревшим evidence
- `forgeplan renew <id> --until <дата>` продлевает с указанием причины

### Verification Gate — пятиточечная проверка

**Что это**: пять вопросов перед закрытием решения:

1. **Дедуктивные следствия** — что вытекает из этого решения?
2. **Контраргумент** — какое самое сильное возражение?
3. **Самоочевидность** — это не тавтология?
4. **Хвостовые сбои** — какие маловероятные но катастрофические сценарии возможны?
5. **Слабейшее звено (WLNK)** — где самое уязвимое место?

**Где в forgeplan**:
- Обязательно перед активацией ADR глубины Deep+
- `forgeplan reason <id>` включает вопрос про слабейшее звено

### Pareto Front и Stepping Stone

**Что это** (из FPF):
- **Pareto Front**: набор недоминированных вариантов — ни один не хуже всех остальных одновременно по всем измерениям. Используется в SolutionPortfolio (`forgeplan new solution`).
- **Stepping Stone**: пометка для варианта который открывает будущие возможности, даже если не оптимален сейчас. Учитывается наряду с R_eff при выборе из набора.

**Где в forgeplan**:
- У вида артефакта `solution` есть поля Pareto Front + Stepping Stone в frontmatter
- `forgeplan score <solution-id>` учитывает их

### Двухуровневое извлечение (Factum vs Intent) — для brownfield

**Что это** (из `docs/brownfield-extraction-package/02-METHODOLOGY.md`):
- **Уровень 1 — Factum**: что код делает, доказуемо чтением. Уверенность 100%, проверяется повторным `grep`. Примеры: значения ENUM, ветки условий, форма возвращаемого значения.
- **Уровень 2 — Intent**: почему бизнес выбрал такую реализацию. Уверенность переменная — каждое утверждение помечено: `подтверждено` ✅ / `уверенно выведено` 🟢 / `выведено` 🟡 / `предположение` 🟠 / `неизвестно` ⬜.

**Где в forgeplan**:
- Встроено в `forgeplan-brownfield-pack` (после переноса полного пакета — см. roadmap)
- Теги уверенности обеспечиваются скиллами извлечения (`03-intent-inferrer.md`)

---

## Доступно отдельными плагинами (ставится при необходимости)

Это расширения над ядром, упакованные в плагины маркетплейса.

### SPARC — Specification → Pseudocode → Architecture → Refinement → Completion

**Плагин**: `agents-sparc` (5 агентов — оркестратор + 4 специалиста по фазам).

**Как запустить**: Явно вызовите `/sparc` для одной фичи в существующей активной системе. Фазы идут по порядку: Specification → Pseudocode → Architecture → Refinement → Completion; в MICRO Pseudocode пропускается. Есть три независимых гейта: S, A (включая проверку отражения Pseudocode в RFC) и R. На Architecture создаётся RFC; до реализации он должен быть активирован. На этапе R диспетчер выбирает `coder` и затем `refinement` в одном рабочем дереве либо `/tdd` вместо них; R независимо проверяют `tester`, затем `code-reviewer`. `evidence-recorder` записывает Completion; отдельного гейта C нет. По умолчанию диспетчеризует основная сессия; иначе координатор передаёт handoff. Вложенная диспетчеризация требует явного ограниченного разрешения и подтверждённой поддержки хоста. `/sprint` не запускает SPARC автоматически.

**Когда нужен**: реализация сложной функциональности когда хочется принудительной фазировки вместо ad-hoc кодинга.

### FPF — интерактивные команды

**Плагин**: `fpf` (1 агент + база знаний из 224 разделов).

Даёт команды `/fpf`, `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup` для интерактивного структурного мышления. Не зависит от жизненного цикла — полезен в любой момент когда нужно явное рассуждение.

### Laws of UX

**Плагин**: `laws-of-ux` (UX-ревьюер + хук-подсказки + база из 30 законов).

Подключает агента `ux-reviewer` автоматически внутри `/audit` когда в изменениях есть фронтенд-файлы. Не зависит от forgeplan — у плагина своя база знаний.

---

## Рекомендуемый companion (отдельный маркетплейс, хорошо сочетается с нашим)

### Autoresearch — итеративный цикл под мерой

**Что это**: плагин-скилл для Claude Code (и OpenCode, Codex) от Udit Goenka, на основе [autoresearch Карпатого](https://github.com/karpathy/autoresearch). Превращает любую задачу с измеримой метрикой в целенаправленный цикл: **Modify → Verify → Keep/Discard → Repeat**. Пять команд в v2.0.03: `plan`, `debug`, `security`, `predict`, `reason`.

**Источник**: [github.com/uditgoenka/autoresearch](https://github.com/uditgoenka/autoresearch) — отдельный маркетплейс, лицензия MIT.

**Как сочетается с нами**:
- Фаза Build в `/forge-cycle` может передавать управление в `/autoresearch:plan` когда у задачи чёткая механическая метрика (производительность, доля тестов, размер сборки, security findings)
- Результаты autoresearch фиксируются через `forgeplan new evidence` с `congruence_level: 3` и `evidence_type: measurement` — качественный CL3 вход для R_eff
- Скиллы извлечения brownfield (intent-inferrer, hypothesis-triangulator, canonical-reproducer) используют примитивы autoresearch как движок цикла

**Гайд по интеграции**: [`docs/AUTORESEARCH-INTEGRATION-RU.md`](AUTORESEARCH-INTEGRATION-RU.md) — три способа интеграции, матрица решений, чего не делать, установка.

**Установка**:
```
/plugin marketplace add uditgoenka/autoresearch
/plugin install autoresearch@uditgoenka-autoresearch
```

---

## Другие методологии и интеграции

### DDD — Domain-Driven Design

**Что это**: методология проектирования сложных предметных областей. Bounded contexts, aggregates, ubiquitous language.

**Статус**: как методологический движок — не реализовано. Что есть:
- Агент `ddd-domain-expert` в `agents-pro` — для консультаций
- Карта соответствия `ddd-to-forge.yaml` в `forgeplan-brownfield-pack` — превращает DDD-контекстную карту в Epic + PRD + Spec в forgeplan
- Ссылки на DDD в скиллах извлечения brownfield

Если нужно полноценное DDD-моделирование — комбинируй агент + brownfield-pack + собственную дисциплину.

### C4 — Context / Container / Component / Code

**Что это**: методология архитектурных диаграмм Саймона Брауна.

**Основная реализация**: [`structurizr-c4`](../plugins/structurizr-c4/) даёт переносимый скилл моделирования, Claude Code subagent `structurizr-c4:structurizr-architect` и команды `/structurizr-c4:c4-build` / `/structurizr-c4:c4-review`. Новый/обновляемый C4 следует [нативному контракту поставки](../plugins/structurizr-c4/skills/structurizr-c4/references/forgeplan.md): модель, сохранённая раскладка, происхождение данных и проверенный native export, с независимой приёмкой Profile B вместо самоутверждения producer. Mermaid не является fallback. Установка переносимого скилла описана в [Cross-CLI setup](CROSS-CLI.md#primary-c4-in-each-runtime); Claude-агенты не регистрируются автоматически в других клиентах.

**Legacy-ингест**: `forgeplan-brownfield-pack/mappings/c4-to-forge.yaml` читает исторический Markdown `C4-Documentation/c4-*.md`, не Structurizr DSL. Profile A добавляет нативные ссылки model/report в существующие ADR/RFC; DSL-импортера это не подразумевает.

### MADR (Markdown Architectural Decision Records)

**Что это**: формат markdown-шаблона для ADR ([adr.github.io/madr](https://adr.github.io/madr/)).

**Статус**: только ингест. Карта `madr-to-forge.yaml` в `forgeplan-brownfield-pack` конвертирует MADR 3.x/4.x ADR-файлы (в `docs/adr/`, `docs/decisions/` и т.д.) в forgeplan `adr` — с нормализацией статусов (proposed → draft, accepted → active, rejected → deprecated, superseded → superseded) и извлечением ссылок supersedes/superseded by.

Для новых ADR используй `forgeplan new adr` (DDR-шаблон для Deep+).

### Obsidian (импорт волта)

**Что это**: markdown-first инструмент управления знаниями ([obsidian.md](https://obsidian.md/)). Волт использует `[[wikilinks]]`, `#теги`, frontmatter и иерархии папок (PARA, Johnny.Decimal, Zettelkasten).

**Статус**: только ингест. Карта `obsidian-to-forge.yaml` в `forgeplan-brownfield-pack` обходит Obsidian-волт (определяется по маркеру `.obsidian/`) и ингестит ноты как Note/Epic/PRD/ADR/Hypothesis по 4-уровневому приоритету сигналов: frontmatter `kind:` → тег (`#prd`, `#adr`, ...) → паттерн папки → fallback в Note. MOC-файлы превращаются в Epic; project-ноты в PRD; теггированные decision-ноты в ADR (с делегацией в `madr-to-forge` если структура MADR-shaped).

---

## Часто спрашиваемые методологии (где живёт каждая)

### RIPER — Research / Innovate / Plan / Execute / Review

**Статус**: поставляется в плагине `fpl-skills` как команда-оркестратор `/riper` — **четвёртый инстанс** контракта подцикла AD/AID-PDLC (ADR-010 / RFC-018), рядом с `/tdd` (RFC-012), `/bmad` (RFC-013) и `/sparc` (RFC-016).

**Что делает**: проводит баг / точечное изменение / расследование в существующей активной системе через пять фаз RIPER — **Research → Innovate → Plan → Execute → Review** — делегируя на каждой фазе существующим fpl-skills с явным трекингом прогресса:
- Research → `/research`
- Innovate → `/refine` или `/fpf-decompose`
- Plan → `/rfc create`
- Execute → `/sprint` или `/forge-cycle`
- Review → `/audit`

Сверх словарного оверлея contract-conformant путь добавляет обязательный независимый C4-верификатор на каждом гейте фазы плюс выделенный non-freezable Research C4+C6 + перепроверку свежести pin на Plan-гейте — дисциплину, которой у `/forge-cycle` нет. Row 4 у smith (нетривиальный продовый баг) маршрутизирует в RIPER как полный вариант методологии. Если политика проекта это разрешает и убедительное воспроизведение уже подтверждает ограниченную диагностику и фикс, применяй соразмерный путь; не складывай этот рецепт со вторым процессом работы с багом. Явно запрошенный полный `/riper` сохраняет все гейты фаз и проверки. Замечание: `/riper` — это `hook-gate=No` (без fail-closed hook); гарантия «нет кода до утверждения Plan» держится на человеке на переходе Plan→Execute, поэтому не запускайте RIPER полностью автономно (см. ADR-010 / NOTE-013 DEFER-016).

### CANVAS — дизайн-система → код

**Статус**: поставляется в плагине `agents-canvas` (v1.0.0) как команда-оркестратор `/canvas` — **пятый инстанс** контракта подцикла AD/AID-PDLC (ADR-010 / RFC-021; стек-агностичный нативный single-framework дефолт — по RFC-022 / ADR-015), рядом с `/tdd` (RFC-012), `/bmad` (RFC-013), `/sparc` (RFC-016) и `/riper` (RFC-018).

**Что делает**: превращает дизайн-систему в код — дизайн в Pencil (Figma — будущий шов) портируется в библиотеку компонентов на Storybook. Фреймворк — это ВХОДНОЙ параметр, разрешаемый на Шаге 0 (детект по AGENTS.md/CLAUDE.md/package.json → объявляется, а если фреймворк не задан явно — CANVAS переспрашивает); дальше CANVAS генерирует код НАТИВНО в этом одном фреймворке. По умолчанию пайплайн проходит пять фаз — **Capture → Audit → Norm-check → Vectorize → Assemble** (это и есть аббревиатура C-A-N-V-A) — каждая в свежем контексте, с блокирующим гейтом generator≠verifier между этапами:
- Capture → `canvas-designer` (снимок Pencil + Design NOTE)
- Audit → `canvas-guardian` (соглашения дизайн-системы)
- Norm-check → `canvas-tester` (трассируемость к цепочке PRD/ADR/EVID в forgeplan)
- Vectorize → `canvas-porter-storybook` (контракт токенов + спецификации stories для Storybook)
- Assemble → `canvas-coder` (нативный код в разрешённом на Шаге 0 фреймворке + stories + визуально-регрессионные тесты; Web Components/Lit — один из вариантов, применяется только если сам проект объявил Web Components своим стеком, а не канон по умолчанию)

**Опциональный, вне-дефолтный путь (будущий ADR-016)**: если проект явно запрашивает мульти-фреймворк порт, добавляется шестая фаза — **Spread** → `canvas-porter-framework` (обёртки React / Vue / Svelte / Angular / Solid — параллельный fan-out, один агент на пакет, `blockedBy` код-гейта) плюс отдельный Gate Parity. CANVAS сохраняет своё имя уже на дефолтных пяти фазах — это собственное имя пайплайна, а не описание его выходного формата; опциональная шестая буква — Spread — не является условием для имени, а лишь необязательным расширением; по умолчанию эта фаза не запускается.

Токены: единый `tokens.json` → CSS custom properties — контракт инструмент-агностичен; Style-Dictionary — один из вариантов инструмента для генерации токенов, а не обязательный.

Сверх словарного оверлея CANVAS — это **`hook-gate=Yes`**: fail-closed PreToolUse-хук `canvas-gate` запрещает запись в `packages/design-system/**` и в пакет разрешённого фреймворка, пока RFC токенов не активирован — остановка «токены до кода» той же формы что и «нет кода до плана» у BMAD, обеспеченная структурно, а не текстом (поэтому связывает и ручные правки, не только диспатченных агентов). Этот гейт оправдывает выделенного мастера `canvas-coordinator` (четвёртый узкий B-orchestrator), который диспатчит каждую фазу и верификатор и владеет state-файлом гейта. Поставляется семь новых ролевых агентов — включая независимый `canvas-storybook-validator`, который сверяет собранный Storybook только с исходником Pencil (generator≠verifier против `canvas-coder`); `canvas-porter-framework` диспатчится только на опциональном пути Spread. Переиспользует паттерн условной заморозки (conditional-freeze pin) из RIPER для своих не-замораживаемых Pencil-продуктов (Design NOTE, снимок дизайн-системы и port manifest получают `## Pinned revision`, свежесть которого перепроверяется на следующем гейте). Сюда маршрутизирует Row 14 у smith (дизайн-система → код). CANVAS — **не** переоткрытие NOTE-027: новой размерности контракта ADR-010 он не вводит; он занимает ранее пустую ячейку `{hook-gate=Yes, conditional-freeze}` и допущен как post-closure hook-gate методология по тесту hook-gate из ADR-012 (поправка к NOTE-027 от 2026-06-26). context7 остаётся ОБЯЗАТЕЛЬНЫМ для разрешённого на Шаге 0 фреймворка.

### AI-SDLC

**Статус**: не названо так у нас. Ближайшее что есть — `/autorun` (автопилот-оркестратор) который примерно покрывает end-to-end цикл AI-разработки, но не брендирован как AI-SDLC.

### Исходный репозиторий BMAD-METHOD

**Что это**: апстрим BMAD с полной документацией метода. Forgeplan включает правила проверки и 13-шаговый процесс (см. «Встроено в CLI forgeplan» выше), но в исходном репозитории есть дополнительный контекст и шаблоны не доступные через `forgeplan`.

Если хочется почитать оригинал → см. `sources/BMAD-METHOD/` в репозитории forgeplan.

---

## Быстрая таблица соответствия

В таблице **20 методологий — те, у которых есть отдельная команда или плагин**. Это
выжимка, а не каталог. Каталог —
[`smith/routing-map.md`](../plugins/fpl-skills/skills/smith/routing-map.md), в нём **33
карточки** с цепочками диспатча и планками доказательств; оставшиеся 13 — архитектурные
линзы и маппинги для импорта, у которых своей команды нет.

> Раньше здесь стояло 37 — это была ошибка счёта, а не дрейф: `grep -c '^### '` по
> `routing-map.md` даёт 37, но шесть из этих заголовков относятся к секции про параллельный
> диспатч и карточками методологий не являются. Считать надо саму секцию карточек:
> `awk '/^## Methodology cards/{f=1;next} /^## /{if(f)exit} f&&/^### /{c++} END{print c+0}'`.
> Арифметика «оставшиеся N» наследует от этого числа, поэтому сдвинулась тоже (marketplace#229).

При расхождении прав `routing-map.md` — его читает роутер.

| Методология | Где живёт | Как использовать |
|---|---|---|
| BMAD | CLI forgeplan | `forgeplan validate <id>` |
| OpenSpec | CLI forgeplan | `forgeplan graph`, `forgeplan supersede`, delta-спеки |
| FPF (полный) | Плагин `fpf` | `/fpf-decompose`, `/fpf-evaluate`, `/fpf-reason`, `/fpf-lookup` |
| Цикл ADI | CLI forgeplan + плагин fpf | `forgeplan reason <id>` (обязателен для Deep+); `/fpf-reason` (интерактивно) |
| DDR | CLI forgeplan | `forgeplan new adr` (Deep+ использует шаблон DDR) |
| R_eff | CLI forgeplan | `forgeplan score <id>` |
| Угасание Evidence | CLI forgeplan | `forgeplan health` подсвечивает истёкшие; `forgeplan renew <id>` |
| Verification Gate | CLI forgeplan + вручную | Обязателен для закрытия ADR глубины Deep+ |
| Pareto Front + Stepping Stone | CLI forgeplan | Внутри артефактов вида `solution` |
| SPARC | Плагин `agents-sparc` | Явный `/sparc` для одной фичи в существующей активной системе; гейты S/A/R, по умолчанию диспетчеризует основная сессия; не запускается автоматически из `/sprint` |
| Двухуровневое извлечение (Factum/Intent) | `forgeplan-brownfield-pack` (после переноса) | `/extract intent --confidence-tagged` |
| Laws of UX | Плагин `laws-of-ux` | `/ux-review`, `/ux-law <имя>` |
| DDD | `agents-pro` + brownfield-pack | Только консультации — движка нет |
| C4 | Плагин / переносимый скилл `structurizr-c4` | Нативное моделирование через `/structurizr-c4:c4-build`; независимое review по единому контракту |
| MADR | Карта в brownfield-pack | Только ингест через `madr-to-forge.yaml` |
| Obsidian | Карта в brownfield-pack | Только ингест через `obsidian-to-forge.yaml` |
| Autoresearch | Внешний companion (`uditgoenka/autoresearch`) | Ставится отдельно; ингест через `autoresearch-to-forge.yaml`. См. [AUTORESEARCH-INTEGRATION-RU.md](AUTORESEARCH-INTEGRATION-RU.md). |
| RIPER | `/riper` (fpl-skills) | Research → Innovate → Plan → Execute → Review |
| CANVAS | `/canvas` (agents-canvas) | Capture → Audit → Norm-check → Vectorize → Assemble (нативный фреймворк); Spread — опционально, вне дефолта |
| AI-SDLC | НЕ названо так, приближение через `/autorun` | `/autorun "<задача>"` |

---

## См. также

- [`smith/routing-map.md`](../plugins/fpl-skills/skills/smith/routing-map.md) — **матрица роутинга, которую smith читает на самом деле**: 14 контекстов и 33 карточки методологий, у каждой цепочка диспатча и планка доказательств. Таблица выше — курируемая выжимка из неё; исполняет роутер именно этот файл. Начинай оттуда, если методологии нет в списке ниже или нужна не сама методология, а последовательность вызовов.
- [DEVELOPER-JOURNEY-RU.md](DEVELOPER-JOURNEY-RU.md) — повествовательное знакомство с 4 персонами
- [PLAYBOOK-RU.md](PLAYBOOK-RU.md) — какая команда для какой задачи
- [USAGE-GUIDE-RU.md](USAGE-GUIDE-RU.md) — справочник по маркетплейсу
- [ARCHITECTURE-RU.md](ARCHITECTURE-RU.md) — четырёхслойная ментальная модель
- [Плагин `fpf`](../plugins/fpf/README-RU.md) — интерактивные команды FPF
- [Плагин `agents-sparc`](../plugins/agents-sparc/README-RU.md) — фазовые агенты SPARC
- [`forgeplan-brownfield-pack`](../plugins/forgeplan-brownfield-pack/README-RU.md) — извлечение знаний из унаследованного кода
- Репозиторий ForgePlan: [`docs/methodology/GLOSSARY.ru.md`](https://github.com/ForgePlan/forgeplan/blob/dev/docs/methodology/GLOSSARY.ru.md) — полный словарь терминов
