# Аудит БД перед міграцією ocStore 3.0.3.7 → 3.0.4.1 / PHP 8.3

03.12.2026 · локальні середовища Legacy та Upgrade

## Джерела і межі

- **A** — розпакований `upstream/ocStore-3.0.3.7-uk-en(UkraineGlobal)/upload/install/opencart.sql`. Український варіант A-UK із ZIP `690887520_ocStore-3.0.3.7-uk(onlyforUkraine).zip` має ідентичну нормалізовану схему й краще відповідає набору мов Legacy. Порівняння A → B щодо схеми, налаштувань, Events і розширень від цього вибору однакове.
- **B** — MariaDB Legacy, Compose `ocstore_legacy`, `.env.legacy`, код 3.0.3.7.
- **C** — розпакований `upstream/ocStore-3.0.4.1-uk-en(UkraineGlobal)/upload/install/opencart.sql`, який читають штатні `install/model/install/install.php` та `install/model/upgrade/1000.php`. Додатковий `opencart_uk.sql` (C-UK) перевірено окремо.
- **D** — MariaDB Upgrade, Compose `ocstore_upgrade`, `.env.upgrade`, код 3.0.4.1 та контейнер PHP 8.3. Версію теми підтверджено і в коді, і в конфігурації БД. Попередню інвентаризацію Legacy та PHP-ризики див. у [бріфі](../briefs/2026-11-16-ocstore-upgrade-preaudit.md).

Для B і D перевірено окремі bind mounts MariaDB у `data/3.0.3.7` та `data/3.0.4.1`. Обидві БД — MariaDB 10.11.19 з дефолтом схеми `utf8mb4_general_ci` і `STRICT_TRANS_TABLES`, префікс `oc_`. Виконано SELECT у транзакціях READ ONLY, без запуску сторінок, інсталяторів, рефрешу OCMOD, імпорту SQL чи змін файлів магазинів. MyISAM не має транзакційного snapshot, тому агрегати відповідають моментам читання, а не єдиній точці відновлення.

DDL із `CREATE TABLE` зіставлено з `INFORMATION_SCHEMA.TABLES/COLUMNS/STATISTICS`. Враховано engine, collation, тип, NULL, default, extra, коментар, порядок спільних колонок, порядок і префікси колонок індексу, унікальність і тип індексу. `utf8` нормалізовано до MariaDB `utf8mb3`. Для DDL без явного COLLATE взято дефолт явно заданого charset у цьому стеку. Динамічні лічильники AUTO_INCREMENT не вважалися змінами схеми. Сторонніх представлень, FK, CHECK-обмежень, SQL-тригерів, процедур і серверних подій у метаданих B/D не виявлено. OpenCart Events — окремий прикладний реєстр.

Налаштування зіставлено за `(store_id, code, key)`, прапором `serialized` і тимчасовим хешем значення. Events — за `(code, trigger, action)` та статусом, порядком і кратністю. Extensions — за `(type, code)`, DB OCMOD — за `code`, версією, статусом та хешем XML. Інсталяційні ID порівнювалися окремо від логічної ідентичності пакетів. Значення налаштувань, секрети, клієнтські записи, дампи і XML із БД до звіту не включено. Точну кількість рядків прочитано через COUNT(*). SQL-дані A/C порівняно для реєстрів і налаштувань. Повний diff довідників та всіх seed-рядків залишився поза межами перевірки.

## Результати чотирьох порівнянь

У колонках і ключах пораховано зміни лише в спільних таблицях. Знак «−» означає відсутність у цілі порівняння. Знак «~» означає зміну визначення.

| Напрям | Таблиці +/− | Спільні таблиці зі змінами | Колонки +/−/~ | Ключі та індекси +/−/~ | Engine / collation таблиці |
|---|---:|---:|---:|---:|---:|
| A → C | 0 / 0 | 1 | 0 / 0 / 1 | 0 / 0 / 0 | 0 / 0 |
| A → B | 162 / 5 | 153 | 17 / 0 / 2 | 30 / 0 / 0 | 152 / 0 |
| C → D | 68 / 0 | 7 | 9 / 0 / 0 | 4 / 0 / 0 | 0 / 0 |
| B → D | 25 / 114 | 190 | 16 / 8 / 62 | 7 / 35 / 0 | 186 / 4 |

| Джерело | Таблиці | Колонки | Ключі / індекси | Налаштування | Extensions | Events, рядки / активні | OCMOD, рядки / активні |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 159 | 941 | 181 | 238 | 49 | 45 / 45 | 0 / 0 |
| B | 316 | 2 144 | 451 | 954 | 106 | 57 / 56 | 59 / 48 |
| C | 159 | 941 | 181 | 238 | 49 | 45 / 45 | 0 / 0 |
| D | 227 | 1 406 | 278 | 320 | 67 | 70 / 70 | 4 / 4 |

| Напрям | Settings +/−/~ | Extensions +/− | Events +/−/~ за ідентичністю | DB OCMOD +/−/~ |
|---|---:|---:|---:|---:|
| A → C | 9 / 9 / 2 | 1 / 1 | 0 / 0 / 0 | 0 / 0 / 0 |
| A → B | 740 / 24 / 47 | 63 / 6 | 24 / 12 / 0 | 59 / 0 / 0 |
| C → D | 90 / 8 / 12 | 18 / 0 | 23 / 0 / 0 | 4 / 0 / 0 |
| B → D | 42 / 676 / 79 | 7 / 46 | 18 / 7 / 2 | 1 / 56 / 2 |

D має 68 унікальних ідентичностей Events при 70 рядках. У B і D не знайдено дублікатів `(store_id, code, key)`, `(type, code)` чи невалідного JSON у `setting.value` із `serialized=1`. Усі 41 Legacy і 9 Upgrade екземплярів `oc_module` мають валідний JSON. Legacy має 96 записів `oc_extension_install` і 3 298 шляхів у `oc_extension_path` для 42 ID. Upgrade — 6 записів і 45 шляхів для 2 ID. Пакетний запис сам по собі не визначає конфігурацію чи наявність усіх таблиць. `oc_modification_backup` є в усіх схемах, 215 історичних рядків у B і 0 у D.

## Ядро ocStore

**A → C.** Єдина зміна DDL у штатних SQL — `oc_event.sort_order INT(3) NOT NULL DEFAULT 0` замість `INT(3) NOT NULL` без явного default. Обидва інсталятори описують 157 MyISAM і 2 InnoDB, усі з `utf8mb3_general_ci`. C-UK зберігає A-варіант `sort_order` без явного default. C-UK і A-UK мають тільки `uk-ua`, A/C — `uk-ua` та `en-gb`. У C реєстрація `dashboard/domovoy` і 9 пов’язаних ключів перейменовані на `domovyk`. Ще 2 змінені значення — `config_file_ext_allowed` і `config_file_mime_allowed`, причому C-UK має варіант списків з A. Початкові 45 Events однакові.

**Відхилення встановлених БД.** У B відсутні п’ять таблиць штатного Google Shopping та 12 Events цього компонента. У D п’ять таблиць і 12 Events є (джерело — C). Причина відсутності в B за поточними даними не встановлена. У B 287 InnoDB і 29 MyISAM, з них 6 таблиць у `utf8mb3_unicode_ci`. У D 25 InnoDB і 202 MyISAM, з них 12 у `utf8mb4_unicode_ci` (4 довідники Нової пошти та 8 таблиць OCT). У 186 спільних таблицях engine відрізняється в напрямі InnoDB → MyISAM. До затвердження цільового engine залишити транзакційні таблиці Legacy на InnoDB та оцінити сумісність окремо. Під час відновлення в MyISAM не можна покладатися на транзакційний rollback або лише `--single-transaction` для узгодженого backup. Індекси треба переносити за визначенням і потребою запитів, бо 35 індексів B відсутні в спільних таблицях D. Первинного ключа немає у 37 таблиць B і 11 таблиць D. Для повторюваного перенесення визначити логічні ключі, де PK відсутній.

**Штатний upgrade wizard.** У двох локальних релізах `install/model/upgrade/1000.php–1010.php` збігаються після нормалізації кінців рядків. Контролер послідовно викликає всі файли за номером кроку через `glob()`, без вибору плану за версією встановленої БД. `UPGRADE.md` описує маршрут із 2.x. Зафіксований A → C diff не обґрунтовує запуск усієї серії на B.

| Етап | Що робить і що врахувати |
|---|---|
| `1000` | Читає `CREATE TABLE` із `opencart.sql`, створює відсутні таблиці, для спільних застосовує engine/default charset, перепризначає визначення штатних колонок, знімає й додає ключі. Додаткові поля загалом лишає, але при відсутній очікуваній AUTO_INCREMENT колонці може перейменувати наявну. Зміна default charset таблиці сама по собі не перекодовує всі дані, а повторний `CHANGE` колонок може змінити їхні атрибути. Регулярний вираз і `ADD INDEX` не відтворюють повної семантики UNIQUE/префіксів індексів, а порожні default і нецитовані default обробляються неповно. DDL між кроками може лишити частково застосований стан. |
| `1001–1002` | Історичні перетворення адрес, custom fields, recurring, `setting.group → code`, тегів та опцій. `1002` перебудовує категорійні шляхи. Є гілки DROP для старих колонок, а перевірки виконуються щодо поточного стану. |
| `1003–1004` | `1003` перетворює PHP-масиви з префіксом `a:` у JSON для старих сутностей і дозволів. У двох гілках для custom fields замовлення читає `shipping_custom_field` замість відповідного джерела. `1004` має історичні переноси custom fields, поштових ключів, HTML-модулів і layout, видаляє застарілі сутності, зокрема реєстрацію `welcome`. |
| `1005–1006` | `1005` доповнює core-поля й індекси, заповнює порожні meta title, переписує `config_encryption` та деякі параметри debug. `1006` вимикає всі DB OCMOD, міняє старі коди мов і шляхи `data/ → catalog/` в зображеннях, описах і налаштуваннях. |
| `1007–1008` | Перенесення старих банерів, PayPal-полів і налаштувань default-теми. `1008` конвертує опції `image → radio`, додає історичні поля Event/OCMOD та записи dashboard за умовами. Перевірити семантику опцій і власний OCMOD зображень, якщо будь-яку операцію відтворювати окремо. |
| `1009–1010` | `1009` переносить старі affiliate-записи в customer і чистить старі таблиці та `event.date_added` за умовами. `1010` читає `url_alias` без перевірки існування і додає `seo_url` до магазину 0 та однієї мови без дедуплікації. `oc_url_alias` відсутня в A/B/C/D, а `oc_seo_url` у B вже заповнена. |

PHP-сумісність цих процедур у виконанні та результат їх запуску не тестувалися. Для цього кейсу потрібна явна міграція за перевіреним diff, зокрема перенесення дефолту Event і перейменування dashboard за потреби, а не запуск історичного набору.

## Шаблон OCTemplates ShowCase

- **Версії** — B `1.8`, D `2.8.0`. Контролер D байт-у-байт збігається з контролером розпакованого пакета 2.8.0. У B 40 таблиць `oc_oct_*`, у D 53. 33 таблиці спільні, 20 є лише в D, 7 лише в B. Серед спільних OCT-таблиць різницю engine зафіксовано окремо. Схема колонок збігається, а у D є додатковий індекс на `slideshow_id` у `oc_oct_slideshow_plus_image`. Це не підтверджує еквівалентність JSON налаштувань або поведінки модуля.
- **Доведене походження core-доповнень** — `category.oct_image`, `category.page_group_links`, `product.oct_stickers`, `review.reply` створює `admin/model/octemplates/main/oct_settings.php::installOCTFields()` ще з Legacy. Сюди ж належать `order.idx_order_status_date`, `order_history.order_status_lookup` з `ensureHistoryIndexExists()` і `order_product.product_id` з `update()`.
- **Нові групи таблиць** — кампанії, розмірні сітки, банери категорій/брендів, social login, auth rate limit, кеші stickers і bought together, короткі abandoned links. `install()` створює або ініціалізує відповідні групи й налаштування. `update()` змінює версію, права, встановлює ці таблиці через моделі, додає відсутні налаштування та перевстановлює Events. Багато процедур використовують `CREATE TABLE IF NOT EXISTS`, тому наявна таблиця старого формату сама від цього не зміниться.
- **Окремі інсталятори** — у D ще немає `oct_extra_tabs`, `oct_extra_tabs_description`, `oct_product_extra_tabs`, `oct_popup_call_phone`, `oct_popup_found_cheaper`, `oct_stock_notifier`, `oct_subscribe`. У B вони є. Серед них 2 258 зв’язків товарів і вкладок, 557 підписок, 159 заявок callback, 107 записів stock notifier. Моделі та контролери 2.8.0 створюють їх у процедурах встановлення відповідних функцій, деякі uninstall видаляють таблиці. Так само окремі процедури передбачають відсутні зараз `oct_abandoned_cart`, `oct_customer_otp*`, `oct_price_requests`, `oct_price_logs`, `oct_review_reminder` та `oct_sms_notify_log`. Відсутність таблиці в D є знімком готовності, з неї не слід виводити відсутність підтримки.
- **Руйнівні дії** — `octQuickStart()` очищає каталог, довідники, модулі, layouts, налаштування та OCT-таблиці перед демо-імпортом. `installShortAbandonedLink()` очищає `oct_abandoned_cart`, якщо вона є, а нової short-link таблиці ще немає. Збереження location/menu має власні сценарії видалення та повторного запису. Встановлення або оновлення теми перевіряти окремо до перенесення історичних таблиць.
- **Налаштування та посилання** — тема має 58/59 ключів у групі `theme_oct_showcase` B/D, 9 лише в D, 8 лише в B і 22 спільні зі зміненим значенням. Верстку й екземпляри модулів переносити разом з `oc_module`, `oc_layout_module`, `oc_layout_route`, банерами та ID мови/магазину, зберігши потрібні функції 2.8.0. B має 123 статті блогу, D — 0. Переносити весь комплект blog, категорії, зв’язки і SEO записи з тими самими ID. У D має залишитися актуальний набір Events теми (зокрема SMS, OTP і social), разом із перевіркою сумісності потрібних старих hooks. Старі маршрути ecommerce змінено з `getData/setData` на `getOctEcommerceData/setOctEcommerceData`.

## Сторонні модулі

| Компонент | Фактичний стан і наслідки для міграції |
|---|---|
| **OCFilter** | У B є 15 таблиць, 345 519 зв’язків фільтрів із товарами та 464 SEO-сторінки. `module_ocfilter_status=0`. У D є реєстрація і по два активних ідентичних Events `ocfilter_api` та `ocfilter_add_language`, таблиць і `module_ocfilter_status` немає. `controller/extension/module/ocfilter.php` має умовний `installDB()` при реєстрації та викликає його під час setup, якщо немає `ocfilter_setting`. `model/extension/module/ocfilter/setting.php` описує 15 таблиць і гілки 4.2/4.7 за ознаками старих таблиць, з перерахунком ID, `INSERT IGNORE`, перейменуванням або видаленням старих таблиць. Поточний B має сучасні назви `ocfilter_filter*`. Зіставити його з DDL модуля на копії, мігрувати сторінки й ручні зіставлення, кеші відновити; одноразово зареєструвати потрібні Events. |
| **Multistore** | П’ять таблиць спільні, `oc_order.multistore_id` створюється модулем. B має 71 269 товарно-складських зв’язків. Legacy-набір `order_warehouse`, `product*_warehouse` і `warehouse*`, відсутній у D, окремий від доведеного поточного набору Multistore. `model/extension/module/multistore.php::install()` видаляє та перестворює п’ять таблиць, потім безумовно додає `order.multistore_id`. Старе перетворення також містить жорсткий префікс `oc_` і видаляє старі поля. D містить тільки чотири мапінги статусів залишків проти 19 налаштувань B. Зберегти політику D `out_of_stock=5` після перенесення довідника. B вказує 7 («В наявності») і не має рядків stock status 5. Див. [історію виправлення](../history/multistore.md). |
| **Нова пошта** | Код D `4.1.2`. Чотири таблиці в D порожні. У B є 11 204 міста, 54 561 відділення, 25 регіонів і 22 записи references. D використовує `utf8mb4_unicode_ci` та має 16 додаткових обов’язкових полів відділень без default. `model/extension/shipping/novaposhta.php::creatTables()` створює довідники, додає `novaposhta_cn_number/ref`, якщо немає поля номера. `CREATE TABLE IF NOT EXISTS` не оновлює наявні старі колонки. Uninstall видаляє довідники. Історичні ТТН і поля замовлень перенести; довідники міст/відділень/регіонів заповнити штатним синком нової версії на копії, окремо зіставити references і секрети відправника, перевірити зв’язки за `Ref`. |
| **Mono / чеки** | Спільні `mono_transaction`, `mono_transaction_list` та `order_receipt_payment_info`. У B відповідно 975, 2 і 443 рядки, у D 0. `date_added` став NOT NULL без default, у B 106 NULL. Час відновлювати лише з підтвердженого джерела або зберегти допустимість NULL/архів, залежно від погодженого контракту. Поточна модель створює дві основні таблиці без `IF NOT EXISTS`, uninstall може видалити й спільні платіжні дані, а `writeApisData()` очищає `mono_transaction_list`. `monopay_invoice` (162 рядки) і `monopay_logs` є лише в B, автоматичну відповідність новій моделі не підтверджено. `order_receipt` у B порожня, модуль `receipt` у D не зареєстрований. У D немає Legacy Event `payment_mono` і DB OCMOD `mono_pay`, хоча розширення й пакет зареєстровані. |
| **Ukrcredits** | `order_ukrcredits` та `product_ukrcredits` спільні, у B 13 і 2 рядки, у D порожні. Контролер D `admin/controller/payment/ukrcredits.php` заявляє 1.4.5, має `CREATE TABLE IF NOT EXISTS` та умовно додає поля нових банків. D має 3 службові ключі `ukrcredits_runtime`, Legacy-платіжних налаштувань немає. Поточний PHP-loader обирає `uc83.php` для PHP ≥8.2, тоді як попередній Legacy-аудит зафіксував fatal на `uc71.php`. Наявність відповідної гілки підтверджена статично. Закодовану частину, авторизацію та фактичну оплату на PHP 8.3 не перевірено. |
| **SEO URL Generator PRO** | `seo_url_generator_redirects` є в обох БД, 15 рядків у B і 0 у D. `install()` створює таблицю та права, може увімкнути `config_seo_url` і `config_seo_pro`. У D є registry та схема, 14 Legacy-ключів модуля відсутні. Перенести 301, підтвердити формат і ліцензію нової версії у тестовому середовищі. Див. [історію](../history/seo-url-generator-pro.md). |
| **Branched Sitemap** | DB OCMOD 1.14.3 → 1.23.0. `model/extension/feed/branched_sitemap.php` інсталює складений `product_image.product_id_sort_order`, знімає старий індекс за ім’ям `sort_order` і додає `product_to_store.store_id`, якщо колонки немає в індексах. У D підтверджено складений індекс на таблиці зображень товарів. 21 ключ налаштувань B відсутній у D. |
| **Universal Import/Export Pro** | Пакет `3.7.1` зареєстрований у B і D. `admin/controller/module/universal_import.php::db_tables()` умовно додає `product.import_batch` і `category.code` в обох БД, `install()` дає route permissions. Перед увімкненням cron звірити сховища профілів і ресурсів поза БД. Див. [історію](../history/universal-import-export-pro.md). |
| **Simple / ShippingData / OCT Smart Checkout** | У B зареєстровано `simple`, є Simple-таблиці клієнтів, адрес і замовлень, 144 кошики `simple_cart`. У D цього набору немає, DB OCMOD `SD Simple checkout and registration` замінено на `SD Octemplates Smart Checkout`. `SD Admin` зберіг версію 1.7.0, але XML відрізняється. Потрібен мапінг custom fields і доставки, а для історії Simple — окреме читання або захищений архів. Повну відповідність записів Simple та OCT не підтверджено. |
| **1C/NeoSeo, HPMrr, SimplePars, UniXML, Remarketing, цінові правила** | Цільового набору таблиць у D немає. B має 50 800 `product_to_1c`, 20 532 `hpmrr_links`, 56 687 `pars_link`, 5 518 `remarketing_orders` і 14 423 `pricecontrol_data`. Зберегти 1C ID, мапи, налаштування та історичні таблиці; підключати після окремої перевірки цільового коду. Явно класифікувати кеші та похідні індекси перед їх перебудовою. Наявні vendor-процедури досліджено вибірково за релевантними точками. Повний план оновлення для цих відсутніх у D компонентів не підтверджено. |

Налаштування B, яких найбільше бракує в D, згруповані під `neoseo_exchange1c` (220), `remarketing` (115), `receipt` (34), `simple` (23), `feed_branched_sitemap` і `payment_mono_pay` (по 21), `module_hpmrr` (19). У D є тільки конфігураційні групи оплати COD і free checkout та доставки flat, хоча зареєстровані також Mono, LiqPay, Ukrcredits і Нова пошта. На checkout це слід трактувати як неповну готовність і перевіряти доступність методів за кожним сценарієм. Порівнювати способи також за кодами, збереженими в історичних замовленнях.

## Власні доопрацювання

- `order_product.original_price DECIMAL(15,4) NOT NULL DEFAULT 0` є лише в B. Чотири ненульові рядки. Legacy admin order-модель читає колонку явно. Переносити значення й залежний код разом, з перевіркою відображення історичних цін у замовленнях. Є запис пакета `add_original_price.ocmod.zip`.
- `product_description.short_description` має 5 непорожніх рядків, `layout_module.device` — 2 нестандартні значення. У D обох колонок немає. Legacy має реєстрацію модуля та DB OCMOD короткого опису. Для `device` підтверджено відхилення схеми, авторство не встановлено.
- `karat_social_customer` створює Legacy-процедура `admin/controller/extension/module/karat_google_login.php::install()`; `manufacturer_to_download` створює `brand_files`. Для social login 2.8.0 створює іншу таблицю `oct_customer_social`. До перенесення зовнішніх ідентичностей потрібен явний мапінг акаунтів і захист від дублювання. `karat_guest_state` має 1 820 427 записів, `karat_guest_cart` — 544. Зберігати резервну копію; рішення по активних кошиках, тимчасових токенах, гостьових сесіях і retention приймати за потрібною поведінкою. Повторна видача токенів і збереження бізнесового вмісту кошиків є окремими операціями.
- `cost`, `dn_id`, `unixml_feed` і `unixml_link` є лише в B. У всіх поточних товарах ці поля нульові або порожні. `dn_id` пов’язаний з кодом SimplePars, `unixml_*` відповідають групі UniXML за іменуванням; джерело створення колонок і призначення `cost` підлягають окремому підтвердженню. Відсутність значень зараз не підтверджує відсутність залежного коду.

## Невизначені зміни й перевірки перед переносом

- Функціональне призначення й власник `shift`, `manufacturer_catalog` та старої складської групи не встановлені лише за метаданими. Те саме стосується `customer.updated` і автора частини Legacy-індексів та масового переходу на InnoDB. Імена таблиць у додатку — технічні групи; позначки за іменами не доводять походження.
- `session.data` і `setting.value` у B мають `MEDIUMTEXT`, у D `TEXT`. Наразі значень понад 65 535 байтів немає в обох БД. Ширший контракт для налаштувань Legacy доцільно зберегти до перевірки майбутніх payload. Сесії переносити тільки за погодженим сценарієм.
- Із 114 таблиць, які є лише в B, **63 заповнені**. Для старих відсутніх модулів, похідних даних і закодованих процедур точну долю кожної таблиці підтвердити на ізольованій репетиції та з відповідальними за інтеграції.
- У B немає рядків історії чи позицій замовлень без відповідного `order_id`, але 466 позицій посилаються на відсутні товари. Такі історичні рядки зберігати разом з їхніми полями замовлення. Перевірки мають відрізняти наявну історичну розбіжність від нових втрат.
- У B 51 759 товарів, 680 категорій, 5 517 замовлень, 10 059 позицій, 9 851 запис історії, 137 клієнтів і 119 адрес. У D 19 товарів та 38 категорій, замовлень, клієнтів та адрес немає. `oc_seo_url` 52 197 / 210 рядків B/D. Усередині кожної БД немає дублікатів на (store, мова, keyword) серед непорожніх keyword, а також на (store, мова, query) серед усіх рядків. Це агрегати окремих баз. Міжбазові колізії демо ID та URL треба перевірити перед імпортом. Не додавати 210 D-рядків поверх B без перевірки того, на які сутності вони ведуть.
- У B активна тільки `uk-ua` (ID 1), у D також `en-gb` (ID 2). Усі 50 808 описів товарів і 5 517 замовлень B мають ID 1. У B є частина EN-перекладів довідників попри відсутність запису мови. Потрібно погодити, коли публікувати EN, перенести лише коректні переклади та не прив’язувати англомовні демо-описи D до каталогу B. В обох БД статуси замовлень 1 і 2 мають ту саму семантику, але default змінився з 2 («В обробці») на 1 («Очікування»). `config_zone_id` змінився з 3490 (Київ) на 3491 (Київська область). Для доставки, податків, cron і webhook ID перевіряти за фактичними довідниками та поведінкою.
- Обидві БД прочитані. Не виконувалася функціональна перевірка checkout, модулів, повторюваності процедури або остаточного набору таблиць після активації. Незалежного рев’ю не було.

## Events, OCMOD і реєстрація

У B → D відсутні 46 старих реєстрацій extensions, у тому числі Simple, NeoSeo Exchange1C, HPMrr, Filterit, JetCache, Remarketing, Karat Google Login/Persistent Customer, кілька OCT widget-модулів, доставки та правила сум. У D 7 нових щодо B реєстрацій, усі відтворюють базовий C, зокрема `advertise/google` і `dashboard/domovyk`. Реєстрації, дозволи `user_group`, екземпляри `module` і призначення в `layout_module` слід розглядати в одному плані. Історію інсталяцій B зберігати разом із backup. Реєстр D має відповідати фактичним файлам і версіям D, тому ID `extension_install_id` і зв’язки з `extension_path` та `modification` не копіювати позиційно.

У D 4 активні DB OCMOD, у B 48. Серед спільних ідентичностей XML/версія змінені в Branched Sitemap та SD Admin, Multistore має ту саму версію/статус/XML. D додає SD Octemplates Smart Checkout. Цільовий набір файлових overlays перевірено тільки в `system/` на верхньому рівні. У B 29 `*.ocmod.xml` і 5 `*.ocmod.xml_`, у D 21 і 0, спільних активних імен 18, з них 10 відрізняються за нормалізованим вмістом. Три нові XML — `UC_stickers_oct_showcase_theme_30`, `UC_oct_smartcheckout_v_04_2026_fix_30`, `oct_shippingdata_ttn`. Це інший зріз, ніж історична інвентаризація файлів. Повторний розбір усіх операцій search/replace не проводився. Матрицю відомих OCMOD-конфліктів див. у [попередньому аудиті](../briefs/2026-11-16-ocstore-upgrade-preaudit.md).

На тестовій копії звірити порядок виконання Events і результати складання OCMOD. Найбільше перетинів у checkout, обліку залишків, цінах, SeoPro, Twig і редагуванні замовлення. Зберегти актуальні Events 2.8.0, дедуплікувати OCFilter, додати лише потрібні відсутні Legacy-події після перевірки маршрутів на D. Статус Event у БД означає реєстрацію, функціональна перевірка має підтвердити виконання обробника і відсутність подвійних побічних ефектів.

## Рекомендований порядок міграції

1. **Зняти два незалежні узгоджені backups у дозволеному вікні.** Покрити таблиці MyISAM, мати ізольоване тестове відновлення обох snapshots і записати виміри до репетиції. Legacy зберегти як джерело бізнесових записів, Upgrade — як джерело цільових сумісних налаштувань, реєстрів і визначень. Окремо захистити секрети та клієнтські дані. Жодної операції з цього плану в межах аудиту не виконано.
2. **Для репетиції взяти копію B як основу даних, код D як ціль.** Зберегти первинні ідентифікатори товарів, категорій, клієнтів, замовлень, опцій, постачальників, банерів, медіа, SEO та зовнішніх інтеграцій. Підготувати контрольований DDL за diff. Додати необхідні C/D поля, потрібні індекси, набори модулів і таблиці OCT. Зберегти всі Legacy-таблиці й додаткові поля на першій репетиції. Для кожної несумісності задокументувати мапінг, перевірку даних та спосіб відновлення. До імпорту налаштувань/перенесення даних модулів перевірити їхні інсталятори на окремій чистій копії D.
3. **Злити довідники та бізнесові налаштування за стабільними ключами.** Тему 2.8.0, потрібні Events, OCMOD, права і специфічні цільові keys брати з D. Значення каталогу, SEO, документів, платежів, доставок, 1C та розкладок брати з B лише після звірки структури й ID; для середовищ розділити URL, пошту, API, ліцензії, cron та вебхуки. Масове копіювання `oc_setting` і числових ID з D може замінити робочі параметри чи прив’язати віджети до демо-сутностей. Погодити локаль, статуси замовлення/залишків і Київ проти області.
4. **Зберегти історію та підключати модулі по одному.** Окремі перетворення для Mono NULL-дат, довідників Нової пошти, формату Simple/OCT, OCFilter, Google Login і доступу до історичних оплат. Заблокувати під час репетиції реальні платежі, CRM/1C обмін, розсилки та зовнішні cron. Згенерувати потрібні похідні кеші й індекси після перенесення даних. Залишити ручну інвентаризацію архівних і невизначених таблиць як умову приймання.
5. **Приймання і відкат.** Звірити кількості, ID, контрольні суми узгоджених вибірок, суми та статуси замовлень, документи, історичні ціни, 301/SEO й існуючі осиротілі посилання. Перевірити storefront/admin, українські й погоджені англомовні маршрути, пошук і фільтри, checkout, реальні сценарії мультискладу на тестових даних, платіжні/доставкові sandbox, повернення, cron і 1C. Перевірити повтор запуску міграції й відновлення обох snapshots. До переключення визначити фінальний read-only період Legacy або механізм відтворення нових замовлень, інакше відкат після приймання продажів розділить історію між БД.

## Додаток. Детальний diff DDL та реєстрів

Переліки таблиць показують стан у відповідних джерелах. Число в дужках — COUNT(*) для B або D. Визначення колонок та індексів наведені для спільних таблиць. У підрозділах schema engine і collation таблиці згруповані за переходами, щоб не повторювати десятки ідентичних рядків. Поля з charset/collation позначені визначенням collation. У реєстрах наведено тільки імена, ознаки та групи.

### A → C

**Таблиці лише в цілі (0).**

Відсутні.

**Таблиці лише в джерелі (0).**

Відсутні.

**Колонки та індекси спільних таблиць.**

- `oc_event`
  - ~ поле `sort_order` int(3) NOT NULL → int(3) NOT NULL DEFAULT '0'

**Extensions.**

- + `dashboard` · `domovyk`
- − `dashboard` · `domovoy`

**Групи налаштувань.** Для доданих і відсутніх ключів наведено кількість у кожній групі. Для спільних змінених ключів подано назви. Групи прив’язані до ID магазину.

- Додані (9)
  - Магазин 0, `dashboard_domovyk` — `dashboard_domovyk_cron`, `dashboard_domovyk_danger_funtions`, `dashboard_domovyk_disk_free_space`, `dashboard_domovyk_free_space_status`, `dashboard_domovyk_sort_order`, `dashboard_domovyk_status`, `dashboard_domovyk_warning_funtions`, `dashboard_domovyk_width`.
  - Магазин 0, `domovyk` — `domovyk_folders_logs`.

- Відсутні (9)
  - Магазин 0, `dashboard_domovoy` — `dashboard_domovoy_cron`, `dashboard_domovoy_danger_funtions`, `dashboard_domovoy_disk_free_space`, `dashboard_domovoy_free_space_status`, `dashboard_domovoy_sort_order`, `dashboard_domovoy_status`, `dashboard_domovoy_warning_funtions`, `dashboard_domovoy_width`.
  - Магазин 0, `domovoy` — `domovoy_folders_logs`.

- Змінені спільні (2)
  - Магазин 0, `config` — `config_file_ext_allowed`, `config_file_mime_allowed`.

### A → B

**Таблиці лише в цілі (162).**

- Karat і Brand Files — `oc_karat_guest_cart` (544), `oc_karat_guest_state` (1 820 427), `oc_karat_guest_wishlist` (28), `oc_karat_remember_token` (43), `oc_karat_social_customer` (27), `oc_manufacturer_to_download` (46).
- ShowCase / OCT — `oc_oct_banner_plus` (4), `oc_oct_banner_plus_image` (7), `oc_oct_banner_plus_image_description` (7), `oc_oct_blogarticle` (123), `oc_oct_blogarticle_description` (123), `oc_oct_blogarticle_image` (0), `oc_oct_blogarticle_related` (232), `oc_oct_blogarticle_related_product` (361), `oc_oct_blogarticle_to_category` (127), `oc_oct_blogarticle_to_layout` (123), `oc_oct_blogarticle_to_store` (123), `oc_oct_blogcategory` (2), `oc_oct_blogcategory_description` (3), `oc_oct_blogcategory_path` (2), `oc_oct_blogcategory_to_layout` (2), `oc_oct_blogcategory_to_store` (2), `oc_oct_blogcomments` (0), `oc_oct_extra_tabs` (5), `oc_oct_extra_tabs_description` (5), `oc_oct_faq` (81), `oc_oct_location` (1), `oc_oct_menu` (1), `oc_oct_menu_description` (1), `oc_oct_menu_to_customer_group` (1), `oc_oct_menu_to_store` (1), `oc_oct_popup_call_phone` (159), `oc_oct_popup_found_cheaper` (0), `oc_oct_product_extra_tabs` (2 258), `oc_oct_product_image_by_option` (0), `oc_oct_slideshow_plus` (1), `oc_oct_slideshow_plus_image` (4), `oc_oct_slideshow_plus_image_description` (4), `oc_oct_slideshow_plus_product` (3), `oc_oct_sreview_reviews` (50), `oc_oct_sreview_reviews_vote` (147), `oc_oct_sreview_subject` (3), `oc_oct_sreview_subject_description` (3), `oc_oct_sreview_subject_to_store` (3), `oc_oct_stock_notifier` (107), `oc_oct_subscribe` (557).
- Інші / точна історія створення не встановлена — `oc_fraudlabspro` (0), `oc_google_base_category` (5 595), `oc_google_base_category_to_category` (2), `oc_manufacturer_catalog` (5), `oc_order_receipt` (0), `oc_order_warehouse` (0), `oc_product_image_neoseo_backup` (15 485), `oc_product_option_warehouse` (0), `oc_product_related_option_warehouse` (0), `oc_product_warehouse` (0), `oc_shift` (0), `oc_warehouse` (2), `oc_warehouse_description` (0), `oc_warehouse_to_store` (0).
- Сторонні модулі та інтеграції — `oc_address_simple_fields` (0), `oc_category_discount` (0), `oc_category_to_1c` (664), `oc_customer_group_discount` (0), `oc_customer_simple_fields` (0), `oc_customer_to_1c` (0), `oc_exchange_1c_new_products` (0), `oc_exchange_1c_order_status` (0), `oc_exchange_1c_status` (0), `oc_hpmrr_links` (20 532), `oc_hpmrr_product_index` (105), `oc_hpmrr_reviews_cache` (0), `oc_hpmrr_type` (9), `oc_hpmrr_type_details` (9), `oc_jetcache_product_cache` (0), `oc_loyalty_discount` (0), `oc_manufacturer_discount` (0), `oc_mono_transaction` (975), `oc_mono_transaction_list` (2), `oc_monopay_invoice` (162), `oc_monopay_logs` (1), `oc_multistore` (2), `oc_multistore_description` (2), `oc_multistore_to_store` (2), `oc_novaposhta_cities` (11 204), `oc_novaposhta_departments` (54 561), `oc_novaposhta_references` (22), `oc_novaposhta_regions` (25), `oc_ocfilter_attribute_cache` (345 519), `oc_ocfilter_cache` (0), `oc_ocfilter_filter` (81), `oc_ocfilter_filter_description` (81), `oc_ocfilter_filter_range_to_product` (0), `oc_ocfilter_filter_to_category` (3 285), `oc_ocfilter_filter_to_store` (81), `oc_ocfilter_filter_value` (8 990), `oc_ocfilter_filter_value_description` (33 174), `oc_ocfilter_filter_value_to_product` (345 519), `oc_ocfilter_page` (464), `oc_ocfilter_page_description` (464), `oc_ocfilter_page_to_layout` (0), `oc_ocfilter_page_to_store` (464), `oc_ocfilter_setting` (112), `oc_option_1c` (0), `oc_option_value_1c` (0), `oc_order_receipt_payment_info` (443), `oc_order_simple_fields` (3), `oc_order_to_1c` (0), `oc_order_ukrcredits` (13), `oc_ordertotal_discount` (3), `oc_pars` (1), `oc_pars_browser` (1), `oc_pars_createcsv` (3), `oc_pars_cron` (1), `oc_pars_cron_list` (0), `oc_pars_cron_tools` (0), `oc_pars_link` (56 687), `oc_pars_link_list` (0), `oc_pars_param` (5), `oc_pars_phpscripts` (0), `oc_pars_proxy_list` (0), `oc_pars_prsetup` (1), `oc_pars_replace` (2), `oc_pars_sen_link` (0), `oc_pars_setting` (1), `oc_pars_tools_pattern` (0), `oc_pars_xml` (1), `oc_pricecontrol_data` (14 423), `oc_prices_to_1c` (0), `oc_product_kit_1c` (0), `oc_product_option_to_1c` (0), `oc_product_option_value_to_multistore` (0), `oc_product_to_1c` (50 800), `oc_product_to_multistore` (71 269), `oc_product_ukrcredits` (2), `oc_property_1c` (2 491), `oc_property_value_1c` (0), `oc_remarketing_log` (0), `oc_remarketing_orders` (5 518), `oc_remarketing_taxonomy_en` (0), `oc_remarketing_taxonomy_ru` (0), `oc_seo_url_generator_redirects` (15), `oc_seofaq` (51), `oc_seofaq_description` (51), `oc_seofaq_to_category` (33), `oc_seofaq_to_manufacturer` (0), `oc_seofaq_to_product` (0), `oc_seofaq_to_product_category` (9), `oc_seofaq_to_product_manufacturer` (0), `oc_setting_jetcache` (2), `oc_simple_cart` (144), `oc_unixml_additional_params` (0), `oc_unixml_attributes` (12), `oc_unixml_category_match` (8), `oc_unixml_import_attribute` (0), `oc_unixml_import_category` (0), `oc_unixml_import_image` (0), `oc_unixml_import_manufacturer` (0), `oc_unixml_product_markup` (4), `oc_unixml_replace_name` (108), `oc_unixml_setting` (1 037), `oc_volume_discount` (0).

**Таблиці лише в джерелі (5).**

- Ядро / Google Shopping — `oc_googleshopping_category`, `oc_googleshopping_product`, `oc_googleshopping_product_status`, `oc_googleshopping_product_target`, `oc_googleshopping_target`.

- engine `myisam` → `innodb` (152) — `oc_address`, `oc_api`, `oc_api_ip`, `oc_api_session`, `oc_article`, `oc_article_description`, `oc_article_image`, `oc_article_related`, `oc_article_related_mn`, `oc_article_related_product`, `oc_article_related_wb`, `oc_article_to_blog_category`, `oc_article_to_download`, `oc_article_to_layout`, `oc_article_to_store`, `oc_attribute`, `oc_attribute_description`, `oc_attribute_group`, `oc_attribute_group_description`, `oc_banner`, `oc_banner_image`, `oc_blog_category`, `oc_blog_category_description`, `oc_blog_category_path`, `oc_blog_category_to_layout`, `oc_blog_category_to_store`, `oc_category`, `oc_category_description`, `oc_category_filter`, `oc_category_path`, `oc_category_to_layout`, `oc_category_to_store`, `oc_country`, `oc_coupon`, `oc_coupon_category`, `oc_coupon_history`, `oc_coupon_product`, `oc_currency`, `oc_custom_field`, `oc_custom_field_customer_group`, `oc_custom_field_description`, `oc_custom_field_value`, `oc_custom_field_value_description`, `oc_customer`, `oc_customer_activity`, `oc_customer_affiliate`, `oc_customer_approval`, `oc_customer_group`, `oc_customer_group_description`, `oc_customer_history`, `oc_customer_ip`, `oc_customer_login`, `oc_customer_online`, `oc_customer_reward`, `oc_customer_search`, `oc_customer_transaction`, `oc_customer_wishlist`, `oc_download`, `oc_download_description`, `oc_event`, `oc_extension`, `oc_extension_install`, `oc_extension_path`, `oc_filter`, `oc_filter_description`, `oc_filter_group`, `oc_filter_group_description`, `oc_geo_zone`, `oc_information`, `oc_information_description`, `oc_information_to_layout`, `oc_information_to_store`, `oc_language`, `oc_layout`, `oc_layout_module`, `oc_layout_route`, `oc_length_class`, `oc_length_class_description`, `oc_location`, `oc_manufacturer`, `oc_manufacturer_description`, `oc_manufacturer_to_layout`, `oc_manufacturer_to_store`, `oc_marketing`, `oc_modification`, `oc_modification_backup`, `oc_module`, `oc_option`, `oc_option_description`, `oc_option_value`, `oc_option_value_description`, `oc_order`, `oc_order_history`, `oc_order_option`, `oc_order_product`, `oc_order_recurring`, `oc_order_recurring_transaction`, `oc_order_shipment`, `oc_order_status`, `oc_order_total`, `oc_order_voucher`, `oc_product`, `oc_product_attribute`, `oc_product_description`, `oc_product_discount`, `oc_product_filter`, `oc_product_image`, `oc_product_option`, `oc_product_option_value`, `oc_product_recurring`, `oc_product_related`, `oc_product_related_article`, `oc_product_related_mn`, `oc_product_related_wb`, `oc_product_reward`, `oc_product_special`, `oc_product_to_category`, `oc_product_to_download`, `oc_product_to_layout`, `oc_product_to_store`, `oc_recurring`, `oc_recurring_description`, `oc_return`, `oc_return_action`, `oc_return_history`, `oc_return_reason`, `oc_return_status`, `oc_review`, `oc_review_article`, `oc_seo_url`, `oc_setting`, `oc_shipping_courier`, `oc_statistics`, `oc_stock_status`, `oc_store`, `oc_tax_class`, `oc_tax_rate`, `oc_tax_rate_to_customer_group`, `oc_tax_rule`, `oc_theme`, `oc_translation`, `oc_upload`, `oc_user`, `oc_user_group`, `oc_voucher`, `oc_voucher_history`, `oc_voucher_theme`, `oc_voucher_theme_description`, `oc_weight_class`, `oc_weight_class_description`, `oc_zone`, `oc_zone_to_geo_zone`.

**Колонки та індекси спільних таблиць.**

- `oc_category`
  - + поле `code` varchar(64) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `oct_image` varchar(255) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `page_group_links` text NOT NULL utf8mb3_general_ci
- `oc_category_path`
  - + індекс `idx_karat_path_category` nonunique BTREE (path_id, category_id)
- `oc_customer`
  - + поле `updated` int(11) NOT NULL DEFAULT '1'
  - + індекс `updated` nonunique BTREE (updated)
- `oc_layout_module`
  - + поле `device` int(1) NULL DEFAULT '0'
- `oc_length_class_description`
  - + індекс `idx_length_lang` nonunique BTREE (length_class_id, language_id)
- `oc_order`
  - + поле `multistore_id` int(11) NOT NULL
  - + поле `novaposhta_cn_number` varchar(100) NOT NULL utf8mb3_general_ci
  - + поле `novaposhta_cn_ref` varchar(100) NOT NULL utf8mb3_general_ci
- `oc_order_product`
  - + поле `original_price` decimal(15,4) NOT NULL DEFAULT '0.0000'
  - + індекс `idx_karat_product_order_qty` nonunique BTREE (product_id, order_id, quantity)
- `oc_product`
  - + поле `cost` decimal(15,4) NOT NULL
  - + поле `dn_id` int(11) NOT NULL DEFAULT '0'
  - + поле `import_batch` varchar(64) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `oct_stickers` text NOT NULL utf8mb3_general_ci
  - + поле `unixml_feed` varchar(32) NOT NULL utf8mb3_general_ci
  - + поле `unixml_link` text NOT NULL utf8mb3_general_ci
  - + індекс `date_available` nonunique BTREE (date_available)
  - + індекс `idx_product_main` nonunique BTREE (product_id, status, price, date_available)
  - + індекс `price` nonunique BTREE (price)
  - + індекс `status` nonunique BTREE (status)
- `oc_product_description`
  - + поле `short_description` text NULL DEFAULT NULL utf8mb3_general_ci
  - + індекс `idx_pd_product_lang` nonunique BTREE (product_id, language_id)
- `oc_product_discount`
  - + індекс `idx_discount_main` nonunique BTREE (product_id, customer_group_id, quantity, date_start, date_end, priority, price)
- `oc_product_image`
  - + індекс `sort_order` nonunique BTREE (sort_order)
- `oc_product_option`
  - + індекс `option_id` nonunique BTREE (option_id)
  - + індекс `product_id` nonunique BTREE (product_id)
- `oc_product_option_value`
  - + індекс `option_id` nonunique BTREE (option_id)
  - + індекс `option_value_id` nonunique BTREE (option_value_id)
  - + індекс `product_id` nonunique BTREE (product_id)
  - + індекс `product_option_id` nonunique BTREE (product_option_id)
  - + індекс `quantity` nonunique BTREE (quantity)
  - + індекс `subtract` nonunique BTREE (subtract)
- `oc_product_reward`
  - + індекс `customer_group_id` nonunique BTREE (customer_group_id)
  - + індекс `idx_reward_product_group` nonunique BTREE (product_id, customer_group_id)
  - + індекс `product_id` nonunique BTREE (product_id)
- `oc_product_special`
  - + індекс `idx_special_main` nonunique BTREE (product_id, customer_group_id, date_start, date_end, priority, price)
- `oc_product_to_store`
  - + індекс `idx_p2s_product_store` nonunique BTREE (product_id, store_id)
- `oc_review`
  - + поле `reply` text NOT NULL utf8mb3_general_ci
  - + індекс `idx_review_product_status` nonunique BTREE (product_id, status)
- `oc_session`
  - ~ поле `data` text NOT NULL utf8mb3_general_ci → mediumtext NOT NULL utf8mb3_general_ci
- `oc_setting`
  - ~ поле `value` text NOT NULL utf8mb3_general_ci → mediumtext NOT NULL utf8mb3_general_ci
  - + індекс `key` nonunique BTREE (key)
  - + індекс `serialized` nonunique BTREE (serialized)
  - + індекс `store_id` nonunique BTREE (store_id)
- `oc_weight_class_description`
  - + індекс `idx_weight_lang` nonunique BTREE (weight_class_id, language_id)
- `oc_zone_to_geo_zone`
  - + індекс `idx_zone_geo` nonunique BTREE (zone_id, geo_zone_id)

**Extensions.**

- + `captcha` · `google`
- + `feed` · `branched_sitemap`
- + `feed` · `google_base`
- + `feed` · `google_sitemap`
- + `feed` · `unixml`
- + `module` · `brand_delivery_days`
- + `module` · `discounts_pack`
- + `module` · `filterit`
- + `module` · `hpmrr`
- + `module` · `html`
- + `module` · `jetcache`
- + `module` · `karat_google_login`
- + `module` · `karat_persistent_customer`
- + `module` · `multistore`
- + `module` · `neoseo_exchange1c`
- + `module` · `nkf_similar_products`
- + `module` · `ocfilter`
- + `module` · `oct_banner_plus`
- + `module` · `oct_benefits`
- + `module` · `oct_blogarticle`
- + `module` · `oct_blogcategory`
- + `module` · `oct_category_wall`
- + `module` · `oct_product_modules`
- + `module` · `oct_product_views`
- + `module` · `oct_slideshow_plus`
- + `module` · `price_control`
- + `module` · `product_files_bulk_import`
- + `module` · `receipt`
- + `module` · `remarketing`
- + `module` · `replace_description`
- + `module` · `sendpulse`
- + `module` · `seo_url_generator`
- + `module` · `seofaq`
- + `module` · `short_description`
- + `module` · `simple`
- + `module` · `special`
- + `module` · `universal_import`
- + `payment` · `bank_transfer`
- + `payment` · `cheque`
- + `payment` · `liqpay`
- + `payment` · `mono_pay`
- + `payment` · `ukrcredits`
- + `payment` · `ukrcredits_aa`
- + `payment` · `ukrcredits_ab`
- + `payment` · `ukrcredits_ii`
- + `payment` · `ukrcredits_mb`
- + `payment` · `ukrcredits_pl`
- + `payment` · `ukrcredits_pp`
- + `payment` · `ukrcredits_pu`
- + `payment` · `ukrcredits_sb`
- + `shipping` · `free`
- + `shipping` · `multistore_pickup`
- + `shipping` · `novaposhta`
- + `shipping` · `pickup`
- + `theme` · `oct_showcase`
- + `total` · `category_discount`
- + `total` · `customer_group_discount`
- + `total` · `desconto_tipo_pagamento`
- + `total` · `filterit`
- + `total` · `loyalty_discount`
- + `total` · `manufacturer_discount`
- + `total` · `ordertotal_discount`
- + `total` · `volume_discount`
- − `advertise` · `google`
- − `payment` · `free_checkout`
- − `shipping` · `flat`
- − `total` · `reward`
- − `total` · `shipping`
- − `total` · `voucher`

**Events.**

- + `ocfilter_add_language` · `admin/model/localisation/language/addLanguage/after` · `extension/module/ocfilter/onAddLanguage`
- + `ocfilter_api` · `catalog/view/*/before` · `extension/module/ocfilter/eventApi`
- + `octemplates-showcase-404-not-found` · `catalog/view/error/not_found/before` · `octemplates/events/not_found`
- + `octemplates-showcase-admin-header` · `admin/controller/common/header/before` · `octemplates/events/admin_header/headerBack`
- + `octemplates-showcase-admin-header-front` · `admin/view/common/header/before` · `octemplates/events/admin_header/headerFront`
- + `octemplates-showcase-admin-header-front-replace` · `admin/view/common/header/after` · `octemplates/events/admin_header/headerAddOctData`
- + `octemplates-showcase-admin-menu` · `admin/view/common/column_left/before` · `octemplates/events/admin_menu`
- + `octemplates-showcase-admin-user-account-frontend` · `admin/view/extension/module/account/after` · `octemplates/events/user_account/adminFront`
- + `octemplates-showcase-catalog-product-view-before-modification` · `catalog/view/product/product/before` · `octemplates/events/catalog_product_modification`
- + `octemplates-showcase-category-module` · `catalog/view/extension/module/category/before` · `octemplates/events/category_module`
- + `octemplates-showcase-fastorder` · `catalog/controller/checkout/checkout/before` · `octemplates/events/fastorder`
- + `octemplates-showcase-footer` · `catalog/view/common/footer/before` · `octemplates/events/footer`
- + `octemplates-showcase-google-ecommerce-get-data` · `catalog/view/common/success/before` · `octemplates/events/ecommerce/getData`
- + `octemplates-showcase-google-ecommerce-set-data` · `catalog/controller/checkout/success/before` · `octemplates/events/ecommerce/setData`
- + `octemplates-showcase-header` · `catalog/view/common/header/before` · `octemplates/events/header`
- + `octemplates-showcase-live-search` · `catalog/view/common/search/before` · `octemplates/events/live_search`
- + `octemplates-showcase-menu-module` · `catalog/view/common/menu/before` · `octemplates/events/menu_module`
- + `octemplates-showcase-microdata` · `catalog/view/*/before` · `octemplates/events/microdata`
- + `octemplates-showcase-product-views-history` · `catalog/controller/product/product/before` · `octemplates/events/product_views_history`
- + `octemplates-showcase-stock-notifier` · `admin/model/catalog/product/editProduct/after` · `octemplates/module/oct_stock_notifier/notify`
- + `octemplates-showcase-user-account-frontend` · `catalog/view/extension/module/account/before` · `octemplates/events/user_account/userFront`
- + `octemplates-showcase-user-account-pageinfo` · `catalog/view/account/account/before` · `octemplates/events/user_account/accountPageInfo`
- + `payment_mono` · `admin/view/sale/order_info/before` · `extension/payment/mono/order_info`
- + `telegram_store_before_add_order_history` · `catalog/model/checkout/order/addOrderHistory/before` · `event/telegram_store/AddOrderHistoryNewOrder`
- − `advertise_google` · `admin/model/catalog/product/addProduct/after` · `extension/advertise/google/addProduct`
- − `advertise_google` · `admin/model/catalog/product/copyProduct/after` · `extension/advertise/google/copyProduct`
- − `advertise_google` · `admin/model/catalog/product/deleteProduct/after` · `extension/advertise/google/deleteProduct`
- − `advertise_google` · `admin/view/common/column_left/before` · `extension/advertise/google/admin_link`
- − `advertise_google` · `catalog/controller/checkout/success/before` · `extension/advertise/google/before_checkout_success`
- − `advertise_google` · `catalog/view/checkout/cart/after` · `extension/advertise/google/google_dynamic_remarketing_cart`
- − `advertise_google` · `catalog/view/common/header/after` · `extension/advertise/google/google_global_site_tag`
- − `advertise_google` · `catalog/view/common/home/after` · `extension/advertise/google/google_dynamic_remarketing_home`
- − `advertise_google` · `catalog/view/common/success/after` · `extension/advertise/google/google_dynamic_remarketing_purchase`
- − `advertise_google` · `catalog/view/product/category/after` · `extension/advertise/google/google_dynamic_remarketing_category`
- − `advertise_google` · `catalog/view/product/product/after` · `extension/advertise/google/google_dynamic_remarketing_product`
- − `advertise_google` · `catalog/view/product/search/after` · `extension/advertise/google/google_dynamic_remarketing_searchresults`

**DB OCMOD.**

- + `2 simple url rewrite`
- + `Ajax Edit Product in Line`
- + `Better_Order_list`
- + `BranchedSitemapBySergeTkach`
- + `Com-buttons`
- + `Export/Import Tool (V4.17) for OpenCart 3.x`
- + `Filterit`
- + `Karat_Cookie_Fixes_v1_3`
- + `Karat_Speed_Banners_v1_3`
- + `SD Admin`
- + `SD Simple checkout and registration`
- + `SEOURLGeneratorBySergeTkach`
- + `Sendpulse`
- + `VRCS_short_description`
- + `abandoned_carts`
- + `better_Latest`
- + `brand_delivery_days_multistore`
- + `brand_files`
- + `cart_threshold_reminder_popup_cart`
- + `categories-in-manufacturer`
- + `coupon_voucher_generator`
- + `dev_opencart_com_multyskslada`
- + `disable_cod_by_manufacturer`
- + `discountspack-jorimvanhove`
- + `downloadable_files_helpforsite.com`
- + `jetcache`
- + `jetcache_data`
- + `jetcache_db`
- + `jetcache_driver`
- + `jetcache_image`
- + `jetcache_images`
- + `jetcache_layout`
- + `jetcache_loader`
- + `jetcache_loader_model`
- + `jetcache_menu`
- + `jetcache_mod`
- + `karat_abandoned_restore_options`
- + `karat_final_customer_speed_100`
- + `karat_first_banner_priority_100`
- + `karat_google_login`
- + `karat_header_desktop_dropdown`
- + `karat_persistent_customer`
- + `karat_reorder_all`
- + `karat_responsive_banners_font_100`
- + `karat_safe_webp_menu_120`
- + `karat_simpleregister_modern_design`
- + `karat_speed_stage2_js_currency_100`
- + `karat_webp_upload_ocstore3037`
- + `karat_webp_url_spaces_100`
- + `lostorders`
- + `manufacturer_discount_cap_order_crm_v16`
- + `mono_pay`
- + `mpsafe`
- + `no_coupon_for_special_products_in_cart`
- + `ocmod_webp_image`
- + `opencart-hub.comsimilar_products`
- + `reds-topbar-message`
- + `seofaq`
- + `spinner_product_minimum_qty`

**Групи налаштувань.** Для доданих і відсутніх ключів наведено кількість у кожній групі. Для спільних змінених ключів подано назви. Групи прив’язані до ID магазину.

- Додані (740)
  - Магазин 0, `asc_cache_auto` — 1.
  - Магазин 0, `asc_jetcache_settings` — 1.
  - Магазин 0, `asc_jetcache_version` — 1.
  - Магазин 0, `ascp_settings` — 1.
  - Магазин 0, `captcha_google` — 3.
  - Магазин 0, `cart` — 3.
  - Магазин 0, `config` — 17.
  - Магазин 0, `domovoy` — 2.
  - Магазин 0, `export_import` — 2.
  - Магазин 0, `feed_branched_sitemap` — 21.
  - Магазин 0, `feed_google_sitemap` — 1.
  - Магазин 0, `feed_unixml` — 2.
  - Магазин 0, `filterit` — 9.
  - Магазин 0, `fraudlabspro` — 5.
  - Магазин 0, `gkd_impexp` — 7.
  - Магазин 0, `karat_persistent_customer_internal` — 1.
  - Магазин 0, `module_brand_delivery_days` — 4.
  - Магазин 0, `module_discounts_pack` — 7.
  - Магазин 0, `module_hpmrr` — 19.
  - Магазин 0, `module_jetcache` — 1.
  - Магазин 0, `module_karat_google_login` — 3.
  - Магазин 0, `module_karat_persistent_customer` — 4.
  - Магазин 0, `module_multistore` — 19.
  - Магазин 0, `module_ocfilter` — 1.
  - Магазин 0, `module_oct_blogcategory` — 1.
  - Магазин 0, `module_price_control` — 1.
  - Магазин 0, `module_remarketing` — 1.
  - Магазин 0, `module_sendpulse` — 6.
  - Магазин 0, `module_seo_url_generator` — 14.
  - Магазин 0, `module_seofaq` — 13.
  - Магазин 0, `module_short_description` — 1.
  - Магазин 0, `mono_pays` — 2.
  - Магазин 0, `neoseo_exchange1c` — 220.
  - Магазин 0, `oct_404_page` — 2.
  - Магазин 0, `oct_blogsettings` — 4.
  - Магазин 0, `oct_fastorder_data` — 1.
  - Магазин 0, `oct_information_bar` — 1.
  - Магазин 0, `oct_policy` — 2.
  - Магазин 0, `oct_popup_call_phone` — 2.
  - Магазин 0, `oct_popup_found_cheaper` — 1.
  - Магазин 0, `oct_popup_purchase` — 4.
  - Магазин 0, `oct_popup_view` — 1.
  - Магазин 0, `oct_product_main_image_option` — 1.
  - Магазин 0, `oct_product_tabs` — 1.
  - Магазин 0, `oct_sreview_setting` — 2.
  - Магазин 0, `oct_stickers` — 2.
  - Магазин 0, `oct_stock_notifier` — 2.
  - Магазин 0, `oct_subscribe` — 4.
  - Магазин 0, `payment_bank_transfer` — 6.
  - Магазин 0, `payment_cheque` — 6.
  - Магазин 0, `payment_liqpay` — 8.
  - Магазин 0, `payment_mono_pay` — 21.
  - Магазин 0, `payment_ukrcredits` — 9.
  - Магазин 0, `payment_worldpay` — 1.
  - Магазин 0, `price_control` — 4.
  - Магазин 0, `receipt` — 34.
  - Магазин 0, `receipt_access` — 1.
  - Магазин 0, `remarketing` — 115.
  - Магазин 0, `shipping_free` — 4.
  - Магазин 0, `shipping_novaposhta` — 4.
  - Магазин 0, `shipping_pickup` — 3.
  - Магазин 0, `simple` — 23.
  - Магазин 0, `theme_oct_showcase` — 58.
  - Магазин 0, `total_category_discount` — 2.
  - Магазин 0, `total_customer_group_discount` — 2.
  - Магазин 0, `total_desconto_tipo_pagamento` — 5.
  - Магазин 0, `total_filterit` — 2.
  - Магазин 0, `total_loyalty_discount` — 2.
  - Магазин 0, `total_manufacturer_discount` — 2.
  - Магазин 0, `total_ordertotal_discount` — 2.
  - Магазин 0, `total_volume_discount` — 2.

- Відсутні (24)
  - Магазин 0, `config` — 9.
  - Магазин 0, `payment_free_checkout` — 3.
  - Магазин 0, `shipping_flat` — 5.
  - Магазин 0, `total_reward` — 2.
  - Магазин 0, `total_shipping` — 3.
  - Магазин 0, `total_voucher` — 2.

- Змінені спільні (47)
  - Магазин 0, `config` — `config_address`, `config_api_id`, `config_captcha`, `config_captcha_page`, `config_cart_weight`, `config_complete_status`, `config_customer_search`, `config_email`, `config_encryption`, `config_error_display`, `config_error_log`, `config_file_ext_allowed`, `config_file_max_size`, `config_file_mime_allowed`, `config_icon`, `config_length_class_id`, `config_limit_admin`, `config_mail_engine`, `config_mail_smtp_hostname`, `config_mail_smtp_password`, `config_mail_smtp_port`, `config_mail_smtp_username`, `config_meta_description`, `config_meta_keyword`, `config_meta_title`, `config_name`, `config_noindex_status`, `config_open`, `config_order_status_id`, `config_owner`, `config_password`, `config_processing_status`, `config_product_count`, `config_return_id`, `config_review_guest`, `config_review_status`, `config_secure`, `config_seo_url`, `config_stock_warning`, `config_tax`, `config_telephone`, `config_theme`, `config_zone_id`.
  - Магазин 0, `domovoy` — `domovoy_folders_logs`.
  - Магазин 0, `payment_cod` — `payment_cod_order_status_id`.
  - Магазин 0, `total_coupon` — `total_coupon_sort_order`.
  - Магазин 0, `total_total` — `total_total_sort_order`.

### C → D

**Таблиці лише в цілі (68).**

- ShowCase / OCT — `oc_oct_abandoned_cart_short_link` (0), `oc_oct_auth_rate_limit` (0), `oc_oct_banner_plus` (0), `oc_oct_banner_plus_image` (0), `oc_oct_banner_plus_image_description` (0), `oc_oct_blogarticle` (0), `oc_oct_blogarticle_description` (0), `oc_oct_blogarticle_image` (0), `oc_oct_blogarticle_related` (0), `oc_oct_blogarticle_related_product` (0), `oc_oct_blogarticle_to_category` (0), `oc_oct_blogarticle_to_layout` (0), `oc_oct_blogarticle_to_store` (0), `oc_oct_blogcategory` (0), `oc_oct_blogcategory_description` (0), `oc_oct_blogcategory_path` (0), `oc_oct_blogcategory_to_layout` (0), `oc_oct_blogcategory_to_store` (0), `oc_oct_blogcomments` (0), `oc_oct_bought_together_cache` (0), `oc_oct_campaign` (0), `oc_oct_campaign_description` (0), `oc_oct_campaign_to_category` (0), `oc_oct_campaign_to_manufacturer` (0), `oc_oct_campaign_to_product` (0), `oc_oct_campaign_to_store` (0), `oc_oct_customer_social` (0), `oc_oct_faq` (0), `oc_oct_listing_banner` (0), `oc_oct_listing_banner_description` (0), `oc_oct_listing_banner_to_category` (0), `oc_oct_listing_banner_to_manufacturer` (0), `oc_oct_listing_banner_to_store` (0), `oc_oct_location` (0), `oc_oct_menu` (0), `oc_oct_menu_description` (0), `oc_oct_menu_to_customer_group` (0), `oc_oct_menu_to_store` (0), `oc_oct_product_image_by_option` (0), `oc_oct_product_stickers` (0), `oc_oct_size_chart` (0), `oc_oct_size_chart_description` (0), `oc_oct_size_chart_to_category` (0), `oc_oct_size_chart_to_manufacturer` (0), `oc_oct_slideshow_plus` (0), `oc_oct_slideshow_plus_image` (0), `oc_oct_slideshow_plus_image_description` (0), `oc_oct_slideshow_plus_product` (0), `oc_oct_sreview_reviews` (0), `oc_oct_sreview_reviews_vote` (0), `oc_oct_sreview_subject` (0), `oc_oct_sreview_subject_description` (0), `oc_oct_sreview_subject_to_store` (0).
- Сторонні модулі та інтеграції — `oc_mono_transaction` (0), `oc_mono_transaction_list` (0), `oc_multistore` (0), `oc_multistore_description` (0), `oc_multistore_to_store` (0), `oc_novaposhta_cities` (0), `oc_novaposhta_departments` (0), `oc_novaposhta_references` (0), `oc_novaposhta_regions` (0), `oc_order_receipt_payment_info` (0), `oc_order_ukrcredits` (0), `oc_product_option_value_to_multistore` (0), `oc_product_to_multistore` (0), `oc_product_ukrcredits` (0), `oc_seo_url_generator_redirects` (0).

**Таблиці лише в джерелі (0).**

Відсутні.

**Колонки та індекси спільних таблиць.**

- `oc_category`
  - + поле `code` varchar(64) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `oct_image` varchar(255) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `page_group_links` text NOT NULL utf8mb3_general_ci
- `oc_order`
  - + поле `multistore_id` int(11) NOT NULL
  - + поле `novaposhta_cn_number` varchar(100) NOT NULL utf8mb3_general_ci
  - + поле `novaposhta_cn_ref` varchar(100) NOT NULL utf8mb3_general_ci
  - + індекс `idx_order_status_date` nonunique BTREE (order_status_id, date_added)
- `oc_order_history`
  - + індекс `order_status_lookup` nonunique BTREE (order_id, order_status_id, date_added)
- `oc_order_product`
  - + індекс `product_id` nonunique BTREE (product_id)
- `oc_product`
  - + поле `import_batch` varchar(64) NULL DEFAULT NULL utf8mb3_general_ci
  - + поле `oct_stickers` text NOT NULL utf8mb3_general_ci
- `oc_product_image`
  - + індекс `product_id_sort_order` nonunique BTREE (product_id, sort_order)
- `oc_review`
  - + поле `reply` text NOT NULL utf8mb3_general_ci

**Extensions.**

- + `feed` · `branched_sitemap`
- + `module` · `multistore`
- + `module` · `ocfilter`
- + `module` · `seo_url_generator`
- + `module` · `universal_import`
- + `payment` · `liqpay`
- + `payment` · `mono_pay`
- + `payment` · `ukrcredits`
- + `payment` · `ukrcredits_aa`
- + `payment` · `ukrcredits_ab`
- + `payment` · `ukrcredits_ii`
- + `payment` · `ukrcredits_mb`
- + `payment` · `ukrcredits_pl`
- + `payment` · `ukrcredits_pp`
- + `payment` · `ukrcredits_pu`
- + `payment` · `ukrcredits_sb`
- + `shipping` · `novaposhta`
- + `theme` · `oct_showcase`

**Events.**

- + `ocfilter_add_language` · `admin/model/localisation/language/addLanguage/after` · `extension/module/ocfilter/onAddLanguage`
- + `ocfilter_api` · `catalog/view/*/before` · `extension/module/ocfilter/eventApi`
- + `octemplates-showcase-admin-header` · `admin/controller/common/header/before` · `octemplates/events/admin_header/headerBack`
- + `octemplates-showcase-admin-header-front` · `admin/view/common/header/before` · `octemplates/events/admin_header/headerFront`
- + `octemplates-showcase-admin-header-front-replace` · `admin/view/common/header/after` · `octemplates/events/admin_header/headerAddOctData`
- + `octemplates-showcase-admin-menu` · `admin/view/common/column_left/before` · `octemplates/events/admin_menu`
- + `octemplates-showcase-admin-user-account-frontend` · `admin/view/extension/module/account/after` · `octemplates/events/user_account/adminFront`
- + `octemplates-showcase-catalog-product-view-before-modification` · `catalog/view/product/product/before` · `octemplates/events/catalog_product_modification`
- + `octemplates-showcase-category-module` · `catalog/view/extension/module/category/before` · `octemplates/events/category_module`
- + `octemplates-showcase-footer` · `catalog/view/common/footer/before` · `octemplates/events/footer`
- + `octemplates-showcase-google-ecommerce-get-data` · `catalog/view/common/success/before` · `octemplates/events/ecommerce/getOctEcommerceData`
- + `octemplates-showcase-google-ecommerce-set-data` · `catalog/controller/checkout/success/before` · `octemplates/events/ecommerce/setOctEcommerceData`
- + `octemplates-showcase-header` · `catalog/view/common/header/before` · `octemplates/events/header`
- + `octemplates-showcase-live-search` · `catalog/view/common/search/before` · `octemplates/events/live_search`
- + `octemplates-showcase-menu-module` · `catalog/view/common/menu/before` · `octemplates/events/menu_module`
- + `octemplates-showcase-microdata` · `catalog/view/*/before` · `octemplates/events/microdata`
- + `octemplates-showcase-order-sms-notify` · `catalog/model/checkout/order/addOrder/after` · `octemplates/events/sms_notify/order`
- + `octemplates-showcase-order-status-notify` · `catalog/model/checkout/order/addOrderHistory/after` · `octemplates/events/sms_notify/orderStatusNotify`
- + `octemplates-showcase-product-views-history` · `catalog/controller/product/product/before` · `octemplates/events/product_views_history`
- + `octemplates-showcase-user-account-frontend` · `catalog/view/extension/module/account/before` · `octemplates/events/user_account/userFront`
- + `octemplates-showcase-user-account-pageinfo` · `catalog/view/account/account/before` · `octemplates/events/user_account/accountPageInfo`
- + `octemplates-showcase-user-account-sms-otp` · `catalog/view/account/login/before` · `octemplates/events/user_account/accountLoginOtp`
- + `octemplates-showcase-user-account-social` · `catalog/view/account/login/before` · `octemplates/events/user_account/accountLoginSocial`

**DB OCMOD.**

- + `BranchedSitemapBySergeTkach`
- + `SD Admin`
- + `SD Octemplates Smart Checkout`
- + `dev_opencart_com_multyskslada`

**Групи налаштувань.** Для доданих і відсутніх ключів наведено кількість у кожній групі. Для спільних змінених ключів подано назви. Групи прив’язані до ID магазину.

- Додані (90)
  - Магазин 0, `config` — 14.
  - Магазин 0, `domovyk` — 2.
  - Магазин 0, `module_multistore` — 4.
  - Магазин 0, `oct_blogsettings` — 4.
  - Магазин 0, `oct_campaign` — 1.
  - Магазин 0, `oct_product_main_image_option` — 1.
  - Магазин 0, `oct_size_chart` — 1.
  - Магазин 0, `oct_social_login_settings` — 1.
  - Магазин 0, `theme_oct_showcase` — 59.
  - Магазин 0, `ukrcredits_runtime` — 3.

- Відсутні (8)
  - Магазин 0, `config` — 8.

- Змінені спільні (12)
  - Магазин 0, `config` — `config_captcha`, `config_complete_status`, `config_email`, `config_encryption`, `config_processing_status`, `config_product_count`, `config_seo_url`, `config_theme`.
  - Магазин 0, `developer` — `developer_sass`, `developer_theme`.
  - Магазин 0, `domovyk` — `domovyk_folders_logs`.
  - Магазин 0, `theme_default` — `theme_default_directory`.

### B → D

**Таблиці лише в цілі (25).**

- ShowCase / OCT — `oc_oct_abandoned_cart_short_link` (0), `oc_oct_auth_rate_limit` (0), `oc_oct_bought_together_cache` (0), `oc_oct_campaign` (0), `oc_oct_campaign_description` (0), `oc_oct_campaign_to_category` (0), `oc_oct_campaign_to_manufacturer` (0), `oc_oct_campaign_to_product` (0), `oc_oct_campaign_to_store` (0), `oc_oct_customer_social` (0), `oc_oct_listing_banner` (0), `oc_oct_listing_banner_description` (0), `oc_oct_listing_banner_to_category` (0), `oc_oct_listing_banner_to_manufacturer` (0), `oc_oct_listing_banner_to_store` (0), `oc_oct_product_stickers` (0), `oc_oct_size_chart` (0), `oc_oct_size_chart_description` (0), `oc_oct_size_chart_to_category` (0), `oc_oct_size_chart_to_manufacturer` (0).
- Ядро / Google Shopping — `oc_googleshopping_category` (0), `oc_googleshopping_product` (0), `oc_googleshopping_product_status` (0), `oc_googleshopping_product_target` (0), `oc_googleshopping_target` (0).

**Таблиці лише в джерелі (114).**

- Karat і Brand Files — `oc_karat_guest_cart` (544), `oc_karat_guest_state` (1 820 427), `oc_karat_guest_wishlist` (28), `oc_karat_remember_token` (43), `oc_karat_social_customer` (27), `oc_manufacturer_to_download` (46).
- ShowCase / OCT — `oc_oct_extra_tabs` (5), `oc_oct_extra_tabs_description` (5), `oc_oct_popup_call_phone` (159), `oc_oct_popup_found_cheaper` (0), `oc_oct_product_extra_tabs` (2 258), `oc_oct_stock_notifier` (107), `oc_oct_subscribe` (557).
- Інші / точна історія створення не встановлена — `oc_fraudlabspro` (0), `oc_google_base_category` (5 595), `oc_google_base_category_to_category` (2), `oc_manufacturer_catalog` (5), `oc_order_receipt` (0), `oc_order_warehouse` (0), `oc_product_image_neoseo_backup` (15 485), `oc_product_option_warehouse` (0), `oc_product_related_option_warehouse` (0), `oc_product_warehouse` (0), `oc_shift` (0), `oc_warehouse` (2), `oc_warehouse_description` (0), `oc_warehouse_to_store` (0).
- Сторонні модулі та інтеграції — `oc_address_simple_fields` (0), `oc_category_discount` (0), `oc_category_to_1c` (664), `oc_customer_group_discount` (0), `oc_customer_simple_fields` (0), `oc_customer_to_1c` (0), `oc_exchange_1c_new_products` (0), `oc_exchange_1c_order_status` (0), `oc_exchange_1c_status` (0), `oc_hpmrr_links` (20 532), `oc_hpmrr_product_index` (105), `oc_hpmrr_reviews_cache` (0), `oc_hpmrr_type` (9), `oc_hpmrr_type_details` (9), `oc_jetcache_product_cache` (0), `oc_loyalty_discount` (0), `oc_manufacturer_discount` (0), `oc_monopay_invoice` (162), `oc_monopay_logs` (1), `oc_ocfilter_attribute_cache` (345 519), `oc_ocfilter_cache` (0), `oc_ocfilter_filter` (81), `oc_ocfilter_filter_description` (81), `oc_ocfilter_filter_range_to_product` (0), `oc_ocfilter_filter_to_category` (3 285), `oc_ocfilter_filter_to_store` (81), `oc_ocfilter_filter_value` (8 990), `oc_ocfilter_filter_value_description` (33 174), `oc_ocfilter_filter_value_to_product` (345 519), `oc_ocfilter_page` (464), `oc_ocfilter_page_description` (464), `oc_ocfilter_page_to_layout` (0), `oc_ocfilter_page_to_store` (464), `oc_ocfilter_setting` (112), `oc_option_1c` (0), `oc_option_value_1c` (0), `oc_order_simple_fields` (3), `oc_order_to_1c` (0), `oc_ordertotal_discount` (3), `oc_pars` (1), `oc_pars_browser` (1), `oc_pars_createcsv` (3), `oc_pars_cron` (1), `oc_pars_cron_list` (0), `oc_pars_cron_tools` (0), `oc_pars_link` (56 687), `oc_pars_link_list` (0), `oc_pars_param` (5), `oc_pars_phpscripts` (0), `oc_pars_proxy_list` (0), `oc_pars_prsetup` (1), `oc_pars_replace` (2), `oc_pars_sen_link` (0), `oc_pars_setting` (1), `oc_pars_tools_pattern` (0), `oc_pars_xml` (1), `oc_pricecontrol_data` (14 423), `oc_prices_to_1c` (0), `oc_product_kit_1c` (0), `oc_product_option_to_1c` (0), `oc_product_to_1c` (50 800), `oc_property_1c` (2 491), `oc_property_value_1c` (0), `oc_remarketing_log` (0), `oc_remarketing_orders` (5 518), `oc_remarketing_taxonomy_en` (0), `oc_remarketing_taxonomy_ru` (0), `oc_seofaq` (51), `oc_seofaq_description` (51), `oc_seofaq_to_category` (33), `oc_seofaq_to_manufacturer` (0), `oc_seofaq_to_product` (0), `oc_seofaq_to_product_category` (9), `oc_seofaq_to_product_manufacturer` (0), `oc_setting_jetcache` (2), `oc_simple_cart` (144), `oc_unixml_additional_params` (0), `oc_unixml_attributes` (12), `oc_unixml_category_match` (8), `oc_unixml_import_attribute` (0), `oc_unixml_import_category` (0), `oc_unixml_import_image` (0), `oc_unixml_import_manufacturer` (0), `oc_unixml_product_markup` (4), `oc_unixml_replace_name` (108), `oc_unixml_setting` (1 037), `oc_volume_discount` (0).

- engine `innodb` → `myisam` (186) — `oc_address`, `oc_api`, `oc_api_ip`, `oc_api_session`, `oc_article`, `oc_article_description`, `oc_article_image`, `oc_article_related`, `oc_article_related_mn`, `oc_article_related_product`, `oc_article_related_wb`, `oc_article_to_blog_category`, `oc_article_to_download`, `oc_article_to_layout`, `oc_article_to_store`, `oc_attribute`, `oc_attribute_description`, `oc_attribute_group`, `oc_attribute_group_description`, `oc_banner`, `oc_banner_image`, `oc_blog_category`, `oc_blog_category_description`, `oc_blog_category_path`, `oc_blog_category_to_layout`, `oc_blog_category_to_store`, `oc_category`, `oc_category_description`, `oc_category_filter`, `oc_category_path`, `oc_category_to_layout`, `oc_category_to_store`, `oc_country`, `oc_coupon`, `oc_coupon_category`, `oc_coupon_history`, `oc_coupon_product`, `oc_currency`, `oc_custom_field`, `oc_custom_field_customer_group`, `oc_custom_field_description`, `oc_custom_field_value`, `oc_custom_field_value_description`, `oc_customer`, `oc_customer_activity`, `oc_customer_affiliate`, `oc_customer_approval`, `oc_customer_group`, `oc_customer_group_description`, `oc_customer_history`, `oc_customer_ip`, `oc_customer_login`, `oc_customer_online`, `oc_customer_reward`, `oc_customer_search`, `oc_customer_transaction`, `oc_customer_wishlist`, `oc_download`, `oc_download_description`, `oc_event`, `oc_extension`, `oc_extension_install`, `oc_extension_path`, `oc_filter`, `oc_filter_description`, `oc_filter_group`, `oc_filter_group_description`, `oc_geo_zone`, `oc_information`, `oc_information_description`, `oc_information_to_layout`, `oc_information_to_store`, `oc_language`, `oc_layout`, `oc_layout_module`, `oc_layout_route`, `oc_length_class`, `oc_length_class_description`, `oc_location`, `oc_manufacturer`, `oc_manufacturer_description`, `oc_manufacturer_to_layout`, `oc_manufacturer_to_store`, `oc_marketing`, `oc_modification`, `oc_modification_backup`, `oc_module`, `oc_novaposhta_cities`, `oc_novaposhta_departments`, `oc_novaposhta_references`, `oc_novaposhta_regions`, `oc_oct_banner_plus`, `oc_oct_banner_plus_image`, `oc_oct_banner_plus_image_description`, `oc_oct_blogarticle`, `oc_oct_blogarticle_description`, `oc_oct_blogarticle_image`, `oc_oct_blogarticle_related`, `oc_oct_blogarticle_related_product`, `oc_oct_blogarticle_to_category`, `oc_oct_blogarticle_to_layout`, `oc_oct_blogarticle_to_store`, `oc_oct_blogcategory`, `oc_oct_blogcategory_description`, `oc_oct_blogcategory_path`, `oc_oct_blogcategory_to_layout`, `oc_oct_blogcategory_to_store`, `oc_oct_blogcomments`, `oc_oct_faq`, `oc_oct_location`, `oc_oct_slideshow_plus`, `oc_oct_slideshow_plus_image`, `oc_oct_slideshow_plus_image_description`, `oc_oct_slideshow_plus_product`, `oc_oct_sreview_reviews`, `oc_oct_sreview_subject`, `oc_oct_sreview_subject_description`, `oc_oct_sreview_subject_to_store`, `oc_option`, `oc_option_description`, `oc_option_value`, `oc_option_value_description`, `oc_order`, `oc_order_history`, `oc_order_option`, `oc_order_product`, `oc_order_recurring`, `oc_order_recurring_transaction`, `oc_order_shipment`, `oc_order_status`, `oc_order_total`, `oc_order_ukrcredits`, `oc_order_voucher`, `oc_product`, `oc_product_attribute`, `oc_product_description`, `oc_product_discount`, `oc_product_filter`, `oc_product_image`, `oc_product_option`, `oc_product_option_value`, `oc_product_recurring`, `oc_product_related`, `oc_product_related_article`, `oc_product_related_mn`, `oc_product_related_wb`, `oc_product_reward`, `oc_product_special`, `oc_product_to_category`, `oc_product_to_download`, `oc_product_to_layout`, `oc_product_to_store`, `oc_product_ukrcredits`, `oc_recurring`, `oc_recurring_description`, `oc_return`, `oc_return_action`, `oc_return_history`, `oc_return_reason`, `oc_return_status`, `oc_review`, `oc_review_article`, `oc_seo_url`, `oc_seo_url_generator_redirects`, `oc_setting`, `oc_shipping_courier`, `oc_statistics`, `oc_stock_status`, `oc_store`, `oc_tax_class`, `oc_tax_rate`, `oc_tax_rate_to_customer_group`, `oc_tax_rule`, `oc_theme`, `oc_translation`, `oc_upload`, `oc_user`, `oc_user_group`, `oc_voucher`, `oc_voucher_history`, `oc_voucher_theme`, `oc_voucher_theme_description`, `oc_weight_class`, `oc_weight_class_description`, `oc_zone`, `oc_zone_to_geo_zone`.

- collation `utf8mb3_general_ci` → `utf8mb4_unicode_ci` (4) — `oc_novaposhta_cities`, `oc_novaposhta_departments`, `oc_novaposhta_references`, `oc_novaposhta_regions`.

**Колонки та індекси спільних таблиць.**

- `oc_category_path`
  - - індекс `idx_karat_path_category` nonunique BTREE (path_id, category_id)
- `oc_customer`
  - - поле `updated` int(11) NOT NULL DEFAULT '1'
  - - індекс `updated` nonunique BTREE (updated)
- `oc_event`
  - ~ поле `sort_order` int(3) NOT NULL → int(3) NOT NULL DEFAULT '0'
- `oc_layout_module`
  - - поле `device` int(1) NULL DEFAULT '0'
- `oc_length_class_description`
  - - індекс `idx_length_lang` nonunique BTREE (length_class_id, language_id)
- `oc_mono_transaction`
  - ~ поле `date_added` datetime NULL DEFAULT NULL → datetime NOT NULL
- `oc_multistore`
  - - індекс `idx_multistore_type_geo` nonunique BTREE (type, geo_zone_id, multistore_id)
- `oc_novaposhta_cities`
  - ~ поле `Area` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `AreaDescription` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `AreaDescriptionRu` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Description` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `DescriptionRu` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `PreventEntryNewStreetsUser` text NOT NULL utf8mb3_general_ci → text NOT NULL utf8mb4_unicode_ci
  - ~ поле `Ref` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementType` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementTypeDescription` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementTypeDescriptionRu` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - + індекс `PRIMARY` unique BTREE (Ref)
  - - індекс `Ref` nonunique BTREE (Ref)
- `oc_novaposhta_departments`
  - + поле `BeaconCode` varchar(50) NOT NULL utf8mb4_unicode_ci
  - + поле `CanGetMoneyTransfer` tinyint(1) NOT NULL
  - ~ поле `CategoryOfWarehouse` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `CityDescription` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `CityDescriptionRu` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `CityRef` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_friday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_monday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_saturday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_sunday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_thursday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_tuesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Delivery_wednesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - + поле `DenyToSelect` tinyint(1) NOT NULL
  - ~ поле `Description` varchar(500) NOT NULL utf8mb3_general_ci → varchar(500) NOT NULL utf8mb4_unicode_ci
  - ~ поле `DescriptionRu` varchar(500) NOT NULL utf8mb3_general_ci → varchar(500) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Direct` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `DistrictCode` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - + поле `GeneratorEnabled` tinyint(1) NOT NULL
  - + поле `HasFittingRoom` tinyint(1) NOT NULL
  - + поле `HasMirror` tinyint(1) NOT NULL
  - + поле `Location` varchar(100) NOT NULL utf8mb4_unicode_ci
  - + поле `MaxDeclaredCost` int(11) NOT NULL
  - + поле `OnlyReceivingParcel` tinyint(1) NOT NULL
  - ~ поле `Phone` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - + поле `PostMachineType` varchar(50) NOT NULL utf8mb4_unicode_ci
  - + поле `PostalCodeUA` varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_friday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_monday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_saturday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_sunday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_thursday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_tuesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Reception_wednesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Ref` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `RegionCity` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_friday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_monday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_saturday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_sunday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_thursday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_tuesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Schedule_wednesday` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementAreaDescription` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementDescription` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementRef` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementRegionsDescription` varchar(200) NOT NULL utf8mb3_general_ci → varchar(200) NOT NULL utf8mb4_unicode_ci
  - ~ поле `SettlementTypeDescription` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - + поле `SettlementTypeDescriptionRu` varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `ShortAddress` varchar(500) NOT NULL utf8mb3_general_ci → varchar(500) NOT NULL utf8mb4_unicode_ci
  - ~ поле `ShortAddressRu` varchar(500) NOT NULL utf8mb3_general_ci → varchar(500) NOT NULL utf8mb4_unicode_ci
  - ~ поле `TypeOfWarehouse` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - + поле `WarehouseForAgent` tinyint(1) NOT NULL
  - + поле `WarehouseIllusha` tinyint(1) NOT NULL
  - + поле `WarehouseIndex` varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `WarehouseStatus` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - ~ поле `WarehouseStatusDate` varchar(20) NOT NULL utf8mb3_general_ci → varchar(20) NOT NULL utf8mb4_unicode_ci
  - + поле `WorkInMobileAwis` tinyint(1) NOT NULL
  - + індекс `PRIMARY` unique BTREE (Ref)
  - - індекс `Ref` nonunique BTREE (Ref)
- `oc_novaposhta_references`
  - ~ поле `type` varchar(100) NOT NULL utf8mb3_general_ci → varchar(100) NOT NULL utf8mb4_unicode_ci
  - ~ поле `value` mediumtext NOT NULL utf8mb3_general_ci → mediumtext NOT NULL utf8mb4_unicode_ci
- `oc_novaposhta_regions`
  - ~ поле `AreasCenter` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Description` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `DescriptionRu` varchar(50) NOT NULL utf8mb3_general_ci → varchar(50) NOT NULL utf8mb4_unicode_ci
  - ~ поле `Ref` varchar(36) NOT NULL utf8mb3_general_ci → varchar(36) NOT NULL utf8mb4_unicode_ci
- `oc_oct_slideshow_plus_image`
  - + індекс `slideshow_id` nonunique BTREE (slideshow_id)
- `oc_order`
  - + індекс `idx_order_status_date` nonunique BTREE (order_status_id, date_added)
- `oc_order_history`
  - + індекс `order_status_lookup` nonunique BTREE (order_id, order_status_id, date_added)
- `oc_order_product`
  - - поле `original_price` decimal(15,4) NOT NULL DEFAULT '0.0000'
  - - індекс `idx_karat_product_order_qty` nonunique BTREE (product_id, order_id, quantity)
  - + індекс `product_id` nonunique BTREE (product_id)
- `oc_product`
  - - поле `cost` decimal(15,4) NOT NULL
  - - поле `dn_id` int(11) NOT NULL DEFAULT '0'
  - - поле `unixml_feed` varchar(32) NOT NULL utf8mb3_general_ci
  - - поле `unixml_link` text NOT NULL utf8mb3_general_ci
  - - індекс `date_available` nonunique BTREE (date_available)
  - - індекс `idx_product_main` nonunique BTREE (product_id, status, price, date_available)
  - - індекс `price` nonunique BTREE (price)
  - - індекс `status` nonunique BTREE (status)
- `oc_product_description`
  - - поле `short_description` text NULL DEFAULT NULL utf8mb3_general_ci
  - - індекс `idx_pd_product_lang` nonunique BTREE (product_id, language_id)
- `oc_product_discount`
  - - індекс `idx_discount_main` nonunique BTREE (product_id, customer_group_id, quantity, date_start, date_end, priority, price)
- `oc_product_image`
  - + індекс `product_id_sort_order` nonunique BTREE (product_id, sort_order)
  - - індекс `sort_order` nonunique BTREE (sort_order)
- `oc_product_option`
  - - індекс `option_id` nonunique BTREE (option_id)
  - - індекс `product_id` nonunique BTREE (product_id)
- `oc_product_option_value`
  - - індекс `option_id` nonunique BTREE (option_id)
  - - індекс `option_value_id` nonunique BTREE (option_value_id)
  - - індекс `product_id` nonunique BTREE (product_id)
  - - індекс `product_option_id` nonunique BTREE (product_option_id)
  - - індекс `quantity` nonunique BTREE (quantity)
  - - індекс `subtract` nonunique BTREE (subtract)
- `oc_product_reward`
  - - індекс `customer_group_id` nonunique BTREE (customer_group_id)
  - - індекс `idx_reward_product_group` nonunique BTREE (product_id, customer_group_id)
  - - індекс `product_id` nonunique BTREE (product_id)
- `oc_product_special`
  - - індекс `idx_special_main` nonunique BTREE (product_id, customer_group_id, date_start, date_end, priority, price)
- `oc_product_to_multistore`
  - - індекс `idx_p2m_multistore_product` nonunique BTREE (multistore_id, product_id)
  - - індекс `idx_p2m_product_multistore` nonunique BTREE (product_id, multistore_id)
- `oc_product_to_store`
  - - індекс `idx_p2s_product_store` nonunique BTREE (product_id, store_id)
- `oc_review`
  - - індекс `idx_review_product_status` nonunique BTREE (product_id, status)
- `oc_session`
  - ~ поле `data` mediumtext NOT NULL utf8mb3_general_ci → text NOT NULL utf8mb3_general_ci
- `oc_setting`
  - ~ поле `value` mediumtext NOT NULL utf8mb3_general_ci → text NOT NULL utf8mb3_general_ci
  - - індекс `key` nonunique BTREE (key)
  - - індекс `serialized` nonunique BTREE (serialized)
  - - індекс `store_id` nonunique BTREE (store_id)
- `oc_weight_class_description`
  - - індекс `idx_weight_lang` nonunique BTREE (weight_class_id, language_id)
- `oc_zone_to_geo_zone`
  - - індекс `idx_zone_geo` nonunique BTREE (zone_id, geo_zone_id)

**Extensions.**

- + `advertise` · `google`
- + `dashboard` · `domovyk`
- + `payment` · `free_checkout`
- + `shipping` · `flat`
- + `total` · `reward`
- + `total` · `shipping`
- + `total` · `voucher`
- − `captcha` · `google`
- − `dashboard` · `domovoy`
- − `feed` · `google_base`
- − `feed` · `google_sitemap`
- − `feed` · `unixml`
- − `module` · `brand_delivery_days`
- − `module` · `discounts_pack`
- − `module` · `filterit`
- − `module` · `hpmrr`
- − `module` · `html`
- − `module` · `jetcache`
- − `module` · `karat_google_login`
- − `module` · `karat_persistent_customer`
- − `module` · `neoseo_exchange1c`
- − `module` · `nkf_similar_products`
- − `module` · `oct_banner_plus`
- − `module` · `oct_benefits`
- − `module` · `oct_blogarticle`
- − `module` · `oct_blogcategory`
- − `module` · `oct_category_wall`
- − `module` · `oct_product_modules`
- − `module` · `oct_product_views`
- − `module` · `oct_slideshow_plus`
- − `module` · `price_control`
- − `module` · `product_files_bulk_import`
- − `module` · `receipt`
- − `module` · `remarketing`
- − `module` · `replace_description`
- − `module` · `sendpulse`
- − `module` · `seofaq`
- − `module` · `short_description`
- − `module` · `simple`
- − `module` · `special`
- − `payment` · `bank_transfer`
- − `payment` · `cheque`
- − `shipping` · `free`
- − `shipping` · `multistore_pickup`
- − `shipping` · `pickup`
- − `total` · `category_discount`
- − `total` · `customer_group_discount`
- − `total` · `desconto_tipo_pagamento`
- − `total` · `filterit`
- − `total` · `loyalty_discount`
- − `total` · `manufacturer_discount`
- − `total` · `ordertotal_discount`
- − `total` · `volume_discount`

**Events.**

- + `advertise_google` · `admin/model/catalog/product/addProduct/after` · `extension/advertise/google/addProduct`
- + `advertise_google` · `admin/model/catalog/product/copyProduct/after` · `extension/advertise/google/copyProduct`
- + `advertise_google` · `admin/model/catalog/product/deleteProduct/after` · `extension/advertise/google/deleteProduct`
- + `advertise_google` · `admin/view/common/column_left/before` · `extension/advertise/google/admin_link`
- + `advertise_google` · `catalog/controller/checkout/success/before` · `extension/advertise/google/before_checkout_success`
- + `advertise_google` · `catalog/view/checkout/cart/after` · `extension/advertise/google/google_dynamic_remarketing_cart`
- + `advertise_google` · `catalog/view/common/header/after` · `extension/advertise/google/google_global_site_tag`
- + `advertise_google` · `catalog/view/common/home/after` · `extension/advertise/google/google_dynamic_remarketing_home`
- + `advertise_google` · `catalog/view/common/success/after` · `extension/advertise/google/google_dynamic_remarketing_purchase`
- + `advertise_google` · `catalog/view/product/category/after` · `extension/advertise/google/google_dynamic_remarketing_category`
- + `advertise_google` · `catalog/view/product/product/after` · `extension/advertise/google/google_dynamic_remarketing_product`
- + `advertise_google` · `catalog/view/product/search/after` · `extension/advertise/google/google_dynamic_remarketing_searchresults`
- + `octemplates-showcase-google-ecommerce-get-data` · `catalog/view/common/success/before` · `octemplates/events/ecommerce/getOctEcommerceData`
- + `octemplates-showcase-google-ecommerce-set-data` · `catalog/controller/checkout/success/before` · `octemplates/events/ecommerce/setOctEcommerceData`
- + `octemplates-showcase-order-sms-notify` · `catalog/model/checkout/order/addOrder/after` · `octemplates/events/sms_notify/order`
- + `octemplates-showcase-order-status-notify` · `catalog/model/checkout/order/addOrderHistory/after` · `octemplates/events/sms_notify/orderStatusNotify`
- + `octemplates-showcase-user-account-sms-otp` · `catalog/view/account/login/before` · `octemplates/events/user_account/accountLoginOtp`
- + `octemplates-showcase-user-account-social` · `catalog/view/account/login/before` · `octemplates/events/user_account/accountLoginSocial`
- − `octemplates-showcase-404-not-found` · `catalog/view/error/not_found/before` · `octemplates/events/not_found`
- − `octemplates-showcase-fastorder` · `catalog/controller/checkout/checkout/before` · `octemplates/events/fastorder`
- − `octemplates-showcase-google-ecommerce-get-data` · `catalog/view/common/success/before` · `octemplates/events/ecommerce/getData`
- − `octemplates-showcase-google-ecommerce-set-data` · `catalog/controller/checkout/success/before` · `octemplates/events/ecommerce/setData`
- − `octemplates-showcase-stock-notifier` · `admin/model/catalog/product/editProduct/after` · `octemplates/module/oct_stock_notifier/notify`
- − `payment_mono` · `admin/view/sale/order_info/before` · `extension/payment/mono/order_info`
- − `telegram_store_before_add_order_history` · `catalog/model/checkout/order/addOrderHistory/before` · `event/telegram_store/AddOrderHistoryNewOrder`
- ~ `ocfilter_add_language` · `admin/model/localisation/language/addLanguage/after` · `extension/module/ocfilter/onAddLanguage`
- ~ `ocfilter_api` · `catalog/view/*/before` · `extension/module/ocfilter/eventApi`

**DB OCMOD.**

- + `SD Octemplates Smart Checkout`
- − `2 simple url rewrite`
- − `Ajax Edit Product in Line`
- − `Better_Order_list`
- − `Com-buttons`
- − `Export/Import Tool (V4.17) for OpenCart 3.x`
- − `Filterit`
- − `Karat_Cookie_Fixes_v1_3`
- − `Karat_Speed_Banners_v1_3`
- − `SD Simple checkout and registration`
- − `SEOURLGeneratorBySergeTkach`
- − `Sendpulse`
- − `VRCS_short_description`
- − `abandoned_carts`
- − `better_Latest`
- − `brand_delivery_days_multistore`
- − `brand_files`
- − `cart_threshold_reminder_popup_cart`
- − `categories-in-manufacturer`
- − `coupon_voucher_generator`
- − `disable_cod_by_manufacturer`
- − `discountspack-jorimvanhove`
- − `downloadable_files_helpforsite.com`
- − `jetcache`
- − `jetcache_data`
- − `jetcache_db`
- − `jetcache_driver`
- − `jetcache_image`
- − `jetcache_images`
- − `jetcache_layout`
- − `jetcache_loader`
- − `jetcache_loader_model`
- − `jetcache_menu`
- − `jetcache_mod`
- − `karat_abandoned_restore_options`
- − `karat_final_customer_speed_100`
- − `karat_first_banner_priority_100`
- − `karat_google_login`
- − `karat_header_desktop_dropdown`
- − `karat_persistent_customer`
- − `karat_reorder_all`
- − `karat_responsive_banners_font_100`
- − `karat_safe_webp_menu_120`
- − `karat_simpleregister_modern_design`
- − `karat_speed_stage2_js_currency_100`
- − `karat_webp_upload_ocstore3037`
- − `karat_webp_url_spaces_100`
- − `lostorders`
- − `manufacturer_discount_cap_order_crm_v16`
- − `mono_pay`
- − `mpsafe`
- − `no_coupon_for_special_products_in_cart`
- − `ocmod_webp_image`
- − `opencart-hub.comsimilar_products`
- − `reds-topbar-message`
- − `seofaq`
- − `spinner_product_minimum_qty`
- ~ `BranchedSitemapBySergeTkach`
- ~ `SD Admin`

**Групи налаштувань.** Для доданих і відсутніх ключів наведено кількість у кожній групі. Для спільних змінених ключів подано назви. Групи прив’язані до ID магазину.

- Додані (42)
  - Магазин 0, `config` — 1.
  - Магазин 0, `dashboard_domovyk` — 8.
  - Магазин 0, `domovyk` — 3.
  - Магазин 0, `oct_campaign` — 1.
  - Магазин 0, `oct_size_chart` — 1.
  - Магазин 0, `oct_social_login_settings` — 1.
  - Магазин 0, `payment_free_checkout` — 3.
  - Магазин 0, `shipping_flat` — 5.
  - Магазин 0, `theme_oct_showcase` — 9.
  - Магазин 0, `total_reward` — 2.
  - Магазин 0, `total_shipping` — 3.
  - Магазин 0, `total_voucher` — 2.
  - Магазин 0, `ukrcredits_runtime` — 3.

- Відсутні (676)
  - Магазин 0, `asc_cache_auto` — 1.
  - Магазин 0, `asc_jetcache_settings` — 1.
  - Магазин 0, `asc_jetcache_version` — 1.
  - Магазин 0, `ascp_settings` — 1.
  - Магазин 0, `captcha_google` — 3.
  - Магазин 0, `cart` — 3.
  - Магазин 0, `config` — 3.
  - Магазин 0, `dashboard_domovoy` — 8.
  - Магазин 0, `domovoy` — 3.
  - Магазин 0, `export_import` — 2.
  - Магазин 0, `feed_branched_sitemap` — 21.
  - Магазин 0, `feed_google_sitemap` — 1.
  - Магазин 0, `feed_unixml` — 2.
  - Магазин 0, `filterit` — 9.
  - Магазин 0, `fraudlabspro` — 5.
  - Магазин 0, `gkd_impexp` — 7.
  - Магазин 0, `karat_persistent_customer_internal` — 1.
  - Магазин 0, `module_brand_delivery_days` — 4.
  - Магазин 0, `module_discounts_pack` — 7.
  - Магазин 0, `module_hpmrr` — 19.
  - Магазин 0, `module_jetcache` — 1.
  - Магазин 0, `module_karat_google_login` — 3.
  - Магазин 0, `module_karat_persistent_customer` — 4.
  - Магазин 0, `module_multistore` — 15.
  - Магазин 0, `module_ocfilter` — 1.
  - Магазин 0, `module_oct_blogcategory` — 1.
  - Магазин 0, `module_price_control` — 1.
  - Магазин 0, `module_remarketing` — 1.
  - Магазин 0, `module_sendpulse` — 6.
  - Магазин 0, `module_seo_url_generator` — 14.
  - Магазин 0, `module_seofaq` — 13.
  - Магазин 0, `module_short_description` — 1.
  - Магазин 0, `mono_pays` — 2.
  - Магазин 0, `neoseo_exchange1c` — 220.
  - Магазин 0, `oct_404_page` — 2.
  - Магазин 0, `oct_fastorder_data` — 1.
  - Магазин 0, `oct_information_bar` — 1.
  - Магазин 0, `oct_policy` — 2.
  - Магазин 0, `oct_popup_call_phone` — 2.
  - Магазин 0, `oct_popup_found_cheaper` — 1.
  - Магазин 0, `oct_popup_purchase` — 4.
  - Магазин 0, `oct_popup_view` — 1.
  - Магазин 0, `oct_product_tabs` — 1.
  - Магазин 0, `oct_sreview_setting` — 2.
  - Магазин 0, `oct_stickers` — 2.
  - Магазин 0, `oct_stock_notifier` — 2.
  - Магазин 0, `oct_subscribe` — 4.
  - Магазин 0, `payment_bank_transfer` — 6.
  - Магазин 0, `payment_cheque` — 6.
  - Магазин 0, `payment_liqpay` — 8.
  - Магазин 0, `payment_mono_pay` — 21.
  - Магазин 0, `payment_ukrcredits` — 9.
  - Магазин 0, `payment_worldpay` — 1.
  - Магазин 0, `price_control` — 4.
  - Магазин 0, `receipt` — 34.
  - Магазин 0, `receipt_access` — 1.
  - Магазин 0, `remarketing` — 115.
  - Магазин 0, `shipping_free` — 4.
  - Магазин 0, `shipping_novaposhta` — 4.
  - Магазин 0, `shipping_pickup` — 3.
  - Магазин 0, `simple` — 23.
  - Магазин 0, `theme_oct_showcase` — 8.
  - Магазин 0, `total_category_discount` — 2.
  - Магазин 0, `total_customer_group_discount` — 2.
  - Магазин 0, `total_desconto_tipo_pagamento` — 5.
  - Магазин 0, `total_filterit` — 2.
  - Магазин 0, `total_loyalty_discount` — 2.
  - Магазин 0, `total_manufacturer_discount` — 2.
  - Магазин 0, `total_ordertotal_discount` — 2.
  - Магазин 0, `total_volume_discount` — 2.

- Змінені спільні (79)
  - Магазин 0, `config` — `config_add_prevnext`, `config_address`, `config_api_id`, `config_canonical_method`, `config_canonical_self`, `config_captcha`, `config_captcha_page`, `config_cart_weight`, `config_customer_search`, `config_email`, `config_encryption`, `config_error_display`, `config_error_log`, `config_file_ext_allowed`, `config_file_max_size`, `config_file_mime_allowed`, `config_icon`, `config_invoice_prefix`, `config_length_class_id`, `config_limit_admin`, `config_mail_engine`, `config_mail_smtp_hostname`, `config_mail_smtp_password`, `config_mail_smtp_port`, `config_mail_smtp_username`, `config_meta_description`, `config_meta_keyword`, `config_meta_title`, `config_name`, `config_noindex_status`, `config_open`, `config_order_status_id`, `config_owner`, `config_password`, `config_processing_status`, `config_return_id`, `config_review_guest`, `config_review_status`, `config_secure`, `config_seo_url_include_path`, `config_seopro_lowercase`, `config_stock_warning`, `config_tax`, `config_telephone`, `config_valide_params`, `config_zone_id`.
  - Магазин 0, `developer` — `developer_sass`, `developer_theme`.
  - Магазин 0, `module_multistore` — `module_multistore_stock_status_out_of_stock`.
  - Магазин 0, `oct_blogsettings` — `oct_blogsettings_count_articles`, `oct_blogsettings_data`, `oct_blogsettings_search`, `oct_blogsettings_status`.
  - Магазин 0, `payment_cod` — `payment_cod_order_status_id`.
  - Магазин 0, `theme_default` — `theme_default_directory`.
  - Магазин 0, `theme_oct_showcase` — `theme_oct_showcase_css_code`, `theme_oct_showcase_data`, `theme_oct_showcase_data_colors`, `theme_oct_showcase_data_osucsess`, `theme_oct_showcase_image_cart_height`, `theme_oct_showcase_image_cart_width`, `theme_oct_showcase_image_sub_category_height`, `theme_oct_showcase_image_sub_category_width`, `theme_oct_showcase_image_thumb_height`, `theme_oct_showcase_image_thumb_width`, `theme_oct_showcase_image_wishlist_height`, `theme_oct_showcase_image_wishlist_width`, `theme_oct_showcase_js_code`, `theme_oct_showcase_license`, `theme_oct_showcase_live_search_data`, `theme_oct_showcase_product_limit`, `theme_oct_showcase_seo_home_data`, `theme_oct_showcase_seo_home_image_data`, `theme_oct_showcase_seo_title_data`, `theme_oct_showcase_seo_url_data`, `theme_oct_showcase_sort_data`, `theme_oct_showcase_version`.
  - Магазин 0, `total_coupon` — `total_coupon_sort_order`.
  - Магазин 0, `total_total` — `total_total_sort_order`.

### Контрольні суми SQL джерел

- A · SHA-256 `56d23b043499cfcc698ae9114e48d2c72d05f95d30699dbd2f31d369a8406f55`
- A-UK · SHA-256 `92a3bae7c3487c051f1f56e235e39c6f9a4301cff9a02af163281bbdd015bd73`
- C · SHA-256 `8f2c5f97c93b7a62f72b7d06889b736ae65ee5b772f8e055c897e86746517db6`
- C-UK · SHA-256 `3399ba9ddf59130cc61800cb22b3a6b9c9780f12c185c0519218df55742335da`
