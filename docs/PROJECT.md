# to-perfection

> Живой документ. Обновляется агентом в каждой задаче.

## Цели

- Публичный репозиторий скила OpenCode `to-perfection`: автономный цикл
  аудит → исправление → повторный аудит до двух подряд чистых раундов.
- Установка одной командой через симлинк, без sudo и без перезаписи настоящих папок.
- Проверяемая структура: валидатор frontmatter и ссылок плюс CI на push/PR.
- Публикация без личных данных, домашних путей, секретов и сырых тестовых фикстур.

## Текущее состояние

- `SKILL.md` и `references/` перенесены в репозиторий и не переписывались в этой задаче.
- Добавлены публичные файлы: `README.md`, `README.ru.md`, `LICENSE`, `.gitignore`,
  `install.sh`, `scripts/validate_skill.py`, `.github/workflows/validate.yml`,
  `SECURITY.md` и `docs/`.
- Установка проверена во временном `XDG_CONFIG_HOME`; повторный запуск идемпотентен;
  отказ на настоящей папке проверен.
- Валидатор проходит на целом репозитории и падает на копии с удалённым reference.
- `docs/plans/` содержит санитизированные копии плана создания скила и опросника
  публикации.
- Опубликован: https://github.com/Vlad175cm/to-perfection (public, ветка `main`), релиз
  `v1.0.0`.
- GitHub Actions `validate` зелёный на push (run 49105859761); secret scanning и push
  protection включены.

## Архитектура

- `SKILL.md` — ядро скила: контракт, severity, уровни T0–T3, границы автономии, цикл,
  гейты, анти-игровые правила, стоп-условия.
- `references/audit-matrix.md` — проверки по 14 доменам и требования к доказательствам.
- `references/quality-report-template.md` — шаблон `QUALITY-REPORT.md`.
- `install.sh` — проверяет обязательные файлы и создаёт симлинк на корень репозитория.
  Цель по умолчанию: `${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/to-perfection`.
  Не использует sudo, не удаляет, отказывается перезаписывать не-симлинк.
- `scripts/validate_skill.py` — Python 3 stdlib: frontmatter, `name`, `description`,
  тело, `references/*.md` и упомянутые в `SKILL.md` пути.
- `.github/workflows/validate.yml` — `bash -n install.sh` и валидатор на push/PR с
  `permissions: contents: read`.
- `docs/` — память проекта: состояние, задачи, changelog, решения, тестирование, планы.

## Запуск

```bash
# проверка установщика и структуры
bash -n install.sh
python3 scripts/validate_skill.py

# установка во временный конфиг
tmp=$(mktemp -d)
XDG_CONFIG_HOME="$tmp" bash install.sh
test -L "$tmp/opencode/skills/to-perfection"
readlink "$tmp/opencode/skills/to-perfection"

# обычная установка
bash install.sh
```

## Внешние зависимости

- OpenCode с поддержкой скилов.
- Bash и git.
- Python 3 (stdlib) для валидатора; в CI — 3.12.
- GitHub Actions: `actions/checkout@v7`, `actions/setup-python@v7`.
- Companion-скилы (`security-review`, `accessibility-audit`, `perf-web`, `api-design`,
  `db-schema`, `frontend-design`, `systematic-debugging`, `test-driven-development`,
  `code-review`, `verification-before-completion`, `ponytail`) не входят в репозиторий и
  устанавливаются отдельно.

## Известные проблемы и риски

- T-001 не завершена: нет git-истории, remote, релиза и запуска CI в GitHub.
- T-002: скил не проверен на реальном большом проекте; доказательства ограничены
  тестовой фикстурой.
- T-003: независимый ревью скила не получен; две попытки в тестовом прогоне упали по
  таймауту. Это ограничение, а не APPROVE.
- Модель может игнорировать инструкции: скил остаётся промптом, а не исполняемым кодом.
- Без companion-скилов доменные проверки менее глубокие; README это прямо указывает.
- `install.sh` требует поддержки симлинков и отказывается работать с настоящей папкой;
  пользователь должен убрать её сам.
- CI проверяет только структуру и синтаксис установщика, но не поведение модели.
- Санитизированные планы в `docs/plans/` короче исходных: удалены локальные пути и
  тестовые строки, похожие на секреты.
