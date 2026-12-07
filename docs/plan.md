# Plan: LFI 2027 Programme and Publications Markdown Corpus

## 1. Objective

Evolve the existing repository into a source-faithful, navigable Markdown corpus covering:

1. The main 2027 programme book, *L'Avenir en commun*.
2. Official thematic booklets.
3. Official investment plans.
4. Other official material directly related to the programme, collected under **Autour du programme**.

The repository remains a Markdown-first archive and index. Its purpose is to make the original documents easy to browse, search, cite and use as source material. It is not an interpretation or rewriting of the programme.

The work includes a deliberate migration of the existing book from `programme/` into `programme/livre-principal/`, and a generated root `README.md` that acts as the complete repository sitemap.

## 2. Scope and principles

### In scope

- Migrate the existing book files to `programme/livre-principal/`.
- Preserve existing book page IDs, canonical source URLs, French titles, source text and reading order.
- Add the three supplementary collections under `programme/`.
- Inventory official publications before converting them.
- Convert publications into Markdown, splitting them at meaningful source chapter or section boundaries where appropriate.
- Maintain one manifest for all collections and their content files.
- Generate the root sitemap and collection-level navigation from that manifest.
- Extend the existing update pipeline, validation and Agent Skill to cover the expanded corpus.
- Keep all changes reviewable through Git.

### Out of scope

- RAG, embeddings, vector databases, reranking or a database.
- Automatic summaries, paraphrases, translations or political analysis.
- Extracting individual measures into a separate ontology.
- Inventing thematic classifications or cross-document relationships.
- Adding speeches, interviews, social-media posts, news or parliamentary records unless a later scope explicitly admits them.
- Treating supplementary publications as amendments to the main programme book.

### Core principles

- **Source fidelity:** preserve original French wording, hierarchy, links, tables, notes and punctuation.
- **Traceability:** every content file points to its official source.
- **Stable identity:** IDs identify source documents or sections, not their current filenames.
- **Document-first organisation:** a publication remains a coherent publication even when its chapters are stored in separate files.
- **Reproducibility:** generation is deterministic and idempotent.
- **Reviewability:** meaningful changes appear in Git diffs; failed or uncertain conversions are reported.
- **Simplicity:** Markdown, Git and the existing Python/Nix toolchain remain sufficient.

## 3. Target repository structure

```text
/
├── README.md                         # Project overview + generated master sitemap
├── SOURCES.md                        # Source inventory and provenance
├── manifest.json                     # One corpus manifest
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
    ├── README.md                     # Collection overview and links
    ├── index.md                      # Generated collection index
    │
    ├── livre-principal/
    │   ├── README.md
    │   ├── index.md
    │   ├── introduction.md
    │   ├── partie-01/
    │   │   ├── README.md
    │   │   ├── index.md
    │   │   └── chapitre-01.md
    │   └── ...
    │
    ├── livrets-thematiques/
    │   ├── README.md
    │   ├── index.md
    │   ├── <publication-slug>/
    │   │   ├── README.md
    │   │   ├── index.md
    │   │   ├── 01-<section-slug>.md
    │   │   └── ...
    │   └── ...
    │
    ├── plans-investissement/
    │   ├── README.md
    │   ├── index.md
    │   └── <publication-slug>/
    │       ├── README.md
    │       ├── index.md
    │       └── ...
    │
    └── autour-du-programme/
        ├── README.md
        ├── index.md
        ├── synthese-des-contributions/
        ├── auditions-programmatiques/
        ├── comparateurs/
        └── ...
```

This is the target convention, not a claim that every illustrative subdirectory or publication has already been inventoried. Add only collections and documents supported by official sources.

Use readable, accent-free slugs and numeric prefixes where ordering matters. Keep exact French titles in frontmatter and headings.

### Collection meanings

| Directory | Meaning |
|---|---|
| `livre-principal/` | The central programme book, *L'Avenir en commun* |
| `livrets-thematiques/` | Official thematic policy booklets |
| `plans-investissement/` | Official sectoral investment plans |
| `autour-du-programme/` | Other official programme-related supporting material |

`Autour du programme` is a heterogeneous collection. Its contents should be classified by document type where that helps navigation. Do not imply that contributions, hearings or comparisons have the same status as formal programme commitments.

## 4. Root README sitemap

The root `README.md` must be useful as both the project landing page and the complete sitemap.

It should contain:

1. A concise project description and provenance note.
2. A **Collections** section with prominent links to the four collection landing pages.
3. A **Complete document index** listing every publication and every content file, grouped by collection and publication, preserving source order.
4. Links to repository documentation, source methodology and the Agent Skill.
5. The existing practical instructions for updating and testing the corpus, retained where still accurate.

Generate the sitemap from `manifest.json`; do not maintain the exhaustive document list manually.

To avoid overwriting hand-written project information, either:
- have the generator update a clearly delimited generated section in `README.md`, leaving text outside the markers untouched; or
- render the complete README from a maintained template.

Prefer the delimited generated section if the existing README already contains useful hand-written material. Use explicit markers such as:

```markdown
<!-- BEGIN GENERATED SITEMAP -->
...
<!-- END GENERATED SITEMAP -->
```

The generated section should include direct links to chapter files, not only publication landing pages. It must remain readable rather than becoming a raw dump of metadata.

## 5. Publication and chapter granularity

### Split at natural boundaries

Thematic booklets and investment plans should be split into smaller Markdown files when the source has a meaningful chapter or major-section structure.

For each publication:

- One publication gets one directory.
- Its `README.md` identifies the publication, source URL, collection and navigation.
- Its `index.md` lists all sections in source order.
- Each natural chapter or substantial section gets one Markdown file.
- Preserve the original hierarchy and headings.
- Use numeric prefixes for stable ordering.
- Include source anchors or page references only when they genuinely exist in the source.

Do not split by arbitrary word count, page count or paragraph count. Do not invent chapter titles or boundaries.

If a source is short or has no meaningful internal structure, keep it in one Markdown file rather than creating artificial fragments. If a single source HTML page contains multiple natural sections, section-level files may share the same source URL; record the source anchor or extraction selector where useful.

The main book migration should preserve its existing page granularity: existing introduction and chapter pages remain separate files, merely relocated.

### Stable IDs

- Preserve all existing main-book IDs unchanged.
- Give each newly inventoried publication a stable publication ID.
- Give each split section a stable content ID derived from its parent publication and source position/anchor, not its mutable display title.
- A filename or title change must not silently create a new identity.

## 6. Source discovery and inventory

Use official sources only for corpus admission.

For the main book, retain the established hierarchy:

1. Individual official book pages: canonical content.
2. Official book table of contents: canonical structure and reading order.
3. Official `llms.txt`: discovery aid, not canonical content.

For supplementary collections:

1. Official collection landing pages and indexes identify candidate publications.
2. Individual official publication pages/files are the canonical content.
3. `llms.txt` may help discover URLs but does not, by itself, prove that a URL belongs in the corpus.

Do not crawl the entire campaign website indiscriminately. Inventory candidates from the relevant official collection pages, then record each admitted document's title, type, canonical URL, format, collection and available publication metadata.

Do not invent publication dates, authors, page numbers or document categories. Record uncertain or conflicting source information in `SOURCES.md`.

Before conversion, produce a reviewable inventory for each supplementary collection. Do not assume the number of booklets or investment plans from a partial list.

## 7. Implementation sequence

### Milestone 1 — Confirm current corpus and migration map

1. Inspect the current `manifest.json`, generated files, tools, tests, Agent Skill and documentation.
2. Record the current book IDs and output paths.
3. Map every existing book file to its new `programme/livre-principal/...` path.
4. Identify every hard-coded old path in code, tests, documentation, Markdown links and skill instructions.
5. Record a before-migration inventory so the move can be checked for omissions.

**Exit criteria:** a complete old-path-to-new-path mapping, with all existing IDs accounted for.

### Milestone 2 — Migrate the main book

1. Move the existing book files under `programme/livre-principal/`.
2. Preserve their content and frontmatter, changing only fields that must reflect the new location or updated schema.
3. Update manifest output paths without changing existing IDs or canonical URLs.
4. Update internal links, collection indexes, generated navigation, tests, documentation and Agent Skill paths.
5. Remove obsolete old-layout files once the new paths are verified; do not keep duplicate copies.

**Exit criteria:** all existing book pages are present at the new paths, all IDs are preserved, and no active reference points to the old layout.

### Milestone 3 — Generalise the manifest and generator

1. Extend the existing manifest model to represent collections, publications and content files/sections.
2. Preserve existing main-book records and IDs.
3. Associate each content file with its collection and, where applicable, its parent publication.
4. Support several section files originating from one source URL.
5. Generate collection landing pages, publication READMEs/indexes and the root README sitemap from the manifest.
6. Keep generation deterministic and compatible with the existing update workflow.

**Exit criteria:** the main book can be represented and regenerated using the new model; root and collection navigation are generated correctly.

### Milestone 4 — Inventory supplementary publications

1. Inspect the official thematic-plans index and individual publication links.
2. Inspect the official investment-plans index and individual publication links.
3. Identify other programme-related supporting material suitable for `autour-du-programme`.
4. Classify each candidate by source type and collection.
5. Record canonical URLs, titles, formats and available source metadata.
6. Review the inventory before bulk conversion.

**Exit criteria:** an explicit, source-backed inventory with no guessed entries and a documented inclusion boundary for `autour-du-programme`.

### Milestone 5 — Convert supplementary publications

1. Inspect the source format for each publication (HTML, PDF or other).
2. Reuse the current HTML conversion pipeline where appropriate.
3. Add a PDF extraction path only where needed; preserve page references when available and useful.
4. Identify natural chapter/section boundaries from the source.
5. Split only at those boundaries.
6. Preserve exact wording, heading order, tables, lists, links, notes and references.
7. Generate publication landing pages and section indexes.
8. Mark conversions as unreviewed until checked.

**Exit criteria:** each inventoried publication has a traceable Markdown representation, with sensible section granularity and no unexplained extraction loss.

### Milestone 6 — Update the Agent Skill and source documentation

1. Extend the existing skill to search all four collections.
2. Explain the different evidential roles of the main book, thematic booklets, investment plans and supporting material.
3. Require citations to identify the publication, section, local file and official source URL.
4. Make clear that a supplementary publication does not silently amend the main book.
5. Update `SOURCES.md` and the repository documentation to reflect the expanded scope.

**Exit criteria:** an agent can discover and cite material across collections without confusing their authority or document types.

### Milestone 7 — Validate, review and publish

1. Run the full update pipeline and test suite.
2. Validate every manifest record and generated path.
3. Check all local Markdown links, including the root sitemap.
4. Review representative pages from each collection and each source format.
5. Inspect the Git diff for the migration and generated files.
6. Confirm a second unchanged run produces no unnecessary changes.
7. Update usage instructions and commit the completed migration.

**Exit criteria:** the repository is navigable from the root, reproducible from a clean checkout, and has no unexplained missing documents or broken links.

## 8. Manifest and compatibility requirements

The repository should continue to use one manifest, not one manifest per collection.

The current manifest is `manifest.json` with `schema_version: 1` and a `pages` array. Evolve it deliberately to a new schema version. The exact JSON shape should be chosen to fit the existing implementation, but it must represent:

- Collections and their purpose/order.
- Publications and their parent collection.
- Content files or sections and their parent publication, where applicable.
- Stable IDs, exact titles, canonical source URLs, output paths and source order.
- Content/source type and format where known.
- Optional source anchors or page references when available.

A possible logical shape is:

```json
{
  "schema_version": 2,
  "collections": [],
  "publications": [],
  "pages": []
}
```

The existing `pages` records can be extended with fields such as `collection_id`, `publication_id`, `content_type` and `order`. Keep existing book IDs. Avoid an unnecessary all-at-once rewrite of the data model if a compatible extension is simpler.

Do not enforce a global uniqueness constraint on source URLs: several section files may be extracted from one publication URL. Instead, enforce uniqueness of stable IDs and output paths, and validate source URL/anchor combinations as appropriate.

If a schema migration is required, provide a clear migration path and tests. Do not retain duplicate legacy records merely to simulate compatibility after all paths have moved.

## 9. Existing tooling and commands

Extend the existing tools rather than replacing them without cause.

The repository currently documents:

- `python -m tools.update` to refresh the manifest, convert pages, generate navigation and validate.
- `python -m tools.update --offline` for cached/offline operation.
- `python -m tools.update --check` to check without writing.
- `python -m tools.update --refresh` to refresh sources.
- `nix run .#tests` to run tests and the configured pre-commit checks.

Confirm actual CLI flags and behaviour in the implementation before changing documentation. Preserve the Nix flake development workflow and minimal Python dependency set.

## 10. Validation requirements

The validator must cover the expanded corpus.

### Manifest and inventory

- Unique stable IDs.
- Unique output paths.
- Every content record belongs to a valid collection.
- Every section belongs to a valid publication where required.
- Every publication belongs to one valid collection.
- Required titles, canonical source URLs and output paths are present.
- Source order is explicit and deterministic.
- Multiple section files may share a source URL when they represent distinct source sections.

### Files and navigation

- Every manifest content record has exactly one output file.
- No unexpected generated content file is left untracked by the manifest.
- Root README sitemap links resolve.
- Collection and publication indexes link to all their children.
- All relative links resolve.
- The root sitemap includes every publication and content file exactly once in the appropriate hierarchy.

### Conversion quality

- Valid frontmatter and stable IDs.
- Exact source title and expected heading hierarchy.
- No empty or suspiciously short content.
- No obvious page chrome.
- Meaningful tables, lists, footnotes, captions and links are retained.
- Source anchors/page references are valid when recorded.
- Conversion differences are reported for review.

Distinguish hard errors from warnings. A missing output file or duplicate ID is an error; an unusual table conversion may be a warning that requires human review.

## 11. Completion definition

The migration and expansion are complete when:

- The original book exists under `programme/livre-principal/` with all existing IDs preserved.
- The other three collection directories exist and have source-backed inventories.
- Supplementary publications are represented at natural chapter/section granularity where the source supports it.
- Every publication and content file is traceable to an official source.
- The root README provides top-level collection links and a complete generated document list.
- Collection and publication READMEs/indexes provide local navigation.
- The single manifest drives all generated navigation.
- The Agent Skill can navigate all collections and distinguish their evidential roles.
- Tests and validation pass, all links resolve, and an unchanged update run produces no unnecessary Git diff.
- The corpus remains useful without an AI agent, database or hosted service.
