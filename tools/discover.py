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
import hashlib
import json
import re
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

import httpx
from bs4 import BeautifulSoup

TOC_URL = "https://melenchon2027.fr/programme/livre/"
LLMS_URL = "https://melenchon2027.fr/llms.txt"
SITE_ORIGIN = "https://melenchon2027.fr"
BOOK_PATH = "/programme/livre"
TOC_CANONICAL = f"{SITE_ORIGIN}{BOOK_PATH}"

USER_AGENT = "lfi-programme-md/0.1 (community Markdown conversion of the official programme book)"

DEFAULT_MANIFEST = Path("manifest.json")
DEFAULT_CACHE_DIR = Path(".cache/sources")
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

PART_RE = re.compile(r"^Partie\s+(\d+)\s*[–—\-:]\s*(.+)$")
CHAPTER_RE = re.compile(r"^Chapitre\s+(\d+)\s*[:\-–—]\s*(.+)$")
LLMS_LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
RETRY_STATUS = {429, 500, 502, 503, 504}


class DiscoveryError(RuntimeError):
    """A source page could not be read or parsed."""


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


def build_manifest(parts: list[TocPart]) -> dict:
    """Build the deterministic source manifest from parsed TOC entries."""

    pages: list[dict] = []
    order = 0

    for part in parts:
        order += 1

        if part.kind == "introduction":
            pages.append(
                {
                    "id": "lfi-2027-book-introduction",
                    "kind": "introduction",
                    "title": part.title,
                    "canonical_url": part.url,
                    "output_path": "programme/introduction.md",
                    "order": order,
                }
            )
            continue

        assert part.number is not None
        part_dir = f"programme/{part.number:02d}-{url_slug(part.url)}"
        pages.append(
            {
                "id": f"lfi-2027-book-part-{part.number:02d}",
                "kind": "part",
                "title": part.title,
                "part_number": part.number,
                "canonical_url": part.url,
                "output_path": f"{part_dir}/README.md",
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
                    "title": chapter.title,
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

    return {
        "schema_version": 1,
        "book": dict(BOOK),
        "sources": {
            "table_of_contents": TOC_URL,
            "llms_txt": LLMS_URL,
        },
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


def validate_manifest(manifest: dict) -> Report:
    """Check internal consistency and the plan's expectations."""

    report = Report()
    pages = manifest.get("pages", [])
    if not pages:
        report.errors.append("manifest contains no pages")
        return report

    report.errors.extend(f"duplicate id: {value}" for value in _duplicates([p["id"] for p in pages]))
    report.errors.extend(
        f"duplicate canonical URL: {value}"
        for value in _duplicates([p["canonical_url"] for p in pages])
    )
    report.errors.extend(
        f"duplicate output path: {value}"
        for value in _duplicates([p["output_path"] for p in pages])
    )

    introductions = [p for p in pages if p["kind"] == "introduction"]
    parts = [p for p in pages if p["kind"] == "part"]
    chapters = [p for p in pages if p["kind"] == "chapter"]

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

    for page in pages:
        kind = page.get("kind")
        if kind not in {"introduction", "part", "chapter"}:
            report.errors.append(
                f'{page.get("id", "<unknown>")}: unknown page kind: {kind!r}'
            )
            continue
        if not is_book_url(page["canonical_url"]):
            report.errors.append(
                f'{page["id"]}: canonical URL is outside the book: '
                f'{page["canonical_url"]}'
            )
        output = page["output_path"]
        if not output.startswith("programme/"):
            report.errors.append(f'{page["id"]}: output path is not under programme/: {output}')
        if ".." in Path(output).parts or Path(output).is_absolute():
            report.errors.append(f'{page["id"]}: unsafe output path: {output}')

        if kind == "introduction":
            matches = output == "programme/introduction.md"
        else:
            matches = output.startswith(f'programme/{page["part_number"]:02d}-')
        if not matches:
            report.errors.append(
                f'{page["id"]}: unexpected output path: {output}'
            )

    counts = Counter(page["kind"] for page in pages)
    for kind, expected in EXPECTED_COUNTS.items():
        actual = counts.get(kind, 0)
        if actual != expected:
            report.warnings.append(
                f"expected {expected} {kind} page(s), found {actual}; "
                "the live book may have changed — follow the current table of contents"
            )

    if counts.get("introduction", 0) + counts.get("part", 0) + counts.get("chapter", 0) != len(pages):
        report.errors.append("unknown page kind in manifest")

    return report


def cross_check(manifest: dict, llms_text: str) -> Report:
    """Compare the TOC manifest with the site-wide ``llms.txt`` inventory."""

    report = Report()
    toc_urls = {page["canonical_url"] for page in manifest["pages"]}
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
# Fetching and caching
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FetchResult:
    url: str
    final_url: str
    status_code: int
    text: str


def _cache_paths(cache_dir: Path, url: str) -> tuple[Path, Path]:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return cache_dir / f"{digest}.body", cache_dir / f"{digest}.json"


def fetch_text(
    url: str,
    *,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    refresh: bool = False,
    offline: bool = False,
    retries: int = 3,
    timeout: float = 30.0,
) -> FetchResult:
    """Fetch text, using a local cache so converter work can run offline."""

    body_path, meta_path = _cache_paths(cache_dir, url)

    if not refresh and body_path.is_file():
        meta = {}
        if meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return FetchResult(
            url=url,
            final_url=meta.get("final_url", url),
            status_code=meta.get("status_code", 200),
            text=body_path.read_text(encoding="utf-8"),
        )

    if offline:
        raise DiscoveryError(f"no cached copy of {url} (run without --offline)")

    cache_dir.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT, "Accept": "text/html,text/plain;q=0.9,*/*;q=0.1"}

    last_error: Exception | None = None
    with httpx.Client(timeout=timeout, follow_redirects=True, headers=headers) as client:
        for attempt in range(1, retries + 1):
            try:
                response = client.get(url)
                if response.status_code in RETRY_STATUS and attempt < retries:
                    time.sleep(2 ** (attempt - 1))
                    continue
                response.raise_for_status()
                text = response.text
                break
            except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                last_error = exc
                if attempt == retries:
                    raise DiscoveryError(f"cannot fetch {url}: {exc}") from exc
                time.sleep(2 ** (attempt - 1))
        else:  # pragma: no cover - loop always breaks or raises
            raise DiscoveryError(f"cannot fetch {url}: {last_error}")

    body_path.write_text(text, encoding="utf-8", newline="\n")
    meta_path.write_text(
        json.dumps(
            {
                "source_url": url,
                "final_url": str(response.url),
                "status_code": response.status_code,
                "content_type": response.headers.get("content-type", ""),
                "size": len(text.encode("utf-8")),
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )

    return FetchResult(
        url=url,
        final_url=str(response.url),
        status_code=response.status_code,
        text=text,
    )


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


def render_report(manifest: dict, report: Report) -> str:
    """Render a reviewable Markdown report."""

    pages = manifest["pages"]
    counts = Counter(page["kind"] for page in pages)

    lines = [
        "# Discovery report — LFI 2027 programme book",
        "",
        "## Sources",
        "",
        f"- Table of contents: {manifest['sources']['table_of_contents']}",
        f"- LLM index: {manifest['sources']['llms_txt']}",
        "",
        "## Inventory",
        "",
        "| Kind | Count |",
        "| --- | ---: |",
    ]
    for kind in ("introduction", "part", "chapter"):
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
    except DiscoveryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    manifest = build_manifest(parts)
    report = validate_manifest(manifest)
    report.extend(cross_check(manifest, llms.text))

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
