---
name: "scaffold-profile-screen"
description: "Scaffold Profile screen — show open_settings and related symbols"
applyTo:
  - "src/app/**"
---

Title: Scaffold Profile screen — show open_settings and related symbols

Goal
- Створити шаблон екрану профілю, що показує: ім'я користувача, список `open_settings` (slug-ів) та перелік `symbols`, доступних користувачу на основі `open_settings`.

Files to produce
- `src/app/(tabs)/profile.jsx` — екран профілю
- (опціонально) `src/components/ProfileSummary.jsx` — віджет з інформацією про користувача
- (опціонально) `src/hooks/useProfile.js` — хук для підвантаження профілю та пов'язаних записів

Behavior
- Отримати поточний ідентифікатор користувача через Supabase auth (наприклад `const { data: { user } } = await supabase.auth.getUser()` або `supabase.auth.user()` у старих SDK) і підвантажити запис з `profiles`, де `auth_uid = user.id`.
- Показати `open_settings` як список slug-ів / карток; для відображуваних назв та описів підвантажити відповідні записи з таблиці `sections`.
- Показати пов'язані `symbols` — наприклад: отримати `sections.id` для `open_settings`, потім `SELECT * FROM symbols WHERE section_id IN (...)`. Можна реалізувати як один складний JOIN або як послідовні запити (sections → symbols).

Constraints
- Не виводити дані, якщо `profiles.activated = false` — показати повідомлення `Профіль не активований`.
- Дотримуватись RLS: UI може покращувати UX фільтрацією, але всі права та обмеження мають гарантуватися на сервері (RLS).

Expected output
- Код екрану, який повертає `ProfileSummary` і два списки: відкриті налаштування та доступні символи.
- Приклад реалізації запитів до Supabase та обробки `loading` / `error` (та `refresh` функції).
- Коротка рекомендація щодо організації коду: винести запити в `src/hooks/useProfile.js` або в окремі сервіси для тестування.

Notes
- Якщо `open_settings` порожній — показувати підказку про отримання доступу від адміністратора.
- Рекомендації з тестування: використовувати Jest + React Native Testing Library та мокувати `@/lib/supabase` для перевірки UI залежно від `profiles.open_settings` та `activated`.