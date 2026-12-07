"""Discover the official structure of the LFI 2027 programme book.

This is the Milestone 1 tool: it reads the official table of contents, uses
``llms.txt`` as a URL inventory to cross-check it, and writes a deterministic
manifest. It does not fetch or convert chapter content.

Usage::

    python -m tools.discover
    python -m tools.discover --check     # fail if manifest.json is stale
    python -m tools.discover --offline   # use the local cache only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

from .fetch import DEFAULT_CACHE_DIR, FetchError, fetch_text
from .plans import PlanError, SupplementaryManifest, load_supplementary_manifest
from .text import clean_title, slugify

TOC_URL = "https://melenchon2027.fr/programme/livre/"
LLMS_URL = "https://melenchon2027.fr/llms.txt"
SITE_ORIGIN = "https://melenchon2027.fr"
BOOK_PATH = "/programme/livre"
TOC_CANONICAL = f"{SITE_ORIGIN}{BOOK_PATH}"

DEFAULT_MANIFEST = Path("manifest.json")
DEFAULT_REPORT = None

# The plan treats these as expectations, not immutable facts: a mismatch is a
# warning to review against the live table of contents, never a hard failure.
EXPECTED_COUNTS = {
    "introduction": 1,
    "part": 6,
    "chapter": 23,
}

BOOK = {
    "title": "L’Avenir en commun",
    "edition": "2027",
    "language": "fr",
}

COLLECTIONS = (
    {
        "id": "livre-principal",
        "title": "Livre principal",
        "description": "Le livre-programme officiel L’Avenir en commun.",
        "collection_type": "programme_book",
        "output_path": "programme/livre-principal",
        "order": 1,
    },
    {
        "id": "livrets-thematiques",
        "title": "Plans thématiques",
        "description": "Plans thématiques officiels associés au programme.",
        "collection_type": "thematic_booklets",
        "output_path": "programme/livrets-thematiques",
        "order": 2,
    },
    {
        "id": "plans-investissement",
        "title": "Plans d’investissement",
        "description": "Plans d’investissement sectoriels officiels.",
        "collection_type": "investment_plans",
        "output_path": "programme/plans-investissement",
        "order": 3,
    },
    {
        "id": "autour-du-programme",
        "title": "Autour du programme",
        "description": "Autres documents officiels liés au programme ; aucune publication admise à ce stade.",
        "collection_type": "supporting_material",
        "output_path": "programme/autour-du-programme",
        "order": 4,
    },
)

MAIN_PUBLICATION = {
    "id": "lfi-2027-book",
    "collection_id": "livre-principal",
    "title": BOOK["title"],
    "document": BOOK["title"],
    "edition": BOOK["edition"],
    "language": BOOK["language"],
    "source_url": TOC_CANONICAL,
    "source_format": "html",
    "document_type": "programme_book",
    "output_path": "programme/livre-principal",
    "order": 1,
}

PAGE_CONTENT_TYPES = {
    "introduction": "programme_introduction",
    "part": "programme_part",
    "chapter": "programme_chapter",
}

PLAN_DOCUMENT_TYPES = {"thematic_plan", "investment_plan"}
PLAN_SECTION_TYPES = {
    "thematic_plan_section",
    "investment_plan_section",
}

PART_RE = re.compile(r"^Partie\s+(\d+)\s*[–—\-:]\s*(.+)$")
CHAPTER_RE = re.compile(r"^Chapitre\s+(\d+)\s*[:\-–—]\s*(.+)$")
LLMS_LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")


# Fetching and parsing share one error type so the CLI can report both.
DiscoveryError = FetchError


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def normalize_url(url: str, base: str = TOC_URL) -> str:
    """Return an absolute HTTPS URL without query, fragment or trailing slash."""

    absolute = urljoin(base, url)
    parts = urlsplit(absolute)
    path = re.sub(r"/{2,}", "/", parts.path)
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return urlunsplit((parts.scheme, parts.netloc, path, "", ""))


def is_book_url(url: str) -> bool:
    """Whether a URL belongs to the programme book section of the site."""

    parts = urlsplit(normalize_url(url))
    return (
        parts.scheme == "https"
        and parts.netloc == "melenchon2027.fr"
        and (parts.path == BOOK_PATH or parts.path.startswith(f"{BOOK_PATH}/"))
    )


def url_slug(url: str) -> str:
    """Use the final path segment of an official URL as a stable slug."""

    segment = urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
    slug = slugify(segment)
    if not slug:
        raise DiscoveryError(f"cannot derive a slug from URL: {url}")
    return slug


def chapter_title_slug(title: str, number: int) -> str:
    match = CHAPTER_RE.match(title)
    rest = match.group(2) if match else title
    return slugify(rest) or f"chapitre-{number}"


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TocChapter:
    number: int
    title: str
    url: str


@dataclass(frozen=True)
class TocPart:
    kind: str  # "introduction" | "part"
    title: str
    url: str
    number: int | None
    chapters: tuple[TocChapter, ...] = ()


def parse_toc(html: str, base_url: str = TOC_URL) -> list[TocPart]:
    """Parse the official table of contents into ordered parts and chapters."""

    soup = BeautifulSoup(html, "html.parser")
    nav = soup.select_one("nav.tdm")
    if nav is None:
        raise DiscoveryError("table of contents: no <nav class=\"tdm\"> found")

    nodes = nav.select("div.partie")
    if not nodes:
        raise DiscoveryError('table of contents: no <div class="partie"> entries found')

    parts: list[TocPart] = []
    for node in nodes:
        classes = node.get("class") or []
        heading = node.find("h2")
        link = heading.find("a", href=True) if heading is not None else None
        if link is None:
            raise DiscoveryError("table of contents: part entry without an <h2><a> title link")

        title = clean_title(link.get_text())
        url = normalize_url(link["href"], base_url)

        if "introduction" in classes:
            parts.append(
                TocPart(kind="introduction", title=title, url=url, number=None)
            )
            continue

        match = PART_RE.match(title)
        if match is None:
            raise DiscoveryError(
                f'table of contents: cannot read part number from title "{title}"'
            )
        number = int(match.group(1))

        chapters: list[TocChapter] = []
        for anchor in node.find_all("a", href=True):
            if anchor.find_parent("h2") is not None:
                continue
            chapter_title = clean_title(anchor.get_text())
            chapter_match = CHAPTER_RE.match(chapter_title)
            if chapter_match is None:
                raise DiscoveryError(
                    f'part {number}: cannot read chapter number from title '
                    f'"{chapter_title}"'
                )
            chapters.append(
                TocChapter(
                    number=int(chapter_match.group(1)),
                    title=chapter_title,
                    url=normalize_url(anchor["href"], base_url),
                )
            )

        parts.append(
            TocPart(
                kind="part",
                title=title,
                url=url,
                number=number,
                chapters=tuple(chapters),
            )
        )

    return parts


def extract_llms_urls(text: str) -> list[str]:
    """Extract normalized programme-book URLs from an ``llms.txt`` document."""

    urls: list[str] = []
    for match in LLMS_LINK_RE.finditer(text):
        url = normalize_url(match.group(1), base=SITE_ORIGIN)
        if is_book_url(url) and url != TOC_CANONICAL:
            urls.append(url)
    return urls


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------


def build_manifest(
    parts: list[TocPart],
    supplementary: SupplementaryManifest | None = None,
) -> dict:
    """Build the deterministic source manifest from parsed TOC entries."""

    pages: list[dict] = []
    order = 0
    book_dir = MAIN_PUBLICATION["output_path"]

    for part in parts:
        order += 1

        if part.kind == "introduction":
            pages.append(
                {
                    "id": "lfi-2027-book-introduction",
                    "kind": "introduction",
                    "content_type": PAGE_CONTENT_TYPES["introduction"],
                    "title": part.title,
                    "collection_id": MAIN_PUBLICATION["collection_id"],
                    "publication_id": MAIN_PUBLICATION["id"],
                    "canonical_url": part.url,
                    "output_path": f"{book_dir}/introduction.md",
                    "order": order,
                }
            )
            continue

        assert part.number is not None
        part_dir = f"{book_dir}/{part.number:02d}-{url_slug(part.url)}"
        pages.append(
            {
                "id": f"lfi-2027-book-part-{part.number:02d}",
                "kind": "part",
                "content_type": PAGE_CONTENT_TYPES["part"],
                "title": part.title,
                "collection_id": MAIN_PUBLICATION["collection_id"],
                "publication_id": MAIN_PUBLICATION["id"],
                "part_number": part.number,
                "canonical_url": part.url,
                "output_path": f"{part_dir}/index.md",
                "order": order,
            }
        )

        for chapter in part.chapters:
            order += 1
            pages.append(
                {
                    "id": (
                        f"lfi-2027-book-part-{part.number:02d}"
                        f"-chapter-{chapter.number:02d}"
                    ),
                    "kind": "chapter",
                    "content_type": PAGE_CONTENT_TYPES["chapter"],
                    "title": chapter.title,
                    "collection_id": MAIN_PUBLICATION["collection_id"],
                    "publication_id": MAIN_PUBLICATION["id"],
                    "part_number": part.number,
                    "chapter_number": chapter.number,
                    "canonical_url": chapter.url,
                    "output_path": (
                        f"{part_dir}/{chapter.number:02d}-"
                        f"{chapter_title_slug(chapter.title, chapter.number)}.md"
                    ),
                    "order": order,
                }
            )

    publications = [dict(MAIN_PUBLICATION)]
    if supplementary is not None:
        publications.extend(supplementary.publications)
        pages.extend(supplementary.pages)

    # One global page order across every publication. Publication-local order
    # remains available through the publication's own page list.
    for position, page in enumerate(pages, start=1):
        page["order"] = position

    return {
        "schema_version": 2,
        "book": dict(BOOK),
        "sources": {
            "table_of_contents": TOC_URL,
            "llms_txt": LLMS_URL,
        },
        "collections": [dict(collection) for collection in COLLECTIONS],
        "publications": publications,
        "pages": pages,
    }


def render_manifest(manifest: dict) -> str:
    """Serialize a manifest with stable formatting."""

    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


# ---------------------------------------------------------------------------
# Validation and cross-checking
# ---------------------------------------------------------------------------


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def extend(self, other: "Report") -> None:
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)
        self.notes.extend(other.notes)

    @property
    def ok(self) -> bool:
        return not self.errors


def _duplicates(values: list[str]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return sorted(duplicates)


def _safe_output_path(output: str) -> bool:
    path = Path(output)
    return bool(output) and not path.is_absolute() and ".." not in path.parts


def _under(path: str, parent: str) -> bool:
    return path == parent or path.startswith(f"{parent.rstrip('/')}/")


def validate_manifest(manifest: dict) -> Report:
    """Check internal consistency across collections, publications and pages."""

    report = Report()
    collections = manifest.get("collections") or []
    publications = manifest.get("publications") or []
    pages = manifest.get("pages") or []

    if manifest.get("schema_version") != 2:
        report.errors.append(
            f"manifest schema_version must be 2, found {manifest.get('schema_version')!r}"
        )
    if not collections:
        report.errors.append("manifest contains no collections")
    if not pages:
        report.errors.append("manifest contains no pages")
        return report

    all_ids = (
        [collection.get("id", "") for collection in collections]
        + [publication.get("id", "") for publication in publications]
        + [page.get("id", "") for page in pages]
    )
    report.errors.extend(
        f"duplicate id: {value}" for value in _duplicates([value for value in all_ids if value])
    )
    report.errors.extend(
        f"duplicate collection output path: {value}"
        for value in _duplicates(
            [
                collection.get("output_path", "")
                for collection in collections
                if collection.get("output_path")
            ]
        )
    )
    report.errors.extend(
        f"duplicate publication output path: {value}"
        for value in _duplicates(
            [
                publication.get("output_path", "")
                for publication in publications
                if publication.get("output_path")
            ]
        )
    )
    report.errors.extend(
        f"duplicate output path: {value}"
        for value in _duplicates(
            [page.get("output_path", "") for page in pages if page.get("output_path")]
        )
    )

    collection_by_id: dict[str, dict] = {}
    for collection in collections:
        label = collection.get("id", "<unknown collection>")
        for key in ("id", "title", "description", "collection_type", "output_path", "order"):
            if not collection.get(key):
                report.errors.append(f"{label}: collection is missing {key}")
        output = collection.get("output_path", "")
        if output and (not _safe_output_path(output) or not output.startswith("programme/")):
            report.errors.append(f"{label}: unsafe collection output path: {output}")
        collection_by_id[collection.get("id", "")] = collection

    publication_by_id: dict[str, dict] = {}
    for publication in publications:
        label = publication.get("id", "<unknown publication>")
        for key in (
            "id",
            "collection_id",
            "title",
            "source_url",
            "source_format",
            "document_type",
            "output_path",
            "order",
        ):
            if not publication.get(key):
                report.errors.append(f"{label}: publication is missing {key}")
        collection = collection_by_id.get(publication.get("collection_id", ""))
        if collection is None:
            report.errors.append(
                f'{label}: unknown collection_id: {publication.get("collection_id")!r}'
            )
        output = publication.get("output_path", "")
        if output and not _safe_output_path(output):
            report.errors.append(f"{label}: unsafe publication output path: {output}")
        if collection is not None and output:
            collection_output = collection["output_path"]
            if not _under(output, collection_output):
                report.errors.append(
                    f"{label}: output path is outside its collection: {output}"
                )
        publication_by_id[publication.get("id", "")] = publication

    pages_by_publication: dict[str, list[dict]] = {}
    reserved_paths = {
        f'{collection["output_path"]}/{name}'
        for collection in collections
        for name in ("README.md", "index.md")
    } | {
        f'{publication["output_path"]}/{name}'
        for publication in publications
        for name in ("README.md", "index.md")
    }
    for page in pages:
        label = page.get("id", "<unknown page>")
        kind = page.get("kind")
        if kind not in {"introduction", "part", "chapter", "section"}:
            report.errors.append(f"{label}: unknown page kind: {kind!r}")
        for key in (
            "id",
            "kind",
            "content_type",
            "title",
            "collection_id",
            "publication_id",
            "canonical_url",
            "output_path",
            "order",
        ):
            if not page.get(key):
                report.errors.append(f"{label}: page is missing {key}")

        collection = collection_by_id.get(page.get("collection_id", ""))
        publication = publication_by_id.get(page.get("publication_id", ""))
        if collection is None:
            report.errors.append(
                f'{label}: unknown collection_id: {page.get("collection_id")!r}'
            )
        if publication is None:
            report.errors.append(
                f'{label}: unknown publication_id: {page.get("publication_id")!r}'
            )
        elif publication["collection_id"] != page.get("collection_id"):
            report.errors.append(
                f"{label}: collection_id does not match its publication"
            )

        output = page.get("output_path", "")
        if output:
            if output in reserved_paths:
                report.errors.append(
                    f"{label}: output path collides with generated navigation: {output}"
                )
            if not _safe_output_path(output):
                report.errors.append(f"{label}: unsafe output path: {output}")
            elif publication is not None and not _under(
                output, publication["output_path"]
            ):
                report.errors.append(
                    f"{label}: output path is outside its publication: {output}"
                )
            elif not output.startswith("programme/"):
                report.errors.append(
                    f"{label}: output path is not under programme/: {output}"
                )

        if page.get("canonical_url") and not page["canonical_url"].startswith(
            "https://"
        ):
            report.errors.append(
                f'{label}: canonical URL is not HTTPS: {page["canonical_url"]}'
            )

        if (
            kind == "section"
            and publication is not None
            and publication.get("document_type") in PLAN_DOCUMENT_TYPES
        ):
            number = page.get("section_number")
            if not isinstance(number, int) or number < 1:
                report.errors.append(
                    f"{label}: section_number must be a positive integer"
                )
            if not page.get("document"):
                report.errors.append(f"{label}: section page is missing document")
            if page.get("content_type") not in PLAN_SECTION_TYPES:
                report.errors.append(
                    f"{label}: unexpected section content_type: "
                    f"{page.get('content_type')!r}"
                )

        pages_by_publication.setdefault(page.get("publication_id", ""), []).append(page)

    book_pages = pages_by_publication.get(MAIN_PUBLICATION["id"], [])
    for page in book_pages:
        label = page["id"]
        if not is_book_url(page["canonical_url"]):
            report.errors.append(
                f'{label}: canonical URL is outside the book: '
                f'{page["canonical_url"]}'
            )
        expected_type = PAGE_CONTENT_TYPES.get(page["kind"])
        if expected_type is not None and page.get("content_type") != expected_type:
            report.errors.append(
                f"{label}: content_type is {page.get('content_type')!r}, "
                f"expected {expected_type!r}"
            )
        output = page["output_path"]
        if page["kind"] == "introduction":
            expected_path = f'{MAIN_PUBLICATION["output_path"]}/introduction.md'
            if output != expected_path:
                report.errors.append(
                    f"{label}: unexpected output path: {output}"
                )
        elif page["kind"] == "part":
            expected_prefix = (
                f'{MAIN_PUBLICATION["output_path"]}/{page["part_number"]:02d}-'
            )
            if not output.startswith(expected_prefix) or not output.endswith("/index.md"):
                report.errors.append(
                    f"{label}: unexpected output path: {output}"
                )
        elif page["kind"] == "chapter":
            expected_prefix = (
                f'{MAIN_PUBLICATION["output_path"]}/{page["part_number"]:02d}-'
            )
            if not output.startswith(expected_prefix):
                report.errors.append(
                    f"{label}: unexpected output path: {output}"
                )

    introductions = [p for p in book_pages if p["kind"] == "introduction"]
    parts = [p for p in book_pages if p["kind"] == "part"]
    chapters = [p for p in book_pages if p["kind"] == "chapter"]

    if len(introductions) != 1:
        report.errors.append(
            f"expected exactly one introduction page, found {len(introductions)}"
        )

    part_numbers = [p["part_number"] for p in parts]
    expected_part_numbers = list(range(1, len(parts) + 1))
    if part_numbers != expected_part_numbers:
        report.errors.append(
            "part numbers are not sequential from 1: "
            f"{part_numbers} != {expected_part_numbers}"
        )

    for part in parts:
        part_chapters = [c for c in chapters if c.get("part_number") == part["part_number"]]
        if not part_chapters:
            report.warnings.append(
                f'part {part["part_number"]} has no chapters: "{part["title"]}"'
            )
        numbers = [c["chapter_number"] for c in part_chapters]
        expected = list(range(1, len(part_chapters) + 1))
        if numbers != expected:
            report.errors.append(
                f"part {part['part_number']} chapter numbers are not sequential: "
                f"{numbers} != {expected}"
            )
        part_prefix = f'{part["canonical_url"]}/'
        for chapter in part_chapters:
            if not chapter["canonical_url"].startswith(part_prefix):
                report.errors.append(
                    f'{chapter["id"]}: URL is not under its part URL: '
                    f'{chapter["canonical_url"]} (expected prefix {part_prefix})'
                )

    for publication in publications:
        if publication.get("document_type") not in PLAN_DOCUMENT_TYPES:
            continue
        section_pages = [
            page
            for page in pages_by_publication.get(publication["id"], [])
            if page.get("kind") == "section"
        ]
        if not section_pages:
            report.errors.append(
                f'{publication["id"]}: publication has no section pages'
            )
            continue
        numbers = [page["section_number"] for page in section_pages]
        expected_numbers = list(range(1, len(section_pages) + 1))
        if numbers != expected_numbers:
            report.errors.append(
                f'{publication["id"]}: section numbers are not sequential: '
                f"{numbers} != {expected_numbers}"
            )
        for page in section_pages:
            if clean_title(page.get("document", "")) != clean_title(
                publication.get("title", "")
            ):
                report.errors.append(
                    f'{page["id"]}: document does not match its publication title'
                )

    counts = Counter(page["kind"] for page in book_pages)
    for kind, expected in EXPECTED_COUNTS.items():
        actual = counts.get(kind, 0)
        if actual != expected:
            report.warnings.append(
                f"expected {expected} {kind} page(s), found {actual}; "
                "the live book may have changed — follow the current table of contents"
            )

    return report


def cross_check(manifest: dict, llms_text: str) -> Report:
    """Compare the TOC manifest with the site-wide ``llms.txt`` inventory."""

    report = Report()
    toc_urls = {
        page["canonical_url"]
        for page in manifest["pages"]
        if page.get("publication_id") == MAIN_PUBLICATION["id"]
    }
    llms_urls = extract_llms_urls(llms_text)

    repeated = _duplicates(llms_urls)
    for url in repeated:
        report.warnings.append(f"llms.txt lists the same book URL more than once: {url}")

    unique_llms = set(llms_urls)
    missing_from_llms = sorted(toc_urls - unique_llms)
    extra_in_llms = sorted(unique_llms - toc_urls)

    for url in missing_from_llms:
        report.warnings.append(f"in the table of contents but not in llms.txt: {url}")
    for url in extra_in_llms:
        report.warnings.append(
            f"in llms.txt but not in the table of contents (ignored): {url}"
        )

    report.notes.append(f"book URLs in the table of contents: {len(toc_urls)}")
    report.notes.append(f"book URLs in llms.txt: {len(unique_llms)}")

    return report


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


def render_report(manifest: dict, report: Report) -> str:
    """Render a reviewable Markdown report."""

    pages = manifest["pages"]
    counts = Counter(page["kind"] for page in pages)

    lines = [
        "# Discovery report — LFI 2027 programme corpus",
        "",
        "## Sources",
        "",
        f"- Table of contents: {manifest['sources']['table_of_contents']}",
        f"- LLM index: {manifest['sources']['llms_txt']}",
        "",
        "## Collections",
        "",
        "| ID | Title | Output |",
        "| --- | --- | --- |",
    ]
    for collection in manifest["collections"]:
        lines.append(
            f"| `{collection['id']}` | {collection['title']} | "
            f"`{collection['output_path']}` |"
        )

    lines.extend(
        [
            "",
            "## Publications",
            "",
            "| ID | Collection | Title | Output |",
            "| --- | --- | --- | --- |",
        ]
    )
    for publication in manifest["publications"]:
        lines.append(
            f"| `{publication['id']}` | `{publication['collection_id']}` | "
            f"{publication['title']} | `{publication['output_path']}` |"
        )

    lines.extend(
        [
            "",
            "## Inventory",
            "",
            "| Kind | Count |",
            "| --- | ---: |",
        ]
    )
    for kind in ("introduction", "part", "chapter", "section"):
        lines.append(f"| {kind} | {counts.get(kind, 0)} |")
    lines.append(f"| **total** | **{len(pages)}** |")

    def table(rows: list[dict]) -> None:
        lines.extend(
            [
                "| # | Kind | Title | Output |",
                "| ---: | --- | --- | --- |",
            ]
        )
        for page in rows:
            lines.append(
                f"| {page['order']} | {page['kind']} | {page['title']} | "
                f"`{page['output_path']}` |"
            )

    lines.extend(["", "## Pages", "", "### Introduction", ""])
    introductions = [p for p in pages if p["kind"] == "introduction"]
    if introductions:
        table(introductions)
    else:
        lines.append("No introduction page.")

    for part in (p for p in pages if p["kind"] == "part"):
        chapters = [
            p
            for p in pages
            if p["kind"] == "chapter" and p.get("part_number") == part["part_number"]
        ]
        lines.extend(["", f"### {part['title']}", ""])
        table([part, *chapters])

    supplementary_pages = [p for p in pages if p["kind"] == "section"]
    if supplementary_pages:
        lines.extend(["", "## Supplementary publications", ""])
        for publication in manifest["publications"]:
            if publication["id"] == MAIN_PUBLICATION["id"]:
                continue
            sections = [
                p
                for p in supplementary_pages
                if p["publication_id"] == publication["id"]
            ]
            if not sections:
                continue
            lines.extend(["", f"### {publication['title']}", ""])
            table(sections)

    def section(title: str, entries: list[str], empty: str) -> None:
        lines.extend(["", f"## {title}", ""])
        if entries:
            lines.extend(f"- {entry}" for entry in entries)
        else:
            lines.append(empty)

    section("Notes", report.notes, "No notes.")
    section("Errors", report.errors, "No errors.")
    section("Warnings", report.warnings, "No warnings.")

    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Discover the official LFI 2027 programme book structure."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"manifest output path (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT,
        help="also write the Markdown report to this path",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"local source cache (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="ignore the cache and refetch the sources",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="read only from the cache; never touch the network",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="do not write; fail if the manifest on disk is out of date",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="do not print the report",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        toc = fetch_text(
            TOC_URL,
            cache_dir=args.cache_dir,
            refresh=args.refresh,
            offline=args.offline,
        )
        llms = fetch_text(
            LLMS_URL,
            cache_dir=args.cache_dir,
            refresh=args.refresh,
            offline=args.offline,
        )
        parts = parse_toc(toc.text)
        supplementary = load_supplementary_manifest(
            cache_dir=args.cache_dir,
            offline=args.offline,
            refresh=args.refresh,
            fetch=fetch_text,
        )
    except (FetchError, PlanError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    manifest = build_manifest(parts, supplementary)
    report = validate_manifest(manifest)
    report.extend(cross_check(manifest, llms.text))
    report.warnings.extend(supplementary.warnings)

    rendered = render_manifest(manifest)
    current = None
    if args.manifest.is_file():
        current = args.manifest.read_text(encoding="utf-8")

    if args.check:
        if current is None:
            report.errors.append(f"manifest does not exist: {args.manifest}")
        elif current != rendered:
            report.errors.append(
                f"manifest is out of date: {args.manifest} "
                "(rerun without --check)"
            )
    elif current != rendered:
        if report.errors:
            report.notes.append(
                f"manifest not written because discovery found errors: {args.manifest}"
            )
        else:
            args.manifest.parent.mkdir(parents=True, exist_ok=True)
            tmp = args.manifest.with_name(args.manifest.name + ".tmp")
            tmp.write_text(rendered, encoding="utf-8", newline="\n")
            tmp.replace(args.manifest)

    output = render_report(manifest, report)
    if args.report is not None:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(output, encoding="utf-8", newline="\n")
    if not args.quiet:
        print(output, end="")

    if report.errors:
        print(f"discovery failed with {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
