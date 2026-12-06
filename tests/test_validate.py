from __future__ import annotations

import json
from pathlib import Path

import yaml

from tools import generate, validate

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
                "title": "Introduction : Vers une nouvelle France",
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


def page_frontmatter(page: dict) -> dict:
    data = {
        "id": page["id"],
        "title": page["title"],
        "document": "L’Avenir en commun",
        "edition": "2027",
        "content_type": validate.CONTENT_TYPES[page["kind"]],
        "language": "fr",
        "source_url": page["canonical_url"],
        "retrieved_at": "2026-12-07",
        "conversion": {"method": "html-to-markdown", "reviewed": False},
    }
    if page["kind"] in {"part", "chapter"}:
        data["part_number"] = page["part_number"]
    if page["kind"] == "chapter":
        data["chapter_number"] = page["chapter_number"]
    return data


def write_page(path: Path, page: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frontmatter = yaml.safe_dump(
        page_frontmatter(page), allow_unicode=True, sort_keys=False
    ).strip()
    path.write_text(f"---\n{frontmatter}\n---\n\n{body}", encoding="utf-8")


def build_tree(tmp_path: Path, monkeypatch) -> tuple[dict, Path]:
    data = manifest()
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(data), encoding="utf-8")
    root = tmp_path / "out"

    monkeypatch.setattr(generate, "fetch_text", lambda url, **kwargs: FakeResult(PART_HTML))
    assert (
        generate.main(
            [
                "--manifest",
                str(manifest_path),
                "--out-root",
                str(root),
                "--cache-dir",
                str(tmp_path / ".cache"),
                "--quiet",
            ]
        )
        == 0
    )

    introduction = data["pages"][0]
    write_page(
        root / introduction["output_path"],
        introduction,
        "# Introduction : Vers une nouvelle France\n\n"
        "## Une section\n\n"
        + "Texte de l’introduction. " * 20
        + "\n",
    )

    for page in data["pages"][2:]:
        write_page(
            root / page["output_path"],
            page,
            f"# {page['title']}\n\n## Une section\n\n" + "Texte du chapitre. " * 40 + "\n",
        )

    (root / "README.md").write_text("# Dépôt\n", encoding="utf-8")
    return data, root


def test_validate_accepts_a_complete_tree(tmp_path, monkeypatch) -> None:
    data, root = build_tree(tmp_path, monkeypatch)

    report = validate.validate_tree(data, root)

    assert report.errors == []


def test_validate_reports_a_missing_page(tmp_path, monkeypatch) -> None:
    data, root = build_tree(tmp_path, monkeypatch)
    (root / "programme/01-une-partie/01-premier.md").unlink()

    report = validate.validate_tree(data, root)

    assert any("missing output file" in error for error in report.errors)


def test_validate_reports_a_broken_local_link(tmp_path, monkeypatch) -> None:
    data, root = build_tree(tmp_path, monkeypatch)
    (root / "programme/introduction.md").unlink()

    report = validate.validate_tree(data, root)

    assert any("broken local link" in error for error in report.errors)


def test_validate_reports_a_stale_frontmatter_title(tmp_path, monkeypatch) -> None:
    data, root = build_tree(tmp_path, monkeypatch)
    page = data["pages"][2]
    path = root / page["output_path"]
    text = path.read_text(encoding="utf-8").replace(
        "Chapitre 1 : Premier", "Chapitre 1 : Ancien", 1
    )
    path.write_text(text, encoding="utf-8")

    report = validate.validate_tree(data, root)

    assert any("level-1 heading does not match" in error for error in report.errors)


def test_validate_reports_the_wrong_chapter_order(tmp_path, monkeypatch) -> None:
    data, root = build_tree(tmp_path, monkeypatch)
    index = root / "programme/01-une-partie/index.md"
    text = index.read_text(encoding="utf-8")
    first = "- [Chapitre 1 : Premier](01-premier.md)"
    second = "- [Chapitre 2 : Deuxième](02-deuxieme.md)"
    index.write_text(text.replace(first, "TMP").replace(second, first).replace("TMP", second))

    report = validate.validate_tree(data, root)

    assert any("chapter order does not match" in error for error in report.errors)
