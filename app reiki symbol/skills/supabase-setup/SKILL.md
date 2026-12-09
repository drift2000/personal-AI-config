---
name: supabase-setup
user-invocable: true
description: "Налаштування локальної або віддаленої бази Supabase: запуск міграцій, seed-даних та конфігурація клієнта у проєкті."
applyTo:
  - supabase/**
  - src/lib/supabase.js
  - scripts/**
---

# Supabase Setup — SKILL

Коротко: автоматизує стандартні кроки налаштування Supabase для локальної розробки і підключення сервісних ключів у проєкті.

Рішення (Decision Flow):

| Умова | Дія |
|------|------|
| Є `supabase/` з `schema.sql` або `migrations/` | Виконати міграції/seed локально або запропонувати команду для remote DB |
| Є `scripts/apply_supabase_sql.sh` | Виконати або показати команду запуску для користувача |

Кроки:

1. Перевірити наявність `supabase/` та файлів: `schema.sql`, `seed.sql`, `migrations/`.
2. Перевірити `src/lib/supabase.js` — чи коректно підключається `SUPABASE_URL` та `SUPABASE_ANON_KEY`.
3. Підказати або перевірити наявність .env файлу з змінними `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` (для міграцій/експортів).
4. Для локальної роботи:
   - Інструкція: встановити Supabase CLI (за потреби).
   - Запустити `supabase start` (локальний інстанс) або використати контейнер/скрипт.
   - Застосувати SQL: `scripts/apply_supabase_sql.sh` або `psql`/`supabase db push`.
5. Для віддаленої БД: виконати міграції проти вказаного `SUPABASE_URL` з `SUPABASE_SERVICE_ROLE_KEY`.
6. Після застосування — перевірити таблиці та seed-дані (запит SELECT через psql/psql-lite або Supabase UI).

Вхідні параметри (Inputs):
- `mode`: `local` | `remote`
- `supabaseUrl`, `serviceRoleKey` (для remote)

Вихід (Outputs):
- База даних мігрована та має seed-дані
- `.env.local` або інші змінні оточення оновлені/створені

Критерії завершення:
- `supabase` схеми і таблиці створені згідно з `schema.sql` або `migrations/`.
- `src/lib/supabase.js` підключається і повертає валідні відповіді від БД.

Приклади запитів користувача:
- "Застосуй міграції Supabase локально"
- "Підготуй `.env.local` з SUPABASE_URL та суправською роллю"

Поради та проблеми:
- Не додавайте service role key у VCS. Зберігайте у секретах або `.env.local` (в `.gitignore`).
- Якщо не бажаєте встановлювати Supabase CLI, можна виконати SQL напряму через `psql` до віддаленого інстансу.

## Example Prompts
- Застосуй міграції локально та завантаж seed-дані:
  - "Застосуй міграції Supabase локально"
  - (команда) `/supabase-setup mode=local`
- Підготуй `.env.local` з SUPABASE_URL та service role key (інструкція):
  - "Підготуй .env.local з SUPABASE_URL і SUPABASE_SERVICE_ROLE_KEY"
  - (команда) `/supabase-setup mode=remote supabaseUrl=<URL> serviceRoleKey=<KEY>`
