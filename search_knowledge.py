
import chromadb
from sentence_transformers import SentenceTransformer

DB_DIR = "data/vector_db"
COLLECTION_NAME = "volition_knowledge"

print("Загружаем модель...")
model = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)

print("Подключаем базу знаний...")
client = chromadb.PersistentClient(path=DB_DIR)

collection = client.get_collection(
    name=COLLECTION_NAME
)

print(f"База знаний загружена: {collection.count()} фрагментов")


def search_knowledge(question, top_k=5):
    question_embedding = model.encode(
        [question]
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=top_k
    )

    print("\nРезультаты поиска:\n")

    for i, document in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][i]

        print(f"\n--- Результат {i + 1} ---")
        print(f"Источник: {metadata['source']}")
        print(f"Страница: {metadata['page']}")
        print(document)


if __name__ == "__main__":
    question = input("\nЗадай вопрос о воле: ")
    search_knowledge(question)
