"""Tests for the Website class core extraction methods.

Network calls are mocked out (Session.get is patched) so these tests
run fully offline and deterministically.
"""

from unittest.mock import MagicMock, patch

import pytest

from ezweb import InvalidURLException, Website

SAMPLE_HTML = """
<html lang="en">
<head>
    <title>Sample Page</title>
    <meta name="description" content="A sample page for testing.">
    <meta property="og:title" content="Sample OG Title">
</head>
<body>
    <header>Site Header</header>
    <nav>Navigation</nav>
    <h1>Welcome</h1>
    <h2>Subheading</h2>
    <p>Hello world, this is a test paragraph.</p>
    <a href="/about">About</a>
    <a href="https://external.com/page">External</a>
    <img src="/images/photo.jpg" alt="Photo">
    <img src="https://cdn.example.com/logo.png" alt="Logo">
    <div class="ad-banner">Buy now!</div>
    <script>console.log("tracking");</script>
    <footer>Site Footer</footer>
</body>
</html>
"""


def _fake_response(html: str = SAMPLE_HTML, status_code: int = 200) -> MagicMock:
    """Build a fake requests.Response-like object for mocking."""
    response = MagicMock()
    response.text = html
    response.status_code = status_code
    response.raise_for_status = MagicMock()
    return response


@pytest.fixture
def website() -> Website:
    """A Website instance built from SAMPLE_HTML with network mocked."""
    with patch("ezweb.session.Session.get", return_value=_fake_response()):
        site = Website("https://example.com")
    return site


def test_invalid_url_raises() -> None:
    """Website() should reject malformed URLs immediately."""
    with pytest.raises(InvalidURLException):
        Website("not-a-valid-url")


def test_title(website: Website) -> None:
    """title() should return the <title> tag text."""
    assert website.title() == "Sample Page"


def test_links(website: Website) -> None:
    """links() should return absolute, de-duplicated URLs."""
    links = website.links()
    assert "https://example.com/about" in links
    assert "https://external.com/page" in links
    assert len(links) == 2


def test_images(website: Website) -> None:
    """images() should return absolute, de-duplicated image URLs."""
    images = website.images()
    assert "https://example.com/images/photo.jpg" in images
    assert "https://cdn.example.com/logo.png" in images
    assert len(images) == 2


def test_metadata(website: Website) -> None:
    """metadata() should extract description, Open Graph, and language."""
    metadata = website.metadata()
    assert metadata["description"] == "A sample page for testing."
    assert metadata["og:title"] == "Sample OG Title"
    assert metadata["language"] == "en"


def test_headings(website: Website) -> None:
    """headings() should group heading text by level."""
    headings = website.headings()
    assert headings["h1"] == ["Welcome"]
    assert headings["h2"] == ["Subheading"]


def test_clean_removes_ads_and_scripts(website: Website) -> None:
    """clean() should strip scripts, ad blocks, header, and footer."""
    website.clean()
    html = website.html()
    assert "tracking" not in html
    assert "Buy now" not in html
    assert "Site Header" not in html
    assert "Site Footer" not in html


def test_clean_is_chainable(website: Website) -> None:
    """clean() must return the Website instance itself for chaining."""
    result = website.clean()
    assert result is website


def test_export_json(website: Website, tmp_path) -> None:
    """export() should write a valid JSON file with the expected keys."""
    output = tmp_path / "result.json"
    saved_path = website.export(str(output))

    assert output.exists()
    assert saved_path == str(output)

    import json

    with open(output, encoding="utf-8") as file_obj:
        data = json.load(file_obj)
    assert data["title"] == "Sample Page"
    assert "links" in data and "images" in data
