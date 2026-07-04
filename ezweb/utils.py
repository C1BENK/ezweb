"""Utility helper functions used across the ezweb library."""

from __future__ import annotations

from urllib.parse import urljoin, urlparse


def is_valid_url(url: str) -> bool:
    """Check whether a string is a well-formed HTTP/HTTPS URL.

    Args:
        url: The URL string to validate.

    Returns:
        True if the URL has a valid scheme and network location.
    """
    try:
        result = urlparse(url)
        return all([result.scheme in ("http", "https"), result.netloc])
    except (ValueError, AttributeError):
        return False


def make_absolute(base_url: str, link: str) -> str:
    """Convert a relative URL into an absolute URL.

    Args:
        base_url: The base page URL the link was found on.
        link: A relative or absolute URL/path.

    Returns:
        The absolute URL string.
    """
    if not link:
        return ""
    return urljoin(base_url, link.strip())


def clean_text(text: str) -> str:
    """Collapse extra whitespace/blank lines from extracted text.

    Args:
        text: Raw text string.

    Returns:
        A cleaned, newline-separated text string with empty lines removed.
    """
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


def safe_filename(name: str, default: str = "file") -> str:
    """Sanitize a string so it can be used safely as a filename.

    Args:
        name: The original filename candidate.
        default: Fallback name if the sanitized result is empty.

    Returns:
        A filesystem-safe filename string.
    """
    keep = "-_.() "
    cleaned = "".join(c for c in name if c.isalnum() or c in keep).strip()
    return cleaned or default
