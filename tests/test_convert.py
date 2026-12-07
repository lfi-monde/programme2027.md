from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from bs4 import BeautifulSoup

from tools import convert

CHAPTER_HTML = """<!doctype html>
<html lang="fr">
<body>
<nav>Navigation du site</nav>
<main class="chapitre chapitre-1">
<header>
<h2><span class="icon"></span><span> Partie 1 – Pour une bifurcation écologique et sociale </span></h2>
<h1 id="chapitre1">Chapitre 1&nbsp;: Planification écologique</h1>
</header>
<div class="chapitre_sections">
<section>
<h3 class="section-title">La bifurcation écologique</h3>
<p class="wp-block-paragraph">L’urgence écologique avec <em>emphase</em>, <strong>gras</strong> et un <a href="https://example.org/source">lien</a>.</p>
<div class="mesure-cle">
<h6>Mesure clé</h6>
<p>Inscrire la <strong>règle verte</strong>.</p>
</div>
<ul>
<li>Première mesure</li>
<li>Deuxième mesure</li>
<li>Remplacer le dispositif actuel pour&nbsp;:
<ul>
<li>en finir avec les projets imposés</li>
<li>garantir le droit à rester vivre sur place</li>
</ul>
</li>
</ul>
<ul>
<li>
<ul>
<li>Sous-mesure sans parent textuel</li>
</ul>
</li>
</ul>
<table>
<thead><tr><th>Colonne</th></tr></thead>
<tbody><tr><td>Valeur</td></tr></tbody>
</table>
</section>
</div>
</main>
<footer>Pied de page</footer>
</body>
</html>
"""

INTRO_HTML = """<!doctype html>
<html lang="fr">
<body>
<main class="introduction">
<h1>Introduction</h1>
<section>
<p class="wp-block-paragraph">Introduction</p>
<p class="wp-block-paragraph"><em>de Jean-Luc Mélenchon</em></p>
<h2>La crise de la civilisation humaine</h2>
<p class="wp-block-paragraph">Un programme n’est pas un catalogue.</p>
</section>
</main>
</body>
</html>
"""

PART_HTML = """<!doctype html>
<html lang="fr">
<body>
<main class="partie pour-une-bifurcation-ecologique-et-sociale">
<h2><span class="icon"></span><span>Partie 1 – Pour une bifurcation écologique et sociale</span></h2>
<section>
<p class="wp-block-paragraph">La première tâche de la Nouvelle France est écologique.</p>
</section>
<nav class="tdm">
<div class="chapitre"><h2><a href="/chapitre1">Chapitre 1 : Planification écologique</a></h2></div>
</nav>
<a class="next" href="/partie-2">Partie suivante</a>
</main>
</body>
</html>
"""


def chapter_page() -> dict:
    return {
        "id": "lfi-2027-book-part-01-chapter-01",
        "kind": "chapter",
        "content_type": "programme_chapter",
        "title": "Chapitre 1 : Planification écologique",
        "collection_id": "livre-principal",
        "publication_id": "lfi-2027-book",
        "part_number": 1,
        "chapter_number": 1,
        "canonical_url": (
            "https://melenchon2027.fr/programme/livre/"
            "pour-une-bifurcation-ecologique-et-sociale/chapitre1"
        ),
        "output_path": (
            "programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/"
            "01-planification-ecologique.md"
        ),
    }


def introduction_page() -> dict:
    return {
        "id": "lfi-2027-book-introduction",
        "kind": "introduction",
        "content_type": "programme_introduction",
        "title": "Introduction : Vers une nouvelle France",
        "collection_id": "livre-principal",
        "publication_id": "lfi-2027-book",
        "canonical_url": "https://melenchon2027.fr/programme/livre/introduction",
        "output_path": "programme/livre-principal/introduction.md",
    }


def part_page() -> dict:
    return {
        "id": "lfi-2027-book-part-01",
        "kind": "part",
        "content_type": "programme_part",
        "title": "Partie 1 – Pour une bifurcation écologique et sociale",
        "collection_id": "livre-principal",
        "publication_id": "lfi-2027-book",
        "part_number": 1,
        "canonical_url": (
            "https://melenchon2027.fr/programme/livre/"
            "pour-une-bifurcation-ecologique-et-sociale"
        ),
        "output_path": (
            "programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/index.md"
        ),
    }


def split_frontmatter(content: str) -> tuple[dict, str]:
    _, frontmatter, body = content.split("---\n", 2)
    return yaml.safe_load(frontmatter), body


def test_extract_main_removes_part_context_but_keeps_chapter_title() -> None:
    main = convert.extract_main(CHAPTER_HTML, "chapter")
    text = main.get_text()

    assert "Chapitre 1" in text
    assert "Partie 1" not in text
    assert "Navigation du site" not in text
    assert "Pied de page" not in text


def test_convert_chapter_writes_frontmatter_and_keeps_structure() -> None:
    result = convert.convert_page(chapter_page(), CHAPTER_HTML, "2026-12-07")
    frontmatter, body = split_frontmatter(result.content)

    assert frontmatter == {
        "id": "lfi-2027-book-part-01-chapter-01",
        "title": "Chapitre 1 : Planification écologique",
        "document": "L’Avenir en commun",
        "edition": "2027",
        "content_type": "programme_chapter",
        "language": "fr",
        "collection_id": "livre-principal",
        "publication_id": "lfi-2027-book",
        "part_number": 1,
        "chapter_number": 1,
        "source_url": chapter_page()["canonical_url"],
        "retrieved_at": "2026-12-07",
        "conversion": {"method": "html-to-markdown", "reviewed": False},
    }

    assert body.startswith("\n# Chapitre 1\u00a0: Planification écologique\n")
    assert "### La bifurcation écologique" in body
    assert "> **Mesure clé**" in body
    assert "> Inscrire la **règle verte**." in body
    assert "###### Mesure clé" not in body
    assert "*emphase*" in body
    assert "**gras**" in body
    assert "[lien](https://example.org/source)" in body
    assert "- Première mesure" in body
    assert "- Remplacer le dispositif actuel pour\u00a0:" in body
    assert "  - en finir avec les projets imposés" in body
    assert "  - garantir le droit à rester vivre sur place" in body
    assert "- - " not in body
    assert "- Sous-mesure sans parent textuel" in body
    assert "| Colonne |" in body
    assert "| Valeur |" in body


def test_convert_introduction_omits_part_and_chapter_numbers() -> None:
    result = convert.convert_page(introduction_page(), INTRO_HTML, "2026-12-07")
    frontmatter, body = split_frontmatter(result.content)

    assert frontmatter["content_type"] == "programme_introduction"
    assert "part_number" not in frontmatter
    assert "chapter_number" not in frontmatter
    assert frontmatter["title"] == "Introduction"
    assert body.startswith("\n# Introduction\n")
    assert "## La crise de la civilisation humaine" in body
    assert result.warnings and "differs from manifest title" in result.warnings[0]


def test_convert_part_page_extracts_title_and_intro_without_navigation() -> None:
    result = convert.convert_part_page(part_page(), PART_HTML)

    assert result.title == "Partie 1 – Pour une bifurcation écologique et sociale"
    assert result.intro == "La première tâche de la Nouvelle France est écologique."
    assert "Chapitre 1" not in result.intro
    assert "Partie suivante" not in result.intro
    assert result.warnings == ()


def test_convert_part_page_warns_when_title_differs_from_manifest() -> None:
    page = {**part_page(), "title": "Autre titre"}

    result = convert.convert_part_page(page, PART_HTML)

    assert result.warnings
    assert "differs from manifest title" in result.warnings[0]


def test_same_content_ignoring_retrieved_at_keeps_a_stable_date() -> None:
    first = "---\nretrieved_at: '2026-12-01'\ntitle: Test\n---\n\nBody\n"
    second = "---\nretrieved_at: '2026-12-07'\ntitle: Test\n---\n\nBody\n"

    assert convert.same_content_ignoring_retrieved_at(first, second)
    assert not convert.same_content_ignoring_retrieved_at(
        first, second.replace("Body", "Changed")
    )


def test_whitespace_only_inline_element_keeps_words_apart() -> None:
    html = """<main class="introduction"><h1>Introduction</h1>
    <p>Il est<strong> </strong>un danger.</p></main>"""

    result = convert.convert_page(introduction_page(), html, "2026-12-07")

    assert "Il est un danger." in result.content
    assert "estun" not in result.content


def test_empty_list_wrapper_is_attached_to_previous_item() -> None:
    # Pattern from programme/livre/fonder-la-6e-republique/chapitre3.
    html = """<main class="chapitre">
    <header><h1>Chapitre 3 : Une France sans déserts de droits</h1></header>
    <ul>
    <li>Remplacer le dispositif actuel pour&nbsp;:</li>
    <li>
      <ul>
        <li>en finir avec les projets imposés</li>
        <li>garantir le droit à rester vivre sur place</li>
      </ul>
    </li>
    </ul>
    </main>"""

    result = convert.convert_page(chapter_page(), html, "2026-12-07")
    _, body = split_frontmatter(result.content)

    assert "- Remplacer le dispositif actuel pour\u00a0:" in body
    assert "  - en finir avec les projets imposés" in body
    assert "  - garantir le droit à rester vivre sur place" in body
    assert "- - " not in body


def test_conversion_is_deterministic() -> None:
    first = convert.convert_page(chapter_page(), CHAPTER_HTML, "2026-12-07")
    second = convert.convert_page(chapter_page(), CHAPTER_HTML, "2026-12-07")

    assert first.content == second.content


def test_missing_text_blocks_flags_dropped_source_text() -> None:
    main = convert.extract_main(CHAPTER_HTML, "chapter")

    assert convert.missing_text_blocks(main, "# Chapitre 1 : Planification écologique\n")
    assert convert.missing_text_blocks(
        main, convert.to_markdown(main)
    ) == []


def test_scripts_and_styles_are_stripped() -> None:
    html = """<main class="introduction"><h1>Introduction</h1>
    <script>alert('x')</script><style>.x{}</style><p>Texte.</p></main>"""

    result = convert.convert_page(introduction_page(), html, "2026-12-07")

    assert "alert" not in result.content
    assert ".x{}" not in result.content
    assert "Texte." in result.content


def test_extract_main_requires_a_supported_container() -> None:
    with pytest.raises(convert.ConversionError, match="no <main>"):
        convert.extract_main("<html><body>nothing</body></html>", "chapter")

    with pytest.raises(convert.ConversionError, match="expected 'chapitre' class"):
        convert.extract_main("<main class='autre'><h1>x</h1></main>", "chapter")

    with pytest.raises(convert.ConversionError, match="unsupported page kind"):
        convert.extract_main(CHAPTER_HTML, "unknown")


def test_convert_fails_without_a_title() -> None:
    html = """<main class="chapitre"><p>Sans titre.</p></main>"""

    with pytest.raises(convert.ConversionError, match="no <h1> title"):
        convert.convert_page(chapter_page(), html, "2026-12-07")


def test_main_writes_output_and_check_detects_staleness(tmp_path, monkeypatch) -> None:
    class FakeResult:
        url = chapter_page()["canonical_url"]
        final_url = url
        fetched_at = "2026-12-07T10:00:00+00:00"

        def __init__(self, text: str) -> None:
            self.text = text

    monkeypatch.setattr(
        convert, "fetch_text", lambda url, **kwargs: FakeResult(CHAPTER_HTML)
    )

    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps({"pages": [chapter_page()]}), encoding="utf-8"
    )
    out_root = tmp_path / "out"
    argv = [
        "--manifest",
        str(manifest_path),
        "--out-root",
        str(out_root),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--quiet",
        chapter_page()["id"],
    ]

    assert convert.main(argv) == 0
    output = out_root / chapter_page()["output_path"]
    assert output.is_file()
    assert "retrieved_at: '2026-12-07'" in output.read_text(encoding="utf-8")

    assert convert.main([*argv, "--check"]) == 0

    output.write_text("changed\n", encoding="utf-8")
    assert convert.main([*argv, "--check"]) == 1


def test_insert_nav_is_idempotent() -> None:
    content = "---\nid: x\n---\n\n# Titre\n\nCorps.\n"
    nav = "^ [Partie 1](index.md)"

    once = convert.insert_nav(content, nav)
    assert convert.insert_nav(once, nav) == once
    assert once.count(nav) == 2


def test_main_adds_chapter_navigation(tmp_path, monkeypatch) -> None:
    class FakeResult:
        url = "https://melenchon2027.fr/programme/livre/x"
        final_url = url
        fetched_at = "2026-12-07T10:00:00+00:00"

        def __init__(self, text: str) -> None:
            self.text = text

    monkeypatch.setattr(
        convert, "fetch_text", lambda url, **kwargs: FakeResult(CHAPTER_HTML)
    )

    chapter2 = {
        **chapter_page(),
        "id": "lfi-2027-book-part-01-chapter-02",
        "title": "Chapitre 2 : Deuxième",
        "chapter_number": 2,
        "canonical_url": (
            "https://melenchon2027.fr/programme/livre/"
            "pour-une-bifurcation-ecologique-et-sociale/chapitre2"
        ),
        "output_path": (
            "programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/"
            "02-deuxieme.md"
        ),
    }
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps({"pages": [part_page(), chapter_page(), chapter2]}),
        encoding="utf-8",
    )
    out_root = tmp_path / "out"
    argv = [
        "--manifest",
        str(manifest_path),
        "--out-root",
        str(out_root),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--quiet",
        "--all",
    ]

    assert convert.main(argv) == 0

    part_title = "Partie 1 – Pour une bifurcation écologique et sociale"
    first = (out_root / chapter_page()["output_path"]).read_text(encoding="utf-8")
    second = (out_root / chapter2["output_path"]).read_text(encoding="utf-8")

    assert f"^ [{part_title}](index.md)" in first
    assert first.count(f"^ [{part_title}](index.md)") == 2
    assert "[Chapitre 2 : Deuxième](02-deuxieme.md)" in first
    assert (
        "[Chapitre 1 : Planification écologique](01-planification-ecologique.md)"
        not in first
    )

    assert "< [Chapitre 1 : Planification écologique](01-planification-ecologique.md)" in second
    assert "[Chapitre 2 : Deuxième](02-deuxieme.md)" not in second


def test_main_adds_introduction_navigation(tmp_path, monkeypatch) -> None:
    class FakeResult:
        url = "https://melenchon2027.fr/programme/livre/introduction"
        final_url = url
        fetched_at = "2026-12-07T10:00:00+00:00"

        def __init__(self, text: str) -> None:
            self.text = text

    monkeypatch.setattr(
        convert, "fetch_text", lambda url, **kwargs: FakeResult(INTRO_HTML)
    )

    part2 = {
        **part_page(),
        "id": "lfi-2027-book-part-02",
        "title": "Partie 2 – Une économie au service des besoins",
        "part_number": 2,
        "canonical_url": "https://melenchon2027.fr/programme/livre/une-economie",
        "output_path": "programme/livre-principal/02-une-economie-au-service-des-besoins/index.md",
    }
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps({"pages": [introduction_page(), part_page(), part2]}),
        encoding="utf-8",
    )
    out_root = tmp_path / "out"
    argv = [
        "--manifest",
        str(manifest_path),
        "--out-root",
        str(out_root),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--quiet",
        "--all",
    ]

    assert convert.main(argv) == 0

    intro = (out_root / introduction_page()["output_path"]).read_text(encoding="utf-8")

    # The back-link and the parties list appear at the top and the bottom.
    assert intro.count("^ [Sommaire du programme](index.md)") == 2
    assert (
        intro.count(
            "- [Partie 1 – Pour une bifurcation écologique et sociale]"
            "(01-pour-une-bifurcation-ecologique-et-sociale/index.md)"
        )
        == 2
    )
    assert (
        intro.count(
            "- [Partie 2 – Une économie au service des besoins]"
            "(02-une-economie-au-service-des-besoins/index.md)"
        )
        == 2
    )
    # The parties list follows the back-link, in manifest order.
    body = intro.split("\n---\n", 1)[1]
    assert body.index("Partie 1 –") < body.index("Partie 2 –")


def test_main_reports_unknown_and_unsupported_page_ids(tmp_path, monkeypatch) -> None:
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "pages": [
                    chapter_page(),
                    {
                        "id": "lfi-2027-book-part-01",
                        "kind": "part",
                        "title": "Partie 1",
                        "canonical_url": "https://melenchon2027.fr/programme/livre/part",
                        "output_path": "programme/01/README.md",
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        convert,
        "fetch_text",
        lambda url, **kwargs: pytest.fail("no fetch expected for invalid IDs"),
    )
    base = ["--manifest", str(manifest_path), "--cache-dir", str(tmp_path), "--quiet"]

    assert convert.main([*base, "unknown"]) == 1
    assert convert.main([*base, "lfi-2027-book-part-01"]) == 1


def test_main_requires_selection(tmp_path) -> None:
    assert convert.main(["--manifest", str(Path(tmp_path) / "missing.json")]) == 2


SECTION_HTML = """<!doctype html>
<html lang="fr">
<body>
<h1>Plan thématique de test</h1>
<article>
<div class="elementor-widget-theme-post-content">
  <h4>Bilan</h4>
  <ul><li>Un chiffre</li></ul>
  <h2>I. Première section</h2>
  <p>Premier paragraphe avec un <a href="https://example.org/source">lien</a>.</p>
  <p>Deuxième paragraphe de la première section.</p>
  <figure class="wp-block-table encart">
    <table><tbody><tr><td>
      <strong>Encart</strong>
      <p>Texte de l’encart.</p>
    </td></tr></tbody></table>
  </figure>
  <h2>II. Deuxième section</h2>
  <p>Paragraphe de la deuxième section.</p>
</div>
</article>
</body>
</html>
"""


def section_page() -> dict:
    return {
        "id": "lfi-2027-thematic-test-section-01",
        "kind": "section",
        "content_type": "thematic_plan_section",
        "title": "I. Première section",
        "collection_id": "livrets-thematiques",
        "publication_id": "lfi-2027-thematic-test",
        "canonical_url": "https://melenchon2027.fr/programme/plans-thematiques/test/",
        "document": "Plan thématique de test",
        "section_number": 1,
        "output_path": "programme/livrets-thematiques/test/01-premiere-section.md",
    }


def test_convert_section_page_uses_article_and_keeps_preamble() -> None:
    result = convert.convert_page(section_page(), SECTION_HTML, "2026-12-07")
    frontmatter, body = split_frontmatter(result.content)

    assert frontmatter["content_type"] == "thematic_plan_section"
    assert frontmatter["document"] == "Plan thématique de test"
    assert frontmatter["section_number"] == 1
    assert "part_number" not in frontmatter
    assert body.startswith("\n# I. Première section\n")
    assert "#### Bilan" in body
    assert "- Un chiffre" in body
    assert "Premier paragraphe" in body
    assert "[lien](https://example.org/source)" in body
    assert "> **Encart**" in body
    assert "Texte de l’encart." in body
    assert "Deuxième section" not in body


def test_convert_section_page_rejects_a_missing_section() -> None:
    page = {**section_page(), "section_number": 9}

    with pytest.raises(convert.ConversionError, match="does not exist"):
        convert.convert_page(page, SECTION_HTML, "2026-12-07")


def test_section_nav_line_links_previous_and_next_in_order() -> None:
    previous = {"title": "Section précédente", "output_path": "a/01-precedente.md"}
    following = {"title": "Section suivante", "output_path": "a/03-suivante.md"}

    nav = convert.section_nav_line(previous, following, "Publication")

    assert nav.startswith("< [Section précédente](01-precedente.md) · ")
    assert "^ [Publication](index.md)" in nav
    assert nav.endswith("> [Section suivante](03-suivante.md)")


def test_table_without_markup_header_uses_its_first_row_as_header() -> None:
    html = (
        "<table><tbody>"
        "<tr><td>Axe</td><td>Montant</td></tr>"
        "<tr><td>Ligne</td><td>1</td></tr>"
        "</tbody></table>"
    )
    body = convert.to_markdown(BeautifulSoup(html, "html.parser"))

    assert body.splitlines() == [
        "| Axe | Montant |",
        "| --- | --- |",
        "| Ligne | 1 |",
    ]


def test_table_footer_stays_a_data_row() -> None:
    html = (
        "<table><thead><tr><th>Axe</th><th>Montant</th></tr></thead>"
        "<tbody><tr><td>Ligne</td><td>1</td></tr></tbody>"
        "<tfoot><tr><td>Total</td><td>2</td></tr></tfoot></table>"
    )
    body = convert.to_markdown(BeautifulSoup(html, "html.parser"))

    assert body.splitlines() == [
        "| Axe | Montant |",
        "| --- | --- |",
        "| Ligne | 1 |",
        "| Total | 2 |",
    ]
