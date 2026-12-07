
"""Четыре агента мультиагентного ассистента по психологии воли."""

import json
import requests

from tools import (
    TOOLS,
    lookup_glossary,
    read_notes,
    GLOSSARY_PATH,
)


# --------------------------------------------------
# НАСТРОЙКИ OLLAMA
# --------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen2.5:3b"
TEMPERATURE = 0.2
MAX_TOOL_STEPS = 5
REQUEST_TIMEOUT = 180


# --------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# --------------------------------------------------

def ask_model(prompt, model=DEFAULT_MODEL, temperature=TEMPERATURE):
    """Отправляет обычный запрос локальной модели Ollama."""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "options": {"temperature": temperature}
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        return data.get("message", {}).get("content", "").strip()

    except requests.exceptions.ConnectionError:
        return "Ошибка: Ollama не запущена или недоступна."

    except requests.exceptions.Timeout:
        return "Ошибка: время ожидания ответа модели истекло."

    except requests.exceptions.HTTPError as error:
        return f"Ошибка HTTP при обращении к Ollama: {error}"

    except (requests.exceptions.RequestException, ValueError) as error:
        return f"Ошибка подключения к Ollama: {error}"


def load_glossary():
    """Загружает весь глоссарий для проверки и исправления ответов."""

    try:
        with GLOSSARY_PATH.open("r", encoding="utf-8") as file:
            glossary = json.load(file)

        if not isinstance(glossary, dict):
            return {}

        return glossary

    except (OSError, json.JSONDecodeError):
        return {}


def execute_tool(name, arguments):
    """Безопасно выполняет разрешённый инструмент."""

    available_tools = {
        "lookup_glossary": lookup_glossary,
        "read_notes": read_notes,
    }

    function = available_tools.get(name)

    if function is None:
        return f"Ошибка: инструмент {name} не разрешён."

    if not isinstance(arguments, dict):
        return "Ошибка: аргументы инструмента должны быть объектом."

    try:
        return str(function(**arguments))
    except TypeError:
        return "Ошибка: переданы некорректные аргументы инструмента."
    except Exception:
        return "Ошибка: не удалось выполнить инструмент."


def ask_model_with_tools(prompt, model=DEFAULT_MODEL):
    """Выполняет запрос с поддержкой Tool Calling, максимум пять шагов."""

    messages = [
        {"role": "user", "content": prompt}
    ]

    try:
        for _ in range(MAX_TOOL_STEPS):
            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": model,
                    "messages": messages,
                    "tools": TOOLS,
                    "stream": False,
                    "options": {"temperature": TEMPERATURE}
                },
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()
            data = response.json()
            assistant_message = data.get("message", {})

            if not isinstance(assistant_message, dict):
                return "Ошибка: Ollama вернула некорректный ответ."

            tool_calls = assistant_message.get("tool_calls", [])

            if not tool_calls:
                return assistant_message.get("content", "").strip()

            # Сохраняем сообщение модели с запросом инструментов.
            messages.append(assistant_message)

            for tool_call in tool_calls:
                function_data = tool_call.get("function", {})
                name = function_data.get("name")
                arguments = function_data.get("arguments", {})

                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = {}

                result = execute_tool(name, arguments)

                messages.append({
                    "role": "tool",
                    "tool_name": name or "unknown",
                    "content": result
                })

        # Если лимит вызовов исчерпан, просим модель завершить ответ.
        messages.append({
            "role": "user",
            "content": (
                "Лимит вызовов инструментов достигнут. "
                "Сформулируй ответ на основании уже полученных материалов. "
                "Не вызывай новые инструменты."
            )
        })

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": TEMPERATURE}
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        data = response.json()

        return data.get("message", {}).get("content", "").strip()

    except requests.exceptions.ConnectionError:
        return "Ошибка: Ollama не запущена или недоступна."

    except requests.exceptions.Timeout:
        return "Ошибка: время ожидания ответа модели истекло."

    except requests.exceptions.HTTPError as error:
        return f"Ошибка HTTP при обращении к Ollama: {error}"

    except (requests.exceptions.RequestException, ValueError) as error:
        return f"Ошибка подключения к Ollama: {error}"


# --------------------------------------------------
# 1. ОТВЕТЧИК
# --------------------------------------------------

def run_answerer(question, context, model=DEFAULT_MODEL):
    """Формирует ответ с использованием базы знаний и инструментов."""

    prompt = f"""
Ты — агент-Ответчик мультиагентного психологического ассистента.

Твоя специализация — психология воли.

Твоя задача — дать научно корректный ответ на вопрос пользователя.

Правила:
1. Отвечай на русском языке.
2. Используй предоставленный контекст базы знаний.
3. При необходимости вызывай lookup_glossary для проверки терминов.
4. При необходимости вызывай read_notes для получения подробностей.
5. Не придумывай факты и определения.
6. Не выдавай предположения за научные факты.
7. Если информации недостаточно, сообщи об этом.
8. Не ставь диагнозы и не назначай лечение.

МАТЕРИАЛЫ БАЗЫ ЗНАНИЙ:
{context}

ВОПРОС:
{question}

Сформируй содержательный, структурированный ответ.
"""

    result = ask_model_with_tools(prompt, model)

    if result.startswith("Ошибка:") or not result:
        return "Ответчик не смог сформировать ответ. " + (
            result or "Модель вернула пустой ответ."
        )

    return result


# --------------------------------------------------
# 2. КРИТИК
# --------------------------------------------------

def run_critic(question, answer, context, model=DEFAULT_MODEL):
    """Проверяет ответ, в том числе сверяет термины с глоссарием."""

    prompt = f"""
Ты — агент-Критик мультиагентного психологического ассистента.

Твоя задача — проверить ответ другого агента.

Обязательно проверь:
1. Соответствует ли ответ вопросу.
2. Нет ли фактических ошибок.
3. Нет ли выдуманной информации.
4. Не противоречат ли утверждения материалам базы знаний.
5. Нет ли чрезмерно категоричных рекомендаций.
6. Достаточно ли понятно изложен материал.
7. Корректно ли определены психологические термины.

ОБЯЗАТЕЛЬНАЯ ПРОВЕРКА ГЛОССАРИЯ:
- Найди в ответе психологические термины, определения которых
  приведены в глоссарии.
- Для проверки используй инструмент lookup_glossary.
- Сравни определение в ответе с определением из глоссария.
- Если обнаружено расхождение, обязательно укажи его в формате:

Определение термина «X» расходится с глоссарием:
в ответе — ...,
в глоссарии — ...

Не выдумывай расхождения и не изменяй определения глоссария.

Если проблем нет, напиши строго:
Проблем не найдено.

МАТЕРИАЛЫ БАЗЫ ЗНАНИЙ:
{context}

ВОПРОС:
{question}

ОТВЕТ ДЛЯ ПРОВЕРКИ:
{answer}

Представь результаты проверки.
"""

    return ask_model_with_tools(prompt, model)


# --------------------------------------------------
# 3. КОРРЕКТОР
# --------------------------------------------------

def run_corrector(question, answer, critique, model=DEFAULT_MODEL):
    """Исправляет ответ с учётом замечаний и определений глоссария."""

    if "Проблем не найдено" in critique:
        return answer

    glossary = load_glossary()

    if not glossary:
        glossary_text = "Глоссарий недоступен."
    else:
        glossary_text = json.dumps(
            glossary,
            ensure_ascii=False,
            indent=2
        )

    prompt = f"""
Ты — агент-Корректор мультиагентного психологического ассистента.

Исправь первоначальный ответ на основании замечаний Критика
и предоставленного глоссария.

Правила:
1. Сохраняй правильные части исходного ответа.
2. Исправляй обнаруженные ошибки.
3. Используй определения терминов из глоссария.
4. Не добавляй новые факты, которых нет в исходном ответе
   или глоссарии.
5. Не придумывай определения.
6. Сохраняй научный и понятный стиль.
7. Представь исправленный ответ целиком.

ВОПРОС:
{question}

ИСХОДНЫЙ ОТВЕТ:
{answer}

ЗАМЕЧАНИЯ КРИТИКА:
{critique}

ГЛОССАРИЙ:
{glossary_text}

Верни только исправленный ответ.
"""

    result = ask_model(prompt, model)

    if result.startswith("Ошибка:") or not result:
        return answer

    return result


# --------------------------------------------------
# 4. СУДЬЯ
# --------------------------------------------------


def run_judge(
    question,
    answer,
    original_answer,
    critique,
    model=DEFAULT_MODEL
):
    """Оценивает окончательный ответ по шкале от 1 до 10."""

    prompt = f"""
Ты — агент-Судья мультиагентного психологического ассистента.

Оцени окончательный ответ по критериям:
1. Научная корректность.
2. Полнота ответа.
3. Соответствие вопросу.
4. Понятность изложения.
5. Отсутствие неподтверждённых утверждений.

ВОПРОС:
{question}

ПЕРВОНАЧАЛЬНЫЙ ОТВЕТ:
{original_answer}

ЗАМЕЧАНИЯ КРИТИКА:
{critique}

ОКОНЧАТЕЛЬНЫЙ ОТВЕТ:
{answer}

Верни строго JSON с двумя обязательными полями:
{{
    "score": 8,
    "reason": "Краткое обоснование оценки"
}}

score — целое число от 1 до 10.
reason — непустая строка с обоснованием.
Не добавляй текст до или после JSON.
"""

    result = ask_model(prompt, model)

    if result.startswith("Ошибка:") or not result:
        return {
            "score": 0,
            "reason": result or "Судья вернул пустой ответ."
        }

    try:
        start = result.find("{")
        end = result.rfind("}") + 1

        if start == -1 or end == 0:
            raise ValueError("JSON не найден.")

        evaluation = json.loads(result[start:end])

        score = evaluation.get("score")
        reason = evaluation.get("reason")

        if isinstance(score, str) and score.isdigit():
            score = int(score)

        if (
            not isinstance(score, int)
            or isinstance(score, bool)
            or not 1 <= score <= 10
        ):
            raise ValueError("Оценка должна быть целым числом от 1 до 10.")

        if not isinstance(reason, str) or not reason.strip():
            reason = "Судья вернул оценку без текстового обоснования."

        return {
            "score": score,
            "reason": reason.strip()
        }

    except (json.JSONDecodeError, ValueError, TypeError):
        return {
            "score": 0,
            "reason": f"Не удалось обработать оценку Судьи: {result}"
        }
