"""ezweb: a beginner-friendly Python library for web scraping.

ezweb wraps requests + BeautifulSoup + lxml behind a simple, chainable
API so you can scrape a page's title, text, links, images, and more
without needing to understand HTML parsing.

Example:
    >>> from ezweb import Website
    >>> web = Website("https://example.com")
    >>> web.title()
    'Example Domain'
"""

from .exceptions import (
    EzWebException,
    InvalidURLException,
    ParseException,
    RequestFailedException,
)
from .version import __version__
from .website import Web, Website

__all__ = [
    "Website",
    "Web",
    "EzWebException",
    "InvalidURLException",
    "RequestFailedException",
    "ParseException",
    "__version__",
]
