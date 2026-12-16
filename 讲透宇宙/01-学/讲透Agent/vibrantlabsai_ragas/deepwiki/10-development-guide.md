<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 10 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [SECURITY.md](SECURITY.md)
- [docs/community/pdf_export.md](docs/community/pdf_export.md)
- [mkdocs-pdf.yml](mkdocs-pdf.yml)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development environment, repository organization, build tooling, and contribution workflows for the Ragas project. It covers the information needed to set up a working development environment and understand how code quality, testing, and documentation processes fit together.

For in-depth treatment of specific topics, see the subpages: project layout ([10.1](#10.1)), day-to-day workflow commands ([10.2](#10.2)), dependency management ([10.3](#10.3)), CI/CD pipeline ([10.4](#10.4)), and the documentation system ([10.5](#10.5)).

---

## Repository at a Glance

The repository is a single-project Python package managed with `uv`. Source code lives under `src/ragas/`, with tests, examples, and documentation alongside it. A `Makefile` at the root provides all primary developer commands.

**Top-level layout:**

| Path | Purpose |
|---|---|
| `src/ragas/` | Main library source code |
| `src/ragas/experimental/` | Experimental features (importable as `ragas.experimental`) |
| `tests/unit/` | Unit tests run in CI on every PR |
| `tests/e2e/` | End-to-end integration tests |
| `tests/benchmarks/` | Performance benchmarks |
| `examples/` | Installable `ragas-examples` workspace package |
| `docs/` | MkDocs source files |
| `pyproject.toml` | Package metadata, dependencies, and tool config |
| `Makefile` | All standard developer commands |
| `CLAUDE.md` | AI-assistant-specific guidance |
| `CONTRIBUTING.md` | Human contributor guide |
| `.github/workflows/ci.yaml` | GitHub Actions CI definition |

Sources: [CLAUDE.md:139-151](), [CONTRIBUTING.md:58-70]()

---

## Prerequisites

| Tool | Minimum Version | Purpose |
|---|---|---|
| Python | 3.9+ | Runtime; CI tests 3.9, 3.10, 3.11, 3.12, 3.13 |
| `uv` | Any recent | Virtual environment and package management |
| Git | Any | Version control |

Sources: [CONTRIBUTING.md:87-89](), [.github/workflows/ci.yaml:54-68]()

---

## Environment Setup

Two installation profiles are available, distinguished by package count and scope:

**Installation profiles diagram:**

```mermaid
flowchart TD
  A["Developer Needs"] --> B{"Which profile?"}
  B -->|"Code quality, metrics, basic features"| C["make install-minimal"]
  B -->|"ML stack, notebooks, observability tools"| D["make install"]
  C --> E["uv pip install -e '.[dev-minimal]'\n~79 packages"]
  D --> F["uv sync --group dev\n~383 packages"]
  E --> G["Installs: ruff, pyright, pre-commit,\npytest, pytest-xdist, pytest-asyncio,\nnbmake, build"]
  F --> H["Installs: everything in dev-minimal\n+ notebook, unstructured, arize-phoenix,\nopeninference-instrumentation-langchain,\nragas[all,tracing,gdrive,ai-frameworks]"]
```

Sources: [Makefile:22-45](), [pyproject.toml:67-77](), [pyproject.toml:155-173]()

The `dev-minimal` optional dependency group is declared in `[project.optional-dependencies]` in [pyproject.toml:67-77](), while the full `dev` group uses `[dependency-groups]` at [pyproject.toml:154-173]() — these are distinct `pyproject.toml` mechanisms.

After installation, pre-commit hooks are automatically configured by both `make install-minimal` and `make install` via [Makefile:31]() and [Makefile:43]().

---

## Key Developer Commands

All commands are invoked from the repository root. Run `make help` to see all targets.

### Command Reference

**Setup & Installation:**

| Command | What It Does |
|---|---|
| `make setup-venv` | Creates a `uv`-managed `.venv` |
| `make install-minimal` | Minimal dev install (~79 packages); installs pre-commit hooks |
| `make install` | Full dev install via `uv sync --group dev` (~383 packages) |

**Code Quality:**

| Command | What It Does |
|---|---|
| `make format` | Runs `ruff format` then `ruff check --fix-only` then `ruff check` across `src`, `tests`, `docs` |
| `make type` | Runs `pyright` against `src/` using config in `pyproject.toml` |
| `make check` | Runs `format` + `type` (no tests) |

**Testing:**

| Command | What It Does |
|---|---|
| `make test` | `pytest tests/unit` |
| `make test-all` | `pytest --nbmake tests/unit` (includes notebook tests) |
| `make test-e2e` | `pytest --nbmake tests/e2e -s` |
| `make benchmarks` | Runs `benchmark_eval.py` and `benchmark_testsetgen.py` in `tests/benchmarks/` |

**CI/Build:**

| Command | What It Does |
|---|---|
| `make run-ci` | Full CI pipeline: format check + type check + unit tests with nbmake |
| `make run-ci-fast` | Format check + unit tests without nbmake (2–3 min local feedback) |
| `make clean` | Removes `__pycache__`, `.ruff_cache`, `dist/`, `.venv/`, etc. |

**Documentation:**

| Command | What It Does |
|---|---|
| `make build-docs` | Converts notebooks to Markdown, then runs `mkdocs build` |
| `make serve-docs` | Runs `mkdocs serve --dirtyreload` for local preview |
| `make build-docs-pdf` | Builds PDF via WeasyPrint + Mermaid CLI (requires system deps) |

Sources: [Makefile:9-201](), [CLAUDE.md:69-96]()

---

## Development Workflow

**Typical contribution flow:**

```mermaid
flowchart LR
  A["git checkout -b feature/branch"] --> B["Edit source in src/ragas/"]
  B --> C["make check"]
  C -->|"Failures"| B
  C -->|"Pass"| D["make test"]
  D -->|"Failures"| B
  D -->|"Pass"| E["git commit"]
  E --> F["make run-ci"]
  F -->|"Failures"| B
  F -->|"Pass"| G["Open Pull Request"]
  G --> H[".github/workflows/ci.yaml triggers"]
  H --> I["unit_tests job\n(matrix: 5 OS/Python combos)"]
  H --> J["code_quality_check job"]
```

Sources: [CONTRIBUTING.md:169-191](), [.github/workflows/ci.yaml:1-189]()

---

## Toolchain Mapping

The following diagram maps the developer-facing commands to the underlying tools and configuration files they invoke:

```mermaid
flowchart TD
  subgraph "Makefile Targets"
    F["make format"]
    T["make type"]
    TE["make test"]
    CI["make run-ci"]
  end

  subgraph "Tools"
    RF["ruff format\n(pyproject.toml: tool.ruff.format)"]
    RC["ruff check --fix-only\n(pyproject.toml: tool.ruff.lint)"]
    PY["pyright\n(pyproject.toml: tool.pyright)"]
    PT["pytest\n(pyproject.toml: tool.pytest.ini_options)"]
    NB["nbmake"]
  end

  subgraph "Config"
    PROJ["pyproject.toml"]
  end

  F --> RF
  F --> RC
  T --> PY
  TE --> PT
  TE --> NB
  CI --> F
  CI --> T
  CI --> TE

  RF -.-> PROJ
  RC -.-> PROJ
  PY -.-> PROJ
  PT -.-> PROJ
```

Sources: [Makefile:52-68](), [pyproject.toml:99-152]()

Key configuration sections in [pyproject.toml]():
- `[tool.ruff]` — line length 88, targets Python 3.9, excludes `*.ipynb` and `_version.py` [pyproject.toml:99-102]()
- `[tool.ruff.lint]` — selects `E`, `F`, `I` rules; ignores `E501` [pyproject.toml:104-106]()
- `[tool.pyright]` — `typeCheckingMode = "basic"`, Python 3.9, includes only `src/ragas` [pyproject.toml:121-131]()
- `[tool.pytest.ini_options]` — `testpaths = ["tests"]`, `asyncio_default_fixture_loop_scope = "function"` [pyproject.toml:149-152]()

---

## CI Pipeline Overview

The GitHub Actions CI is defined in [.github/workflows/ci.yaml](). It runs on every pull request when relevant files change.

**Path filtering** (via `dorny/paths-filter`) determines which jobs run:

| Filter | Triggers on changes to |
|---|---|
| `related` | `.github/workflows/ci.yaml`, `pyproject.toml`, `Makefile` |
| `ragas` | `src/ragas/**`, `tests/**`, `examples/**`, plus `related` |
| `docs` | `docs/**`, plus `related` |

**Jobs:**

| Job | Conditions | Matrix |
|---|---|---|
| `unit_tests` | `ragas` filter true | Python 3.9/3.12/3.13 (full) on Ubuntu; Python 3.11 on macOS; Python 3.10 on Windows (essential) |
| `code_quality_check` | `ragas` filter true | Python 3.11, Ubuntu only |

The `unit_tests` job uses `make install-minimal` for fast dependency installation. Full tests run `pytest --nbmake tests/unit` with `pytest-xdist` (`-n auto`) on Linux and macOS. Windows uses `pytest tests/unit -k "not slow"` without parallel execution. Analytics tracking is disabled during CI via `RAGAS_DO_NOT_TRACK=true`.

Sources: [.github/workflows/ci.yaml:19-189]()

---

## Documentation System

The documentation is built with [MkDocs](https://www.mkdocs.org/) using the Material theme. The site configuration is in [mkdocs.yml]().

**Key plugins used:**

| Plugin | Purpose |
|---|---|
| `mkdocstrings` | Auto-generates API reference from Python docstrings (NumPy style) |
| `mkdocs-material` | Theme with navigation, search, and code features |
| `copy-to-llm` | Adds buttons to copy page content or open in Claude/ChatGPT |
| `llmstxt` | Generates `llms.txt` and `llms-full.txt` from site content |
| `git-revision-date-localized` | Shows last-modified date per page (CI only) |
| `git-committers` | Shows page contributor list (CI only) |
| `glightbox` | Lightbox for images |
| `social` | Social sharing cards |

Docstrings in `src/ragas/` should follow NumPy style as configured in [mkdocs.yml:321]().

PDF export is supported via a separate config file [mkdocs-pdf.yml]() that inherits from `mkdocs.yml` and adds `mkdocs-to-pdf` (WeasyPrint) and `mermaid-to-svg` (Mermaid CLI). This is intentionally excluded from the standard build to avoid requiring system-level WeasyPrint/Pango/Cairo dependencies for all developers.

Sources: [mkdocs.yml:265-330](), [mkdocs-pdf.yml:1-56](), [Makefile:159-201]()

---

## Version Management

The package version is managed by `setuptools-scm`, which derives the version from Git tags. The generated file `src/ragas/_version.py` is excluded from version control (listed in [.gitignore:174]()) and excluded from linting rules in [pyproject.toml:102]().

The `uv` workspace configuration at [pyproject.toml:141-147]() declares two workspace members: the main `ragas` package and the `ragas-examples` package under `examples/`. This enables consistent dependency versions across both packages and editable installs.

Sources: [pyproject.toml:133-147](), [.gitignore:174]()

---

## Contributing Checklist

Before submitting a pull request:

- [ ] Run `make format` — code must be formatted to pass CI
- [ ] Run `make type` — type checking must pass
- [ ] Run `make test` — all unit tests must pass
- [ ] Run `make run-ci` — mirrors the full GitHub Actions pipeline locally
- [ ] New functionality should include corresponding tests in `tests/unit/`
- [ ] Documentation updates should be reflected in `docs/`

Commit messages should follow the format: `type: description`, for example `feat: add new evaluation metric` or `fix: resolve import error`.

Sources: [CONTRIBUTING.md:336-356]()

---

