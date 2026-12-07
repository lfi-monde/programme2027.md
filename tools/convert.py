"""Convert official book pages to Markdown with source frontmatter."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import yaml
from bs4 import BeautifulSoup, NavigableString
from markdownify import markdownify

from .fetch import DEFAULT_CACHE_DIR, FetchError, fetch_text

DOCUMENT = "L’Avenir en commun"
EDITION = "2027"
LANGUAGE = "fr"
CONVERSION_METHOD = "html-to-markdown"

DEFAULT_MANIFEST = Path("manifest.json")


class ConversionError(RuntimeError):
    """A page could not be extracted or converted."""


@dataclass(frozen=True)
class ConversionResult:
    content: str
    title: str
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class PartContent:
    """The source-derived parts of a part page used to build its part page."""

    title: str
    intro: str
    warnings: tuple[str, ...] = ()


@dataclass
class ConversionReport:
    rows: list[tuple[str, str, int, tuple[str, ...]]]
    notes: list[str]
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def clean_title(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"\s+", " ", text).strip()


def extract_main(html: str, kind: str) -> BeautifulSoup:
    """Select the page's main content container and remove page chrome."""

    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main")
    if main is None:
        raise ConversionError('no <main> element found')

    expected_class = {
        "introduction": "introduction",
        "part": "partie",
        "chapter": "chapitre",
    }.get(kind)
    if expected_class is None:
        raise ConversionError(f"unsupported page kind: {kind}")

    classes = main.get("class") or []
    if expected_class not in classes:
        raise ConversionError(
            f"main element does not have the expected {expected_class!r} class"
        )

    if kind == "part":
        # Part pages append a table of contents and a "next part" link to the
        # main container. Both are navigation, not part text.
        for nav in main.find_all("nav"):
            nav.decompose()
        for link in main.select("a.next"):
            link.decompose()

    if kind == "chapter":
        header = main.find("header")
        if header is not None:
            for heading in header.find_all("h2"):
                # The chapter header repeats the part title as context. The part
                # page already carries it, so drop only that label, not other h2s.
                if re.match(r"^Partie\s+\d+", clean_title(heading.get_text())):
                    heading.decompose()

    for unwanted in main.find_all(["script", "style", "noscript"]):
        unwanted.decompose()

    return main


def format_measure_blocks(main: BeautifulSoup) -> None:
    """Render source callout boxes as Markdown blockquotes.

    The source marks a key measure with ``div.mesure-cle`` containing an
    ``h6`` label and a paragraph. The ``h6`` is a callout label rather than a
    document section, so it becomes bold text inside a blockquote. This makes
    clear that the paragraph belongs to the key measure.
    """

    for block in main.select("div.mesure-cle"):
        label = block.find("h6")
        if label is not None:
            paragraph = main.new_tag("p")
            strong = main.new_tag("strong")
            strong.string = clean_title(label.get_text())
            paragraph.append(strong)
            label.replace_with(paragraph)
        block.name = "blockquote"


def flatten_empty_list_items(main: BeautifulSoup) -> None:
    """Attach lists wrapped in an empty ``<li>`` to the preceding item.

    Some source lists end an item with a lead-in such as ``pour :`` and then put
    the continuation in an empty ``<li>`` that only contains a nested list.
    Converting that literally produces a stray bullet such as ``- - first``.
    The nested list is moved under the preceding item, which is the intended
    hierarchy. If there is no preceding item, the empty wrapper is removed.
    """

    def has_own_content(item) -> bool:
        for child in item.children:
            if isinstance(child, NavigableString):
                if str(child).strip():
                    return True
            elif child.name not in {"ul", "ol"}:
                if child.get_text(strip=True):
                    return True
                if child.name in {"img", "figure", "table", "pre", "code", "blockquote"}:
                    return True
                if child.find(["img", "figure", "table", "pre", "code"]):
                    return True
        return False

    for item in main.find_all("li"):
        nested_lists = item.find_all(["ul", "ol"], recursive=False)
        if not nested_lists or has_own_content(item):
            continue

        previous = item.find_previous_sibling("li")
        if previous is None:
            item.unwrap()
            continue

        for nested in nested_lists:
            previous.append(nested.extract())
        item.decompose()


def preserve_word_spacing(main: BeautifulSoup) -> None:
    """Turn whitespace-only inline elements into real spaces.

    The source uses empty-looking elements such as ``<strong> </strong>`` to
    control layout. Without this, the converter drops the space and glues the
    surrounding words together (for example "Il estun danger").
    """

    for element in main.find_all(["strong", "b", "em", "i", "span", "a"]):
        if element.get_text(strip=True):
            continue
        if element.get_text():
            element.replace_with(" ")


def normalize_text(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    return re.sub(r"\s+", " ", text).strip()


def markdown_plain_text(body: str) -> str:
    """Approximate the visible text of Markdown for a fidelity comparison."""

    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?m)^\s*(?:[-+*]|\d+[.)])\s+", "", text)
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    text = re.sub(r"\\([\\`*_{}\[\]()#+\-.!>|])", r"\1", text)
    text = text.replace("*", "").replace("`", "")
    return normalize_text(text)


def missing_text_blocks(main: BeautifulSoup, body: str) -> list[str]:
    """Return source blocks whose text does not appear in the Markdown.

    This is a guard against silently dropping substantive text, not a
    byte-for-byte comparison: markup such as emphasis and links is ignored.
    """

    visible = markdown_plain_text(body)
    missing = []
    for block in main.find_all(
        ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "th", "figcaption"]
    ):
        text = normalize_text(block.get_text())
        if text and text not in visible:
            missing.append(text)
    return missing


def to_markdown(main: BeautifulSoup) -> str:
    format_measure_blocks(main)
    flatten_empty_list_items(main)
    preserve_word_spacing(main)
    text = markdownify(
        str(main),
        heading_style="ATX",
        bullets="-",
    )
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def chapter_nav_line(
    previous: dict | None, following: dict | None, part_title: str
) -> str:
    """Build the single-line chapter navigation: < previous · ^ part · > next."""

    entries: list[str] = []
    if previous is not None:
        entries.append(f"< [{previous['title']}]({Path(previous['output_path']).name})")
    entries.append(f"^ [{part_title}](index.md)")
    if following is not None:
        entries.append(f"> [{following['title']}]({Path(following['output_path']).name})")
    return " · ".join(entries)


def introduction_nav_line(parts: list[dict], intro_output: str) -> str:
    """Build the navigation block for the introduction page.

    A back-link to the programme index, followed by the list of parts in
    manifest order, so the reader can jump straight to any part.
    """

    intro_dir = Path(intro_output).parent
    lines = ["^ [Sommaire du programme](index.md)", ""]
    for part in parts:
        target = Path(part["output_path"]).relative_to(intro_dir).as_posix()
        lines.append(f"- [{part['title']}]({target})")
    return "\n".join(lines)


def insert_nav(content: str, nav_line: str) -> str:
    """Insert a navigation line at the top and bottom of a page body.

    Idempotent: a navigation line already present is removed first, so the
    result does not depend on how many times the pipeline has run.
    """

    left, right = content.split("\n---\n", 1)
    frontmatter = left[len("---\n") :]
    body = right[1:]
    lead = f"{nav_line}\n\n"
    trail = f"\n\n{nav_line}\n"
    if body.startswith(lead):
        body = body[len(lead) :]
    if body.endswith(trail):
        body = body[: -len(trail)]
    body = body.rstrip("\n")
    return f"---\n{frontmatter}\n---\n\n{nav_line}\n\n{body}\n\n{nav_line}\n"


def render_frontmatter(page: dict, title: str, retrieved_at: str) -> str:
    content_type = page.get("content_type") or {
        "introduction": "programme_introduction",
        "part": "programme_part",
        "chapter": "programme_chapter",
    }[page["kind"]]
    data: dict = {
        "id": page["id"],
        "title": title,
        "document": page.get("document", DOCUMENT),
        "edition": page.get("edition", EDITION),
        "content_type": content_type,
        "language": page.get("language", LANGUAGE),
    }
    if page.get("collection_id"):
        data["collection_id"] = page["collection_id"]
    if page.get("publication_id"):
        data["publication_id"] = page["publication_id"]
    if page["kind"] in {"part", "chapter"}:
        data["part_number"] = page["part_number"]
    if page["kind"] == "chapter":
        data["chapter_number"] = page["chapter_number"]
    data.update(
        {
            "source_url": page["canonical_url"],
            "retrieved_at": retrieved_at,
            "conversion": {
                "method": CONVERSION_METHOD,
                "reviewed": False,
            },
        }
    )
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()


def convert_page(page: dict, html: str, retrieved_at: str) -> ConversionResult:
    """Extract and convert one page without writing anything."""

    main = extract_main(html, page["kind"])
    h1 = main.find("h1")
    if h1 is None:
        raise ConversionError("main content has no <h1> title")

    title = clean_title(h1.get_text())
    warnings: list[str] = []
    manifest_title = clean_title(page["title"])
    if title != manifest_title:
        warnings.append(
            f'page title differs from manifest title: "{title}" != "{manifest_title}"'
        )

    body = to_markdown(main)
    if not body.strip():
        raise ConversionError("converted content is empty")

    missing = missing_text_blocks(main, body)
    if missing:
        snippet = missing[0][:80]
        raise ConversionError(
            f"converted content is missing source text ({len(missing)} block(s)); "
            f"first: {snippet!r}"
        )

    frontmatter = render_frontmatter(page, title, retrieved_at)
    content = f"---\n{frontmatter}\n---\n\n{body}"
    return ConversionResult(content=content, title=title, warnings=tuple(warnings))


def convert_part_page(page: dict, html: str) -> PartContent:
    """Extract a part title and its source introduction paragraph(s)."""

    main = extract_main(html, "part")
    heading = main.find("h2")
    if heading is None:
        raise ConversionError("part content has no <h2> title")

    title = clean_title(heading.get_text())
    warnings: list[str] = []
    manifest_title = clean_title(page["title"])
    if title != manifest_title:
        warnings.append(
            f'page title differs from manifest title: "{title}" != "{manifest_title}"'
        )

    section = main.find("section")
    if section is None:
        raise ConversionError("part content has no <section> introduction")

    intro = to_markdown(section).strip()
    if not intro:
        raise ConversionError("part introduction is empty")

    missing = missing_text_blocks(section, intro)
    if missing:
        snippet = missing[0][:80]
        raise ConversionError(
            f"part introduction is missing source text ({len(missing)} block(s)); "
            f"first: {snippet!r}"
        )

    return PartContent(title=title, intro=intro, warnings=tuple(warnings))


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    tmp.replace(path)


def same_content_ignoring_retrieved_at(first: str, second: str) -> bool:
    """Compare generated pages without treating a new fetch date as content."""

    pattern = re.compile(r"(?m)^retrieved_at:.*$")
    return pattern.sub("retrieved_at: <ignored>", first) == pattern.sub(
        "retrieved_at: <ignored>", second
    )


def _retrieved_at(result, override: str | None) -> str:
    if override:
        return override
    if result.fetched_at:
        return result.fetched_at[:10]
    return datetime.now(timezone.utc).date().isoformat()


def render_report(report: ConversionReport) -> str:
    lines = [
        "# Conversion report",
        "",
        "| Page | Status | Bytes | Warnings |",
        "| --- | --- | ---: | --- |",
    ]
    for page_id, status, size, warnings in report.rows:
        warning_text = "; ".join(warnings) if warnings else ""
        lines.append(f"| `{page_id}` | {status} | {size} | {warning_text} |")

    for title, entries, empty in (
        ("Notes", report.notes, "No notes."),
        ("Errors", report.errors, "No errors."),
    ):
        lines.extend(["", f"## {title}", ""])
        lines.extend(f"- {entry}" for entry in entries) if entries else lines.append(empty)

    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert official book pages to Markdown with frontmatter."
    )
    parser.add_argument("ids", nargs="*", help="manifest page IDs to convert")
    parser.add_argument(
        "--all",
        action="store_true",
        help="convert every introduction and chapter page in the manifest",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"source manifest (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--out-root",
        type=Path,
        default=Path("."),
        help="base directory for output paths (default: current directory)",
    )
    parser.add_argument(
        "--retrieved-at",
        default=None,
        help="override the retrieval date recorded in frontmatter (YYYY-MM-DD)",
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
        help="do not write; fail if generated files are missing or out of date",
    )
    parser.add_argument("--quiet", action="store_true", help="do not print the report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.all and not args.ids:
        print("error: provide page IDs or use --all", file=sys.stderr)
        return 2

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read manifest {args.manifest}: {exc}", file=sys.stderr)
        return 2

    by_id = {page["id"]: page for page in manifest["pages"]}
    report = ConversionReport(rows=[], notes=[], errors=[])

    chapters_by_part: dict[int, list[dict]] = {}
    part_titles: dict[int, str] = {}
    parts: list[dict] = []
    for page in manifest["pages"]:
        if page["kind"] == "chapter":
            chapters_by_part.setdefault(page["part_number"], []).append(page)
        elif page["kind"] == "part":
            parts.append(page)
            if "part_number" in page:
                part_titles[page["part_number"]] = page["title"]

    if args.all:
        selected = [
            page
            for page in manifest["pages"]
            if page["kind"] in {"introduction", "chapter"}
        ]
        for page in manifest["pages"]:
            if page["kind"] == "part":
                report.notes.append(
                    f"skipped part page {page['id']}: generated as a part page later"
                )
    else:
        selected = []
        for page_id in args.ids:
            page = by_id.get(page_id)
            if page is None:
                report.errors.append(f"unknown page ID: {page_id}")
            elif page["kind"] not in {"introduction", "chapter"}:
                report.errors.append(
                    f"unsupported page kind for conversion: {page_id} ({page['kind']})"
                )
            else:
                selected.append(page)

    for page in selected:
        try:
            result = fetch_text(
                page["canonical_url"],
                cache_dir=args.cache_dir,
                refresh=args.refresh,
                offline=args.offline,
            )
        except FetchError as exc:
            report.errors.append(f'{page["id"]}: {exc}')
            continue

        try:
            converted = convert_page(
                page, result.text, _retrieved_at(result, args.retrieved_at)
            )
        except ConversionError as exc:
            report.errors.append(f'{page["id"]}: {exc}')
            continue

        warnings = list(converted.warnings)
        if result.final_url != result.url:
            warnings.append(
                f"final URL differs from canonical URL: {result.final_url}"
            )

        content = converted.content
        if page["kind"] == "chapter":
            part_chapters = chapters_by_part[page["part_number"]]
            index = next(
                i for i, chapter in enumerate(part_chapters) if chapter["id"] == page["id"]
            )
            previous = part_chapters[index - 1] if index > 0 else None
            following = (
                part_chapters[index + 1] if index + 1 < len(part_chapters) else None
            )
            part_title = part_titles.get(
                page["part_number"], f"Partie {page['part_number']}"
            )
            content = insert_nav(
                content, chapter_nav_line(previous, following, part_title)
            )
        elif page["kind"] == "introduction":
            content = insert_nav(
                content, introduction_nav_line(parts, page["output_path"])
            )

        out_path = args.out_root / page["output_path"]
        existing = out_path.read_text(encoding="utf-8") if out_path.is_file() else None
        if existing is not None and same_content_ignoring_retrieved_at(existing, content):
            # Keep the recorded retrieval date stable when only the fetch date
            # changed. The source content itself is identical.
            content = existing

        if args.check:
            if existing is None:
                report.errors.append(f'{page["id"]}: missing output: {out_path}')
                status = "missing"
            elif existing != content:
                report.errors.append(f'{page["id"]}: output out of date: {out_path}')
                status = "stale"
            else:
                status = "current"
        elif existing == content:
            status = "unchanged"
        else:
            atomic_write(out_path, content)
            status = "written"

        report.rows.append(
            (
                page["id"],
                status,
                len(content.encode("utf-8")),
                tuple(warnings),
            )
        )

    output = render_report(report)
    if not args.quiet:
        print(output, end="")

    if report.errors:
        print(f"conversion failed with {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
