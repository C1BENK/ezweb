"""Higher-level content extraction (articles, tables, forms, videos).

This module is the extension point for ezweb's roadmap features
(`.articles()`, `.tables()`, `.forms()`, `.videos()`, etc.). v0.1.0
ships basic, working implementations; later versions can expand this
file without touching the public Website/Web API.
"""

from __future__ import annotations

from typing import Any, Dict, List

from bs4 import BeautifulSoup

from .utils import clean_text


def extract_articles(soup: BeautifulSoup) -> List[Dict[str, str]]:
    """Extract article-like content blocks from the page.

    Looks for semantic <article> tags first; falls back to grouping
    all paragraph text into a single article if none are found.

    Args:
        soup: Parsed (ideally cleaned) BeautifulSoup document.

    Returns:
        A list of dicts, each with 'title' and 'text' keys.
    """
    articles: List[Dict[str, str]] = []

    tags = soup.find_all("article")
    if tags:
        for tag in tags:
            heading = tag.find(["h1", "h2", "h3"])
            title = heading.get_text(strip=True) if heading else ""
            text = clean_text(tag.get_text(separator="\n"))
            if text:
                articles.append({"title": title, "text": text})
        return articles

    paragraphs = [
        clean_text(p.get_text()) for p in soup.find_all("p") if p.get_text(strip=True)
    ]
    if paragraphs:
        articles.append({"title": "", "text": "\n\n".join(paragraphs)})

    return articles


def extract_tables(soup: BeautifulSoup) -> List[List[List[str]]]:
    """Extract HTML tables as nested lists of rows/cells.

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        A list of tables, each a list of rows, each a list of cell strings.
    """
    tables: List[List[List[str]]] = []
    for table in soup.find_all("table"):
        rows = []
        for row in table.find_all("tr"):
            cells = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
            if cells:
                rows.append(cells)
        if rows:
            tables.append(rows)
    return tables


def extract_forms(soup: BeautifulSoup) -> List[Dict[str, Any]]:
    """Extract basic form structures (action, method, fields).

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        A list of dicts describing each form found on the page.
    """
    forms: List[Dict[str, Any]] = []
    for form in soup.find_all("form"):
        fields = [
            {"name": field.get("name", ""), "type": field.get("type", "text")}
            for field in form.find_all(["input", "textarea", "select"])
        ]
        forms.append(
            {
                "action": form.get("action", ""),
                "method": form.get("method", "get").lower(),
                "fields": fields,
            }
        )
    return forms


def extract_videos(soup: BeautifulSoup) -> List[str]:
    """Extract video source URLs (<video> tags and common iframe embeds).

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        A list of video URLs.
    """
    videos: List[str] = []
    for tag in soup.find_all("video"):
        src = tag.get("src")
        if src:
            videos.append(src)
        for source in tag.find_all("source"):
            if source.get("src"):
                videos.append(source["src"])

    for iframe in soup.find_all("iframe"):
        src = iframe.get("src", "")
        if any(host in src for host in ("youtube.com", "youtu.be", "vimeo.com")):
            videos.append(src)

    return videos
