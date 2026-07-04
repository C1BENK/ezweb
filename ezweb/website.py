"""Core Website class: the main public API of ezweb."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup

from . import parser
from .cleaner import clean_soup
from .downloader import download_images as _download_images
from .exceptions import InvalidURLException
from .exporter import export_data
from .extract import extract_articles, extract_forms, extract_tables, extract_videos
from .session import Session
from .utils import is_valid_url


class Website:
    """Represents a single web page and provides simple, chainable
    methods to extract common data from it (title, text, links, images,
    metadata, headings, and more) without needing to know requests or
    BeautifulSoup.

    Example:
        >>> web = Website("https://example.com")
        >>> web.title()
        'Example Domain'
    """

    def __init__(
        self,
        url: str,
        session: Optional[Session] = None,
        timeout: int = 10,
        auto_fetch: bool = True,
    ) -> None:
        """Initialize a Website instance and fetch the page.

        Args:
            url: The full URL of the page to load (must start with
                http:// or https://).
            session: Optional custom Session instance. Reserved for
                advanced usage and the future `.session()` API.
            timeout: Request timeout in seconds.
            auto_fetch: If True (default), the page is fetched
                immediately on construction. Set False for lazy usage.

        Raises:
            InvalidURLException: If the URL is malformed.
        """
        if not is_valid_url(url):
            raise InvalidURLException(f"'{url}' is not a valid http/https URL.")

        self.url = url
        self.session = session or Session(timeout=timeout)
        self.status_code: Optional[int] = None
        self.raw_html: str = ""
        self._soup: Optional[BeautifulSoup] = None
        self._working_soup: Optional[BeautifulSoup] = None
        self._articles_cache: Optional[List[Dict[str, str]]] = None

        if auto_fetch:
            self.fetch()

    # ------------------------------------------------------------------
    # Fetching
    # ------------------------------------------------------------------
    def fetch(self) -> "Website":
        """Fetch (or re-fetch) the page and parse it.

        Returns:
            self, to allow chaining.
        """
        response = self.session.get(self.url)
        self.status_code = response.status_code
        self.raw_html = response.text
        self._soup = parser.parse_html(self.raw_html)
        self._working_soup = self._soup
        self._articles_cache = None
        return self

    @property
    def soup(self) -> BeautifulSoup:
        """The current working BeautifulSoup tree (reflects clean())."""
        if self._working_soup is None:
            raise InvalidURLException("Website has not been fetched yet.")
        return self._working_soup

    # ------------------------------------------------------------------
    # Extraction methods
    # ------------------------------------------------------------------
    def title(self) -> str:
        """Return the page title.

        Returns:
            The <title> text, or the first <h1> text as a fallback.
        """
        return parser.extract_title(self.soup)

    def text(self) -> str:
        """Return the visible, human-readable text content of the page.

        Returns:
            A cleaned plain-text string.
        """
        return parser.extract_text(self.soup)

    def html(self) -> str:
        """Return the current HTML source of the page.

        Returns:
            The HTML as a string (reflects clean() if it was called).
        """
        return str(self.soup)

    def links(self) -> List[str]:
        """Return all hyperlinks found on the page.

        Returns:
            A list of unique, absolute URLs.
        """
        return parser.extract_links(self.soup, self.url)

    def images(self) -> List[str]:
        """Return all image URLs found on the page.

        Returns:
            A list of unique, absolute image URLs.
        """
        return parser.extract_images(self.soup, self.url)

    def headings(self) -> Dict[str, List[str]]:
        """Return all heading tags grouped by level (h1-h6).

        Returns:
            A dict like {'h1': [...], 'h2': [...], ...}.
        """
        return parser.extract_headings(self.soup)

    def metadata(self) -> Dict[str, str]:
        """Return page metadata (description, keywords, Open Graph, etc.).

        Returns:
            A dict of metadata key/value pairs.
        """
        return parser.extract_metadata(self.soup)

    # ------------------------------------------------------------------
    # Roadmap-ready extraction (basic v0.1 support, expanded in v0.2)
    # ------------------------------------------------------------------
    def articles(self) -> "Website":
        """Extract article-like content blocks from the page.

        Stores the result internally (used by export()) and returns
        self so it can be chained, e.g. Web(url).clean().articles().

        Returns:
            self, to allow chaining.
        """
        self._articles_cache = extract_articles(self.soup)
        return self

    def tables(self) -> List[List[List[str]]]:
        """Extract HTML tables from the page as rows of cells."""
        return extract_tables(self.soup)

    def forms(self) -> List[Dict[str, Any]]:
        """Extract HTML forms (action, method, fields) from the page."""
        return extract_forms(self.soup)

    def videos(self) -> List[str]:
        """Extract video URLs/embeds found on the page."""
        return extract_videos(self.soup)

    # ------------------------------------------------------------------
    # Cleaning
    # ------------------------------------------------------------------
    def clean(self) -> "Website":
        """Remove scripts, styles, ads, popups, cookie banners, and other
        noisy elements from the page's working HTML tree.

        Affects subsequent calls to text(), html(), links(), images(),
        headings(), metadata(), and articles() — they will operate on
        the cleaned tree.

        Returns:
            self, to allow chaining.
        """
        self._working_soup = clean_soup(self.soup)
        return self

    # ------------------------------------------------------------------
    # Downloading
    # ------------------------------------------------------------------
    def download_images(self, folder: str) -> List[str]:
        """Download all images found on the page into a local folder.

        Args:
            folder: Destination folder path (created if it doesn't exist).

        Returns:
            A list of local file paths that were successfully saved.
        """
        return _download_images(self.images(), folder, self.session)

    # ------------------------------------------------------------------
    # Exporting
    # ------------------------------------------------------------------
    def _snapshot(self) -> Dict[str, Any]:
        """Build a dict snapshot of all extracted data for export()."""
        data: Dict[str, Any] = {
            "url": self.url,
            "title": self.title(),
            "text": self.text(),
            "html": self.html(),
            "links": self.links(),
            "images": self.images(),
            "headings": self.headings(),
            "metadata": self.metadata(),
        }
        if self._articles_cache is not None:
            data["articles"] = self._articles_cache
        return data

    def export(self, path: str) -> str:
        """Export all extracted data to a file.

        The output format is inferred from the file extension: .json
        (full data), .txt (text only), or .html (html only).

        Args:
            path: Destination file path.

        Returns:
            The path the file was saved to.
        """
        return export_data(self._snapshot(), path)

    def __repr__(self) -> str:
        return f"<Website url='{self.url}' status={self.status_code}>"


class Web(Website):
    """Alias of Website with the exact same API.

    Provided so users can write the compact, fluent chaining style:

        data = Web("https://example.com").clean().articles().export("hasil.json")
    """
