# Модуль: src/build_index.py
# Авторський внесок (авторське право): чернетка коду, запуск,
# виявлення збою під час індексації – Еверетт М.М.
# Внесок ШІ: оптимізація та пошук помилок – Claude Opus 5.6.
# Виклик ollama.embed – за прикладом із документації Ollama (ліцензія MIT).

import json
from pathlib import Path

import ollama

EMBED_MODEL = "bge-m3"
MAX_CHARS = 500
BATCH_SIZE = 16
PAGES_FILE = Path("data/raw/pages.json")
INDEX_FILE = Path("data/raw/index.json")


def split_page(page):
    sections = []
    heading = ""
    body = ""
    for line in page["text"].splitlines():
        is_heading = line.startswith("#")
        if is_heading or len(body) + len(line) > MAX_CHARS:
            sections.append((heading, body))
            body = ""
        if is_heading:
            heading = line.strip("# ")
        else:
            body += line + "\n"
    sections.append((heading, body))

    return [
        {"url": page["url"], "text": f"{page['title']}\n{heading}\n{body.strip()}"}
        for heading, body in sections
        if body.strip()
    ]


def main():
    pages = json.loads(PAGES_FILE.read_text(encoding="utf-8"))
    chunks = []
    for page in pages:
        chunks.extend(split_page(page))

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start : start + BATCH_SIZE]
        texts = [chunk["text"] for chunk in batch]
        response = ollama.embed(model=EMBED_MODEL, input=texts)
        for chunk, vector in zip(batch, response["embeddings"]):
            chunk["vector"] = list(vector)

    INDEX_FILE.write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
    print(f"Сторінок: {len(pages)}, фрагментів: {len(chunks)}")


if __name__ == "__main__":
    main()
