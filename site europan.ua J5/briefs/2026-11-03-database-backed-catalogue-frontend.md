# Database-backed catalogue frontend

## Goal and scope

Replace the ProductFamily demonstration source and the static catalogue card
with read-only Joomla frontend queries over the imported four-table catalogue.
Preserve the existing product route and presentation template, enforce normal
publication/access/language visibility, and do not publish imported drafts.

## Implemented

- `DatabaseProductFamilyProvider` reads one published Product, its Category,
  Specification JSON, and published Variants, then maps them to the existing
  ProductFamily presentation contract.
- The component DI binding now selects the database provider instead of the
  fixture provider.
- `CategoriesModel` groups published Products under published component
  categories and derives each published Variant count.
- The catalogue template renders each category as a table of Product rows with
  linked names, ТУ/ДСТУ numbers, nominal voltage, and published Variant counts,
  plus a clear empty state. Product sections tolerate missing imported content,
  and document paths use a strict canonical local `media/` allowlist.
- Product/category state, view levels, and language are enforced. The numeric
  product id is bound as an integer; all template data remains context-escaped.

## Verification

- PHP 8.3 syntax checks passed for all changed PHP files.
- Anonymous `GET /catalog-cables` returned HTTP 200 with 35 category tables,
  105 Product rows, and 105 Product links after the row-layout change.
- Anonymous `GET /catalog-cables` returned HTTP 200 and the expected empty
  published-catalogue state. Direct access to draft product 1 returned 404.
- Product 1 mapping smoke check returned three description blocks, four
  construction rows, two electrical groups, four thermal rows, three document
  entries, and one standards entry.
- An isolated transaction temporarily exposed product 1 Variants to the
  mapper: all 90 mapped successfully, then rollback left zero published
  Variants.
- URL allowlist runtime checks accepted normal ASCII/Unicode media paths and
  rejected traversal, encoded traversal, query/fragment, backslash, and empty
  segments.
- Independent security review found no high/critical issue. Its URL-hardening
  finding was fixed and rechecked. The only residual low risk is unpaginated
  Variant rendering; the current maximum family has 185 rows.

## Local publication and acceptance

At the owner's explicit request, all 35 non-root Categories, 105 Products, and
5,935 Variants were published in the local MariaDB in one verified transaction.
The catalogue returned 35 category sections and 105 product links; product 1
returned HTTP 200 and rendered 90 Variant rows. No published Product referenced
an unpublished Category and no published Variant referenced an unpublished
Product.

This local publication does not approve the same operation on production.
Imported technical and certification wording includes draft/placeholder text
and still requires subject-matter review before production publication. Visual
browser interaction checks for tabs, filters, and responsive layout also remain
manual acceptance work.

## Окремі дані hero товару, 2026-11-29

- Погоджено три nullable колонки `description TEXT`, `badges JSON`, `kpis JSON` у `#__cables_products`. `badges` містить до чотирьох об’єктів `{label,color}`, кольори `orange`, `green`, `blue`, `purple` відповідають чинним CSS-класам. `kpis` містить до трьох `{value,label}`. Порядок JSON-масиву відповідає порядку показу. Лічильник маркорозмірів автоматичний.
- SQL NULL зберігає попереднє відображення для кожного з трьох полів. Порожній рядок опису або порожній масив явно приховує відповідну ручну групу. Форму JSON, рядкові типи і кольори перевіряє провайдер. Шаблон екранує вивід. Адмінформа та імпорт цих полів залишаються окремим етапом.
- Joomla `0.5.2` застосовано до dev після перевірки резервної копії та ізольованої репетиції. DDL збігся з чистою інсталяцією. У всіх 185 товарів нові поля лишилися NULL, старі значення не змінилися. Перевірено тестові JSON, формування та екранування HTML, порожні значення й автоматичний лічильник. На dev каталог і товар повернули HTTP 200. Дамп `data/backups/com_cables_pre_hero_20261129_JQ9tII.sql.gz`.

## Публікація та порядок товарів, 2026-11-29

- Власник погодив `published TINYINT` та `ordering INT` у `#__cables_products`, обидва за замовчуванням 0. У dev усі 185 наявних товарів залишено опублікованими. Товар публічний за власного `published=1` і видимості категорії та її предків. Попередня поведінка прямого доступу для опублікованого товару без категорії збережена. Каталог сортує товари в межах категорії за `ordering,name,id`.
- Joomla `0.5.3` застосовано після ізольованої репетиції й відновлення дампа `data/backups/com_cables_pre_product_state_20261129_0Zu4BM.sql.gz`. Метадані збігаються з чистою інсталяцією, старі поля товарів і кількості збережено. Перевірено ручне сортування, приховані товари, успадковану видимість і дефолти нових записів. У dev каталог із 185 товарами й сторінка товару повернули HTTP 200. Інші системні поля належать наступному етапу адмінчастини.
