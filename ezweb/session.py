"""HTTP session handling for ezweb."""

from __future__ import annotations

from typing import Optional

import requests

from .exceptions import RequestFailedException

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; ezweb/0.1; "
        "+https://github.com/yourusername/ezweb)"
    )
}


class Session:
    """A thin wrapper around requests.Session with sane defaults.

    This exists so ezweb can later grow `.headers()`, `.cookies()`, and
    `.session()` APIs (see roadmap) without changing the public
    Website/Web interface.
    """

    def __init__(self, headers: Optional[dict] = None, timeout: int = 10) -> None:
        """Initialize the session.

        Args:
            headers: Optional custom headers to merge with the defaults.
            timeout: Default timeout (seconds) for requests.
        """
        self._session = requests.Session()
        self._session.headers.update(DEFAULT_HEADERS)
        if headers:
            self._session.headers.update(headers)
        self.timeout = timeout

    def get(self, url: str, timeout: Optional[int] = None) -> requests.Response:
        """Perform a GET request and return the response.

        Args:
            url: The URL to fetch.
            timeout: Optional override for the request timeout.

        Returns:
            The requests.Response object.

        Raises:
            RequestFailedException: If the request fails or returns an
                error status code.
        """
        try:
            response = self._session.get(url, timeout=timeout or self.timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as exc:
            raise RequestFailedException(f"Failed to fetch '{url}': {exc}") from exc

    def set_headers(self, headers: dict) -> None:
        """Update session headers (used by the future .headers() API)."""
        self._session.headers.update(headers)

    def set_cookies(self, cookies: dict) -> None:
        """Update session cookies (used by the future .cookies() API)."""
        self._session.cookies.update(cookies)
