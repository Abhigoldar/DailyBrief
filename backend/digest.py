import re
from collections import defaultdict

CATEGORY_KEYWORDS = {
    "India": [
        "india", "indian", "delhi", "kolkata", "odisha",
        "modi", "government", "parliament", "election",
        "supreme court", "state"
    ],
    "World": [
        "us ", "usa", "china", "russia", "uk ", "pakistan",
        "bangladesh", "iran", "israel", "united nations",
        "international", "president"
    ],
    "Business": [
        "business", "economy", "market", "stock", "bank",
        "company", "trade", "inflation", "investment",
        "finance", "rupee"
    ],
    "Technology": [
        "technology", "tech", "ai ", "artificial intelligence",
        "software", " smartphone", "robot", "internet",
        "cyber", "google", "microsoft", "apple"
    ],
    "Sports": [
        "cricket", "football", "hockey", "tennis", "olympic",
        "sports", "match", "tournament", "player"
    ],
    "Science & Environment": [
        "science", "space", "nasa", "climate", "weather",
        "environment", "research", "solar", "earthquake",
        "wildlife"
    ]
}


def normalize(title):
    title = title.lower()
    title = re.sub(r"[^a-z0-9]+", " ", title)
    return " ".join(title.split())


def categorize(article):
    title = article.get("title", "").lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(word in title for word in keywords):
            return category

    return "General"


def group_articles(articles):
    groups = defaultdict(list)
    seen = set()

    for article in articles:
        title = article.get("title", "").strip()

        if not title:
            continue

        key = normalize(title)

        if key in seen:
            continue

        seen.add(key)

        item = dict(article)
        item["category"] = categorize(item)

        groups[item["category"]].append(item)

    order = [
        "India",
        "World",
        "Business",
        "Technology",
        "Sports",
        "Science & Environment",
        "General"
    ]

    return [
        {
            "name": category,
            "items": groups[category]
        }
        for category in order
        if groups[category]
    ]
