# Модуль: experiments/local_prompts.py
# Авторський внесок (авторське право): код, запуск без інтернету,
# перевірка відповідей – Еверетт М.М.
# Внесок ШІ: рев’ю коду – Claude Opus 5.6.
# Виклик ollama.chat – за прикладом із документації Ollama (ліцензія MIT).

import json
from pathlib import Path

import ollama

CHAT_MODEL = "qwen3:8b"
RESULTS_FILE = Path("experiments/local_prompts.md")

index_code = Path("src/build_index.py").read_text(encoding="utf-8")
ask_code = Path("src/ask.py").read_text(encoding="utf-8")
pages = json.loads(Path("data/raw/pages.json").read_text(encoding="utf-8"))
page_end = pages[-1]["text"].strip()[-600:]

PROMPTS = [
    (
        "Чи може функція split_page створити фрагмент, довший за MAX_CHARS? "
        "Відповідай українською, не більше трьох речень.",
        index_code,
    ),
    (
        "Опиши українською, що приймає і що повертає функція search. "
        "Не більше трьох речень.",
        ask_code,
    ),
    (
        "Це кінець тексту, завантаженого з вебсторінки. Випиши рядки, які є "
        "службовими й не належать до змісту сторінки. Відповідай українською.",
        page_end,
    ),
]


def main():
    report = f"# Локальні запити до {CHAT_MODEL}\n"
    for number, (prompt, material) in enumerate(PROMPTS, 1):
        response = ollama.chat(
            model=CHAT_MODEL,
            messages=[{"role": "user", "content": f"{prompt}\n\n{material}"}],
            think=False,
            options={"temperature": 0},
        )
        answer = response["message"]["content"]
        print(f"{number}. {prompt}\n{answer}\n")
        report += f"\n## Запит {number}\n\n{prompt}\n\n**Відповідь:**\n\n{answer}\n"

    RESULTS_FILE.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
