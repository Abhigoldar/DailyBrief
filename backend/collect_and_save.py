import os
import textwrap
from datetime import datetime
from zoneinfo import ZoneInfo

from supabase import create_client
from news import get_news
from weather import get_weather
from slack import get_slack
from emails import get_unread
from ai_summarizer import summarize_articles

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

articles = get_news(per_feed=4)
if not articles:
    raise SystemExit("No news articles found.")

for article, summary in zip(articles, summarize_articles(articles)):
    article["ai_summary"] = summary

sections = [
    {"name": name, "items": [a for a in articles if a["category"] == name]}
    for name in ("India", "World")
]

today = datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()

lines = ["DAILYBRIEF", today, ""] + get_weather()
for section in sections:
    lines += ["", section["name"].upper()]
    for item in section["items"]:
        for text in (item["title"], item["ai_summary"]):
            lines += textwrap.wrap(text, width=30)
        lines.append("")

lines += ["EMAIL"]
for text in get_unread():
    lines += textwrap.wrap(text, width=30)

lines += ["", "SLACK"]
for text in get_slack():
    lines += textwrap.wrap(text, width=30)

report = {
    "title": "DailyBrief",
    "sections": sections,
    "print_text": "\n".join(lines),
}

db.table("daily_reports").upsert(
    {"report_date": today, "report_content": report},
    on_conflict="report_date",
).execute()

print("Report saved.")
