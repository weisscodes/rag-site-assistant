# Модуль: src/ask.py
# Згенерований код (право sui generis, ст. 33 Закону України
# «Про авторське право і суміжні права»): чернетка модуля – Claude Opus 5.6.
# Авторський внесок: редагування коду, запуск, перевірка відповідей – Еверетт М.М.
# Виклики ollama.embed і ollama.chat – за прикладами з документації Ollama (ліцензія MIT).

import json
import sys
from pathlib import Path

import numpy as np
import ollama

EMBED_MODEL = "bge-m3"
CHAT_MODEL = "qwen3:8b"
TOP_K = 10
INDEX_FILE = Path("data/raw/index.json")
SYSTEM_PROMPT = (
    "Відповідай українською, коротко й лише за наданими фрагментами сайту. "
    "Якщо відповіді у фрагментах немає, напиши: На сайті немає відповіді."
)


def translate(question):
    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": f"Translate into English. Reply with the translation only.\n\n{question}",
            }
        ],
        think=False,
        options={"temperature": 0},
    )
    return response["message"]["content"]


def search(question, chunks, top_k=TOP_K):
    vectors = np.array([chunk["vector"] for chunk in chunks])
    response = ollama.embed(model=EMBED_MODEL, input=question)
    question_vector = np.array(response["embeddings"][0])
    scores = vectors @ question_vector
    best = np.argsort(scores)[::-1][:top_k]
    return [chunks[i] for i in best]


def generate_answer(question, fragments):
    context = "\n\n".join(fragment["text"] for fragment in fragments)
    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Фрагменти:\n{context}\n\nЗапитання: {question}"},
        ],
        think=False,
        options={"temperature": 0},
    )
    return response["message"]["content"]


def main():
    question = sys.argv[1]
    chunks = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    fragments = search(translate(question), chunks)
    print(generate_answer(question, fragments))
    print("\nДжерела:")
    for url in dict.fromkeys(fragment["url"] for fragment in fragments):
        print(url)


if __name__ == "__main__":
    main()
