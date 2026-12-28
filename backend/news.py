import html
import re
import urllib.request

import feedparser

FEEDS = {
    "India": "https://www.thehindu.com/news/national/feeder/default.rss",
    "World": "https://feeds.bbci.co.uk/news/world/rss.xml",
}


def clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    return " ".join(text.split())


def get_news(per_feed=4):
    articles = []
    seen = set()

    for category, url in FEEDS.items():
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=20) as response:
                feed = feedparser.parse(response.read())
        except OSError as error:
            print(f"Could not load {category} feed: {error}")
            continue

        count = 0
        for entry in feed.entries:
            title = clean(entry.get("title", ""))
            if not title or title.lower() in seen:
                continue

            seen.add(title.lower())
            articles.append({
                "category": category,
                "title": title,
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": clean(entry.get("summary", "")),
            })

            count += 1
            if count >= per_feed:
                break

    return articles
