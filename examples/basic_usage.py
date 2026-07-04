"""Basic usage examples for the ezweb library."""

from ezweb import Web, Website


def simple_usage() -> None:
    """Demonstrate the basic, non-chained Website API."""
    web = Website("https://example.com")

    print("Title    :", web.title())
    print("Text     :", web.text()[:200])
    print("Links    :", web.links())
    print("Images   :", web.images())
    print("Headings :", web.headings())
    print("Metadata :", web.metadata())


def chaining_usage() -> None:
    """Demonstrate the fluent, chainable Web API."""
    saved_path = (
        Web("https://example.com")
        .clean()
        .articles()
        .export("hasil.json")
    )
    print(f"Data berhasil disimpan ke: {saved_path}")


def download_images_usage() -> None:
    """Demonstrate downloading all images from a page."""
    web = Website("https://example.com")
    saved_files = web.download_images("downloaded_images")
    print(f"{len(saved_files)} gambar berhasil diunduh.")


if __name__ == "__main__":
    simple_usage()
    chaining_usage()
    download_images_usage()
