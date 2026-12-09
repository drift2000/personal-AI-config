---
name: "scaffold-settings-screens"
description: "Scaffold Settings screens and access-controlled detail view"
applyTo:
  - "src/app/**"
---

Title: Scaffold Settings screens and access-controlled detail view

Goal
- Згенерувати шаблони для списку налаштувань та детального екрану, який перевіряє доступ на основі `profiles.open_settings` (slug-ів).

Files to produce (suggested)
- `src/components/SettingCard.jsx` — картка налаштування (image + title + locked badge)
- `src/components/SettingList.jsx` — стрічка/лист з усіма налаштуваннями
- `src/app/(tabs)/setting/index.jsx` — список налаштувань
- `src/app/(tabs)/setting/[slug].jsx` — детальний екран, slug у route

Access logic
- UI повинен відображати стан: `Locked` / `Unlocked` для кожного елементу на підставі `profiles.open_settings` (поточний профіль користувача).
- Доступ перевіряється локально у клієнті для UX (lock badge), але дійсний доступ контролюється RLS на сервері.
- Детальний екран має показувати замок та повідомлення, якщо доступ відсутній.

Implementation notes
- Отримати поточного користувача через клієнтський API: `const { data: { user } } = await supabase.auth.getUser()` або `const user = supabase.auth.user()` для старіших SDK; потім підвантажити профіль:
	`await supabase.from('profiles').select('*').eq('auth_uid', user.id).single()`.
- Використовувати `open_settings` як jsonb масив slug-ів при збереженні і порівнянні.
- Для навігації використовувати Expo Router.

Expected output
- Повні JSX/JS коди компонентів і приклад використання у `src/app/(tabs)/setting`.
- Включити приклад UI для `Locked` стану (greyed out card + button "Запросити доступ" — button placeholder).

Notes
- Не створювати серверну логіку відкриття доступу — адміністрація здійснюється через Supabase Dashboard.