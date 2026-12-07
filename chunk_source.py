
from pathlib import Path
import re
import json

PARSED_DIR = Path("data/parsed")
CHUNKS_DIR = Path("data/chunks")

CHUNK_SIZE = 1200
OVERLAP = 200


def split_into_chunks(text):
    """Делит текст на фрагменты с небольшим пересечением."""
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):
            # Стараемся закончить фрагмент на границе предложения
            boundary = text.rfind(". ", start, end)

            if boundary == -1 or boundary < start + CHUNK_SIZE // 2:
                boundary = text.rfind(" ", start, end)

            if boundary != -1 and boundary > start:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(end - OVERLAP, start + 1)

    return chunks


def extract_pages(text):
    """Разделяет документ по маркерам страниц."""
    pattern = r"--- Страница (\d+) ---"
    matches = list(re.finditer(pattern, text))

    if not matches:
        return [(None, text)]

    pages = []

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        page_number = int(match.group(1))
        page_text = text[start:end].strip()

        if page_text:
            pages.append((page_number, page_text))

    return pages


def main():
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    txt_files = list(PARSED_DIR.glob("*.txt"))

    if not txt_files:
        print("Текстовые файлы не найдены!")
        return

    all_chunks = []
    chunk_id = 1

    for file_path in txt_files:
        print(f"Обрабатываем: {file_path.name}")

        text = file_path.read_text(encoding="utf-8")
        pages = extract_pages(text)

        for page_number, page_text in pages:
            parts = split_into_chunks(page_text)

            for part in parts:
                all_chunks.append({
                    "id": chunk_id,
                    "source": file_path.name,
                    "page": page_number,
                    "text": part
                })
                chunk_id += 1

        print(f"Готово: {file_path.name}")

    output_path = CHUNKS_DIR / "chunks.jsonl"

    with output_path.open("w", encoding="utf-8") as file:
        for chunk in all_chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("\nРазделение завершено!")
    print(f"Обработано документов: {len(txt_files)}")
    print(f"Всего фрагментов: {len(all_chunks)}")
    print(f"Результат сохранён: {output_path}")


if __name__ == "__main__":
    main()
