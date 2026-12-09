---
name: "scaffold-mooncalendar-screen"
description: "Scaffold MoonCalendar screen and component (Expo Router)"
applyTo:
  - "src/app/**"
---

Title: Scaffold MoonCalendar screen and component (Expo Router)

Goal
- Створити шаблони файлів екрану "Лунний календар" та компоненту `MoonCalendar` із мок-даними; додати короткий приклад інтеграції компоненту в екран.

Files to produce
- `src/app/(tabs)/calendar.jsx` — екран роуту (Expo Router)
- `src/components/MoonCalendar.jsx` — візуальний компонент (зображення Місяця, підпис, календарна сітка, текст під датою)
- `src/hooks/useMoonCalendar.js` — простий хук для запиту `moon_calendar` (повертає `data`, `loading`, `error`)


Requirements / Conventions
- Імпорт supabase: `import supabase from '@/lib/supabase'` (шлях залежить від розміщення файлу; виправляйте відносні шляхи у згенерованих файлах).
- Використовувати React + React Native primitives: `import React, { useState, useEffect } from 'react'` та `import { View, Text, Image, Pressable, StyleSheet } from 'react-native'`.
- Хук `useMoonCalendar`:
  - API: `function useMoonCalendar({ month, year } = {})` або без аргументів.
  - Повертає: `{ data, loading, error, refresh }`.
  - Після запиту перевіряти `error` і повертати відповідний об'єкт; `refresh` має повторно виконати запит.
- UI має містити:
  - зверху картинку Місяця (placeholder `Image`),
  - підпис фази (`'спадаючий'` / `'ростучий'`) — мок-логіка достатня,
  - календарну сітку (спрощена) з виділеною сьогоднішньою датою та можливістю вибору дати (натискання),
  - текстовий блок під календарем який показує `moon_calendar.message` для вибраної дати.
- Компонент повинен бути функціональним, ES2022+, експортуватися за замовчуванням і мати мінімальний, але читабельний стилінг.

Expected output
- Відповідь має містити повні джерела для вказаних файлів (JSX/JS), готові до вставки у репо.
- У коді показати:
  - мінімальний приклад стилів (`StyleSheet`) або Tailwind-класів,
  - приклад використання `MoonCalendar` в `src/app/(tabs)/calendar.jsx` (імпорт і рендер),
  - приклад мок-даних у `useMoonCalendar`.

Notes
- Не створювати production-ready розрахунок фаз Місяця — для першої ітерації достатньо мок-логіки для відображення фази по даті.
- Показати короткий приклад мок-даних у хукe `useMoonCalendar`, наприклад:
  - `[{ date: '2026-05-11', message: 'Місячний вплив сьогодні: ...' }, ...]`.
- Рекомендації з тестування: використовувати Jest + React Native Testing Library і моки для `@/lib/supabase`.