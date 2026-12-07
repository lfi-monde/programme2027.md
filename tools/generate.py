"""Generate publication pages and corpus navigation from the manifest.

The manifest is the single source of truth for collections, publications,
titles, order, source URLs, and local paths. This module never scans the
output tree to decide what to link.

Usage::

    python -m tools.generate
    python -m tools.generate --check     # fail if generated files are stale
    python -m tools.generate --offline   # read part pages from the cache only
"""

from __future__ import annotations

import argparse
import json
import posixpath
import sys
from dataclasses import dataclass
from pathlib import Path

from .convert import (
    DEFAULT_MANIFEST,
    ConversionError,
    PartContent,
    atomic_write,
    convert_part_page,
    render_frontmatter,
    same_content_ignoring_retrieved_at,
)
from .fetch import DEFAULT_CACHE_DIR, FetchError, fetch_text

PROGRAMME_DIR = Path("programme")
PROGRAMME_README = PROGRAMME_DIR / "README.md"
PROGRAMME_INDEX = PROGRAMME_DIR / "index.md"
ROOT_README = Path("README.md")
SITEMAP_BEGIN = "<!-- BEGIN GENERATED SITEMAP -->"
SITEMAP_END = "<!-- END GENERATED SITEMAP -->"


@dataclass
class GenerateReport:
    rows: list[tuple[str, str, int]]
    warnings: list[str]
    errors: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def ordered(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda item: item.get("order", 0))


def collections(manifest: dict) -> list[dict]:
    return ordered(manifest.get("collections", []))


def publications(manifest: dict, collection_id: str | None = None) -> list[dict]:
    items = manifest.get("publications", [])
    if collection_id is not None:
        items = [item for item in items if item["collection_id"] == collection_id]
    return ordered(items)


def pages_by_kind(
    manifest: dict, kind: str, publication_id: str | None = None
) -> list[dict]:
    pages = manifest["pages"]
    if publication_id is not None:
        pages = [page for page in pages if page.get("publication_id") == publication_id]
    return [page for page in pages if page["kind"] == kind]


def chapters_for(
    manifest: dict, part_number: int, publication_id: str | None = None
) -> list[dict]:
    pages = manifest["pages"]
    if publication_id is not None:
        pages = [page for page in pages if page.get("publication_id") == publication_id]
    return [
        page
        for page in pages
        if page["kind"] == "chapter" and page["part_number"] == part_number
    ]


def part_directory(part: dict) -> Path:
    return Path(part["output_path"]).parent


def chapter_link(chapter: dict) -> str:
    return f'[{chapter["title"]}]({Path(chapter["output_path"]).name})'


def pages_for_publication(manifest: dict, publication: dict) -> list[dict]:
    return ordered(
        [
            page
            for page in manifest["pages"]
            if page.get("publication_id") == publication["id"]
        ]
    )


def link_from(base_dir: str, target: str) -> str:
    """Return a POSIX relative link from a directory to a target path."""

    return posixpath.relpath(target, base_dir or ".")


def page_link(page: dict, base_dir: str) -> str:
    return f'[{page["title"]}]({link_from(base_dir, page["output_path"])})'


def content_tree(manifest: dict, publication: dict) -> list[tuple[str, dict, list[dict]]]:
    """Group a publication's pages into source order.

    Each item is ``(kind, page, chapters)`` where ``kind`` is ``"part"`` or
    ``"page"``. Chapters are listed under their part and not repeated at the
    top level.
    """

    pages = pages_for_publication(manifest, publication)
    tree: list[tuple[str, dict, list[dict]]] = []
    for page in pages:
        kind = page["kind"]
        if kind == "chapter":
            continue
        if kind == "part":
            chapters = [
                chapter
                for chapter in pages
                if chapter["kind"] == "chapter"
                and chapter.get("part_number") == page.get("part_number")
            ]
            tree.append(("part", page, chapters))
        else:
            tree.append(("page", page, []))
    return tree


def tree_lines(
    manifest: dict, publication: dict, base_dir: str, *, indent: str = ""
) -> list[str]:
    lines: list[str] = []
    for kind, page, chapters in content_tree(manifest, publication):
        lines.append(f"{indent}- {page_link(page, base_dir)}")
        if kind == "part":
            for chapter in chapters:
                lines.append(f"{indent}  - {page_link(chapter, base_dir)}")
    return lines


def publication_detail_lines(
    manifest: dict,
    publication: dict,
    base_dir: str,
    *,
    include_collection_link: bool = True,
) -> list[str]:
    collection = next(
        item for item in manifest["collections"] if item["id"] == publication["collection_id"]
    )
    lines: list[str] = []
    if include_collection_link:
        target = f'{collection["output_path"]}/README.md'
        lines.append(
            f'- Collection : [{collection["title"]}]({link_from(base_dir, target)})'
        )
    else:
        lines.append(f'- Collection : {collection["title"]}')
    lines.append(f'- Source officielle : <{publication["source_url"]}>')
    lines.append(f'- Format source : {publication["source_format"]}')
    lines.append(f'- Type de document : {publication["document_type"]}')
    if publication.get("edition"):
        lines.append(f'- Édition : {publication["edition"]}')
    if publication.get("language"):
        lines.append(f'- Langue : {publication["language"]}')
    lines.append(
        f'- Fichiers de contenu : {len(pages_for_publication(manifest, publication))}'
    )
    return lines


def publication_readme_content(manifest: dict, publication: dict) -> str:
    base = publication["output_path"]
    lines = [
        f'# {publication["title"]}',
        "",
        "Publication officielle convertie en Markdown.",
        "",
        *publication_detail_lines(manifest, publication, base),
        "",
        "## Lire",
        "",
        f'- [Sommaire]({link_from(base, base + "/index.md")})',
    ]
    introductions = [
        page
        for page in pages_for_publication(manifest, publication)
        if page["kind"] == "introduction"
    ]
    if introductions:
        lines.append(f'- [Commencer par l’introduction]({link_from(base, introductions[0]["output_path"])})')

    parts = [
        page
        for page in pages_for_publication(manifest, publication)
        if page["kind"] == "part"
    ]
    lines.extend(["", "## Contenu", ""])
    if parts:
        lines.extend(
            f'- {page_link(part, base)}' for part in parts
        )
    else:
        lines.append("Aucune section convertie pour cette publication.")

    lines.extend(
        [
            "",
            "## Navigation",
            "",
            f'- [Toutes les collections]({link_from(base, "programme/README.md")})',
            f'- [Index du corpus]({link_from(base, "programme/index.md")})',
            "",
        ]
    )
    return "\n".join(lines)


def publication_index_content(manifest: dict, publication: dict) -> str:
    base = publication["output_path"]
    lines = [
        f'# Sommaire — {publication["title"]}',
        "",
        f'Source officielle : <{publication["source_url"]}>',
        "",
        "## Contenu",
        "",
    ]
    content = tree_lines(manifest, publication, base)
    if content:
        lines.extend(content)
    else:
        lines.append("Aucun contenu converti pour cette publication.")
    lines.extend(
        [
            "",
            "## Navigation",
            "",
            f'- [Présentation de la publication]({link_from(base, base + "/README.md")})',
            f'- [Toutes les collections]({link_from(base, "programme/README.md")})',
            f'- [Index du corpus]({link_from(base, "programme/index.md")})',
            "",
        ]
    )
    return "\n".join(lines)


def collection_readme_content(manifest: dict, collection: dict) -> str:
    base = collection["output_path"]
    items = publications(manifest, collection["id"])
    lines = [
        f'# {collection["title"]}',
        "",
        collection.get("description", ""),
        "",
    ]

    if len(items) == 1 and items[0]["output_path"] == base:
        publication = items[0]
        lines.extend(
            [
                f'## {publication["title"]}',
                "",
                *publication_detail_lines(
                    manifest,
                    publication,
                    base,
                    include_collection_link=False,
                ),
                "",
                "## Lire",
                "",
                f'- [Sommaire]({link_from(base, base + "/index.md")})',
            ]
        )
        introductions = [
            page
            for page in pages_for_publication(manifest, publication)
            if page["kind"] == "introduction"
        ]
        if introductions:
            lines.append(
                f'- [Commencer par l’introduction]'
                f'({link_from(base, introductions[0]["output_path"])})'
            )
        lines.extend(["", "## Contenu", ""])
        parts = [
            page
            for page in pages_for_publication(manifest, publication)
            if page["kind"] == "part"
        ]
        if parts:
            lines.extend(f'- {page_link(part, base)}' for part in parts)
        else:
            lines.append("Aucune section convertie pour cette publication.")
    else:
        lines.extend(["## Publications", ""])
        if items:
            for publication in items:
                target = f'{publication["output_path"]}/README.md'
                lines.append(
                    f'- [{publication["title"]}]({link_from(base, target)})'
                )
        else:
            lines.append("Aucune publication inventoriée pour cette collection.")

    lines.extend(
        [
            "",
            "## Navigation",
            "",
            f'- [Toutes les collections]({link_from(base, "programme/README.md")})',
            f'- [Index du corpus]({link_from(base, "programme/index.md")})',
            "",
        ]
    )
    return "\n".join(lines)


def collection_index_content(manifest: dict, collection: dict) -> str:
    base = collection["output_path"]
    items = publications(manifest, collection["id"])
    lines = [
        f'# Index — {collection["title"]}',
        "",
        collection.get("description", ""),
        "",
    ]

    if len(items) == 1 and items[0]["output_path"] == base:
        publication = items[0]
        lines.extend([f'## {publication["title"]}', "", "### Contenu", ""])
        lines.extend(tree_lines(manifest, publication, base))
        if not pages_for_publication(manifest, publication):
            lines.append("Aucun contenu converti pour cette publication.")
    else:
        lines.extend(["## Publications", ""])
        if items:
            for publication in items:
                target = f'{publication["output_path"]}/index.md'
                count = len(pages_for_publication(manifest, publication))
                lines.append(
                    f'- [{publication["title"]}]({link_from(base, target)}) '
                    f'({count} fichier(s) de contenu)'
                )
        else:
            lines.append("Aucune publication inventoriée pour cette collection.")

    lines.extend(
        [
            "",
            "## Navigation",
            "",
            f'- [Présentation de la collection]({link_from(base, base + "/README.md")})',
            f'- [Toutes les collections]({link_from(base, "programme/README.md")})',
            f'- [Index du corpus]({link_from(base, "programme/index.md")})',
            "",
        ]
    )
    return "\n".join(lines)


def programme_readme_content(manifest: dict) -> str:
    lines = [
        "# Programme 2027 — corpus",
        "",
        "Corpus Markdown des publications officielles liées au programme 2027 de LFI.",
        "",
        "## Collections",
        "",
    ]
    for collection in collections(manifest):
        target = f'{collection["output_path"]}/README.md'
        lines.append(
            f'- [{collection["title"]}]({link_from("programme", target)}) — '
            f'{collection.get("description", "")}'
        )
    lines.extend(["", "## Navigation", "", "- [Index du corpus](index.md)", ""])
    return "\n".join(lines)


def programme_index_content(manifest: dict) -> str:
    lines = [
        "# Index du corpus",
        "",
        "Index des collections et publications du corpus 2027.",
        "",
    ]
    for collection in collections(manifest):
        collection_readme = f"{collection['output_path']}/README.md"
        collection_index = f"{collection['output_path']}/index.md"
        lines.extend(
            [
                f'## {collection["title"]}',
                "",
                f'- [Présentation de la collection]'
                f'({link_from("programme", collection_readme)})',
                f'- [Index de la collection]'
                f'({link_from("programme", collection_index)})',
            ]
        )
        items = publications(manifest, collection["id"])
        if items:
            for publication in items:
                target = f"{publication['output_path']}/index.md"
                lines.append(
                    f'  - [{publication["title"]}]'
                    f'({link_from("programme", target)})'
                )
        else:
            lines.append("  - Aucune publication inventoriée.")
        lines.append("")
    return "\n".join(lines)


def root_sitemap_content(manifest: dict) -> str:
    lines = ["## Collections", ""]
    for collection in collections(manifest):
        readme = f'{collection["output_path"]}/README.md'
        index = f'{collection["output_path"]}/index.md'
        lines.append(
            f'- [{collection["title"]}]({link_from(".", readme)}) · '
            f'[index]({link_from(".", index)}) — '
            f'{collection.get("description", "")}'
        )

    lines.extend(["", "## Complete document index", ""])
    for collection in collections(manifest):
        lines.extend([f'### {collection["title"]}', ""])
        items = publications(manifest, collection["id"])
        if not items:
            lines.extend(["_No publications inventoried yet._", ""])
            continue
        for publication in items:
            lines.extend([f'#### {publication["title"]}', ""])
            if publication["output_path"] != collection["output_path"]:
                readme = f'{publication["output_path"]}/README.md'
                index = f'{publication["output_path"]}/index.md'
                lines.extend(
                    [
                        f'- [Présentation de la publication]'
                        f'({link_from(".", readme)}) · '
                        f'[Sommaire]({link_from(".", index)})',
                        "",
                    ]
                )
            tree = tree_lines(manifest, publication, ".")
            if tree:
                lines.extend(tree)
            else:
                lines.append("_No content files yet._")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def replace_sitemap(existing: str, generated: str) -> str:
    begin = existing.find(SITEMAP_BEGIN)
    end = existing.find(SITEMAP_END)
    if begin == -1 or end == -1 or end < begin:
        raise ValueError(
            "README.md must contain the generated sitemap markers "
            f"{SITEMAP_BEGIN!r} and {SITEMAP_END!r}"
        )
    prefix = existing[: begin + len(SITEMAP_BEGIN)]
    suffix = existing[end:]
    return f"{prefix}\n{generated.rstrip()}\n{suffix}"


def part_readme_content(
    part: dict, content: PartContent, chapters: list[dict], retrieved_at: str
) -> str:
    frontmatter = render_frontmatter(part, content.title, retrieved_at)
    lines = [
        f"---\n{frontmatter}\n---",
        "",
        f"# {content.title}",
        "",
        content.intro.strip(),
        "",
        "## Chapitres",
        "",
    ]
    lines.extend(f"- {chapter_link(chapter)}" for chapter in chapters)
    lines.extend(
        [
            "",
            "## Navigation",
            "",
            "- [Sommaire de la publication](../index.md)",
            "- [Présentation de la publication](../README.md)",
            "- [Toutes les collections](../../README.md)",
            f"- [Source officielle]({part['canonical_url']})",
            "",
            "Les textes des chapitres sont transcrits depuis le livre officiel en ligne.",
            "",
        ]
    )
    return "\n".join(lines)


def _write(
    path: Path,
    content: str,
    *,
    check: bool,
    report: GenerateReport,
    label: str,
    keep_retrieved_at: bool = False,
) -> None:
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    if existing is not None and keep_retrieved_at:
        if same_content_ignoring_retrieved_at(existing, content):
            content = existing

    if check:
        if existing is None:
            report.errors.append(f"{label}: missing output: {path}")
            status = "missing"
        elif existing != content:
            report.errors.append(f"{label}: output out of date: {path}")
            status = "stale"
        else:
            status = "current"
    elif existing == content:
        status = "unchanged"
    else:
        atomic_write(path, content)
        status = "written"

    report.rows.append((label, status, len(content.encode("utf-8"))))


def render_report(report: GenerateReport) -> str:
    lines = [
        "# Generation report",
        "",
        "| Output | Status | Bytes |",
        "| --- | --- | ---: |",
    ]
    lines.extend(
        f"| `{label}` | {status} | {size} |"
        for label, status, size in report.rows
    )
    lines.extend(["", "## Warnings", ""])
    if report.warnings:
        lines.extend(f"- {warning}" for warning in report.warnings)
    else:
        lines.append("No warnings.")
    lines.extend(["", "## Errors", ""])
    if report.errors:
        lines.extend(f"- {error}" for error in report.errors)
    else:
        lines.append("No errors.")
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate publication pages and corpus navigation."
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
        help="base directory for generated files (default: current directory)",
    )
    parser.add_argument(
        "--retrieved-at",
        default=None,
        help="override the retrieval date recorded in part frontmatter (YYYY-MM-DD)",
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
        help="ignore the cache and refetch part pages",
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

    try:
        manifest = load_manifest(args.manifest)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read manifest {args.manifest}: {exc}", file=sys.stderr)
        return 2

    report = GenerateReport(rows=[], warnings=[], errors=[])

    for part in pages_by_kind(manifest, "part"):
        chapters = chapters_for(
            manifest, part["part_number"], publication_id=part["publication_id"]
        )
        try:
            result = fetch_text(
                part["canonical_url"],
                cache_dir=args.cache_dir,
                refresh=args.refresh,
                offline=args.offline,
            )
        except FetchError as exc:
            report.errors.append(f'{part["id"]}: {exc}')
            continue

        retrieved_at = args.retrieved_at or (
            result.fetched_at[:10] if result.fetched_at else ""
        )
        if not retrieved_at:
            report.errors.append(f'{part["id"]}: source has no retrieval date')
            continue

        try:
            content = convert_part_page(part, result.text)
        except ConversionError as exc:
            report.errors.append(f'{part["id"]}: {exc}')
            continue

        report.warnings.extend(f'{part["id"]}: {warning}' for warning in content.warnings)
        if result.final_url != result.url:
            report.warnings.append(
                f'{part["id"]}: final URL differs from canonical URL: '
                f"{result.final_url}"
            )

        _write(
            args.out_root / part["output_path"],
            part_readme_content(part, content, chapters, retrieved_at),
            check=args.check,
            report=report,
            label=part["output_path"],
            keep_retrieved_at=True,
        )

    for collection in collections(manifest):
        _write(
            args.out_root / collection["output_path"] / "README.md",
            collection_readme_content(manifest, collection),
            check=args.check,
            report=report,
            label=f'{collection["output_path"]}/README.md',
        )
        _write(
            args.out_root / collection["output_path"] / "index.md",
            collection_index_content(manifest, collection),
            check=args.check,
            report=report,
            label=f'{collection["output_path"]}/index.md',
        )
        items = publications(manifest, collection["id"])
        for publication in items:
            if publication["output_path"] == collection["output_path"]:
                continue
            _write(
                args.out_root / publication["output_path"] / "README.md",
                publication_readme_content(manifest, publication),
                check=args.check,
                report=report,
                label=f'{publication["output_path"]}/README.md',
            )
            _write(
                args.out_root / publication["output_path"] / "index.md",
                publication_index_content(manifest, publication),
                check=args.check,
                report=report,
                label=f'{publication["output_path"]}/index.md',
            )

    _write(
        args.out_root / PROGRAMME_README,
        programme_readme_content(manifest),
        check=args.check,
        report=report,
        label=str(PROGRAMME_README),
    )
    _write(
        args.out_root / PROGRAMME_INDEX,
        programme_index_content(manifest),
        check=args.check,
        report=report,
        label=str(PROGRAMME_INDEX),
    )

    readme_path = args.out_root / ROOT_README
    try:
        existing_readme = readme_path.read_text(encoding="utf-8")
        sitemap = root_sitemap_content(manifest)
        readme = replace_sitemap(existing_readme, sitemap)
    except (OSError, ValueError) as exc:
        report.errors.append(f"{ROOT_README}: {exc}")
    else:
        _write(
            readme_path,
            readme,
            check=args.check,
            report=report,
            label=str(ROOT_README),
        )

    if not args.quiet:
        print(render_report(report), end="")

    if report.errors:
        print(f"generation failed with {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
