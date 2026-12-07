
from pathlib import Path
import json
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
CHUNKS_FILE = BASE_DIR / "data" / "chunks" / "chunks.jsonl"
DB_DIR = r"C:\volition_chroma_db"
COLLECTION_NAME = "volition_knowledge"


def main():
    if not CHUNKS_FILE.exists():
        print(f"Файл не найден: {CHUNKS_FILE}")
        return

    print("Загружаем модель для создания эмбеддингов...")
    model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

    print("Подключаем векторную базу...")
    client = chromadb.PersistentClient(path=DB_DIR)

    # Создаём чистую коллекцию
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    chunks = []
    with CHUNKS_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    print(f"Загружено фрагментов: {len(chunks)}")

    batch_size = 64

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        texts = [item["text"] for item in batch]
        ids = [str(item["id"]) for item in batch]

        metadatas = [
            {
                "source": item["source"],
                "page": item["page"] if item["page"] is not None else -1
            }
            for item in batch
        ]

        embeddings = model.encode(
            texts,
            show_progress_bar=False
        ).tolist()

        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Добавлено: {min(start + batch_size, len(chunks))} / {len(chunks)}")

    print("\nВекторная база успешно создана!")
    print(f"Всего фрагментов: {collection.count()}")
    print(f"Папка базы: {DB_DIR}")


if __name__ == "__main__":
    main()
