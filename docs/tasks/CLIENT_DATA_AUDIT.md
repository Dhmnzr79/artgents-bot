# Клиентские данные Artgents. Что оставить, объединить и проверить

## 13 декабря 2026 · уточнение условий Демо после bf07710

Редактура содержания. Три варианта бюджета, план на дом и куратор относятся
только к имплантации. Высокая цена другой услуги сама по себе ничего из этого
не обещает. Условия собраны в разделе 02 V2. Старый документ консультации
сам по себе в запрос C2 не входит. Собственная лаборатория позволяет сократить
сроки и стоимость изготовления коронок, виниров и протезов.

### Проверка десяти коммерческих фактов

| Факт | Услуг | Решение |
|---|---:|---|
| free_implant_consult | 14 | Убраны три плана из общей акции. Сохранены имплантация и протезирование, срок и отдельная оплата КТ. |
| installment_12 | 14 | Сохранить срок и несовместимость со скидкой. В V2 есть порядок оформления. |
| implant_same_day_discount | 8 | Сохранить дату, предел скидки и условия оплаты. |
| implant_warranty | 6 | Сохранить сроки по маркам и условия бесплатной коррекции. В V2 есть порядок обращения. |
| tax_deduction | 22 | Сохранить подготовку документов и ограничения возврата. В V2 есть краткий повтор. |
| payment_stages | 14 | Общая фраза дублирует V2. Сохранить связь с предложениями, где предусмотрена поэтапная оплата. |
| fixed_price | 22 | Сохранить момент фиксации цены в договоре. V2 уточняет границы согласованного объёма. |
| sv_3d_diagnocat | 6 | Сохранить назначение технологии и привязки каталога услуг. |
| sv_aprf | 2 | Сохранить редкий факт и привязки каталога услуг. |
| professional_whitening_discount | 1 | Акция истекла 30 ноября. C2 передаёт архивный текст. Кандидат на исключение из активного контекста после отдельного решения по архиву. |

После правки V2 занимает 25 356 символов, системное сообщение C2 — 39 864.
В каталоге изменений нет. Проверка запроса подтверждает расположение фактов.
Поведение модели предстоит проверить отдельно на одинаковом возражении
«Дорого, хочу обсудить дома» после вопросов об имплантации, удалении и винирах.
При переходе с имплантации на удаление проверять, к какой услуге относится обещание.

## 13 декабря 2026 · редактура только Демо на базе bff4137

Упрощение клиентских данных по решению владельца. Раньше 22 профиля назначали
всем услугам блок вычета, шести — также гарантию. Убираем эти назначения и
пакеты в Демо. Справочник фактов хранит условия для консультации. У виджета
исчезает причина показывать универсальное сопровождение. Сохраняем профиль
кнопок classic, правила несовместимости, цену и детали предложения. Убираем
прежние сценарии усиления из marketing.yaml Демо. Ответственность за смысл
у модели, за показ применимых акций и точную цену у кода по §3 целевого контракта.
Общий механизм, НикаДент и VPS вне изменений. Ниже сохраняется исходная ревизия.

### Результат локальной проверки

В 33 вариантах предложений Демо на 13 декабря исчезли 47 вставок. Если в
исходном каталоге убрать только секции benefits и исключить из сравнения
версию каталога, содержимое совпадает целиком. Сохранилась 41 секция акций.
В НикаДент все 26 вставок и 22 секции акций на месте, содержимое совпало.
Ссылки на материалы обоих клиентов проверены без ошибок.

В Демо убраны заявления о рейтингах, наградах и количестве улыбок. Оставлены
три варианта плана, возможность забрать план домой, своя лаборатория, куратор,
условия оплаты, вычета и гарантий. Число вариантов плана сохранено в V2
независимо от срока акции на бесплатную консультацию.

V2 без завершающих пробельных символов сократилась с 25 900 до 25 273 символов.
Системное сообщение C2 на дату проверки сократилось с 40 758 до 39 826 символов.
Это замер текста без истории и вопроса. Правила из marketing.yaml в этот запрос
и раньше не попадали. Стоимость и качество ответов без живой модели не измерялись.

В четырёх целевых файлах прошли 103 теста. Ещё в трёх файлах прошли 23 теста,
66 упали. Все 66 имён есть среди 71 падения на bff4137. Обновлены тестовые
данные для C2 и изоляции клиентов. Общий код не менялся.

### НикаДент · только предложения для согласования

В преимуществах можно убрать пояснение «Отзывы помогают познакомиться с опытом
пациентов и подходом врачей до первого визита» и общую фразу «Важно, чтобы
восстановленные зубы помогали есть, говорить и улыбаться». Сохранить оценки,
проверку посадки и приглашение на коррекцию. В гарантиях можно убрать вступление
про миф и «честную и обоснованную гарантию». Сохранить сроки, обязательства
и помощь после окончания гарантии. Карточки и настройки НикаДент оставить как есть.

## Исходная ревизия до редактуры

13 декабря 2026 · локальный код 4becd58 · Демо и НикаДент · только документация.
Это предложение для обсуждения. Изменения продукта, миграция и запуск модели не согласованы этим документом.

## Вывод для владельца

Основная лишняя работа возникает, когда одну договорённость приходится заново описывать для каталога, ответа, кнопки и прайса. Предлагаю выбрать одно место редактирования каждой договорённости. Разные способы показа останутся. Первым делом проверить на копии две правки — смену срока акции и изменение комплектации одной системы имплантации.

| Работа владельца | Сейчас | Цель и проверка |
|---|---|---|
| Изменить только сумму | Один файл предложения. В Демо для 12 предложений в нём же заданы суммы этапов | Сохранить одну правку в одном месте, сверить сумму этапов и карточку. Не округлять доли автоматически без правила клиники |
| Изменить описание All-on-4 сразу для трёх брендов Демо | Три одинаковых массива абзацев, плюс самостоятельные includes, excludes и этапы | Один общий текст для одинаковых вариантов, отдельные цены и явные различия. Проверить, что изменение одного бренда не меняет остальные |
| Продлить скидку Демо | Сверять active_until, текст факта, старую статью и баннер, при изменении области ещё и 17 ссылок из предложений | Одно условие со сроком и областью. Баннер, ответ и карточка используют одну дату. Проверить день до, последний день и день после |
| Подключить новую клинику | 114 и 101 отслеживаемый файл у двух примеров. Число файлов не равно трудозатратам | Пять разделов заполнения ниже. Измерять время, число повторных вводов и ошибок на копии второй клиники. Нет замеров часов или подтверждения масштаба 50 клиник |

## Целевая организация

1. **Профиль.** Публичные контакты, филиалы, условия приёма, ограничения и согласованные альтернативы. Контакты показывает код. Не размножать телефоны в статьях.
2. **Знания.** Одобренный русский текст, преимущества через пользу, врачи, методы, ограничения, ссылки на реальные материалы. Технология может быть описана в тексте, если область применения сохранена. Пока не переносить APRF без проверки двух привязок.
3. **Услуги.** Один устойчивый ID, название, доступность, синонимы, варианты и правила выбора. Для каталога нужны раздел и порядок, для обзора цен — отдельный упорядоченный список предложений. Они ссылаются на те же услуги.
4. **Предложения и коммерческие условия.** Предложение владеет суммой, единицей, комплектацией, доплатами и этапами. Факт владеет смыслом льготы, применимостью, сроками и несовместимостью. Краткое и полное описание допустимы с разной детализацией. Видимость в карточке не означает право обещать льготу всем.
5. **Подключение.** Внешний вид, меню, разрешённые сайты, согласие, маршрут и лимиты. Данные доставки и секреты остаются закрытыми. История пациента не входит в справочник.

Это разделы работы редактора. Объединять всё в один файл, создавать новый редактор, дополнительный классификатор или второй конвейер данных не предлагается.

**Независимая позиция.** Product Advisor (Astra High, новый контекст без истории) предложил обслуживать единый проверенный комплект клиники и испытать его на второй клинике. Я предлагал получать оба каталога из одной записи услуги. Проверка уточнила границу. В НикаДент All-on-4 находится в разделе имплантации виджета и сразу в трёх ценовых направлениях. Оставляем общую сущность, два порядка показа. Сначала предлагаю проверить существующие копии данных без запуска НикаДент через C2. Для этого клиента C2 сейчас закрыт. Оснований обещать рост конверсии нет.

## Как считали

Из Git взяты 215 путей, включая пустой md/.gitkeep в Демо. Архив пользователя не включён. Подробный перечень ниже. Для каждого клиента офлайн вызваны load_d2_tenant_snapshot, build_d2_model_view и build_widget_catalog на 13.12.2026. Системные сообщения получены через build_d2_d1r_messages и только для Демо через demo_c2.messages. Вспомогательный пользовательский блок не измерялся. Сравнения сделаны на локальных данных без обращений к API.

| Показатель | Демо | НикаДент |
|---|---:|---:|
| Файлы в снимке D2 | 106 | 94 |
| Статьи в md / привязаны к услугам напрямую, уникальных | 61 / 22 | 57 / 27 |
| Синонимы в статьях / в услугах без вариантов | 246 / 114 | 141 / 91 |
| Активные / отключённые услуги | 22 / 1 | 27 / 7 |
| Предложения с точной ценой / от / без публичной суммы | 15 / 17 / 1 | 12 / 9 / 5 |
| Факты / связи allowed_service_ids / записи fact_refs | 10 / 109 / 170 | 3 / 68 / 1 |
| Профили сопровождения / с непустыми price_detail_ids | 22 / 1 | 27 / 0 |
| Подготовленные непустые описания / уникальные массивы абзацев | 32 / 23 | 12 / 10 |
| Полный корпус стандартного D2 с границами, символов | 94 665 | 89 957 |
| Системное сообщение обычного D2, символов | 122 163 | 112 962 |
| Системное сообщение C2, символов | 40 758 | Не применяется |

Контекст стандартного запроса дополнительно включает инструмент (3 021 символ компактного JSON самой схемы), пользовательский блок, параметры и транспорт. Сравнивать только размер системных сообщений как экономию на диалоге нельзя. В C2 V2 занимает 25 900 символов после rstrip, услуги 3 948, факты 6 176, направления 1 146. Остальное — инструкции, политики, бренды, дата и разделители. Ветка обычной генерации отличается от известных задач и повторного завершения после инструмента.

### Что реально сломалось в эксперименте

По очереди подменяли только результат _read_set в памяти, заново строили снимок, модель, проверяли validate_d2_authored_content_refs и каталог. Сравнение по каждой записи services целиком, без catalog_version. Изменение любого из этих файлов меняет отпечаток снимка. Даже при равном содержимом нужен контроль старых выборов формы и истории. Это не проверка всех ходов чата.

| Вмешательство | Изменённые записи каталога Демо / НикаДент | Системный текст | Вывод |
|---|---|---|---|
| Исключить price_microfacts.yaml Демо и пустой family_prices.json НикаДент | 0 / 0 | Совпадает | Первыми проверить удаление с учётом прочих загрузчиков |
| Обнулить fact_refs во всех предложениях | 0 / 0 | Совпадает | Кандидат на снятие 171 привязки после проверки иных потребителей |
| Убрать d2_commercial.json | 22 / 22 | Совпадает | Теряются части карточек. Сначала заменить источник пакетов и проверить доступность кнопок |
| Очистить includes и excludes только при наличии готовых абзацев | 21 / 5 | Совпадает | Меняется полезная нагрузка, даже если внешне карточка похожа. Важны ответы на уточнения |
| Убрать все старые md | widget_page_topic_invalid у обоих | Сборка прервана | Темы входных страниц зависят от метаданных. Другие зависимости перечислены ниже |
| Очистить service_subtitles | widget_catalog_invalid у обоих | Сборка прервана | Скрытые подписи участвуют в проверке и поиске |
| Оставить только статьи, указанные в content_ref услуг | policy_text_document_missing у обоих | Сборка прервана | У правил клиники свои обязательные ссылки |
| Очистить followups предложений | 0 / 0 | Совпадает | Это не тест старых кнопок чата. Их разрешение зависит от followups |
| Убрать блоки required_conditions_metadata со статусом complete и пустым списком | 0 / 0 | Совпадает | Не доказано, что отсутствие блока означает подтверждённую полноту |
| Убрать cta_action, cta_key и suggest_h3 с повторной сериализацией заголовков YAML | 0 / 0 | Стандартный меняется, C2 Демо совпадает | Нужна проверка действий по документам. В эффект D2 входит и переформатирование |
| Убрать microfact_text из источника | commercial_promo_short_missing у обоих | Сборка прервана | Скрыть поле от модели и удалить его из данных — разные изменения |
| Убрать detail_ref из фактов | 0 / 1 | Меняется | В НикаДент меняется prosthetics_consultation. Общий документ услуги и акции служит признаком для подавления повтора в core/d2_commercial_plan.py |

У пяти услуг НикаДент без предложения список details пуст. Это pulpitis, periodontitis, ceramic_inlays, tooth_restoration и teeth_cleaning. Ещё пять ценовых записей имеют явный режим no_public_price. Для проверки пустой суммы нужен и третий случай — бесплатная консультация prosthetics_consultation с нулевой ценой и обязательной предварительной записью.

### Что можно выиграть

- **Сопровождение.** По два старых YAML на клиента и два файла из первого опыта вместе дают 6 файлов, 15 953 символа и 642 строки конфигурации. Условный переход 215 → 209 после отвязки читателей. При полном выводе из обращения ещё 61 статьи только Демо предел составил бы 148 путей до учёта замен. Это арифметика, не разрешение на удаление. Для НикаДент пока нет аналога V2.
- **Поля.** Удаление ключа fact_refs из 59 JSON убрало бы 4 011 символов компактной записи. Пять групп повторных массивов абзацев Демо и две НикаДент содержат 2 445 повторных символов JSON до цены ссылок. Не объединять разные услуги по случайному совпадению слов. В шести из шести направлений порядок service_ids совпал с первым вхождением услуг из offer_ids. Эту связь можно выводить при подготовке данных с сохранением порядка и контроля области.
- **Код.** Первый этап с перестановкой данных сам по себе даёт ноль гарантированно удаляемых строк Python. В contracts/response_schema.py:443–645 и 674–699 сосредоточено 229 строк схем старой стратегии и маркетинга, включая разделители. Это размер участка проверки, не обещанная экономия. Общие классы, полная загрузка пакета и другие клиенты остаются. Не оценивать удаление всего старого кода по названию модуля.
- **Токены.** Одна лишь очистка файлов выше экономит ноль токенов измеренного системного текста. Отдельная проба только на строке C2 без detail_ref (485 символов), microfact_text (385), render_mode (231) и offer_ids направлений (812) дала 38 845 вместо 40 758, минус 1 913 символов или 4,69%. При условных 2–3 символах на токен порядок величины 640–960 токенов, не замер токенизатором Qwen. Проверить смысл кратких условий, область действий и продолжения до принятия. Ни алиасы, ни исходные данные не изменены.
- **Виджет.** В компактном JSON всего каталога 121 749 / 88 340 символов. Без поля description было бы на 22 218 / 31 606 меньше. В static/widget/*.js прямого чтения description не найдено. Проверить другие потребители HTTP и контракт до исключения. Это объём передачи веб-странице, а не модели.

## Карта источников и рисков

Пути относятся к обоим клиентам, если не оговорено иное. Под «моделью» ниже понимается первичный системный текст. История, явный выбор и текст самого пациента могут добавлять сведения отдельно.

| Источник и значимые поля | Читатель и назначение | Что сделать и что может сломаться |
|---|---|---|
| md/*.md, doc_id, doc_type, topic, subtopic, aspect, aliases, тело и секции | core/d2_tenant_snapshot.py, d2_live_provider.py передают весь корпус обычному D2. Темы связывают документы, услуги и страницы. core/widget_catalog.py читает korotko или тело | В C2 основное чтение знаний идёт из V2. Прежде чем убирать статьи, отделить темы, проверки ссылок, материалы, ответы политик и описание каталога. Синонимы документов и поиска услуг имеют разные задачи |
| cta_action, cta_key, suggest_h3, video_key, сведения врачей | core/d2_snapshot_sources.py, tone и video_catalog. В core/d2_dialogue.py для C2 document_ui отключён. В стандартном D2 остаются кнопки документов | 60 / 41 статей с cta_key, 38 / 40 с suggest_h3. Не переносить автоматически в V2. Проверить известные действия и медиа, не терять сведения врачей |
| V2.md только Демо | core/demo_c2.py читает файл напрямую при создании сообщения | Вне _read_set и его fingerprint. Версия каталога не фиксирует редакцию V2. При проверках сохранять ревизию знаний вместе с ревизией кода |
| clinic_policies.yaml, contact, policies, service_alternatives, brand_alternatives, шаблоны | core/d2_tenant_snapshot.py строит правила для модели, проверяет text_ref. d2_snapshot_sources.py и d2_contacts_cta.py исполняют ограничения и контакты | Оставить единый профиль. V2 не заменяет проверку ссылок политик, филиалов, запретов, срочных контактов и разрешённых альтернатив |
| brand.yaml, widget_config.json | core/client_config_loader.py, widget.js. Имя, тема, аватар, меню, starterPrompts, welcomePromotion, pageMenus, режим дизайна | Не путать фирменный стиль с марками имплантов. Убрать независимый срок жизни баннера после определения правила показа. Тема страницы влияет на контекст, не определяет намерение |
| widget_integration.json, allowedOrigins | core/origin_guard.py, клиентский загрузчик | Сохранить отдельным серверным ограничением. Не передавать в знания |
| features.yaml и lead_config.yaml | core/d2_usage_limits.py, client_config_loader.py, lead_email.py, d2_booking_form.py. Лимиты, доставка, согласие, сохранение | Не затрагивать при чистке маркетинга. Названия старых переключателей сами по себе не доказывают использование. Нужна отдельная проверка каждого режима и отключённой доставки |
| tone.yaml и ui.yaml | d2_contacts_cta.py, d2_snapshot_sources.py, d2_offtopic.py. lead.cta_variants, default_consult, guided_menu, continuation_clarify, scope_nav, тексты вне темы | Сверить имена с widget_config. Отделить используемые подписи, согласие и служебные ответы от прежних меню до удаления |
| video_catalog.yaml Демо, doctor_catalog.json НикаДент | Видео связано с video_key. Каталог врачей читает core/target_runtime_client_context.py, в _read_set он не включён | Проверить живые привязки и старый контекст. Не удалять биографии, галереи или действия по совпадению имён |
| service_catalog.json | name, aliases, active, options дают модельный справочник и поиск. option_id, tab_label, selection, family, roles, service_value_ref и content_ref нужны для выбора, ссылок или проверок схемы | Одно имя и ID. Отсутствие предложения, отключённая услуга и отсутствие публичной цены могут требовать разных ответов. Не отождествлять поля выбора с текстом для модели |
| brand_catalog.json | Бренды, страна, синонимы. Модель и выбор допустимого предложения | Пустой справочник НикаДент оставляет согласованную схему. Наличие марки не означает доступность каждой услуги |
| d2_direction_prices.json | topic_id, service_ids, offer_ids входят в обе системы. introduction_text и unknown_extent_text остаются в коде. Проверка соответствия в d2_tenant_snapshot.py | Сначала убрать ручное дублирование состава направления. Не подменять согласованный набор вариантов всеми услугами раздела |
| widget_catalog.json | contracts/widget_catalog.py, core/widget_catalog.py и static/widget/catalog.js. sections, show_sections, unpriced_text, service_subtitles, offer_groups и порядок | Сохранить навигацию и поиск. Подпись скрыта в Aura, но участвует в поиске. Порядок цен и порядок списка независимы |
| pricebook/services/*.json | offer_id, service_id, active, brand_id, option_id, applies_to_extents, max_tooth_count и price определяют допустимость, сумму, from, единицу или approved_text. core/d2_price_offer.py формирует строку | Сохранить источник кода. 0 ₽ с записью в НикаДент не равно отсутствию цены. У пяти активных услуг НикаДент нет предложения. Не превращать их автоматически в отказ |
| package, required_conditions_metadata, payment_stages | label, price_scope_label, card_copy.scope и paragraphs, includes, excludes, этапы. static/widget/price_card.js, core/d2_published_offer_terms.py, response_plan_materialization.py | Краткая и полная форма нужны для разных ответов. 24 объекта обязательных условий сейчас без строк. Не убирать защиту для будущих условий. Все 12 сумм по этапам совпали с итогом |
| followups и price_detail_ids | core/response_plan_materialization.py:938–980 проверяет наличие данных, разрешение и историю показа | В Демо 26 записей followups при одном профиле с price_detail_ids. Не включать автоматически все кнопки по наличию данных. Различать разрешение кнопки и возможность ответить на вопрос текстом |
| pricebook/facts.json | Тексты, kind, active, active_until, allowed_service_ids, allowed_topics, исключения, incompatible_with, requested_display_policy, detail_ref. Каталог фактов попадает модели. core/d2_commercial_plan.py отбирает акции | Централизовать сроки и область. Сохранить явные исключения, несовместимость и краткую публичную формулировку. Не заменять полным рекламным текстом каждую карточку |
| fact_refs предложений | contracts/response_schema.py проверяет ссылки. Читают также target_context_scope_resolver.py и старые one_call-модули | Не считать первичным источником применимости. Проверить достижимость иных путей и валидацию вне D2 перед удалением |
| d2_commercial.json | price_booster_packages и also_list_packages связаны с service_profiles. incompatibility_groups объясняют сочетания опубликованных ID. d2_snapshot_sources.py передаёт их коду | Не попадает целиком в запрос C2. Заменить повторные назначения после сверки применимости. Сохранить отдельное решение о показе и условие несовместимости |
| marketing.yaml и clinic_strategy.yaml | _read_set явно исключает. core/response_schema_loader.py:228–244 требует для полной схемы, используемой scripts/lint_pricebook.py и core/target_client_data.py | Приоритеты, правила сценариев, усилители и старые CTA не управляют этим путём C2. Удаление сейчас ломает полную загрузку. Сначала определить судьбу её потребителей |
| price_microfacts.yaml Демо, family_prices.json НикаДент | Первый попадает в снимок, но загрузчик данных его не использует. Для второго _catalog_payload_from_texts подставляет пустые records при отсутствии | Кандидаты на отдельную проверку без изменения обязательных защит остальных клиентов |

## Контрольные ситуации перед решением

- Демо. В каталоге на 29 ноября, 13 декабря и 1 января 2027 число частей promotion по всем деталям составило 42, 41 и 0. В НикаДент во всех трёх случаях 22. Это число вхождений, не уникальных акций. В widget_config.json баннер Демо задан отдельной строкой без срока. Проверить виджет в момент окончания скидки. Дата на сервере сама по себе не обновляет уже открытую страницу.
- НикаДент. В профилях 27 назначений документов для вычета, в факте 24 услуги. Сверить emax_crowns, temporary_denture, denture_reline с клиникой. Отсутствие ID не является доказательством отказа. У пяти услуг без предложения уточнить ожидаемый показ.
- Сравнить выдачу чата, каталога и уточнений по одному зубу, всей челюсти, платной КТ, вычету, рассрочке без скидки, дням после окончания акций, чужим ссылкам и изменению версии формы. Сохранить точные суммы и исключения, отсутствие новых вызовов для каталога и клика по существующему варианту.
- Порядок обсуждения. Сначала согласовать источники и расхождения. Затем на изолированной копии проверить выведение пустых и старых файлов, факт без обратных ссылок, общие описания и смену акции. Только после этого обсуждать отказ от старых Markdown и сокращение C2. Действующий бот, VPS, цены и база на этом этапе не менялись.

## Приложение. Все 215 отслеживаемых путей

Срез 4becd58. Назначение, получатели, риск и рекомендация для каждого типа приведены в карте выше. Размеры файлов в символах после нормализации переводов строк. Имена полей перечислены без значений приватных настроек. Ссылки на статьи учитывают прямые связи услуг, вариантов и фактов. Отсутствие прямой ссылки не исключает включения в обычный Full Context, привязки через тему, политику или меню.

### Демо · 114 файлов

| Путь в clients/demo | Символов | В снимке D2 | Верхние поля или роль |
|---|---:|---|---|
| [V2.md](../../clients/demo/V2.md) | 25901 | нет | Текст только для C2 |
| [brand.yaml](../../clients/demo/brand.yaml) | 224 | нет | clinic_name, logo_url, logo_width, logo_height, avatar_url, colors |
| [clinic_policies.yaml](../../clients/demo/clinic_policies.yaml) | 1964 | да | contact, policies, service_alternatives, brand_alternatives, service_not_offered_template, hard_stop_template, spam_one_chance_template, spam_closed_template, manual_contact_template, manual_contact_urgent_suffix |
| [features.yaml](../../clients/demo/features.yaml) | 640 | нет | leads, admin, postgres_events, situation, price_symptom_consult, booking_date_defer, messaging, ingress, brand_money, verifier_gate |
| [lead_config.yaml](../../clients/demo/lead_config.yaml) | 126 | нет | delivery, success_message_key |
| [md/.gitkeep](../../clients/demo/md/.gitkeep) | 0 | нет | Пустой маркер Git |
| [target_response/brand_catalog.json](../../clients/demo/target_response/brand_catalog.json) | 516 | да | version, brands |
| [target_response/clinic_strategy.yaml](../../clients/demo/target_response/clinic_strategy.yaml) | 2070 | нет | version, default_max_options, default_service_priorities, default_offer_priorities, rules |
| [target_response/d2_commercial.json](../../clients/demo/target_response/d2_commercial.json) | 3134 | да | version, price_booster_packages, also_list_packages, service_profiles, incompatibility_groups |
| [target_response/d2_direction_prices.json](../../clients/demo/target_response/d2_direction_prices.json) | 2597 | да | version, directions |
| [target_response/marketing.yaml](../../clients/demo/target_response/marketing.yaml) | 10707 | нет | version, limits, priority_service_promos, promotion_overview, initial_commercial_blocks, ordered_amplifier_refs, service_automatic_commercial, scenario_rules, cta_contexts |
| [target_response/price_microfacts.yaml](../../clients/demo/target_response/price_microfacts.yaml) | 1039 | да | version, services |
| [target_response/pricebook/facts.json](../../clients/demo/target_response/pricebook/facts.json) | 9039 | да | tax_deduction, installment_12, free_implant_consult, implant_warranty, implant_same_day_discount, professional_whitening_discount, payment_stages, fixed_price, sv_3d_diagnocat, sv_aprf |
| [target_response/service_catalog.json](../../clients/demo/target_response/service_catalog.json) | 13340 | да | tomography, professional_whitening, classic, one_stage, all_on_4, all_on_6, temporary_teeth, implant_supported_prosthetics, caries, pulpitis, teeth_treatment, tooth_extraction, periodontitis, braces, aligners, bone_graft, veneers, zirconia_crowns, clasp_dentures, sinus_lift, zygomatic_implants, pterygoid_implants, removable_dentures |
| [target_response/widget_catalog.json](../../clients/demo/target_response/widget_catalog.json) | 3283 | да | version, client_id, unpriced_text, sections, label, service_subtitles, show_sections, offer_groups |
| [tone.yaml](../../clients/demo/tone.yaml) | 3194 | да | bot_name, online_label, lead, situation, guided_menu, continuation, fallback |
| [ui.yaml](../../clients/demo/ui.yaml) | 2276 | да | guided_menu, continuation_clarify, fallback_menu, price_symptom_consult, messaging, scope_nav, stage_nav |
| [video_catalog.yaml](../../clients/demo/video_catalog.yaml) | 228 | да | videos |
| [widget_config.json](../../clients/demo/widget_config.json) | 2967 | да | schemaVersion, botName, onlineLabel, launcherSubtitle, launcherCtaLabel, launcherTeaser, demoLauncher, welcomeText, videoAspect, welcomePromotion, starterPrompts, pageMenus, design |
| [widget_integration.json](../../clients/demo/widget_integration.json) | 319 | нет | schemaVersion, allowedOrigins |

#### Статьи в md

Кнопки — ключ CTA и число записей suggest_h3. Все статьи входят в стандартный корпус. В C2 Демо их роль проверяется отдельно от V2.

| Имя | Тип и тема | Услуги и факты | Кнопки | Алиасы |
|---|---|---|---|---:|
| [clinic__info__advantages.md](../../clients/demo/md/clinic__info__advantages.md) | info · clinic | — | booking / 0 | 4 |
| [clinic__info__consultation.md](../../clients/demo/md/clinic__info__consultation.md) | info · clinic | — | booking / 0 | 7 |
| [clinic__info__contacts.md](../../clients/demo/md/clinic__info__contacts.md) | contacts · clinic | — | callback / 0 | 6 |
| [clinic__info__first_visit.md](../../clients/demo/md/clinic__info__first_visit.md) | info · clinic | — | booking / 2 | 1 |
| [clinic__info__payment_terms.md](../../clients/demo/md/clinic__info__payment_terms.md) | info · clinic | tax_deduction, installment_12, payment_stages, fixed_price | callback / 0 | 9 |
| [clinic__info__policies.md](../../clients/demo/md/clinic__info__policies.md) | info · clinic | — | callback / 0 | 4 |
| [clinic__info__promo__free_implant_consult.md](../../clients/demo/md/clinic__info__promo__free_implant_consult.md) | info · clinic | free_implant_consult | booking / 0 | 2 |
| [clinic__info__promo__implant_same_day_discount.md](../../clients/demo/md/clinic__info__promo__implant_same_day_discount.md) | info · clinic | implant_same_day_discount | booking / 0 | 3 |
| [clinic__info__promo__professional_whitening_discount.md](../../clients/demo/md/clinic__info__promo__professional_whitening_discount.md) | info · clinic | professional_whitening_discount | booking / 0 | 3 |
| [clinic__info__results.md](../../clients/demo/md/clinic__info__results.md) | info · clinic | — | — / 1 | 2 |
| [clinic__info__technology.md](../../clients/demo/md/clinic__info__technology.md) | info · clinic | — | booking / 2 | 7 |
| [clinic__info__warranty.md](../../clients/demo/md/clinic__info__warranty.md) | info · clinic | implant_warranty | booking / 2 | 2 |
| [comparison__all_on_4_vs_all_on_6.md](../../clients/demo/md/comparison__all_on_4_vs_all_on_6.md) | comparison · implantation | — | consult / 3 | 6 |
| [comparison__bone_graft_vs_all_on_4.md](../../clients/demo/md/comparison__bone_graft_vs_all_on_4.md) | comparison · implantation | — | consult / 3 | 3 |
| [comparison__bugel_prosthesis_vs_fixed_bridge.md](../../clients/demo/md/comparison__bugel_prosthesis_vs_fixed_bridge.md) | comparison · prosthetics | — | consult / 3 | 5 |
| [comparison__classic_vs_one_stage.md](../../clients/demo/md/comparison__classic_vs_one_stage.md) | comparison · implantation | — | consult / 3 | 4 |
| [comparison__implant_vs_bridge.md](../../clients/demo/md/comparison__implant_vs_bridge.md) | comparison · implantation | — | consult / 3 | 2 |
| [diagnostics__service__tomography.md](../../clients/demo/md/diagnostics__service__tomography.md) | service · diagnostics | tomography | plan / 0 | 3 |
| [doctors__doctor__fedorova.md](../../clients/demo/md/doctors__doctor__fedorova.md) | doctor · doctors | — | doctor / 0 | 4 |
| [doctors__doctor__grigoriev.md](../../clients/demo/md/doctors__doctor__grigoriev.md) | doctor · doctors | — | doctor / 0 | 3 |
| [doctors__doctor__kuznetsov.md](../../clients/demo/md/doctors__doctor__kuznetsov.md) | doctor · doctors | — | doctor / 0 | 3 |
| [doctors__doctor__morozova.md](../../clients/demo/md/doctors__doctor__morozova.md) | doctor · doctors | — | doctor / 0 | 3 |
| [doctors__doctor__orlov.md](../../clients/demo/md/doctors__doctor__orlov.md) | doctor · doctors | — | doctor / 0 | 3 |
| [doctors__doctor__overview.md](../../clients/demo/md/doctors__doctor__overview.md) | doctor · doctors | — | booking / 0 | 4 |
| [doctors__doctor__volkov.md](../../clients/demo/md/doctors__doctor__volkov.md) | doctor · doctors | — | doctor / 0 | 4 |
| [extraction__service__tooth_extraction.md](../../clients/demo/md/extraction__service__tooth_extraction.md) | service · extraction | tooth_extraction | plan / 3 | 6 |
| [implantation__faq__cost.md](../../clients/demo/md/implantation__faq__cost.md) | faq · implantation | — | price / 1 | 6 |
| [implantation__faq__duration.md](../../clients/demo/md/implantation__faq__duration.md) | faq · implantation | — | consult / 2 | 5 |
| [implantation__faq__osseointegration.md](../../clients/demo/md/implantation__faq__osseointegration.md) | faq · implantation | — | consult / 3 | 4 |
| [implantation__faq__pain.md](../../clients/demo/md/implantation__faq__pain.md) | faq · implantation | — | consult / 3 | 3 |
| [implantation__faq__safety.md](../../clients/demo/md/implantation__faq__safety.md) | faq · implantation | — | consult / 0 | 2 |
| [implantation__faq__tooth_loss.md](../../clients/demo/md/implantation__faq__tooth_loss.md) | faq · implantation | — | consult / 0 | 3 |
| [implantation__faq__tooth_one_day.md](../../clients/demo/md/implantation__faq__tooth_one_day.md) | faq · implantation | — | consult / 0 | 4 |
| [implantation__faq__what_included.md](../../clients/demo/md/implantation__faq__what_included.md) | faq · implantation | — | price / 2 | 2 |
| [implantation__info__aftercare.md](../../clients/demo/md/implantation__info__aftercare.md) | info · implantation | — | consult / 2 | 3 |
| [implantation__info__contraindications.md](../../clients/demo/md/implantation__info__contraindications.md) | info · implantation | — | consult / 2 | 3 |
| [implantation__info__curator.md](../../clients/demo/md/implantation__info__curator.md) | info · implantation | — | booking / 0 | 4 |
| [implantation__info__implant_systems.md](../../clients/demo/md/implantation__info__implant_systems.md) | info · implantation | — | plan / 3 | 4 |
| [implantation__info__methods_overview.md](../../clients/demo/md/implantation__info__methods_overview.md) | info · implantation | — | plan / 0 | 4 |
| [implantation__info__steps.md](../../clients/demo/md/implantation__info__steps.md) | info · implantation | — | plan / 1 | 5 |
| [implantation__service__all_on_4.md](../../clients/demo/md/implantation__service__all_on_4.md) | service · implantation | all_on_4 | plan / 3 | 2 |
| [implantation__service__all_on_6.md](../../clients/demo/md/implantation__service__all_on_6.md) | service · implantation | all_on_6 | plan / 3 | 2 |
| [implantation__service__benefits.md](../../clients/demo/md/implantation__service__benefits.md) | service · implantation | — | plan / 0 | 1 |
| [implantation__service__bone_graft.md](../../clients/demo/md/implantation__service__bone_graft.md) | service · implantation | bone_graft | plan / 3 | 5 |
| [implantation__service__classic.md](../../clients/demo/md/implantation__service__classic.md) | service · implantation | classic | plan / 2 | 2 |
| [implantation__service__one_stage.md](../../clients/demo/md/implantation__service__one_stage.md) | service · implantation | one_stage | plan / 2 | 2 |
| [implantation__service__pterygoid_implants.md](../../clients/demo/md/implantation__service__pterygoid_implants.md) | service · implantation | pterygoid_implants | plan / 3 | 4 |
| [implantation__service__sinus_lift.md](../../clients/demo/md/implantation__service__sinus_lift.md) | service · implantation | sinus_lift | plan / 3 | 2 |
| [implantation__service__temporary_teeth.md](../../clients/demo/md/implantation__service__temporary_teeth.md) | service · implantation | temporary_teeth | plan / 2 | 6 |
| [implantation__service__zygomatic_implants.md](../../clients/demo/md/implantation__service__zygomatic_implants.md) | service · implantation | zygomatic_implants | plan / 3 | 7 |
| [orthodontics__service__aligners.md](../../clients/demo/md/orthodontics__service__aligners.md) | service · orthodontics | aligners | plan / 2 | 4 |
| [periodontology__service__periodontitis.md](../../clients/demo/md/periodontology__service__periodontitis.md) | service · periodontology | periodontitis | plan / 0 | 7 |
| [prosthetics__service__clasp_dentures.md](../../clients/demo/md/prosthetics__service__clasp_dentures.md) | service · prosthetics | clasp_dentures | plan / 2 | 4 |
| [prosthetics__service__implant_supported_prosthetics.md](../../clients/demo/md/prosthetics__service__implant_supported_prosthetics.md) | service · prosthetics | implant_supported_prosthetics | plan / 2 | 6 |
| [prosthetics__service__removable_dentures.md](../../clients/demo/md/prosthetics__service__removable_dentures.md) | service · prosthetics | removable_dentures | plan / 3 | 8 |
| [prosthetics__service__veneers.md](../../clients/demo/md/prosthetics__service__veneers.md) | service · prosthetics | veneers | plan / 2 | 2 |
| [prosthetics__service__zirconia_crowns.md](../../clients/demo/md/prosthetics__service__zirconia_crowns.md) | service · prosthetics | zirconia_crowns | plan / 2 | 6 |
| [treatment__service__caries.md](../../clients/demo/md/treatment__service__caries.md) | service · treatment | caries | plan / 0 | 7 |
| [treatment__service__pulpitis.md](../../clients/demo/md/treatment__service__pulpitis.md) | service · treatment | pulpitis | plan / 0 | 6 |
| [treatment__service__teeth_treatment.md](../../clients/demo/md/treatment__service__teeth_treatment.md) | service · treatment | teeth_treatment | plan / 1 | 3 |
| [whitening__service__teeth_whitening.md](../../clients/demo/md/whitening__service__teeth_whitening.md) | service · whitening | professional_whitening | plan / 3 | 5 |

#### Предложения в target_response/pricebook/services

Состав — число включений и исключений. Текст — число готовых абзацев или прочерк при отсутствии card_copy. Связи — число fact_refs и followups соответственно.

| Имя | Услуга | Режим | Текст | Состав | Этапы | Связи |
|---|---|---|---:|---|---:|---|
| [aligners.default.json](../../clients/demo/target_response/pricebook/services/aligners.default.json) | aligners | from | 2 | 3 / 2 | 0 | 2 / 0 |
| [all_on_4.jaw.implantium.json](../../clients/demo/target_response/pricebook/services/all_on_4.jaw.implantium.json) | all_on_4 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [all_on_4.jaw.impro.json](../../clients/demo/target_response/pricebook/services/all_on_4.jaw.impro.json) | all_on_4 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [all_on_4.jaw.nobel.json](../../clients/demo/target_response/pricebook/services/all_on_4.jaw.nobel.json) | all_on_4 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [all_on_6.jaw.implantium.json](../../clients/demo/target_response/pricebook/services/all_on_6.jaw.implantium.json) | all_on_6 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [all_on_6.jaw.impro.json](../../clients/demo/target_response/pricebook/services/all_on_6.jaw.impro.json) | all_on_6 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [all_on_6.jaw.nobel.json](../../clients/demo/target_response/pricebook/services/all_on_6.jaw.nobel.json) | all_on_6 | fixed | 2 | 5 / 2 | 2 | 7 / 2 |
| [bone_graft.default.json](../../clients/demo/target_response/pricebook/services/bone_graft.default.json) | bone_graft | no_public_price | — | 0 / 0 | 0 | 6 / 0 |
| [caries.default.json](../../clients/demo/target_response/pricebook/services/caries.default.json) | caries | from | 2 | 4 / 2 | 0 | 2 / 0 |
| [clasp_dentures.default.json](../../clients/demo/target_response/pricebook/services/clasp_dentures.default.json) | clasp_dentures | from | 1 | 3 / 0 | 0 | 5 / 0 |
| [classic.one_tooth.implantium.json](../../clients/demo/target_response/pricebook/services/classic.one_tooth.implantium.json) | classic | fixed | 2 | 4 / 2 | 2 | 7 / 2 |
| [classic.one_tooth.impro.json](../../clients/demo/target_response/pricebook/services/classic.one_tooth.impro.json) | classic | fixed | 2 | 4 / 2 | 2 | 7 / 2 |
| [classic.one_tooth.nobel.json](../../clients/demo/target_response/pricebook/services/classic.one_tooth.nobel.json) | classic | fixed | 2 | 4 / 2 | 2 | 7 / 2 |
| [implant_supported_prosthetics.default.json](../../clients/demo/target_response/pricebook/services/implant_supported_prosthetics.default.json) | implant_supported_prosthetics | from | 2 | 2 / 2 | 0 | 5 / 0 |
| [one_stage.one_tooth.implantium.json](../../clients/demo/target_response/pricebook/services/one_stage.one_tooth.implantium.json) | one_stage | fixed | 2 | 5 / 3 | 2 | 7 / 2 |
| [one_stage.one_tooth.impro.json](../../clients/demo/target_response/pricebook/services/one_stage.one_tooth.impro.json) | one_stage | fixed | 2 | 5 / 3 | 2 | 7 / 2 |
| [one_stage.one_tooth.nobel.json](../../clients/demo/target_response/pricebook/services/one_stage.one_tooth.nobel.json) | one_stage | fixed | 2 | 5 / 3 | 2 | 7 / 2 |
| [periodontitis.default.json](../../clients/demo/target_response/pricebook/services/periodontitis.default.json) | periodontitis | from | 1 | 4 / 0 | 0 | 2 / 0 |
| [professional_whitening.default.json](../../clients/demo/target_response/pricebook/services/professional_whitening.default.json) | professional_whitening | from | 2 | 4 / 1 | 0 | 3 / 0 |
| [pterygoid_implants.default.json](../../clients/demo/target_response/pricebook/services/pterygoid_implants.default.json) | pterygoid_implants | from | 2 | 2 / 2 | 0 | 7 / 0 |
| [pulpitis.default.json](../../clients/demo/target_response/pricebook/services/pulpitis.default.json) | pulpitis | from | 2 | 3 / 1 | 0 | 2 / 0 |
| [removable_dentures.jaw.full.json](../../clients/demo/target_response/pricebook/services/removable_dentures.jaw.full.json) | removable_dentures | fixed | 2 | 3 / 1 | 0 | 5 / 0 |
| [removable_dentures.jaw.partial.json](../../clients/demo/target_response/pricebook/services/removable_dentures.jaw.partial.json) | removable_dentures | fixed | 2 | 3 / 1 | 0 | 5 / 0 |
| [sinus_lift.one_site.closed.json](../../clients/demo/target_response/pricebook/services/sinus_lift.one_site.closed.json) | sinus_lift | from | 3 | 4 / 3 | 0 | 6 / 1 |
| [sinus_lift.one_site.open.json](../../clients/demo/target_response/pricebook/services/sinus_lift.one_site.open.json) | sinus_lift | from | 3 | 4 / 3 | 0 | 6 / 1 |
| [teeth_treatment.default.json](../../clients/demo/target_response/pricebook/services/teeth_treatment.default.json) | teeth_treatment | from | 1 | 3 / 0 | 0 | 2 / 0 |
| [temporary_teeth.default.json](../../clients/demo/target_response/pricebook/services/temporary_teeth.default.json) | temporary_teeth | from | 2 | 3 / 3 | 0 | 5 / 0 |
| [tomography.default.json](../../clients/demo/target_response/pricebook/services/tomography.default.json) | tomography | fixed | 1 | 2 / 0 | 0 | 2 / 0 |
| [tooth_extraction.complex.json](../../clients/demo/target_response/pricebook/services/tooth_extraction.complex.json) | tooth_extraction | from | 1 | 4 / 0 | 0 | 2 / 0 |
| [tooth_extraction.default.json](../../clients/demo/target_response/pricebook/services/tooth_extraction.default.json) | tooth_extraction | from | 1 | 4 / 0 | 0 | 2 / 0 |
| [veneers.default.json](../../clients/demo/target_response/pricebook/services/veneers.default.json) | veneers | from | 2 | 4 / 1 | 0 | 5 / 0 |
| [zirconia_crowns.default.json](../../clients/demo/target_response/pricebook/services/zirconia_crowns.default.json) | zirconia_crowns | from | 2 | 2 / 1 | 0 | 5 / 0 |
| [zygomatic_implants.default.json](../../clients/demo/target_response/pricebook/services/zygomatic_implants.default.json) | zygomatic_implants | from | 2 | 3 / 3 | 0 | 7 / 0 |

#### Коммерческие связи

| ID | Тип | Услуг в allowed_service_ids | Предложений со ссылкой | Срок до |
|---|---|---:|---:|---|
| tax_deduction | benefit | 22 | 33 | — |
| installment_12 | payment | 14 | 24 | — |
| free_implant_consult | promo | 14 | 24 | 2026-12-31 |
| implant_warranty | warranty | 6 | 14 | — |
| implant_same_day_discount | promo | 8 | 17 | 2026-12-31 |
| professional_whitening_discount | promo | 1 | 1 | 2026-11-30 |
| payment_stages | payment | 14 | 24 | — |
| fixed_price | benefit | 22 | 33 | — |
| sv_3d_diagnocat | service_value | 6 | 0 | — |
| sv_aprf | service_value | 2 | 0 | — |

### НикаДент · 101 файл

| Путь в clients/nikadent | Символов | В снимке D2 | Верхние поля или роль |
|---|---:|---|---|
| [brand.yaml](../../clients/nikadent/brand.yaml) | 178 | нет | clinic_name, logo_url, logo_width, logo_height, avatar_url, colors |
| [clinic_policies.yaml](../../clients/nikadent/clinic_policies.yaml) | 1753 | да | contact, policies, service_alternatives, service_not_offered_template, hard_stop_template, manual_contact_template, manual_contact_urgent_suffix |
| [doctor_catalog.json](../../clients/nikadent/doctor_catalog.json) | 1501 | нет | doctors |
| [features.yaml](../../clients/nikadent/features.yaml) | 431 | нет | leads, admin, postgres_events, ingress, usage_limits |
| [lead_config.yaml](../../clients/nikadent/lead_config.yaml) | 562 | нет | delivery, recipients, subject_template, store_in_postgres, success_message_key, consent |
| [target_response/brand_catalog.json](../../clients/nikadent/target_response/brand_catalog.json) | 35 | да | version, brands |
| [target_response/clinic_strategy.yaml](../../clients/nikadent/target_response/clinic_strategy.yaml) | 492 | нет | version, default_max_options, default_service_priorities, default_offer_priorities, rules |
| [target_response/d2_commercial.json](../../clients/nikadent/target_response/d2_commercial.json) | 3836 | да | version, client_id, price_booster_packages, also_list_packages, service_profiles, incompatibility_groups |
| [target_response/d2_direction_prices.json](../../clients/nikadent/target_response/d2_direction_prices.json) | 2273 | да | version, directions |
| [target_response/marketing.yaml](../../clients/nikadent/target_response/marketing.yaml) | 1609 | нет | version, limits, priority_service_promos, promotion_overview, initial_commercial_blocks, scenario_rules, cta_contexts |
| [target_response/pricebook/facts.json](../../clients/nikadent/target_response/pricebook/facts.json) | 3206 | да | free_orthopedic_consult, tax_deduction, work_warranty_1year |
| [target_response/pricebook/family_prices.json](../../clients/nikadent/target_response/pricebook/family_prices.json) | 36 | да | version, records |
| [target_response/service_catalog.json](../../clients/nikadent/target_response/service_catalog.json) | 14556 | да | caries, teeth_treatment, pulpitis, tooth_restoration, teeth_cleaning, periodontitis, tooth_extraction, classic, one_stage, all_on_4, all_on_6, sinus_lift, bone_graft, metal_ceramic_crowns, zirconia_crowns, veneers, core_inlay, ceramic_inlays, prosthetics_consultation, removable_dentures, clasp_dentures, implant_supported_prosthetics, denture_repair, braces, aligners, professional_whitening, tomography, zygomatic_implants, pterygoid_implants, sedation, fixed_bridge, emax_crowns, temporary_denture, denture_reline |
| [target_response/widget_catalog.json](../../clients/nikadent/target_response/widget_catalog.json) | 3949 | да | version, client_id, unpriced_text, sections, label, service_subtitles, show_sections, offer_groups |
| [tone.yaml](../../clients/nikadent/tone.yaml) | 1478 | да | bot_name, lead, situation, guided_menu, continuation, fallback |
| [ui.yaml](../../clients/nikadent/ui.yaml) | 467 | да | guided_menu, continuation_clarify, fallback_menu |
| [widget_config.json](../../clients/nikadent/widget_config.json) | 3994 | да | schemaVersion, botName, onlineLabel, launcherSubtitle, launcherCtaLabel, launcherTeaser, demoLauncher, welcomeText, videoAspect, starterPrompts, welcomePromotion, pageMenus, launcherTagline, launcherTeaserText, design |
| [widget_integration.json](../../clients/nikadent/widget_integration.json) | 211 | нет | schemaVersion, allowedOrigins |

#### Статьи в md

Кнопки — ключ CTA и число записей suggest_h3. Все статьи входят в стандартный корпус. В C2 Демо их роль проверяется отдельно от V2.

| Имя | Тип и тема | Услуги и факты | Кнопки | Алиасы |
|---|---|---|---|---:|
| [clinic__info__advantages.md](../../clients/nikadent/md/clinic__info__advantages.md) | info · clinic | — | booking / 0 | 5 |
| [clinic__info__contacts.md](../../clients/nikadent/md/clinic__info__contacts.md) | contacts · clinic | — | callback / 0 | 7 |
| [clinic__info__first_visit.md](../../clients/nikadent/md/clinic__info__first_visit.md) | info · clinic | — | booking / 2 | 1 |
| [clinic__info__payment_terms.md](../../clients/nikadent/md/clinic__info__payment_terms.md) | info · clinic | tax_deduction | — / 0 | 0 |
| [clinic__info__policies.md](../../clients/nikadent/md/clinic__info__policies.md) | info · clinic | — | — / 0 | 0 |
| [clinic__info__promo__free_orthopedic_consult.md](../../clients/nikadent/md/clinic__info__promo__free_orthopedic_consult.md) | info · prosthetics | prosthetics_consultation, free_orthopedic_consult | plan / 1 | 3 |
| [clinic__info__warranty.md](../../clients/nikadent/md/clinic__info__warranty.md) | info · clinic | work_warranty_1year | booking / 2 | 4 |
| [comparison__all_on_4_vs_all_on_6.md](../../clients/nikadent/md/comparison__all_on_4_vs_all_on_6.md) | comparison · implantation | — | consult / 1 | 7 |
| [comparison__bone_graft_vs_all_on_4.md](../../clients/nikadent/md/comparison__bone_graft_vs_all_on_4.md) | comparison · implantation | — | consult / 1 | 4 |
| [comparison__bugel_prosthesis_vs_fixed_bridge.md](../../clients/nikadent/md/comparison__bugel_prosthesis_vs_fixed_bridge.md) | comparison · prosthetics | — | consult / 1 | 5 |
| [comparison__classic_vs_one_stage.md](../../clients/nikadent/md/comparison__classic_vs_one_stage.md) | comparison · implantation | — | consult / 2 | 4 |
| [comparison__implant_vs_bridge.md](../../clients/nikadent/md/comparison__implant_vs_bridge.md) | comparison · implantation | — | consult / 1 | 2 |
| [comparison__metal_ceramic_vs_zirconia.md](../../clients/nikadent/md/comparison__metal_ceramic_vs_zirconia.md) | comparison · prosthetics | — | consult / 1 | 2 |
| [doctors__doctor__danilov.md](../../clients/nikadent/md/doctors__doctor__danilov.md) | doctor · doctors | — | doctor / 0 | 2 |
| [doctors__doctor__gadzhimuradov.md](../../clients/nikadent/md/doctors__doctor__gadzhimuradov.md) | doctor · doctors | — | doctor / 0 | 2 |
| [doctors__doctor__kadiev.md](../../clients/nikadent/md/doctors__doctor__kadiev.md) | doctor · doctors | — | doctor / 0 | 2 |
| [doctors__doctor__kitasova.md](../../clients/nikadent/md/doctors__doctor__kitasova.md) | doctor · doctors | — | doctor / 0 | 2 |
| [doctors__doctor__lavrenov.md](../../clients/nikadent/md/doctors__doctor__lavrenov.md) | doctor · doctors | — | doctor / 0 | 2 |
| [doctors__doctor__overview.md](../../clients/nikadent/md/doctors__doctor__overview.md) | doctor · doctors | — | booking / 0 | 6 |
| [extraction__service__tooth_extraction.md](../../clients/nikadent/md/extraction__service__tooth_extraction.md) | service · surgery | tooth_extraction | — / 2 | 0 |
| [hygiene__service__teeth_cleaning.md](../../clients/nikadent/md/hygiene__service__teeth_cleaning.md) | service · therapy | teeth_cleaning | — / 0 | 0 |
| [implantation__faq__cost.md](../../clients/nikadent/md/implantation__faq__cost.md) | faq · implantation | — | price / 1 | 5 |
| [implantation__faq__duration.md](../../clients/nikadent/md/implantation__faq__duration.md) | faq · implantation | — | consult / 2 | 5 |
| [implantation__faq__osseointegration.md](../../clients/nikadent/md/implantation__faq__osseointegration.md) | faq · implantation | — | consult / 2 | 4 |
| [implantation__faq__pain.md](../../clients/nikadent/md/implantation__faq__pain.md) | faq · implantation | — | consult / 2 | 3 |
| [implantation__faq__safety.md](../../clients/nikadent/md/implantation__faq__safety.md) | faq · implantation | — | consult / 1 | 3 |
| [implantation__faq__tooth_loss.md](../../clients/nikadent/md/implantation__faq__tooth_loss.md) | faq · implantation | — | consult / 1 | 4 |
| [implantation__faq__tooth_one_day.md](../../clients/nikadent/md/implantation__faq__tooth_one_day.md) | faq · implantation | — | consult / 1 | 5 |
| [implantation__faq__what_included.md](../../clients/nikadent/md/implantation__faq__what_included.md) | faq · implantation | — | price / 2 | 2 |
| [implantation__info__aftercare.md](../../clients/nikadent/md/implantation__info__aftercare.md) | info · implantation | — | consult / 1 | 3 |
| [implantation__info__contraindications.md](../../clients/nikadent/md/implantation__info__contraindications.md) | info · implantation | — | consult / 2 | 3 |
| [implantation__info__methods_overview.md](../../clients/nikadent/md/implantation__info__methods_overview.md) | info · implantation | — | plan / 1 | 4 |
| [implantation__info__steps.md](../../clients/nikadent/md/implantation__info__steps.md) | info · implantation | — | plan / 1 | 4 |
| [implantation__service__all_on_4.md](../../clients/nikadent/md/implantation__service__all_on_4.md) | service · implantation | all_on_4 | plan / 2 | 3 |
| [implantation__service__all_on_6.md](../../clients/nikadent/md/implantation__service__all_on_6.md) | service · implantation | all_on_6 | plan / 2 | 3 |
| [implantation__service__bone_graft.md](../../clients/nikadent/md/implantation__service__bone_graft.md) | service · implantation | bone_graft | — / 2 | 0 |
| [implantation__service__classic.md](../../clients/nikadent/md/implantation__service__classic.md) | service · implantation | classic | — / 2 | 0 |
| [implantation__service__one_stage.md](../../clients/nikadent/md/implantation__service__one_stage.md) | service · implantation | one_stage | — / 2 | 0 |
| [implantation__service__sinus_lift.md](../../clients/nikadent/md/implantation__service__sinus_lift.md) | service · implantation | sinus_lift | — / 2 | 0 |
| [periodontology__service__periodontitis.md](../../clients/nikadent/md/periodontology__service__periodontitis.md) | service · periodontology | periodontitis | — / 1 | 0 |
| [prosthetics__service__ceramic_inlays.md](../../clients/nikadent/md/prosthetics__service__ceramic_inlays.md) | service · prosthetics | ceramic_inlays | — / 1 | 0 |
| [prosthetics__service__clasp_dentures.md](../../clients/nikadent/md/prosthetics__service__clasp_dentures.md) | service · prosthetics | clasp_dentures | plan / 2 | 5 |
| [prosthetics__service__core_inlay.md](../../clients/nikadent/md/prosthetics__service__core_inlay.md) | service · prosthetics | core_inlay | plan / 1 | 2 |
| [prosthetics__service__denture_reline.md](../../clients/nikadent/md/prosthetics__service__denture_reline.md) | service · prosthetics | denture_reline | consult / 0 | 0 |
| [prosthetics__service__denture_repair.md](../../clients/nikadent/md/prosthetics__service__denture_repair.md) | service · prosthetics | denture_repair | plan / 1 | 3 |
| [prosthetics__service__emax_crowns.md](../../clients/nikadent/md/prosthetics__service__emax_crowns.md) | service · prosthetics | emax_crowns | plan / 0 | 0 |
| [prosthetics__service__fixed_bridge.md](../../clients/nikadent/md/prosthetics__service__fixed_bridge.md) | service · prosthetics | fixed_bridge | plan / 2 | 6 |
| [prosthetics__service__implant_supported_prosthetics.md](../../clients/nikadent/md/prosthetics__service__implant_supported_prosthetics.md) | service · prosthetics | implant_supported_prosthetics | — / 2 | 0 |
| [prosthetics__service__metal_ceramic_crowns.md](../../clients/nikadent/md/prosthetics__service__metal_ceramic_crowns.md) | service · prosthetics | metal_ceramic_crowns | plan / 2 | 2 |
| [prosthetics__service__removable_dentures.md](../../clients/nikadent/md/prosthetics__service__removable_dentures.md) | service · prosthetics | removable_dentures | plan / 3 | 8 |
| [prosthetics__service__temporary_denture.md](../../clients/nikadent/md/prosthetics__service__temporary_denture.md) | service · prosthetics | temporary_denture | plan / 0 | 0 |
| [prosthetics__service__veneers.md](../../clients/nikadent/md/prosthetics__service__veneers.md) | service · prosthetics | veneers | — / 2 | 0 |
| [prosthetics__service__zirconia_crowns.md](../../clients/nikadent/md/prosthetics__service__zirconia_crowns.md) | service · prosthetics | zirconia_crowns | plan / 2 | 4 |
| [treatment__service__caries.md](../../clients/nikadent/md/treatment__service__caries.md) | service · therapy | caries | — / 0 | 0 |
| [treatment__service__pulpitis.md](../../clients/nikadent/md/treatment__service__pulpitis.md) | service · endodontics | pulpitis | — / 0 | 0 |
| [treatment__service__teeth_treatment.md](../../clients/nikadent/md/treatment__service__teeth_treatment.md) | service · therapy | teeth_treatment | — / 0 | 0 |
| [treatment__service__tooth_restoration.md](../../clients/nikadent/md/treatment__service__tooth_restoration.md) | service · therapy | tooth_restoration | — / 1 | 0 |

#### Предложения в target_response/pricebook/services

Состав — число включений и исключений. Текст — число готовых абзацев или прочерк при отсутствии card_copy. Связи — число fact_refs и followups соответственно.

| Имя | Услуга | Режим | Текст | Состав | Этапы | Связи |
|---|---|---|---:|---|---:|---|
| [all_on_4.default.json](../../clients/nikadent/target_response/pricebook/services/all_on_4.default.json) | all_on_4 | no_public_price | — | 0 / 0 | 0 | 0 / 0 |
| [all_on_6.default.json](../../clients/nikadent/target_response/pricebook/services/all_on_6.default.json) | all_on_6 | no_public_price | — | 0 / 0 | 0 | 0 / 0 |
| [bone_graft.default.json](../../clients/nikadent/target_response/pricebook/services/bone_graft.default.json) | bone_graft | from | 1 | 0 / 0 | 0 | 0 / 0 |
| [caries.default.json](../../clients/nikadent/target_response/pricebook/services/caries.default.json) | caries | from | 1 | 0 / 0 | 0 | 0 / 0 |
| [clasp_dentures.default.json](../../clients/nikadent/target_response/pricebook/services/clasp_dentures.default.json) | clasp_dentures | from | 1 | 0 / 0 | 0 | 0 / 0 |
| [classic.default.json](../../clients/nikadent/target_response/pricebook/services/classic.default.json) | classic | fixed | 1 | 1 / 1 | 0 | 0 / 0 |
| [core_inlay.default.json](../../clients/nikadent/target_response/pricebook/services/core_inlay.default.json) | core_inlay | from | 1 | 0 / 1 | 0 | 0 / 0 |
| [denture_reline.default.json](../../clients/nikadent/target_response/pricebook/services/denture_reline.default.json) | denture_reline | fixed | 1 | 0 / 0 | 0 | 0 / 0 |
| [denture_repair.default.json](../../clients/nikadent/target_response/pricebook/services/denture_repair.default.json) | denture_repair | fixed | 1 | 0 / 0 | 0 | 0 / 0 |
| [emax_crowns.default.json](../../clients/nikadent/target_response/pricebook/services/emax_crowns.default.json) | emax_crowns | from | — | 0 / 0 | 0 | 0 / 0 |
| [fixed_bridge.default.json](../../clients/nikadent/target_response/pricebook/services/fixed_bridge.default.json) | fixed_bridge | no_public_price | — | 0 / 0 | 0 | 0 / 0 |
| [implant_supported_prosthetics.crown.json](../../clients/nikadent/target_response/pricebook/services/implant_supported_prosthetics.crown.json) | implant_supported_prosthetics | from | 1 | 0 / 1 | 0 | 0 / 0 |
| [implant_supported_prosthetics.full_arch.json](../../clients/nikadent/target_response/pricebook/services/implant_supported_prosthetics.full_arch.json) | implant_supported_prosthetics | no_public_price | — | 0 / 0 | 0 | 0 / 0 |
| [metal_ceramic_crowns.default.json](../../clients/nikadent/target_response/pricebook/services/metal_ceramic_crowns.default.json) | metal_ceramic_crowns | fixed | — | 0 / 0 | 0 | 0 / 0 |
| [one_stage.default.json](../../clients/nikadent/target_response/pricebook/services/one_stage.default.json) | one_stage | fixed | 1 | 1 / 1 | 0 | 0 / 0 |
| [prosthetics_consultation.default.json](../../clients/nikadent/target_response/pricebook/services/prosthetics_consultation.default.json) | prosthetics_consultation | fixed | 2 | 4 / 0 | 0 | 1 / 0 |
| [removable_dentures.jaw.acry_free.json](../../clients/nikadent/target_response/pricebook/services/removable_dentures.jaw.acry_free.json) | removable_dentures | fixed | — | 0 / 0 | 0 | 0 / 0 |
| [removable_dentures.jaw.full.json](../../clients/nikadent/target_response/pricebook/services/removable_dentures.jaw.full.json) | removable_dentures | fixed | — | 0 / 0 | 0 | 0 / 0 |
| [removable_dentures.jaw.nylon.json](../../clients/nikadent/target_response/pricebook/services/removable_dentures.jaw.nylon.json) | removable_dentures | fixed | 0 | 0 / 0 | 0 | 0 / 0 |
| [removable_dentures.jaw.partial.json](../../clients/nikadent/target_response/pricebook/services/removable_dentures.jaw.partial.json) | removable_dentures | fixed | — | 0 / 0 | 0 | 0 / 0 |
| [sinus_lift.default.json](../../clients/nikadent/target_response/pricebook/services/sinus_lift.default.json) | sinus_lift | from | 1 | 0 / 0 | 0 | 0 / 0 |
| [teeth_treatment.default.json](../../clients/nikadent/target_response/pricebook/services/teeth_treatment.default.json) | teeth_treatment | no_public_price | — | 0 / 0 | 0 | 0 / 0 |
| [temporary_denture.default.json](../../clients/nikadent/target_response/pricebook/services/temporary_denture.default.json) | temporary_denture | fixed | 0 | 0 / 0 | 0 | 0 / 0 |
| [tooth_extraction.default.json](../../clients/nikadent/target_response/pricebook/services/tooth_extraction.default.json) | tooth_extraction | from | 1 | 0 / 0 | 0 | 0 / 0 |
| [veneers.default.json](../../clients/nikadent/target_response/pricebook/services/veneers.default.json) | veneers | fixed | — | 0 / 0 | 0 | 0 / 0 |
| [zirconia_crowns.default.json](../../clients/nikadent/target_response/pricebook/services/zirconia_crowns.default.json) | zirconia_crowns | from | — | 0 / 0 | 0 | 0 / 0 |

#### Коммерческие связи

| ID | Тип | Услуг в allowed_service_ids | Предложений со ссылкой | Срок до |
|---|---|---:|---:|---|
| free_orthopedic_consult | promo | 20 | 1 | — |
| tax_deduction | benefit | 24 | 0 | — |
| work_warranty_1year | warranty | 24 | 0 | — |
