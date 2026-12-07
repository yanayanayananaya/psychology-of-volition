
import json
import urllib.request
import urllib.error

import chromadb
from sentence_transformers import SentenceTransformer


# Настройки
DB_DIR = "data/vector_db"
COLLECTION_NAME = "volition_knowledge"
OLLAMA_MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/chat"

print("Загружаем модель поиска...")
embedding_model = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)

print("Подключаем базу знаний...")
client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_collection(name=COLLECTION_NAME)

print(f"База знаний готова: {collection.count()} фрагментов")


def search_knowledge(question, top_k=5):
    """Ищет подходящие фрагменты в учебных материалах."""

    embedding = embedding_model.encode([question]).tolist()

    results = collection.query(
        query_embeddings=embedding,
        n_results=top_k
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context_parts = []
    sources = []

    for i, document in enumerate(documents):
        metadata = metadatas[i]

        source = metadata.get("source", "Неизвестный источник")
        page = metadata.get("page", -1)

        context_parts.append(
            f"Источник: {source}, страница: {page}\n{document}"
        )

        sources.append((source, page))

    return "\n\n".join(context_parts), sources


def ask_volya(question):
    """Формирует ответ с помощью языковой модели."""

    context, sources = search_knowledge(question)

    prompt = f"""
Ты — психологический помощник «Воля».

Отвечай на русском языке, понятно, спокойно и доброжелательно.

Используй предоставленные фрагменты учебных материалов
как основной источник информации.

Не выдумывай факты и не приписывай учебникам того,
чего в них нет. Если информации недостаточно,
честно сообщи об этом.

Не ставь медицинских диагнозов и не назначай лечение.
Ты являешься информационным помощником, а не заменой
психолога или врача.

ФРАГМЕНТЫ ИЗ БАЗЫ ЗНАНИЙ:

{context}

ВОПРОС ПОЛЬЗОВАТЕЛЯ:
{question}
"""

    data = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["message"]["content"]

        print("\nВОЛЯ ОТВЕЧАЕТ:\n")
        print(answer)

        print("\nИСТОЧНИКИ, ИСПОЛЬЗОВАННЫЕ ПРИ ПОИСКЕ:")
        for source, page in sources:
            print(f"- {source}, страница {page}")

    except urllib.error.URLError as error:
        print("\nНе удалось подключиться к Ollama.")
        print("Проверь, запущена ли программа Ollama.")
        print(f"Подробности: {error}")

    except Exception as error:
        print(f"\nПроизошла ошибка: {error}")


if __name__ == "__main__":
    print("\n" + "=" * 45)
    print("ПСИХОЛОГИЧЕСКИЙ ПОМОЩНИК «ВОЛЯ»")
    print("Для выхода напиши: выход")
    print("=" * 45)

    while True:
        question = input("\nТвой вопрос: ").strip()

        if question.lower() in ("выход", "exit", "quit"):
            print("До встречи! ❤️")
            break

        if question:
            ask_volya(question)
