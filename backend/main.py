import os
from datetime import date
from supabase import create_client

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SECRET_KEY")

if not url or not key:
    raise SystemExit("Missing Supabase credentials.")

db = create_client(url, key)

test_report = {
    "report_date": date.today().isoformat(),
    "report_content": {
        "title": "DailyBrief Connection Test",
        "summary": "Supabase report storage is working!",
        "sections": [
            {
                "name": "System",
                "items": ["Database connection successful"]
            }
        ]
    }
}

try:
    db.table("daily_reports").upsert(
        test_report,
        on_conflict="report_date"
    ).execute()

    result = (
        db.table("daily_reports")
        .select("*")
        .eq("report_date", test_report["report_date"])
        .execute()
    )

    print("Report saved successfully!")
    print("Report retrieved:", result.data)

except Exception as error:
    print("Test failed:", type(error).__name__, str(error))
