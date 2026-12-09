---
name: android-build
user-invocable: true
description: "Автоматизує складання Android APK/AAB: вибір між Expo-managed build та native Gradle build, вказівки по підписуванню."
applyTo:
  - android/**
  - app.json
  - android/app/build.gradle
---

# Android Build — SKILL

Коротко: підказує команди та автоматизує кроки для побудови Android-артефактів (debug / release). Працює з managed Expo і з native Android (Gradle).

Рішення (Decision Flow):

| Умова | Дія |
|------|------|
| `app.json` із `expo` (managed) | Рекомендувати EAS або `expo build` (EAS рекомендується)
| Є `android/` папка та Gradle | Виконати Gradle збірку: `./gradlew assembleRelease` |

Кроки:

1. Визначити режим: managed Expo чи native Android.
2. Для managed Expo:
   - Рекомендувати `eas build -p android --profile production` (налаштувати `eas.json`).
   - Альтернатива: `expo build:android` (deprecated у деяких конфігураціях).
3. Для native (bare):
   - Перейти в `android/` і виконати `./gradlew assembleRelease`.
   - Після складання знайти артефакт у `android/app/build/outputs/apk/release/` або `bundle/outputs/`.
4. Підписування:
   - Пояснити створення keystore: `keytool -genkeypair -v -keystore release-keystore.jks ...`
   - Налаштувати `android/gradle.properties` або `android/app/build.gradle` для використання keystore.

Вхідні параметри (Inputs):
- `type`: `debug` | `release`
- `signing`: шлях до keystore та змінні (якщо release)

Вихід (Outputs):
- Шлях до APK/AAB або інструкція скористатися EAS для публікації

Критерії завершення:
- `./gradlew assembleRelease` завершується з кодом 0
- APK/AAB знаходиться в очікуваній папці і, якщо потрібне підписування, воно виконане

Приклади запитів користувача:
- "Збери release APK локально"
- "Поясни, як підписати Android APK і додати keystore"

Поради:
- Для стабільних production збірок рекомендується використовувати EAS або CI з налаштованими секретами (keystore в секретах CI).

## Example Prompts
- Збери release APK локально:
   - "Збери release APK локально"
   - (команда) `/android-build type=release`
- Поясни підписування та додавання keystore:
   - "Поясни, як підписати Android APK і додати keystore"
   - (команда) `/android-build signing=path/to/keystore.jks`
