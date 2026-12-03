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
