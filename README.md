# LFI 2027 Programme Markdown

A source-faithful Markdown edition of the official *L’Avenir en commun* programme book,
published at [melenchon2027.fr](https://melenchon2027.fr/).

Current scope: source discovery and the programme manifest. The book pages themselves are
not part of this step.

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

## Generate the manifest

From the repository root, inside the dev shell:

```sh
python -m tools.discover
```

This reads the official table of contents and `llms.txt`, cross-checks them, writes
`manifest.json`, and prints a Markdown report. Responses are cached in `.cache/sources/`,
which is not committed.

| Flag | Effect |
| --- | --- |
| `--manifest PATH` | Manifest output path (default `manifest.json`) |
| `--report PATH` | Also write the Markdown report to a file |
| `--cache-dir PATH` | Source cache directory (default `.cache/sources`) |
| `--refresh` | Ignore the cache and refetch the sources |
| `--offline` | Read only from the cache; never touch the network |
| `--check` | Do not write; fail if `manifest.json` is out of date |
| `--quiet` | Do not print the report |

Use `--check --offline` to verify that the committed manifest matches the cached source
without modifying anything:

```sh
python -m tools.discover --check --offline
```

## Documentation

- [`docs/design.md`](docs/design.md): design goals, source policy, and quality gates.
- [`docs/plan.md`](docs/plan.md): milestones and acceptance criteria.
- [`SOURCES.md`](SOURCES.md): source inventory, canonical URLs, and known discrepancies.
