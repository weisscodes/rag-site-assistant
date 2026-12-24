# Модуль: src/fetch_pages.py
# Авторський внесок (авторське право): код модуля, запуск,
# виявлення недоступної сторінки – Еверетт М.М.
# Внесок ШІ: рев’ю коду – Claude Opus 5.6.

import json
from datetime import date
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

BASE_URL = "https://handbook.gitlab.com/handbook/"
PAGES = [
    "company/operating-principles/",
    "communication/",
    "company/culture/all-remote/non-linear-workday/",
    "company/culture/all-remote/meetings/",
    "leadership/1-1/",
    "finance/expenses/",
]
PAGES_FILE = Path("data/raw/pages.json")


def clean_page(html):
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one(".td-content")
    for tag in content.select("script, style, nav, img"):
        tag.decompose()
    title = content.h1.get_text(strip=True)
    text = markdownify(str(content), heading_style="ATX", strip=["a"])
    text = text.rsplit("Last modified", 1)[0].strip()
    return title, text


def main():
    pages = []
    for path in PAGES:
        url = BASE_URL + path
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        title, text = clean_page(response.text)
        pages.append(
            {
                "url": url,
                "title": title,
                "downloaded": date.today().isoformat(),
                "text": text,
            }
        )
        print(f"{title}: {len(text.split())} слів")

    PAGES_FILE.parent.mkdir(parents=True, exist_ok=True)
    PAGES_FILE.write_text(
        json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
