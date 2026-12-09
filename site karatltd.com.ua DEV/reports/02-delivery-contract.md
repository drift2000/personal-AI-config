# Дані доставки Нової пошти у Legacy

## Фактичний запис

| Значення | Джерело в Legacy |
|---|---|
| Спосіб і тип | `oc_order.shipping_code` зберігає код методу й тип доставки. У зрізі 3 527 `novaposhta.department` і 221 `novaposhta.doors`. `shipping_method` містить назву, показану покупцеві. |
| Область і населений пункт | `shipping_zone`, `shipping_zone_id` та `shipping_city`. Збережені значення міста у перевірених замовленнях текстові. |
| Відділення або поштомат | Профіль Legacy зіставляє `recipient_department` з `{shipping_address_1}`. Окремі історичні додаткові поля можуть включати `shipping_poshtomat_address_1` у `oc_order_simple_fields`. В адресних полях перевірених замовлень немає Ref у форматі UUID. |
| Адресна доставка | `shipping_address_1`, `shipping_address_2`, `shipping_postcode` і `shipping_address_format`. Legacy зіставляє `recipient_address` з `{shipping_address_1}`, а вулицю, будинок і квартиру — з полями `shipping_street`, `shipping_house`, `shipping_flat` у `oc_order_simple_fields`, коли значення є. |
| Отримувач | `shipping_lastname`, `shipping_firstname` і загальний `telephone` замовлення за макросами Legacy. `email` зберігається як контакт замовлення. |
| Історична ТТН | `novaposhta_cn_number` і `novaposhta_cn_ref` прив’язані до `order_id`. Документний Ref має окрему семантику від Ref міста чи відділення. |

У штатних вендорських формах 4.1.2 назви адрес розв’язувалися у Ref на момент підготовки ТТН. Історичні текстові поля та Ref, які вже записані, зберігаються побайтово.

## Контракт для етапу 08

Зберегти код і назву способу, тип місця доставки, текстові знімки населеного пункту й відділення/поштомата, Ref міста/населеного пункту та Ref відділення/поштомата, якщо обрані, складові кур’єрської адреси, контакти отримувача та готову читабельну адресу. Окрему схему збереження й мапу OCT полів визначити під час впровадження checkout. Для історії без Ref зберігати вихідний текст, а за відсутнього рядка довідника залишати записаний Ref. Окремо узгодити показ умов оплати доставки без API-розрахунку й захист `original_price` під час редагування.

## Поточний KeepinCRM

Legacy `catalog/model/checkout/order.php::addOrder()` формує payload із `shipping_way` з `shipping_method`, `shipping_region` з `shipping_zone`, `shipping_city`, `shipping_code`, `shipping_address` з об’єднаних `shipping_address_1` і `shipping_address_2`. Поля `first_name`, `second_name`, `phone`, `email` походять із загальних контактів замовлення. Окремі Ref, поля Simple, тип місця окремим полем і контактні дані доставки окремим об’єктом webhook не передає. Досліджено існуючий PHP, запит до KeepinCRM не виконували. Формат зберігається до окремого погодження на етапі 12.
