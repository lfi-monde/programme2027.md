from __future__ import annotations

import json

import pytest

from tools import discover, fetch

TOC_HTML = """<!doctype html>
<html lang="fr">
<body>
<main class="livre">
<h1 class="sommaire">Table des matières</h1>
<nav class="tdm">
<div class="partie introduction">
<h2><a href="/programme/livre/introduction"> Introduction&nbsp;: Vers une nouvelle France </a></h2>
</div>
<div class="partie pour-une-bifurcation-ecologique-et-sociale">
<h2><a href="/programme/livre/pour-une-bifurcation-ecologique-et-sociale"> Partie 1 &#8211; Pour une bifurcation écologique et sociale </a></h2>
<a href="/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre1">Chapitre 1&nbsp;: Planification écologique</a>
<a href="/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre2">Chapitre 2&nbsp;: Produire nous-mêmes pour répondre aux besoins</a>
</div>
<div class="partie fonder-la-6e-republique">
<h2><a href="/programme/livre/fonder-la-6e-republique"> Partie 2 &#8211; Fonder la 6<sup>e</sup> République </a></h2>
<a href="/programme/livre/fonder-la-6e-republique/chapitre1">Chapitre 1&nbsp;: Le pouvoir au peuple</a>
</div>
</nav>
</main>
</body>
</html>
"""

LLMS_TXT = """# La France insoumise

## Articles
- [Un article](https://melenchon2027.fr/actualites/un-article/)
- [Introduction](https://melenchon2027.fr/programme/livre/introduction/)
- [Partie 1](https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/)
- [Chapitre 1](https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre1/)
- [Page retirée](https://melenchon2027.fr/programme/livre/page-retiree/)
"""


def build_manifest() -> dict:
    return discover.build_manifest(discover.parse_toc(TOC_HTML))


def test_normalize_url_strips_trailing_slash_query_and_fragment() -> None:
    assert (
        discover.normalize_url(
            "/programme/livre/un-monde-ordonne/chapitre3/?utm_source=x#section"
        )
        == "https://melenchon2027.fr/programme/livre/un-monde-ordonne/chapitre3"
    )
    assert (
        discover.normalize_url("https://melenchon2027.fr/programme/livre/")
        == "https://melenchon2027.fr/programme/livre"
    )


def test_slugify_handles_french_accents_and_punctuation() -> None:
    assert discover.slugify("Élever le niveau d’instruction") == "elever-le-niveau-d-instruction"
    assert discover.slugify("Cœur, œuvre et 100 %") == "coeur-oeuvre-et-100"
    assert discover.slugify("L’ère d’un nouveau collectivisme") == "l-ere-d-un-nouveau-collectivisme"


def test_chapter_title_slug_strips_chapter_prefix() -> None:
    assert (
        discover.chapter_title_slug(
            "Chapitre 3 : Humaniser par la culture et le sport", 3
        )
        == "humaniser-par-la-culture-et-le-sport"
    )
    assert discover.chapter_title_slug("Titre sans préfixe", 7) == "titre-sans-prefixe"


def test_parse_toc_reads_parts_and_chapters_in_order() -> None:
    parts = discover.parse_toc(TOC_HTML)

    assert [part.kind for part in parts] == ["introduction", "part", "part"]
    assert parts[0].title == "Introduction : Vers une nouvelle France"
    assert parts[0].number is None

    first = parts[1]
    assert first.number == 1
    assert first.title == "Partie 1 – Pour une bifurcation écologique et sociale"
    assert first.url == (
        "https://melenchon2027.fr/programme/livre/"
        "pour-une-bifurcation-ecologique-et-sociale"
    )
    assert [chapter.number for chapter in first.chapters] == [1, 2]
    assert first.chapters[0].title == "Chapitre 1 : Planification écologique"

    assert parts[2].title == "Partie 2 – Fonder la 6e République"


def test_parse_toc_rejects_part_without_heading_link() -> None:
    html = """<nav class="tdm"><div class="partie"><h2>Sans lien</h2></div></nav>"""
    with pytest.raises(discover.DiscoveryError, match="without an <h2><a>"):
        discover.parse_toc(html)


def test_build_manifest_paths_ids_and_order() -> None:
    manifest = build_manifest()
    pages = manifest["pages"]

    assert manifest["schema_version"] == 2
    assert manifest["book"]["title"] == "L’Avenir en commun"
    assert [collection["id"] for collection in manifest["collections"]] == [
        "livre-principal",
        "livrets-thematiques",
        "plans-investissement",
    ]
    assert manifest["publications"][0]["id"] == "lfi-2027-book"
    assert manifest["publications"][0]["collection_id"] == "livre-principal"
    assert [page["order"] for page in pages] == [1, 2, 3, 4, 5, 6]

    intro, part, chapter1, chapter2, part2, chapter5 = pages

    assert intro["id"] == "lfi-2027-book-introduction"
    assert intro["collection_id"] == "livre-principal"
    assert intro["publication_id"] == "lfi-2027-book"
    assert intro["content_type"] == "programme_introduction"
    assert intro["output_path"] == "programme/livre-principal/introduction.md"

    assert part["id"] == "lfi-2027-book-part-01"
    assert part["output_path"] == (
        "programme/livre-principal/"
        "01-pour-une-bifurcation-ecologique-et-sociale/index.md"
    )

    assert chapter1["id"] == "lfi-2027-book-part-01-chapter-01"
    assert chapter1["output_path"] == (
        "programme/livre-principal/"
        "01-pour-une-bifurcation-ecologique-et-sociale/"
        "01-planification-ecologique.md"
    )
    assert chapter2["output_path"].endswith(
        "/02-produire-nous-memes-pour-repondre-aux-besoins.md"
    )

    assert part2["id"] == "lfi-2027-book-part-02"
    assert chapter5["id"] == "lfi-2027-book-part-02-chapter-01"
    assert chapter5["output_path"].endswith("/01-le-pouvoir-au-peuple.md")


def test_manifest_is_deterministic() -> None:
    assert discover.render_manifest(build_manifest()) == discover.render_manifest(
        build_manifest()
    )


def test_validate_manifest_accepts_the_fixture() -> None:
    report = discover.validate_manifest(build_manifest())
    assert report.errors == []


def test_validate_manifest_flags_duplicate_ids() -> None:
    manifest = build_manifest()
    manifest["pages"][1]["id"] = manifest["pages"][0]["id"]

    report = discover.validate_manifest(manifest)

    assert any("duplicate id" in error for error in report.errors)


def test_validate_manifest_allows_sections_from_one_source_url() -> None:
    manifest = build_manifest()
    publication = {
        "id": "lfi-2027-thematic-test",
        "collection_id": "livrets-thematiques",
        "title": "Plan thématique de test",
        "source_url": "https://melenchon2027.fr/programme/plans-thematiques/test/",
        "source_format": "html",
        "document_type": "thematic_plan",
        "output_path": "programme/livrets-thematiques/test",
        "order": 2,
    }
    manifest["publications"].append(publication)
    for number in (1, 2):
        manifest["pages"].append(
            {
                "id": f"lfi-2027-thematic-test-section-{number:02d}",
                "kind": "section",
                "content_type": "thematic_plan_section",
                "title": f"Section {number}",
                "document": publication["title"],
                "collection_id": "livrets-thematiques",
                "publication_id": publication["id"],
                "canonical_url": publication["source_url"],
                "section_number": number,
                "output_path": (
                    f'{publication["output_path"]}/{number:02d}-section.md'
                ),
                "order": 100 + number,
            }
        )

    report = discover.validate_manifest(manifest)

    assert not any("duplicate canonical URL" in error for error in report.errors)
    assert report.errors == []


def test_validate_manifest_flags_non_sequential_chapter_numbers() -> None:
    manifest = build_manifest()
    chapter = next(page for page in manifest["pages"] if page["kind"] == "chapter")
    chapter["chapter_number"] = 9

    report = discover.validate_manifest(manifest)

    assert any("chapter numbers are not sequential" in error for error in report.errors)


def test_validate_manifest_flags_content_colliding_with_navigation() -> None:
    manifest = build_manifest()
    introduction = manifest["pages"][0]
    introduction["output_path"] = "programme/livre-principal/index.md"

    report = discover.validate_manifest(manifest)

    assert any("collides with generated navigation" in error for error in report.errors)


def test_validate_manifest_flags_chapter_outside_its_part_url() -> None:
    manifest = build_manifest()
    chapter = next(page for page in manifest["pages"] if page["kind"] == "chapter")
    chapter["canonical_url"] = (
        "https://melenchon2027.fr/programme/livre/autre-partie/chapitre1"
    )

    report = discover.validate_manifest(manifest)

    assert any("not under its part URL" in error for error in report.errors)


def test_report_groups_chapters_under_part_titles() -> None:
    text = discover.render_report(build_manifest(), discover.Report())

    part1 = text.index("### Partie 1 – Pour une bifurcation écologique et sociale")
    part2 = text.index("### Partie 2 – Fonder la 6e République")
    chapter1 = text.index("Chapitre 1 : Planification écologique")

    assert part1 < chapter1 < part2


def test_validate_manifest_warns_when_expected_counts_change() -> None:
    report = discover.validate_manifest(build_manifest())
    assert any("expected 6 part page(s)" in warning for warning in report.warnings)


def test_extract_llms_urls_filters_other_sections_and_toc() -> None:
    text = (
        "- [TOC](https://melenchon2027.fr/programme/livre/)\n"
        "- [Article](https://melenchon2027.fr/actualites/x/)\n"
        "- [Chapter](https://melenchon2027.fr/programme/livre/part/chapitre1/)\n"
    )
    assert discover.extract_llms_urls(text) == [
        "https://melenchon2027.fr/programme/livre/part/chapitre1"
    ]


def test_cross_check_reports_missing_and_extra_urls() -> None:
    report = discover.cross_check(build_manifest(), LLMS_TXT)

    assert any("not in llms.txt" in warning for warning in report.warnings)
    assert any("not in the table of contents" in warning for warning in report.warnings)


def test_fetch_text_uses_the_cache_when_offline(tmp_path) -> None:
    url = "https://melenchon2027.fr/programme/livre/introduction"
    body_path, meta_path = fetch.cache_paths(tmp_path, url)
    body_path.parent.mkdir(parents=True, exist_ok=True)
    body_path.write_text("<html>cached</html>", encoding="utf-8")
    meta_path.write_text(
        json.dumps({"final_url": url, "status_code": 200}), encoding="utf-8"
    )

    result = discover.fetch_text(url, cache_dir=tmp_path, offline=True)

    assert result.text == "<html>cached</html>"
    assert result.final_url == url


def test_fetch_text_offline_without_cache_fails(tmp_path) -> None:
    with pytest.raises(discover.DiscoveryError, match="no cached copy"):
        discover.fetch_text(
            "https://melenchon2027.fr/programme/livre/introduction",
            cache_dir=tmp_path,
            offline=True,
        )


def test_main_writes_manifest_and_check_detects_drift(tmp_path, monkeypatch) -> None:
    class FakeResult:
        def __init__(self, text: str) -> None:
            self.text = text

    def fake_fetch(url: str, **kwargs) -> FakeResult:
        return FakeResult(TOC_HTML if "livre" in url else LLMS_TXT)

    monkeypatch.setattr(discover, "fetch_text", fake_fetch)
    monkeypatch.setattr(
        discover,
        "load_supplementary_manifest",
        lambda **kwargs: discover.SupplementaryManifest([], [], []),
    )
    manifest_path = tmp_path / "manifest.json"
    argv = [
        "--manifest",
        str(manifest_path),
        "--cache-dir",
        str(tmp_path / ".cache"),
        "--quiet",
    ]

    assert discover.main(argv) == 0
    first = manifest_path.read_text(encoding="utf-8")
    assert json.loads(first)["pages"]

    assert discover.main([*argv, "--check"]) == 0

    manifest_path.write_text(first.replace("introduction", "introductions"), encoding="utf-8")
    assert discover.main([*argv, "--check"]) == 1


def test_main_does_not_write_an_invalid_manifest(tmp_path, monkeypatch) -> None:
    bad_toc = TOC_HTML.replace("Partie 2 &#8211; Fonder", "Partie 5 &#8211; Fonder")

    class FakeResult:
        def __init__(self, text: str) -> None:
            self.text = text

    def fake_fetch(url: str, **kwargs) -> FakeResult:
        return FakeResult(bad_toc if "livre" in url else LLMS_TXT)

    monkeypatch.setattr(discover, "fetch_text", fake_fetch)
    monkeypatch.setattr(
        discover,
        "load_supplementary_manifest",
        lambda **kwargs: discover.SupplementaryManifest([], [], []),
    )
    manifest_path = tmp_path / "manifest.json"

    assert (
        discover.main(
            [
                "--manifest",
                str(manifest_path),
                "--cache-dir",
                str(tmp_path / ".cache"),
                "--quiet",
            ]
        )
        == 1
    )
    assert not manifest_path.exists()
