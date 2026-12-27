from datetime import date
import os

from supabase import create_client
from news import get_news
from digest import group_articles
from ai_summarizer import summarize_articles

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

print("Collecting news...")
articles = get_news(limit=8)

if not articles:
    raise SystemExit("No news articles found.")

print("Generating AI summaries with Gemini...")

summaries = summarize_articles(articles)

for article, summary in zip(articles, summaries):
    article["ai_summary"] = summary

sections = group_articles(articles)

report = {
    "title": "DailyBrief",
    "summary": "Your daily AI-powered news digest.",
    "sections": sections
}

db.table("daily_reports").upsert(
    {
        "report_date": date.today().isoformat(),
        "report_content": report
    },
    on_conflict="report_date"
).execute()

total = sum(len(section["items"]) for section in sections)

print(f"Successfully processed {total} articles.")

for section in sections:
    print(f"\n{section['name']}:")

    for item in section["items"]:
        print("-", item["title"])
        print("  AI Summary:", item.get("ai_summary", ""))

print("\nDailyBrief AI report saved to Supabase.")
