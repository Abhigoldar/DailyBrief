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
        })

        if len(articles) >= limit:
            break

    return articles


if __name__ == "__main__":
    news = get_news()

    print(f"\nDailyBrief: Found {len(news)} news articles\n")

    for number, article in enumerate(news, 1):
        print(f"{number}. {article['title']}")
        print(f"   Published: {article['published']}")
        print(f"   Link: {article['link']}\n")
