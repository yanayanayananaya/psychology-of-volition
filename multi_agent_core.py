
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from agents import (
    run_answerer,
    run_critic,
    run_corrector,
    run_judge,
    DEFAULT_MODEL,
)


BASE_DIR = Path(__file__).resolve().parent
VECTOR_DB_PATH = Path(r"C:\volition_chroma_db")

EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "volition_knowledge"

_embedding_model = None
_collection = None


def get_knowledge_base():
    """Подключается к существующей векторной базе знаний."""
    global _embedding_model, _collection

    if not VECTOR_DB_PATH.exists():
        raise FileNotFoundError(
            f"Векторная база не найдена: {VECTOR_DB_PATH}"
        )

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    if _collection is None:
        client = chromadb.PersistentClient(
            path=str(VECTOR_DB_PATH)
        )

        try:
            _collection = client.get_collection(
                name=COLLECTION_NAME
            )
        except Exception as error:
            raise RuntimeError(
                f"Коллекция {COLLECTION_NAME} не найдена."
            ) from error

    return _embedding_model, _collection


def retrieve_context(question, top_k=5):
    """Находит подходящие фрагменты в базе знаний."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Вопрос не должен быть пустым.")

    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k должен быть положительным целым числом.")

    model, collection = get_knowledge_base()

    if collection.count() == 0:
        return "База знаний пока пуста.", []

    top_k = min(top_k, collection.count())

    query_embedding = model.encode(
        question.strip()
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    context_parts = []
    sources = []

    for index, document in enumerate(documents):
        if not document:
            continue

        metadata = (
            metadatas[index]
            if index < len(metadatas) and metadatas[index]
            else {}
        )

        source = metadata.get(
            "source",
            "Неизвестный источник"
        )

        page = metadata.get("page", "Не указана")

        context_parts.append(
            f"Источник: {source}\n"
            f"Страница: {page}\n"
            f"Фрагмент:\n{document}"
        )

        source_info = {
            "source": source,
            "page": page
        }

        if source_info not in sources:
            sources.append(source_info)

    context = "\n\n---\n\n".join(context_parts)

    if not context:
        context = "Подходящие материалы не найдены."

    return context, sources


def run_pipeline(question, model=DEFAULT_MODEL, top_k=5):
    """
    Полный цикл:
    Поиск → Ответчик → Критик → Корректор → Судья.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Введите вопрос для ассистента.")

    question = question.strip()

    # 1. Поиск информации
    context, sources = retrieve_context(
        question,
        top_k=top_k
    )

    # 2. Ответчик
    answer = run_answerer(
        question=question,
        context=context,
        model=model
    )

    # Если Ответчик не смог сформировать ответ,
    # остальные агенты не запускаются.
    if not answer or answer.startswith("Ответчик не смог"):
        return {
            "question": question,
            "answer": answer or "Ответчик не смог сформировать ответ.",
            "critique": "Проверка не проводилась.",
            "corrected_answer": answer or "Ответчик не смог сформировать ответ.",
            "evaluation": {
                "score": 0,
                "reason": "Остальные агенты не запускались."
            },
            "sources": sources
        }

    # 3. Критик
    critique = run_critic(
        question=question,
        answer=answer,
        context=context,
        model=model
    )

    # 4. Корректор
    corrected_answer = run_corrector(
        question=question,
        answer=answer,
        critique=critique,
        model=model
    )

    # 5. Судья
    evaluation = run_judge(
        question=question,
        answer=corrected_answer,
        original_answer=answer,
        critique=critique,
        model=model
    )

    return {
        "question": question,
        "answer": answer,
        "critique": critique,
        "corrected_answer": corrected_answer,
        "evaluation": evaluation,
        "sources": sources
    }
