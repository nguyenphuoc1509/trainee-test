import argparse
import logging
import re
from pathlib import Path

import requests

API_URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def fetch_articles(limit=33):
    articles = []
    url = f"{API_URL}?per_page=100&sort_by=updated_at&sort_order=desc"

    while url:
        res = requests.get(url, timeout=30)
        res.raise_for_status()
        data = res.json()

        articles += [a for a in data["articles"] if not a.get("draft")]
        log.info("fetched %d articles", len(articles))

        if limit and len(articles) >= limit:
            return articles[:limit]
        url = data.get("next_page")

    return articles


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def save_article(article, out_dir):
    body = article.get("body") or ""
    content = f"# {article['title']}\n\nArticle URL: {article['html_url']}\n\n{body}\n"

    path = out_dir / f"{article['id']}-{slugify(article['title'])}.md"
    path.write_text(content, encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="articles")
    parser.add_argument("--limit", type=int, default=33)
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    articles = fetch_articles(args.limit)
    for article in articles:
        save_article(article, out_dir)

    log.info("saved %d files to %s", len(articles), out_dir)


if __name__ == "__main__":
    main()