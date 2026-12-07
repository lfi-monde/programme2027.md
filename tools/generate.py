"""Generate part pages and book navigation from the manifest.

The manifest is the single source of truth for titles, order, source URLs, and
local paths. This module never scans the output tree to decide what to link.

Usage::

    python -m tools.generate
    python -m tools.generate --check     # fail if generated files are stale
    python -m tools.generate --offline   # read part pages from the cache only
"""

from __future__ import annotations

import argparse
import json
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
PROGRAMME_INDEX = PROGRAMME_DIR / "index.md"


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


def pages_by_kind(manifest: dict, kind: str) -> list[dict]:
    return [page for page in manifest["pages"] if page["kind"] == kind]


def chapters_for(manifest: dict, part_number: int) -> list[dict]:
    return [
        page
        for page in manifest["pages"]
        if page["kind"] == "chapter" and page["part_number"] == part_number
    ]


def part_directory(part: dict) -> Path:
    return Path(part["output_path"]).parent


def chapter_link(chapter: dict) -> str:
    return f'[{chapter["title"]}]({Path(chapter["output_path"]).name})'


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
            "- [Sommaire du programme](../index.md)",
            f"- [Source officielle]({part['canonical_url']})",
            "",
            "Les textes des chapitres sont transcrits depuis le livre officiel en ligne.",
            "",
        ]
    )
    return "\n".join(lines)


def programme_index_content(manifest: dict) -> str:
    introduction = pages_by_kind(manifest, "introduction")[0]
    parts = pages_by_kind(manifest, "part")
    lines = [
        "# L’Avenir en commun — Programme 2027",
        "",
        "Sommaire du livre officiel converti en Markdown.",
        "",
        "## Introduction",
        "",
        f"- [{introduction['title']}](introduction.md)",
        "",
        "## Parties",
        "",
    ]
    for number, part in enumerate(parts, start=1):
        directory = part_directory(part).name
        lines.append(f"{number}. [{part['title']}]({directory}/index.md)")
        for chapter in chapters_for(manifest, part["part_number"]):
            name = Path(chapter["output_path"]).name
            lines.append(f"   - [{chapter['title']}]({directory}/{name})")
    lines.extend([""])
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
        description="Generate part pages and book navigation."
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
    parts = pages_by_kind(manifest, "part")
    introduction = pages_by_kind(manifest, "introduction")
    if not introduction:
        report.errors.append("manifest has no introduction page")

    for part in parts:
        chapters = chapters_for(manifest, part["part_number"])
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

    if introduction:
        _write(
            args.out_root / PROGRAMME_INDEX,
            programme_index_content(manifest),
            check=args.check,
            report=report,
            label=str(PROGRAMME_INDEX),
        )

    if not args.quiet:
        print(render_report(report), end="")

    if report.errors:
        print(f"generation failed with {len(report.errors)} error(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
