import os
import json
from google import genai

MODEL = "gemini-3.5-flash-lite"


def summarize_articles(articles):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY.")

    if not articles:
        return []

    client = genai.Client(api_key=api_key)

    article_text = "\n\n".join(
        f"Article {i + 1}:\n"
        f"Headline: {article.get('title', '')}\n"
        f"Source: {article.get('summary', '')}"
        for i, article in enumerate(articles)
    )

    prompt = f"""
You are the editor of DailyBrief.

Write a factual summary of each news article in 1-2
short sentences.

Use only the supplied information.
Do not invent facts.
If only a headline is available, make that limitation clear.

Return a JSON array containing exactly {len(articles)}
summary strings, in the same order.

{article_text}
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )

    summaries = json.loads(response.text)

    if not isinstance(summaries, list) or len(summaries) != len(articles):
        raise RuntimeError("Gemini returned an unexpected summary format.")

    return summaries
