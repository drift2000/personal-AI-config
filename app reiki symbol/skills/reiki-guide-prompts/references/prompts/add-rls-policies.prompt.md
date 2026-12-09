---
name: "add-rls-policies"
description: "Add RLS policies for `sections` and `symbols`"
applyTo:
  - "supabase/**"
---

Title: Add RLS policies for `sections` and `symbols`

Goal
- Згенерувати SQL для увімкнення Row Level Security та політик доступу для `sections` і `symbols`, базуючись на `profiles.open_settings` (масив slug-ів) і `profiles.is_admin`.

Context
- `profiles.open_settings` — jsonb масив slug-ів, наприклад ['basic','healing'].
- Клієнт не повинен фільтрувати доступ — RLS має бути головним механізмом.

Constraints / Rules
- Дозволити `SELECT` якщо користувач — адмін або `open_settings` містить `sections.slug` (перевірка через оператора `?` для jsonb масиву).
- Для `symbols` перевіряти доступ через пов'язану `sections.slug` (JOIN всередині умови POLICY).
- Рекомендувати окремі політики для `SELECT` (чіткий приклад) та адміністративні політики `INSERT/UPDATE/DELETE` обмеживши тільки адміністратору.

Expected output
- SQL-блок (готовий файл або код для вставки у міграцію), який:
  - Увімкне RLS на таблицях
  - Створить політики SELECT для адміна та для відкритих налаштувань
  - Створить політики INSERT/UPDATE/DELETE тільки для адмінів
  - Додає індекс GIN на `profiles.open_settings`

Example (очікуваний SQL)

-- Enable RLS (sections + symbols)
ALTER TABLE public.sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.symbols ENABLE ROW LEVEL SECURITY;

-- Idempotent: drop existing policies if present (useful in migrations)
DROP POLICY IF EXISTS sections_admin_read ON public.sections;
DROP POLICY IF EXISTS sections_opensettings_read ON public.sections;
DROP POLICY IF EXISTS sections_admin_insert ON public.sections;
DROP POLICY IF EXISTS sections_admin_update ON public.sections;
DROP POLICY IF EXISTS sections_admin_delete ON public.sections;

DROP POLICY IF EXISTS symbols_admin_read ON public.symbols;
DROP POLICY IF EXISTS symbols_opensettings_read ON public.symbols;
DROP POLICY IF EXISTS symbols_admin_insert ON public.symbols;
DROP POLICY IF EXISTS symbols_admin_update ON public.symbols;
DROP POLICY IF EXISTS symbols_admin_delete ON public.symbols;

-- Sections: allow admins to read
CREATE POLICY sections_admin_read ON public.sections
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

-- Sections: allow users to read sections listed in their open_settings (jsonb array membership using `?`)
CREATE POLICY sections_opensettings_read ON public.sections
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.open_settings ? slug
    )
  );

-- Sections: admin-only write policies (separate policies for INSERT/UPDATE/DELETE).
-- Use WITH CHECK to restrict new/updated rows and USING to restrict visible rows.
CREATE POLICY sections_admin_insert ON public.sections
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

CREATE POLICY sections_admin_update ON public.sections
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

CREATE POLICY sections_admin_delete ON public.sections
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

-- Symbols: same pattern, but check access via the related section's slug
CREATE POLICY symbols_admin_read ON public.symbols
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

CREATE POLICY symbols_opensettings_read ON public.symbols
  FOR SELECT
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      JOIN public.sections s ON s.id = section_id
      WHERE p.auth_uid = auth.uid() AND p.open_settings ? s.slug
    )
  );

CREATE POLICY symbols_admin_insert ON public.symbols
  FOR INSERT
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

CREATE POLICY symbols_admin_update ON public.symbols
  FOR UPDATE
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

CREATE POLICY symbols_admin_delete ON public.symbols
  FOR DELETE
  USING (
    EXISTS (
      SELECT 1 FROM public.profiles p
      WHERE p.auth_uid = auth.uid() AND p.is_admin = true
    )
  );

-- Index to accelerate `?` existence checks on jsonb array `open_settings`
CREATE INDEX IF NOT EXISTS idx_profiles_open_settings_gin ON public.profiles USING GIN (open_settings);

Notes
- Потрібно протестувати ці політики під різними акаунтами (admin / user with open_settings / not activated user).
- Після застосування описати зміни у `supabase/migrations/` і оновити `supabase/schema.sql`.