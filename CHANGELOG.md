# Changelog

Все значимые изменения в этом проекте документируются в этом файле.

Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/).

## [Unreleased]

### Added
- Первоначальная структура пакета с поддержкой src-layout
- Конфигурация `pyproject.toml` для современной сборки
- Автоматизация тестирования через `tox` и GitHub Actions
- Поддержка Python 3.9–3.13
- Кроссплатформенные тесты (Linux, macOS, Windows)

### Changed
- Перенос кода из `pyirbis/` в `src/pyirbis/`
- Рефакторинг структуры проекта для публикации на PyPI
- Удаление устаревших `.cmd` скриптов (заменены на `tox`)
- Перенос примеров из `playground/` и `utils/` в `docs/examples/`
- Обновление README на русский язык

### Removed
- Поддержка Python 2.7, 3.5, 3.6, 3.7, 3.8 (EOL)
- Устаревшие скрипты сборки (`build.cmd`, `install.cmd`, `publish.cmd`)
- GUI-тесты из папки `tests/` (перенесены в `docs/examples/`)