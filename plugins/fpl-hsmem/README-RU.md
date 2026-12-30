[English](README.md) | [Русский](README-RU.md)

# fpl-hsmem

> [!IMPORTANT]
> **3.7.0.** Конфигурация только проектная (`.hindsight.json`: обязательный `url`, `banks`, `defaultBank`, источник токена). Клиентский `BankGate` отказывает банкам вне allowlist или списка сервера, но это не серверная авторизация. `autoRetain`/`autoRecall` по умолчанию выключены. Требуется Hindsight API **>=0.10.2 и <0.11.0**: ленивый кэшируемый `/version` gate закрывает доступ до bank-запроса. `memory_retain_batch` остаётся read-only планировщиком; запись выполняет отдельно авторизованный оператор через `dist/enrich.mjs`, а digest доказывает только свежесть плана.

> Долговременная межсессионная память для Claude Code. Обёртка над [Hindsight](https://github.com/vectorize-io/hindsight): 28 MCP инструментов, 3 авто-хука, 10 вспомогательных skills и агент-куратор — Claude помнит контекст между сессиями, проектами и неделями работы.

Плагин инертен без проектного `.hindsight.json`. После opt-in ручные MCP-инструменты доступны по проектной политике; auto-recall и auto-retain начинают работать только после отдельного явного включения оператором.

> [!WARNING]
> Требует запущенный сервер [Hindsight](https://github.com/vectorize-io/hindsight). Простейший путь — Docker с провайдером `claude-code` (внешние LLM-ключи не нужны, для извлечения фактов используется твоя подписка Claude). См. [Быстрый старт](#быстрый-старт).

## Быстрый старт

Если используешь пример с `tokenFile`, заранее подготовь существующий файл внутри проекта
через хранилище учётных данных и исключи его из git. Для неаутентифицированного одноразового
локального сервера убери поле `tokenFile`; отсутствующий файл делает конфиг невалидным.

```bash
# 1. Установить плагин
/plugin install fpl-hsmem@ForgePlan-marketplace

# 2. Создать безопасную pilot-конфигурацию в проекте
cat > .hindsight.json <<'JSON'
{
  "url": "http://hindsight.example.internal:8888",
  "banks": ["team"],
  "defaultBank": "team",
  "tokenFile": ".secrets/hindsight.token",
  "autoRecall": false,
  "autoRetain": false,
  "allowTools": [
    "memory_recall", "memory_status", "memory_get_current_bank",
    "memory_list", "memory_get", "memory_operations",
    "mental_model_list", "mental_model_get", "directive_list",
    "bank_config_get", "document_list"
  ]
}
JSON

# 3. Перезапустить клиент и проверить
memory_get_current_bank
```

Полная настройка с нуля — Docker, установка плагина, первый bootstrap, первая mental model — см. [`GETTING-STARTED.md`](./GETTING-STARTED.md).

## Примеры использования

### Auto-recall в разговоре (только после явного `autoRecall: true`)

```
> Что мы решили про авторизацию на прошлой неделе?

[скрытый контекст вставлен хуком recall.js]
  - JWT RS256 вместо симметричного HS256 — security review NOTE-003
  - Ротация refresh-token раз в 7 дней (Orchestra ADR-012)
  - Service-to-service через mTLS, не через JWT

Мы остановились на JWT RS256 с ротацией refresh-token раз в 7 дней,
зафиксировано в ADR-012. Трафик между сервисами остаётся на mTLS —
JWT используется только для пользовательских сессий.
```

Пользователь никогда не видит блок `<hindsight_memories>` — но Claude его видит, и отвечает с полным контекстом.

### `/fpl-hsmem:hindsight-bootstrap` — подключить память к новому проекту

```
> /fpl-hsmem:hindsight-bootstrap

Bootstrap plan для bank "my-project":
  • set mission         "TypeScript API биллинга — фокус на технические
                         решения, изменения модели данных, deprecations."
  • ingest 4 documents  forge/prds/PRD-001-billing.md
                        forge/rfcs/RFC-002-stripe.md
                        forge/adrs/ADR-003-currency.md
                        docs/architecture.md
  • create 2 pages      "decisions-log" — синтезирует архитектурные решения
                        "tech-debt" — открытые пункты технического долга

Proceed? [y/n]
```

Однократная настройка нового bank — миссия, существующие артефакты, стартовые mental models.

### `/fpl-hsmem:mental-model` — управляемое создание страницы знаний

```
> /fpl-hsmem:mental-model

Существующие страницы в bank "my-project":
  decisions-log    | "Какие архитектурные решения и почему?"
  tech-debt        | "Какой технический долг мы обозначили?"

Предлагаемая новая страница:
  id:           billing-edge-cases
  source_query: "Какие необычные edge-кейсы биллинга мы обсуждали —
                 частичные возвраты, валютные несовпадения, диспуты?"

Живая страница — Hindsight автоматически перестраивает содержимое
после каждой консолидации. Контент появится через несколько циклов retain.

Создать? [y/n]
```

Валидирует source query, ловит дубли, объясняет жизненный цикл.

## Что внутри

### 28 MCP инструментов

| Группа | Инструменты |
|--------|-------------|
| **Базовая память** | `memory_retain`, `memory_retain_batch`, `memory_recall`, `memory_reflect`, `memory_status`, `memory_get_current_bank`, `memory_set_mission` |
| **Просмотр и исправление** | `memory_list`, `memory_get`, `memory_invalidate`, `memory_reconsolidate`, `memory_operations` |
| **Mental models** (живые страницы) | `mental_model_list`, `mental_model_get`, `mental_model_create`, `mental_model_update`, `mental_model_delete`, `mental_model_refresh`, `mental_model_clear` |
| **Директивы** (правила синтеза) | `directive_list`, `directive_create`, `directive_delete` |
| **Настройки банка** | `bank_config_get`, `bank_config_set` |
| **Документы** | `document_ingest`, `document_ingest_file`, `document_list`, `document_delete` |

Группа **просмотра и исправления** — то, что делает банк исправимым, а не
просто растущим. `memory_recall` ранжирует по смыслу и не умеет перечислять,
поэтому он никогда не выдаст идентификатор той самой неверной записи;
`memory_list` выдаст. `memory_invalidate` помечает факт неверным с названной
причиной и оставляет его читаемым — в отличие от переписывания, это
обратимо. `memory_reconsolidate` пересобирает выводы, которые на этом факте
стояли: без него «я же уже исправил» остаётся неправдой. `memory_operations` —
единственное место, где видно упавшую фоновую задачу: разговор, который так и
не стал памятью, снаружи выглядит точно так же, как ставший.

**Сознательно отсутствуют, в любой версии:** удаление банка, очистка всей
памяти, сброс настроек банка и переписывание текста факта. Первые три
уничтожают целиком; четвёртое — единственная необратимая правка одной записи,
а «пометить неверным и записать верное» приводит туда же, но обратимо.
`document_delete` существует по одной причине: это единственный способ убрать
из банка утёкший транскрипт. Он называет измеренный радиус поражения, требует
подтверждения человеком вне разговора и прямо отказывается в тех клиентах,
которые спросить не умеют.

### 3 авто-хука

| Хук | Триггер | Поведение |
|-----|---------|-----------|
| `recall.mjs` | UserPromptSubmit | При `autoRecall: true` выполняет recall и добавляет `additionalContext`; иначе молчит. |
| `retain.mjs` | Stop | При `autoRetain: true` сохраняет transcript после порога; иначе молчит. |
| `session-end.mjs` | SessionEnd | При `autoRetain: true` выполняет финальный retain; иначе молчит. |

### 10 skills

Описание каждого скилла двуязычное (EN + RU) с триггерами на обоих языках — он срабатывает на
русский запрос так же, как на английский. И каждый называет **ярус модели**, который нужен его
самому трудному шагу: ярус — это требование, а `opus`/`sonnet`/`haiku` — лишь имена Claude Code.

| Skill | Назначение | Ярус |
|-------|-----------|:----:|
| `/fpl-hsmem:memory-setup` | Осмотреть проект и предложить слои поиска и памяти — что каждый отвечает, чего не ответит никогда и что здесь ставить НЕ надо. Предлагает, не ставит. | B |
| `/fpl-hsmem:status` | Быстрая проверка здоровья + статистика bank + активные mental models. | C |
| `/fpl-hsmem:hindsight-bootstrap` | Однократная настройка нового bank — миссия, ingest существующих артефактов, создание стартовых mental models. | B |
| `/fpl-hsmem:mental-model` | Управляемое создание mental model с валидацией source query. | B |
| `/fpl-hsmem:hindsight-diagnose` | 6-шаговая диагностика (server, bank, content, hooks, config, opt-out). | C/B |
| `/fpl-hsmem:export-bank` | Markdown-снимок bank для бэкапа или аудита. | C |
| `/fpl-hsmem:correct-memory` | Исправить неверный факт, не уничтожая след: найти, пометить с причиной, записать верное целиком, пересобрать выводы, проверить, что задача завершилась. Вызывается осознанно — у него есть последствия. | B |
| `/fpl-hsmem:audit-bank` | Аудит только на чтение: включено ли маскирование секретов, сколько стоит один документ, что упало молча. Прогонять в первый же день нового банка. | C/B |
| `/fpl-hsmem:directives` | Правила, которым следует синтез. Стабильно кривой по форме ответ — это проблема правил, а не фактов. | B |
| `/fpl-hsmem:enrich` | Выжать из источников короткие пункты, проверить dry-run, затем передать отдельно авторизованному оператору CLI apply. Digest доказывает только свежесть, не право записи. | B/C |

### 1 агент

| Агент | Назначение |
|-------|-----------|
| `memory-curator` | Знает, как этим релеем полагается пользоваться: какой инструмент чтения отвечает на какой вопрос, как исправлять память, не уничтожая след, и чего трогать нельзя. По построению не имеет удаления документов, правки правил извлечения и настроек банка — это решения владельца, и у них нет отмены. |

### Регистрация runtime

| Runtime | Как | Хуки | Skills |
|---|---|---|---|
| **Claude Code plugin** | `/plugin install fpl-hsmem@ForgePlan-marketplace` | зарегистрированы, но default-off | включены |
| **Codex / OMP direct MCP** | один раз зарегистрировать `node /absolute/path/to/dist/index.mjs` в проектной конфигурации клиента | нет | нет |

Любой режим инертен без `.hindsight.json`. В одном runtime должна быть ровно одна регистрация:
нельзя одновременно ставить plugin и hand-wire тот же server. Direct-клиенту не нужен legacy
`HINDSIGHT_BANK_ID`: банк выбирают только `banks` + `defaultBank` из проектного файла.

## Сопутствующие плагины

| Плагин | Когда подключать |
|---|---|
| [`fpl-skills`](../fpl-skills/) | Workflow-skills — `/restore`, `/briefing`, `/research`. Auto-recall **дополняет** `/restore` для межсессионного контекста. |
| [`forgeplan-orchestra`](../forgeplan-orchestra/) | Multi-session координация — `/sync` артефактов в память через `document_ingest_file`. |
| [`forgeplan-workflow`](../forgeplan-workflow/) | `/forge-cycle` Step 0 вызывает `mental_model_get` чтобы заправить инженерные циклы синтезированным контекстом. |

## Документация

- [`GETTING-STARTED.md`](./GETTING-STARTED.md) — 10-минутный walkthrough с нуля
- [`USAGE.md`](./USAGE.md) — реальные use cases + интеграция с `fpl-skills` и артефактами forgeplan
- [`CONFIGURATION.md`](./CONFIGURATION.md) — полный справочник env-переменных, рецепты настройки для 3 режимов
- [`TROUBLESHOOTING.md`](./TROUBLESHOOTING.md) — диагностические рецепты для типичных проблем
- [`CHANGELOG.md`](./CHANGELOG.md) — история версий

## Авторство

Построено поверх [Hindsight](https://github.com/vectorize-io/hindsight) от vectorize-io. Реализует [Ruflo](https://ruflo.com/)-style outcome-feedback паттерн (NOTE-004). Структура плагина следует конвенциям флагмана [`fpl-skills`](../fpl-skills/).

## Лицензия

MIT
