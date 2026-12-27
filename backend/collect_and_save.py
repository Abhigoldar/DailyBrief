from datetime import date
import os

from supabase import create_client
from news import get_news
from digest import group_articles

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

print("Collecting news...")
articles = get_news(limit=8)

if not articles:
    raise SystemExit("No news articles found.")

sections = group_articles(articles)

report = {
    "title": "DailyBrief",
    "summary": "Your daily news digest.",
    "sections": sections
}

db.table("daily_reports").upsert(
    {
        "report_date": date.today().isoformat(),
        "report_content": report
    },
    on_conflict="report_date"
).execute()

total = sum(len(s["items"]) for s in sections)

print(f"Successfully processed {total} articles.")

for section in sections:
    print(f"\n{section['name']}:")
    for item in section["items"]:
        print("-", item["title"])

print("\nDailyBrief report saved to Supabase.")
