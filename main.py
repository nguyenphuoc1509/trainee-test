import hashlib

from scraper import OUT_DIR, fetch_articles, slugify, to_markdown
from uploader import client, get_or_create_store, upload_file


def main():
    store = get_or_create_store()

    existing = {}
    for doc in client.file_search_stores.documents.list(parent=store.name):
        existing.setdefault(doc.display_name.split("-")[0], []).append(doc)

    OUT_DIR.mkdir(exist_ok=True)
    added = updated = skipped = 0

    for a in fetch_articles():
        content = f"# {a['title']}\n\nArticle URL: {a['html_url']}\n\n{to_markdown(a['body'] or '')}\n"
        content_hash = hashlib.sha256(content.encode()).hexdigest()

        old_docs = existing.get(str(a["id"]), [])
        old_hashes = [m.string_value for d in old_docs for m in d.custom_metadata or [] if m.key == "hash"]

        if old_hashes == [content_hash]:
            skipped += 1
            continue

        if old_docs:
            for doc in old_docs:
                client.file_search_stores.documents.delete(name=doc.name, config={"force": True})
            updated += 1
        else:
            added += 1

        path = OUT_DIR / f"{a['id']}-{slugify(a['title'])}.md"
        path.write_text(content, encoding="utf-8")
        upload_file(store, path, metadata=[{"key": "hash", "string_value": content_hash}])

    print(f"Done: added={added} updated={updated} skipped={skipped}")


if __name__ == "__main__":
    main()