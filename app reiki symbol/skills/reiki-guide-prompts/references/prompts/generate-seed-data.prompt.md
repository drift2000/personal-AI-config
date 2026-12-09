---
name: "generate-seed-data"
description: "Generate seed data for Reiki Guide (supabase/seed.sql)"
applyTo:
  - "supabase/**"
---

Title: Generate seed data for Reiki Guide (supabase/seed.sql)

Goal
- Згенерувати `supabase/seed.sql` з набором початкових записів для локального/dev середовища: секції, символи, кілька днів місячного календаря, записи "цікавої інформації", та тестові профілі.
- Скрипт має бути безпечним для повторного запуску у dev: або ідемпотентним (використовуючи `ON CONFLICT`) або явно задокументованим як для чистої бази.

Context
- `sections.slug` використовуються у `profiles.open_settings` (slug-и).
- `profiles.open_settings` — jsonb масив slug-ів; при вставці використовуйте `'["basic","healing"]'::jsonb` або відповідні функції JSON.
- Використовувати явні UUID для стабільності seed (рекомендується) або `gen_random_uuid()` при бажанні.

Required seed records (мінімум)
- `sections` — 3 записи (slug: `basic`, `healing`, `master`).
- `symbols` — 4–6 записів, кожен пов'язаний з однією з секцій.
- `moon_calendar` — 5 днів із тестовими повідомленнями (дублювати кілька дат навколо сьогоднішньої дати).
- `interest_info` — 2 записи (короткі приклади).
- `profiles` — принаймні два профіля:
  - `admin` (activated = true, is_admin = true, open_settings = ['basic','healing','master'])
  - `user_test` (activated = true, is_admin = false, open_settings = ['basic'])

Constraints
- Не створювати записи у Supabase Auth — лише таблиця `profiles`.
- Не включати реальні паролі або секрети.
- Для idempotence рекомендується використовувати `INSERT ... ON CONFLICT (id) DO NOTHING` або `ON CONFLICT (id) DO UPDATE ...` для ключових таблиць, або чітко документувати, що скрипт призначений лише для чистого dev-стану.
- Вказуйте, якщо скрипт вимагає транзакцій (`BEGIN; ... COMMIT;`) або попередньої очистки таблиць.

Output
- Повний SQL-файл `supabase/seed.sql` зі вставками `INSERT INTO ...` у правильному порядку (sections → symbols → profiles → moon_calendar → interest_info).
- Скрипт повинен бути зручним для повторного запуску у dev (див. `ON CONFLICT`), або мати коротку інструкцію про те, як його застосовувати на чистій базі.
- Для reproducibility — використовувати коментарі з UUID-ами та явно вказані `created_at`/`updated_at` (наприклад `now()`).

Example (фрагмент)
-- Sections (idempotent example)
INSERT INTO public.sections (id, slug, title, description, image_url, created_at, updated_at) VALUES
  ('11111111-1111-1111-1111-111111111111','basic','Basic Practices','Опис базових практик','/storage/sections/basic.png', now(), now())
ON CONFLICT (id) DO NOTHING;

-- Symbols example (reference section id)
INSERT INTO public.symbols (id, section_id, slug, title, description, created_at, updated_at) VALUES
  ('33333333-3333-3333-3333-333333333333','11111111-1111-1111-1111-111111111111','sun','Sun Symbol','Symbol description', now(), now())
ON CONFLICT (id) DO NOTHING;

-- Profile example (open_settings as jsonb)
INSERT INTO public.profiles (id, auth_uid, email, display_name, activated, is_admin, open_settings, created_at, updated_at) VALUES
  ('22222222-2222-2222-2222-222222222222', NULL, 'admin@example.test', 'Admin', true, true, '["basic","healing","master"]'::jsonb, now(), now())
ON CONFLICT (id) DO NOTHING;

Notes
- Після генерації seed-файлу буде окрема інструкція для застосування seed у dev середовищі.
- Рекомендується запускати seed локально із резервною копією бази, або у disposable dev-інстансі.