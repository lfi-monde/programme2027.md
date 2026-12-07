# Conversion notes

These notes cover the full conversion pipeline: the introduction, six part pages, and 23
chapters of the main book, plus the generated collection and publication navigation.

## Source layout

- The main book is the publication `lfi-2027-book` in the `livre-principal` collection.
- Its content lives under `programme/livre-principal/`.
- The other three collections have generated landing pages but no inventoried content yet.

## Extraction

- The content container is `<main class="introduction">` for the introduction,
  `<main class="partie ...">` for parts, and `<main class="chapitre ...">` for chapters.
  Anything else fails the page instead of converting the whole document.
- Site navigation, page headers and footers, scripts, styles, and `noscript` content are
  removed.
- A chapter header repeats its part title in an `<h2>`. That label is removed because the
  part page already carries it. Other headings are kept.
- Part pages append a table of contents (`nav.tdm`) and a “Partie suivante” link. Both are
  removed because the generated part pages already provide navigation.
- The page `<h1>` is used as the Markdown title for the introduction and chapters. Part
  pages use their `<h2>` as the title. The introduction is the known mismatch: the table of
  contents says “Introduction : Vers une nouvelle France”, while the page says
  “Introduction”.

## Markdown output

- Conversion uses `markdownify` with ATX headings and `-` bullets. It is deterministic and
  does not rewrite, summarise, or translate the source.
- Heading levels, paragraph order, lists, emphasis, links, and tables are kept. No headings
  are invented and no content is reordered.
- A key-measure box (`div.mesure-cle`) becomes a blockquote with a bold `Mesure clé` label,
  so the paragraph is visibly attached to the label: `> **Mesure clé**` followed by the
  measure text.
- An empty list item that only wraps a nested list is attached to the preceding item. The
  source uses this pattern after a lead-in such as “pour :”, and a literal conversion would
  produce a stray `- -` bullet. If there is no preceding item, the empty wrapper is removed.
- Frontmatter follows `docs/design.md`. It records `collection_id` and `publication_id` in
  addition to the page metadata. `retrieved_at` is the date the source was fetched, and
  `conversion.reviewed` stays `false` until a human checks the page.
- The converter fails a page if any `h1`–`h6`, paragraph, or list item from the source is
  missing from the Markdown. This is a guard against silent text loss, not a
  punctuation-level comparison.

## Generated pages and navigation

- Each part `index.md` contains the source part title, the source part introduction, a
  chapter list in manifest order, links to its publication, and the official source URL.
- `programme/livre-principal/index.md` is the book's landing page: it presents the
  publication and its source metadata, then lists the introduction, every part and every
  chapter in manifest order. It is generated from the manifest, not by scanning the output
  tree.
- `programme/index.md` and each collection `index.md` are landing pages generated from the
  manifest. Collection pages list their publications; publication pages carry the source
  metadata and their sections.
- There is one `index.md` landing page per directory, not a README/index pair. Only the
  repository root uses `README.md`.
- The root `README.md` contains a generated sitemap between explicit markers. It links the
  active collections and every content file exactly once.
- Every chapter page carries a one-line navigation at the top and bottom of its body:
  `< previous chapter · ^ part · > next chapter`, using the chapter and part titles as
  link text. The first chapter of a part has no `<` entry, the last has no `>` entry.
- The introduction page carries a navigation block at the top and bottom of its body: a
  back-link to the publication index, followed by the list of the six parts, in manifest
  order, each linking to its part `index.md`.
- Navigation files contain no book content beyond the source part introduction. They are
  explanatory metadata and a reading path, not a substitute for the chapters.
- A part page keeps its existing `retrieved_at` date when the source content has not
  changed. Refetching a page does not create a meaningless diff.

## Validation

`tools/validate.py` checks:

- every collection, publication and page has a unique ID and a safe output path;
- every publication belongs to a collection and every page belongs to a publication;
- every manifest page has exactly one output file;
- frontmatter IDs, titles, source URLs, collection/publication IDs, content types,
  part/chapter numbers, and conversion fields match the manifest;
- each page has one level-1 heading and at least one lower-level heading;
- pages are not empty or suspiciously short;
- no page contains known navigation, cookie, newsletter, or footer markers;
- part indexes link to every chapter in their part, in manifest order;
- collection and publication indexes link to all their children;
- the root README sitemap links every collection and every content file exactly once;
- every local Markdown link resolves inside the repository;
- no unexpected Markdown file sits under `programme/` untracked by the manifest.

## Known limitations

1. **Superscripts.** HTML `<sup>` is flattened to plain text, so
   `6<sup>e</sup> République` becomes `6e République`.
2. **Measure labels.** The source uses an `<h6>` for “Mesure clé”; it becomes bold text
   inside a blockquote rather than a level-six heading.
3. **Non-breaking spaces.** Source non-breaking spaces are preserved in the body.
   Frontmatter titles normalise them to ordinary spaces.
4. **Whitespace-only inline tags.** Tags such as `<strong> </strong>` are converted to a
   real space so words are not glued together.
5. **Duplicated introduction lead.** The introduction page contains both an `<h1>` and a
   `<p>Introduction</p>` lead. Both are kept because both are in the source.
6. **Part introductions are repeated.** The source part introduction appears in the part
   index and is not copied into the chapter files.
