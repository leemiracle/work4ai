<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 10 Development and Contributing · fetched 2026-11-12 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CODEOWNERS
- asv.conf.json
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- docs/api/newton.rst
- pyproject.toml
- uv.lock

</details>



This page provides an overview of Newton's development workflow and contribution process. Newton uses modern Python tooling (`uv`, `ruff`, `pre-commit`) and GitHub Actions CI/CD to maintain code quality and reliability across platforms.

## Prerequisites and Legal Requirements

Before contributing, please review the Contributor License Agreement (CLA) and contribution guidelines at `[CONTRIBUTING.md:7]()`. All participation is bound by the Linux Foundation Code of Conduct `[CONTRIBUTING.md:3]()`.

**Development Requirements:**
- **Python 3.10** or higher (3.11+ recommended) `[pyproject.toml:29]()`
- **Git** for version control
- **uv** package manager (recommended) `[pyproject.toml:2]`
- **NVIDIA GPU** with Compute capability 5.0+ (Maxwell) and Driver 545+ for GPU-accelerated features `[pyproject.toml:22-26]()`

Sources: `[pyproject.toml:2-29]`, `[CONTRIBUTING.md:3-7]`

## Repository Structure

Newton's repository follows a standard Python project layout:

| Directory | Purpose |
|-----------|---------|
| `newton/` | Core library source code `[pyproject.toml:6]` |
| `newton/examples/` | Example applications demonstrating Newton capabilities `[newton/examples/__init__.py:1]()` |
| `newton/tests/` | Test suite using Python's `unittest` framework `[newton/tests/test_examples.py:1]()` |
| `docs/` | Sphinx documentation source files `[docs/api/newton.rst:1]()` |
| `.github/workflows/` | GitHub Actions CI/CD workflow definitions `[.github/workflows/ci.yml:1]()` |
| `pyproject.toml` | Project metadata, dependencies, and tool configuration `[pyproject.toml:1-184]()` |
| `uv.lock` | Locked dependency versions for reproducible environments `[uv.lock:1-3]()` |

Sources: `[pyproject.toml:1-184]`, `[uv.lock:1-3]`, `[newton/examples/__init__.py:1]`, `[newton/tests/test_examples.py:1]`, `[docs/api/newton.rst:1]`, `[.github/workflows/ci.yml:1]`

## Quick Start for Contributors

This section provides the minimal workflow to start contributing. For detailed setup instructions, see [Development Environment Setup](#10.1).

### 1. Fork and Clone
```bash
git clone https://github.com/YOUR_USERNAME/newton.git
cd newton
```

### 2. Set Up Development Environment
Using `uv` (recommended):
```bash
# Sync development environment with dev extras
uv sync --extra dev
```

Using `pip` in a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]" --extra-index-url https://pypi.nvidia.com/
```

Sources: `[pyproject.toml:114-118]()`

### 3. Make Changes and Validate
```bash
# Run tests locally
uv run --extra dev -m newton.tests

# Run linting/formatting via pre-commit
uvx pre-commit run -a
```

Sources: `[pyproject.toml:114-118]()`, `[.github/workflows/ci.yml:1-185]()`

## Development Workflow Overview

The development workflow bridges local coding with automated cloud validation by mapping local workspace actions directly to package targets and modules.

Diagram: Local Development to Test Execution Mapping
```mermaid
flowchart TD
    subgraph Local_Workspace["Local Workspace (Natural Language Space)"]
        direction TB
        A["Sync Dependencies"] --> B["Run Code Formatting"]
        B --> C["Execute Unit Tests"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        direction TB
        D["uv_sync[\"uv sync --extra dev\"]"] --> E["pre_commit_run[\"uvx pre-commit run -a\"]"]
        E --> F["newton_tests[\"uv run --extra dev -m newton.tests\"]"]
    end

    A --- D
    B --- E
    C --- F
```
Sources: `[pyproject.toml:114-118]`, `[.github/workflows/ci.yml:1-185]`

## CI/CD Pipeline Overview

Newton uses GitHub Actions for continuous integration. The pipeline validates cross-platform support and dependency resolution. For details, see [CI/CD Pipeline Architecture](#10.3).

Diagram: CI/CD Pipeline Architecture Mapping
```mermaid
flowchart TB
    subgraph Triggers["Pipeline Triggers (Natural Language Space)"]
        Push["Push to main branch"]
        PR["Pull Request"]
        Tag["Tag v* Release"]
    end

    subgraph Code_Entities["Workflow Code Entities (.github/workflows/)"]
        direction TB
        CI_Workflow["ci.yml"] --> CompatJob["python-compatibility-test"]
        CompatJob --> InstallJob["dependency-install-test"]
        InstallJob --> UnitTestJob["newton-unittests"]
        
        Release_Workflow["release.yml"] --> BuildWheel["build_wheel"]
        BuildWheel --> PublishPyPI["publish-to-pypi"]
        BuildWheel --> GithubRelease["create-github-release"]
    end

    Push --> CI_Workflow
    PR --> CI_Workflow
    Tag --> Release_Workflow
```
Sources: `[.github/workflows/ci.yml:1-101]`, `[.github/workflows/release.yml:1-93]`

### Supported Test Platforms
Newton's CI pipeline validates code across multiple platforms:

| Platform | Runner Type | Purpose |
|----------|-------------|---------|
| **Ubuntu Latest** | GitHub Hosted | Primary Linux testing `[.github/workflows/ci.yml:62]()` |
| **Ubuntu ARM** | `ubuntu-24.04-arm` | ARM64 architecture (e.g., Jetson) validation `[.github/workflows/ci.yml:63]()` |
| **Windows Latest** | GitHub Hosted | Windows platform support `[.github/workflows/ci.yml:64]()` |
| **macOS Latest** | GitHub Hosted | macOS (CPU-only) support `[.github/workflows/ci.yml:65]()` |

Sources: `[.github/workflows/ci.yml:57-67]()`

## Detailed Contributing Guide

This page provides a high-level overview. Detailed information is organized into the following subsections:

| Page | Topic | Description |
|------|-------|-------------|
| [Development Environment Setup](#10.1) | Setup | Installing `uv`, managing `uv.lock`, and system dependencies `[pyproject.toml:1-184]()` |
| [Testing Framework](#10.2) | Testing | `unittest` organization, parallel execution, and coverage `[pyproject.toml:116]()` |
| [CI/CD Pipeline Architecture](#10.3) | Automation | GitHub Actions for PRs, docs deployment, and releases `[.github/workflows/ci.yml:1-185]()` |
| [Benchmarking with ASV](#10.4) | Performance | Tracking regressions using Airspeed Velocity `[asv.conf.json:1-23]()` |
| [Code Quality Tools and Standards](#10.5) | Standards | Ruff configuration, docstring styles, and naming conventions `[pyproject.toml:177-182]()` |
| [Documentation and API Reference Generation](#10.6) | Documentation | Sphinx build, API reference generation, and changelog workflow `[docs/api/newton.rst:1-85]()` |

Sources: `[pyproject.toml:1-184]`, `[.github/workflows/ci.yml:1-185]`, `[asv.conf.json:1-24]`, `[docs/api/newton.rst:1-86]`

## Code Quality Standards

Newton maintains strict coding standards to ensure maintainability and performance. For details, see [Code Quality Tools and Standards](#10.5).

- **Commit Messages**: Use imperative mood (e.g., "Fix X", not "Fixed X") `[CONTRIBUTING.md:7]()`.
- **Internal Modules**: `newton/_src/` is private; user-facing symbols must be exposed via public modules `[CONTRIBUTING.md:77]()`.
- **Formatting**: `Ruff` is used for Python linting and code formatting `[pyproject.toml:177-182]`.
- **Pre-commit**: Local code must pass `pre-commit` checks including `ruff`, `uv-lock`, and `typos` `[.github/workflows/ci.yml:1-185]()`.

Sources: `[pyproject.toml:177-182]`, `[CONTRIBUTING.md:7-77]`, `[.github/workflows/ci.yml:1-185]`

## Testing Overview

Newton uses a custom test runner that wraps `unittest`. For details, see [Testing Framework](#10.2).

- **Parallelism**: Runs in parallel processes by default to optimize execution time `[pyproject.toml:114-118]()`.
- **Isolating Tests**: Use the `-k` argument to filter specific tests (e.g., `test_examples`) `[pyproject.tests:1]()`.
- **Device Caching**: CI utilizes `actions/cache` to persist Warp kernel caches across runs `[.github/workflows/ci.yml:127-135]()`.

Sources: `[pyproject.toml:114-118]`, `[.github/workflows/ci.yml:127-135]`

## Documentation Workflow

Documentation is built using Sphinx and deployed to GitHub Pages. For details, see [Documentation and API Reference Generation](#10.6).

- **Environment**: Sphinx build requires `pandoc` for processing Jupyter notebooks `[pyproject.toml:131-133]()`.
- **API Generation**: `docs/generate_api.py` automatically discovers public modules from `newton.__all__` `[docs/api/newton.rst:1-25]()`.
- **Verification**: Pull requests verify that API docs are up-to-date by running verification targets and checking for git diffs `[.github/workflows/ci.yml:1-185]()`.

Sources: `[pyproject.toml:131-133]`, `[docs/api/newton.rst:1-25]`, `[.github/workflows/ci.yml:1-185]`

---

