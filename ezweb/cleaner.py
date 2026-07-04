"""Removes noisy/unwanted elements from parsed HTML documents."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup, Comment

REMOVE_TAGS = [
    "script",
    "style",
    "iframe",
    "nav",
    "footer",
    "header",
    "aside",
    "noscript",
    "form",
]

AD_KEYWORDS = [
    "ad",
    "ads",
    "advert",
    "advertisement",
    "banner",
    "sponsor",
    "popup",
    "cookie",
    "cookie-banner",
    "cookie-consent",
    "modal",
    "overlay",
    "newsletter",
]

_AD_PATTERN = re.compile(
    r"(?:^|[\-_ ])(" + "|".join(AD_KEYWORDS) + r")(?:$|[\-_ ])", re.IGNORECASE
)


def _looks_like_ad(value: str) -> bool:
    """Check if a single class/id token looks ad/popup/cookie-related.

    Args:
        value: A single class name or id attribute value.

    Returns:
        True if the value matches a common ad/popup/cookie-banner pattern.
    """
    padded = f" {value} "
    return bool(_AD_PATTERN.search(padded))


def clean_soup(soup: BeautifulSoup) -> BeautifulSoup:
    """Return a cleaned copy of the soup with noisy elements removed.

    Removes script/style/iframe/nav/footer/header/aside/form tags, HTML
    comments, and any element whose class or id matches common
    ad/popup/cookie-banner patterns (ad, ads, advert, advertisement,
    banner, sponsor, popup, cookie, modal, overlay, newsletter, etc.).

    Args:
        soup: The original parsed BeautifulSoup document.

    Returns:
        A new, independent BeautifulSoup object with unwanted elements
        stripped out (the original soup is left untouched).
    """
    working = BeautifulSoup(str(soup), "lxml")

    for tag_name in REMOVE_TAGS:
        for tag in working.find_all(tag_name):
            tag.decompose()

    for tag in working.find_all(True):
        attr_values = []
        classes = tag.get("class")
        if classes:
            attr_values.extend(classes)
        tag_id = tag.get("id")
        if tag_id:
            attr_values.append(tag_id)

        if any(_looks_like_ad(value) for value in attr_values):
            tag.decompose()

    for comment in working.find_all(string=lambda s: isinstance(s, Comment)):
        comment.extract()

    return working
