import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from .feeds import collect_articles

load_dotenv()

KEYWORDS = {
    "outerwear": ["coat", "jacket", "outerwear", "trench", "puffer"],
    "colour": ["colour", "color", "red", "brown", "pink", "green", "palette"],
    "footwear": ["shoe", "sneaker", "boot", "heel", "footwear"],
    "accessories": ["bag", "handbag", "jewelry", "jewellery", "scarf", "accessory"],
    "denim": ["denim", "jeans"],
    "occasionwear": ["dress", "party", "evening", "red carpet", "gown"],
    "sustainability": ["sustainable", "resale", "vintage", "recycled", "circular"],
}

def detect_topic(text):
    text = text.lower()
    for topic, words in KEYWORDS.items():
        if any(word in text for word in words):
            return topic
    return "style"

def fallback_summary(article):
    summary = " ".join(article["summary"].split())
    if summary:
        # Keep the publisher's description distinct from an AI-generated claim.
        return summary[:260].rstrip() + ("…" if len(summary) > 260 else "")
    return f"Fashion coverage: {article['title']}."

def post_idea(topic, title):
    ideas = {
        "outerwear": "Create a 3-look outerwear styling carousel showing how to layer this season.",
        "colour": "Publish a colour-story carousel with three easy outfit combinations.",
        "footwear": "Share a footwear edit pairing the trend with everyday and occasion looks.",
        "accessories": "Create a 'one accessory, three outfits' styling reel.",
        "denim": "Post a denim-fit guide with outfit pairings for different occasions.",
        "occasionwear": "Share an occasionwear inspiration board with styling details.",
        "sustainability": "Create a care, repair or re-wear post encouraging longer garment life.",
        "style": "Turn the story into a short trend-watch post with practical styling tips.",
    }
    return ideas[topic]

def gemini_enrich(articles):
    """Optional Gemini enhancement. Returns None if no valid key or API call fails."""
    key = os.getenv("GEMINI_API_KEY")
    if not key or key.strip().startswith("YOUR_"):
        return None
    try:
        from google import genai
        client = genai.Client(api_key=key.strip())
        compact = [
            {"source": a["source"], "title": a["title"], "summary": a["summary"][:500], "url": a["link"]}
            for a in articles[:15]
        ]
        prompt = (
            "You are a fashion trend analyst for a general fashion brand. "
            "Select the five most useful distinct fashion developments from these RSS articles. "
            "Return exactly five numbered items. For each include: concise factual summary, "
            "source URL copied exactly, and one original practical social post idea. "
            "Do not invent facts or URLs. If evidence is thin, say so.\n\n"
            f"ARTICLES:\n{compact}"
        )
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
        )
        return response.text
    except Exception as exc:
        print(f"[WARN] Gemini unavailable; using RSS-based digest. Reason: {exc}")
        return None

def run_digest():
    articles = collect_articles()
    if not articles:
        raise SystemExit("No RSS articles could be collected. Check your internet connection and feed access.")
    selected = articles[:5]
    ai_text = gemini_enrich(articles)
    today = datetime.now().strftime("%Y-%m-%d")
    out_dir = Path("output")
    out_dir.mkdir(exist_ok=True)
    output = out_dir / f"fashion_digest_{today}.md"

    lines = [f"# Daily Fashion Trends Digest — {today}", ""]
    if ai_text:
        lines += ["## AI-generated digest", "", ai_text.strip(), ""]
        lines += ["## Source articles", ""]
        for a in selected:
            lines.append(f"- [{a['source']}: {a['title']}]({a['link']})")
    else:
        lines += [
            "> Gemini is not currently available, so this run uses publisher RSS headlines/descriptions and transparent rule-based post ideas.",
            ""
        ]
        for i, article in enumerate(selected, 1):
            topic = detect_topic(article["title"] + " " + article["summary"])
            lines += [
                f"## {i}. {article['title']}",
                f"- **Source:** {article['source']}",
                f"- **What the source reports:** {fallback_summary(article)}",
                f"- **Brand post idea:** {post_idea(topic, article['title'])}",
                f"- **Original link:** {article['link']}",
                ""
            ]
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nDigest saved to: {output}")
    print(f"Articles collected: {len(articles)}")
    print("Digest items: 5")
