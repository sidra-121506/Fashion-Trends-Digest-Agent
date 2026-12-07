import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

FEEDS = {
    "Vogue": "https://www.vogue.com/feed/rss",
    "The Guardian Fashion": "https://www.theguardian.com/fashion/rss",
    "WWD Fashion": "https://wwd.com/fashion-news/feed/",
    "ELLE Fashion": "https://www.elle.com/rss/fashion.xml/",
    "Fashionista": "https://fashionista.com/.rss/excerpt/",
}

def _published(entry):
    for key in ("published", "updated"):
        value = entry.get(key)
        if value:
            try:
                return parsedate_to_datetime(value).astimezone(timezone.utc)
            except Exception:
                pass
    return datetime.now(timezone.utc)

def collect_articles(per_feed=8):
    articles = []
    for source, url in FEEDS.items():
        try:
            parsed = feedparser.parse(url)
            for item in parsed.entries[:per_feed]:
                title = (item.get("title") or "").strip()
                link = (item.get("link") or "").strip()
                summary = (item.get("summary") or item.get("description") or "").strip()
                if title and link:
                    articles.append({
                        "source": source,
                        "title": title,
                        "link": link,
                        "summary": summary[:1200],
                        "published": _published(item),
                    })
            print(f"[OK] {source}: {len(parsed.entries)} feed entries")
        except Exception as exc:
            print(f"[WARN] {source}: {exc}")
    # newest first, remove duplicate URLs
    unique = {}
    for article in articles:
        unique.setdefault(article["link"], article)
    return sorted(unique.values(), key=lambda x: x["published"], reverse=True)
