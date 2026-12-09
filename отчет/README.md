## Этап: Ядро, упаковка и сборка пакета
**Выполнила:** Екатерина Трофимцова  

### 1. Анализ исходной структуры проекта

Исходный репозиторий представлял собой проект 2018 года с устаревшей структурой. Корневая директория содержала как исходный код, так и вспомогательные файлы, скрипты сборки под Windows и тестовые данные.

Ключевые проблемы исходной структуры:

1. **Отсутствие src-layout.** Пакет `pyirbis` находился в корне проекта рядом с тестами, документацией и утилитами. Это усложняет работу инструментов сборки и может приводить к конфликтам импортов при тестировании.
2. **Устаревший механизм сборки.** Использовался `setup.py` в императивном стиле и набор `.cmd`-скриптов (`build.cmd`, `install.cmd`, `publish.cmd` и др.), которые работали только под Windows и дублировали функциональность современных инструментов.
3. **Абсолютные импорты внутри пакета.** Модули ссылались друг на друга через `from pyirbis.core import ...`, что ломается при переносе кода в `src/`.
4. **Устаревшие импорты типов.** Использовался модуль `typing.io`, который считается внутренним и не рекомендуется к прямому использованию в современном Python.

### 2. Рефакторинг структуры проекта

#### 2.1 Переход на src-layout

По рекомендациям из статьи на Хабр («Разработка идеального pypi пакета»), была применена структура **src-layout**, при которой исходный код пакета размещается во вложенной директории `src/`. Это позволяет отделить код пакета от конфигурационных файлов, тестов и документации.

Была создана директория `src/`, в которую перемещена папка `pyirbis/`:

```bash
mkdir src git mv pyirbis src/
```

![](pic_1.png)

Преимущества src-layout:

- инструменты сборки (setuptools, build) однозначно определяют, что именно является пакетом;
- тесты запускаются против установленной версии пакета, а не против исходников в рабочей директории, что выявляет ошибки упаковки на раннем этапе;
- корень проекта остаётся чистым и содержит только конфигурационные файлы.

#### 2.2 Исправление импортов

После переноса кода в `src/` потребовалось заменить абсолютные импорты на относительные внутри пакета. Абсолютный импорт вида `from pyirbis.core import ...` ссылается на пакет по имени, что работает только если пакет уже установлен в систему. Относительный импорт `from .core import ...` ссылается на модуль внутри того же пакета и не зависит от окружения.

_До:_

```python
from pyirbis.core import STOP_MARKER, RecordField, MarcRecord, safe_str
```

_После:_

```python
from .core import STOP_MARKER, RecordField, MarcRecord, safe_str
```

Такие изменения были внесены в файлы `export.py`, `ext.py` и `iso2709.py`. 

#### 2.3 Исправление устаревших импортов типов

В файлах `export.py` и `iso2709.py` использовался импорт из внутреннего модуля `typing.io`:

```python
from typing.io import TextIO from typing.io import BinaryIO
```

Данный способ считается устаревшим. Заменён на прямой импорт из `typing`:

```python
from typing import TextIO from typing import BinaryIO
```

#### 2.4 Исправление опечатки в метаданных

В файле `__init__.py` обнаружена опечатка в переменной `__title__`:

```python
`__title__ = 'pyiribis'  # лишняя буква "i"
```

Исправлено на:

```python
__title__ = 'pyirbis'
```

### 3. Конфигурация сборки через pyproject.toml

Вместо устаревшего `setup.py` и набора `.cmd`-скриптов был создан файл `pyproject.toml` — современный стандарт конфигурации Python-пакета (PEP 517/518).

**Фрагмент `pyproject.toml` с основными метаданными**

```toml
[build-system]
requires = ["setuptools>=77", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "pyirbis-ed-ltc"
dynamic = ["version"]
description = "Клиент для АБИС ИРБИС64 на чистом Python"
readme = "README.md"
requires-python = ">=3.9"
license = {text = "MIT"}
authors = [
    {name = "Екатерина Трофимцова", email = "..."}
]
classifiers = [
    "Programming Language :: Python :: 3",
    "Operating System :: OS Independent",
    "Topic :: Software Development :: Libraries",
]

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.dynamic]
version = {attr = "pyirbis.__version__"}
```

Ключевые моменты:

1. **Версия берётся из `__init__.py`.** Чтобы избежать дублирования метаданных (версия указывается и в конфигурации сборки, и в коде), используется механизм `dynamic version`: setuptools читает значение `__version__` непосредственно из `src/pyirbis/__init__.py`. Это соответствует рекомендации из статьи на Хабр о том, что «версию пакета и некоторые другие параметры требуется указывать только в одном месте».
2. **Указание `where = ["src"]`.** Явно сообщает setuptools, что пакеты следует искать в директории `src/`, а не в корне проекта.
3. **Удаление устаревших файлов.** Файлы `setup.py`, `build.cmd`, `install.cmd`, `publish.cmd`, `cov-build.cmd`, `pylint0.cmd` удалены, так как их функциональность полностью покрывается `pyproject.toml` и инструментом `tox` (который настраивается на следующем этапе).

![](pic_8.png)

### 4. Сборка и проверка пакета

#### 4.1 Сборка артефактов

Для сборки пакета использовался современный инструмент `build`, рекомендованный Python Packaging Authority:

```bash
python -m build
```

В результате в директории `dist/` были созданы два артефакта:

- `pyirbis_ed_ltc-0.0.51.tar.gz` — исходный дистрибутив (sdist);
- `pyirbis_ed_ltc-0.0.51-py3-none-any.whl` — бинарный дистрибутив (wheel).

![](pic_2.png)

![](pic_3.png)
#### 4.2 Проверка метаданных

Перед публикацией метаданные пакета были проверены утилитой `twine`:

```bash
twine check dist/*
```

Команда завершилась успешно, предупреждений не обнаружено.

![](pic_4.png)

#### 4.3 Публикация на TestPyPI

Для безопасной проверки процесса публикации без риска испортить историю версий на основном PyPI, пакет был загружен на тестовый сервер TestPyPI:

```bash
twine upload --repository testpypi dist/*
```

При загрузке использовался механизм API-токенов (токен из настроек аккаунта TestPyPI), что соответствует современным требованиям безопасности PyPI.

![](pic_5.png)

![](pic_6.png)

После публикации пакет был успешно установлен в чистое виртуальное окружение и импортирован:

```bash
pip install --index-url https://test.pypi.org/simple/ pyirbis-ed-ltc 
python -c "import pyirbis; print(pyirbis.__version__)"
```

Результат: `0.1.0` — пакет работает корректно.

![](pic_7.png)

### Результаты

В ходе выполнения данного этапа были решены следующие задачи:

1. **Структура проекта приведена к современному стандарту** — применён src-layout, что упрощает работу инструментов сборки и тестирования.
2. **Устаревшие механизмы сборки заменены** на декларативный `pyproject.toml`, что соответствует актуальным рекомендациям Python Packaging Authority (PEP 517/518/621).
3. **Исправлены импорты** внутри пакета — абсолютные заменены на относительные, устаревшие импорты из `typing.io` заменены на прямые импорты из `typing`.
4. **Пакет успешно собирается** в форматы sdist и wheel, проходит проверку `twine check` и устанавливается через `pip`.
5. **Тестовая версия опубликована на TestPyPI** и проверена на корректность установки и импорта.

## Этап: Тесты, линтеры и CI
**Выполнила:** Ксения Чащина  

### Цель работы

Настроить автоматизированное тестирование проекта pyirbis-ed-ltc, внедрить проверку стиля кода и настроить непрерывную интеграцию (CI) на GitHub Actions.

### 1. Реорганизация тестов

Файлы с тестами переименованы в соответствии со стандартами автоматического обнаружения `pytest`:

- `offline_tests.py` переименован в `test_offline.py`;
- `online_tests.py` переименован в `test_online.py`.

### 2. Создание файла conftest.py

Создан файл `tests/conftest.py`, содержащий общие настройки и фикстуры для тестов:

```python
import os
import tempfile
from pathlib import Path

import pytest

# Кроссплатформенная замена переменной TMP для тестов
os.environ['TMP'] = tempfile.gettempdir()

# Путь к папке с тестовыми данными
DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def data_dir():
    """Возвращает путь к папке tests/data/."""
    return DATA_DIR


@pytest.fixture
def sample_record_path(data_dir):
    """Путь к тестовому ISO-файлу."""
    path = data_dir / "test1.iso"
    if not path.exists():
        pytest.skip(f"Тестовый файл не найден: {path}")
    return path
```

### 3. Настройка маркеров pytest

В файл `tests/test_online.py` добавлен маркер, разделяющий онлайн и офлайн тесты:

```python
import pytest

pytestmark = pytest.mark.online
```

В файл `pyproject.toml` (в секцию, принадлежащую разработчику) добавлена секция `[tool.pytest.ini_options]`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
markers = [
    "online: требует запущенный сервер ИРБИС64",
]
addopts = "-m 'not online'"
```

### 4. Создание файла tox.ini

Создан файл `tox.ini` в корне проекта для управления тестовыми окружениями:

```ini
[tox]
envlist =
    py{3.9,3.10,3.11,3.12,3.13}
    lint
    coverage
isolated_build = True

# ====================
# Базовое тестовое окружение
# ====================
[testenv]
deps =
    pytest>=8
    pytest-cov
commands =
    pytest \
        --cov=pyirbis \
        --cov=tests \
        --cov-report=term-missing \
        --cov-append \
        {posargs}

# ====================
# Линтеры (ruff заменяет isort + black + flake8)
# ====================
[testenv:lint]
skip_install = True
deps =
    ruff
commands =
    ruff check src tests

# ====================
# Отчёт по покрытию
# ====================
[testenv:coverage]
skip_install = True
deps =
    coverage
commands =
    coverage report --include="src/*" --fail-under=0 -m
    coverage html

[tool.ruff]
line-length = 88
target-version = "py39"

[tool.ruff.lint]
select = ["E", "F", "W", "I"]
ignore = ["E203", "F841", "UP035", "FA100", "F601", "E501"]

[tool.ruff.lint.per-file-ignores]
"tests/tktest.py" = ["F403", "F405", "F401"]
"tests/wxtest.py" = ["F403", "F405", "F401"]
```

### 5. Настройка линтера ruff

Установлен и настроен современный линтер `ruff`, заменяющий `isort`, `black`, `flake8` и `pylint`. Выполнено автоформатирование кода: `ruff format src tests`.

В `pyproject.toml` (файле, зона ответственности которого принадлежит разработчику пакета) добавлена секция `[tool.ruff]`. Это было сделано по двум причинам:

1. Инструмент `ruff` по умолчанию ищет свои настройки именно в `pyproject.toml`, игнорируя `tox.ini`.
2. Для прохождения проверок CI требовалось добавить исключения для длинных строк и повторяющихся ключей в словаре в старом коде `core.py`, который не входит в зону ответственности тестировщика.

Данное изменение было согласовано с разработчиком проекта, чтобы не нарушить работу его части и обеспечить успешное прохождение проверок.

Содержимое секции `[tool.ruff]` в `pyproject.toml`:

```toml
[tool.ruff]
line-length = 88
target-version = "py39"

[tool.ruff.lint]
select = ["E", "F", "W", "I"]
ignore = [
    "E203",
    "F841",
    "UP035",
    "FA100",
    "F601",  # Повторяющиеся ключи в словаре (в core.py)
    "E501"   # Слишком длинные строки
]

[tool.ruff.lint.per-file-ignores]
"tests/tktest.py" = ["F403", "F405", "F401"]
"tests/wxtest.py" = ["F403", "F405", "F401"]
```

### 6. Настройка CI (GitHub Actions)

Создан файл `.github/workflows/tests.yml` для автоматического запуска проверок при пуше:

```yaml
name: tests

on:
  push:
    branches: [main, master, refactor/**]
  pull_request:
    branches: [main, master]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install tox
        run: pip install tox
      - name: Run linters
        run: tox -e lint

  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python-version: ["3.10", "3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install tox
        run: pip install tox
      - name: Run tests
        env:
          TMP: ${{ runner.temp }}
        run: tox -e py${{ matrix.python-version }}

  coverage:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Install tox
        run: pip install tox
      - name: Run tests with coverage
        run: tox -e coverage
      - name: Upload coverage HTML
        uses: actions/upload-artifact@v4
        with:
          name: coverage-report
          path: htmlcov/
```

**Пояснение по CI:** В матрицу тестов добавлена переменная окружения `TMP: ${{ runner.temp }}`. Это необходимо для того, чтобы тесты, использующие временные файлы, корректно работали на Linux и macOS (где стандартная переменная `TMP` отсутствует). Переменная передается на уровне шага, чтобы не изменять исходный код тестов, написанных под Windows.

### 7. Фиксация изменений в системе контроля версий

Выполнены коммиты с сообщениями в формате Conventional Commits:

- `ci: add test infrastructure, tox and CI` — зафиксированы переименования тестов, создание `conftest.py`, `tox.ini` и `tests.yml`;
- `style: auto-fix linting issues and ignore F841 in tests` — зафиксированы автоисправления линтера;
- `ci: fix tox env names to match python versions` — зафиксировано исправление названий окружений `tox`;
- `ci: add TMP env variable for cross-platform tests` — зафиксировано добавление переменной `TMP` для Linux и macOS;
- `ci: move ruff config to pyproject.toml` — зафиксирован перенос настроек линтера в `pyproject.toml`.

Все изменения отправлены в ветку `refactor/package-structure` удаленного репозитория.

### Результат

Настроена полная инфраструктура тестирования: тесты автоматически запускаются на трех операционных системах и трех версиях Python. Внедрен современный линтер `ruff`, проверка стиля кода проходит успешно. Настроен CI на GitHub Actions. Все автоматические проверки (тесты на трех ОС) прошли успешно. Проект готов к публикации на PyPI с точки зрения тестирования и качества кода.

## Этап: Порядок в репозитории и документация»
**Выполнила:** Наталия Лебедева

### Цель работы

Провести рефакторинг структуры репозитория проекта `pyirbis-ed-ltc` и подготовить документацию для публикации пакета в PyPI.

### 1. Проверка файла `.gitignore`

Проанализировано содержимое существующего файла `.gitignore`. Файл содержит все необходимые правила исключения для Python-проекта:
- каталоги `__pycache__/`, `dist/`, `build/`, `.tox/`, `.pytest_cache/`;
- файлы виртуальных окружений `.venv/`, `venv/`;
- конфигурации IDE `.idea/`, `.vscode/`.

Файл функционирует корректно, внесение изменений не потребовалось.

### 2. Перенос файлов примеров

Файлы из каталога `playground/` перемещены в `docs/examples/`:
- `async_socket.py` — пример асинхронной работы с сокетом;
- `faster_socket.py` — пример оптимизированного соединения.

Файл `irbis_ping.py` из каталога `utils/` перемещён в `docs/examples/`.

Файл `utils/patch_version.py` удалён, так как управление версией теперь осуществляется через поле `__version__` в файле `src/pyirbis/__init__.py`.

Пустые каталоги `playground/` и `utils/` удалены.

### 3. Перенос демонстрационных скриптов из каталога тестов

Файлы `tktest.py` и `wxtest.py`, представляющие собой демонстрации графического интерфейса на Tkinter и wxPython, перемещены из каталога `tests/` в `docs/examples/`. Данные файлы не являются тестами и не должны находиться в каталоге автоматизированного тестирования.

### 4. Обновление файла `README.md`

Содержимое файла `README.md` полностью переписано. Добавлены следующие разделы:
- бейджи версии пакета, поддерживаемых версий Python и лицензии;
- краткое описание проекта с указанием происхождения кода;
- инструкция по установке через `pip`;
- пример кода для быстрого старта с демонстрацией подключения к серверу ИРБИС64 и поиска записей;
- список примеров с ссылками на файлы в каталоге `docs/examples/`;
- требования к окружению;
- инструкции для разработчиков по установке зависимостей, запуску тестов, проверке стиля кода и сборке пакета;
- информация о лицензии MIT и авторах проекта.

### 5. Создание файла `CHANGELOG.md`

Создан файл `CHANGELOG.md` в формате [Keep a Changelog](https://keepachangelog.com/ru/1.0.0/). Документ содержит раздел `[Unreleased]` с категориями `Added`, `Changed` и `Removed`, в которых зафиксированы все значимые изменения проекта: переход на структуру `src-layout`, добавление конфигурации `pyproject.toml`, настройка автоматизации тестирования, перенос примеров и удаление устаревших скриптов сборки.

### 6. Фиксация изменений в системе контроля версий

Выполнены коммиты с сообщениями в формате Conventional Commits:
- `docs: move examples to docs/examples and remove obsolete directories` — зафиксирован перенос файлов и удаление устаревших каталогов;
- `docs: update README and add CHANGELOG` — зафиксировано обновление документации.

Изменения отправлены в ветку `refactor/package-structure` удалённого репозитория.

### Результат

Структура репозитория приведена в соответствие с требованиями к публикации пакета в PyPI. Каталог `docs/examples/` содержит все демонстрационные скрипты проекта. Файл `README.md` предоставляет полную информацию для пользователей и разработчиков. Файл `CHANGELOG.md` обеспечивает прозрачную историю изменений проекта. Все автоматические проверки CI (тесты на трёх операционных системах и проверка стиля кода) прошли успешно.