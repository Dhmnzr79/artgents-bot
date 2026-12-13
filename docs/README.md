# Документация нынешнего бота

Начало работы на 13 декабря 2026 года. Сначала сверить ветку и HEAD.
Для нового чата достаточно этой страницы и источника по конкретному вопросу.

## Основное

1. [Продукт](PRODUCT.md) — для кого работаем и как оценивать пользу.
2. [Архитектура](CURRENT_ARCHITECTURE.md) и [статус](tasks/DEMO_D2_CURRENT_STATUS.md) — локальная версия, эксперимент и границы подтверждений по VPS.
3. [Журнал решений](tasks/DEMO_D2_PRODUCT_DECISIONS.md) и [идеи](IDEAS.md) — что согласовано и что ещё обсуждается.
4. [Запуск и Git](WORKFLOW_GIT.md) и [правила команды](../AGENTS.md).

## Материалы для разбора

[Full Context](tasks/FULL_CONTEXT_OPTIMIZATION.md) содержит декабрьские измерения и аудит.
[Каталог и форма](tasks/THREE_TABS_CATALOG_TASK.md) описывают работу с тремя вкладками.
[Передача прототипа](tasks/THREE_TABS_DEMOS_HANDOFF.md) и [обзор поведения](BOT_BEHAVIOR.md)
сохраняют контекст прежних этапов. Текущее поведение сверять по коду своей ветки.

## Для разработчиков и агентов

- [AGENTS](../AGENTS.md) и [Checker](WORKFLOW_CHECKER.md) — процесс исполнения.
- [Архитектура](CURRENT_ARCHITECTURE.md), [конфигурация](FLAGS_AND_STATUS.md),
  [маршрутизация](ROUTING_MAP.md), [release-тесты](TEST_SUITE_ARCHITECTURE.md).
- [Дорожная карта](tasks/DEMO_D2_DELIVERY_ROADMAP.md) — актуальная запись сверху.
  [Карточка чистки §60](tasks/DEMO_D2_INTERFACE_TASK.md) относится к октябрю.
  [назначение текущих task документов](tasks/README.md).
- [Execution Lock](tasks/DEMO_D2_EXECUTION_LOCK.md),
  [Target Contract §3](tasks/DEMO_D2_TARGET_CONTRACT.md),
  [Product Decisions](tasks/DEMO_D2_PRODUCT_DECISIONS.md) — сохраняемые protections
  и ответственность. Позднейшие явные решения владельца заменяют противоречащие
  старые записи; весь исторический текст не является действующей инструкцией.
- [Client pack authoring](CLIENT_PACK_AUTHORING.md) — данные клиента;
  чистка demo KB выполняется отдельно.

## История — не использовать для новых задач

[АРХИВ](archive/README.md): прежние architecture/config/status,19 old plans/audits,
one-call/patient-scope/hybrid и инциденты. Материалы сохранены для provenance,
не для восстановления отменённых контрактов или запуска старых тестов в release.
[Historical references](HISTORICAL_READERS.md) показывают оставшиеся связи
старых test/eval fixtures с документами. Эти материалы не включаются в release
по умолчанию. Некоторые historical probe readers ещё держат старые пути; такие документы
помечаются историческими. Остальные планы/аудиты и SIM/REC evidence ещё
классифицируются: не считать весь корпус уже очищенным.

Secret scan, deployment/security/PostgreSQL contracts и tenant/lead/privacy
защиты действуют. Архивирование не отменяет их. Клиентская база знаний
и документы для ответов пациентам не переносились этим этапом.

Старые карточки и прежние версии Interface/Roadmap сохранены в архиве.
[TECH_DEBT](TECH_DEBT.md) отражает состояние на октябрь 2026 года.
