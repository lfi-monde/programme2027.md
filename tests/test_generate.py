from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools import generate

PART_HTML = """<!doctype html>
<html lang="fr">
<body>
<main class="partie une-partie">
<h2>Partie 1 – Une partie</h2>
<section><p>Introduction de la partie.</p></section>
<nav class="tdm"><div class="chapitre"><h2><a href="/chapitre1">Chapitre 1</a></h2></div></nav>
<a class="next" href="/partie-2">Partie suivante</a>
</main>
</body>
</html>
"""


def manifest() -> dict:
    return {
        "pages": [
            {
                "id": "lfi-2027-book-introduction",
                "kind": "introduction",
                "title": "Introduction",
                "canonical_url": "https://melenchon2027.fr/programme/livre/introduction",
                "output_path": "programme/introduction.md",
                "order": 1,
            },
            {
                "id": "lfi-2027-book-part-01",
                "kind": "part",
                "title": "Partie 1 – Une partie",
                "part_number": 1,
                "canonical_url": "https://melenchon2027.fr/programme/livre/une-partie",
                "output_path": "programme/01-une-partie/index.md",
                "order": 2,
            },
            {
                "id": "lfi-2027-book-part-01-chapter-01",
                "kind": "chapter",
                "title": "Chapitre 1 : Premier",
                "part_number": 1,
                "chapter_number": 1,
                "canonical_url": (
                    "https://melenchon2027.fr/programme/livre/une-partie/chapitre1"
                ),
                "output_path": "programme/01-une-partie/01-premier.md",
                "order": 3,
            },
            {
                "id": "lfi-2027-book-part-01-chapter-02",
                "kind": "chapter",
                "title": "Chapitre 2 : Deuxième",
                "part_number": 1,
                "chapter_number": 2,
                "canonical_url": (
                    "https://melenchon2027.fr/programme/livre/une-partie/chapitre2"
                ),
                "output_path": "programme/01-une-partie/02-deuxieme.md",
                "order": 4,
            },
        ]
    }


class FakeResult:
    url = "https://melenchon2027.fr/programme/livre/une-partie"
    final_url = url
    fetched_at = "2026-12-07T10:00:00+00:00"

    def __init__(self, text: str) -> None:
        self.text = text


def write_manifest(tmp_path: Path) -> Path:
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest()), encoding="utf-8")
    return path


def test_part_readme_content_includes_intro_and_chapter_links() -> None:
    content = generate.part_readme_content(
        manifest()["pages"][1],
        generate.PartContent(
            title="Partie 1 – Une partie",
            intro="Introduction de la partie.",
        ),
        manifest()["pages"][2:],
        "2026-12-07",
    )

    assert content.startswith("---\n")
    assert "content_type: programme_part" in content
    assert "# Partie 1 – Une partie" in content
    assert "Introduction de la partie." in content
    assert "- [Chapitre 1 : Premier](01-premier.md)" in content
    assert "- [Chapitre 2 : Deuxième](02-deuxieme.md)" in content
    assert "[Source officielle](https://melenchon2027.fr/programme/livre/une-partie)" in content


def test_programme_index_content_lists_chapters_under_parts() -> None:
    content = generate.programme_index_content(manifest())

    # The root index links the introduction and the part page...
    assert "- [Introduction](introduction.md)" in content
    assert "1. [Partie 1 – Une partie](01-une-partie/index.md)" in content
    # ...and every chapter of the part, nested under it, in manifest order.
    assert "   - [Chapitre 1 : Premier](01-une-partie/01-premier.md)" in content
    assert "   - [Chapitre 2 : Deuxième](01-une-partie/02-deuxieme.md)" in content
    assert content.index("01-une-partie/01-premier.md") < content.index(
        "01-une-partie/02-deuxieme.md"
    )


def test_generate_writes_part_pages_and_navigation(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(generate, "fetch_text", lambda url, **kwargs: FakeResult(PART_HTML))
    manifest_path = write_manifest(tmp_path)
    out_root = tmp_path / "out"

    assert (
        generate.main(
            [
                "--manifest",
                str(manifest_path),
                "--out-root",
                str(out_root),
                "--cache-dir",
                str(tmp_path / ".cache"),
                "--quiet",
            ]
        )
        == 0
    )

    part_page = out_root / "programme/01-une-partie/index.md"
    assert part_page.is_file()
    assert (out_root / "programme/index.md").is_file()

    part_page_text = part_page.read_text(encoding="utf-8")
    assert "# Partie 1 – Une partie" in part_page_text
    assert "Introduction de la partie." in part_page_text
    assert "- [Chapitre 1 : Premier](01-premier.md)" in part_page_text
    assert "- [Chapitre 2 : Deuxième](02-deuxieme.md)" in part_page_text

    index_text = (out_root / "programme/index.md").read_text(encoding="utf-8")
    assert "01-une-partie/index.md" in index_text
    assert "   - [Chapitre 1 : Premier](01-une-partie/01-premier.md)" in index_text
    assert "README.md" not in index_text

    check_args = [
        "--manifest",
        str(manifest_path),
        "--out-root",
        str(out_root),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--check",
        "--quiet",
    ]
    assert generate.main(check_args) == 0

    part_page.write_text("changed\n", encoding="utf-8")
    assert generate.main(check_args) == 1


def test_generate_keeps_a_stable_retrieved_at_when_content_is_unchanged(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(generate, "fetch_text", lambda url, **kwargs: FakeResult(PART_HTML))
    manifest_path = write_manifest(tmp_path)
    out_root = tmp_path / "out"
    base = [
        "--manifest",
        str(manifest_path),
        "--out-root",
        str(out_root),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--quiet",
    ]

    assert generate.main(base) == 0
    part_page = out_root / "programme/01-une-partie/index.md"
    original = part_page.read_text(encoding="utf-8")
    assert "retrieved_at: '2026-12-07'" in original

    assert generate.main([*base, "--retrieved-at", "2026-12-08"]) == 0
    assert part_page.read_text(encoding="utf-8") == original


def test_generate_reports_a_fetch_failure(tmp_path, monkeypatch) -> None:
    def fail(url, **kwargs):
        raise generate.FetchError("offline")

    monkeypatch.setattr(generate, "fetch_text", fail)
    manifest_path = write_manifest(tmp_path)

    assert (
        generate.main(
            [
                "--manifest",
                str(manifest_path),
                "--out-root",
                str(tmp_path / "out"),
                "--cache-dir",
                str(tmp_path / ".cache"),
                "--quiet",
            ]
        )
        == 1
    )
