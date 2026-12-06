# Design: LFI 2027 Programme Markdown Index

## 1. Design goals

This project is a source-faithful Markdown edition of the official LFI 2027 programme book.

The design prioritises:

1. **Fidelity:** preserve the original French text and document structure.
2. **Traceability:** every converted page identifies its official source URL.
3. **Navigability:** a person or agent can browse from the repository root to any chapter.
4. **Reproducibility:** the same source content produces the same Markdown output.
5. **Simplicity:** Markdown files and Git are the storage and distribution mechanism; no database or service is required.

This is a conversion and indexing project, not an interpretation of the programme.

## 2. Source-of-truth policy

Use the following source hierarchy:

| Source | Role | Authority |
|---|---|---|
| Individual official book page | Original page content | Canonical content |
| Official book table of contents | Titles, hierarchy, reading order | Canonical structure |
| Official `llms.txt` | URL discovery and supplementary descriptions | Discovery only |

If the LLM index and table of contents disagree, prefer the current official table of contents for book structure. If a page's content or edition information is internally inconsistent, preserve the source wording and document the discrepancy; do not silently correct it.

Do not combine the book with other campaign website content. Supplementary policy plans, investment plans, news articles, and other documents belong in a later, separately scoped collection.

## 3. Repository layout

Use this initial layout:

```text
lfi-programme/
├── README.md
├── INDEX.md
├── SOURCES.md
├── pyproject.toml
├── .gitignore
│
├── programme/
│   ├── README.md
│   ├── index.md
│   ├── introduction.md
│   │
│   ├── 01-<part-slug>/
│   │   ├── README.md
│   │   ├── index.md
│   │   ├── 01-<chapter-slug>.md
│   │   └── ...
│   ├── 02-<part-slug>/
│   └── ...
│
└── tools/
    ├── __init__.py
    ├── discover.py
    ├── fetch.py
    ├── convert.py
    ├── generate.py
    ├── validate.py
    └── update.py
```

The directory names should use stable numeric prefixes for ordering and readable, accent-free slugs. Human-readable French titles remain in Markdown headings and metadata. Do not put all chapters in one flat directory.

### Directory responsibilities

- Root `README.md`: what the repository is, what it includes, source provenance, limitations, and how to update it.
- Root `INDEX.md`: short navigation entry point.
- `SOURCES.md`: inventory of official source pages, source URLs, retrieval dates, and known discrepancies.
- `programme/README.md`: explains that this directory contains the converted official book.
- `programme/index.md`: links to the introduction and all six parts.
- Part `README.md`: describes the scope of the part using only source-derived information; avoid adding an interpretive summary.
- Part `index.md`: chapter list in original reading order.
- Chapter Markdown: one source page per file, converted without rewriting.

A README is explanatory navigation metadata, not a substitute for the source text. Keep it concise.

## 4. Markdown page format

Each converted page should begin with YAML frontmatter followed by the original title and content.

Example:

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
source_url: "https://melenchon2027.fr/programme/livre/..."
retrieved_at: "YYYY-MM-DD"
conversion:
  method: "html-to-markdown"
  reviewed: false
---
```

For the introduction, use `content_type: programme_introduction`, omit part and chapter numbers, and give it its own stable ID.

Rules:

- IDs are stable and derived from document position, not from mutable titles.
- Preserve the exact title as published.
- Keep the canonical source URL.
- `retrieved_at` is the date the page was fetched, not the publication date.
- Do not invent publication dates or page numbers.
- `reviewed: false` until a human has checked the converted page against the source.
- Do not add unsupported metadata fields merely to make the schema look complete.

## 5. HTML extraction and Markdown conversion

### 5.1 Fetching

- Fetch pages over HTTPS.
- Use a clear, descriptive User-Agent.
- Set reasonable timeouts and retry transient failures with bounded retries.
- Respect site access rules and avoid aggressive concurrency.
- Follow redirects, but record the final URL and retain the canonical URL separately if they differ.
- Cache raw HTML locally during development.
- Record HTTP status, retrieval timestamp, final URL, and relevant response metadata.

### 5.2 Content extraction

Prefer the site's semantic article/main container. Inspect the actual HTML before selecting CSS selectors.

Remove only page chrome that is clearly not part of the book:

- Site header and navigation.
- Breadcrumbs if they are navigational rather than book content.
- Sidebars and unrelated widgets.
- Cookie notices.
- Footer and global site links.
- Repeated share buttons or social widgets.

Do not remove elements simply because they look visually unusual. Check whether they contain actual programme text, footnotes, captions, source references, or meaningful tables.

If a page's main content cannot be identified confidently, fail that page with a useful diagnostic rather than converting the entire page.

### 5.3 Markdown conversion

Preserve:

- Heading hierarchy.
- Paragraph order and wording.
- Ordered and unordered lists.
- Bold and italic emphasis where semantically meaningful.
- Links and their destinations.
- Tables when present and meaningful.
- Footnotes, captions, and substantive notes.
- Accents, apostrophes, French quotation marks, and punctuation.

Do not:

- Summarise, paraphrase, translate, or simplify.
- Correct grammar or political wording.
- Invent headings.
- Reorder content.
- Replace links with unlinked plain text when the destination is useful.
- Treat navigation text as book content.

Use a deterministic converter configuration. Avoid LLM-based conversion.

## 6. Navigation and directory descriptions

Generate navigation from the source manifest, not by scanning arbitrary output filenames.

The root and part indexes should:

- Preserve the original book order.
- Use exact French titles.
- Link to local Markdown paths.
- Avoid duplicating chapter content.
- Be regenerated deterministically.

Each part README should contain:

1. Exact part title.
2. A short description based on the official part introduction or source headings, where available.
3. A list of chapters.
4. A note that chapter text is transcribed from the official online book.
5. Links to the part index and relevant source pages.

Do not generate speculative thematic taxonomies in this phase.

## 7. Source manifest and internal data model

Maintain one machine-readable manifest as the source for generation. JSON or YAML is acceptable; choose one and document it. A suggested logical record:

```yaml
- id: lfi-2027-book-part-01-chapter-01
  title: "Titre exact"
  kind: chapter
  part_number: 1
  chapter_number: 1
  canonical_url: "https://melenchon2027.fr/..."
  output_path: "programme/01-part-slug/01-chapter-slug.md"
  order: 1
```

The manifest should be derived from and checked against the official table of contents. It should not be a hand-maintained second source of truth for content.

Keep source discovery separate from content extraction. A URL appearing in `llms.txt` is not automatically a valid book entry.

## 8. Suggested Python components

Use a small set of focused modules:

- `discover.py`
  - Fetch and parse `llms.txt`.
  - Fetch and parse the official table of contents.
  - Build and validate the programme page manifest.
- `fetch.py`
  - Download source HTML.
  - Handle timeouts, retries, redirects, caching, and fetch metadata.
- `convert.py`
  - Extract the main content container.
  - Convert the extracted HTML fragment to Markdown.
  - Add frontmatter.
- `generate.py`
  - Generate root indexes, part indexes, and directory READMEs.
- `validate.py`
  - Check manifest/output coverage, metadata, links, order, and suspicious extraction results.
- `update.py`
  - Orchestrate the update pipeline and produce a human-readable report.

Potential dependencies:

- `httpx` for HTTP.
- `beautifulsoup4` for HTML parsing.
- `markdownify` for HTML fragment conversion.
- `PyYAML` for YAML.
- `typer` only if a useful CLI warrants it.

Keep dependencies minimal. Do not introduce a database, browser automation, framework, or LLM SDK unless a demonstrated technical requirement makes it necessary.

## 9. Determinism and change detection

The update process should be idempotent.

- Normalise line endings.
- Use stable frontmatter key ordering.
- Use deterministic file naming and index ordering.
- Avoid embedding volatile values such as the current time in generated content where they cause meaningless diffs.
- Store retrieval timestamps only where useful; if they change on every run, separate fetch metadata from content files or update them only when the source content changes.
- Compare normalized extracted content or a content hash to detect actual source changes.
- Do not rewrite unchanged Markdown files.

When a source page changes, report the affected page and let Git show the textual diff. Do not silently overwrite a manually reviewed correction without making the change visible.

## 10. Validation and quality gates

The pipeline should fail or clearly report:

- A table-of-contents entry with no URL.
- A URL with no corresponding output page.
- Duplicate source URLs or duplicate stable IDs.
- Missing or invalid frontmatter.
- Broken local navigation links.
- Empty or suspiciously short extracted content.
- Missing expected title or heading structure.
- Extraction containing obvious site navigation or footer text.
- Unexpected redirects or HTTP errors.
- Material differences between source text and normalized Markdown text.

A successful HTTP response is not proof of a successful extraction.

Validation should distinguish errors from warnings. For example, a missing page is an error; an unusual table conversion may be a warning requiring manual review.

## 11. Source fidelity and review

The original website remains the authoritative source. The Markdown is a derived representation.

For every page:

- Keep the canonical URL.
- Preserve the page's exact substantive wording.
- Mark generated conversion as not human-reviewed until checked.
- Retain raw HTML in a local development cache, not necessarily in Git.
- Make corrections to the converter rather than hand-editing generated Markdown whenever possible.
- If a manual correction is unavoidable, document it and ensure the next update does not erase it silently.

Do not claim that the Markdown is an official publication or an official transcript. Describe it as a community-generated conversion of the official online book.

## 12. Future extensions (explicitly out of scope)

The structure should leave room for future collections, but do not implement them now:

- Official thematic plans and investment plans.
- Individual measure extraction.
- Thematic cross-reference indexes.
- Public statements, speeches, interviews, and transcripts.
- Parliamentary records and votes.
- Chronologies and position evolution.
- Agent Skill packaging.
- Full-text, BM25, or semantic retrieval.

Keep future material in separate collections with separate source policies. Do not mix it into the book conversion.

## 13. Design acceptance criteria

The design is correctly implemented when:

- A reader can navigate the entire book from the root index.
- Every chapter maps to exactly one official source page.
- Every chapter has a stable ID and canonical URL.
- Converted content preserves the source wording and hierarchy.
- The generator is repeatable and produces clean Git diffs.
- The validator identifies missing pages and extraction failures.
- The project works offline after source pages have been fetched, for browsing and validation.
- No external LLM, vector database, or hosted service is required.
