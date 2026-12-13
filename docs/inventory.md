# Supplementary publication inventory

Inventory of the official publications that populate the three supplementary collections.
The publication lists are crawled from the two official plan indexes and recorded here with
the inclusion decisions. `manifest.json` remains authoritative; this page is a dated
snapshot for review.

Retrieved on 2026-12-13 from the official site.

## Discovery sources

| Source | Role |
| --- | --- |
| <https://melenchon2027.fr/programme/plans-thematiques/> | Official index of thematic plans |
| <https://melenchon2027.fr/programme/plans-investissement/> | Official index of productive investment plans |
| <https://melenchon2027.fr/programme/decouvrir/> | Official programme landing page; links the supporting material and the “construction du programme” pages |
| <https://melenchon2027.fr/programme/les-accords-de-coalition/> | Official coalition agreements page; inspected and excluded from this phase |
| <https://melenchon2027.fr/page-sitemap.xml> | Official page inventory, used to confirm that the current 2027 programme pages are covered |

`llms.txt` was used only as a discovery aid. It is not the canonical structure for these
collections.

## Inclusion boundary

### Admitted

- The 13 publications listed on the official thematic-plans index.
- The 4 publications listed on the official investment-plans index.
- No publication is admitted to `autour-du-programme` in this phase.

A supplementary publication does not amend the main book. Its type and provenance must be
visible in navigation and citation.

### Not admitted in this phase

- The historical 2022 and 2025 corpus: 2025 book, 2022 booklets and plans, NUPES 2022,
  NFP 2024, and the FALC 2022 version.
- News posts, communiqués, event and meeting pages, campaign material, and the
  `comment-a-ete-concu-le-programme/` explanatory page.
- Images, cover files, logos and other page assets.
- PDF documents. PDF is out of scope: no PDF fetching, extraction or conversion is
  supported. This includes the two “Autour du programme” PDFs.
- The contributions synthesis page. It summarises citizen contributions and is not an
  adopted programme publication; it is excluded from this phase.
- The programmatic auditions page. It contains official summaries only, with no transcript
  text, and is excluded from this phase.
- The coalition agreements page. These are political agreements with other parties rather
  than programme documents, and are excluded from this phase.
- Audiovisual recordings without an official transcript.
- The `/programme/2022-2025/comparateur-*` pages. They are historical comparison pages,
  are not linked from the current 2027 programme indexes, and are deferred unless a later
  decision explicitly admits them.

This boundary keeps the corpus on current official 2027 programme documents and avoids
crawling the wider campaign site.

## Inventory summary

| Collection | Publications | Source formats | Proposed content files |
| --- | ---: | --- | ---: |
| `livrets-thematiques` | 13 | HTML | 40 |
| `plans-investissement` | 4 | HTML | 16 |
| **total** | **17** | | **56** |

The file counts are proposed section counts, not current repository files. They follow the
source’s natural section boundaries. `autour-du-programme` is reserved but has no admitted
publication, so it is not included in this inventory and is not generated.

## Plans thématiques

The official index calls these documents “Les plans thématiques”. The repository collection
ID remains `livrets-thematiques` for continuity; its display title is “Plans thématiques”.

All 13 are HTML pages with full text in an `<article>` element. Each has a single H1 and
several H2 sections. Tables and lists occur in the source and must be preserved.

| Publication ID | Exact title | Canonical URL | H2 sections | Proposed output directory |
| --- | --- | --- | ---: | --- |
| `lfi-2027-thematic-ruralites` | Comment nous allons garantir l’égalité pour des ruralités où il fait bon vivre | <https://melenchon2027.fr/programme/plans-thematiques/ruralite/> | 3 | `programme/livrets-thematiques/ruralites` |
| `lfi-2027-thematic-esr` | Comment nous allons refonder l’enseignement supérieur, la recherche et la formation continue | <https://melenchon2027.fr/programme/plans-thematiques/esr/> | 4 | `programme/livrets-thematiques/esr` |
| `lfi-2027-thematic-sante` | Comment nous allons reconstruire notre système de santé | <https://melenchon2027.fr/programme/plans-thematiques/sante/> | 3 | `programme/livrets-thematiques/sante` |
| `lfi-2027-thematic-pauvrete` | Comment nous allons abolir la pauvreté | <https://melenchon2027.fr/plans-thematiques/pauvrete/> | 3 | `programme/livrets-thematiques/pauvrete` |
| `lfi-2027-thematic-enfance` | Comment nous allons garantir les droits des enfants | <https://melenchon2027.fr/plans-thematiques/enfance/> | 3 | `programme/livrets-thematiques/enfance` |
| `lfi-2027-thematic-mer` | Comment nous allons redonner à la mer le goût du futur | <https://melenchon2027.fr/programme/plans-thematiques/mer/> | 3 | `programme/livrets-thematiques/mer` |
| `lfi-2027-thematic-feminisme` | Comment nous allons construire une société féministe et émancipatrice | <https://melenchon2027.fr/programme/plans-thematiques/feminisme/> | 3 | `programme/livrets-thematiques/feminisme` |
| `lfi-2027-thematic-handicap` | Comment nous allons lever les obstacles à l’accès aux droits et en finir avec le validisme | <https://melenchon2027.fr/programme/plans-thematiques/handicap/> | 3 | `programme/livrets-thematiques/handicap` |
| `lfi-2027-thematic-eau` | Comment nous allons faire de l’eau un bien commun | <https://melenchon2027.fr/programme/plans-thematiques/eau/> | 3 | `programme/livrets-thematiques/eau` |
| `lfi-2027-thematic-condition-animale` | Comment nous allons en finir avec la maltraitance animale | <https://melenchon2027.fr/programme/plans-thematiques/condition-animale/> | 3 | `programme/livrets-thematiques/condition-animale` |
| `lfi-2027-thematic-laicite` | Comment nous allons remettre la laïcité au service de l’émancipation | <https://melenchon2027.fr/programme/plans-thematiques/laicite/> | 3 | `programme/livrets-thematiques/laicite` |
| `lfi-2027-thematic-outre-mer` | Comment nous allons faire des dits Outre-mer les avant-postes du progrès humain | <https://melenchon2027.fr/programme/plans-thematiques/outre-mer/> | 3 | `programme/livrets-thematiques/outre-mer` |
| `lfi-2027-thematic-sport` | Comment nous allons défendre un sport populaire | <https://melenchon2027.fr/programme/plans-thematiques/sport/> | 3 | `programme/livrets-thematiques/sport` |

## Plans d’investissement

All four are HTML pages with full text in an `<article>` element. Each has four H2
sections, including a final section linking the plan back to measures in *L’Avenir en
commun*. Tables and lists occur in the source and must be preserved.

| Publication ID | Exact title | Canonical URL | H2 sections | Proposed output directory |
| --- | --- | --- | ---: | --- |
| `lfi-2027-investment-btp-logement` | BTP et logement | <https://melenchon2027.fr/programme/plans-investissement/btp-logement/> | 4 | `programme/plans-investissement/btp-logement` |
| `lfi-2027-investment-automobile` | Automobile | <https://melenchon2027.fr/programme/plans-investissement/automobile/> | 4 | `programme/plans-investissement/automobile` |
| `lfi-2027-investment-textile` | Textile | <https://melenchon2027.fr/programme/plans-investissement/textile/> | 4 | `programme/plans-investissement/textile` |
| `lfi-2027-investment-restauration-nature` | Restauration de la nature | <https://melenchon2027.fr/programme/plans-investissement/restauration-nature/> | 4 | `programme/plans-investissement/restauration-nature` |

## Autour du programme

The collection is reserved for other official programme-related material but is not
materialised while it has no admitted publication: no directory or index page is
generated. Add the collection definition back only when a first publication is admitted.

- The two “Autour du programme” documents are PDFs. PDF is out of scope, so they are not
  fetched, extracted or converted.
- The contributions synthesis, the auditions summaries and the coalition agreements were
  inspected but are excluded from this phase. They must not be converted until a later
  decision explicitly admits them.

## Proposed section granularity

| Source type | Split rule | Files |
| --- | --- | ---: |
| Thematic plan | One file per top-level H2 section, in source order | 40 |
| Investment plan | One file per top-level H2 section, in source order | 16 |

Do not split by word count. If conversion shows that a section is not a real document
boundary, keep it with its parent section instead.

## Conversion implications

- The book converter currently requires a `<main>` element with book-specific classes.
  Thematic and investment pages use `<article>`. New source-type extractors are required.
- The thematic and investment pages contain tables. The converter must preserve them or
  fail visibly rather than silently dropping rows. Single-cell “encart” callouts become
  blockquotes because their cells contain paragraphs and lists; multi-cell data tables
  remain Markdown tables.
- Content before the first H2 (an investment “Bilan/Objectifs” summary or an accessibility
  notice) stays with the first section page, so each publication has exactly one page per
  H2 section.
- No PDF extraction path is required or permitted. No extractor is needed for multiple
  sections sharing one URL, or for generic Elementor containers.
- Source URLs use mixed prefixes: some thematic and investment pages are under
  `/programme/...`, others under `/...`. Keep the exact canonical URL from the official
  index rather than normalising the prefix.

## Decisions

Decided on 2026-12-07:

1. The `livrets-thematiques` display title becomes “Plans thématiques” to match the
   official index. The collection ID remains `livrets-thematiques`.
2. The coalition agreements are excluded from this phase.
3. The historical `/programme/2022-2025/comparateur-*` pages remain excluded.
4. The programmatic auditions page is excluded from this phase.
5. The contributions synthesis is excluded from this phase.
6. PDF documents are out of scope; no PDF fetching, extraction or conversion is supported.
7. The `autour-du-programme` collection is reserved and not generated until it has an
   admitted publication.
8. The proposed publication IDs and output directories are accepted as listed above.
9. The publication lists are crawled from the official plan indexes on each discovery run;
   new index entries are fetched automatically. The historical `ruralite` URL keeps the
   `ruralites` publication ID and output directory through an explicit override.

The 17 publications and their 56 section records are now in `manifest.json`, and the
conversion pipeline handles `<article>` sections.
