import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

MODEL = "gemini-3.8-flash"
STORE_NAME = "support-docs"

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""


def find_store():
    for store in client.file_search_stores.list():
        if store.display_name == STORE_NAME:
            return store
    sys.exit("Store not found, run uploader.py first")


def main():
    question = " ".join(sys.argv[1:]) or "How do I add a YouTube video?"
    store = find_store()

    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[store.name]))],
        ),
    )
    print(f"Q: {question}\n")
    print(response.text)


if __name__ == "__main__":
    main()