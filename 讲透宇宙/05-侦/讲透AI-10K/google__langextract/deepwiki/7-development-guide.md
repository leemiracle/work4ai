<!-- source: DeepWiki mcp.deepwiki.com · repo google/langextract · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [autoformat.sh](autoformat.sh)
- [tests/.pylintrc](tests/.pylintrc)
- [tox.ini](tox.ini)

</details>



This guide provides information for developers who want to contribute to LangExtract. It covers the development environment setup, testing infrastructure, code quality standards, CI/CD workflows, and the pull request process.

For detailed information on specific topics, see:
- Test organization: unit tests, integration and live API tests, pytest markers, tox environments: [Testing](#7.1)
- GitHub Actions: format check, test matrix, live API tests, plugin integration, Ollama container tests: [CI/CD Workflows](#7.2)
- pyink formatting, isort, pylint, pytype, import-linter, pre-commit hooks and autoformat.sh: [Code Quality Standards](#7.3)
- PR validation automation: linked issue and community support checks, size labels, template validation, up-to-date/auto-update and revalidation workflows: [Pull Request Process](#7.4)
- Versioning, PyPI publish workflow, Zenodo automated publication, DOI minting, CITATION.cff: [Release and Publishing](#7.5)
- skills/langextract-usage Agent Skill: contents, installation into AI coding assistants, and maintenance: [Agent Skills Integration](#7.6)

---

## Development Workflow Overview

### Development Lifecycle Diagram
This diagram maps the local development process to the CI/CD validation gates.

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer<br/>Workstation"]
        FORK["Fork/Branch<br/>Creation"]
        LOCAL_FMT["./autoformat.sh<br/>pyink + isort"]
        LOCAL_TEST["tox<br/>py310/py311/py312"]
        COMMIT["Git Commit<br/>& Push"]
    end
    
    subgraph "Pre-merge Validation"
        PR["Pull Request<br/>to main"]
        FORMAT_CHECK["format-check<br/>pyink --check<br/>isort --check-only"]
        IMPORT_CHECK["import-check<br/>lint-imports"]
        UNIT_TESTS["test job<br/>py310/py311/py312<br/>tox -e py*,lint-src,lint-tests"]
        SIZE_CHECK["PR Size<br/>Labels (XS to XL)"]
        INFRA_CHECK["Infrastructure<br/>Protection"]
        LINKED_ISSUE["Linked Issue<br/>Validation"]
    end
    
    subgraph "Conditional Integration Tests"
        PROVIDER_CHANGES["Provider Files<br/>Changed?"]
        PLUGIN_TEST["plugin-integration-test<br/>tox -e plugin-smoke<br/>tox -e plugin-integration"]
        OLLAMA_CHANGES["Ollama Files<br/>Changed?"]
        OLLAMA_TEST["ollama-integration-test<br/>Docker + gemma2:2b"]
        API_KEYS["API Keys<br/>Available?"]
        LIVE_API["live-api-tests<br/>tox -e live-api"]
    end
    
    subgraph "Fork PR Workflow"
        FORK_PR["Fork PR<br/>Labeled"]
        READY_LABEL["ready-to-merge<br/>label added"]
        MAINTAINER_CHECK["Maintainer<br/>Permission Check"]
        SHA_PIN["Commit SHA<br/>Pinning"]
        MERGE_TEST["Merge +<br/>Live API Tests"]
    end
    
    DEV --> FORK
    FORK --> LOCAL_FMT
    LOCAL_FMT --> LOCAL_TEST
    LOCAL_TEST --> COMMIT
    COMMIT --> PR
    
    PR --> FORMAT_CHECK
    PR --> IMPORT_CHECK
    PR --> UNIT_TESTS
    PR --> SIZE_CHECK
    PR --> INFRA_CHECK
    PR --> LINKED_ISSUE
    
    PR --> PROVIDER_CHANGES
    PROVIDER_CHANGES -->|"Yes"| PLUGIN_TEST
    
    PR --> OLLAMA_CHANGES
    OLLAMA_CHANGES -->|"Yes"| OLLAMA_TEST
    
    UNIT_TESTS --> API_KEYS
    API_KEYS -->|"Available"| LIVE_API
    
    FORK_PR --> READY_LABEL
    READY_LABEL --> MAINTAINER_CHECK
    MAINTAINER_CHECK --> SHA_PIN
    SHA_PIN --> MERGE_TEST
```

**Sources:** [CONTRIBUTING.md:121-146](), [.github/workflows/ci.yaml:108-134]()

---

## Development Environment Setup

### Required Tools

The development environment requires Python 3.10+ [tox.ini:16](). Install the development and testing dependencies using the `dev` and `test` extras:

```bash
pip install -e ".[dev,test,all]"
```

This installs the following core development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `pyink` | 24.3.0 | Google-style Python formatter (Black fork) |
| `isort` | 5.13.2 | Import statement sorter |
| `pylint` | >=3.0.0 | Static code analyzer |
| `import-linter` | 2.11 | Architectural layer enforcement |
| `tox` | | Multi-environment test automation |
| `pytest` | | Core testing framework |

**Sources:** [tox.ini:29-31](), [tox.ini:37-38](), [tox.ini:43-44](), [CONTRIBUTING.md:70-84](), [.github/workflows/ci.yaml:45-46]()

### Formatting Configuration

LangExtract enforces Google's Python Style Guide. Configuration is centralized in `pyproject.toml` (not provided, but inferred from usage):

- **Line Length**: 80 characters.
- **Indentation**: 2 spaces.
- **Imports**: Sorted using the `google` profile.
- **Pre-commit**: Automated checks for whitespace and YAML [ .pre-commit-config.yaml:34-47]().

### Quick Format Script

The `./autoformat.sh` script is the primary tool for maintaining code style. It runs `isort`, `pyink`, and `pre-commit` in sequence [autoformat.sh:21-25]().

```bash
./autoformat.sh
```

**Sources:** [autoformat.sh:16-25](), [CONTRIBUTING.md:52-55]()

---

## Testing Infrastructure

### Test Execution Flow
The following diagram illustrates how different test types are routed through `tox` and `pytest`.

```mermaid
graph TB
    subgraph "Test Suite (tests/)"
        UNIT["*_test.py<br/>Unit Tests"]
        LIVE_API["test_live_api.py<br/>@pytest.mark.live_api"]
        PLUGIN_E2E["provider_plugin_test.py<br/>@pytest.mark.requires_pip"]
        PLUGIN_SMOKE["provider_plugin_test.py<br/>PluginSmokeTest"]
        OLLAMA_INTEGRATION["test_ollama_integration.py"]
    end
    
    subgraph "Tox Environments"
        PY310["py310<br/>Python 3.10"]
        PY311["py311<br/>Python 3.11"]
        PY312["py312<br/>Python 3.12"]
        FORMAT["format<br/>isort --check<br/>pyink --check"]
        LINT_SRC["lint-src<br/>pylint langextract"]
        LINT_TESTS["lint-tests<br/>pylint tests"]
        LIVE_API_ENV["live-api<br/>pytest -m live_api"]
        OLLAMA_INTEGRATION_ENV["ollama-integration<br/>pytest tests/test_ollama_integration.py"]
        PLUGIN_INTEGRATION_ENV["plugin-integration<br/>pytest tests/provider_plugin_test.py::PluginE2ETest"]
        PLUGIN_SMOKE_ENV["plugin-smoke<br/>pytest tests/provider_plugin_test.py::PluginSmokeTest"]
    end
    
    subgraph "Pytest Markers"
        MARKER_LIVE["live_api"]
        MARKER_PIP["requires_pip"]
        MARKER_INT["integration"]
    end
    
    UNIT --> PY310
    UNIT --> PY311
    UNIT --> PY312
    
    LIVE_API --> MARKER_LIVE
    MARKER_LIVE --> LIVE_API_ENV
    
    PLUGIN_E2E --> MARKER_PIP
    MARKER_PIP --> PLUGIN_INTEGRATION_ENV
    
    PLUGIN_SMOKE --> PLUGIN_SMOKE_ENV
    
    OLLAMA_INTEGRATION --> OLLAMA_INTEGRATION_ENV
    
    PY310 --> LINT_SRC
    PY311 --> LINT_TESTS
    PY312 --> FORMAT
```

**Sources:** [tox.ini:16](), [tox.ini:24-26](), [tox.ini:32-34](), [tox.ini:37-40](), [tox.ini:43-46](), [tox.ini:48-61](), [tox.ini:63-70](), [tox.ini:72-81](), [tox.ini:83-87]()

### Test Categories

Tests are organized using `pytest` markers defined in `tox.ini` and `pyproject.toml` (not provided, but inferred from usage):

| Marker | Purpose |
|--------|---------|
| `live_api` | Marks tests requiring live LLM API access (Gemini, OpenAI, etc.) [tox.ini:25]() |
| `requires_pip` | Tests that perform `pip` operations (used for plugin testing) [tox.ini:25]() |
| `integration` | Tests combining multiple system components [tox.ini:25]() |

### Running Tests Locally

```bash
# Run standard unit tests (excluding live_api, requires_pip, integration)
pytest -ra -m "not live_api and not requires_pip and not integration"

# Run linting for source code
pylint --rcfile=.pylintrc langextract

# Run linting for test code
pylint --rcfile=tests/.pylintrc tests

# Run full suite across supported Python versions and linting environments
tox
```

**Sources:** [CONTRIBUTING.md:85-107](), [tox.ini:24-26](), [tox.ini:39-40](), [tox.ini:45-46]()

---

## Architecture Contracts

LangExtract uses `import-linter` to enforce strict boundaries between architectural layers. For details, see [Package Layout and Import Contracts](#1.1).

---

## Pull Request Process

### Guidelines for Contributors

- **PR Size**: PRs are labeled based on line count: `size/XS` (<50) to `size/XL` (>1000) [CONTRIBUTING.md:127-132]().
- **Linked Issues**: PRs must reference an issue (e.g., "Fixes #123") that has community support [CONTRIBUTING.md:133]().
- **Infrastructure Protection**: Changes to build configuration, CI/CD, and core docs are restricted to maintainers [CONTRIBUTING.md:134]().
- **Single Commit**: Prefer squashed commits representing a single cohesive change [CONTRIBUTING.md:135]().

### Security for Fork PRs

PRs from forks undergo additional scrutiny, especially if they trigger live API tests. A maintainer must apply the `ready-to-merge` label after code review to trigger the full CI suite in a secure environment [CONTRIBUTING.md:117-146](). For details, see [Pull Request Process](#7.4).

---

## Code Quality Standards

### Linting Configuration

The project uses Pylint with specific relaxations for test code to accommodate common patterns like mocks and large golden strings:

- **Source Linting**: Uses `.pylintrc` with Google-style constraints [CONTRIBUTING.md:91]().
- **Test Linting**: Uses `tests/.pylintrc` which disables checks like `missing-function-docstring`, `protected-access`, and `line-too-long` for test data [tests/.pylintrc:23-37]().

### Pre-commit Hooks

The repository includes a `.pre-commit-config.yaml` to automate checks for:
- Import sorting (`isort`) [ .pre-commit-config.yaml:20-25]()
- Formatting (`pyink`) [ .pre-commit-config.yaml:27-32]()
- File hygiene (trailing whitespace, merge conflicts) [ .pre-commit-config.yaml:34-47]()

For details, see [Code Quality Standards](#7.3).

---

## Release and Publishing

- **Versioning**: Managed in `pyproject.toml` (not provided, but inferred from usage).
- **Citation**: Metadata for academic use is maintained in `CITATION.cff` (not provided, but inferred from usage).
- **DOI**: Every release is indexed via Zenodo with a persistent DOI.

For details, see [Release and Publishing](#7.5).

---

