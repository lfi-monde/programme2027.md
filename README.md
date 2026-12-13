# LFI 2027 Programme Markdown

A source-faithful Markdown corpus of the official LFI 2027 programme and related official
publications, starting with the *L’Avenir en commun* programme book published at
[melenchon2027.fr](https://melenchon2027.fr/).

The repository is organised into three active collections under `programme/`. A fourth
collection, `autour-du-programme`, is reserved for other official material and is created
only when a first publication is admitted. The main book and the 17 HTML supplementary
publications are converted; PDF documents are out of scope. Supplementary publications are
discovered from the official thematic-plan and investment-plan indexes.

The complete generated index of collections, publications and content files lives in
[`programme/SITEMAP.md`](programme/SITEMAP.md).

An agent skill for this corpus lives at
[`.agents/skills/programme-2027/SKILL.md`](.agents/skills/programme-2027/SKILL.md): it
tells any agent where to look and how to cite a publication, section or chapter without
hallucination, and how to distinguish the main book from the supplementary plans.

Install it globally, for any agent, with:

```sh
npx skills add lfi-monde/programme2027.md --skill "Programme 2027 — LFI" -g
```

## Development environment

The project requires Nix with flakes enabled. The dev shell provides Python, HTTP and HTML
parsing libraries, pytest, and direnv.

```sh
direnv allow      # optional; loads the flake automatically
nix develop       # or enter the shell explicitly
```

The dev shell sets `core.hooksPath` to `.githooks`, so the pre-commit test hook is active.

## Tests

```sh
nix run .#tests
```

The same command runs from `.githooks/pre-commit` before each commit.

## Update the corpus

The one-command pipeline refreshes the manifest, converts every content page, generates
collection and publication pages plus navigation, and validates the result:

```sh
python -m tools.update
```

The first run fetches the official pages and caches them in `.cache/sources/`. Later runs
use the cache, so they work offline and do not rewrite unchanged files:

```sh
python -m tools.update --offline
```

Use check mode in CI or before a commit. It writes nothing and fails if the manifest or any
generated file is out of date:

```sh
python -m tools.update --check --offline
```

| Flag | Effect |
| --- | --- |
| `--manifest PATH` | Manifest path (default `manifest.json`) |
| `--out-root PATH` | Output root (default the repository root) |
| `--cache-dir PATH` | Source cache directory (default `.cache/sources`) |
| `--refresh` | Ignore the cache and refetch every source |
| `--offline` | Read only from the cache; never touch the network |
| `--skip-discover` | Use the existing manifest without checking the table of contents |
| `--check` | Do not write; fail if anything is missing or out of date |
| `--quiet` | Do not print the per-step reports |

### Individual steps

The pipeline is also available as four separate commands:

```sh
python -m tools.discover      # build or refresh manifest.json
python -m tools.convert --all # convert the introduction and chapters
python -m tools.generate      # generate collection, publication, and corpus navigation
python -m tools.validate      # validate metadata, links, order, and content
```

`convert` writes the introduction and chapters, including their navigation lines. `generate`
writes collection and publication pages, part pages, the programme index, and the corpus
sitemap. All four commands support `--quiet`; `discover`, `convert`, and `generate` also
support `--check`.

## Source and output layout

The manifest is the single source of truth for collections, publications, titles, order,
source URLs, and local paths:

```text
manifest.json
programme/
├── SITEMAP.md
├── index.md
├── livre-principal/
│   ├── index.md
│   ├── introduction.md
│   ├── 01-<part-slug>/
│   │   ├── index.md
│   │   ├── 01-<chapter-slug>.md
│   │   └── ...
│   └── ...
├── livrets-thematiques/
│   ├── index.md
│   └── <publication-slug>/
│       ├── index.md
│       └── ...
├── plans-investissement/
│   ├── index.md
│   └── <publication-slug>/
│       ├── index.md
│       └── ...
```

The generated navigation is derived from `manifest.json`; the complete document index lives
in [`programme/SITEMAP.md`](programme/SITEMAP.md).

Conversion rules, known limitations, and fidelity guarantees are documented in
[`docs/conversion.md`](docs/conversion.md).

## Regenerating after source changes

The generated tree is fully derived from the sources. To resynchronise after source
removals or content changes, delete the generated content and re-run the pipeline:

```sh
rm -rf programme

nix develop --command python -m tools.update --offline --quiet
```

Files whose sources no longer exist are then simply not recreated.

## Documentation

- [`docs/design.md`](docs/design.md): design goals, source policy, and quality gates.
- [`docs/plan.md`](docs/plan.md): milestones and acceptance criteria.
- [`docs/conversion.md`](docs/conversion.md): extraction, Markdown output, generation, and limitations.
- [`docs/migration.md`](docs/migration.md): old-to-new path mapping and manifest migration.
- [`docs/inventory.md`](docs/inventory.md): supplementary publication inventory and inclusion boundary.
- [`SOURCES.md`](SOURCES.md): source inventory, canonical URLs, and known discrepancies.
