# Design: LFI 2027 Programme and Publications Markdown Corpus

## 1. Design goals

This repository is a source-faithful Markdown corpus of the official LFI 2027 programme and selected official publications associated with it.

The design prioritises:

1. **Fidelity:** preserve the original French text and source document structure.
2. **Traceability:** every content file identifies its official source.
3. **Navigability:** the root README acts as a complete sitemap, with navigation at collection and publication level.
4. **Stable identity:** documents and sections retain stable IDs when paths or titles change.
5. **Reproducibility:** the existing update pipeline generates deterministic Markdown and indexes.
6. **Simplicity:** Markdown, Git, the existing Python tooling and Nix workflow remain the storage and operating model.

This is a conversion, organisation and indexing project. It does not interpret, evaluate or rewrite the programme.

## 2. Corpus model and source authority

The repository contains four collections. They are separate document collections, not four interchangeable sources of policy authority.

| Collection | Contents | How to use it |
|---|---|---|
| `livre-principal` | *L'Avenir en commun*, the main programme book | Primary source for the programme's formal structure and commitments |
| `livrets-thematiques` | Official thematic plans | Additional detail and policy development on particular subjects |
| `plans-investissement` | Official sectoral investment plans | Sector-specific production, investment and implementation detail |
| `autour-du-programme` | Reserved for other official programme-related material; no publication is currently admitted | Reserved; the directory is not generated while empty |

A supplementary publication does not silently amend or replace the main book. If sources differ, preserve each source faithfully and make the discrepancy visible. Do not reconcile them by rewriting either source.

### Source discovery and authority

For the main book:

| Source | Role |
|---|---|
| Individual official book page | Canonical content |
| Official book table of contents | Canonical titles, hierarchy and reading order |
| Official `llms.txt` | URL discovery only |

For supplementary collections, use official collection landing pages/indexes to discover candidate documents, and the individual official publication page or file as the canonical content source. `llms.txt` is a discovery aid, not proof that every listed URL belongs in this corpus.

Do not crawl the entire campaign site indiscriminately. Record the inclusion rationale and document type for material admitted to `autour-du-programme`.

## 3. Repository layout

```text
/
├── README.md                         # Project overview + generated master sitemap
├── SOURCES.md                         # Source inventory, provenance and discrepancies
├── manifest.json                      # Single corpus manifest
├── docs/
│   ├── design.md
│   ├── plan.md
│   └── ...
├── .agents/
│   └── skills/
│       └── programme-2027/
│           └── SKILL.md
├── tools/
├── tests/
└── programme/
    ├── index.md
    │
    ├── livre-principal/
    │   ├── index.md
    │   ├── introduction.md
    │   ├── partie-01/
    │   │   ├── index.md
    │   │   └── chapitre-01.md
    │   └── ...
    │
    ├── livrets-thematiques/
    │   ├── index.md
    │   └── <publication-slug>/
    │       ├── index.md
    │       ├── 01-<section-slug>.md
    │       └── ...
    │
    ├── plans-investissement/
    │   ├── index.md
    │   └── <publication-slug>/
    │       ├── index.md
    │       └── ...
```

The `autour-du-programme` collection is reserved but is not generated while it has no
admitted publication: no directory or index page is created. PDF documents are out of
scope. Do not add contributions, auditions or coalition pages unless a later decision
explicitly admits them.

Use stable, readable, accent-free slugs. Use numeric prefixes where ordering matters. Keep exact source titles in headings and metadata.

## 4. Navigation architecture

Navigation has four levels:

1. **Root `README.md`:** project landing page and master sitemap.
2. **Corpus `programme/index.md`:** lists the active collections.
3. **Collection `index.md`:** landing page for the collection; lists its publications.
4. **Publication `index.md`:** landing page for the publication; carries its source metadata and lists its sections in source order.
5. **Content Markdown files:** hold the converted source text.

### Root README

The root README is both a human-friendly entry point and the exhaustive sitemap.

It must include:

- A short project description and provenance statement.
- Prominent top-level links to the four collection landing pages.
- A complete document list, grouped by collection and publication, with direct links to every content file.
- Links to `SOURCES.md`, project documentation and the Agent Skill.
- Existing setup, update and test instructions that remain valid.

The complete list is generated from `manifest.json`; it is not maintained by hand.

To preserve existing hand-written README content, the generator should update a delimited section rather than rewrite the entire file:

```markdown
<!-- BEGIN GENERATED SITEMAP -->
...
<!-- END GENERATED SITEMAP -->
```

The generated section should contain both the top-level collection links and the exhaustive nested lists. The text outside the markers remains hand-maintained. If the markers are absent, the generator should fail with an actionable message rather than silently replacing the README.

### Collection and publication navigation

Each collection and publication has a single generated `index.md` landing page. The collection page explains the collection and lists its publications. The publication page identifies its title, collection, official source URL and available source metadata, then lists its sections in source order. There is no duplicate README/index pair; only the repository root uses `README.md`.

Index pages are navigation, not summaries. Any descriptive text must be source-derived and clearly distinguish navigation metadata from source content.

Generate all navigation from the manifest in source order. Do not discover corpus structure by scanning arbitrary output filenames.

## 5. Publication and content-file granularity

A publication is the parent source document. Its Markdown representation may consist of one file or several section files.

### When to split

Split a thematic booklet or investment plan when its source has meaningful chapters or major sections. Use the source's own hierarchy and ordering.

- One publication = one directory.
- One natural chapter or substantial section = one Markdown file.
- Preserve section titles, heading hierarchy and sequence.
- Use numeric filename prefixes for deterministic ordering.
- Record source anchors or page references when they are available and useful.
- Keep a publication-level `index.md`.

Do not split by arbitrary length, page count or paragraph count. Do not invent section titles or boundaries. A short publication or a source with no meaningful internal structure should remain one content file.

The existing main book retains its current page granularity: the existing introduction and chapter pages are moved, not arbitrarily repartitioned.

### Multiple files from one source

A single HTML page may produce multiple Markdown section files. This is valid. Each section must identify its parent publication and source URL, and should record an anchor or heading path when available. The validator must not assume every content file has a globally unique source URL.

## 6. Content-file metadata

Use YAML frontmatter on converted source files. Preserve existing fields where possible and add only metadata supported by the source or manifest.

Example for an existing main-book chapter:

```yaml
---
id: lfi-2027-book-part-01-chapter-01
title: "Titre exact de la page"
document: "L'Avenir en commun"
edition: "2027"
content_type: "programme_chapter"
language: "fr"
part_number: 1
chapter_number: 1
collection_id: "livre-principal"
source_url: "https://melenchon2027.fr/programme/livre/..."
retrieved_at: "YYYY-MM-DD"
conversion:
  method: "html-to-markdown"
  reviewed: false
---
```

Example for a section of a thematic publication:

```yaml
---
id: lfi-2027-thematic-health-section-01
title: "Titre exact de la section"
publication_id: "lfi-2027-thematic-health"
collection_id: "livrets-thematiques"
content_type: "thematic_plan_section"
language: "fr"
source_url: "https://melenchon2027.fr/programme/plans-thematiques/sante/"
source_anchor: "an-anchor-if-present"
section_number: 1
retrieved_at: "YYYY-MM-DD"
conversion:
  method: "html-to-markdown"
  reviewed: false
---
```

The examples are illustrative. Do not invent `source_anchor`, page numbers, publication dates or other fields when the source does not provide them.

Rules:

- Preserve all existing main-book IDs.
- IDs are stable and must not be derived solely from mutable titles or filenames.
- `retrieved_at` means retrieval date, not publication date.
- `reviewed` remains false until a human has checked the conversion.
- Keep canonical source URLs.
- If the source redirects, retain the canonical URL and record the final retrieval URL separately where the existing metadata model supports it.
- Do not claim that the Markdown conversion is an official publication or official transcript.

## 7. Manifest and data model

Maintain one machine-readable `manifest.json` for the whole corpus. The current repository uses schema version 1 with a `pages` array. Extend this model deliberately, with a new schema version, rather than introducing per-collection manifests.

The logical model has three levels:

- **Collection:** one of the four repository collections.
- **Publication:** a source document belonging to one collection.
- **Page/content file:** a Markdown file representing a source page, chapter or section.

A possible top-level shape is:

```json
{
  "schema_version": 2,
  "collections": [],
  "publications": [],
  "pages": []
}
```

The exact fields should fit the current code. At minimum:

**Collection**
- stable ID
- title
- collection type
- output directory
- order

**Publication**
- stable ID
- collection ID
- exact title
- canonical source URL
- source format, when known
- output directory
- document type
- source order
- optional publication metadata supported by the source

**Page/content file**
- stable ID
- publication ID, where applicable
- collection ID
- exact title
- content type
- canonical source URL
- output path
- source order
- optional source anchor, heading path or page range

Existing book records and IDs must be preserved. Their output paths change to `programme/livre-principal/...`; do not create new IDs just because of the migration.

The manifest is the source for repository structure and navigation, not a second store of document text. Source discovery should remain separate from content extraction.

Validation should enforce unique IDs and output paths. Do not enforce global uniqueness of source URLs because several section files may come from one publication URL.

## 8. Fetching, extraction and conversion

Reuse the existing fetch and HTML conversion pipeline where possible.

### HTML sources

- Fetch over HTTPS with a descriptive User-Agent.
- Use bounded timeouts and retries; avoid aggressive concurrency.
- Follow redirects and record relevant retrieval metadata.
- Cache raw source material locally so converter changes can be tested without refetching.
- Prefer semantic article/main containers after inspecting actual HTML.
- Remove only clearly unrelated site chrome.
- Preserve meaningful footnotes, captions, references, tables and links.
- Fail a page with a useful diagnostic if the main content cannot be identified confidently.
- Split thematic and investment publications at their top-level H2 headings. A short summary
  or notice before the first H2 stays with the first section rather than becoming a separate
  file or being dropped.
- Convert single-cell “encart” tables to blockquotes: they are callouts whose cells contain
  paragraphs and lists, which Markdown tables cannot represent. Multi-cell data tables remain
  tables.

Use deterministic HTML-to-Markdown conversion. Do not use an LLM to rewrite or convert source content.

### PDF and other formats

PDF is out of scope. Do not fetch, extract or convert PDF documents, and do not add a PDF
dependency. If a publication is only available as a PDF, record it as out of scope rather
than working around the restriction. Other non-HTML formats are likewise out of scope.

## 9. Generation and determinism

The existing update pipeline remains the orchestration entry point. Extend its generation stage to create:

- Root README sitemap section.
- `programme/index.md`.
- Collection `index.md` pages.
- Publication `index.md` pages.
- Converted content files.

Generation must be deterministic:

- Stable frontmatter key order.
- Stable collection, publication and section order.
- Normalised line endings.
- Stable file naming.
- No volatile timestamps in generated navigation.
- Do not rewrite unchanged files.
- Do not change reviewed content silently when the source changes.

A source change should be reported with the affected publication/section and remain visible in Git diff. Preserve the existing review/change-gate workflow.

## 10. Source documentation

`SOURCES.md` records the corpus provenance and inventory. It should distinguish:

- Main programme book pages.
- Thematic booklets.
- Investment plans.
- Supporting material under `autour-du-programme`.

For each publication/page, record the official title, canonical URL, source format and retrieval information where available. Record known discrepancies, redirects, unavailable sources and conversion limitations.

Do not add unsupported publication dates, authors, page counts or source claims.

## 11. Agent Skill behaviour

The existing Agent Skill should be extended, not replaced.

It should:

- Search the relevant collection and its generated indexes before answering.
- Treat `livre-principal` as the central source for formal programme commitments.
- Use thematic plans and investment plans for additional detail, while identifying which publication supports each claim.
- Treat `autour-du-programme` according to each document's provenance and type; supporting material must not be represented automatically as official programme commitments.
- Open the exact Markdown file and relevant section before quoting or making a source-specific claim.
- Cite the publication title, section/chapter, local file path and official source URL.
- Distinguish verbatim quotation from paraphrase.
- Surface contradictions between sources instead of silently resolving them.
- Never invent a position, quotation, page number or publication date.

The skill should describe the expanded corpus as the LFI 2027 programme and related official publications, not just the main book.

## 12. Validation and quality gates

### Manifest integrity

- Every collection, publication and content file has a unique stable ID.
- Every publication references an existing collection.
- Every content file references a valid collection and, where applicable, publication.
- Output paths are unique and remain within the repository.
- Required titles, source URLs and output paths are present.
- Ordering is explicit and deterministic.
- Multiple section files may share one source URL.

### Migration integrity

- Every existing main-book ID remains present.
- Every former book output path maps to exactly one new `programme/livre-principal/` path.
- No old main-book path remains in active links, tests, docs, generated files or skill instructions.
- No duplicate legacy copy remains after migration.

### Navigation integrity

- Every root README sitemap link resolves.
- All four collection links are present.
- Every publication and content file appears in the appropriate complete list.
- Collection and publication indexes link to all children in source order.
- All relative Markdown links resolve.
- Generated navigation is reproducible.

### Content integrity

- Valid frontmatter and source URL.
- Exact source title and expected heading hierarchy.
- No empty or suspiciously short output.
- No obvious site navigation, footer or cookie-banner text.
- Meaningful tables, lists, footnotes, captions, references and links are retained.
- Recorded anchors/page references correspond to the source.
- Conversion differences are reported for review.

Distinguish errors from warnings. Missing files, duplicate IDs and broken local links are errors. Unusual table conversion or uncertain OCR may be warnings requiring human review.

## 13. Existing tools and operating model

Keep the existing Python tooling, tests and Nix development environment. Extend rather than replace them without a clear reason.

The repository currently documents:

- `python -m tools.update`
- `python -m tools.update --offline`
- `python -m tools.update --check`
- `python -m tools.update --refresh`
- `nix run .#tests`

Verify the actual implementation and flags before changing documentation. Preserve the existing local cache and offline workflow.

No database, hosted service, external LLM API or vector index is required.

## 14. Design acceptance criteria

The design is implemented correctly when:

- The active collections have clear, distinct roles under `programme/`.
- The existing book is migrated to `programme/livre-principal/` with its IDs and source text preserved.
- Publications are represented as coherent parent documents, with natural section-level files where appropriate.
- The root README contains top-level collection links and a complete, generated list of publications and content files.
- Collection and publication `index.md` pages are generated from the single manifest.
- Every content file is traceable to an official source.
- The Agent Skill distinguishes the evidential roles of the collections and cites exact files and sources.
- The update process is deterministic, idempotent and reviewable.
- Validation catches missing content, broken navigation and migration omissions.
- The corpus remains useful without an AI agent, database or hosted service.
