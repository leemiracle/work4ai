<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 7 Development and Extension · fetched 2026-11-19 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-free-threaded.yml](.github/workflows/build-free-threaded.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docbuild.yml](.github/workflows/docbuild.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/weekly.yml](.github/workflows/weekly.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NOTES_FOR_MAINTAINERS.md](NOTES_FOR_MAINTAINERS.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [altair/__init__.py](altair/__init__.py)
- [doc/conf.py](doc/conf.py)
- [doc/getting_started/installation.rst](doc/getting_started/installation.rst)
- [doc/releases/changes.rst](doc/releases/changes.rst)
- [doc/user_guide/api.rst](doc/user_guide/api.rst)
- [images/cars.png](images/cars.png)
- [images/cars_scatter_bar.gif](images/cars_scatter_bar.gif)
- [tests/test_toplevel.py](tests/test_toplevel.py)
- [tools/__init__.py](tools/__init__.py)
- [tools/cleanup_nightlies.py](tools/cleanup_nightlies.py)
- [tools/generate_api_docs.py](tools/generate_api_docs.py)
- [tools/generate_nightly_version.py](tools/generate_nightly_version.py)

</details>



This page provides a high-level overview of how to contribute to the Altair codebase and extend its functionality. It covers the development environment, the schema-driven architecture, and the systems for testing and documentation.

## Development Environment Setup

Altair uses `uv` as its primary package and project manager for development. The workflow involves forking the repository, setting up a virtual environment, and installing all development extras.

```mermaid
graph TD
    subgraph "Local Setup"
    A["git clone"] --> B["uv venv -p 3.12"]
    B --> C["source .venv/bin/activate"]
    C --> D["uv sync --all-extras"]
    end

    subgraph "Development Cycle"
    D --> E["Edit Code"]
    E --> F["uv run task generate-schema-wrapper"]
    F --> G["uv run task test"]
    G -->|Failures| E
    G -->|Pass| H["git commit & push"]
    end

    H --> I["Create Pull Request"]
```

The `uv sync --all-extras` command ensures that all dependencies for testing, documentation building, and optional data backends are available [CONTRIBUTING.md:72-75]().

Sources: [CONTRIBUTING.md:18-88]()

## Schema Generation System

A defining characteristic of Altair's architecture is that the majority of the Python API is automatically generated from the Vega-Lite JSON schema. This ensures full conformance with the specification.

| Component | Description | Source File |
|:---|:---|:---|
| **Generator Script** | Downloads schemas and generates Python wrappers | `tools/generate_schema_wrapper.py` |
| **Low-level Wrappers** | Classes directly mapping to schema definitions | `altair/vegalite/v6/schema/core.py` |
| **High-level Wrappers** | Channel and Mixin classes for the user-facing API | `altair/vegalite/v6/schema/channels.py` |
| **Schema Versions** | Defined in project metadata | `pyproject.toml` |

The generation script is designed to be deterministic; if the Vega-Lite version is unchanged, the output remains identical [NOTES_FOR_MAINTAINERS.md:26-28]().

Sources: [NOTES_FOR_MAINTAINERS.md:3-28](), [CONTRIBUTING.md:92-99]()

## Build and Testing Infrastructure

Altair employs several GitHub Actions workflows to maintain code quality and cross-version compatibility.

*   **Build Pipeline (`build.yml`)**: Tests Altair against a matrix of Python versions (3.10 through 3.14) and dependency sets (minimum vs. latest) [.github/workflows/build.yml:9-14](). It also validates that the local schema generation matches the committed code [.github/workflows/build.yml:51-75]().
*   **Linting (`lint.yml`)**: Executes `ruff` for linting and formatting, and `mypy` for static type checking [.github/workflows/lint.yml:25-33]().
*   **Documentation Build (`docbuild.yml`)**: Verifies that the documentation and example gallery can be compiled without errors [.github/workflows/docbuild.yml:23-30]().

For more details on the infrastructure, see **[Build and Release Pipeline](#7.1)**.

Sources: [.github/workflows/build.yml:1-90](), [.github/workflows/lint.yml:1-34](), [.github/workflows/docbuild.yml:1-32]()

## Documentation System

The documentation is built using Sphinx and a set of custom extensions that allow embedding live Altair charts directly into the documentation pages.

```mermaid
graph LR
    subgraph "Input Space"
    DOC["doc/*.rst"]
    GAL["tests/examples_methods_syntax/*.py"]
    SRC["altair/*.py docstrings"]
    end

    subgraph "Processing (Sphinx)"
    CONF["doc/conf.py"]
    API_GEN["tools/generate_api_docs.py"]
    EXT["sphinxext/altairgallery.py"]
    end

    DOC --> CONF
    GAL --> EXT
    SRC --> API_GEN
    
    CONF --> HTML["HTML Documentation"]
    EXT --> HTML
    API_GEN --> HTML
```

The `doc/conf.py` file configures the `pydata_sphinx_theme` and various extensions like `sphinxext_altair.altairplot` for rendering charts [doc/conf.py:32-45]().

For more details on contributing to the docs, see **[Documentation System](#7.2)**.

Sources: [doc/conf.py:1-165](), [tools/generate_api_docs.py:1-20]()

## Extension Mechanisms

Altair is designed to be extensible through registry-based systems. This allows users and developers to plug in custom behaviors for data processing, rendering, and styling.

*   **Theming System**: Custom themes can be registered to provide consistent styling across visualizations. For details, see **[Theming System](#7.3)**.
*   **Renderer Registry**: Manages how the resulting Vega-Lite JSON is displayed (e.g., in Jupyter, as a PNG, or in a web browser).
*   **Data Transformers**: Allows for custom handling of large datasets, such as automatic conversion to Parquet or integration with `vegafusion`.

Sources: [altair/__init__.py:6-246](), [doc/conf.py:197-200]()

## Release Process

Releasing a new version of Altair involves a coordinated set of steps to update version strings, tag the repository, and publish to PyPI.

1.  **Version Update**: Version numbers must be synchronized in `altair/__init__.py` [altair/__init__.py:2]() and `doc/conf.py` [doc/conf.py:82]().
2.  **Publication**: The package is published using `uv run task publish` [RELEASING.md:45]().
3.  **Documentation Deployment**: The documentation is pushed to the GitHub Pages repository via `uv run task doc-publish-clean-build` [RELEASING.md:49]().

Sources: [RELEASING.md:1-78]()

---

