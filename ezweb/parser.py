"""HTML parsing and basic data extraction for ezweb."""

from __future__ import annotations

from typing import Dict, List, Optional

from bs4 import BeautifulSoup

from .exceptions import ParseException
from .utils import clean_text, make_absolute


def parse_html(html: str) -> BeautifulSoup:
    """Parse raw HTML into a BeautifulSoup object using lxml.

    Args:
        html: Raw HTML source.

    Returns:
        A BeautifulSoup object.

    Raises:
        ParseException: If the HTML cannot be parsed.
    """
    try:
        return BeautifulSoup(html, "lxml")
    except Exception as exc:  # noqa: BLE001
        raise ParseException(f"Failed to parse HTML: {exc}") from exc


def extract_title(soup: BeautifulSoup) -> str:
    """Extract the page title.

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        The title text, or the first <h1> text if no <title> exists.
    """
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    tag = soup.find("h1")
    return tag.get_text(strip=True) if tag else ""


def extract_text(soup: BeautifulSoup) -> str:
    """Extract visible, human-readable text from the page.

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        Cleaned plain text content.
    """
    raw_text = soup.get_text(separator="\n")
    return clean_text(raw_text)


def extract_links(soup: BeautifulSoup, base_url: str) -> List[str]:
    """Extract all hyperlinks from the page.

    Args:
        soup: Parsed BeautifulSoup document.
        base_url: The URL the page was fetched from (used to resolve
            relative links into absolute URLs).

    Returns:
        A list of unique absolute URLs, in the order first seen.
    """
    links: List[str] = []
    seen = set()
    for tag in soup.find_all("a", href=True):
        absolute = make_absolute(base_url, tag["href"])
        if absolute and absolute not in seen:
            seen.add(absolute)
            links.append(absolute)
    return links


def extract_images(soup: BeautifulSoup, base_url: str) -> List[str]:
    """Extract all image URLs from the page.

    Args:
        soup: Parsed BeautifulSoup document.
        base_url: The URL the page was fetched from (used to resolve
            relative links into absolute URLs).

    Returns:
        A list of unique absolute image URLs, in the order first seen.
    """
    images: List[str] = []
    seen = set()
    for tag in soup.find_all("img"):
        src = tag.get("src") or tag.get("data-src")
        if not src:
            continue
        absolute = make_absolute(base_url, src)
        if absolute and absolute not in seen:
            seen.add(absolute)
            images.append(absolute)
    return images


def extract_headings(soup: BeautifulSoup) -> Dict[str, List[str]]:
    """Extract all heading tags (h1-h6) grouped by level.

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        A dict mapping 'h1'..'h6' to lists of heading text.
    """
    headings: Dict[str, List[str]] = {f"h{i}": [] for i in range(1, 7)}
    for level in headings:
        for tag in soup.find_all(level):
            text = tag.get_text(strip=True)
            if text:
                headings[level].append(text)
    return headings


def extract_metadata(soup: BeautifulSoup) -> Dict[str, str]:
    """Extract common metadata (meta description/keywords, Open Graph,
    Twitter cards, canonical URL, and page language).

    Args:
        soup: Parsed BeautifulSoup document.

    Returns:
        A dict of metadata key/value pairs.
    """
    metadata: Dict[str, str] = {}

    description = soup.find("meta", attrs={"name": "description"})
    if description and description.get("content"):
        metadata["description"] = description["content"].strip()

    keywords = soup.find("meta", attrs={"name": "keywords"})
    if keywords and keywords.get("content"):
        metadata["keywords"] = keywords["content"].strip()

    for tag in soup.find_all("meta"):
        prop: Optional[str] = tag.get("property") or tag.get("name")
        content = tag.get("content")
        if prop and content and prop.startswith(("og:", "twitter:")):
            metadata[prop] = content.strip()

    canonical = soup.find("link", rel="canonical")
    if canonical and canonical.get("href"):
        metadata["canonical"] = canonical["href"].strip()

    html_tag = soup.find("html")
    if html_tag and html_tag.get("lang"):
        metadata["language"] = html_tag["lang"].strip()

    return metadata
