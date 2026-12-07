import json
import re
from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DEMO_FILE = BASE_DIR / "demo_data.json"
TEST_FILE = BASE_DIR / "test_questions.json"

st.set_page_config(
    page_title="Психология воли — демоверсия",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f7f5fb 0%, #f2f7fa 100%);
}
.main-title {
    text-align: center;
    padding: 18px 0 8px 0;
}
.agent-card {
    background: rgba(255,255,255,0.85);
    border: 1px solid #e7e2ef;
    border-radius: 14px;
    padding: 16px;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_demo_data():
    with open(DEMO_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_question(question):
    question = question.casefold().strip()
    question = re.sub(r"[?!.,:;]+$", "", question)
    return " ".join(question.split())


try:
    demo_data = load_demo_data()
except Exception as error:
    st.error(f"Не удалось загрузить demo_data.json: {error}")
    st.stop()

question_lookup = {
    normalize_question(question): question
    for question in demo_data
}


def find_demo_result(question):
    key = normalize_question(question)
    original_question = question_lookup.get(key)
    if original_question is None:
        return None
    return demo_data[original_question]


def show_result(result):
    st.markdown('<div class="agent-card">', unsafe_allow_html=True)
    st.subheader("1. Ответчик")
    st.write(result["answer"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="agent-card">', unsafe_allow_html=True)
    st.subheader("2. Критик")
    st.write(result["critique"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="agent-card">', unsafe_allow_html=True)
    st.subheader("3. Корректор")
    st.write(result["corrected_answer"])
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="agent-card">', unsafe_allow_html=True)
    st.subheader("4. Судья")
    evaluation = result.get("evaluation", {})
    score = evaluation.get("score", "—")
    st.metric("Оценка ответа", f"{score}/10")
    st.write(evaluation.get("reason", "Обоснование не указано."))
    st.markdown("</div>", unsafe_allow_html=True)

    sources = result.get("sources", [])
    if sources:
        with st.expander("Источники знаний"):
            for source in sources:
                if isinstance(source, dict):
                    name = source.get("source", "Источник")
                    page = source.get("page")
                    if page:
                        st.write(f"• {name}, стр. {page}")
                    else:
                        st.write(f"• {name}")
                else:
                    st.write(f"• {source}")


st.markdown(
    '<div class="main-title"><h1>🧠 Психология воли</h1>'
    '<p>Мультиагентный помощник по психологии волевой регуляции</p></div>',
    unsafe_allow_html=True
)

st.info(
    "Демонстрационный режим: ответы подготовлены заранее. "
    "В этой версии агенты не запускают языковую модель в реальном времени."
)

with st.sidebar:
    st.header("О проекте")
    st.write(
        "Демонстрация системы из четырёх ролей: "
        "Ответчик, Критик, Корректор и Судья."
    )
    st.caption("В демоверсии доступны 8 подготовленных вопросов.")
    st.divider()
    st.write("Материал носит образовательный характер и не предназначен "
             "для постановки диагнозов или назначения лечения.")

chat_tab, evaluation_tab = st.tabs(["💬 Диалог", "📊 Тестирование"])

with chat_tab:
    st.subheader("Задайте вопрос")

    selected_question = st.selectbox(
        "Или выберите готовый вопрос:",
        ["— Выберите вопрос —"] + list(demo_data.keys())
    )

    if st.button("Показать ответ", key="show_selected"):
        if selected_question != "— Выберите вопрос —":
            st.session_state["demo_current_question"] = selected_question
        else:
            st.warning("Сначала выберите вопрос.")

    prompt = st.chat_input("Введите один из восьми подготовленных вопросов")

    if prompt:
        st.session_state["demo_current_question"] = prompt

    current_question = st.session_state.get("demo_current_question")

    if current_question:
        st.markdown(f"**Вопрос:** {current_question}")
        result = find_demo_result(current_question)

        if result:
            show_result(result)
        else:
            st.warning(
                "Для этого вопроса пока нет подготовленного ответа. "
                "В демоверсии доступны только восемь вопросов из списка."
            )
            st.write("Доступные вопросы:")
            for question in demo_data:
                st.write(f"• {question}")

with evaluation_tab:
    st.subheader("Проверка подготовленных вопросов")

    test_questions = list(demo_data.keys())

    if TEST_FILE.exists():
        try:
            with open(TEST_FILE, "r", encoding="utf-8") as file:
                test_data = json.load(file)
            if isinstance(test_data, list):
                available = [
                    item.get("question")
                    for item in test_data
                    if isinstance(item, dict)
                    and item.get("question") in demo_data
                ]
                if available:
                    test_questions = available
        except Exception:
            pass

    test_question = st.selectbox(
        "Выберите тестовый вопрос:",
        test_questions,
        key="evaluation_question"
    )

    if st.button("Проверить ответ", key="run_evaluation"):
        result = find_demo_result(test_question)
        if result:
            st.markdown(f"**Вопрос:** {test_question}")
            st.subheader("Итоговый ответ")
            st.write(result["corrected_answer"])
            evaluation = result.get("evaluation", {})
            st.metric("Оценка Судьи", f'{evaluation.get("score", "—")}/10')
            st.write(evaluation.get("reason", ""))