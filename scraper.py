import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

API_URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"
LIMIT = 40
OUT_DIR = Path("articles")


def fetch_articles():
    articles = []
    url = f"{API_URL}?per_page=100"
    while url and len(articles) < LIMIT:
        data = requests.get(url, timeout=30).json()
        articles += data["articles"]
        url = data.get("next_page")
    return articles[:LIMIT]


def to_markdown(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()
    md = markdownify(str(soup), heading_style="ATX")
    return re.sub(r"\n{3,}", "\n\n", md).strip()


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def main():
    OUT_DIR.mkdir(exist_ok=True)
    articles = fetch_articles()
    for a in articles:
        body = to_markdown(a["body"] or "")
        path = OUT_DIR / f"{a['id']}-{slugify(a['title'])}.md"
        path.write_text(f"# {a['title']}\n\nArticle URL: {a['html_url']}\n\n{body}\n", encoding="utf-8")
    print(f"Saved {len(articles)} articles to {OUT_DIR}/")


if __name__ == "__main__":
    main()