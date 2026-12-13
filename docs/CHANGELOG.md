# CHANGELOG

## 2026-12

### 2026-12-13 — T-001 — Каркас публичного репозитория

Что: добавлены README на английском и русском, MIT-лицензия, безопасный установщик,
структурный валидатор, GitHub Actions, `SECURITY.md` и проектная документация; планы
создания скила и опроса по публикации перенесены в `docs/plans/` в санитизированном виде.
Зачем: скил должен устанавливаться и проверяться как отдельный публичный проект без личных
путей, секретов и сырых тестовых фикстур.
Файлы: `README.md`, `README.ru.md`, `LICENSE`, `.gitignore`, `install.sh`,
`scripts/validate_skill.py`, `.github/workflows/validate.yml`, `SECURITY.md`, `docs/`.
Проверка: `bash -n install.sh` → exit 0; `python3 scripts/validate_skill.py` → `OK`;
установка во временный `XDG_CONFIG_HOME` → симлинк на репозиторий, повторный запуск
безопасен; отказ на настоящей папке → exit 1, папка не тронута; удаление
`references/audit-matrix.md` во временной копии → exit 1 и `referenced file is missing`;
`grep` по запрещённым строкам → совпадений нет.
