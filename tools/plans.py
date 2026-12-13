"""Parse the admitted HTML thematic and investment plans.

Each plan page is an Elementor article. Its H2 headings are the natural section
boundaries. Some plans also open with a short summary or notice before their
first H2; those blocks are kept with the first section so no source text is
lost.

Publications are discovered by crawling the official index pages for the
thematic and investment collections. A small override table keeps historical
IDs and output directories stable when they differ from the source URL slug.
"""

from __future__ import annotations

import re
from copy import copy
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup, Tag

from .fetch import DEFAULT_CACHE_DIR, FetchResult, fetch_text
from .text import clean_title, normalize_url, section_slug, slugify

BLOCK_TAGS = {
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "p",
    "ul",
    "ol",
    "table",
    "figure",
    "blockquote",
    "pre",
    "hr",
}

PLAN_INDEXES = (
    {
        "collection_id": "livrets-thematiques",
        "index_url": "https://melenchon2027.fr/programme/plans-thematiques/",
        "document_type": "thematic_plan",
        "id_prefix": "lfi-2027-thematic",
        "output_root": "programme/livrets-thematiques",
        "path_pattern": re.compile(
            r"^/(?:programme/)?plans-thematiques/([^/]+)/?$"
        ),
    },
    {
        "collection_id": "plans-investissement",
        "index_url": "https://melenchon2027.fr/programme/plans-investissement/",
        "document_type": "investment_plan",
        "id_prefix": "lfi-2027-investment",
        "output_root": "programme/plans-investissement",
        "path_pattern": re.compile(
            r"^/(?:programme/)?plans-investissement/([^/]+)/?$"
        ),
    },
)

# Keep historical IDs and output directories stable when the site slug differs.
# Keyed by (collection_id, URL slug).
PLAN_SLUG_OVERRIDES = {
    ("livrets-thematiques", "ruralite"): {"id": "ruralites", "output": "ruralites"},
}


class PlanError(RuntimeError):
    """A plan page could not be parsed at a natural section boundary."""


@dataclass
class ParsedSection:
    title: str
    nodes: list[Tag] = field(default_factory=list)


@dataclass
class ParsedPlan:
    title: str
    preamble: list[Tag] = field(default_factory=list)
    sections: list[ParsedSection] = field(default_factory=list)


@dataclass
class SupplementaryManifest:
    publications: list[dict]
    pages: list[dict]
    warnings: list[str]


def block_sequence(article: Tag) -> list[Tag]:
    """Flatten an article into a document-order sequence of block elements.

    Generic wrappers such as Elementor ``div`` containers are descended into,
    while the contents of a recognised block (a paragraph, list, table, figure)
    are not walked again. This keeps one source block as one block and avoids
    duplicating list items or table cells.
    """

    blocks: list[Tag] = []

    def walk(node: Tag) -> None:
        for child in node.children:
            if not isinstance(child, Tag):
                continue
            if child.name in BLOCK_TAGS:
                blocks.append(child)
            else:
                walk(child)

    walk(article)
    return blocks


def parse_plan_page(html: str) -> ParsedPlan:
    """Split a plan article at its top-level H2 headings."""

    soup = BeautifulSoup(html, "html.parser")
    for unwanted in soup.find_all(["script", "style", "noscript"]):
        unwanted.decompose()

    article = soup.find("article")
    if article is None:
        raise PlanError("no <article> element found")

    heading = soup.find("h1")
    title = clean_title(heading.get_text()) if heading is not None else ""
    if not title:
        raise PlanError("no <h1> title found")

    preamble: list[Tag] = []
    sections: list[ParsedSection] = []
    current: ParsedSection | None = None

    for block in block_sequence(article):
        if block.name == "h2":
            current = ParsedSection(title=clean_title(block.get_text()))
            if not current.title:
                raise PlanError("empty H2 section heading")
            sections.append(current)
        elif current is None:
            preamble.append(block)
        else:
            current.nodes.append(block)

    if not sections:
        raise PlanError("no level-2 section headings found")

    for section in sections:
        if not normalize_nodes(section.nodes):
            raise PlanError(f"empty section: {section.title!r}")

    return ParsedPlan(title=title, preamble=preamble, sections=sections)


def normalize_nodes(nodes: list[Tag]) -> str:
    return clean_title(" ".join(node.get_text(" ", strip=True) for node in nodes))


def _section_content_type(document_type: str) -> str:
    if document_type == "thematic_plan":
        return "thematic_plan_section"
    if document_type == "investment_plan":
        return "investment_plan_section"
    raise PlanError(f"unsupported plan document_type: {document_type!r}")


def build_pages(spec: dict, parsed: ParsedPlan) -> list[dict]:
    """Build manifest pages for one publication, in source order.

    There is exactly one page per source H2. Any content before the first H2
    (an investment summary, an accessibility notice) is kept at the start of
    the first section page rather than dropped or turned into an extra file.
    """

    content_type = _section_content_type(spec["document_type"])
    pages: list[dict] = []
    used_slugs: set[str] = set()

    for number, section in enumerate(parsed.sections, start=1):
        slug = section_slug(section.title) or f"section-{number:02d}"
        candidate = slug
        suffix = 2
        while candidate in used_slugs:
            candidate = f"{slug}-{suffix}"
            suffix += 1
        used_slugs.add(candidate)

        pages.append(
            {
                "id": f'{spec["id"]}-section-{number:02d}',
                "kind": "section",
                "content_type": content_type,
                "title": section.title,
                "collection_id": spec["collection_id"],
                "publication_id": spec["id"],
                "canonical_url": spec["source_url"],
                "document": parsed.title,
                "section_number": number,
                "output_path": (
                    f'{spec["output_path"]}/{number:02d}-{candidate}.md'
                ),
                "order": number,
            }
        )

    return pages


def build_publication(spec: dict, parsed: ParsedPlan) -> dict:
    return {
        "id": spec["id"],
        "collection_id": spec["collection_id"],
        "title": parsed.title,
        "document": parsed.title,
        "edition": "2027",
        "language": "fr",
        "source_url": spec["source_url"],
        "source_format": "html",
        "document_type": spec["document_type"],
        "output_path": spec["output_path"],
        "order": spec["order"],
    }


def plan_slug(url: str) -> str:
    """Use the final path segment of a plan URL as its stable slug."""

    segment = urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
    slug = slugify(segment)
    if not slug:
        raise PlanError(f"cannot derive a slug from plan URL: {url}")
    return slug


def parse_plan_index(html: str, index: dict) -> list[str]:
    """Read publication URLs from one official plan index, in page order."""

    soup = BeautifulSoup(html, "html.parser")
    urls: list[str] = []
    seen: set[str] = set()

    for anchor in soup.find_all("a", href=True):
        url = normalize_url(
            anchor["href"], index["index_url"], keep_trailing_slash=True
        )
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc != "melenchon2027.fr":
            continue
        if index["path_pattern"].match(parts.path) is None:
            continue
        key = url.rstrip("/")
        if key in seen:
            continue
        seen.add(key)
        urls.append(url)

    if not urls:
        raise PlanError(
            f'plan index has no publication links: {index["index_url"]}'
        )
    return urls


def build_plan_spec(index: dict, url: str, order: int) -> dict:
    """Build a publication spec from an index entry and its position."""

    slug = plan_slug(url)
    override = PLAN_SLUG_OVERRIDES.get((index["collection_id"], slug), {})
    id_slug = override.get("id", slug)
    output_slug = override.get("output", slug)
    return {
        "id": f'{index["id_prefix"]}-{id_slug}',
        "collection_id": index["collection_id"],
        "source_url": url,
        "document_type": index["document_type"],
        "output_path": f'{index["output_root"]}/{output_slug}',
        "order": order,
    }


def load_supplementary_manifest(
    *,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    offline: bool = False,
    refresh: bool = False,
    fetch=fetch_text,
) -> SupplementaryManifest:
    """Crawl the official plan indexes, then fetch and parse every publication."""

    publications: list[dict] = []
    pages: list[dict] = []
    warnings: list[str] = []

    for index in PLAN_INDEXES:
        index_result: FetchResult = fetch(
            index["index_url"],
            cache_dir=cache_dir,
            offline=offline,
            refresh=refresh,
        )
        if index_result.final_url != index_result.url:
            warnings.append(
                f'{index["collection_id"]}: index URL redirects to '
                f"{index_result.final_url}"
            )

        for order, url in enumerate(parse_plan_index(index_result.text, index), 1):
            spec = build_plan_spec(index, url, order)
            result: FetchResult = fetch(
                spec["source_url"],
                cache_dir=cache_dir,
                offline=offline,
                refresh=refresh,
            )
            parsed = parse_plan_page(result.text)
            publication = build_publication(spec, parsed)
            publications.append(publication)
            pages.extend(build_pages(spec, parsed))

            if result.final_url != result.url:
                warnings.append(
                    f'{spec["id"]}: final URL differs from canonical URL: '
                    f"{result.final_url}"
                )

    return SupplementaryManifest(
        publications=publications,
        pages=pages,
        warnings=warnings,
    )


def section_fragment(html: str, page: dict) -> Tag:
    """Build a standalone H1 + source nodes for one manifest section page."""

    parsed = parse_plan_page(html)
    number = page.get("section_number")
    if not isinstance(number, int):
        raise PlanError(f'page has no integer section_number: {page.get("id")}')

    if number < 1 or number > len(parsed.sections):
        raise PlanError(
            f"section {number} does not exist; source has {len(parsed.sections)}"
        )

    section = parsed.sections[number - 1]
    nodes = list(section.nodes)
    if number == 1:
        nodes = [*parsed.preamble, *nodes]

    soup = BeautifulSoup("<div></div>", "html.parser")
    container = soup.find("div")
    heading = soup.new_tag("h1")
    heading.string = section.title
    container.append(heading)
    for node in nodes:
        container.append(copy(node))
    return container
