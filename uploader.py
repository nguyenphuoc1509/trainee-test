import math
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

ARTICLES_DIR = Path("articles")
STORE_NAME = "support-docs"
CHUNK_TOKENS = 500
OVERLAP_TOKENS = 50


def get_or_create_store():
    for store in client.file_search_stores.list():
        if store.display_name == STORE_NAME:
            return store
    return client.file_search_stores.create(config={"display_name": STORE_NAME})


def upload_file(store, path, metadata=None):
    op = client.file_search_stores.upload_to_file_search_store(
        file=str(path),
        file_search_store_name=store.name,
        config={
            "display_name": path.name,
            "mime_type": "text/markdown",
            "custom_metadata": metadata or [],
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": CHUNK_TOKENS,
                    "max_overlap_tokens": OVERLAP_TOKENS,
                }
            },
        },
    )
    while not op.done:
        time.sleep(2)
        op = client.operations.get(op)


def estimate_chunks(text):
    tokens = len(text) / 4
    step = CHUNK_TOKENS - OVERLAP_TOKENS
    return max(1, math.ceil((tokens - OVERLAP_TOKENS) / step))


def main():
    store = get_or_create_store()
    files = sorted(ARTICLES_DIR.glob("*.md"))

    chunks = 0
    for path in files:
        upload_file(store, path)
        chunks += estimate_chunks(path.read_text(encoding="utf-8"))
        print(f"uploaded {path.name}")

    print(f"Uploaded {len(files)} files (~{chunks} chunks) to {store.name}")


if __name__ == "__main__":
    main()