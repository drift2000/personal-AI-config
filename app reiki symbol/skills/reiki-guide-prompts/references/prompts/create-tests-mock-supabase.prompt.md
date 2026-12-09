---
name: "create-tests-mock-supabase"
description: "Create tests and mock @/lib/supabase.js (Jest + React Native Testing Library)"
applyTo:
  - "__tests__/**"
  - "src/lib/**"
---

Title: Create tests and mock `@/lib/supabase.js` (Jest + React Native Testing Library)

Goal
- Підготувати шаблони тестів та приклад мокування `@/lib/supabase.js` для компонентів та хуків (включно з прикладом для `MoonCalendar` і `useSections`), і показати, як у тестах встановлювати різні відповіді (success / error).

Files to produce
- `__tests__/MoonCalendar.test.jsx` — приклад тесту для компоненту `MoonCalendar` з мок-даними
- `__tests__/useSections.test.js` — тест для хука `useSections` (unit)
- `__mocks__/lib/supabase.js` — приклад mock-реалізації для supabase клієнта

Mock requirements
- Mock повинен підтримувати ланцюжок викликів: `.from(table).select(...).eq(...).order(...).limit(...)` — методи фільтрації/сортування мають повертати `this` для ланцюження.
- Методи `.select()`, `.insert()`, `.update()`, `.delete()` повинні повертати проміс який резолвиться у `{ data, error }`.
- Мок має дозволяти задавати різні відповіді для окремих тестів (через `mockReturnValueOnce`, `mockImplementationOnce` або за допомогою helper-фабрики).

Test examples
- `MoonCalendar.test.jsx`:
  - Використати `jest.mock('@/lib/supabase')`, потім в тесті перевизначити відповідь:
    ```js
    const supabase = require('@/lib/supabase');
    supabase.from.mockReturnValueOnce(createFromMock([{ date: '2026-05-11', message: '...' }], null));
    ```
  - Render компоненту і перевірити (з `waitFor`), що повідомлення для конкретної дати відображається.

- `useSections.test.js`:
  - Мокувати `.from('sections').select()` та перевірити, що hook встановлює `data` та `loading`.
  - Приклад перевірки: `expect(result.current.data).toEqual([...])` після `await waitForNextUpdate()` або використання `renderHook`.

Example mock (фрагмент `__mocks__/lib/supabase.js`)
// helper фабрика, щоб швидко створювати відповіді для конкретних тестів
const createFromMock = (data = [], error = null) => ({
  select: jest.fn(() => Promise.resolve({ data, error })),
  insert: jest.fn(() => Promise.resolve({ data, error })),
  update: jest.fn(() => Promise.resolve({ data, error })),
  delete: jest.fn(() => Promise.resolve({ data, error })),
  // chainable query helpers
  eq: jest.fn().mockReturnThis(),
  order: jest.fn().mockReturnThis(),
  limit: jest.fn().mockReturnThis(),
});

const supabase = {
  from: jest.fn(() => createFromMock()),
  auth: {
    user: jest.fn(() => null),
  },
};

// export helper for tests to reuse
module.exports = { ...supabase, __createFromMock: createFromMock };

Notes
- Додати інструкцію для запуску тестів: `npm test` або `yarn test`.
- Пропозиція: у CI запускати мінімальний набір тестів перед злиттям PR.
 - Пам'ятайте: Jest підхоплює ручні моки з `__mocks__` при виклику `jest.mock('@/lib/supabase')`.
 - Для налаштування різних відповідей у тестах використовуйте `supabase.from.mockReturnValueOnce(__createFromMock(...))`.