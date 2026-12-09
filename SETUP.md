# Розгортання і синхронізація

## Вимоги

Для installer і hooks потрібен Python 3.8+ (у PATH або вказати `--python`); указаний інтерпретатор має лишатися доступним після інсталяції. Ізольовані regression-тести підтримують Python 3.8+ і потребують Git для worktree-сценаріїв.

Claude Code adapter підтримує Windows без symlink — використовуються junctions. Codex adapter наразі лише POSIX (Linux/macOS) і на Windows відмовляється від `--check`, підготовки та активації до будь-якого запису. Copilot adapter також POSIX-only: потрібні symlink-и для user instructions і skills.

Типова схема: репозиторій синхронізується через Git між Windows (Claude) і Ubuntu (Codex). У репозиторії немає абсолютних шляхів: обидва адаптери визначають їх під час інсталяції на своїй машині, а проєкт знаходиться за конвенцією `<каталог проєктів>/.private/<project_name>` ↔ `<каталог проєктів>/<project_name>`. Тому каталоги проєктів можуть бути різними (`~/source`, `~/Projects`), але імена тек проєктів мають збігатися точно, з урахуванням регістру (Linux).

## Новий комп'ютер

1. Клонувати поруч із робочими проєктами (конвенція `<parent>/.private/<project_name>/`):
   ```
   git clone git@github.com:drift2000/personal-AI-config.git ~/source/.private
   ```
   Якщо проєкти лежать в іншому каталозі — клонувати в `<той каталог>/.private`.
2. Подивитися, що буде змінено:
   ```
   python ~/source/.private/adapters/install.py --claude --check
   ```
3. Встановити:
   ```
   python ~/source/.private/adapters/install.py --claude
   ```
   Скрипт створює посилання, блок у `~/.claude/CLAUDE.md`, SessionStart hook у `~/.claude/settings.json` (з бекапом) і `core.hooksPath` приватного репо. Наявні файли без маркерів не змінює — повідомляє CONFLICT і показує, що додати вручну.
4. Перевірити: `install.py --claude --check` → «Усе на місці.»; нова сесія Claude Code у будь-якому проєкті → `/memory` показує імпорт `global/AGENTS.md`, `/agents` — 5 ролей, у списку skills є `private-project-memory`.
5. Codex (лише за окремим рішенням): спочатку `python adapters/install.py --codex --check`, далі сформувати й переглянути план: `python adapters/install.py --codex --prepare local/codex-plan.json --replace AGENTS.md --replace skill:private-project-memory`. Активація — лише `--activate local/codex-plan.json` після погодження. Докладні об’єкти, перевірки й rollback описані в `adapters/codex/README.md`.
6. GitHub Copilot у VS Code: `python adapters/install.py --copilot --check`, потім `python adapters/install.py --copilot`. Installer створює `~/.copilot/copilot-instructions.md` і посилання на глобальні skills у `~/.copilot/skills/`; конфліктні файли не перезаписує. У VS Code відкрийте нову Copilot-сесію та перевірте розділ **References** і список skills у **Chat: Open Customizations**. Для приватного контексту конкретного проєкту додайте його `<каталог>/.private/<project_name>` як workspace folder або явно надайте цей шлях агенту.

## Щоденна синхронізація

```
cd ~/source/.private
git pull --ff-only                     # перед роботою
# лише для агентів, підключених на цій машині (--check нічого не змінює):
python adapters/install.py --claude --check   # missing → python adapters/install.py --claude
python adapters/install.py --copilot --check  # missing → python adapters/install.py --copilot
python adapters/install.py --codex --check    # зміни → --prepare PLAN, перегляд, --activate PLAN
# ... робота ...
git status
python global/scripts/audit_index.py   # повна перевірка index
git add <конкретні файли>              # не git add -A наосліп
git diff --cached
git commit -m "..."                    # pre-commit перевірить staged
git push                               # лише після перевірки
```

Зміни вмісту `global/AGENTS.md`, `global/rules/`, наявних skills і ролей діють у нових сесіях підключених агентів без перевстановлення (імпорт і посилання). Перевстановлення потрібне, коли змінився склад:

| Що змінилося | Claude | Copilot | Codex (якщо активований) |
|---|---|---|---|
| новий глобальний skill | `--claude` | `--copilot` | `--codex --prepare` → перегляд → `--activate` |
| нова роль у `global/agents/` | нічого (каталог підключено цілком) | не застосовується | `--codex --prepare` → `--activate` (окремий TOML на роль) |
| змінилася команда hook (вміст скрипта — без перевстановлення) | `--claude` покаже CONFLICT і очікувану команду; виправити в `~/.claude/settings.json` вручну | не застосовується | `--codex --prepare` → `--activate` |

## Не синхронізується

`~/.claude/` (credentials, sessions, history, projects/memory, cache), `~/.codex/` (auth.json, sqlite, sessions), `~/.copilot/` (chats, logs, session state), `<project>/local/`, `.env*`, ключі, дампи, архіви. Видимість GitHub-репо має бути **private**; навіть так не зберігати тут клієнтські дані та секрети. Якщо секрет потрапив у коміт — вважати скомпрометованим і замінити (переписування історії — окремим рішенням).
