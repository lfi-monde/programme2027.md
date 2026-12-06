# Conversion notes

These notes cover the Milestone 2 proof of concept: converting the introduction,
Part 1 Chapter 1, Part 5 Chapter 3, and Part 6 Chapter 3 to Markdown. Part 5
Chapter 3 is the nested-list regression sample.

## Extraction

- The content container is `<main class="introduction">` for the introduction and
  `<main class="chapitre ...">` for chapters. Anything else fails the page instead
  of converting the whole document.
- Site navigation, page headers and footers, scripts, styles, and `noscript`
  content are removed.
- A chapter header repeats its part title in an `<h2>`. That label is removed
  because the part page already carries it. Other headings are kept.
- The page `<h1>` is used as the Markdown title, even when the table of contents
  uses a different label. The introduction is the known example: the table of
  contents says “Introduction : Vers une nouvelle France”, while the page says
  “Introduction”.

## Markdown output

- Conversion uses `markdownify` with ATX headings and `-` bullets. It is
  deterministic and does not rewrite, summarise, or translate the source.
- Heading levels, paragraph order, lists, emphasis, links, and tables are kept.
  No headings are invented and no content is reordered.
- A key-measure box (`div.mesure-cle`) becomes a blockquote with a bold
  `Mesure clé` label, so the paragraph is visibly attached to the label:
  `> **Mesure clé**` followed by the measure text.
- An empty list item that only wraps a nested list is attached to the preceding
  item. The source uses this pattern after a lead-in such as “pour :”, and a
  literal conversion would produce a stray `- -` bullet. If there is no
  preceding item, the empty wrapper is removed.
- Frontmatter follows `docs/design.md`. `retrieved_at` is the date the source was
  fetched, and `conversion.reviewed` stays `false` until a human checks the page.
- The converter fails a page if any `h1`–`h6`, paragraph, or list item from the
  source is missing from the Markdown. This is a guard against silent text loss,
  not a punctuation-level comparison.

## Known limitations

1. **Superscripts.** HTML `<sup>` is flattened to plain text, so
   `6<sup>e</sup> République` becomes `6e République`.
2. **Measure labels.** The source uses an `<h6>` for “Mesure clé”; it becomes bold
   text inside a blockquote rather than a level-six heading.
3. **Non-breaking spaces.** Source non-breaking spaces are preserved in the body.
   Frontmatter titles normalise them to ordinary spaces.
4. **Whitespace-only inline tags.** Tags such as `<strong> </strong>` are converted
   to a real space so words are not glued together.
5. **Duplicated introduction lead.** The introduction page contains both an `<h1>`
   and a `<p>Introduction</p>` lead. Both are kept because both are in the source.
6. **Part pages.** Only the introduction and chapters are converted in this step.
   Part `README.md` files are generated in a later step.
