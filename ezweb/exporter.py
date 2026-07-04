"""Export extracted website data to JSON, TXT, or HTML files."""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from .exceptions import EzWebException


def export_data(data: Dict[str, Any], path: str) -> str:
    """Save extracted data to disk based on the file extension.

    Supported extensions:
        - .json: dumps the full data dict as pretty-printed JSON.
        - .txt: writes only the 'text' field as plain text.
        - .html: writes only the 'html' field as raw HTML.

    Args:
        data: The dict of extracted website data (title, text, html,
            links, images, metadata, headings, articles, etc.).
        path: Destination file path. The extension determines the format.

    Returns:
        The path the file was saved to.

    Raises:
        EzWebException: If the file extension is not supported.
    """
    _, ext = os.path.splitext(path)
    ext = ext.lower()

    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)

    if ext == ".json":
        with open(path, "w", encoding="utf-8") as file_obj:
            json.dump(data, file_obj, ensure_ascii=False, indent=2)
    elif ext == ".txt":
        with open(path, "w", encoding="utf-8") as file_obj:
            file_obj.write(data.get("text", ""))
    elif ext == ".html":
        with open(path, "w", encoding="utf-8") as file_obj:
            file_obj.write(data.get("html", ""))
    else:
        raise EzWebException(
            f"Unsupported export format '{ext}'. Use .json, .txt, or .html."
        )

    return path
