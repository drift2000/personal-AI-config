---
title: Codex adapter — Етап 2Б
date: 2026-10-27
status: stabilized-awaiting-hook-trust
---

## Ціль

Підключити Codex до спільної методології `personal-AI-config` без копій правил, без зміни Claude та без активації робочого профілю до окремого погодження.

## Реалізація

- `adapters/codex/adapter.py` створює незмінний plan, перевіряє конфлікти до запису, установлює тільки symlink/instructions/hooks, зберігає backup manifest і підтримує перевірений rollback.
- Ролі `personal-ai-{architect,developer,reviewer,qa,security}` є TOML-транспортом і читають актуальні `global/agents/*.md`.
- `context_hook.py` викликає shared resolver у canonical worktree-режимі. Він передає інвентар приватного контексту, не його вміст, і fail-closed для чужих клонів чи неоднозначності.
- Профіль не отримує змін у `config.toml`, permission/trust/sandbox/MCP/plugin settings, auth, sessions чи історії. Claude installer і Claude hook contract лишилися окремими.

## Перевірки

- 25 ізольованих unit/integration сценаріїв: установка, idempotence, повний preflight, конфлікти/підміни/parent symlink, міграція старих AGENTS/skill, rollback, аварійне відновлення, skills і Joomla-проєктні ролі, root/subdir/worktree/foreign/nested private context.
- Codex CLI 0.157 у тимчасовому чистому профілі: `skills/list` побачив shared user skill; `hooks/list` побачив SessionStart і SubagentStart; `thread/start` перелічив symlink global AGENTS і project AGENTS. CLI позначив hooks `untrusted`; trust не обходився.

## Відкриті перевірки після погодження

1. Реальна нова Codex-сесія з trusted hook у головному checkout і linked worktree.
2. Фактичний вибір решти чотирьох субагентів у конкретному клієнті; `personal-ai-architect` уже підтверджено runtime-перевіркою.
3. Контрольна задача: автономна реалізація в межах ADR, Functional DoD і коректний запит ручної перевірки.

## Стабілізація 2В

- Поточний статус виправлено на «активовано, trusted hooks і поведінкові сценарії не перевірені» без видалення історичного pre-activation стану.
- Документацію узгоджено з фактичною реалізацією тонких TOML-обгорток, Python 3.8+ та POSIX-only Codex adapter.
- Виявлено й виправлено дефект міграції: каталог skill з довільно зміненим єдиним `SKILL.md` раніше проходив `--replace`. Тепер дозволена лише повна snapshot-тотожність зі спільним джерелом; змінений вміст і додаткові файли блокують активацію.
- 28 ізольованих тестів пройшли під Python 3.14.4; граматика Python 3.8 перевірена окремо, фактичного Python 3.8 runtime в середовищі немає.
- Відсутність shell-доступу до discovery-шляху skill виявилася sandbox-обмеженням сесії: активований symlink і `SKILL.md` перевірені read-only поза sandbox. Повторна активація не потрібна.

## Наступний крок

Активацію погодженого плану виконано після повторного точного preflight без конфліктів. Manifest: `/home/sined/.codex/.personal-ai-config/backups/15d1b9ef612845e2b9b87f345e40afbc/manifest.json`. Усі installed/backup fingerprints збігаються; поточний read-only `--check` повертає `KEEP` для всіх дев’яти об’єктів. Нова ephemeral CLI-сесія побачила global і Joomla AGENTS; обидва hooks enabled/untrusted, errors і warnings порожні. Прямий виклик кожного hook правильно визначив контекст Joomla. Потрібні ручне підтвердження trust і перевірка нової VS Code-сесії перед поведінковою задачею com_cables.
