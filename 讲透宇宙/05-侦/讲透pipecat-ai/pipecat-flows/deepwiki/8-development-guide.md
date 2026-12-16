<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 8 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog/_template.md.j2](changelog/_template.md.j2)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive guide for developers contributing to or extending Pipecat Flows. It covers the development environment setup, project structure, development workflow, testing practices, and CI/CD automation.

For practical examples of building applications with Pipecat Flows, see [Example Applications](#7). For integration with external systems, see [Integration Guide](#6).

---

## Overview

Pipecat Flows uses a modern Python development toolchain centered around `uv` for fast dependency management and reproducible builds [pyproject.toml:31-47](). The project enforces code quality through automated formatting and linting via `ruff`, maintains test coverage with `pytest`, and manages releases using `towncrier` for changelog generation [pyproject.toml:62-139]().

The development workflow prioritizes:
- **Fast iteration**: `uv` provides near-instant dependency resolution.
- **Reproducibility**: `uv.lock` ensures consistent environments across machines [uv.lock:1-9]().
- **Quality gates**: Automated formatting and testing on every PR.
- **Structured Changes**: Mandatory changelog fragments for user-facing changes [CONTRIBUTING.md:34-57]().

**Sources:** [pyproject.toml:31-47](), [uv.lock:1-9](), [CONTRIBUTING.md:34-57]()

---

## Development Environment Setup

### Prerequisites

The project requires:
- **Python 3.11 or later** [pyproject.toml:11]().
- **uv** package manager (latest version).
- **Git** for version control.

### Project Setup

```bash
# Clone the repository
git clone https://github.com/pipecat-ai/pipecat-flows.git
cd pipecat-flows

# Install dependencies and create virtual environment
uv sync --group dev
```

The `uv sync --group dev` command installs dependencies from `pyproject.toml` [pyproject.toml:31-47]() and respects the locked versions in `uv.lock`, ensuring reproducible environments. The development group includes tools like `ruff`, `pytest`, and `towncrier` [pyproject.toml:31-47]().

**Sources:** [pyproject.toml:11](), [pyproject.toml:31-47](), [uv.lock:1-9]()

---

## Project Structure

```
pipecat-flows/
├── src/
│   └── pipecat_flows/          # Main package
├── tests/                       # Test suite
├── examples/                    # Example applications
├── changelog/                   # Towncrier fragments
├── pyproject.toml               # Project metadata and dependencies
└── uv.lock                      # Locked dependency versions
```

### Key Development Metadata

| File | Purpose |
|-----------|---------|
| `pyproject.toml` | Build system, dependencies, and tool configs [pyproject.toml:1-140]() |
| `uv.lock` | Deterministic dependency tree [uv.lock:1-90]() |
| `CONTRIBUTING.md` | Detailed contribution process [CONTRIBUTING.md:1-240]() |
| `changelog/` | Directory for `towncrier` release notes [pyproject.toml:93]() |

**Sources:** [pyproject.toml:1-140](), [uv.lock:1-90](), [CONTRIBUTING.md:1-240]()

---

## Development Workflow

### Development Cycle Diagram

This diagram bridges the developer's intent with the specific tools and processes defined in the codebase.

```mermaid
graph TB
    subgraph "LocalDevelopment"
        ["uv sync --group dev"] --> ["Edit src/pipecat_flows/"]
        ["Edit src/pipecat_flows/"] --> ["uv run ruff check --fix"]
        ["uv run ruff check --fix"] --> ["uv run pytest"]
        ["uv run pytest"] --> ["towncrier create"]
    end
    
    subgraph "VersionControl"
        ["git commit -m 'feat: ...'"] --> ["git push origin branch"]
        ["git push origin branch"] --> ["Create Pull Request"]
    end
    
    subgraph "CI_Validation"
        ["Ruff Linting"] -- "tool.ruff" --> ["Pass/Fail"]
        ["Pytest Suite"] -- "tool.pytest.ini_options" --> ["Pass/Fail"]
    end
    
    subgraph "Release_Process"
        ["towncrier build"] --> ["CHANGELOG.md"]
        ["CHANGELOG.md"] --> ["PyPI Release"]
    end
    
    "LocalDevelopment" --> "VersionControl"
    "VersionControl" --> "CI_Validation"
    "CI_Validation" -- "On Merge" --> "Release_Process"
```

**Sources:** [pyproject.toml:57-139](), [CONTRIBUTING.md:1-32](), [CONTRIBUTING.md:34-116]()

### Standard Development Steps

1. **Create feature branch**: `git checkout -b feature/name` [CONTRIBUTING.md:11-14]().
2. **Make changes**: Edit source files in `src/pipecat_flows/`.
3. **Format and Lint**: Run `uv run ruff check --fix` [CONTRIBUTING.md:131-133]().
4. **Run tests**: Run `uv run pytest` [pyproject.toml:57-60]().
5. **Create Changelog Fragment**: Add a file to `changelog/` using `<PR_number>.<type>.md` [CONTRIBUTING.md:40-44]().
6. **Submit PR**: Open a pull request on GitHub [CONTRIBUTING.md:29-32]().

**Sources:** [CONTRIBUTING.md:1-44](), [pyproject.toml:57-60]()

---

## Code Quality and Documentation

### Ruff Configuration

The project uses **ruff** for linting and formatting, targeting modern Python (UP) and Google-style docstrings (D) [pyproject.toml:66-83]().

```bash
# Check for linting errors and format issues
uv run ruff check

# Auto-fix issues
uv run ruff check --fix
```

### Docstring Conventions

Contributors must follow Google-style docstrings [CONTRIBUTING.md:135-137]().
- **Regular Classes**: Purpose, `__init__` with `Args:` [CONTRIBUTING.md:139-143]().
- **Dataclasses**: Field documentation in `Parameters:` [CONTRIBUTING.md:145-148]().
- **Deprecations**: Use `warnings.warn()` and `.. deprecated::` directive [CONTRIBUTING.md:184-190]().

**Sources:** [pyproject.toml:66-83](), [CONTRIBUTING.md:135-190]()

---

## Testing Overview

The project uses `pytest` with `pytest-asyncio` for asynchronous testing [pyproject.toml:37-38](). Tests are located in the `tests/` directory [pyproject.toml:59]().

### Running Tests Locally

```bash
# Run all tests
uv run pytest

# Run with coverage (requires pytest-cov)
uv run pytest --cov=src
```

For detailed testing practices, test structure, and coverage requirements, see [Testing](#8.1).

**Sources:** [pyproject.toml:37-40](), [pyproject.toml:57-60]()

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for continuous integration. The pipeline enforces quality gates before any code is merged.

### CI/CD Workflow Architecture

This diagram maps the CI/CD stages to the specific configuration defined in `pyproject.toml`.

```mermaid
graph TD
    subgraph "QualityChecks"
        ["Ruff Linter"] -- "tool.ruff.lint" --> ["Import/Docstring Rules"]
        ["Ruff Formatter"] -- "line-length = 100" --> ["Style Consistency"]
    end

    subgraph "TestAutomation"
        ["Pytest"] -- "asyncio_mode = auto" --> ["Unit Tests"]
    end

    subgraph "ReleasePrep"
        ["Towncrier"] -- "changelog/_template.md.j2" --> ["CHANGELOG.md Update"]
    end

    "QualityChecks" --> "TestAutomation"
    "TestAutomation" --> "ReleasePrep"
```

**Sources:** [pyproject.toml:57-139](), [changelog/_template.md.j2:1-17]()

For detailed information about each workflow, see [CI/CD Pipeline](#8.2).

---

## Contributing Guidelines

Every PR making a user-facing change must include a changelog fragment in the `changelog/` directory [CONTRIBUTING.md:34-38](). Valid types include `added`, `changed`, `deprecated`, `removed`, `fixed`, `performance`, `security`, and `other` [pyproject.toml:101-139]().

For detailed contribution guidelines, including the PR process and style guide, see [Contributing](#8.3).

---

## Next Steps

- **Testing**: See [Testing](#8.1) for detailed test structure and practices.
- **CI/CD Pipeline**: See [CI/CD Pipeline](#8.2) for workflow details.
- **Contributing**: See [Contributing](#8.3) for submission guidelines.

---

