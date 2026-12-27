from datetime import date
import os

from supabase import create_client
from news import get_news

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

print("Collecting news...")
articles = get_news(limit=8)

if not articles:
    raise SystemExit("No news articles found.")

report = {
    "title": "DailyBrief",
    "sections": [
        {
            "name": "India and World News",
            "items": articles
        }
    ]
}

db.table("daily_reports").upsert(
    {
        "report_date": date.today().isoformat(),
        "report_content": report
    },
    on_conflict="report_date"
).execute()

print(f"Successfully saved {len(articles)} articles!")
print("DailyBrief report stored in Supabase.")
