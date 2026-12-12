[English](PLAYBOOK.md) | [Русский](PLAYBOOK-RU.md)

# Памятка — какая команда для какой задачи

Практическая карта «у меня такая ситуация → вот что поставить, вот что запустить». Дополняет [DEVELOPER-JOURNEY-RU.md](DEVELOPER-JOURNEY-RU.md) (повествовательное знакомство) и [USAGE-GUIDE-RU.md](USAGE-GUIDE-RU.md) (справочник).

---

## Краткая таблица решений

| Ваша ситуация | Что нужно поставить | Какую команду запустить |
|---|---|---|
| **Не знаю какую методологию применить / с чего начать** | `fpl-skills` | `/smith` — мета-роутер, читает состояние проекта и подсказывает следующую команду (см. [SMITH-RU.md](SMITH-RU.md)) |
| Пустой проект, идеи ещё нет | `fpl-skills` | `/smith-bootstrap` (предполётная подготовка greenfield + scaffold) потом `/research <тема>` |
| Пустой проект, есть сырая идея | `fpl-skills` + `forgeplan-workflow` | `/smith-bootstrap` → `/forge-cycle PRD-NNN` по черновику bootstrap; запускай `/shape "<идея>"`, только если черновик не создан или нужно новое интервью |
| Готовый проект, нужна новая фича | `fpl-skills` + `forgeplan-workflow` | `/forge-cycle "<задача>"` (одна команда, весь цикл) |
| Готовый проект, хочу прогон на ночь | + `agents-sparc` + `agents-pro` | `/autorun "<задача>"` (вызывает `/forge-cycle`) |
| Унаследованный код плюс старая документация | + `forgeplan-brownfield-pack` | `/smith` (режим по умолчанию маршрутизирует в brownfield) → Discover Agent → `/forge-cycle` |
| План есть, но сыроват | `fpl-skills` | `/refine <план>` |
| Нужно выбрать между вариантами | `fpf` | `/fpf-evaluate "А или Б"` |
| Продовый баг | `fpl-skills` | `/smith-plan "<симптом>"` маршрутизирует в строку 4; ограниченная диагностика и фикс допустимы только если это разрешает политика проекта и есть убедительное воспроизведение; явно запрошенный полный `/riper` сохраняет все этапы и проверки |
| Перед слиянием — проверить код | `fpl-skills` | `/audit` |
| Есть дизайн-система / Figma / Pencil, нужны продакшен UI-компоненты | + `agents-canvas` | `/canvas-init` → `canvas-coordinator` (stack-agnostic — нативная генерация в одном фреймворке проекта, не Lit по умолчанию) |
| Командная работа, «на чём остановились» | + `forgeplan-orchestra` | `/smith` (читает `forgeplan_health` + при opt-in и настроенной Hindsight может поднять память + советует следующий шаг) или `/session` → `/sync` |

---

## Сценарий 0 — «Не знаю что запускать» (мета-роутер smith)

**Что**: открыл проект (пустой, унаследованный, на середине спринта — неважно) и хочешь одну команду, которая прочитает текущее состояние и подскажет следующий шаг. Не хочешь держать в голове какая из `/shape` / `/forge-cycle` / `/autorun` / `/session` подходит сегодня.

**Однократная настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
/reload-plugins
```

**Запуск (одна команда)**:
```
/smith                           # читает forgeplan_health + статус git + последнюю память
                                 # → рекомендует подходящую команду и объясняет почему
```

Для свежего пустого репозитория канонический вход — `/smith-bootstrap`: он запускает предполётную подготовку greenfield, разворачивает `CLAUDE.md` + `AGENTS.md` + `.forgeplan/` и сразу диспатчит первый Brief. Hindsight необязателен и включается по opt-in проекта; bootstrap не обещает настраивать банк или включать память.

Полная справка: [SMITH-RU.md](SMITH-RU.md).

---

## Сценарий 1 — Пустой проект, сырая идея

**Что**: создал новый репозиторий, в голове идея, на выходе хочешь рабочую функциональность плюс артефакты forgeplan (PRD, ADR, evidence).

**Однократная настройка**:
```bash
brew install ForgePlan/tap/forgeplan
```

```
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-workflow@ForgePlan-marketplace
/reload-plugins
```

**Порядок действий**:
```
/smith-bootstrap                 # Шаг 1: предполётная подготовка greenfield + scaffold (.forgeplan/, CLAUDE.md, AGENTS.md, docs/agents/)
/forge-cycle PRD-NNN             # Шаг 2: продолжить первый PRD, созданный bootstrap
# Используй /refine PRD-NNN, если черновик нужно уточнить.
# Запускай /shape "<твоя идея>", только если bootstrap не создал PRD или нужно новое интервью.
```

`/smith-bootstrap` заменяет старый `/fpl-init` для свежих репозиториев — поверх scaffold-а он добавляет предполётную подготовку greenfield (диспатч первого Brief и межсессионный шим `AGENTS.md`). Hindsight необязателен и включается только по opt-in проекта; bootstrap не настраивает банк и не включает память. Полная процедура bootstrap — в [SMITH-RU.md](SMITH-RU.md).

Если хочешь без интервью и сразу на автомат:
```
/smith-bootstrap
/autorun "<идея>"                # внутри вызовет /forge-cycle, тот сам всё оформит
```

---

## Сценарий 2 — Продумать фичу через интервью

**Что**: идея неоформленная, хочется получить структурированный артефакт, и при этом чтобы тебе **задавали правильные вопросы**, а не давали пустой шаблон для самостоятельного заполнения.

**Настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
```

**Порядок**:
```
/shape "<черновое описание>"     # интервью, по одному вопросу за раз
                                 # на выходе: черновик PRD с проблемой, целями, пользователями, объёмом, рисками
```

`/shape` задаёт 8-12 направленных вопросов, проверяет тонкие ответы встречным сценарием, сразу подсвечивает противоречия и пишет черновик PRD в forgeplan (или markdown-файл, если CLI forgeplan не установлен). Это **передняя сторона** жизненного цикла: `/refine` шлифует то что уже написано, а `/shape` пишет план вместе с тобой.

После `/shape`:
```
/refine PRD-NNN                  # добавить ADR, уточнить функциональные требования
/research <вопрос на котором споткнулись>  # если в интервью всплыла неопределённость
/rfc create                      # если архитектура заслуживает RFC
```

---

## Сценарий 3 — Полный автомат с командой агентов

**Что**: запустить процесс одной командой. Он идёт в согласованных границах и останавливается, если не хватает разрешения.

**Настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-workflow@ForgePlan-marketplace
/plugin install agents-sparc@ForgePlan-marketplace
/plugin install agents-core@ForgePlan-marketplace
/plugin install agents-pro@ForgePlan-marketplace
/reload-plugins
```

**Запуск (одна команда)**:
```
/autorun "implement <задача>"
```

**Что происходит под капотом**:
```
/autorun
  ├── находит установленный forgeplan-workflow
  └── передаёт управление в /forge-cycle
        ├── Шаг 1 — проверка состояния (forgeplan health)
        ├── Шаг 2 — подтверждение задачи
        ├── Шаг 3 — выбор глубины (route)
        ├── Шаг 4 — оформление (PRD, validate)
        │   └── для Deep: обязательное ADI (forgeplan reason → 3+ гипотезы)
        ├── Шаг 5 — выбор маршрута сборки
        │   ├── /sprint: распределить независимые задачи по волнам
        │   └── SPARC для одной функции в действующей системе: S → [P] → A → R → C
        │       По умолчанию запускает основная сессия, не исполнители /sprint.
        │       Нужен активный родитель. После независимых проверок S и A
        │       основная сессия ждёт отдельного согласия на активацию каждого
        │       черновика. До P/A проверяет активность SPEC, до R — RFC.
        ├── Шаг 6 — ревью (4-6 ревьюеров параллельно)
        ├── Шаг 7 — evidence (вердикт + соответствие контексту + R_eff)
        └── Шаг 8 — активация только после проверок и отдельного явного согласия
```

Красные линии (push в main, запись секретов, развёртывание в продакшен) **останавливают автопилот** и просят явное одобрение.

---

## Сценарий 4 — Унаследованный проект (brownfield)

**Что**: достался старый код плюс куча накопившейся документации (хранилище Obsidian, набор ADR в формате MADR, выгрузки из Confluence). Нужно перенести знания в граф артефактов forgeplan.

**Настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-workflow@ForgePlan-marketplace
/plugin install forgeplan-brownfield-pack@ForgePlan-marketplace
/reload-plugins
```

**Что входит** (после переноса skills из ForgePlan repo — следующий PR):
- 12 скиллов извлечения (язык предметной области, поиск сценариев использования, вывод намерений, детектор инвариантов, причинные связи, триангуляция гипотез, упаковка интервью, оформление сценариев, куратор графа знаний, воспроизведение, проверка воспроизводимости, упаковка для RAG)
- Оркестрационные плейбуки (extract-business-logic, phase-transitions)
- Способы интеграции (autoresearch-hooks, forgeplan-mcp-additions, rag-export-format)
- Двухуровневая методология (Factum / Intent) с разметкой степени уверенности
- Карты соответствий: C4 → forgeplan, DDD → forgeplan

**Двухуровневое извлечение**:
- **Уровень 1 — Факт**: что код реально делает, доказуемо чтением. Уверенность 100%, проверяется повторным `grep`.
- **Уровень 2 — Намерение**: почему бизнес выбрал именно такую реализацию. Уверенность переменная (подтверждено / уверенно выведено / выведено / предположение / неизвестно). Каждое утверждение помечается тегом.

**Порядок**:
```
/smith                                        # режим по умолчанию сам определяет brownfield и маршрутизирует сюда
# (или /smith-bootstrap, если в репозитории ещё нет .forgeplan/)
# Запускаем Discover Agent (канонический, в plugins/forgeplan-brownfield-pack/agents/discover/) для карты кодовой базы
# Дальше связка brownfield-скиллов извлечения:
/ubiquitous-language                          # построить словарь предметной области (C1)
/use-case-miner                               # найти пользовательские сценарии (C2)
/intent-inferrer                              # вывести бизнес-намерения с разметкой уверенности (C3)
/invariant-detector                           # выявить правила которые должны выполняться всегда (C4)
/hypothesis-triangulator                      # цикл ADI на спорных утверждениях (C6)
/interview-packager                           # упаковать открытые вопросы в пакеты для интервью с владельцем домена (C7)
/forge-cycle "<воспроизвести ключевой поток>" # каноническое воспроизведение
```

На выходе — граф forgeplan с PRD, RFC, ADR, выведенными из старого кода и документации.

---

## Сценарий 5 — Ночной прогон с полной методологией

**Что**: запустить согласованную работу на ночь. К утру может быть готов проверенный черновик, который ждёт вашего согласия на активацию, а не вся функция.

**Полная настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-workflow@ForgePlan-marketplace
/plugin install fpf@ForgePlan-marketplace
/plugin install agents-sparc@ForgePlan-marketplace
/plugin install agents-core@ForgePlan-marketplace
/plugin install agents-pro@ForgePlan-marketplace
/reload-plugins
```

**Перед сном**:
```
/autorun "implement <сложная задача> with deep methodology"
```

**Что отрабатывает само**:
- `forgeplan health` первым делом — выявляет слепые пятна до старта
- Route → если глубина Deep, обязательный ADI (`forgeplan reason` → 3+ гипотезы с дедукцией → индукцией)
- Shape → PRD + RFC + ADR с проверками BMAD (встроены в `forgeplan validate`)
- Build → для одной функции в действующей системе по маршруту SPARC основная сессия запускает фазы и независимые проверки S, A и R. Вложенный запуск требует явного поручения и поддержки клиента. До R нужен активный RFC.
- Audit → независимые проверки по выбранному маршруту
- Evidence → свидетельства и оценка R_eff
- На любом этапе без отдельного явного согласия на активацию основная сессия останавливается перед активацией. Положительный R_eff разрешения не даёт.
- После прохождения проверок и согласований можно подготовить коммит с `Refs: PRD-NNN, ADR-MMM`

**Что останавливает автопилот** (красные линии):
- `git push --force` или push в main
- Запись секретов (значения вида `sk-*`, `AIza*`, `ant-*`)
- Деструктивные операции (`rm -rf`, `DROP TABLE`)
- Внешние эффекты (deploy, публикация пакета)
- Дорогие операции (массовые вызовы LLM сверх лимита)

Утром проверьте отчёт и статусы артефактов. Даже разрешение выполнить все фазы не разрешает активацию. Основная сессия проверяет активность родителя, до P/A требует проверенную активную спецификацию, до R — проверенный активный RFC.

---

## Сценарий 6 — Когда нужны `/fpf` и ADI

**Что**: не нужен полный жизненный цикл — нужно структурное мышление на конкретный вопрос.

| Форма вопроса | Команда |
|---|---|
| «Как разбить систему на части?» | `/fpf-decompose "<система>"` — таблица ограниченных контекстов + Mermaid |
| «Что выбрать — А или Б?» | `/fpf-evaluate "А или Б"` — F-G-R оценка + ADI 3+ гипотезы |
| «Почему это происходит?» (отладка) | `/fpf-reason "<симптом>"` — гипотеза → проверка → вывод |
| «Что значит <термин FPF>?» | `/fpf-lookup "<термин>"` — 224 раздела спецификации |

**ADI вызывается и автоматически**:
- В `/forge-cycle` на шаге 4 (Reason) для задач глубины Deep+
- В `/autorun` для разрешения тупиков (максимум 3 круга, потом подсветка)
- Обязательно через `forgeplan reason PRD-NNN` для активации Standard+

Так что не всегда нужно явно вызывать `/fpf-reason` — если используешь `/forge-cycle` или `/autorun`, ADI уже работает за кулисами.

---

## Сценарий — Дизайн-система в продакшен-код (CANVAS)

**Что**: есть дизайн-система, файл Figma или проект Pencil (`.pen`), и нужны продакшен UI-компоненты — сгенерированные в ЕДИНСТВЕННОМ фреймворке, который уже объявлен в проекте, а не generic-экспорт под несколько фреймворков сразу.

**Настройка**:
```
/plugin install agents-canvas@ForgePlan-marketplace
/reload-plugins
```

**Запуск**:
```
/canvas-init                     # Шаг 0 — определяет объявленный фреймворк проекта
                                  # (AGENTS.md / CLAUDE.md / package.json), подтверждает его,
                                  # затем передаёт управление canvas-coordinator (мастер, Profile B-orchestrator)
```

`canvas-coordinator` запускает пайплайн C-A-N-V-A по умолчанию (Capture → Audit → Norm-check → Vectorize → Assemble) и генерирует код нативно в выбранном фреймворке. **Stack-agnostic по умолчанию** (RFC-022 / ADR-015) — Lit/Web-Components и обёртки «Spread» под каждый фреймворк — опциональный multi-framework путь (ADR-016), не режим по умолчанию.

В маршрутизации smith — **строка 14** (`hook-gate=Yes` — гейт tokens-before-code блокирует генерацию, пока токены дизайна не захвачены и не проверены).

---

## Сценарий — Итерации под мерой (autoresearch + ForgePlan)

**Что**: у задачи есть чёткая механическая метрика (число производительности, доля тестов, размер сборки, число security findings), и нужен целенаправленный цикл который улучшает метрику до цели — а результат фиксируется как полноценное Evidence.

**Настройка** (autoresearch — отдельный маркетплейс):
```
/plugin marketplace add uditgoenka/autoresearch
/plugin install autoresearch@uditgoenka-autoresearch
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-workflow@ForgePlan-marketplace
/reload-plugins
```

**Три способа** (полный гайд: [AUTORESEARCH-INTEGRATION-RU.md](AUTORESEARCH-INTEGRATION-RU.md)):

### Способ A — Autoresearch как фаза Build в `/forge-cycle`

```
/forge-cycle "снизить p95 чекаута до 200мс"
  → Шаг 4 — shape: PRD с критерием успеха «p95 < 200мс»
  → Шаг 5 — BUILD передаётся в /autoresearch:plan (цикл крутится без участия)
  → Шаг 7 — evidence: forgeplan new evidence с финальным p95
              (verdict: supports, congruence_level: 3, evidence_type: measurement)
  → Шаг 8 — активация когда R_eff > 0
```

Критерий успеха PRD **и есть** метрика autoresearch. Финальное состояние цикла попадает в высокоуверенное Evidence (CL3 — тот же контекст).

### Способ B — Autoresearch отдельно → Note + Evidence

Для лёгких улучшений без полного PRD:

```
/autoresearch:debug "починить нестабильный auth-тест"
forgeplan new note "починен нестабильный auth-тест — гонка в моке токена"
forgeplan new evidence "/autoresearch:debug 47 итераций; финал 100/100; sha=abc123"
```

### Способ C — Security-аудит → Evidence

`/autoresearch:security` выдаёт структурный отчёт напрямую пригодный как Evidence:

```
/autoresearch:security        # только-чтение, или --fix для подтверждённых Critical/High
forgeplan new evidence "<scope>: autoresearch:security — найдено 2 HIGH, 4 MED, 1 HIGH автоматически исправлено"
forgeplan link EVID-NNN ADR-MMM --relation informs
```

---

## Сценарий 7 — Командная работа через несколько сессий

**Что**: вы работаете командой через разные сессии. Задачи в Orchestra. Каждое утро — разбор входящих сигналов.

**Настройка**:
```
/plugin install fpl-skills@ForgePlan-marketplace
/plugin install forgeplan-orchestra@ForgePlan-marketplace
/reload-plugins
```

**Утро каждый день**:
```
/smith                           # один вызов: читает forgeplan_health + поднимает память Hindsight + советует следующий шаг
# либо явный разбор Orchestra-входящих:
/session                         # Inbox Pattern: forgeplan health + сообщения Orchestra + изменения в git + разбор
/sync                            # двусторонняя синхронизация Forgeplan ↔ Orchestra (Статус ↔ Фаза)
# Берём задачу из синтеза inbox-а
/forge-cycle "<задача>"          # полный цикл как в сценарии 3
```

`/smith` дополняет `/session` — используй `/smith` когда нужен один ответ «что делать дальше»; используй `/session` когда нужен именно разбор входящих Orchestra.

Соответствие статусов:
- Orchestra `Backlog` ↔ Forgeplan `Shape`
- Orchestra `To Do` ↔ Forgeplan `Validate`
- Orchestra `Doing` ↔ Forgeplan `Code`
- Orchestra `Review` ↔ Forgeplan `Evidence`
- Orchestra `Done` ↔ Forgeplan `Done`

---

## Рекомендуемые наборы (по ролям)

| Роль | Плагины |
|---|---|
| 🟢 Соло-разработчик | `fpl-skills` + `forgeplan-workflow` |
| 🎨 Фронтенд | + `laws-of-ux` + `agents-domain` + `agents-canvas` |
| 🏛 Архитектор / тех-лид | + `fpf` + `agents-sparc` + `agents-pro` |
| 👥 Команда с Orchestra | + `forgeplan-orchestra` |
| 🏚 Унаследованный проект | + `forgeplan-brownfield-pack` + `agents-pro` |
| 🌙 Ночной прогон | Все перечисленные (полный стек) |

---

## См. также

- [SMITH-RU.md](SMITH-RU.md) — справка по мета-роутеру и bootstrap (`/smith`, `/smith-bootstrap`)
- [DEVELOPER-JOURNEY-RU.md](DEVELOPER-JOURNEY-RU.md) — повествовательное знакомство с 4 персонами
- [USAGE-GUIDE-RU.md](USAGE-GUIDE-RU.md) — справочник: команды, хуки, troubleshooting
- [METHODOLOGIES-RU.md](METHODOLOGIES-RU.md) — что встроено в forgeplan (BMAD, OpenSpec, ADI, F-G-R, DDR и т.д.) и что внешнее
- [ARCHITECTURE-RU.md](ARCHITECTURE-RU.md) — четырёхслойная ментальная модель
- [MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS-RU.md](MIGRATION-DEV-TOOLKIT-TO-FPL-SKILLS-RU.md) — переход с устаревшего dev-toolkit
- [TRACKER-INTEGRATION-RU.md](TRACKER-INTEGRATION-RU.md) — рецепты для Orchestra / GitHub / Linear / Jira
- [FORGEPLAN-WEB-RU.md](FORGEPLAN-WEB-RU.md) — браузерный просмотрщик графа артефактов с time-travel
