"""Тесты разбора прямых зависимостей из метаданных npm."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from npm_parser import extract_direct_dependencies

def test_extract_dependencies_merges_sections():
    """Проверка извлечения зависимостей из словаря npm."""
    data = {
        "dependencies": {"a": "1", "b": "2"}
    }
    assert extract_direct_dependencies(data) == ["a", "b"]

def test_extract_dependencies_empty():
    """Проверка пустого словаря."""
    assert extract_direct_dependencies({}) == []