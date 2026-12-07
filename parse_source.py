
from pathlib import Path
import fitz
import re
import json

# Папки проекта
RAW_DIR = Path("data/raw")
PARSED_DIR = Path("data/parsed")

# Создаём папку parsed, если её ещё нет
PARSED_DIR.mkdir(parents=True, exist_ok=True)


def clean_text(text):
    """Очищаем извлечённый текст."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_pdf(pdf_path):
    """Извлекаем текст из PDF с сохранением номеров страниц."""
    document = fitz.open(pdf_path)
    pages = []

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text")
        text = clean_text(text)

        if text:
            pages.append(
                f"\n\n--- Страница {page_number} ---\n\n{text}"
            )

    document.close()
    return "\n".join(pages), len(pages)


def main():
    pdf_files = list(RAW_DIR.rglob("*.pdf"))

    if not pdf_files:
        print("PDF-файлы не найдены в папке data/raw")
        return

    report = []

    for pdf_path in pdf_files:
        print(f"Обрабатываем: {pdf_path.name}")

        text, pages_count = parse_pdf(pdf_path)

        output_name = pdf_path.stem + ".txt"
        output_path = PARSED_DIR / output_name

        output_path.write_text(text, encoding="utf-8")

        report.append({
            "source": pdf_path.name,
            "parsed_file": output_name,
            "pages_with_text": pages_count,
            "characters": len(text)
        })

        print(f"Сохранено: {output_path}")
        print(f"Страниц с текстом: {pages_count}")
        print(f"Символов: {len(text)}")
        print("-" * 40)

    report_path = PARSED_DIR / "parsing_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    print("\nПарсинг завершён!")
    print(f"Обработано документов: {len(report)}")


if __name__ == "__main__":
    main()
