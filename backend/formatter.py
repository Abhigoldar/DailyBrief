import os
from supabase import create_client

db = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])

result = (
    db.table("daily_reports")
    .select("report_content")
    .order("report_date", desc=True)
    .limit(1)
    .execute()
)

if not result.data:
    raise SystemExit("No reports found.")

print(result.data[0]["report_content"].get("print_text", "No print text yet."))
