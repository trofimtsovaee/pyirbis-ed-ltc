# pyirbis-ed-ltc

[![PyPI version](https://img.shields.io/pypi/v/pyirbis-ed-ltc)](https://pypi.org/project/pyirbis-ed-ltc/)
[![Python versions](https://img.shields.io/pypi/pyversions/pyirbis-ed-ltc)](https://pypi.org/project/pyirbis-ed-ltc/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Клиент для библиотечной системы ИРБИС64 на чистом Python.

Форк проекта [PythonIrbis](https://github.com/amironov73/PythonIrbis), переработанный для публикации в PyPI.

## Установка

```bash
pip install pyirbis-ed-ltc
```

## Быстрый старт

```python
import pyirbis

# Подключение к серверу ИРБИС64
with pyirbis.Connection(host="127.0.0.1", port=6666, 
                        username="librarian", password="secret") as db:
    # Поиск записей
    records = db.search("K=Python")
    print(f"Найдено записей: {len(records)}")
    
    # Чтение конкретной записи
    record = db.read_record(1)
    print(record)
```

## Примеры использования

Дополнительные примеры находятся в папке [`docs/examples/`](docs/examples/):

- `example01.py` — базовые операции
- `example02.py` — продвинутые запросы
- `async_socket.py` — асинхронная работа с сокетом
- `faster_socket.py` — оптимизированное соединение
- `irbis_ping.py` — проверка доступности сервера
- `tktest.py` — демонстрация GUI на Tkinter
- `wxtest.py` — демонстрация GUI на wxPython

## Требования

- Python 3.9 или выше
- Сервер ИРБИС64 (для онлайн-операций)

## Разработка

### Установка зависимостей

```bash
pip install -e ".[dev]"
```

### Запуск тестов

```bash
# Только офлайн-тесты (не требуют сервера)
pytest

# Все тесты, включая онлайн
pytest -m online

# Тесты на всех поддерживаемых версиях Python
tox
```

### Проверка стиля кода

```bash
tox -e lint
```

### Сборка пакета

```bash
python -m build
```

## Лицензия

MIT

## Авторы

- Трофимцова Екатерина, Чащина Ксения, Лебедева Наталия