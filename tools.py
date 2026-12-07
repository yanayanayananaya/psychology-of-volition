
"""Инструменты для работы с глоссарием и заметками по теме «Психология воли»."""

import json
from pathlib import Path


# Пути определяются относительно расположения этого файла.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
GLOSSARY_PATH = DATA_DIR / "glossary.json"
NOTES_DIR = DATA_DIR / "notes"


def lookup_glossary(term: str) -> str:
    """Ищет определение психологического термина в глоссарии."""

    if not isinstance(term, str) or not term.strip():
        return "Термин для поиска не указан."

    if not GLOSSARY_PATH.exists():
        return "Файл glossary.json не найден."

    try:
        with GLOSSARY_PATH.open("r", encoding="utf-8") as file:
            glossary = json.load(file)

    except json.JSONDecodeError:
        return "Ошибка: файл glossary.json содержит некорректный JSON."

    except OSError:
        return "Ошибка чтения файла glossary.json."

    if not isinstance(glossary, dict):
        return "Ошибка: глоссарий должен быть JSON-объектом."

    search_term = term.strip().casefold()

    # Сначала ищем точное совпадение.
    for key, value in glossary.items():
        if str(key).strip().casefold() == search_term:
            return f"{key}: {value}"

    # Если точного совпадения нет, ищем частичное.
    matches = []

    for key, value in glossary.items():
        if search_term in str(key).casefold():
            matches.append(f"{key}: {value}")

    if matches:
        return "\n".join(matches)

    return f"Термин «{term.strip()}» не найден в глоссарии."


def read_notes(topic: str) -> str:
    """Ищет и читает тематические заметки по психологии воли."""

    if not isinstance(topic, str) or not topic.strip():
        return "Тема заметок не указана."

    if not NOTES_DIR.exists():
        return "Папка с тематическими заметками не найдена."

    search_topic = topic.strip().casefold()
    found_notes = []

    try:
        for file_path in sorted(NOTES_DIR.glob("*.txt")):
            content = file_path.read_text(encoding="utf-8")

            # Поиск выполняется и по имени файла, и по содержимому.
            if (
                search_topic in file_path.stem.casefold()
                or search_topic in content.casefold()
            ):
                if content.strip():
                    found_notes.append(
                        f"Заметка: {file_path.stem}\n{content.strip()}"
                    )

    except OSError:
        return "Ошибка при чтении тематических заметок."

    if not found_notes:
        return f"Заметок по теме «{topic.strip()}» не найдено."

    return "\n\n---\n\n".join(found_notes)


# Описание инструментов для вызова через Ollama Tool Calling.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_glossary",
            "description": (
                "Ищет определение психологического термина "
                "в глоссарии по теме «Психология воли»."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "term": {
                        "type": "string",
                        "description": "Название психологического термина."
                    }
                },
                "required": ["term"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_notes",
            "description": (
                "Ищет и читает тематические учебные заметки "
                "по психологии воли."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Тема, по которой нужно найти заметки."
                    }
                },
                "required": ["topic"]
            }
        }
    }
]
