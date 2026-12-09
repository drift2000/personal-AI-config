---
name: "scaffold-symbols-screens"
description: "Scaffold Symbols screens and components"
applyTo:
  - "src/app/**"
---

Title: Scaffold Symbols screens and components

Goal
- Згенерувати шаблони компонентів та сторінок для списку символів і детальної сторінки символа; включити мінімальні приклади обробки `loading`/`error`, fallback-зображення та `not found` стану.

Files to produce (suggested)
- `src/components/SymbolCard.jsx` — картка символа (картинка + назва + onPress)
- `src/components/SymbolList.jsx` — список карток, використовує `SymbolCard`
- `src/app/(tabs)/symbol/index.jsx` — сторінка списку символів
- `src/app/(tabs)/symbol/[id].jsx` — детальна сторінка символа (картинка, назва, опис)
- (опціонально) `src/hooks/useSymbols.js` — хук для списку (пагінація, фільтрація)
- (опціонально) `src/hooks/useSymbol.js` — хук для підвантаження одного символа

Constraints / Conventions
- Імпорт supabase: `import supabase from '@/lib/supabase'` (шлях залежить від місця файлу; виправляйте відносні шляхи у згенерованих файлах).
- Використовувати навігацію Expo Router (`useRouter`, `Link` або `router.push`).
- Обробляти `loading` / `error` стани і показувати плейсхолдери та fallback-зображення для відсутніх `image_url`.
- Код — ES2022+, функціональні компоненти з хуками. Додавайте `key` для списків і базові accessibility props (`accessibilityLabel`, `accessible`).
- Не покладатися на client-side фільтрацію для безпеки: RLS контролює доступ на сервері.

Behavior notes
- Сторінка списку повинна робити запит `supabase.from('symbols').select('*')` (RLS фільтрує по доступу). Розгляньте пагінацію (`limit`/`offset`) для великих списків.
- При натисканні на картку — переходити на детальний екран символа (передати `id` в route).
- Детальна сторінка підвантажує один символ по `id` та показує повний опис. Якщо символ не знайдено — показати зрозумілий `Not Found` стан.

Expected output
- JSX/JS коди компонентів та сторінок з короткими стилями.
- Коротка підказка як замість прямих `.select('*')` використовувати хук `useSymbols` (якщо він існує), і приклад підміни на `src/hooks/useSymbols.js`.
- Показати приклади `loading`, `error`, `not found` та fallback-зображення.

Notes
- Якщо шляхи у проекті вже існують, згенерувати компоненти у `/src/components/` і дати приклад інтеграції в існуючі екранні файли.