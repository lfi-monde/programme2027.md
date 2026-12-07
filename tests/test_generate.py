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
        "schema_version": 2,
        "collections": [
            {
                "id": "livre-principal",
                "title": "Livre principal",
                "description": "Le livre-programme.",
                "collection_type": "programme_book",
                "output_path": "programme/livre-principal",
                "order": 1,
            },
            {
                "id": "livrets-thematiques",
                "title": "Livrets thématiques",
                "description": "Livrets thématiques.",
                "collection_type": "thematic_booklets",
                "output_path": "programme/livrets-thematiques",
                "order": 2,
            },
        ],
        "publications": [
            {
                "id": "lfi-2027-book",
                "collection_id": "livre-principal",
                "title": "L’Avenir en commun",
                "document": "L’Avenir en commun",
                "edition": "2027",
                "language": "fr",
                "source_url": "https://melenchon2027.fr/programme/livre",
                "source_format": "html",
                "document_type": "programme_book",
                "output_path": "programme/livre-principal",
                "order": 1,
            }
        ],
        "pages": [
            {
                "id": "lfi-2027-book-introduction",
                "kind": "introduction",
                "content_type": "programme_introduction",
                "title": "Introduction",
                "collection_id": "livre-principal",
                "publication_id": "lfi-2027-book",
                "canonical_url": "https://melenchon2027.fr/programme/livre/introduction",
                "output_path": "programme/livre-principal/introduction.md",
                "order": 1,
            },
            {
                "id": "lfi-2027-book-part-01",
                "kind": "part",
                "content_type": "programme_part",
                "title": "Partie 1 – Une partie",
                "collection_id": "livre-principal",
                "publication_id": "lfi-2027-book",
                "part_number": 1,
                "canonical_url": "https://melenchon2027.fr/programme/livre/une-partie",
                "output_path": "programme/livre-principal/01-une-partie/index.md",
                "order": 2,
            },
            {
                "id": "lfi-2027-book-part-01-chapter-01",
                "kind": "chapter",
                "content_type": "programme_chapter",
                "title": "Chapitre 1 : Premier",
                "collection_id": "livre-principal",
                "publication_id": "lfi-2027-book",
                "part_number": 1,
                "chapter_number": 1,
                "canonical_url": (
                    "https://melenchon2027.fr/programme/livre/une-partie/chapitre1"
                ),
                "output_path": "programme/livre-principal/01-une-partie/01-premier.md",
                "order": 3,
            },
            {
                "id": "lfi-2027-book-part-01-chapter-02",
                "kind": "chapter",
                "content_type": "programme_chapter",
                "title": "Chapitre 2 : Deuxième",
                "collection_id": "livre-principal",
                "publication_id": "lfi-2027-book",
                "part_number": 1,
                "chapter_number": 2,
                "canonical_url": (
                    "https://melenchon2027.fr/programme/livre/une-partie/chapitre2"
                ),
                "output_path": "programme/livre-principal/01-une-partie/02-deuxieme.md",
                "order": 4,
            },
        ],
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


def write_root_readme(out_root: Path) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "README.md").write_text(
        "# Dépôt\n\n"
        f"{generate.SITEMAP_BEGIN}\n"
        f"{generate.SITEMAP_END}\n"
        "\n## Développement\n",
        encoding="utf-8",
    )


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
    assert "collection_id: livre-principal" in content
    assert "publication_id: lfi-2027-book" in content
    assert "# Partie 1 – Une partie" in content
    assert "Introduction de la partie." in content
    assert "- [Chapitre 1 : Premier](01-premier.md)" in content
    assert "- [Chapitre 2 : Deuxième](02-deuxieme.md)" in content
    assert "[Source officielle](https://melenchon2027.fr/programme/livre/une-partie)" in content
    assert "[Sommaire de la publication](../index.md)" in content


def test_collection_index_content_lists_chapters_under_parts() -> None:
    data = manifest()
    content = generate.collection_index_content(data, data["collections"][0])

    assert content.startswith("# Livre principal\n")
    assert "## L’Avenir en commun" in content
    assert "Source officielle : <https://melenchon2027.fr/programme/livre>" in content
    assert "- [Introduction](introduction.md)" in content
    assert "- [Partie 1 – Une partie](01-une-partie/index.md)" in content
    assert "  - [Chapitre 1 : Premier](01-une-partie/01-premier.md)" in content
    assert "  - [Chapitre 2 : Deuxième](01-une-partie/02-deuxieme.md)" in content
    assert content.index("01-une-partie/01-premier.md") < content.index(
        "01-une-partie/02-deuxieme.md"
    )


def test_publication_index_content_carries_the_full_landing_page() -> None:
    data = manifest()
    publication = {
        "id": "lfi-2027-thematic-test",
        "collection_id": "livrets-thematiques",
        "title": "Plan thématique de test",
        "document": "Plan thématique de test",
        "edition": "2027",
        "language": "fr",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/test/",
        "source_format": "html",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/test",
        "order": 1,
    }
    section = {
        "id": "lfi-2027-thematic-test-section-01",
        "kind": "section",
        "content_type": "thematic_plan_section",
        "title": "I. Première section",
        "collection_id": "livrets-thematiques",
        "publication_id": publication["id"],
        "canonical_url": publication["source_url"],
        "section_number": 1,
        "output_path": f'{publication["output_path"]}/01-premiere-section.md',
        "order": 1,
    }
    data["publications"].append(publication)
    data["pages"].append(section)

    content = generate.publication_index_content(data, publication)

    assert content.startswith("# Plan thématique de test\n")
    assert "Publication officielle convertie en Markdown." in content
    assert "- Collection : [Livrets thématiques](../index.md)" in content
    assert (
        "- Source officielle : <https://melenchon2027.fr/programme/plans-thematiques/test/>"
        in content
    )
    assert "- Fichiers de contenu : 1" in content
    assert "- [I. Première section](01-premiere-section.md)" in content
    assert "- [Toutes les collections](../../index.md)" in content
    assert "- [Index du corpus](../../../README.md)" in content


def test_programme_index_content_lists_all_collections() -> None:
    content = generate.programme_index_content(manifest())

    assert "## Collections" in content
    assert "[Livre principal](livre-principal/index.md)" in content
    assert "[Livrets thématiques](livrets-thematiques/index.md)" in content
    assert "- [Index du corpus](../README.md)" in content


def test_root_sitemap_content_lists_every_page_and_empty_collection() -> None:
    content = generate.root_sitemap_content(manifest())

    assert "[Livre principal](programme/livre-principal/index.md)" in content
    assert (
        "[Introduction](programme/livre-principal/introduction.md)" in content
    )
    assert "(programme/livre-principal/01-une-partie/01-premier.md)" in content
    assert "[Livrets thématiques](programme/livrets-thematiques/index.md)" in content
    assert "No publications inventoried yet." in content


def test_replace_sitemap_preserves_hand_written_text() -> None:
    existing = (
        "# Projet\n\n"
        f"{generate.SITEMAP_BEGIN}\nold\n{generate.SITEMAP_END}\n"
        "\n## Manual section\n"
    )

    result = generate.replace_sitemap(existing, "## New sitemap\n")

    assert "# Projet" in result
    assert "## Manual section" in result
    assert "old" not in result
    assert "## New sitemap" in result


def test_replace_sitemap_requires_markers() -> None:
    with pytest.raises(ValueError, match="sitemap markers"):
        generate.replace_sitemap("# Projet\n", "## New sitemap\n")


def test_generate_writes_publication_pages_and_navigation(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(generate, "fetch_text", lambda url, **kwargs: FakeResult(PART_HTML))
    manifest_path = write_manifest(tmp_path)
    out_root = tmp_path / "out"
    write_root_readme(out_root)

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

    part_page = out_root / "programme/livre-principal/01-une-partie/index.md"
    assert part_page.is_file()
    assert (out_root / "programme/livre-principal/index.md").is_file()
    assert (out_root / "programme/index.md").is_file()
    assert (out_root / "programme/livrets-thematiques/index.md").is_file()

    part_page_text = part_page.read_text(encoding="utf-8")
    assert "# Partie 1 – Une partie" in part_page_text
    assert "Introduction de la partie." in part_page_text
    assert "- [Chapitre 1 : Premier](01-premier.md)" in part_page_text
    assert "- [Chapitre 2 : Deuxième](02-deuxieme.md)" in part_page_text

    index_text = (out_root / "programme/livre-principal/index.md").read_text(
        encoding="utf-8"
    )
    assert "01-une-partie/index.md" in index_text
    assert "  - [Chapitre 1 : Premier](01-une-partie/01-premier.md)" in index_text

    readme_text = (out_root / "README.md").read_text(encoding="utf-8")
    assert "## Complete document index" in readme_text
    assert "programme/livre-principal/introduction.md" in readme_text
    assert "## Développement" in readme_text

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
    write_root_readme(out_root)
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
    part_page = out_root / "programme/livre-principal/01-une-partie/index.md"
    original = part_page.read_text(encoding="utf-8")
    assert "retrieved_at: '2026-12-07'" in original

    assert generate.main([*base, "--retrieved-at", "2026-12-08"]) == 0
    assert part_page.read_text(encoding="utf-8") == original


def test_generate_reports_a_fetch_failure(tmp_path, monkeypatch) -> None:
    def fail(url, **kwargs):
        raise generate.FetchError("offline")

    monkeypatch.setattr(generate, "fetch_text", fail)
    manifest_path = write_manifest(tmp_path)
    out_root = tmp_path / "out"
    write_root_readme(out_root)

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
        == 1
    )
