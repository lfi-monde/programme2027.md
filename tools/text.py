"""Shared text and slug helpers for discovery and conversion."""

from __future__ import annotations

import re
import unicodedata

SECTION_PREFIX_RE = re.compile(
    r"^(?:[IVXLCDM]+|\d+(?:\.\d+)*)\s*[.)\-–—:]\s*",
    re.IGNORECASE,
)


def clean_title(text: str) -> str:
    """Collapse source whitespace, including non-breaking spaces."""

    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"\s+", " ", text).strip()


def slugify(text: str) -> str:
    """Make an accent-free, lowercase, hyphenated slug."""

    text = text.replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.casefold()
    text = re.sub(r"[’'«»“”„]", "-", text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def section_slug(title: str) -> str:
    """Build a filename slug without a leading Roman or Arabic section number."""

    return slugify(SECTION_PREFIX_RE.sub("", title))
