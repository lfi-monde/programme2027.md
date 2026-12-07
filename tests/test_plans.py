from __future__ import annotations

import pytest

from tools import discover, plans

PLAN_HTML = """<!doctype html>
<html lang="fr">
<body>
<h1>Plan thématique de test</h1>
<article>
<div class="elementor-element e-con">
  <div class="elementor-element elementor-widget-theme-post-content">
    <h2>I. Première section</h2>
    <p>Premier paragraphe de la première section.</p>
    <ul><li>Première mesure</li><li>Deuxième mesure</li></ul>
    <h2>II. Deuxième section</h2>
    <p>Paragraphe de la deuxième section.</p>
    <h3>Une sous-partie</h3>
    <p>Texte de la sous-partie.</p>
  </div>
</div>
</article>
</body>
</html>
"""

INVESTMENT_HTML = """<!doctype html>
<html lang="fr">
<body>
<h1>Plan d’investissement de test</h1>
<article>
<div class="elementor-element e-con">
  <h4>Bilan de Macron</h4>
  <ul><li>Un chiffre</li><li>Un autre chiffre</li></ul>
</div>
<div class="elementor-element e-con">
  <div class="elementor-element elementor-widget-theme-post-content">
    <h2>Première partie</h2>
    <p>Texte de la première partie.</p>
    <h2>Deuxième partie</h2>
    <figure class="wp-block-table encart">
      <table><tbody><tr><td>
        <strong>Encart</strong>
        <p>Texte de l’encart.</p>
        <ul><li>Point de l’encart</li></ul>
      </td></tr></tbody></table>
    </figure>
  </div>
</div>
<div class="elementor-element e-con">
  <h2>Troisième partie</h2>
  <p>Texte de la troisième partie.</p>
</div>
</article>
</body>
</html>
"""

SPEC = {
    "id": "lfi-2027-thematic-test",
    "collection_id": "livrets-thematiques",
    "title": "Plan thématique de test",
    "source_url": "https://melenchon2027.fr/programme/plans-thematiques/test/",
    "document_type": "thematic_plan",
    "output_path": "programme/livrets-thematiques/test",
    "order": 1,
}


class FakeResult:
    url = SPEC["source_url"]
    final_url = url
    fetched_at = "2026-12-07T10:00:00+00:00"

    def __init__(self, text: str) -> None:
        self.text = text


def test_parse_plan_page_splits_at_top_level_h2() -> None:
    parsed = plans.parse_plan_page(PLAN_HTML)

    assert parsed.title == "Plan thématique de test"
    assert [section.title for section in parsed.sections] == [
        "I. Première section",
        "II. Deuxième section",
    ]
    assert parsed.preamble == []


def test_parse_plan_page_keeps_blocks_before_the_first_h2() -> None:
    parsed = plans.parse_plan_page(INVESTMENT_HTML)

    assert [block.name for block in parsed.preamble] == ["h4", "ul"]
    assert [section.title for section in parsed.sections] == [
        "Première partie",
        "Deuxième partie",
        "Troisième partie",
    ]


def test_parse_plan_page_requires_an_article_and_a_title() -> None:
    with pytest.raises(plans.PlanError, match="no <article>"):
        plans.parse_plan_page("<html><body><h1>Titre</h1></body></html>")

    with pytest.raises(plans.PlanError, match="no <h1>"):
        plans.parse_plan_page("<html><body><article><h2>Section</h2></article></body></html>")


def test_build_pages_uses_one_page_per_h2_in_source_order() -> None:
    parsed = plans.parse_plan_page(INVESTMENT_HTML)
    pages = plans.build_pages({**SPEC, "id": "lfi-2027-investment-test"}, parsed)

    assert len(pages) == 3
    assert [page["section_number"] for page in pages] == [1, 2, 3]
    assert [page["kind"] for page in pages] == ["section", "section", "section"]
    assert {page["content_type"] for page in pages} == {"thematic_plan_section"}
    assert pages[0]["output_path"].endswith("/01-premiere-partie.md")
    assert pages[1]["output_path"].endswith("/02-deuxieme-partie.md")
    assert pages[2]["output_path"].endswith("/03-troisieme-partie.md")
    assert [page["order"] for page in pages] == [1, 2, 3]


def test_build_pages_keeps_the_preamble_with_the_first_section() -> None:
    parsed = plans.parse_plan_page(INVESTMENT_HTML)
    pages = plans.build_pages(SPEC, parsed)

    first = plans.section_fragment(INVESTMENT_HTML, pages[0])
    second = plans.section_fragment(INVESTMENT_HTML, pages[1])

    assert "Bilan de Macron" in first.get_text()
    assert "Un chiffre" in first.get_text()
    assert "Bilan de Macron" not in second.get_text()


def test_section_fragment_renders_one_h1_and_the_section_nodes() -> None:
    parsed = plans.parse_plan_page(PLAN_HTML)
    page = plans.build_pages(SPEC, parsed)[0]

    fragment = plans.section_fragment(PLAN_HTML, page)
    headings = [heading.get_text() for heading in fragment.find_all("h1")]

    assert headings == ["I. Première section"]
    assert "Premier paragraphe" in fragment.get_text()
    assert "Deuxième section" not in fragment.get_text()


def test_section_fragment_rejects_an_unknown_section() -> None:
    page = {
        **plans.build_pages(SPEC, plans.parse_plan_page(PLAN_HTML))[0],
        "section_number": 9,
    }

    with pytest.raises(plans.PlanError, match="does not exist"):
        plans.section_fragment(PLAN_HTML, page)


def test_load_supplementary_manifest_builds_publication_and_pages(monkeypatch) -> None:
    monkeypatch.setattr(plans, "PLAN_PUBLICATIONS", (SPEC,))

    result = plans.load_supplementary_manifest(
        fetch=lambda url, **kwargs: FakeResult(PLAN_HTML)
    )

    assert result.warnings == []
    assert len(result.publications) == 1
    assert result.publications[0]["id"] == SPEC["id"]
    assert result.publications[0]["document_type"] == "thematic_plan"
    assert len(result.pages) == 2
    assert result.pages[0]["document"] == "Plan thématique de test"


def test_load_supplementary_manifest_warns_on_title_drift(monkeypatch) -> None:
    spec = {**SPEC, "title": "Un autre titre"}
    monkeypatch.setattr(plans, "PLAN_PUBLICATIONS", (spec,))

    result = plans.load_supplementary_manifest(
        fetch=lambda url, **kwargs: FakeResult(PLAN_HTML)
    )

    assert any("source title differs" in warning for warning in result.warnings)


def test_discover_build_manifest_appends_supplementary_pages() -> None:
    supplementary = plans.SupplementaryManifest(
        publications=[
            {
                "id": SPEC["id"],
                "collection_id": "livrets-thematiques",
                "title": "Plan thématique de test",
                "document": "Plan thématique de test",
                "edition": "2027",
                "language": "fr",
                "source_url": SPEC["source_url"],
                "source_format": "html",
                "document_type": "thematic_plan",
                "output_path": SPEC["output_path"],
                "order": 1,
            }
        ],
        pages=[
            {
                "id": f'{SPEC["id"]}-section-01',
                "kind": "section",
                "content_type": "thematic_plan_section",
                "title": "I. Première section",
                "collection_id": "livrets-thematiques",
                "publication_id": SPEC["id"],
                "canonical_url": SPEC["source_url"],
                "document": "Plan thématique de test",
                "section_number": 1,
                "output_path": f'{SPEC["output_path"]}/01-premiere-section.md',
                "order": 1,
            }
        ],
        warnings=[],
    )

    manifest = discover.build_manifest([], supplementary)

    assert [publication["id"] for publication in manifest["publications"]] == [
        "lfi-2027-book",
        SPEC["id"],
    ]
    assert [page["id"] for page in manifest["pages"]] == [
        f'{SPEC["id"]}-section-01'
    ]
    assert manifest["pages"][0]["order"] == 1
