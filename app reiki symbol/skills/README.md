# Skills (AGENTS) — Інструкція використання

У цій папці зібрані SKILL-файли для проекту. Кожен скіл описаний у своєму `SKILL.md` у підпапці, наприклад `.github/skills/run-expo/SKILL.md`.

Коротко — як викликати скіли у чаті Copilot або за допомогою slash-команд:

- **run-expo** — запуск і налагодження dev-середовища (Expo / React Native)
  - Приклад промптів:
    - "Запусти проект на Android з очищенням кешу"
    - Slash: `/run-expo platform=android clearCache=true`
  - Корисні локальні команди:
    ```bash
    npx expo start --android -c
    # або для bare RN
    cd android && ./gradlew installDebug
    ```

- **supabase-setup** — застосування міграцій, seed-дані, конфігурація клієнта
  - Приклад промптів:
    - "Застосуй міграції Supabase локально"
    - Slash: `/supabase-setup mode=local`
  - Корисні команди:
    ```bash
    # запуск локального інстансу (якщо встановлено Supabase CLI)
    supabase start
    # або застосувати SQL через скрипт
    ./scripts/apply_supabase_sql.sh
    ```

- **generate-tests** — генерує шаблони Jest/RTL або E2E сценарії
  - Приклад промптів:
    - "Згенеруй unit-тест для src/components/ThemedButton.jsx"
    - Slash: `/generate-tests type=component target=src/components/ThemedButton.jsx`

- **android-build** — інструкції для складання APK/AAB та підписування
  - Приклад промптів:
    - "Збери release APK локально"
    - Slash: `/android-build type=release`
  - Команди для native-режиму:
    ```bash
    cd android
    ./gradlew assembleRelease
    ```

Як редагувати або додавати скіл:
- Змінити відповідний `SKILL.md` у `.github/skills/<skill>/SKILL.md` і створити коміт.
- Якщо хочете, щоб промпти були доступні у профілі користувача, копіюйте/створюйте відповідні `.prompt.md` або `.instructions.md` у вашому `{{VSCODE_USER_PROMPTS_FOLDER}}`.

Поради:
- Опис (`description`) у `SKILL.md` — це те, як агент знаходить скіл. Використовуйте чіткі тригер-фрази.
- Не зберігайте секрети (keystore, service role key) у репозиторії.

Файли:
- `.github/skills/run-expo/SKILL.md`
- `.github/skills/supabase-setup/SKILL.md`
- `.github/skills/generate-tests/SKILL.md`
- `.github/skills/android-build/SKILL.md`

Якщо хочете, я можу також:
- згенерувати `copilot-instructions.md` для проекту, або
- додати окремі `*.prompt.md` файли у ваш `{{VSCODE_USER_PROMPTS_FOLDER}}`.
