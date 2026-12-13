# Sources — LFI 2027 programme corpus

This repository is a community-generated Markdown corpus of the official online
*L’Avenir en commun* programme book and related official publications, published on
[melenchon2027.fr](https://melenchon2027.fr/). The corpus has three active collections.
The main book and the 17 HTML supplementary publications are converted. A fourth
collection, `autour-du-programme`, is reserved but not generated while it has no admitted
publication. The supplementary inventory is crawled from the official index pages and
recorded in [`docs/inventory.md`](docs/inventory.md). The
website remains the authoritative source. This repository is not an official publication
or an official transcript.

## Corpus collections

| Collection | Contents | Inventory status |
| --- | --- | --- |
| `livre-principal` | *L’Avenir en commun*, the main programme book | 30 source pages converted |
| `livrets-thematiques` | Official thematic plans | 13 publications converted (40 section files) |
| `plans-investissement` | Official sectoral investment plans | 4 publications converted (16 section files) |
| `autour-du-programme` | Other official programme-related material | Reserved; not generated while empty |

A supplementary publication does not amend or replace the main book. Their inventories
were built only from official collection pages and publication URLs.

For citation, use the main book for formal programme commitments, thematic plans for
thematic detail, and investment plans for production targets, amounts and sectoral
financing. Each citation should name the publication, the section or chapter, the local
file and the official source URL. `autour-du-programme` is reserved and empty: no
document may be attributed to it.

## Discovery inputs

- Official table of contents: <https://melenchon2027.fr/programme/livre/>
- Official thematic-plan index: <https://melenchon2027.fr/programme/plans-thematiques/>
- Official investment-plan index: <https://melenchon2027.fr/programme/plans-investissement/>
- Official site LLM index: <https://melenchon2027.fr/llms.txt>
- Retrieved: 2026-12-13
- HTTP client: `lfi-programme-md/0.1`

The table of contents is the primary source for the book structure. The two official plan
indexes are the discovery source for supplementary publications: their links, in page order,
define which plans are fetched. `llms.txt` is used only as a URL inventory and cross-check
for the main book.

The proof-of-concept pages returned HTTP 200 during inspection: the introduction,
Part 1 Chapter 1, and Part 6 Chapter 3. The full conversion later fetched every page in
the inventory, including all six part pages.

## Supplementary inventory

The detailed supplementary inventory is in [`docs/inventory.md`](docs/inventory.md). It
records the official index URLs, exact titles, canonical URLs, formats, IDs, output
directories and source boundaries. The 17 publications are recorded in `manifest.json` and
converted, with one content file per top-level H2.

| Publication ID | Collection | Title | Sections | Local directory |
| --- | --- | --- | ---: | --- |
| `lfi-2027-thematic-ruralites` | `livrets-thematiques` | Comment nous allons garantir l’égalité pour des ruralités où il fait bon vivre | 3 | `programme/livrets-thematiques/ruralites` |
| `lfi-2027-thematic-esr` | `livrets-thematiques` | Comment nous allons refonder l’enseignement supérieur, la recherche et la formation continue | 4 | `programme/livrets-thematiques/esr` |
| `lfi-2027-thematic-sante` | `livrets-thematiques` | Comment nous allons reconstruire notre système de santé | 3 | `programme/livrets-thematiques/sante` |
| `lfi-2027-thematic-pauvrete` | `livrets-thematiques` | Comment nous allons abolir la pauvreté | 3 | `programme/livrets-thematiques/pauvrete` |
| `lfi-2027-thematic-enfance` | `livrets-thematiques` | Comment nous allons garantir les droits des enfants | 3 | `programme/livrets-thematiques/enfance` |
| `lfi-2027-thematic-mer` | `livrets-thematiques` | Comment nous allons redonner à la mer le goût du futur | 3 | `programme/livrets-thematiques/mer` |
| `lfi-2027-thematic-feminisme` | `livrets-thematiques` | Comment nous allons construire une société féministe et émancipatrice | 3 | `programme/livrets-thematiques/feminisme` |
| `lfi-2027-thematic-handicap` | `livrets-thematiques` | Comment nous allons lever les obstacles à l’accès aux droits et en finir avec le validisme | 3 | `programme/livrets-thematiques/handicap` |
| `lfi-2027-thematic-eau` | `livrets-thematiques` | Comment nous allons faire de l’eau un bien commun | 3 | `programme/livrets-thematiques/eau` |
| `lfi-2027-thematic-condition-animale` | `livrets-thematiques` | Comment nous allons en finir avec la maltraitance animale | 3 | `programme/livrets-thematiques/condition-animale` |
| `lfi-2027-thematic-laicite` | `livrets-thematiques` | Comment nous allons remettre la laïcité au service de l’émancipation | 3 | `programme/livrets-thematiques/laicite` |
| `lfi-2027-thematic-outre-mer` | `livrets-thematiques` | Comment nous allons faire des dits Outre-mer les avant-postes du progrès humain | 3 | `programme/livrets-thematiques/outre-mer` |
| `lfi-2027-thematic-sport` | `livrets-thematiques` | Comment nous allons défendre un sport populaire | 3 | `programme/livrets-thematiques/sport` |
| `lfi-2027-investment-btp-logement` | `plans-investissement` | BTP et logement | 4 | `programme/plans-investissement/btp-logement` |
| `lfi-2027-investment-automobile` | `plans-investissement` | Automobile | 4 | `programme/plans-investissement/automobile` |
| `lfi-2027-investment-textile` | `plans-investissement` | Textile | 4 | `programme/plans-investissement/textile` |
| `lfi-2027-investment-restauration-nature` | `plans-investissement` | Restauration de la nature | 4 | `programme/plans-investissement/restauration-nature` |

## Main-book inventory

| Kind | Count |
| --- | ---: |
| introduction | 1 |
| part | 6 |
| chapter | 23 |
| **total** | **30** |

### Introduction

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| introduction | Introduction : Vers une nouvelle France | <https://melenchon2027.fr/programme/livre/introduction> | `programme/livre-principal/introduction.md` |

### Partie 1 – Pour une bifurcation écologique et sociale

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 1 – Pour une bifurcation écologique et sociale | <https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale> | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/index.md` |
| chapter | Chapitre 1 : Planification écologique | <https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre1> | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/01-planification-ecologique.md` |
| chapter | Chapitre 2 : Produire nous-mêmes pour répondre aux besoins | <https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre2> | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/02-produire-nous-memes-pour-repondre-aux-besoins.md` |
| chapter | Chapitre 3 : Les grands chantiers de la bifurcation écologique | <https://melenchon2027.fr/programme/livre/pour-une-bifurcation-ecologique-et-sociale/chapitre3> | `programme/livre-principal/01-pour-une-bifurcation-ecologique-et-sociale/03-les-grands-chantiers-de-la-bifurcation-ecologique.md` |

### Partie 2 – Une économie au service des besoins

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 2 – Une économie au service des besoins | <https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins> | `programme/livre-principal/02-une-economie-au-service-des-besoins/index.md` |
| chapter | Chapitre 1 : L’ère d’un nouveau collectivisme | <https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre1> | `programme/livre-principal/02-une-economie-au-service-des-besoins/01-l-ere-d-un-nouveau-collectivisme.md` |
| chapter | Chapitre 2 : Partager les richesses | <https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre2> | `programme/livre-principal/02-une-economie-au-service-des-besoins/02-partager-les-richesses.md` |
| chapter | Chapitre 3 : Un pacte productif pour répondre aux besoins | <https://melenchon2027.fr/programme/livre/une-economie-au-service-des-besoins/chapitre3> | `programme/livre-principal/02-une-economie-au-service-des-besoins/03-un-pacte-productif-pour-repondre-aux-besoins.md` |

### Partie 3 – Mettre en sécurité sociale

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 3 – Mettre en sécurité sociale | <https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale> | `programme/livre-principal/03-mettre-en-securite-sociale/index.md` |
| chapter | Chapitre 1 : À chacun selon ses besoins | <https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale/chapitre1> | `programme/livre-principal/03-mettre-en-securite-sociale/01-a-chacun-selon-ses-besoins.md` |
| chapter | Chapitre 2 : Une République de l’égalité réelle et des droits nouveaux | <https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale/chapitre2> | `programme/livre-principal/03-mettre-en-securite-sociale/02-une-republique-de-l-egalite-reelle-et-des-droits-nouveaux.md` |
| chapter | Chapitre 3 : Entrer pleinement dans l’ère de l’émancipation des femmes | <https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale/chapitre3> | `programme/livre-principal/03-mettre-en-securite-sociale/03-entrer-pleinement-dans-l-ere-de-l-emancipation-des-femmes.md` |
| chapter | Chapitre 4 : Faire triompher l’égalité contre le racisme et les discriminations | <https://melenchon2027.fr/programme/livre/mettre-en-securite-sociale/chapitre4> | `programme/livre-principal/03-mettre-en-securite-sociale/04-faire-triompher-l-egalite-contre-le-racisme-et-les-discriminations.md` |

### Partie 4 – Le goût du futur : aux nouvelles frontières de l’humanité

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 4 – Le goût du futur : aux nouvelles frontières de l’humanité | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/index.md` |
| chapter | Chapitre 1 : Les nouveaux droits de l’espèce : protéger les biens communs | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre1> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/01-les-nouveaux-droits-de-l-espece-proteger-les-biens-communs.md` |
| chapter | Chapitre 2 : Élever le niveau d’éducation et de savoirs | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre2> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/02-elever-le-niveau-d-education-et-de-savoirs.md` |
| chapter | Chapitre 3 : Humaniser par la culture et le sport | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre3> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/03-humaniser-par-la-culture-et-le-sport.md` |
| chapter | Chapitre 4 : Faire de la santé un enjeu global | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre4> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/04-faire-de-la-sante-un-enjeu-global.md` |
| chapter | Chapitre 5 : Entrer en mer sans saccage | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre5> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/05-entrer-en-mer-sans-saccage.md` |
| chapter | Chapitre 6 : Mettre le spatial au service de l’intérêt général humain | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre6> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/06-mettre-le-spatial-au-service-de-l-interet-general-humain.md` |
| chapter | Chapitre 7 : Démocratiser la révolution numérique | <https://melenchon2027.fr/programme/livre/le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/chapitre7> | `programme/livre-principal/04-le-gout-du-futur-aux-nouvelles-frontieres-de-l-humanite/07-democratiser-la-revolution-numerique.md` |

### Partie 5 – Fonder la 6e République

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 5 – Fonder la 6e République | <https://melenchon2027.fr/programme/livre/fonder-la-6e-republique> | `programme/livre-principal/05-fonder-la-6e-republique/index.md` |
| chapter | Chapitre 1 : Le pouvoir au peuple | <https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre1> | `programme/livre-principal/05-fonder-la-6e-republique/01-le-pouvoir-au-peuple.md` |
| chapter | Chapitre 2 : Libertés publiques et sûreté | <https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre2> | `programme/livre-principal/05-fonder-la-6e-republique/02-libertes-publiques-et-surete.md` |
| chapter | Chapitre 3 : Une France sans déserts de droits | <https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre3> | `programme/livre-principal/05-fonder-la-6e-republique/03-une-france-sans-deserts-de-droits.md` |

### Partie 6 – Un monde ordonné

| Kind | Title | Source URL | Local path |
| --- | --- | --- | --- |
| part | Partie 6 – Un monde ordonné | <https://melenchon2027.fr/programme/livre/un-monde-ordonne> | `programme/livre-principal/06-un-monde-ordonne/index.md` |
| chapter | Chapitre 1 : Se libérer du libéralisme en Europe | <https://melenchon2027.fr/programme/livre/un-monde-ordonne/chapitre1> | `programme/livre-principal/06-un-monde-ordonne/01-se-liberer-du-liberalisme-en-europe.md` |
| chapter | Chapitre 2 : Une France indépendante au service de la paix | <https://melenchon2027.fr/programme/livre/un-monde-ordonne/chapitre2> | `programme/livre-principal/06-un-monde-ordonne/02-une-france-independante-au-service-de-la-paix.md` |
| chapter | Chapitre 3 : Les nouvelles coopérations de la diplomatie altermondialiste | <https://melenchon2027.fr/programme/livre/un-monde-ordonne/chapitre3> | `programme/livre-principal/06-un-monde-ordonne/03-les-nouvelles-cooperations-de-la-diplomatie-altermondialiste.md` |

## Identifiers

- Collection `livre-principal`
- Publication `lfi-2027-book` (*L’Avenir en commun*)
- Introduction: `lfi-2027-book-introduction`
- Part N: `lfi-2027-book-part-NN`
- Chapter M of part N: `lfi-2027-book-part-NN-chapter-MM`

Identifiers are derived from document position, not from mutable titles. Existing
main-book IDs are preserved after the move to `programme/livre-principal/`. Supplementary
publication IDs and section IDs are recorded in `manifest.json` and listed in the table
above.

## Known source discrepancies and notes

1. **Introduction title.** The table of contents links to it as “Introduction : Vers une
   nouvelle France”; the page’s own `<h1>` reads “Introduction”. The manifest records the
   table-of-contents label for navigation; conversion preserves the page heading as
   published. The difference is documented rather than silently corrected.
2. **Trailing slashes in `llms.txt`.** Its book URLs end in `/`. They are normalized to
   the canonical URL form without a trailing slash for comparison and in the manifest.
3. **Non-breaking spaces in titles.** The source uses a non-breaking space before
   punctuation such as `Chapitre 1&nbsp;:`. Metadata titles normalize these to ordinary
   spaces; extracted page content preserves source punctuation.
4. **Part 5 superscript.** The source writes `6<sup>e</sup> République`; the manifest
   title is the plain-text “6e République”.
5. **Repeated chapter slugs.** Official chapter URLs repeat `chapitre1`, `chapitre2`, …
   within each part. Stable IDs and output paths add the part number, so they remain unique.
6. **Thematic plans, not “booklets”.** The current official index calls the supplementary
   thematic documents “Les plans thématiques”. The repository keeps the collection ID
   `livrets-thematiques` for continuity and uses “Plans thématiques” as its display title.
7. **Mixed supplementary URL prefixes.** Some thematic and investment pages are under
   `/programme/...`, others under `/...`. The canonical URL is the exact link used by the
   official index; do not normalise the prefix.
8. **Stale contribution chapter URLs in `llms.txt`.** Several
   `/programme/synthese-des-contributions/chapitre-*` links from `llms.txt` return 404 or
   are not the current page. The current synthesis page is the canonical source.
9. **Supporting pages excluded from this phase.** The contributions synthesis, the
   auditions page and the coalition agreements page were inspected but are not admitted
   to the corpus. See `docs/inventory.md` for the inclusion boundary and the reasons.
10. **PDF documents are out of scope.** No PDF fetching, extraction or conversion is
    supported, including for the two “Autour du programme” PDFs.

## Per-page metadata

Each converted page records its own `source_url` and `retrieved_at` in YAML
frontmatter. The date above records the Milestone 1 discovery run, not a publication date.
