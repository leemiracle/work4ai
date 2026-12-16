<!-- source: DeepWiki mcp.deepwiki.com · repo plotly/plotly.py · page 8 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- [RELEASE.md](RELEASE.md)
- [doc/README.md](doc/README.md)
- [plotly/figure_factory/README.md](plotly/figure_factory/README.md)
- [tests/test_optional/test_px/test_px_input.py](tests/test_optional/test_px/test_px_input.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers who want to contribute to `plotly.py`. It covers the development environment setup, repository structure, contribution workflow, code quality standards, and the CI/CD pipeline that ensures code quality. 

For detailed information about specific aspects of development:
- Testing infrastructure and pytest usage: see [Testing Infrastructure](#8.1)
- Documentation building and the Sphinx/Jupyter pipeline: see [Documentation System](#8.2)
- Performance considerations for data serialization and optimization: see [Performance Optimization](#8.3)

---

## Development Environment Setup

### Prerequisites and Installation

The `plotly.py` repository uses modern Python tooling with `uv` for fast dependency management and virtual environment creation. The project supports Python 3.8 through 3.12+ in CI [ .circleci/config.yml:11-14 ]().

**Installation Steps:**

```bash
# Clone the repository
git clone https://github.com/your_github_id/plotly.py.git
cd plotly.py

# Install uv (package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment
uv venv --python 3.12
source .venv/bin/activate

# Install development dependencies (Editable install)
uv sync --extra dev
```

### Dependency Groups

The project organizes dependencies into several optional groups within `pyproject.toml` [ CONTRIBUTING.md:146-147 ]():

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| `dev_core` | Core testing and code quality | `pytest`, `ruff` [ .circleci/config.yml:151-155 ]() |
| `dev_optional` | Full feature testing | `pandas`, `numpy`, `kaleido`, `narwhals`, `pyarrow` [ .circleci/config.yml:126-129 ]() |
| `dev` | General development | Includes core and optional requirements [ CONTRIBUTING.md:112-120 ]() |

Sources: [CONTRIBUTING.md:88-120](), [.circleci/config.yml:23-29]()

---

## Repository Structure Overview

### System Architecture to Code Entity Map

The following diagram bridges the high-level system components to their specific locations in the codebase.

**Codebase Entity Map**
```mermaid
graph TB
    subgraph "Natural Language Space"
        CoreLogic["Core Figure Logic"]
        HighLevelAPI["High-Level API (PX)"]
        LowLevelAPI["Low-Level API (GO)"]
        DataHandling["Data Processing"]
        RenderSystem["Rendering & I/O"]
    end

    subgraph "Code Entity Space"
        basedatatypes["plotly/basedatatypes.py<br/>BaseFigure class"]
        express["plotly/express/<br/>_core.py"]
        graph_objs["plotly/graph_objects.py<br/>Generated from codegen/"]
        narwhals["Narwhals integration<br/>test_px_input.py"]
        io_mod["plotly/io/<br/>_renderers.py"]
    end

    CoreLogic --- basedatatypes
    HighLevelAPI --- express
    LowLevelAPI --- graph_objs
    DataHandling --- narwhals
    RenderSystem --- io_mod

    style basedatatypes stroke-dasharray: 5 5
    style graph_objs stroke-dasharray: 5 5
```

### Key Directories

- **`plotly/`**: Main package source code.
  - **`graph_objects/`**: (often imported as `go`) generated from the `plotly.js` schema via the `codegen/` system [ CONTRIBUTING.md:19-22 ]().
  - **`express/`**: (imported as `px`) high-level API logic [ CONTRIBUTING.md:28-30 ]().
  - **`io/`**: Interface for displaying, reading, and writing figures [ CONTRIBUTING.md:34-35 ]().
- **`codegen/`**: Contains the scripts that transform the `plotly.js` JSON schema into Python classes [ CONTRIBUTING.md:22 ]().
- **`tests/`**: Organized by category: `test_core`, `test_optional`, `test_io`, and `test_init` [ .circleci/config.yml:75-113 ]().
- **`doc/`**: Documentation source files, including tutorials and API reference [ doc/README.md:5-10 ]().

Sources: [CONTRIBUTING.md:19-41](), [doc/README.md:1-15]()

---

## Contribution Workflow

### Git and PR Workflow

```mermaid
graph LR
    "git checkout -b branch" --> "Edit Code"
    "Edit Code" --> "ruff check ."
    "ruff check ." --> "pytest tests/"
    "pytest tests/" --> "git push origin branch"
    "git push origin branch" --> "Open PR"
    "Open PR" --> "CI Pipeline"
```

1. **Branching**: Never work on `main` directly. Use `git checkout -b your-branch` [ CONTRIBUTING.md:156-163 ]().
2. **Development**: If modifying `js/` components, run `npm run build` [ CONTRIBUTING.md:130-135 ]().
3. **Formatting**: Run `ruff check .` to ensure compliance with project style [ CONTRIBUTING.md:150-151 ]().
4. **Pull Request**: Fill out the PR template, linking the relevant issue and providing a demo [ .github/pull_request_template.md:7-17 ]().

Sources: [CONTRIBUTING.md:156-168](), [.github/pull_request_template.md:1-31]()

---

## CI/CD Pipeline Architecture

### CircleCI Workflow

The project uses CircleCI to validate contributions across a matrix of Python and dependency versions.

**CI Job Map**
```mermaid
graph TD
    subgraph "Validation Jobs"
        ruff_job["check-code-formatting<br/>ruff format --check"]
    end

    subgraph "Test Matrix"
        core_py["test_core_py<br/>tests/test_core"]
        opt_py["test_optional_py<br/>tests/test_optional"]
        kaleido_v0["test_kaleido_v0<br/>kaleido==0.2.1"]
    end

    subgraph "Visual Regression"
        percy_job["python_311_percy<br/>Visual Diff (Percy)"]
    end

    ruff_job --> core_py
    core_py --> opt_py
    opt_py --> percy_job
    opt_py --> kaleido_v0
```

### Test Categories

- **Core Tests**: Run via `python -m pytest tests/test_core` [ .circleci/config.yml:40 ]().
- **Optional Tests**: Covers integrations like `pandas`, `polars`, and `pyarrow` [ .circleci/config.yml:90 ]().
- **Initialization Tests**: Verifies `test_init/test_lazy_imports.py` to ensure heavy dependencies aren't imported on startup [ .circleci/config.yml:110-113 ]().
- **Visual Regression**: Uses `percy` to detect rendering regressions in `plotly-express.py` across different `pandas` versions [ .circleci/config.yml:204-242 ]().

Sources: [.circleci/config.yml:17-113](), [.circleci/config.yml:204-242]()

---

## Documentation Build System

The documentation is split into two primary components:

1. **Tutorials (`doc/python/`)**: Markdown files handled via `jupytext`. They are executed and converted to static HTML [ doc/README.md:15-18 ]().
2. **API Reference (`doc/apidoc/`)**: Generated using `Sphinx` and the `autodoc` extension from Python docstrings [ doc/README.md:80-83 ]().

For detailed instructions on the build pipeline, see [Documentation System](#8.2).

Sources: [doc/README.md:15-85]()

---

## Release Process

Releases involve a strict manual QA step for Jupyter environments since automated testing for Jupyter is not currently available [ RELEASE.md:49 ]().

1. **Version Update**: Update `pyproject.toml`, `CHANGELOG.md`, and `CITATION.cff` [ RELEASE.md:25-32 ]().
2. **Manual QA**: Install the generated `.whl` and verify `go.Figure()` and `go.FigureWidget()` render correctly in both JupyterLab and Jupyter Notebook [ RELEASE.md:61-88 ]().
3. **Publication**: Use `twine upload` to push artifacts to PyPI [ RELEASE.md:107-109 ]().

Sources: [RELEASE.md:21-109]()

---

