"""Small, bounded web-research adapter using the DDGS metasearch client."""
from __future__ import annotations
from ddgs import DDGS

def search_web(query: str, max_results: int = 5) -> list[dict]:
    query = str(query or "").strip()
    if not query:
        raise ValueError("Escribe un tema para investigar.")
    if len(query) > 500:
        raise ValueError("La consulta supera los 500 caracteres.")
    count = max(1, min(int(max_results), 8))
    raw = DDGS().text(query, max_results=count)
    results, seen = [], set()
    for item in raw or []:
        url = str(item.get("href") or item.get("url") or "").strip()
        if not url.startswith(("https://", "http://")) or url in seen:
            continue
        seen.add(url)
        results.append({"title": str(item.get("title") or "")[:300], "url": url[:2000], "snippet": str(item.get("body") or item.get("snippet") or "")[:1200]})
    return results[:count]
