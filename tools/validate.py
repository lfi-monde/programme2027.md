"""Validate the generated Markdown tree against the manifest.

Usage::

    python -m tools.validate
    python -m tools.validate --quiet
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .convert import clean_title
from .discover import validate_manifest
from .generate import (
    PROGRAMME_DIR,
    PROGRAMME_INDEX,
    PROGRAMME_README,
    ROOT_README,
    SITEMAP_BEGIN,
    SITEMAP_END,
    chapters_for,
    collections,
    pages_by_kind,
    pages_for_publication,
    part_directory,
    publications,
)

DEFAULT_MANIFEST = Path("manifest.json")

CONTENT_TYPES = {
    "introduction": "programme_introduction",
    "part": "programme_part",
    "chapter": "programme_chapter",
}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
CHROME_MARKERS = (
    "Retour en haut",
    "Newsletter",
    "Cookies",
    "Tous droits réservés",
    "Navigation du site",
    "Abonnez-vous",
)
RAW_CHROME_TAGS = re.compile(
    r"<(script|style|nav|iframe|form|footer|header)\b", re.IGNORECASE
)


@dataclass
class ValidationReport:
    rows: list[tuple[str, str]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("missing YAML frontmatter")
    try:
        _, frontmatter, body = text.split("---\n", 2)
    except ValueError as exc:
        raise ValueError("unterminated YAML frontmatter") from exc
    data = yaml.safe_load(frontmatter)
    if not isinstance(data, dict):
        raise ValueError("frontmatter is not a mapping")
    return data, body


def markdown_links(text: str) -> list[str]:
    return [match.group(1) for match in LINK_RE.finditer(text)]


def local_target(source: Path, target: str) -> Path | None:
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return None
    target = target.split("#", 1)[0].split("?", 1)[0]
    if not target:
        return None
    path = Path(target)
    if path.is_absolute():
        return path
    return source.parent / path


def check_links(root: Path, report: ValidationReport) -> None:
    root = root.resolve()
    files = sorted((root / PROGRAMME_DIR).rglob("*.md"))
    root_readme = root / ROOT_README
    if root_readme.is_file():
        files.append(root_readme)

    for source in files:
        text = source.read_text(encoding="utf-8")
        for target in markdown_links(text):
            resolved = local_target(source, target)
            if resolved is None:
                continue
            resolved = resolved.resolve()
            if not resolved.is_relative_to(root):
                report.errors.append(
                    f"{source.relative_to(root)}: link leaves the repository: {target}"
                )
            elif not resolved.exists():
                report.errors.append(
                    f"{source.relative_to(root)}: broken local link: {target}"
                )


def check_page(
    page: dict, manifest: dict, root: Path, report: ValidationReport
) -> None:
    path = root / page["output_path"]
    label = page["id"]
    if not path.is_file():
        report.errors.append(f"{label}: missing output file: {page['output_path']}")
        report.rows.append((label, "missing"))
        return

    try:
        frontmatter, body = split_frontmatter(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, yaml.YAMLError) as exc:
        report.errors.append(f"{label}: invalid frontmatter: {exc}")
        report.rows.append((label, "invalid"))
        return

    publication = next(
        (
            item
            for item in manifest.get("publications", [])
            if item["id"] == page.get("publication_id")
        ),
        None,
    )
    expected = {
        "id": page["id"],
        "source_url": page["canonical_url"],
        "content_type": page.get("content_type") or CONTENT_TYPES.get(page["kind"]),
        "collection_id": page.get("collection_id"),
        "publication_id": page.get("publication_id"),
    }
    if publication is not None:
        expected.update(
            {
                "document": publication.get("document", publication["title"]),
                "edition": publication.get("edition"),
                "language": publication.get("language"),
            }
        )
    for key, value in expected.items():
        if value is not None and frontmatter.get(key) != value:
            report.errors.append(
                f"{label}: frontmatter {key} is {frontmatter.get(key)!r}, "
                f"expected {value!r}"
            )

    if page["kind"] in {"part", "chapter"}:
        if frontmatter.get("part_number") != page["part_number"]:
            report.errors.append(
                f"{label}: frontmatter part_number does not match the manifest"
            )
    if page["kind"] == "chapter":
        if frontmatter.get("chapter_number") != page["chapter_number"]:
            report.errors.append(
                f"{label}: frontmatter chapter_number does not match the manifest"
            )
    if page["kind"] == "section":
        if frontmatter.get("section_number") != page["section_number"]:
            report.errors.append(
                f"{label}: frontmatter section_number does not match the manifest"
            )

    conversion = frontmatter.get("conversion")
    if not isinstance(conversion, dict):
        report.errors.append(f"{label}: frontmatter conversion block is missing")
    else:
        if conversion.get("method") != "html-to-markdown":
            report.errors.append(f"{label}: unexpected conversion method")
        if conversion.get("reviewed") is not False:
            report.errors.append(f"{label}: conversion.reviewed must be false")

    retrieved_at = frontmatter.get("retrieved_at")
    if not isinstance(retrieved_at, str) or not DATE_RE.match(retrieved_at):
        report.errors.append(f"{label}: retrieved_at is not a YYYY-MM-DD date")

    title = frontmatter.get("title")
    if not isinstance(title, str) or not title.strip():
        report.errors.append(f"{label}: frontmatter title is missing")
    elif page["kind"] != "introduction" and clean_title(title) != clean_title(
        page["title"]
    ):
        report.warnings.append(
            f"{label}: page title differs from manifest title: "
            f"{clean_title(title)!r} != {clean_title(page['title'])!r}"
        )

    headings = [
        (len(match.group(1)), match.group(2).strip())
        for match in (HEADING_RE.match(line) for line in body.splitlines())
        if match
    ]
    h1s = [text for level, text in headings if level == 1]
    if len(h1s) != 1:
        report.errors.append(f"{label}: expected exactly one level-1 heading, found {len(h1s)}")
    elif isinstance(title, str) and clean_title(h1s[0]) != clean_title(title):
        report.errors.append(f"{label}: level-1 heading does not match frontmatter title")
    # A source section may be a flat run of paragraphs under its H2; the page's
    # own H1 is then the only heading. Book chapters are expected to nest.
    if page["kind"] != "section" and not any(level > 1 for level, _ in headings):
        report.errors.append(f"{label}: no heading below level 1")

    stripped = body.strip()
    if len(stripped) < 100:
        report.errors.append(f"{label}: body is suspiciously short ({len(stripped)} chars)")
    elif page["kind"] == "chapter" and len(stripped) < 500:
        report.warnings.append(
            f"{label}: chapter body is short ({len(stripped)} chars); review the source"
        )

    for marker in CHROME_MARKERS:
        if marker.casefold() in body.casefold():
            report.errors.append(f"{label}: page contains page chrome marker: {marker!r}")
    if RAW_CHROME_TAGS.search(body):
        report.errors.append(f"{label}: page contains a raw navigation/script tag")

    if page["kind"] == "part":
        part_chapters = chapters_for(
            manifest,
            page["part_number"],
            publication_id=page["publication_id"],
        )
        chapter_names = {
            Path(chapter["output_path"]).name for chapter in part_chapters
        }
        linked = [Path(target).name for target in markdown_links(body)]
        missing = sorted(chapter_names - set(linked))
        if missing:
            report.errors.append(
                f"{label}: part index does not link to chapter(s): {', '.join(missing)}"
            )
        expected_order = [Path(chapter["output_path"]).name for chapter in part_chapters]
        actual_order = [name for name in linked if name in chapter_names]
        if actual_order != expected_order:
            report.errors.append(
                f"{label}: chapter order does not match the manifest"
            )

    report.rows.append((label, "ok"))


def expected_navigation_files(manifest: dict) -> set[str]:
    expected = {str(PROGRAMME_README), str(PROGRAMME_INDEX)}
    for collection in collections(manifest):
        base = collection["output_path"]
        expected.add(f"{base}/README.md")
        expected.add(f"{base}/index.md")
        for publication in publications(manifest, collection["id"]):
            if publication["output_path"] == base:
                continue
            expected.add(f'{publication["output_path"]}/README.md')
            expected.add(f'{publication["output_path"]}/index.md')
    return expected


def page_targets_from(base_dir: str, pages: list[dict]) -> list[str]:
    return [posixpath.relpath(page["output_path"], base_dir) for page in pages]


def check_navigation(manifest: dict, root: Path, report: ValidationReport) -> None:
    expected_files = expected_navigation_files(manifest)
    for relative in sorted(expected_files):
        if not (root / relative).is_file():
            report.errors.append(f"missing generated navigation file: {relative}")

    programme_index = root / PROGRAMME_INDEX
    if programme_index.is_file():
        targets = set(markdown_links(programme_index.read_text(encoding="utf-8")))
        for collection in collections(manifest):
            target = posixpath.relpath(
                f'{collection["output_path"]}/index.md', "programme"
            )
            if target not in targets:
                report.errors.append(
                    f"programme index does not link to collection {collection['id']}: "
                    f"{target}"
                )

    programme_readme = root / PROGRAMME_README
    if programme_readme.is_file():
        targets = set(markdown_links(programme_readme.read_text(encoding="utf-8")))
        for collection in collections(manifest):
            target = posixpath.relpath(
                f'{collection["output_path"]}/README.md', "programme"
            )
            if target not in targets:
                report.errors.append(
                    f"programme README does not link to collection {collection['id']}: "
                    f"{target}"
                )

    for collection in collections(manifest):
        collection_index = root / collection["output_path"] / "index.md"
        if not collection_index.is_file():
            continue
        base = collection["output_path"]
        targets = set(markdown_links(collection_index.read_text(encoding="utf-8")))
        items = publications(manifest, collection["id"])
        combined = len(items) == 1 and items[0]["output_path"] == base
        if combined:
            publication = items[0]
            for target in page_targets_from(
                base, pages_for_publication(manifest, publication)
            ):
                if target not in targets:
                    report.errors.append(
                        f"collection index does not link to content: {target}"
                    )
        else:
            for publication in items:
                full_target = f'{publication["output_path"]}/index.md'
                target = posixpath.relpath(full_target, base)
                if target not in targets:
                    report.errors.append(
                        f'collection index does not link to publication '
                        f'{publication["id"]}: {target}'
                    )

    for publication in manifest.get("publications", []):
        collection = next(
            (
                item
                for item in manifest["collections"]
                if item["id"] == publication["collection_id"]
            ),
            None,
        )
        if collection is None or publication["output_path"] == collection["output_path"]:
            continue
        index_path = root / publication["output_path"] / "index.md"
        if not index_path.is_file():
            continue
        targets = set(markdown_links(index_path.read_text(encoding="utf-8")))
        for target in page_targets_from(
            publication["output_path"],
            pages_for_publication(manifest, publication),
        ):
            if target not in targets:
                report.errors.append(
                    f'publication index does not link to content: {target}'
                )

    readme_path = root / ROOT_README
    if not readme_path.is_file():
        report.errors.append(f"missing root README: {ROOT_README}")
        return
    readme = readme_path.read_text(encoding="utf-8")
    begin = readme.find(SITEMAP_BEGIN)
    end = readme.find(SITEMAP_END)
    if begin == -1 or end == -1 or end < begin:
        report.errors.append(
            "root README is missing the generated sitemap markers"
        )
        return
    sitemap = readme[begin + len(SITEMAP_BEGIN) : end]
    targets = markdown_links(sitemap)
    target_counts: dict[str, int] = {}
    for target in targets:
        target_counts[target] = target_counts.get(target, 0) + 1

    for collection in collections(manifest):
        target = f'{collection["output_path"]}/README.md'
        if target_counts.get(target, 0) != 1:
            report.errors.append(
                f"root sitemap must link collection {collection['id']} exactly once: "
                f"{target}"
            )

    for page in manifest["pages"]:
        target = posixpath.relpath(page["output_path"], ".")
        if target_counts.get(target, 0) != 1:
            report.errors.append(
                f"root sitemap must link content {page['id']} exactly once: {target}"
            )


def check_unexpected_files(manifest: dict, root: Path, report: ValidationReport) -> None:
    expected = {
        page["output_path"] for page in manifest["pages"]
    } | expected_navigation_files(manifest)
    actual = {
        path.relative_to(root).as_posix()
        for path in (root / PROGRAMME_DIR).rglob("*.md")
    }
    for relative in sorted(actual - expected):
        report.errors.append(f"unexpected Markdown file: {relative}")


def validate_tree(manifest: dict, root: Path = Path(".")) -> ValidationReport:
    report = ValidationReport()
    manifest_report = validate_manifest(manifest)
    report.errors.extend(manifest_report.errors)
    report.warnings.extend(manifest_report.warnings)
    report.notes.extend(manifest_report.notes)

    for page in manifest["pages"]:
        check_page(page, manifest, root, report)

    check_navigation(manifest, root, report)
    check_unexpected_files(manifest, root, report)
    check_links(root, report)
    return report


def render_report(report: ValidationReport) -> str:
    lines = [
        "# Validation report",
        "",
        "| Page | Status |",
        "| --- | --- |",
    ]
    lines.extend(f"| `{label}` | {status} |" for label, status in report.rows)

    for title, entries, empty in (
        ("Notes", report.notes, "No notes."),
        ("Errors", report.errors, "No errors."),
        ("Warnings", report.warnings, "No warnings."),
    ):
        lines.extend(["", f"## {title}", ""])
        if entries:
            lines.extend(f"- {entry}" for entry in entries)
        else:
            lines.append(empty)

    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate the generated Markdown tree.")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"source manifest (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="repository root containing the generated files (default: current directory)",
    )
    parser.add_argument("--quiet", action="store_true", help="do not print the report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read manifest {args.manifest}: {exc}", file=sys.stderr)
        return 2

    report = validate_tree(manifest, args.root)
    if not args.quiet:
        print(render_report(report), end="")

    if report.errors:
        print(f"validation failed with {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
