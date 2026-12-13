"""Shared text and slug helpers for discovery and conversion."""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import urljoin, urlsplit, urlunsplit

SECTION_PREFIX_RE = re.compile(
    r"^(?:[IVXLCDM]+|\d+(?:\.\d+)*)\s*[.)\-–—:]\s*",
    re.IGNORECASE,
)


def normalize_url(
    url: str, base: str, *, keep_trailing_slash: bool = False
) -> str:
    """Return an absolute HTTPS URL without query or fragment.

    Trailing slashes are stripped unless ``keep_trailing_slash`` is set, which
    preserves the canonical form used by the official plan pages.
    """

    absolute = urljoin(base, url)
    parts = urlsplit(absolute)
    path = re.sub(r"/{2,}", "/", parts.path)
    if path != "/" and path.endswith("/") and not keep_trailing_slash:
        path = path[:-1]
    return urlunsplit((parts.scheme, parts.netloc, path, "", ""))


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
