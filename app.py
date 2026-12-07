
import json
import os
from pathlib import Path

import streamlit as st

from multi_agent_core import run_pipeline


# --------------------------------------------------
# ПУТИ ПРОЕКТА
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
TEST_QUESTIONS_PATH = BASE_DIR / "test_questions.json"


# --------------------------------------------------
# НАСТРОЙКИ СТРАНИЦЫ
# --------------------------------------------------

st.set_page_config(
    page_title="Психология воли | AI Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# СТИЛИЗАЦИЯ
# --------------------------------------------------

st.markdown("""
<style>

/* Основной фон */

.stApp {
    background:
        radial-gradient(
            circle at 5% 5%,
            rgba(177, 190, 255, 0.30),
            transparent 35%
        ),
        radial-gradient(
            circle at 95% 10%,
            rgba(255, 205, 230, 0.35),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #f4f5ff 0%,
            #f9f7ff 50%,
            #fff5fa 100%
        );
}

/* Основная ширина */

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Боковая панель */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #e8edff 0%,
        #f4eaff 55%,
        #fff0f6 100%
    );
    border-right: 1px solid rgba(255,255,255,0.8);
}

/* Заголовки */

h1, h2, h3 {
    color: #343b61 !important;
    letter-spacing: -0.5px;
}

p, label, .stMarkdown {
    color: #59617e;
}

/* Главная карточка */

.hero-card {
    background: linear-gradient(
        120deg,
        rgba(255,255,255,0.94),
        rgba(237,242,255,0.90),
        rgba(255,239,248,0.90)
    );
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 28px;
    padding: 36px 30px;
    text-align: center;
    box-shadow: 0 12px 40px rgba(120,130,180,0.10);
    margin-bottom: 25px;
}

.hero-icon {
    font-size: 42px;
    margin-bottom: 8px;
}

.hero-title {
    font-size: 34px;
    font-weight: 750;
    color: #42476e;
    margin-bottom: 8px;
}

.hero-subtitle {
    color: #8589a8;
    font-size: 16px;
}

/* Маленькие подписи */

.section-caption {
    color: #9296b0;
    font-size: 13px;
    letter-spacing: 1px;
    text-transform: uppercase;
    font-weight: 700;
    margin-bottom: 12px;
}

/* Карточки агентов */

.agent-card {
    background: rgba(255,255,255,0.82);
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 20px;
    padding: 20px;
    min-height: 130px;
    box-shadow: 0 7px 22px rgba(110,120,170,0.07);
    margin-bottom: 12px;
}

.agent-icon {
    font-size: 25px;
    margin-bottom: 8px;
}

.agent-name {
    font-weight: 700;
    color: #464d72;
    font-size: 17px;
}

.agent-description {
    color: #9297b0;
    font-size: 13px;
    margin-top: 5px;
}

/* Карточка ответа */

.result-card {
    background: rgba(255,255,255,0.88);
    border: 1px solid #ffffff;
    border-radius: 22px;
    padding: 22px;
    box-shadow: 0 8px 25px rgba(110,120,170,0.07);
    margin-bottom: 16px;
}

/* Кнопки */

.stButton > button {
    border: 1px solid rgba(255,255,255,0.95);
    border-radius: 15px;
    background: linear-gradient(
        120deg,
        #e5e9ff,
        #f3e5ff,
        #ffe8f2
    );
    color: #515779;
    font-weight: 600;
    min-height: 48px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border: 1px solid #d5c9f5;
    color: #41476d;
    box-shadow: 0 5px 15px rgba(150,130,200,0.15);
    transform: translateY(-2px);
}

/* Поле ввода */

[data-testid="stChatInput"] {
    border-radius: 20px;
}

[data-testid="stChatInput"] textarea {
    background: rgba(255,255,255,0.95);
}

/* Метрики */

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.75);
    padding: 15px;
    border-radius: 17px;
    border: 1px solid white;
}

/* Раскрывающиеся блоки */

[data-testid="stExpander"] {
    background: rgba(255,255,255,0.72);
    border: 1px solid white;
    border-radius: 15px;
}

/* Разделители */

hr {
    border-color: rgba(180,180,220,0.25);
}

/* Информационные сообщения */

[data-testid="stAlert"] {
    border-radius: 15px;
}

/* Вкладки */

.stTabs [data-baseweb="tab"] {
    border-radius: 12px;
    color: #707796;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #6764a2 !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# СОСТОЯНИЕ ПРИЛОЖЕНИЯ
# --------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# --------------------------------------------------
# БОКОВАЯ ПАНЕЛЬ
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🧠 Воля")

    st.caption("MULTI-AGENT AI ASSISTANT")

    st.divider()

    st.markdown("### ⚙️ Настройки")

    model = st.selectbox(
        "Локальная модель Ollama",
        ["qwen2.5:1.5b", "qwen2.5:3b"],
        index=0
    )

    st.caption(
        "Модель работает локально через Ollama. "
        "Вопросы и ответы не отправляются во внешний ИИ-сервис."
    )

    st.divider()

    st.markdown("### ✨ О проекте")

    st.write(
        "Мультиагентный интеллектуальный помощник "
        "по теме психологии воли."
    )

    st.markdown(
        """
        **Четыре интеллектуальных агента:**

        💬 Ответчик

        🔍 Критик

        ✏️ Корректор

        ⚖️ Судья
        """
    )

    st.divider()

    if st.button(
        "🗑️ Очистить историю",
        use_container_width=True
    ):
        st.session_state.history = []
        st.rerun()

    st.caption("Учебный исследовательский проект")


# --------------------------------------------------
# --------------------------------------------------
# ГЛАВНЫЙ ЭКРАН
# --------------------------------------------------

st.html("""
<div class="hero-card">

    <div class="hero-icon">🧠</div>

    <div class="hero-title">
        Психология воли
    </div>

    <div class="hero-subtitle">
        Ваш интеллектуальный психологический ассистент
    </div>

</div>
""")


# --------------------------------------------------
# ИНФОРМАЦИЯ О СИСТЕМЕ
# --------------------------------------------------

st.markdown(
    """
    <div class="section-caption">
        MULTI-AGENT SYSTEM
    </div>
    """,
    unsafe_allow_html=True
)

agent_columns = st.columns(4)

agents_info = [
    ("💬", "Ответчик", "Формирует ответ"),
    ("🔍", "Критик", "Проверяет информацию"),
    ("✏️", "Корректор", "Исправляет недостатки"),
    ("⚖️", "Судья", "Оценивает результат")
]

for column, agent in zip(agent_columns, agents_info):

    icon, name, description = agent

    with column:
        st.markdown(
            f"""
            <div class="agent-card">
                <div class="agent-icon">{icon}</div>
                <div class="agent-name">{name}</div>
                <div class="agent-description">{description}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


# --------------------------------------------------
# ДИСКЛЕЙМЕР
# --------------------------------------------------

st.info(
    "Важно: ассистент предназначен для учебных и "
    "информационных целей. Он не ставит диагнозы, "
    "не назначает лечение и не заменяет консультацию "
    "квалифицированного психолога или врача."
)


# --------------------------------------------------
# СТАРТОВЫЕ ВОПРОСЫ
# --------------------------------------------------

st.markdown("### ✨ Попробуйте начать с вопроса")

starter_questions = [
    "Что такое воля в психологии?",
    "Какие существуют волевые качества личности?",
    "Что такое волевое усилие?",
    "Как развивается сила воли?"
]

starter_columns = st.columns(4)

for index, question_text in enumerate(starter_questions):

    with starter_columns[index]:

        if st.button(
            question_text,
            key=f"starter_{index}",
            use_container_width=True
        ):
            st.session_state.pending_question = question_text


# --------------------------------------------------
# ВКЛАДКИ
# --------------------------------------------------

local_mode = os.environ.get("SPACE") != "true"

if local_mode:

    chat_tab, evaluation_tab = st.tabs(
        ["💬 Диалог с ассистентом", "🧪 Оценка системы"]
    )

else:

    chat_tab = st.container()
    evaluation_tab = None


# --------------------------------------------------
# ФУНКЦИЯ ОТОБРАЖЕНИЯ РЕЗУЛЬТАТА
# --------------------------------------------------

def show_result(result):

    # Ответчик

    st.markdown("### 💬 1. Ответчик")

    with st.container(border=True):

        st.write(result["answer"])


    # Критик и Корректор

    st.markdown("### 🔍 Проверка и улучшение ответа")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### 🔍 2. Критик")

        with st.container(border=True):

            st.write(result["critique"])


    with col2:

        st.markdown("#### ✏️ 3. Корректор")

        with st.container(border=True):

            st.write(result["corrected_answer"])


    # Судья

    st.markdown("### ⚖️ 4. Судья")

    evaluation = result["evaluation"]

    with st.container(border=True):

        metric_col, reason_col = st.columns([1, 3])

        with metric_col:

            st.metric(
                "Итоговая оценка",
                f'{evaluation["score"]}/10'
            )

        with reason_col:

            st.markdown("**Обоснование оценки**")

            st.write(evaluation["reason"])


    # Источники

    with st.expander("📚 Источники и найденные материалы"):

        if result["sources"]:

            for source in result["sources"]:

                st.write(
                    f'📄 {source["source"]}, '
                    f'страница: {source["page"]}'
                )

        else:

            st.write("Источники не найдены.")


# --------------------------------------------------
# ОСНОВНОЙ ДИАЛОГ
# --------------------------------------------------

with chat_tab:

    st.markdown("### 💬 Диалог с ассистентом")

    # История диалога

    for item in st.session_state.history:

        with st.chat_message("user"):

            st.write(item["question"])


        with st.chat_message("assistant"):

            show_result(item["result"])


    # Получение вопроса

    typed_question = st.chat_input(
        "Напишите свой вопрос о психологии воли..."
    )

    question = typed_question

    if st.session_state.pending_question:

        question = st.session_state.pending_question

        st.session_state.pending_question = None


    # Запуск системы

    if question:

        with st.chat_message("user"):

            st.write(question)


        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "✨ Четыре агента анализируют ваш вопрос..."
                ):

                    result = run_pipeline(
                        question=question,
                        model=model
                    )


                show_result(result)


                # Сохранение результата

                st.session_state.history.append({
                    "question": question,
                    "result": result
                })


            except Exception as error:

                st.error(
                    "Не удалось обработать вопрос. "
                    "Проверьте, запущена ли Ollama "
                    "и доступна ли база знаний."
                )

                with st.expander("Подробности ошибки"):

                    st.code(str(error))


# --------------------------------------------------
# ЛОКАЛЬНОЕ ТЕСТИРОВАНИЕ
# --------------------------------------------------

if local_mode and evaluation_tab is not None:

    with evaluation_tab:

        st.markdown("### 🧪 Тестирование системы")

        st.write(
            "Проверьте работу мультиагентной системы "
            "на заранее подготовленных вопросах."
        )

        if TEST_QUESTIONS_PATH.exists():

            try:

                with TEST_QUESTIONS_PATH.open(
                    "r",
                    encoding="utf-8"
                ) as file:

                    test_questions = json.load(file)


                selected_question = st.selectbox(
                    "Выберите тестовый вопрос",
                    test_questions,
                    format_func=lambda item: (
                        f'{item["id"]}. {item["question"]}'
                    )
                )


                if st.button(
                    "🚀 Запустить тест",
                    type="primary"
                ):

                    try:

                        with st.spinner(
                            "Выполняется тестирование..."
                        ):

                            test_result = run_pipeline(
                                question=selected_question["question"],
                                model=model
                            )


                        st.success("Тест завершён!")

                        st.markdown("**Вопрос:**")

                        st.write(
                            selected_question["question"]
                        )


                        st.markdown("**Ответ ассистента:**")

                        with st.container(border=True):

                            st.write(
                                test_result["corrected_answer"]
                            )


                        st.metric(
                            "Оценка Судьи",
                            f'{test_result["evaluation"]["score"]}/10'
                        )

                        st.write(
                            test_result["evaluation"]["reason"]
                        )


                        st.markdown("**Ожидаемые темы:**")

                        st.write(
                            ", ".join(
                                selected_question["expected_topics"]
                            )
                        )


                    except Exception as error:

                        st.error(
                            "Во время тестирования произошла ошибка."
                        )

                        st.code(str(error))


            except (json.JSONDecodeError, KeyError, TypeError) as error:

                st.error(
                    f"Не удалось прочитать файл "
                    f"тестовых вопросов: {error}"
                )


        else:

            st.warning(
                "Файл test_questions.json не найден."
            )
