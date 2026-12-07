# Fashion Trends Digest Agent

A Python agent that reads five fashion RSS feeds and creates a daily digest with five items, publisher links, and practical brand social-post ideas.

## Sources
1. Vogue — https://www.vogue.com/feed/rss
2. The Guardian Fashion — https://www.theguardian.com/fashion/rss
3. WWD Fashion — https://wwd.com/fashion-news/feed/
4. ELLE Fashion — https://www.elle.com/rss/fashion.xml/
5. Fashionista — https://fashionista.com/.rss/excerpt/

## Setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and paste a valid Gemini API key after `GEMINI_API_KEY=`. Never upload `.env` or share the key.

## Run

```powershell
python main.py
```

The Markdown digest is saved in `output/`.

## How it works
- `feeds.py` retrieves articles from five RSS feeds, removes duplicate links, and sorts the results by publication date.
- `digest.py` selects five recent articles and prepares a digest.
- If Gemini credentials and access are available, Gemini is asked to produce the five-item digest.
- If Gemini authentication fails or no key is configured, the agent still completes an RSS-based digest and clearly labels the fallback. This prevents an API-key issue from stopping the entire task.

## Security
`.env` is excluded through `.gitignore`. Do not commit API keys.
