import os
import textwrap
from supabase import create_client

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

result = (
    db.table("daily_reports")
    .select("*")
    .order("report_date", desc=True)
    .limit(1)
    .execute()
)

if not result.data:
    raise SystemExit("No reports found.")

report = result.data[0]
content = report["report_content"]

lines = [
    "       DAILYBRIEF",
    "------------------------------",
    f"Date: {report['report_date']}",
    "------------------------------",
]

for section in content.get("sections", []):
    lines.append("")
    lines.append(section.get("name", "NEWS").upper())
    lines.append("------------------------------")

    for number, item in enumerate(section.get("items", []), 1):
        title = item.get("title", "Untitled")
        wrapped = textwrap.wrap(title, width=30)

        lines.append(f"{number}.")
        lines.extend(wrapped or ["Untitled"])
        lines.append("")

lines.extend([
    "------------------------------",
    "      END OF REPORT",
    "   Powered by DailyBrief",
])

preview = "\n".join(lines)

with open("dailybrief_preview.txt", "w", encoding="utf-8") as file:
    file.write(preview)

print(preview)
print("\nPreview saved to dailybrief_preview.txt")
