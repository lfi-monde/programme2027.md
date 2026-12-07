"""Parse the admitted HTML thematic and investment plans.

Each plan page is an Elementor article. Its H2 headings are the natural section
boundaries. Some plans also open with a short summary or notice before their
first H2; those blocks are kept with the first section so no source text is
lost.

This module does not decide which publications are admitted. It reads the
reviewed inventory in ``PLAN_PUBLICATIONS`` and returns manifest records.
"""

from __future__ import annotations

from copy import copy
from dataclasses import dataclass, field
from pathlib import Path

from bs4 import BeautifulSoup, Tag

from .fetch import DEFAULT_CACHE_DIR, FetchResult, fetch_text
from .text import clean_title, section_slug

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

PLAN_PUBLICATIONS = (
    {
        "id": "lfi-2027-thematic-ruralites",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons garantir l’égalité pour des ruralités où il fait bon vivre",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/ruralite/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/ruralites",
        "order": 1,
    },
    {
        "id": "lfi-2027-thematic-esr",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons refonder l’enseignement supérieur, la recherche et la formation continue",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/esr/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/esr",
        "order": 2,
    },
    {
        "id": "lfi-2027-thematic-sante",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons reconstruire notre système de santé",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/sante/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/sante",
        "order": 3,
    },
    {
        "id": "lfi-2027-thematic-pauvrete",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons abolir la pauvreté",
        "source_url": "https://melenchon2027.fr/plans-thematiques/pauvrete/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/pauvrete",
        "order": 4,
    },
    {
        "id": "lfi-2027-thematic-enfance",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons garantir les droits des enfants",
        "source_url": "https://melenchon2027.fr/plans-thematiques/enfance/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/enfance",
        "order": 5,
    },
    {
        "id": "lfi-2027-thematic-mer",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons redonner à la mer le goût du futur",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/mer/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/mer",
        "order": 6,
    },
    {
        "id": "lfi-2027-thematic-feminisme",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons construire une société féministe et émancipatrice",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/feminisme/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/feminisme",
        "order": 7,
    },
    {
        "id": "lfi-2027-thematic-handicap",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons lever les obstacles à l’accès aux droits et en finir avec le validisme",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/handicap/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/handicap",
        "order": 8,
    },
    {
        "id": "lfi-2027-thematic-eau",
        "collection_id": "livrets-thematiques",
        "title": "Comment nous allons faire de l’eau un bien commun",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/eau/",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/eau",
        "order": 9,
    },
    {
        "id": "lfi-2027-investment-btp-logement",
        "collection_id": "plans-investissement",
        "title": "BTP et logement",
        "source_url": "https://melenchon2027.fr/programme/plans-investissement/btp-logement/",
        "document_type": "investment_plan",
        "output_path": "programme/plans-investissement/btp-logement",
        "order": 1,
    },
    {
        "id": "lfi-2027-investment-automobile",
        "collection_id": "plans-investissement",
        "title": "Automobile",
        "source_url": "https://melenchon2027.fr/programme/plans-investissement/automobile/",
        "document_type": "investment_plan",
        "output_path": "programme/plans-investissement/automobile",
        "order": 2,
    },
    {
        "id": "lfi-2027-investment-textile",
        "collection_id": "plans-investissement",
        "title": "Textile",
        "source_url": "https://melenchon2027.fr/plans-investissement/textile/",
        "document_type": "investment_plan",
        "output_path": "programme/plans-investissement/textile",
        "order": 3,
    },
)

EXPECTED_H2_COUNTS = {
    "lfi-2027-thematic-ruralites": 3,
    "lfi-2027-thematic-esr": 4,
    "lfi-2027-thematic-sante": 3,
    "lfi-2027-thematic-pauvrete": 3,
    "lfi-2027-thematic-enfance": 3,
    "lfi-2027-thematic-mer": 3,
    "lfi-2027-thematic-feminisme": 3,
    "lfi-2027-thematic-handicap": 3,
    "lfi-2027-thematic-eau": 3,
    "lfi-2027-investment-btp-logement": 4,
    "lfi-2027-investment-automobile": 4,
    "lfi-2027-investment-textile": 4,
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


def load_supplementary_manifest(
    *,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    offline: bool = False,
    refresh: bool = False,
    fetch=fetch_text,
) -> SupplementaryManifest:
    """Fetch and parse every admitted plan publication."""

    publications: list[dict] = []
    pages: list[dict] = []
    warnings: list[str] = []

    for spec in PLAN_PUBLICATIONS:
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

        if parsed.title != spec["title"]:
            warnings.append(
                f'{spec["id"]}: source title differs from the inventory: '
                f'"{parsed.title}" != "{spec["title"]}"'
            )
        expected = EXPECTED_H2_COUNTS.get(spec["id"])
        if expected is not None and len(parsed.sections) != expected:
            warnings.append(
                f'{spec["id"]}: expected {expected} H2 section(s), '
                f"found {len(parsed.sections)}"
            )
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
