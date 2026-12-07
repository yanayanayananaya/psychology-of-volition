
"""Комплексная проверка четырёх агентов проекта «Психология воли»."""

from agents import (
    DEFAULT_MODEL,
    run_answerer,
    run_critic,
    run_corrector,
    run_judge,
)

QUESTION = "Что такое воля в психологии?"
CONTEXT = """
Воля — способность человека к сознательной регуляции поведения
и деятельности. Волевое действие связано с осознанной целью,
принятием решения и приложением волевого усилия.
"""

def main():
    print("=" * 60)
    print("ТЕСТ МУЛЬТИАГЕНТНОЙ СИСТЕМЫ")
    print("Модель:", DEFAULT_MODEL)
    print("=" * 60)

    # 1. Ответчик
    print("\n1. АГЕНТ-ОТВЕТЧИК")
    try:
        answer = run_answerer(QUESTION, CONTEXT)
        print(answer)

        if not answer or answer.startswith("Ответчик не смог"):
            print("[ОШИБКА] Ответчик не справился.")
            return

        print("[OK] Ответчик завершил работу.")

    except Exception as error:
        print("[ОШИБКА] Ответчик:", error)
        return

    # 2. Критик
    print("\n2. АГЕНТ-КРИТИК")
    try:
        critique = run_critic(QUESTION, answer, CONTEXT)
        print(critique)

        if not critique or critique.startswith("Ошибка:"):
            print("[ОШИБКА] Критик не справился.")
            return

        print("[OK] Критик завершил проверку.")

    except Exception as error:
        print("[ОШИБКА] Критик:", error)
        return

    # 3. Корректор
    print("\n3. АГЕНТ-КОРРЕКТОР")
    try:
        corrected = run_corrector(
            QUESTION,
            answer,
            critique
        )
        print(corrected)

        if not corrected:
            print("[ОШИБКА] Корректор вернул пустой ответ.")
            return

        print("[OK] Корректор завершил работу.")

    except Exception as error:
        print("[ОШИБКА] Корректор:", error)
        return

    # 4. Судья
    print("\n4. АГЕНТ-СУДЬЯ")
    try:
        evaluation = run_judge(
            QUESTION,
            corrected,
            answer,
            critique
        )
        print("Оценка:", evaluation["score"], "/ 10")
        print("Обоснование:", evaluation["reason"])

        if evaluation["score"] == 0:
            print("[ОШИБКА] Судья не смог оценить ответ.")
            return

        print("[OK] Судья завершил оценку.")

    except Exception as error:
        print("[ОШИБКА] Судья:", error)
        return

    print("\n" + "=" * 60)
    print("ВСЕ ЧЕТЫРЕ АГЕНТА ЗАВЕРШИЛИ РАБОТУ!")
    print("=" * 60)


if __name__ == "__main__":
    main()
