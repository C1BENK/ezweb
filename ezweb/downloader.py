"""Image (and future file) downloading utilities for ezweb."""

from __future__ import annotations

import os
from typing import List
from urllib.parse import urlparse

from .exceptions import RequestFailedException
from .session import Session
from .utils import safe_filename


def download_images(image_urls: List[str], folder: str, session: Session) -> List[str]:
    """Download a list of image URLs into a local folder.

    Args:
        image_urls: List of absolute image URLs to download.
        folder: Destination folder path (created automatically if missing).
        session: An ezweb Session instance used to perform the requests.

    Returns:
        A list of local file paths that were successfully saved. URLs
        that fail to download are silently skipped so one broken image
        doesn't stop the rest from downloading.
    """
    os.makedirs(folder, exist_ok=True)
    saved_paths: List[str] = []

    for index, url in enumerate(image_urls, start=1):
        parsed = urlparse(url)
        original_name = os.path.basename(parsed.path) or f"image_{index}"
        filename = safe_filename(original_name, default=f"image_{index}.jpg")
        if "." not in filename:
            filename += ".jpg"
        destination = os.path.join(folder, filename)

        try:
            response = session.get(url)
        except RequestFailedException:
            continue

        with open(destination, "wb") as file_obj:
            file_obj.write(response.content)
        saved_paths.append(destination)

    return saved_paths
