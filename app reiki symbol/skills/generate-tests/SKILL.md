---
name: generate-tests
user-invocable: true
description: "Генерує шаблони тестів (Jest + React Testing Library або E2E) для компонентів і сторінок проєкту."
applyTo:
  - src/components/**
  - src/app/**
  - package.json
---

# Generate Tests — SKILL

Коротко: цей скіл створює базові тести для UI компонентів (Jest + React Testing Library) або пропонує/генерує E2E сценарії (Detox). Підходить для швидкого створення шаблонів тестів.

Рішення (Decision Flow):

| Умова | Дія |
|------|------|
| `jest` або `@testing-library/react-native` в `package.json` | Згенерувати компоненти тестів (unit + snapshot) |
| Наявний Detox/E2E стек | Згенерувати базовий E2E сценарій |
| Немає тест-стеку | Запропонувати встановлення Jest + RTL або Detox |

Кроки:

1. Прочитати `package.json` та визначити, чи є скрипти `test`, `detox` або залежності для тестування.
2. Якщо мета — компонентний тест:
   - Визначити компонент (шлях, ім'я).
   - Згенерувати файл `__tests__/<Component>.test.jsx` з прикладом render, expect і простим snapshot.
3. Якщо мета — E2E:
   - Якщо Detox присутній — створити `e2e/<scenario>.spec.js` з базовим сценарієм (launch, find element, tap, expect).
   - Якщо Detox відсутній — запропонувати встановлення або альтернативу (Appium / Playwright Web для web-порту).
4. Додати коментар у тест-файлі з інструкцією, як запустити (наприклад `npm test` або `npx detox test`).

Вхідні параметри (Inputs):
- `type`: `component` | `e2e`
- `target`: шлях до компонента або опис сценарію

Вихід (Outputs):
- Згенерований тест-файл у відповідній папці
- Інструкція для запуску тесту у README або коментар в файлі

Критерії завершення:
- Тест-файл з коректним імпортом компоненту і базовим assertion
- `npm test` або відповідний скрипт запускає тести без синтаксичних помилок (можуть бути невдалі assertion)

Приклади запитів користувача:
- "Згенеруй unit-тест для `src/components/ThemedButton.jsx`"
- "Створи E2E сценарій: відкрити календар і додати подію"

Поради:
- Для React Native рекомендується використовувати `@testing-library/react-native` і snapshot тестування для UI.
- Не намагайтеся масово генерувати великі сценарії без вручного верифікування селекторів.

## Example Prompts
- Згенеруй unit-тест для `src/components/ThemedButton.jsx`:
   - "Згенеруй unit-тест для src/components/ThemedButton.jsx"
   - (команда) `/generate-tests type=component target=src/components/ThemedButton.jsx`
- Створи E2E сценарій: відкрити календар і додати подію:
   - "Створи E2E сценарій: відкрити календар і додати подію"
   - (команда) `/generate-tests type=e2e target="open calendar and add event"`
