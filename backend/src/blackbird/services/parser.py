"""HTML extraction utilities for BlackBird. Personal, educational, and legitimate research use only."""

import urllib.parse
from typing import Any

from bs4 import BeautifulSoup
from markdownify import markdownify as to_markdown


def parse_html(url: str, html: str, fallback_title: str = "") -> dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")

    for bad in soup(["script", "style", "noscript"]):
        bad.extract()

    title = fallback_title or (soup.title.string.strip() if soup.title and soup.title.string else None)

    metadata: dict[str, Any] = {}
    for meta in soup.find_all("meta"):
        key = meta.get("name") or meta.get("property")
        value = meta.get("content")
        if key and value:
            metadata[key] = value

    images = []
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        images.append({"url": urllib.parse.urljoin(url, src), "alt_text": img.get("alt")})

    tables: list[dict[str, Any]] = []
    for table in soup.find_all("table"):
        rows: list[list[str]] = []
        for tr in table.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
            if cells:
                rows.append(cells)
        if rows:
            tables.append({"rows": rows})

    links = []
    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        if href:
            links.append(urllib.parse.urljoin(url, href))

    comments = []
    for node in soup.select('[class*="comment"], [id*="comment"]'):
        text = node.get_text(" ", strip=True)
        if text and len(text) > 20:
            comments.append(text)

    text = soup.get_text(" ", strip=True)
    markdown = to_markdown(html, heading_style="ATX")

    return {
        "title": title,
        "text": text,
        "markdown": markdown,
        "metadata": metadata,
        "images": images,
        "tables": tables,
        "comments": list(dict.fromkeys(comments)),
        "links": list(dict.fromkeys(links)),
    }
