# Попередній аудит оновлення ocStore 3.0.3.7 → 3.0.4.1 / PHP 8.3 — brief

Date: 2026-11-16

Актуальний план після Baseline 1 і заміна Мультискладу зафіксовані в [плані міграції](../reports/2026-12-03-ocstore-migration-plan.md) та [бріфі Stock Availability](2026-12-07-stock-availability.md). Цей документ описує попередній аудит.

## Мета

Зафіксувати перевірений технічний baseline тестового магазину та блокери перед оновленням ocStore 3.0.3.7 до 3.0.4.1 і переходом на PHP 8.3.

## Вимоги (погоджені)

- Попередній аудит виконується read-only: без змін файлів проєкту, БД, Git, PHP чи сервера.
- Не встановлювати пакети й не завантажувати зовнішні ресурси.
- Не зберігати секрети, credentials, персональні або клієнтські дані.
- Після попереднього аудиту не виконувати виправлення чи оновлення.

## Критерій готовності

Визначено фактичні версії та структуру, інвентаризовано активну тему/extensions/Events/OCMOD, перевірено релевантні журнали, зафіксовано підтверджені ризики PHP 8.3 і прогалини для наступного етапу.

## Обмеження

- Офіційного дистрибутива ocStore 3.0.4.1 у workspace немає; точний upstream diff та upgrade scripts не перевірялися.
- У Git немає чистого baseline ocStore 3.0.3.7: `develop` містить один великий імпорт поточного магазину.
- Vendor, generated modification-cache і великі журнали повністю не сканувалися.
- HTTP/функціональні сценарії не запускалися, оскільки вони можуть змінювати sessions, cache або дані БД.

## Факти (перевірено) / Припущення

### Перевірено 2026-11-16

- CMS: ocStore 3.0.3.7.
- Runtime: PHP 7.3.33, ionCube Loader 15.5.1, MariaDB 10.11.19, Nginx 1.26.2-alpine.
- Активна тема: `oct_showcase`.
- Встановлено 106 extensions; активні 56 Events; у БД 59 OCMOD, із них 48 активних.
- У `src/system` є 30 OCMOD XML; generated modification tree містить 171 PHP-файл.
- OCMOD log містить 207 `OPERATION SKIPPED` і 11 `OPERATIONS ABORTED`; найбільше проблем у Ukrcredits Showcase fixes, Showcase Module Position, Multistore, OCFilter та Remarketing.
- PHP 8.3 запуск завершився fatal error на `catalog/model/module/uc/uc71.php`: файл закодовано ionCube Encoder для PHP 7.1. Loader у `catalog/model/module/ukrcredits.php` вибирає `uc71.php` для всіх PHP >= 7.1.
- PHP 8.3 також генерує численні dynamic-property deprecation у core/OCMOD cart classes, Request, Session DB та OCFilter.
- Активні Branched Sitemap і SEO URL Generator містять видалений у PHP 8 синтаксис string offsets через `{}`.
- Знайдено 36 ionCube-закодованих PHP-файлів; сумісність усіх активних модулів не підтверджена.
- PHP error log містить credential БД у stack trace. Його значення не внесене в цей brief.
- Git branch `develop` чиста; під час аудиту файли проєкту, БД і конфігурацію не змінювали.

### Оцінка ризику

- Critical: ionCube/Ukrcredits блокує PHP 8.3; credential у журналі потребує ротації.
- High: поточні OCMOD уже частково не застосовуються; оновлення ядра може зламати додаткові search/replace операції.
- High: PHP 8-incompatible syntax у активних SEO-компонентах.
- High: старі OCMOD можуть повторно внести PHP 8.2/8.3-incompatible core code поверх ocStore 3.0.4.1.
- Medium: `utf8_encode`/`utf8_decode`, `${var}`, `each()` і `create_function()` у сторонньому коді; частина компонентів неактивна або статус не підтверджений.

### Припущення

- Перехід не можна безпечно виконувати простим накладанням файлів; потрібен тристоронній diff і поетапна перевірка OCMOD. Це технічний висновок, а не погоджене рішення про спосіб міграції.

## План / етапи

1. Отримати PHP 8.3-сумісні версії критичних ionCube-модулів, насамперед Ukrcredits.
2. Ротувати credential, що потрапив у журнал, та безпечно налаштувати показ/логування помилок.
3. Додати локальні чисті upstream-копії 3.0.3.7 і 3.0.4.1 та виконати тристороннє порівняння.
4. Скласти матрицю 48 активних OCMOD, 56 Events і ключових інтеграцій з їх сумісністю.
5. На ізольованій копії виконати PHP 8.3 lint, refresh OCMOD і функціональні smoke tests: storefront, admin, login, cart, checkout, payments, shipping, feeds, cron, 1C.

## Результат

Попередній read-only аудит завершено. Baseline і блокери зафіксовано. Оновлення, виправлення та функціональна перевірка не виконувалися. Незалежного QA/security review не було.

## Аналіз офіційного diff-архіву

Date: 2026-11-16

### Межі перевірки

- Аналіз виконано read-only: файли магазину, БД, Git, PHP, OCMOD і сервер не змінювалися.
- Використано локальні офіційні архіви та їх розпаковані дерева: ocStore 3.0.3.7 `uk(onlyforUkraine)`, ocStore 3.0.4.1 `uk-en(UkraineGlobal)` і diff 3.0.3.7 → 3.0.4.1.
- ZIP-архіви пройшли перевірку цілісності; списки шляхів і розміри відповідають розпакованим деревам.
- Generated modification cache і сторонні бібліотеки не аналізувалися текстово без потреби.

### Повнота diff

- Повний архів 3.0.3.7 містить 4 854 файли, повний архів 3.0.4.1 — 4 873, diff — 2 533.
- 2 527 файлів diff збігаються з відповідними файлами повної 3.0.4.1.
- У diff є 6 зайвих `.gitignore` сторонніх бібліотек, яких немає у повному архіві 3.0.4.1; переносити їх не потрібно.
- Diff не є повним патчем між наданими повними деревами: він не містить 380 доданих файлів `en-gb` і не описує 1 052 видалення.
- Із 1 052 видалених шляхів 886 належать `system/storage/vendor`; решта 166 включають старі payment controllers/models/templates, DB drivers та assets.
- Після нормалізації лише CRLF/LF у diff є 908 файлів без зміни вмісту між наданими A і C. Це пов'язано зі зміною комплекту локалізації `UK-EN-RU` → `UK-EN` та форматом офіційного overlay-архіву.
- Висновок: diff можна використовувати як первинний список накладання, але повноту оновлення, видалення і локалізацію потрібно визначати за повними деревами.

### Тристороннє порівняння файлів diff

Після контрольних сум і відкидання лише різниці кінців рядків:

- 1 253 файли магазину відповідають чистій 3.0.3.7 — можна замінити версією C.
- 1 184 уже відповідають 3.0.4.1.
- 40 відсутні в магазині — це стандартні нові файли.
- 44 мають зміни і магазину, і релізу: 19 кодових/шаблонних файлів та 25 файлів `en-gb`.
- 6 містять власні зміни, але офіційно не змінювалися.
- Початкове порівняння точних checksum дало 317 подвійно змінених файлів; детальна перевірка показала, що 298 із них відрізнялися лише кінцями рядків.

### Проблемні власні зміни

- High: `robots.txt` — значне перекриття власних та upstream-правил; потрібне ручне об'єднання.
- High: `admin/view/stylesheet/bootstrap.css` — інша або перегенерована збірка, тоді як upstream замінює практично весь файл; потрібно встановити походження, не об'єднувати автоматично.
- High: `admin/controller/sale/order.php`, `admin/model/sale/order.php`, `admin/view/template/sale/order_info.twig` — власне відображення базової/акційної ціни та залежність від `original_price`; переносити разом і звірити зі схемою БД.
- High: `catalog/controller/information/contact.php` — rate limit та зовнішній CRM webhook; upstream змінює mail-код. Під час перенесення не логувати персональний payload.
- High: `catalog/controller/product/{category,manufacturer,product,search,special}.php` і `catalog/model/catalog/product.php` — одиниці виміру, кратність, каталоги виробника та фільтр `price > 0`; ці файли одночасно модифікують Showcase, OCFilter, Ukrcredits та інші OCMOD.
- Medium: `catalog/view/theme/default/template/product/product.twig` — `text_multiplicity` розташований поряд зі змінами upstream.
- High: `index.php` і `system/startup.php` — JetCache timing та завантаження `framework.php` через `modification()`; текстового перекриття немає, але це bootstrap-код, тому призначення потрібно підтвердити перед переносом.
- Medium: `admin/view/template/common/filemanager.twig`, `admin/view/template/catalog/product_form.twig` і default mail template — локальні Twig-виправлення слід переносити окремими малими змінами.
- Medium: 25 наявних у магазині `en-gb` файлів відрізняються від цільового комплекту; потрібне ручне рішення щодо локалізації.

### OCMOD, що потребують адаптації

- ShowCase Theme: у 3.0.4.1 зникли щонайменше дві точки вставлення; окремо не знаходиться точка cart total.
- Product main image option: не знаходиться `$option_data = array()` у checkout cart.
- Seotitle Generator: не знаходяться три точки, включно з власним `text_multiplicity`.
- OCFilter: сім пошуків відсутні, десять цільових шляхів більше не існують; поточний OCMOD log уже містить aborted/skipped операції.
- Ukrcredits: основний OCMOD втрачає точки в order/config; admin-order OCMOD abort; Showcase fix знаходить лише малу частину точок. Окремо залишається підтверджений ionCube-блокер PHP 8.3.
- Remarketing All In One: щонайменше три актуальні точки зникли; зачіпає order, customer, contact і cart.
- SeoPro/Octemplates Blog: базові точки у новому `system/library/seopro.php` переважно збереглися, але файл суттєво оновлений; потрібна семантична перевірка routing і cache.
- Startup/Engine: точка OCFilter у router збереглася; старий `simple_twig_fix` більше не відповідає новому Twig API.
- Multistore: поточний OCMOD уже має пропущені операції та зачіпає змінені product/order файли; повний XML недоступний серед локальних OCMOD-файлів, тому ризик частково невизначений.
- HPMrr: 15 пошукових точок не знаходяться у 3.0.4.1.
- У перевірених локальних XML не знайдено явного внесення видаленого PHP 7-синтаксису. Для DB-only OCMOD та закодованого Ukrcredits це не підтверджено.

### Рекомендований порядок наступного етапу

1. Скласти явний список 1 052 застарілих шляхів: що потрібно видалити, а що залишити через залежності встановлених extensions.
2. Погодити політику для `en-gb` і зберігання додаткових мов магазину.
3. Підготувати ручний перенос 19 кодових/шаблонних змін поверх чистої 3.0.4.1.
4. Адаптувати OCMOD у порядку Startup/SeoPro → Showcase/OCFilter → Cart/Checkout/Multistore → Ukrcredits/Remarketing.
5. Лише після цього на ізольованій копії виконати refresh OCMOD, PHP 8.3 lint і функціональні smoke tests.

### Статус етапу

Аналіз diff завершено. Оновлення і виправлення не виконувалися. Функціональна сумісність не перевірена. Незалежного QA/security review не було.

## Реєстр компонентів для ручного перегляду — CORE та EXTENSIONS

Date: 2026-11-16

Цей розділ фіксує попередню інвентаризацію без компонентів THEME. Поле «Рішення» навмисно залишене порожнім. Штатні компоненти ocStore не внесені як сторонні extensions, але їхні прямі зміни враховані в CORE.

### Контроль повноти

| Джерело | Виявлено | Прив’язано |
|---|---:|---:|
| `oc_extension` | 106 | 106: 48 штатних ocStore, 58 сторонніх/власних |
| `oc_modification` | 59: 48 активних, 11 неактивних | 59 |
| Файлові OCMOD | 35: 30 `.ocmod.xml`, 5 вимкнених `.ocmod.xml_` | 35 |
| `oc_event` | 57: 56 активних, 1 неактивний | 57 |
| `extension_install` | 96 | 95; 1 нерозпізнаний |
| `extension_path` | 3 298 шляхів для 42 пакетів | Враховано через відповідні компоненти |

У цьому розділі: 8 наборів прямих змін CORE і 61 логічний компонент EXTENSIONS. Компоненти THEME за проханням власника тут не повторюються й описані окремим розділом нижче.

### CORE — прямі зміни стандартного ядра

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| CORE-001 | Ціни та `original_price` у замовленні | Замовлення | Custom | Присутній у файлах | Так, підтверджено | Базова/акційна ціна в admin order; controller, model і `order_info.twig`; залежить від поля `original_price` | |
| CORE-002 | Одиниці, кратність і каталожна логіка товарів | Каталог | Custom / Mixed | Присутній у файлах | Так, підтверджено | Одиниці виміру, кратність, каталоги виробника, `price > 0`; перетинається з ShowCase, OCFilter, Ukrcredits та іншими OCMOD | |
| CORE-003 | Контактна форма → зовнішня CRM | Інтеграції | Custom | Присутній у файлах | Так, підтверджено | Rate limit і CRM webhook у `catalog/controller/information/contact.php` | |
| CORE-004 | Bootstrap JetCache | Продуктивність | Mixed | Присутній у файлах | Так, підтверджено | Timing у `index.php`, завантаження `framework.php` через `modification()`; пов’язано з EXT-ADM-008 | |
| CORE-005 | Власні правила `robots.txt` | SEO | Custom | Присутній у файлах | Так, підтверджено | Власні правила індексації та блокування URL | |
| CORE-006 | Власна збірка Bootstrap CSS адмінки | Адміністративний UI | Unknown | Присутній у файлах | Так, походження Unknown | Змінений або перегенерований `admin/view/stylesheet/bootstrap.css` | |
| CORE-007 | Локальні Twig/mail-виправлення | Адміністративний UI | Custom / Unknown | Присутній у файлах | Так, підтверджено | File manager, форма товару та стандартний mail template | |
| CORE-008 | Локальні `en-gb` файли | Локалізація | Mixed | 25 файлів | Так, підтверджено | Локалізація, що не збігається з цільовим комплектом 3.0.4.1 | |

### EXTENSIONS — каталог, імпорт і робота з товарами

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-CAT-001 | HPMrr 1.5.0 / KJ | Каталог | Vendor | Частково активний | Unknown | Групування/зв’язування моделей; `hpmrr_main` активний, 5 додаткових XML вимкнені; використовує `kjhelper` | |
| EXT-CAT-002 | NKF Similar Products 1.22 | Каталог | Mixed | Активний instance та OCMOD | Так | Схожі товари; адаптація для пріоритетних вкладок ShowCase | |
| EXT-CAT-003 | Brand Delivery Days 1.0.0 | Каталог/доставка | Custom | Активний | Так | Строки відправлення за брендами; інтеграція з Multistore | |
| EXT-CAT-004 | Brand Files / Documents 1.1.2 | Каталог | Custom | Активний OCMOD | Так | Файли й документи на сторінці виробника | |
| EXT-CAT-005 | Downloadable Files 1.3.2 | Каталог | Vendor | Активний OCMOD | Unknown | Завантажувані файли товарів | |
| EXT-CAT-006 | Product Files Bulk Import 1.1.0 | Імпорт | Unknown | Встановлений, статус Unknown | Unknown | Масове завантаження файлів товарів | |
| EXT-CAT-007 | Short Description / VRCS 1.0 | Каталог | Vendor | Активний | Unknown | Короткий опис товару; extension + OCMOD | |
| EXT-CAT-008 | Replace Description | Каталог | Unknown | Встановлений, статус Unknown | Unknown | Пакетна заміна описів | |
| EXT-CAT-009 | Price Control | Каталог | Vendor | Активний | Unknown | Керування цінами товарів | |
| EXT-CAT-010 | Receipt | Замовлення/товари | Unknown | Встановлений, статус Unknown | Unknown | Квитанції та журнал квитанцій | |
| EXT-CAT-011 | Spinner by minimum quantity 2.0 | Каталог/кошик | Vendor | Активний OCMOD | Unknown | Зміна кількості кратно мінімальній | |
| EXT-CAT-012 | Categories in Manufacturer 1.0 | Каталог | Vendor | Активний OCMOD | Unknown | Категорії на сторінці виробника | |
| EXT-CAT-013 | Autocalc Price Option 4.1.8 | Каталог | Unknown | Залишок package record | Unknown | Автоперерахунок ціни опцій; чинної extension/OCMOD-реєстрації немає | |
| EXT-CAT-014 | Universal Import Export Pro | Імпорт/експорт | Vendor | Встановлений; файловий OCMOD | Unknown | Імпорт/експорт і `univ_import_cron.php`; package 3.7.1, XML 3.6.1 | |
| EXT-CAT-015 | Export/Import Tool 4.17 / mhccorp | Імпорт/експорт | Vendor | Активний OCMOD | Unknown | Масовий імпорт/експорт; власні spreadsheet-бібліотеки | |
| EXT-CAT-016 | SimplePars | Парсинг/cron | Vendor | Файли й OCMOD присутні | Unknown | Парсинг каталогів; `admin/sp_cron.php`; cron-таблиці є, активних task-рядків немає | |
| EXT-CAT-017 | Custom Popup | Каталог/UX | Unknown | Файли присутні, status Unknown | Unknown | Власні popup-блоки | |

### EXTENSIONS — фільтри, checkout, кошик і знижки

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-FLT-001 | OCFilter 4.8.0.19.1 | Фільтри/SEO | Vendor | Активний, 2 Events | Unknown | Фільтрація, SEO-сторінки, sitemap і cron; має ShowCase adapter | |
| EXT-FLT-002 | Filterit | Checkout | Vendor | Частково активний | Unknown | Правила доставок/оплат; module status=0, але OCMOD активний і total зареєстрований; package 2.7.5, OCMOD 2.5.0 | |
| EXT-FLT-003 | Simple checkout/registration | Checkout | Mixed | Активний | Так | Спрощений checkout/реєстрація; URL rewrite, modern registration design і custom cookie/UI-зміни | |
| EXT-FLT-004 | Shipping Data | Checkout | Vendor | 2 активні OCMOD | Unknown | Дані доставки в адмінці та Simple checkout | |
| EXT-FLT-005 | Discounts Pack 1.5.2.0 | Знижки | Vendor | Частково активний | Unknown | Знижки за категорією, групою, лояльністю, брендом, сумою й об’ємом; частина totals вимкнена | |
| EXT-FLT-006 | No Coupon for Special Products 1.1 | Знижки | Vendor | Активний OCMOD | Unknown | Заборона купона для акційних товарів | |
| EXT-FLT-007 | Disable payment/shipping by manufacturer 1.0 | Checkout | Custom | Активний OCMOD | Так | Приховування способів оплати й доставки для визначених виробників | |
| EXT-FLT-008 | Cart Threshold Reminder 1.1 | Кошик | Custom | Активний OCMOD | Так | Нагадування про поріг у popup cart | |
| EXT-FLT-009 | Manufacturer Discount Cap 1.6.0 | Знижки/CRM | Custom | Активний OCMOD | Так | Ліміт знижки за брендом у Simple, замовленні та CRM; пов’язано з EXT-FLT-005 і CORE-001 | |
| EXT-FLT-010 | Persistent customer/cart 1.3.1 | Авторизація/кошик | Custom | Активний | Так | Постійний login, гостьові wishlist/cart | |
| EXT-FLT-011 | Abandoned Carts + Karat restore | Кошик/маркетинг | Mixed | Активні OCMOD | Так | Звіт покинутих кошиків і відновлення опцій | |
| EXT-FLT-012 | Repeat whole order 1.0.1 | Кабінет/замовлення | Custom | Активний OCMOD | Так | Повторне додавання всього замовлення до кошика | |

### EXTENSIONS — SEO та товарні фіди

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-SEO-001 | Branched Sitemap 1.14.3 / Serge Tkach | SEO | Vendor | Активний | Unknown | Розгалужений sitemap | |
| EXT-SEO-002 | SEO URL Generator Pro 3.5.8 / Serge Tkach | SEO | Vendor | Активний | Unknown | Генерація SEO URL; має ShowCase adapter | |
| EXT-SEO-003 | SEO FAQ 1.1.4 / opencartbot | SEO/контент | Vendor | Активний | Unknown | FAQ для товарів, категорій, виробників і сторінок | |
| EXT-SEO-004 | UniXML | Фіди/маркетплейси | Vendor / Mixed | Активний | Ймовірні локальні профілі | XML-фіди Google, Prom, Rozetka, Epicentr та інших майданчиків | |
| EXT-SEO-005 | Smart SEO relinking | SEO | Vendor | Залишок package/files, status Unknown | Unknown | SEO-перелінковка; package `[dev-opencart.com]` | |

### EXTENSIONS — платежі

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-PAY-001 | Ukrcredits 1.1.0 / Stealth | Платежі/кредит | Vendor | Активний | Unknown | Основний платіж і 8 банківських підтипів; 4 файлові OCMOD, admin-order API, стікери та ShowCase fix | |
| EXT-PAY-002 | Mono legacy payment | Платежі | Unknown | Активний Event, extension row відсутній | Unknown | Старий `payment/mono`; Event `payment_mono` | |
| EXT-PAY-003 | MonoPay API 1.6.7 | Платежі | Vendor | Активний | Unknown | Онлайн-оплата Monobank; extension, OCMOD, бібліотека й order Event | |
| EXT-PAY-004 | Payment Discount / `desconto_tipo_pagamento` | Платежі/знижки | Vendor | Активний total | Unknown | Знижка залежно від способу оплати | |

Стандартні Bank Transfer, Cheque, COD і LiqPay враховані серед штатних extensions ocStore і тут не дублюються.

### EXTENSIONS — доставка і склади

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-SHP-001 | Nova Poshta | Доставка | Vendor | Активний | Unknown | Відділення/адреси й cron-оновлення довідників | |
| EXT-SHP-002 | Multistore / Мультисклад + самовивіз | Склади/доставка | Mixed | Активний | Так, через EXT-CAT-003 | Залишки за складами й самовивіз; module + shipping extension + OCMOD | |

### EXTENSIONS — інтеграції, CRM та авторизація

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-INT-001 | NeoSeo Exchange 1C | 1С/обмін | Vendor | Активний | Unknown | Обмін товарами й замовленнями; module, OCMOD і `export/neoseo_exchange1c.php` | |
| EXT-INT-002 | SendPulse 2.1.1 | CRM/маркетинг | Vendor | Активний | Unknown | Передавання даних у SendPulse | |
| EXT-INT-003 | Checkbox ПРРО 1.5 / KachurakNazar | Фіскалізація | Vendor | Файловий OCMOD присутній | Unknown | Програмний РРО та cron-бібліотека | |
| EXT-INT-004 | Karat Google account login 1.0.2 | Авторизація | Custom | Активний | Так | Реєстрація і вхід через Google | |
| EXT-INT-005 | Telegram Store | Сповіщення | Unknown | Неактивний Event | Unknown | Сповіщення при зміні історії замовлення | |

CRM webhook контактної форми внесено як CORE-003, щоб не дублювати один механізм.

### EXTENSIONS — маркетинг

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-MKT-001 | Remarketing All In One Pro 8.1 | Маркетинг/аналітика | Vendor | Активний | Unknown | Google, GA4, Facebook, TikTok, Telegram, feed і quick-order інтеграції; 3 файлові OCMOD | |
| EXT-MKT-002 | Viber/WhatsApp buttons 1.10 / Webxperia | Комунікації | Vendor | Активний OCMOD | Unknown | Кнопки месенджерів | |
| EXT-MKT-003 | TopBar Message / REDS | Маркетинг/UI | Vendor | Активний OCMOD | Unknown | Верхній інформаційний банер | |

### EXTENSIONS — адміністративні інструменти, медіа та продуктивність

| ID | Назва | Група | Походження | Активність | Власні зміни | Призначення | Рішення |
|---|---|---|---|---|---|---|---|
| EXT-ADM-001 | Coupon/Voucher Generator 1.0 | Адміністрування | Vendor | Активний OCMOD | Unknown | Масова генерація купонів і ваучерів | |
| EXT-ADM-002 | Lost Orders 1.0 | Замовлення | Vendor | Активний OCMOD | Unknown | Відстеження помилкових/незавершених замовлень | |
| EXT-ADM-003 | OCMOD install-folder fix 1.0 | Інсталятор | Vendor | Активний OCMOD | Unknown | Виправлення інсталяції пакетів з `install` | |
| EXT-ADM-004 | Admin copy buttons 1.2 / Webxperia | Адміністративний UI | Vendor | Активний OCMOD | Unknown | Кнопки копіювання в адмінці | |
| EXT-ADM-005 | Better Order List 1.1 / Webxperia | Замовлення | Vendor | Активний OCMOD | Unknown | Розширений список замовлень | |
| EXT-ADM-006 | Ajax Edit Product in Line 3.0 | Каталог/admin | Vendor | Активний OCMOD | Unknown | Inline-редагування товарів | |
| EXT-ADM-007 | WebP support/upload | Медіа | Mixed | Активні OCMOD | Так, частково | Vendor WebP 2.1 плюс Karat WebP Upload 1.0.2 | |
| EXT-ADM-008 | JetCache 41.0 | Продуктивність | Vendor / Mixed | Module активний; 11 DB OCMOD неактивні | Ймовірні прямі зміни CORE-004 | Кеш, minify, proxy і bootstrap timing | |
| EXT-ADM-009 | Admin language package | Локалізація | Unknown | Залишок package record | Unknown | `adminlang.ocmod.zip`; чинних paths/OCMOD немає | |
| EXT-ADM-010 | `domovyk` dashboard residue | Dashboard | Unknown | Файл присутній; extension row відсутній | Unknown | Альтернативне написання штатного `domovoy` dashboard | |
| EXT-ADM-011 | Karat Speed/SQL profiler packages | Діагностика | Custom | Залишок, неактивний | Так | Історичні Speed Profiler і SQL Profiler v2/v2.1; чинних OCMOD/paths немає | |
| EXT-ADM-012 | `custom.ocmod.zip` | Нерозпізнаний | Unknown | Залишок package record | Unknown | Назву/призначення локально не встановлено; немає paths і чинного OCMOD | |
| EXT-ADM-013 | Currency Fixer | Валюти | Unknown | Неактивний | Unknown | `currency_fixer_status=0`, extension row відсутній | |

### Контроль невизначеностей

- Походження `Unknown`: CORE-006; EXT-CAT-006, EXT-CAT-008, EXT-CAT-010, EXT-CAT-013, EXT-CAT-017; EXT-PAY-002; EXT-INT-005; EXT-ADM-009, EXT-ADM-010, EXT-ADM-012, EXT-ADM-013.
- Неприв’язаних поточних OCMOD немає: 59/59 DB-записів і 35/35 файлових XML зіставлено.
- Неприв’язаних Events немає: 57/57 зіставлено; 33 штатні core-events, 20 ShowCase, 2 OCFilter, 1 Mono і 1 неактивний Telegram.
- Єдиний нерозпізнаний package record: `extension_install_id=4`, `custom.ocmod.zip` — EXT-ADM-012.
- `modification_backup` містить 215 історичних записів; вони не вважаються чинними OCMOD або окремими компонентами.

## Уточнення версії та власних змін OCTemplates ShowCase

Date: 2026-11-16

### Перевірено

- Встановлена тема — **OCTemplates ShowCase 1.8**, а не 2.7.1. Це підтверджено полем `private $version = '1.8'` у встановленому `admin/controller/extension/theme/oct_showcase.php` і файловим порівнянням із локальним пакетом `OCTemplates-ShowCase-1.8.zip`.
- Значення `1.1.0` у `system/oct_showcase_theme.ocmod.xml` є версією OCMOD, а не версією теми.
- ZIP 1.8 пройшов перевірку цілісності; SHA-256: `b510a84c0e5bad2ba8f405c18c3069f83317599f4c3c58bc41a2db490db97817`.
- Із 1 095 файлів чистого пакета 1.8: 1 045 точно збігаються з магазином, 1 відрізняється лише CRLF/LF, 49 мають зміни, відсутніх файлів немає.
- Контрольне порівняння з локальним пакетом 2.7.1 дало лише 776 точних збігів, 1 різницю лише CRLF/LF, 187 змінених і 151 відсутній файл. Отже пакет 2.7.1 не є базисом встановленої теми.
- Серед 49 змінених vendor-файлів: 2 admin, 8 catalog controllers/models, 6 мовних, 31 файл `catalog/view/theme/oct_showcase` і 2 OCMOD у `system`.
- Підтверджені зміни охоплюють кратність/мінімальну кількість у cart і product, `length_class_id`, CRM/KeepinCRM callback і stock notifier, header/footer/menu, product stickers, товарні картки, mail замовлення, blog article, CSS/SVG/font loading, SEO-title OCMOD та основний ShowCase OCMOD.
- Додатково знайдено 100 theme-related файлів поза чистим пакетом 1.8. До них входять резервні копії (`*_original`, `*_оріг`, `uk-ua old`), інтеграція Simple checkout, Karat Google Login/reorder/header, Brand Files/Documents, Abandoned Cart Restore, NKF Similar Products, Ukrcredits ShowCase fix та додаткові WebP/sticker/dynamic stylesheet файли. Це суміш власних доповнень, інтеграцій і резервних копій, а не 100 прямих змін vendor-теми.

### Вплив на реєстр компонентів

- `THEME-001` слід читати як `OCTemplates ShowCase 1.8`, походження `Mixed`, власні зміни підтверджені.
- Власні відхилення від чистого пакета підтверджені також для OCT Blog, Benefits, Category Wall, Product Modules, Slideshow Plus, Product Stickers, storefront services і ShowCase adapters/Karat frontend layer.
- Для OCT Banner Plus і OCT Product Views прямих змін базових файлів пакета 1.8 цим порівнянням не підтверджено; зовнішні OCMOD та інтеграції враховуються окремо.
- Загальна кількість логічних компонентів реєстру не змінилася.

### Межі перевірки

- Перевірка виконана read-only; файли магазину, БД, Git, OCMOD, Events і конфігурація не змінювалися.
- Значення `theme_oct_showcase_version` у БД повторно не прочитано: контейнер MariaDB на момент контрольного SELECT був зупинений. Версію підтверджено кодом і повним файловим зіставленням пакета.
- Функціональну поведінку 49 змінених файлів не тестували; це інвентаризація відхилень, а не перевірка сумісності чи рішення про перенесення.

## Відкриті питання

- Чи доступна оновлена PHP 8.3-збірка Ukrcredits та інших ліцензійних ionCube-модулів?
- Які власні зміни внесені безпосередньо в ядро поза OCMOD/Events?
- Чи підтвердить репетиція поетапний порядок і час відкату для свіжої копії Production DB?
- Які платежі, доставки, integrations і cron jobs є обов'язковими для acceptance testing?

## Аудит БД від 2026-12-03

- Read-only порівняння всіх чотирьох джерел завершено. Чисті SQL обох релізів доступні в `upstream/`. Методика, докази і мапа змін збережені в [окремому звіті](../reports/2026-12-03-ocstore-database-audit.md). Попередні записи вище описують стан на дату кожної перевірки.
- Єдина зміна штатного DDL в основних SQL релізів — `DEFAULT 0` для `oc_event.sort_order`. Legacy має 316 таблиць, Upgrade — 227. З 114 Legacy-таблиць, відсутніх в Upgrade, 63 містять дані.
- У D підтверджено ShowCase 2.8.0 і код Ukrcredits 1.4.5 з PHP-гілкою `uc83.php`. Код критичних інтеграцій, робочі способи оплати, доставки, 1C, checkout і сумісність на PHP 8.3 потребують функціональної перевірки.
- За підсумками аудиту запропоновано мігрувати на копії Legacy з кодом Upgrade, явними змінами схеми та вибірковим перенесенням цільових налаштувань. Штатний історичний wizard має руйнівні для цього сценарію кроки.

## Поетапний план і Baseline 0 від 2026-12-03

- [Чинний план](../reports/2026-12-03-ocstore-migration-plan.md) спирається на повну копію Legacy в Migration DB зі збереженням InnoDB, даних, ID і зв’язків. Послідовність після Baseline 0 уточнено 2026-12-04 у розділі нижче.
- Затверджено OCT Smart Checkout. Simple й старий ShippingData для Simple лишаються історичними. `SD Admin` перевіряється з Новою поштою, актуальний checkout-модифікатор — з OCT Smart Checkout. NeoSeo Exchange 1C і Checkbox лишаються неактивними зі збереженими даними. MonoPay API — основний платіж.
- Universal Import/Export Pro мігрується окремо, з перевіркою перетинів з UniXML та Multistore. Власну інтеграцію KeepinCRM і фіскалізацію перевірити без реальних викликів; майбутню синхронізацію залишків винесено за межі міграції.
- Підготовлено окремий webroot і Compose-профіль, створено backups, Legacy відновлено до Migration DB і виконано read-only preflight. [Інструкція Baseline 0](../reports/baseline-0-preparation.md) фіксує результат, контрольні точки й процедуру відкату. SQL-пакети застосовано. Baseline 0 на PHP 8.3.36 пройшов функціональні тести ядра, rollback і чистий smoke test. Міграція бізнесових модулів ще не розпочата.

### 2026-12-03 — стан етапу 01 «Мультисклад»

[Preflight, порівняння версій і перевірки](../reports/01-multistore-preflight.md) виконано у відгалуженні Migration. Модуль 2.3 і OCMOD 1 підготовлено до подальшої перевірки. Активація очікує погодження обробки 1 035 потрійних товарно-складських ключів і рішення щодо ролі складу 5 у стандартному відображенні та самовивозі. Перевірено відновлення точки до пакета, дії адмінки без активації XML і checkout Baseline. Контрольна точка `01-multistore` очікує приймання.

## 2026-12-04 — погоджена стратегія після Baseline 0

- Baseline 0 завершено. Наступна ціль після окремого доручення — [Baseline 1 зі штатним ShowCase 2.8.0](../reports/baseline-1-showcase-plan.md) з оригінального ZIP у `upstream/`. Upgrade — довідник БД, налаштувань і залежностей. Історичні дані, settings й прив’язки залишаються в Migration DB. Активний профіль складається зі штатних defaults і мінімально потрібних залежностей. Демо-імпорт, руйнівні setup-процедури й Legacy-правки теми поза цим кроком.
- Після приймання `baseline-1-showcase` кожен погоджений модуль мігрується окремо на базовій темі, включно з його адаптерами, PHP, Events, OCMOD, відображенням даних і потрібними функціональними правками. Решта власних змін, налаштувань, оформлення й оптимізація теми — після основних модулів.
- Мультисклад призупинено на [наявному preflight](../reports/01-multistore-preflight.md). Збережено патч, обидва SQL-скрипти, перевірки, передміграційну точку і відкриті питання. Повернення до пакета потребує повторення перевірок на базовому ShowCase та погодження дублікатів, складу 5 і статусів.
- Мінімальний профіль визначено статично. Ліцензія тестового домену, PHP 8.3, реальні точки OCMOD та відкат перевіряються при виконанні. Код, схему, дані і runtime ShowCase ще не застосовано.

## 2026-12-07 — Baseline 1 зі штатним ShowCase

- [Baseline 1](../reports/baseline-1-showcase-plan.md) виконано й перевірено в окремій Migration. Архівний штатний код, 10 Events ShowCase, 4 файлові XML, штатний checkout, п’ять порожніх таблиць лістингів. Виправлено strict-mode дефолти клієнта й категорії. Історичні settings, ID, контент і прив’язки збережено з неактивним старим профілем.
- Проходять штатні checkout гостя та покупця, вітрина й адмінка, запис і повторне читання синтетичних товару/категорії та smoke відкату. Створено чистий `baseline-1-showcase`, схеми та рядки 321 таблиці відтворено в новому порожньому томі. Повтор пакета дав no-op.
- [Мультисклад](../reports/01-multistore-preflight.md) залишається призупиненим. Рішення щодо 1 035 потрійних ключів, ролі складу 5 та статусів і повторний preflight на ShowCase потрібні після окремого доручення.


## 2026-12-07 — основне середовище після Baseline 1

Upgrade на `http://karat-upgrade.dev.localhost/` накопичує прийняті пакети від `baseline-1-showcase` і включає зміни Baseline 0. Legacy є джерелом історичних даних, коду й медіа. Для порівняння з попереднім Upgrade використовуємо перевірений резервний комплект `data/3.0.4.1/backups/pre-baseline-1-upgrade/`. Контрольні точки зберігають код, дані, конфігурацію та результати тестів. Ризикові зміни й smoke із записом виконуються у тимчасових ізольованих копіях. Постійні робочі контейнери завершених Baseline замінено контрольними точками та відновлюваними архівами.

Зберігаємо ліцензію ShowCase, внутрішню мережу PHP/DB, MailHog і strict mode. Мультисклад чекає на погодження відкритих рішень. Наступний пакет починається за окремим дорученням. [Чинний план](../reports/2026-12-03-ocstore-migration-plan.md)
