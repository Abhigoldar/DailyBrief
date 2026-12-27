import feedparser

NEWS_FEED = (
    "https://news.google.com/rss"
    "?hl=en-IN&gl=IN&ceid=IN:en"
)


def get_news(limit=8):
    feed = feedparser.parse(NEWS_FEED)

    if feed.bozo and not feed.entries:
        raise RuntimeError("Could not load the news feed.")

    articles = []
    seen = set()

    for entry in feed.entries:
        title = entry.get("title", "").strip()

        if not title or title in seen:
            continue

        seen.add(title)

        articles.append({
            "title": title,
            "link": entry.get("link", ""),
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
        })

        if len(articles) >= limit:
            break

    return articles
