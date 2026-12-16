<!-- source: DeepWiki mcp.deepwiki.com · repo polakowo/vectorbt · page 11 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [rust/pyproject.toml](rust/pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



This section provides reference material for the vectorbt project's infrastructure: how the package is built and distributed, how the test suite is organized, and how the documentation is generated. It is intended for contributors and maintainers who need to understand the project tooling rather than the library's analytical features.

- For library usage, data acquisition, indicators, and portfolio simulation, see the pages under sections 2–6.
- For advanced extension patterns (custom indicators, custom order logic), see section [Advanced Topics](#10).

---

## Scope of This Section

| Sub-page | Covers |
|---|---|
| [Testing Framework](#11.1) | Test file layout, test runner configuration, how to execute the suite |
| [Packaging, Build, and CI/CD](#11.2) | `pyproject.toml`, optional dependency groups, versioning, `MANIFEST.in`, Dockerfile, GitHub Actions |
| [Documentation System](#11.3) | MkDocs setup, templates, CSS, how to build and serve docs locally |
| [Type System and Utility Modules](#11.4) | `_typing.py` and the `utils/` package |

---

## Repository-Level Artefacts

The files that govern build, distribution, and documentation live at the repository root and in a small set of top-level directories. None of these files are part of the importable `vectorbt` package itself.

**Key top-level files**

| File | Role |
|---|---|
| `pyproject.toml` | PEP 517/518 build manifest; declares metadata, dependencies, optional extras, and tool configuration |
| `rust/pyproject.toml` | Build configuration for the `vectorbt-rust` extension using `maturin` |
| `MANIFEST.in` | Controls which paths are excluded from source distributions (prunes the `docs/` directory) |
| `mkdocs.yml` | MkDocs site configuration (navigation, plugins, theme) |
| `vectorbt/_version.py` | Single source of truth for the package version string |
| `.github/workflows/` | Contains GitHub Actions workflows for CI/CD |
| `Dockerfile` | Defines the Docker image for the project |

Sources: [pyproject.toml:1-97](), [rust/pyproject.toml:1-37](), [MANIFEST.in:1-1](), [.github/workflows/tests.yml:1-78]()

---

## Package Identity and Metadata

**Package declaration diagram**

```mermaid
graph TD
    pyproject["pyproject.toml"]
    rust_pyproject["rust/pyproject.toml"]
    build_system["build-system\nsetuptools>=83.0"]
    rust_build_system["build-system\nmaturin>=1.14,<2.0"]
    meta["project metadata\nname: vectorbt\npython: >=3.11,<3.15"]
    rust_meta["project metadata\nname: vectorbt-rust\npython: >=3.11,<3.15"]
    version["dynamic version\nvectorbt._version.__version__"]
    rust_version["static version\n1.1.0"]
    pkgfind["packages.find\ninclude: vectorbt*"]
    pkgdata["package-data\nvectorbt/templates/*.json"]

    pyproject --> build_system
    pyproject --> meta
    meta --> version
    pyproject --> pkgfind
    pyproject --> pkgdata

    rust_pyproject --> rust_build_system
    rust_pyproject --> rust_meta
    rust_meta --> rust_version
```

Sources: [pyproject.toml:1-97](), [rust/pyproject.toml:1-37]()

The `name`, `description`, `authors`, and `classifiers` fields in [pyproject.toml:5-28]() provide the metadata published to PyPI for the main `vectorbt` package. The `version` field is declared `dynamic` and resolved at build time from `vectorbt._version.__version__` via the `[tool.setuptools.dynamic]` table at [pyproject.toml:91-92]().

For the Rust extension, `rust/pyproject.toml` defines its own metadata, including `name = "vectorbt-rust"` and a static `version = "1.1.0"` [rust/pyproject.toml:6-7]().

Package discovery for `vectorbt` is configured at [pyproject.toml:94-95]() with a glob `vectorbt*`, meaning all sub-packages under the `vectorbt` namespace are included automatically. JSON template files under `vectorbt/templates/` are bundled as non-Python package data ([pyproject.toml:97-98]()).

---

## Core and Optional Dependencies

The `[project.dependencies]` table ([pyproject.toml:29-47]()) lists the packages that are always installed with `vectorbt`. The `[project.optional-dependencies]` table ([pyproject.toml:49-86]()) defines several named extras.

### Core Dependencies

| Package | Minimum Version | Purpose |
|---|---|---|
| `numpy` | `>=2.4.6` | Array operations |
| `pandas` | `>=3.0.3,<4.0` | Series/DataFrame layer |
| `numba` | `>=0.66` | JIT compilation |
| `plotly` | `>=4.12.0` | Interactive charts |
| `scipy` | — | Statistical functions |
| `matplotlib` | — | Static charts |
| `ipywidgets` | `>=7.0.0` | Notebook widgets |
| `anywidget` | — | Custom widget protocol |
| `scikit-learn` | — | ML utilities |
| `schedule` | — | Task scheduling |
| `dill` | — | Extended serialization |
| `tqdm` | — | Progress bars |
| `dateparser` | — | Human-readable date parsing |
| `imageio` | — | GIF/image export |
| `requests` | — | HTTP data fetching |
| `pytz` | — | Timezone handling |
| `mypy_extensions` | — | Type annotation helpers |

Sources: [pyproject.toml:29-47]()

### Optional Dependency Extras

```mermaid
graph LR
    core["core install\npip install vectorbt"]
    rust["rust\npip install vectorbt[rust]"]
    full["full\npip install vectorbt[full]"]
    test["test\npip install vectorbt[test]"]
    test_rust["test-rust\npip install vectorbt[test-rust]"]
    docs["docs\npip install vectorbt[docs]"]
    all["all\npip install vectorbt[all]"]

    core -->|"adds vectorbt-rust==1.1.0"| rust
    core -->|"adds TA-Lib, yfinance, ccxt, etc."| full
    core -->|"adds pytest, pytest-cov, etc."| test
    test -->|"adds maturin>=1.14,<2.0"| test_rust
    core -->|"adds mkdocs-material, mako, etc."| docs
    all -->|"combines rust, full, test, docs"| all
```

Sources: [pyproject.toml:49-86]()

| Extra | Key Packages Added | Use Case |
|---|---|---|
| `rust` | `vectorbt-rust==1.1.0` | Enables the Rust compute engine |
| `full` | `TA-Lib`, `yfinance`, `python-binance`, `ccxt`, `alpaca-py`, `ray`, `ta`, `pandas-ta-classic`, `python-telegram-bot`, `quantstats` | Full feature set including various data connectors and third-party indicator libraries |
| `test` | `pytest`, `pytest-cov`, `pytest-xdist`, `codecov` | Running the test suite with coverage reporting |
| `test-rust` | `vectorbt[test]`, `maturin>=1.14,<2.0` | Running tests for the Rust engine, requires `maturin` for building the Rust extension |
| `docs` | `mkdocs-material`, `mkdocs-minify-plugin`, `ruamel.yaml`, `mako` | Building the documentation site |
| `all` | `vectorbt[rust]`, `vectorbt[full]`, `vectorbt[test]`, `vectorbt[docs]` | Installs all optional dependencies |

The `test-rust` extra is specifically designed for testing the Rust engine, as it includes `maturin` for building the `vectorbt-rust` extension locally during CI or development.

---

## Source Distribution Control

[MANIFEST.in:1-1]() contains a single directive:

```
prune docs
```

This instructs `setuptools` to exclude the `docs/` directory from source distribution archives (`.tar.gz`). All other paths discovered by `packages.find` are included by default. The effect is that documentation source files are not shipped to PyPI but remain in the Git repository.

Sources: [MANIFEST.in:1-1]()

---

## Infrastructure Relationships

The following diagram maps the project's infrastructure concerns to the concrete files and sub-packages that implement them.

```mermaid
graph TD
    subgraph "Build and Distribution"
        pyproject["pyproject.toml"]
        rust_pyproject["rust/pyproject.toml"]
        manifest["MANIFEST.in"]
        versionmod["vectorbt/_version.py"]
        pyproject -->|"reads version from"| versionmod
        manifest -->|"prunes docs/ from sdist"| pyproject
        pyproject -->|"defines optional dependency"| rust_pyproject
    end

    subgraph "Test Infrastructure"
        test_extra["[test] extra\npytest, pytest-cov\npytest-xdist, codecov"]
        test_rust_extra["[test-rust] extra\nmaturin"]
        tests_dir["tests/\n*.py, conftest.py"]
        github_actions_tests[".github/workflows/tests.yml"]

        test_extra -->|"drives"| tests_dir
        test_rust_extra -->|"builds and tests Rust engine"| tests_dir
        github_actions_tests -->|"runs tests with"| test_extra
        github_actions_tests -->|"runs Rust tests with"| test_rust_extra
    end

    subgraph "Documentation Infrastructure"
        docs_extra["[docs] extra\nmkdocs-material\nmkdocs-minify-plugin\nruamel.yaml, mako"]
        mkdocs_yml["mkdocs.yml"]
        docs_dir["docs/\nassets, templates, pages"]
        generate_api["docs/generate_api.py"]
        github_actions_docs[".github/workflows/docs.yml"]

        docs_extra -->|"builds"| mkdocs_yml
        mkdocs_yml -->|"reads"| docs_dir
        mkdocs_yml -->|"uses"| generate_api
        github_actions_docs -->|"builds and deploys docs"| docs_extra
    end

    subgraph "Utility Modules"
        typing_mod["vectorbt/_typing.py"]
        utils_pkg["vectorbt/utils/\nchecks.py, datetime_.py, etc."]
        typing_mod -->|"defines type aliases for"| utils_pkg
    end
```

Sources: [pyproject.toml:49-98](), [rust/pyproject.toml:1-37](), [MANIFEST.in:1-1](), [.github/workflows/tests.yml:1-78](), [tests/conftest.py:1-125]()

---

Detailed coverage of each infrastructure area is provided in the child pages:

- **[Testing Framework](#11.1)** — test file descriptions, coverage configuration, and how to run tests.
- **[Packaging, Build, and CI/CD](#11.2)** — full breakdown of `pyproject.toml` and `rust/pyproject.toml` sections, versioning mechanism, Dockerfile, and GitHub Actions workflows.
- **[Documentation System](#11.3)** — MkDocs configuration, navigation structure, custom theme assets, API generation, and local build instructions.
- **[Type System and Utility Modules](#11.4)** — details on `vectorbt/_typing.py` and the `vectorbt/utils/` package.

---

