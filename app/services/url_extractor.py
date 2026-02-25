"""Extract article text from a URL using newspaper3k with fallback."""

import httpx
from lxml import html
from newspaper import Article


def _fallback_extract(url: str) -> str:
    """Fetch page with httpx and extract visible text using lxml (for non-article pages)."""
    with httpx.Client(follow_redirects=True, timeout=15) as client:
        response = client.get(url)
        response.raise_for_status()
    tree = html.fromstring(response.content)
    for node in tree.xpath("//script | //style | //noscript | //nav | //header | //footer"):
        parent = node.getparent()
        if parent is not None:
            parent.remove(node)
    texts = tree.xpath("//body//text()") if tree.xpath("//body") else tree.xpath("//text()")
    combined = " ".join(t.strip() for t in texts if t and t.strip())
    return combined.strip()


def extract_article_text(url: str) -> str:
    """
    Fetch URL and extract main article text.
    Uses newspaper3k first; if no article text is found, falls back to raw body text.
    Raises ValueError if no text could be extracted.
    """
    try:
        article = Article(url)
        article.download()
        article.parse()
        text = (article.text or "").strip()
        if text:
            return text
    except Exception:
        pass
    try:
        text = _fallback_extract(url)
        if text and len(text) > 100:
            return text
    except Exception:
        pass
    raise ValueError(
        "No article text could be extracted from the URL. "
        "Try a direct article page; catalog or JavaScript-heavy pages may not work."
    )
