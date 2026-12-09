---
name: run-expo
user-invocable: true
description: "Запуск і налагодження локального Expo / React Native середовища: встановлення залежностей, запуск Metro, відкриття на емуляторі або пристрої."
applyTo:
  - package.json
  - src/app/**
  - android/**
---

# Run Expo / React Native — SKILL

Коротко: цей скіл допомагає швидко запускати проект у розробницькому режимі, підключати емулятори або фізичні пристрої, і збирати базові логи.

Рішення (Decision Flow):

| Умова | Дія |
|------|------|
| Є `app.json` з `expo` або пакет `expo` в `package.json` | Використати Expo CLI (`npx expo start`) |
| Немає `expo` але є `android/` папка | Використати Gradle/React Native CLI (`npx react-native run-android`) |

Кроки:

1. Перевірити наявність Node та `node_modules`. Якщо `node_modules` відсутні — виконати `npm install` або `yarn`.
2. Виявити тип проєкту: managed Expo vs bare/native (див. `package.json` та `app.json`).
3. Якщо Expo:
   - Запустити `npx expo start` (або `npm start`).
   - Для Android: `npx expo start --android` або `npx expo run:android` (для dev-client).
   - Для пристрою: відсканувати QR код Expo Go.
4. Якщо bare/native:
   - Android емулятор: `cd android && ./gradlew installDebug` або `npx react-native run-android`.
   - Щоб лише запустити Metro: `npx react-native start`.
5. Для скидання кеша: `npx expo start -c` або `npx react-native start --reset-cache`.
6. Збирати логи: Android — `npx react-native log-android`; iOS — `npx react-native log-ios`.

Вхідні параметри (Inputs):
- `platform`: `android` | `ios` | `web` (необов.)
- `clearCache`: boolean (необов.)

Вихід (Outputs):
- Dev server запущено (URL/QR)
- Емулятор або пристрій підключено
- Логи у терміналі

Критерії завершення:
- `npx expo start` відповідає на `http://localhost:19002` або інший порт
- Додаток запускається на емуляторі або фізичному пристрої

Приклади запитів користувача:
- "Запусти додаток на Android емуляторі з очищенням кешу"
- "Start dev server and open on device"

Поради та проблеми:
- Якщо не встановлено `expo-cli`, рекомендовано використовувати `npx` для одноразових запусків.
- На Linux переконайтеся, що ADB доступний у PATH для запуску на Android.

## Example Prompts
- Запусти dev server на Android емуляторі з очищенням кешу:
   - "Запусти проект на Android з очищенням кешу"
   - (команда) `/run-expo platform=android clearCache=true`
- Відкрий dev server і запусти на підключеному пристрої:
   - "Start dev server and open on device"
   - (команда) `/run-expo platform=android`
