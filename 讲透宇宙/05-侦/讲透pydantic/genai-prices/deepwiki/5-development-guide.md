<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/genai-prices · page 5 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [prices/pyproject.toml](prices/pyproject.toml)
- [prices/src/prices/__main__.py](prices/src/prices/__main__.py)
- [prices/src/prices/inject_providers.py](prices/src/prices/inject_providers.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide covers the development workflow, build system, and toolchain for contributors working with the `genai-prices` codebase. It explains how to set up a local development environment, use the build system, run tests, and contribute to the project.

For information about the overall system architecture, see [System Architecture](#4). For deployment and release processes, see [Operations and Deployment](#6).

## Development Environment Setup

The `genai-prices` project is a monorepo that uses `uv` as the primary dependency manager for Python and `npm` for JavaScript components. The environment supports Python 3.9 through 3.13.

### Prerequisites and Installation

The project requires `uv` for Python dependency management and `pre-commit` for code quality hooks [Makefile:4-9](). The main installation command handles both dependency installation and pre-commit setup:

```bash
make install
```

This command performs several key setup steps:
- Installs all package dependencies using `uv sync --frozen --all-packages --all-extras` [Makefile:13]().
- Sets up pre-commit hooks with `pre-commit install --install-hooks` [Makefile:14]().
- Configures the development environment for the monorepo workspace.

### Monorepo Workspace Structure

The development environment is organized as a `uv` workspace with members defined in the root configuration:

```mermaid
graph TD
    subgraph "Root Workspace [pyproject.toml]"
        ROOT["genai-prices-root"]
        ROOT_DEPS["Dev Dependencies<br/>ruff, basedpyright, pytest"]
    end

    ROOT --> PRICES["prices/<br/>Data Pipeline"]
    ROOT --> PY_PKG["packages/python/<br/>Python Library"]
    ROOT --> JS_PKG["packages/js/<br/>JS/TS Library"]

    subgraph "Data & Logic"
        PRICES --> YML["Provider YAMLs<br/>prices/providers/"]
        PRICES --> SRC["Build Logic<br/>prices/src/prices/"]
    end

    subgraph "Distribution"
        PY_PKG --> PY_DIST["PyPI: genai-prices"]
        JS_PKG --> JS_DIST["npm: @pydantic/genai-prices"]
    end
```

Sources: [pyproject.toml:32-33](), [CLAUDE.md:25-30]()

## Build System Overview

The development workflow is orchestrated through a `Makefile` that provides targets for building, testing, and maintaining the pricing data and packages.

### Core Build Targets

The build system centers around data processing and package preparation. The `prices` module serves as the primary CLI for these operations [prices/src/prices/__main__.py:17-32]().

```mermaid
graph LR
    subgraph "Build Commands"
        BP["make build-prices"]
        PD["make package-data"]
        IP["make inject-providers"]
    end

    subgraph "Code Entities"
        BUILD_MOD["prices.build"]
        PKG_MOD["prices.package_data"]
        INJ_MOD["prices.inject_providers"]
    end

    subgraph "Artifacts"
        DATA_JSON["prices/data.json"]
        README["README.md"]
    end

    BP --> BUILD_MOD
    BUILD_MOD --> DATA_JSON
    PD --> PKG_MOD
    IP --> INJ_MOD
    INJ_MOD --> README
```

Key build commands include:
- `make build-prices`: Validates YAML provider files and generates `prices/data.json` [Makefile:30-32]().
- `make package-data`: Prepares pricing data for Python and JavaScript packages [Makefile:34-36]().
- `make inject-providers`: Updates the `README.md` with the current list of supported providers [Makefile:88-90](), [prices/src/prices/inject_providers.py:9-17]().
- `make build`: Runs the complete build pipeline [Makefile:38-39]().

Sources: [Makefile:30-40](), [prices/src/prices/__main__.py:4-8](), [prices/src/prices/inject_providers.py:9-25]()

### Code Quality and Formatting

The project uses `ruff` for code formatting and linting, with `basedpyright` for static type checking:

```bash
make format    # Format code and fix lint issues using ruff
make lint      # Check code formatting and style
make typecheck # Run basedpyright static type checking
```

Sources: [Makefile:20-29](), [Makefile:92-94](), [pyproject.toml:35-48](), [pyproject.toml:96-104]()

## Testing Framework

The testing system supports multiple Python versions and provides comprehensive coverage reporting.

### Test Execution and Coverage

The testing framework uses `pytest` with `coverage` for test execution and analysis [Makefile:96-101]().

```mermaid
graph TD
    T["make test"] --> PYTEST["pytest"]
    T --> USAGE["extract_usages.py"]
    
    TC["make testcov"] --> T
    TC --> HTML["coverage html"]
    
    TAP["make test-all-python"] --> V39["Python 3.9"]
    TAP --> V310["Python 3.10"]
    TAP --> V311["Python 3.11"]
    TAP --> V312["Python 3.12"]
    TAP --> V313["Python 3.13"]
    
    V39 & V310 & V311 & V312 & V313 --> COMBINE["coverage combine"]
```

The `test-all-python` target creates separate virtual environments for each Python version to ensure compatibility across the supported range [Makefile:107-115]().

Sources: [Makefile:96-116](), [pyproject.toml:57-63](), [pyproject.toml:66-94]()

## Data Management Workflow

The project includes specialized commands for managing pricing data from external sources, managed by the `prices` module [prices/src/prices/__main__.py:18-32]().

### External Data Integration

These commands integrate with external pricing APIs and services to maintain current pricing information:

| Command | Source / Action | File Reference |
| :--- | :--- | :--- |
| `make helicone-get` | Pulls prices from Helicone | [Makefile:45-48]() |
| `make openrouter-get` | Pulls prices from OpenRouter | [Makefile:50-52]() |
| `make litellm-get` | Pulls prices from LiteLLM | [Makefile:54-56]() |
| `make simonw-prices-get` | Pulls from Simon Willison's dataset | [Makefile:58-60]() |
| `make update-price-discrepancies` | Updates discrepancy reports | [Makefile:73-75]() |
| `make check-for-price-discrepancies` | Validates data against sources | [Makefile:80-82]() |

Sources: [Makefile:45-83](), [prices/src/prices/__main__.py:9-14]()

## Package Configuration

### Python Package Structure

The Python package is configured with modern packaging standards:
- **Build System**: Uses `uv_build` backend [prices/pyproject.toml:1-3]().
- **Python Support**: Compatible with Python 3.9+ [pyproject.toml:7]().
- **Dependencies**: Core dependencies include `httpx`, `pydantic`, and `ruamel-yaml` for data processing [prices/pyproject.toml:13]().
- **Development**: The root package is marked as `Private :: do not release` to prevent accidental publishing of the workspace root [pyproject.toml:8-9]().

Sources: [pyproject.toml:1-10](), [prices/pyproject.toml:1-14]()

---

