
"""Тестирование инструментов проекта «Психология воли»."""

import tempfile
from pathlib import Path

import tools


def test_lookup_glossary_finds_term():
    """Проверяет поиск существующего термина."""
    result = tools.lookup_glossary("воля")

    assert "воля:" in result.lower()
    assert "сознательной регуляции" in result.lower()


def test_lookup_glossary_ignores_letter_case():
    """Проверяет поиск без учёта регистра."""
    result = tools.lookup_glossary("ВОЛЯ")

    assert "воля:" in result.lower()
    assert "сознательной регуляции" in result.lower()


def test_lookup_glossary_finds_partial_term():
    """Проверяет частичный поиск термина."""
    result = tools.lookup_glossary("мотив")

    assert "мотив" in result.lower()
    assert "побуждение" in result.lower()


def test_lookup_glossary_handles_missing_term():
    """Проверяет обработку отсутствующего термина."""
    result = tools.lookup_glossary("несуществующий термин")

    assert "не найден" in result.lower()


def test_lookup_glossary_handles_empty_input():
    """Проверяет обработку пустого ввода."""
    result = tools.lookup_glossary("")

    assert "не указан" in result.lower()


def test_read_notes_finds_note():
    """Проверяет поиск заметки по имени файла."""
    result = tools.read_notes("definition")

    assert "Заметка: definition" in result
    assert "воли" in result.lower()


def test_read_notes_handles_missing_topic():
    """Проверяет обработку отсутствующей заметки."""
    result = tools.read_notes("несуществующая тема")

    assert "не найдено" in result.lower()


def test_read_notes_handles_empty_input():
    """Проверяет обработку пустой темы."""
    result = tools.read_notes("")

    assert "не указана" in result.lower()


def test_tools_schema():
    """Проверяет наличие необходимых инструментов."""
    tool_names = {
        item["function"]["name"]
        for item in tools.TOOLS
    }

    assert "lookup_glossary" in tool_names
    assert "read_notes" in tool_names
    assert "add_numbers" not in tool_names


def test_missing_glossary_file():
    """Проверяет обработку отсутствующего файла словаря."""
    original_path = tools.GLOSSARY_PATH

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            tools.GLOSSARY_PATH = Path(temp_dir) / "missing.json"

            result = tools.lookup_glossary("воля")

            assert "не найден" in result.lower()

    finally:
        tools.GLOSSARY_PATH = original_path


def run_all_tests():
    """Запускает все тесты последовательно."""

    tests = [
        test_lookup_glossary_finds_term,
        test_lookup_glossary_ignores_letter_case,
        test_lookup_glossary_finds_partial_term,
        test_lookup_glossary_handles_missing_term,
        test_lookup_glossary_handles_empty_input,
        test_read_notes_finds_note,
        test_read_notes_handles_missing_topic,
        test_read_notes_handles_empty_input,
        test_tools_schema,
        test_missing_glossary_file,
    ]

    passed = 0

    for test in tests:
        try:
            test()
            print(f"[OK] {test.__name__}")
            passed += 1

        except AssertionError as error:
            print(f"[ОШИБКА] {test.__name__}: {error}")

        except Exception as error:
            print(f"[ОШИБКА] {test.__name__}: {type(error).__name__}: {error}")

    print(f"\nРезультат: {passed}/{len(tests)} тестов пройдено.")

    if passed == len(tests):
        print("Все тесты успешно пройдены!")
    else:
        raise SystemExit(1)


if __name__ == "__main__":
    run_all_tests()
