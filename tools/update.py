"""Run the full programme-book update pipeline.

The pipeline refreshes the manifest, converts every content page, generates part
pages and navigation, and validates the result. It is safe to run repeatedly:
unchanged files are not rewritten.

Usage::

    python -m tools.update
    python -m tools.update --check     # verify without writing
    python -m tools.update --offline   # use the local source cache only
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from . import convert, discover, generate, validate
from .fetch import DEFAULT_CACHE_DIR

DEFAULT_MANIFEST = Path("manifest.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Refresh, convert, generate, and validate the programme book."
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
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"local source cache (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="ignore the cache and refetch every source",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="read only from the cache; never touch the network",
    )
    parser.add_argument(
        "--skip-discover",
        action="store_true",
        help="use the existing manifest instead of checking the table of contents",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="do not write; fail if the manifest or generated files are out of date",
    )
    parser.add_argument("--quiet", action="store_true", help="do not print step reports")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    common = [
        "--manifest",
        str(args.manifest),
        "--cache-dir",
        str(args.cache_dir),
    ]
    if args.refresh:
        common.append("--refresh")
    if args.offline:
        common.append("--offline")
    if args.quiet:
        common.append("--quiet")

    steps: list[tuple[str, Callable[[list[str]], int], list[str]]] = []
    if not args.skip_discover:
        steps.append(
            (
                "discover",
                discover.main,
                common + (["--check"] if args.check else []),
            )
        )
    steps.append(
        (
            "convert",
            convert.main,
            [
                "--all",
                "--out-root",
                str(args.out_root),
                *common,
                *(["--check"] if args.check else []),
            ],
        )
    )
    steps.append(
        (
            "generate",
            generate.main,
            [
                "--out-root",
                str(args.out_root),
                *common,
                *(["--check"] if args.check else []),
            ],
        )
    )
    validate_args = [
        "--root",
        str(args.out_root),
        "--manifest",
        str(args.manifest),
    ]
    if args.quiet:
        validate_args.append("--quiet")
    steps.append(("validate", validate.main, validate_args))

    for name, run, step_args in steps:
        code = run(step_args)
        if code != 0:
            print(f"update stopped: {name} failed with exit code {code}", file=sys.stderr)
            return code

    print("update check complete" if args.check else "update complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
