# app reiki symbol — поточний контекст

## Поточний стан

- Продуктова ціль: Reiki Guide — мобільний довідник для практиків Рейкі на React Native + Expo Router із Supabase Auth/Database.
- Поточний етап: вихідний код у `src/`. Додано мобільний Google-вхід через Supabase OAuth з PKCE S256. Google-сесія зберігається через наявний AuthContext і SecureStore. Email-авторизація зберігає свій потік.
- Перевірено 2026-11-30: Android-бандл, залежності та callback intent filter. Імітація OAuth перевірила S256, скасування, відхилення неправильного callback і збереження сесії. Наскрізна перевірка на пристрої відкрита.
- Deep Linking використовує `reikiguide`: Android OAuth callback `auth/callback` зареєстровано в main. Debug і debugOptimized приймають попередній launcher `expo-development-client/` та нові посилання Expo SDK 58 з `__expo_` у query. Expo iOS introspect підтверджує схему. Metro запускається через `npm run start`. Після міграції потрібен development build SDK 58.
- Стек: Expo SDK 58 (expo 58.1.0), Expo Router 58.0.33, React Native 0.88.1, React 19.3, JavaScript/JSX, Supabase, npm, SVG transformer 1.5.2. Мінімальний Node.js 22.13.
- Перевірено 2026-12-01 після міграції: Android debug APK x86_64 із JDK 17 і Gradle 9.4.1, злиті маніфести debug/debugOptimized/release, Expo Metro й експорт Android/iOS/web. У Chrome з імітацією Supabase пройшли вхід, маршрути авторизації, вкладки та вкладені сторінки символів. Expo Doctor має одне попередження щодо синхронізації `app.json` з керованим через Git каталогом `android/`.
- Заставку перенесено в офіційний `expo-splash-screen` зі збереженням повноекранного режиму iOS. iOS prebuild генерує той самий storyboard і ресурси заставки, що й SDK 54. Нативна збірка iOS та Google OAuth на пристрої залишаються відкритими.
- Маршрути: `src/app/`; компоненти: `src/components/`; модулі: `src/constants/`, `src/context/`, `src/lib/`, `src/locales/`, `src/utils/`.
- Alias `@/*` налаштовано в `jsconfig.json` і використано для внутрішніх імпортів.
- Перевірено 2026-11-13: alias-імпорти та локальні asset-шляхи резолвляться; Android JS bundle експортується успішно; Expo Router визначає `src/app`.
- Матеріали з `.github` перенесено 2026-11-13 у приватні `briefs/`, `agents/` і `skills/`; `.github` у прикладному репозиторії більше немає.

## Обмеження та ризики

- `assets/`, `android/`, `supabase/`, `scripts/` і конфігураційні файли залишаються в корені.
- Не змінювати `.env`, секрети, Supabase-схему/RLS, бізнес-логіку та native Android-код без окремого доручення.
- На момент реорганізації робоче дерево мало незакомічені зміни в `app.json`, `metro.config.js`, `package.json`, `package-lock.json`, `.npmrc`; їх не перезаписувати.
- Git-індекс був недоступний для запису в sandbox; переміщення виконано файловим `mv`, тому Git може показувати їх як `D` + `??` до індексації у звичайному середовищі.

## Відкриті питання та наступні дії

- Встановити development build SDK 58 на пристрій, перевірити QR, Google-вхід, скасування та відновлення сесії. Зібрати нативний iOS build у macOS або EAS за окремим дорученням.
- За повідомленням користувача, виправлення RLS і тригера внесені в цільову Supabase вручну. Локальні `supabase/schema.sql` і `20261201_sync_profile_auth_and_rls.sql` відображають ці визначення. Схему перевірено в ізольованому PostgreSQL, міграцію лише звірено з нею.
- Перед комітом переглянути повний diff і проіндексувати конкретні файли; commit/push не виконувалися.

## Посилання

- `briefs/2026-11-13-source-structure-reorganization.md`
- `briefs/2026-11-13-reiki-guide-product-brief.md`
- `agents/reiki-guide.md`
- `skills/reiki-guide-project-instructions/SKILL.md`
- `skills/reiki-guide-prompts/`
- `history/2026-11-13.md`
- `history/2026-11-30.md`
