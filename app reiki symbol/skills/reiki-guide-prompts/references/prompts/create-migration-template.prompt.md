---
name: "create-migration-template"
description: "Create migration template (SQL) for Supabase"
applyTo:
  - "supabase/migrations/**"
---

Title: Create migration template (SQL) for Supabase

Goal
- Згенерувати шаблон міграційного файлу для `supabase/migrations/` із чіткою структурою `-- Up` / `-- Down`, коротким описом і чеклістом для автора.

Context
- Проєкт використовує SQL-міграції у `supabase/migrations/` та `supabase/schema.sql` як канонічний файл схеми.

Template requirements
- Заголовок з: дата, коротка назва, автор (placeholder).
- `-- Up` секція: реальні SQL-команди для застосування змін. Рекомендується використовувати транзакцію (`BEGIN; ... COMMIT;`) коли це доцільно.
- `-- Down` секція: SQL-команди для відміни змін (коли можливо). Якщо відкат неможливий — додайте пояснення.
- Чекліст у коментарі з кроками: тестування (включно з RLS), оновлення `supabase/schema.sql`, створення резервних копій, додаткові коментарі про зміни.

Expected output
- Текст шаблону міграції (файл), готовий до копіювання у `supabase/migrations/YYYYMMDD_description.sql`.

Example header
-- Migration: 20260509_add_example_table.sql
-- Description: Додає приклад таблиці `example`
-- Author: <your-name>

-- Up
BEGIN;
-- SQL...
COMMIT;

-- Down
BEGIN;
-- SQL reverse...
COMMIT;

Notes
- Надати рекомендації щодо тестування політик RLS після застосування міграції.