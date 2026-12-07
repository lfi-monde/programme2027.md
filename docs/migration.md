# Migration to the collection layout

This note records the Milestone 1 inventory and the Milestone 2 move of the existing main
book from the flat `programme/` layout to `programme/livre-principal/`.

## Before the migration

- Manifest schema: version 1 with a single `pages` array.
- Collections: none.
- Publications: none.
- Content: 1 introduction, 6 parts, 23 chapters (30 pages).
- IDs: all prefixed `lfi-2027-book-`.
- Paths: `programme/introduction.md`, `programme/<NN-slug>/index.md`, and
  `programme/<NN-slug>/<NN-slug>.md`.

No ID, title, canonical URL or reading order changed during the move.

## Path mapping

The rule is a single prefix change: `programme/` becomes
`programme/livre-principal/`. The complete mapping is below.

| ID | Old path | New path |
| --- | --- | --- |
| `lfi-2027-book-introduction` | `programme/introduction.md` | `programme/livre-principal/introduction.md` |
| `lfi-2027-book-part-01` | `programme/01-pour-une-bifurcation-ecologique-et-sociale/index.md` | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/index.md` |
| `lfi-2027-book-part-01-chapter-01` | `programme/01-pour-une-bifurcation-ecologique-et-sociale/01-planification-ecologique.md` | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/01-planification-ecologique.md` |
| `lfi-2027-book-part-01-chapter-02` | `programme/01-pour-une-bifurcation-ecologique-et-sociale/02-produire-nous-memes-pour-repondre-aux-besoins.md` | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/02-produire-nous-memes-pour-repondre-aux-besoins.md` |
| `lfi-2027-book-part-01-chapter-03` | `programme/01-pour-une-bifurcation-ecologique-et-sociale/03-les-grands-chantiers-de-la-bifurcation-ecologique.md` | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/03-les-grands-chantiers-de-la-bifurcation-ecologique.md` |
| `lfi-2027-book-part-02` | `programme/02-une-economie-au-service-des-besoins/index.md` | `programme/livre-principal/02-une-economie-au-service-des-besoins/index.md` |
| `lfi-2027-book-part-02-chapter-01` | `programme/02-une-economie-au-service-des-besoins/01-l-ere-d-un-nouveau-collectivisme.md` | `programme/livre-principal/02-une-economie-au-service-des-besoins/01-l-ere-d-un-nouveau-collectivisme.md` |
| `lfi-2027-book-part-02-chapter-02` | `programme/02-une-economie-au-service-des-besoins/02-partager-les-richesses.md` | `programme/livre-principal/02-une-economie-au-service-des-besoins/02-partager-les-richesses.md` |
| `lfi-2027-book-part-02-chapter-03` | `programme/02-une-economie-au-service-des-besoins/03-un-pacte-productif-pour-repondre-aux-besoins.md` | `programme/livre-principal/02-une-economie-au-service-des-besoins/03-un-pacte-productif-pour-repondre-aux-besoins.md` |
| `lfi-2027-book-part-03` | `programme/03-mettre-en-securite-sociale/index.md` | `programme/livre-principal/03-mettre-en-securite-sociale/index.md` |
| `lfi-2027-book-part-03-chapter-01` | `programme/03-mettre-en-securite-sociale/01-a-chacun-selon-ses-besoins.md` | `programme/livre-principal/03-mettre-en-securite-sociale/01-a-chacun-selon-ses-besoins.md` |
| `lfi-2027-book-part-03-chapter-02` | `programme/03-mettre-en-securite-sociale/02-une-republique-de-l-egalite-reelle-et-des-droits-nouveaux.md` | `programme/livre-principal/03-mettre-en-securite-sociale/02-une-republique-de-l-egalite-reelle-et-des-droits-nouveaux.md` |
| `lfi-2027-book-part-03-chapter-03` | `programme/03-mettre-en-securite-sociale/03-entrer-pleinement-dans-l-ere-de-l-emancipation-des-femmes.md` | `programme/livre-principal/03-mettre-en-securite-sociale/03-entrer-pleinement-dans-l-ere-de-l-emancipation-des-femmes.md` |
| `lfi-2027-book-part-03-chapter-04` | `programme/03-mettre-en-securite-sociale/04-faire-triompher-l-egalite-contre-le-racisme-et-les-discriminations.md` | `programme/livre-principal/03-mettre-en-securite-sociale/04-faire-triompher-l-egalite-contre-le-racisme-et-les-discriminations.md` |
| `lfi-2027-book-part-04` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/index.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/index.md` |
| `lfi-2027-book-part-04-chapter-01` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/01-les-nouveaux-droits-de-l-espece-proteger-les-biens-communs.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/01-les-nouveaux-droits-de-l-espece-proteger-les-biens-communs.md` |
| `lfi-2027-book-part-04-chapter-02` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/02-elever-le-niveau-d-education-et-de-savoirs.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/02-elever-le-niveau-d-education-et-de-savoirs.md` |
| `lfi-2027-book-part-04-chapter-03` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/03-humaniser-par-la-culture-et-le-sport.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/03-humaniser-par-la-culture-et-le-sport.md` |
| `lfi-2027-book-part-04-chapter-04` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/04-faire-de-la-sante-un-enjeu-global.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/04-faire-de-la-sante-un-enjeu-global.md` |
| `lfi-2027-book-part-04-chapter-05` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/05-entrer-en-mer-sans-saccage.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/05-entrer-en-mer-sans-saccage.md` |
| `lfi-2027-book-part-04-chapter-06` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/06-mettre-le-spatial-au-service-de-l-interet-general-humain.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/06-mettre-le-spatial-au-service-de-l-interet-general-humain.md` |
| `lfi-2027-book-part-04-chapter-07` | `programme/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/07-democratiser-la-revolution-numerique.md` | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/07-democratiser-la-revolution-numerique.md` |
| `lfi-2027-book-part-05` | `programme/05-fonder-la-6e-republique/index.md` | `programme/livre-principal/05-fonder-la-6e-republique/index.md` |
| `lfi-2027-book-part-05-chapter-01` | `programme/05-fonder-la-6e-republique/01-le-pouvoir-au-peuple.md` | `programme/livre-principal/05-fonder-la-6e-republique/01-le-pouvoir-au-peuple.md` |
| `lfi-2027-book-part-05-chapter-02` | `programme/05-fonder-la-6e-republique/02-libertes-publiques-et-surete.md` | `programme/livre-principal/05-fonder-la-6e-republique/02-libertes-publiques-et-surete.md` |
| `lfi-2027-book-part-05-chapter-03` | `programme/05-fonder-la-6e-republique/03-une-france-sans-deserts-de-droits.md` | `programme/livre-principal/05-fonder-la-6e-republique/03-une-france-sans-deserts-de-droits.md` |
| `lfi-2027-book-part-06` | `programme/06-un-monde-ordonne/index.md` | `programme/livre-principal/06-un-monde-ordonne/index.md` |
| `lfi-2027-book-part-06-chapter-01` | `programme/06-un-monde-ordonne/01-se-liberer-du-liberalisme-en-europe.md` | `programme/livre-principal/06-un-monde-ordonne/01-se-liberer-du-liberalisme-en-europe.md` |
| `lfi-2027-book-part-06-chapter-02` | `programme/06-un-monde-ordonne/02-une-france-independante-au-service-de-la-paix.md` | `programme/livre-principal/06-un-monde-ordonne/02-une-france-independante-au-service-de-la-paix.md` |
| `lfi-2027-book-part-06-chapter-03` | `programme/06-un-monde-ordonne/03-les-nouvelles-cooperations-de-la-diplomatie-altermondialiste.md` | `programme/livre-principal/06-un-monde-ordonne/03-les-nouvelles-cooperations-de-la-diplomatie-altermondialiste.md` |

The old `programme/index.md` was replaced by generated collection and publication indexes;
it was not moved.

## Manifest migration

- `schema_version` changed from `1` to `2`.
- Added `collections`: `livre-principal`, `livrets-thematiques`, `plans-investissement`.
  `autour-du-programme` was initially listed but removed while it had no admitted
  publication; it is added back only when one is admitted.
- Added `publications`: `lfi-2027-book` in `livre-principal`.
- Every page gained `collection_id`, `publication_id` and `content_type`.
- Existing page IDs and canonical URLs were preserved.
- Duplicate source URLs are no longer rejected, so several section files can come from one
  publication URL in later phases.

## References updated

Hard-coded paths and assumptions were updated in:

- `tools/discover.py` — manifest construction and validation;
- `tools/convert.py` — frontmatter collection/publication fields;
- `tools/generate.py` — collection, publication and corpus sitemap generation;
- `tools/validate.py` — publication-aware validation and sitemap checks;
- `tests/` — fixtures and expectations;
- `README.md`, `SOURCES.md`, `docs/conversion.md`;
- `.agents/skills/programme-2027/SKILL.md`.

The generated content tree contains no duplicate copies of old paths. `tools.validate`
reports any stray Markdown file under `programme/` that the manifest does not account for.
