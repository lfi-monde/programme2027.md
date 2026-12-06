# Plan: LFI 2027 Programme Markdown Index

## 1. Objective

Build a small, reproducible repository that converts the official La France insoumise (LFI) 2027 programme book published at `https://melenchon2027.fr/` into faithful, navigable Markdown.

The first release is deliberately narrow:

- Index and convert the official 2027 programme book only.
- Preserve the book's original structure, French wording, and source references.
- Generate navigation files and directory descriptions.
- Make updates reproducible and reviewable through Git.
- Do not build a RAG system, vector database, agent skill, transcript archive, or political analysis layer in this phase.

The Markdown repository itself is the deliverable.

## 2. Source discovery

Use these sources in this order:

1. Official site-wide LLM index: `https://melenchon2027.fr/llms.txt`
   - Treat it as a discovery aid and URL inventory, not as the canonical programme text.
   - Extract only URLs belonging to the official programme book.
2. Official book table of contents: `https://melenchon2027.fr/programme/livre/`
   - Use it to establish the intended book hierarchy and check the URL inventory.
3. Individual official book pages, including the introduction and chapter pages.
   - These are the source of truth for the converted content.

Do not crawl the whole campaign website in this phase. Exclude unrelated news, campaign pages, older programmes, external sites, and supplementary thematic or investment plans unless they are necessary to resolve the book's own structure.

Do not assume that every URL listed in `llms.txt` belongs to the book. Filter and validate URLs against the official table of contents.

## 3. Initial scope and acceptance target

The initial inventory is expected to contain:

- One introduction.
- Six parts.
- Twenty-three chapters.
- Approximately thirty content pages in total.

Treat these counts as validation expectations, not immutable facts. The live site may change. If the source structure differs, record the discrepancy and follow the current official table of contents rather than silently forcing the expected counts.

Before implementing the full conversion, run a proof of concept against three structurally representative pages:

- The introduction.
- Part 1, chapter 1.
- Part 6, chapter 3.

Inspect the source HTML and converted Markdown for content fidelity, headings, lists, links, and unwanted page chrome. Only scale up once the extraction strategy works on all three.

## 4. Repository deliverables

Create:

- `README.md`: project purpose, scope, provenance principles, and quick navigation.
- `INDEX.md`: top-level navigation to the programme and its parts.
- `SOURCES.md`: source inventory, canonical URLs, retrieval information, and known source discrepancies.
- `programme/README.md`: scope and organisation of the programme directory.
- `programme/index.md`: introduction and part/chapter navigation.
- `programme/introduction.md`: converted introduction.
- One directory per programme part, each with:
  - `README.md`: description of the part and its chapter contents.
  - `index.md`: links to the chapters in reading order.
  - One Markdown file per chapter.
- `tools/`: small, documented scripts for discovery, fetching, conversion, and validation.
- `pyproject.toml`: Python project metadata and dependencies.
- `.gitignore`: exclude local caches and temporary artifacts where appropriate.

Use stable, readable, numbered directory and file names. Derive French titles from the source; do not invent or editorialise titles.

## 5. Implementation sequence

### Milestone 1 — Inspect and inventory

1. Fetch `llms.txt`, the official book table of contents, and the three proof-of-concept pages.
2. Record all programme book URLs and their titles, part numbers, chapter numbers, and reading order.
3. Compare the LLM index against the table of contents.
4. Report missing, duplicate, redirected, unexpected, or ambiguous URLs.
5. Do not silently resolve conflicting edition labels or other source inconsistencies. Record them in `SOURCES.md`.

**Exit criteria:** a complete, reviewable page manifest based on the official table of contents, with every page mapped to one canonical URL.

### Milestone 2 — Prove conversion fidelity

1. Inspect the HTML structure of the three sample pages.
2. Identify the main content container and exclude navigation, headers, footers, cookie banners, sidebars, and unrelated widgets.
3. Convert the content to Markdown.
4. Preserve heading levels, paragraphs, ordered and unordered lists, emphasis, links, and meaningful tables.
5. Compare extracted text with the source page's main content.
6. Document known conversion limitations.

**Exit criteria:** all three sample pages convert without missing substantive text, duplicated page chrome, or damaged hierarchy.

### Milestone 3 — Implement the full pipeline

Implement a reproducible command that:

1. Retrieves or refreshes the source manifest.
2. Checks the official table of contents.
3. Fetches each canonical page.
4. Extracts the main article content.
5. Converts it to Markdown.
6. writes frontmatter and source metadata.
7. Generates README and index files.
8. Validates the result.
9. Prints a concise report of added, changed, missing, redirected, and failed pages.

The command must be safe to run repeatedly. If the source has not changed, a second run should produce no content changes or Git diff.

### Milestone 4 — Review and publish

1. Run the pipeline for all programme pages.
2. Review the generated Markdown for representative pages from every part.
3. Run structural and content validation.
4. Inspect the Git diff.
5. Document how to update the corpus.
6. Commit the first complete version.

## 6. Validation requirements

The validator should check at least:

- Every page in the manifest has one output Markdown file.
- Every output file has valid metadata and a source URL.
- Every part directory has a README and index.
- Every index link resolves.
- Chapter ordering matches the official table of contents.
- No output page is empty or suspiciously short.
- No page contains obvious navigation/footer/cookie-banner text.
- Headings have not all collapsed to one level.
- Source URLs are canonical and resolve successfully, or failures are explicitly reported.
- No duplicate chapter IDs or output paths exist.

Do not use word-count equality as the only fidelity test: HTML-to-Markdown conversion legitimately changes markup and whitespace. Compare normalized text and report meaningful discrepancies.

## 7. Non-goals for this phase

Do not implement:

- RAG, embeddings, vector search, reranking, or a database.
- Automatic summaries or LLM-generated rewrites of programme text.
- Individual atomic measure extraction unless the source structure makes it trivial and reliable; defer this decision until the chapter conversion is inspected.
- Thematic reorganisations or cross-cutting analysis.
- Interviews, speeches, meeting recordings, transcripts, parliamentary records, or social-media statements.
- Political evaluations, fact-checking, or position comparisons.
- Agent Skills packaging or platform-specific installation.

Keep the implementation simple enough that a developer can understand and run it without Docker or external services.

## 8. Engineering principles

- Python project with a `pyproject.toml`.
- Use ordinary HTTP and HTML parsing libraries; no browser automation unless the site demonstrably requires JavaScript rendering.
- Keep source discovery, fetching, extraction, conversion, generation, and validation as separable functions.
- Cache downloaded HTML locally during development so converter changes do not require repeated downloads.
- Never commit unnecessary caches or generated temporary files.
- Do not send source content to third-party LLM APIs.
- Do not paraphrase or translate source content.
- Preserve original French text and punctuation.
- Make every generated file traceable to its source URL.
- Make Git diffs understandable and deterministic.

## 9. Completion definition

The first release is complete when a clean checkout can run one documented command to generate or update the entire official programme book as Markdown, and the resulting repository contains:

- All introduction and chapter pages.
- Correct original ordering and hierarchy.
- Working navigation.
- Source URLs and retrieval metadata.
- A validation report with no unexplained missing pages or material extraction failures.

The repository must remain useful without an AI agent.
