<!-- source: DeepWiki mcp.deepwiki.com · repo coderamp-labs/gitingest · page 5 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [release-please-config.json](release-please-config.json)

</details>



This page covers the development workflow, testing infrastructure, and deployment strategies for the gitingest system. It documents the project configuration, code quality tools, CI/CD pipelines, and deployment options available to developers and maintainers.

For information about the core processing pipeline, see [Core Processing Pipeline](#3). For web application deployment specifics, see [Web Application Architecture](#4).

## Development Environment Setup

The gitingest project follows standard Python packaging conventions with modern tooling for code quality and testing. The development environment is configured through `pyproject.toml` and includes comprehensive dependency management for both runtime and development needs.

### Development Workflow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone"]
    CLONE --> VENV["python -m venv .venv"]
    VENV --> ACTIVATE["source .venv/bin/activate"]
    ACTIVATE --> INSTALL["pip install -e .[dev]"]
    INSTALL --> PRECOMMIT["pre-commit install"]
    PRECOMMIT --> CODE["Write Code"]
    CODE --> COMMIT["git commit"]
    COMMIT --> HOOKS["pre-commit hooks"]
    HOOKS --> PASS{"Hooks Pass?"}
    PASS -->|No| FIX["Fix Issues"]
    FIX --> COMMIT
    PASS -->|Yes| PUSH["git push"]
    PUSH --> CI["GitHub Actions CI"]
    CI --> MATRIX["Matrix Testing"]
    MATRIX --> DEPLOY["Deployment"]
```

**Development Environment Configuration**

Sources: [pyproject.toml:38-45](), [pyproject.toml:118-125]()

## Project Configuration

The project uses `pyproject.toml` as the single source of truth for configuration, dependencies, and build settings. This includes runtime dependencies, development tooling, and package metadata.

### Dependencies and Build System

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Runtime Dependencies | Core application requirements | [pyproject.toml:7-19]() |
| Development Dependencies | Testing and code quality tools | [pyproject.toml:38-45]() |
| Build System | Package building and distribution | [pyproject.toml:54-60]() |
| Entry Points | CLI command registration | [pyproject.toml:47-48]() |

**Key Runtime Dependencies:**
- `click>=8.0.0` - CLI framework
- `fastapi[standard]>=0.109.1` - Web framework
- `httpx` - HTTP client
- `pathspec>=0.12.1` - Pattern matching
- `pydantic` - Data validation
- `tiktoken>=0.7.0` - Token counting

**Development Dependencies:**
- `pytest` - Testing framework
- `pytest-asyncio` - Async testing support
- `pytest-mock` - Mocking utilities
- `pre-commit` - Git hooks

Sources: [pyproject.toml:1-60](), [requirements.txt:1-11]()

## Code Quality and Testing

The project implements comprehensive code quality enforcement through multiple tools configured in `pyproject.toml`. These tools run both locally via pre-commit hooks and in CI/CD pipelines.

### Code Quality Tools Configuration

```mermaid
graph LR
    COMMIT["git commit"] --> PRECOMMIT["pre-commit"]
    PRECOMMIT --> RUFF["ruff check"]
    PRECOMMIT --> PYLINT["pylint"]
    PRECOMMIT --> ISORT["isort"]
    PRECOMMIT --> BLACK["black"]
    PRECOMMIT --> PYTEST["pytest"]
    
    RUFF --> RUFFCONFIG["[tool.ruff]"]
    PYLINT --> PYLINTCONFIG["[tool.pylint]"]
    ISORT --> ISORTCONFIG["[tool.isort]"]
    PYTEST --> PYTESTCONFIG["[tool.pytest.ini_options]"]
    
    RUFFCONFIG --> PASS{"All Pass?"}
    PYLINTCONFIG --> PASS
    ISORTCONFIG --> PASS
    PYTESTCONFIG --> PASS
    
    PASS -->|No| FAIL["Commit Blocked"]
    PASS -->|Yes| SUCCESS["Commit Allowed"]
```

**Linting Configuration:**
- **Ruff**: Line length 119, comprehensive rule set with specific ignores
- **Pylint**: Max line length 119, disabled rules for common patterns
- **isort**: Black-compatible profile with type ordering

**Testing Configuration:**
- **pytest**: Source path `src/`, test path `tests/`
- **Async support**: Auto mode with function-level scope
- **Coverage**: Integrated with pytest execution

Sources: [pyproject.toml:62-125]()

### Test Infrastructure

The testing framework uses `pytest` with async support and mock utilities. Tests are organized in the `tests/` directory with automatic discovery.

**Test Configuration:**
```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests/"]
asyncio_mode = "auto"
```

Sources: [pyproject.toml:118-125]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions with two main workflows: continuous integration testing and security scanning.

### Continuous Integration Workflow

```mermaid
graph TB
    TRIGGER["Push/PR to main"] --> MATRIX["Matrix Strategy"]
    MATRIX --> OS1["ubuntu-latest"]
    MATRIX --> OS2["macos-latest"]
    MATRIX --> OS3["windows-latest"]
    
    OS1 --> PY1["Python 3.8-3.13"]
    OS2 --> PY2["Python 3.8-3.13"]
    OS3 --> PY3["Python 3.8-3.13"]
    
    PY1 --> CHECKOUT1["actions/checkout@v4"]
    PY2 --> CHECKOUT2["actions/checkout@v4"]
    PY3 --> CHECKOUT3["actions/checkout@v4"]
    
    CHECKOUT1 --> SETUP1["actions/setup-python@v5"]
    CHECKOUT2 --> SETUP2["actions/setup-python@v5"]
    CHECKOUT3 --> SETUP3["actions/setup-python@v5"]
    
    SETUP1 --> CACHE1["actions/cache@v4"]
    SETUP2 --> CACHE2["actions/cache@v4"]
    SETUP3 --> CACHE3["actions/cache@v4"]
    
    CACHE1 --> INSTALL1["pip install .[dev]"]
    CACHE2 --> INSTALL2["pip install .[dev]"]
    CACHE3 --> INSTALL3["pip install .[dev]"]
    
    INSTALL1 --> TEST1["pytest"]
    INSTALL2 --> TEST2["pytest"]
    INSTALL3 --> TEST3["pytest"]
    
    TEST1 --> PRECOMMIT["pre-commit/action@v3.0.1"]
    TEST2 --> SUCCESS2["Success"]
    TEST3 --> SUCCESS3["Success"]
    
    PRECOMMIT --> SUCCESS1["Success"]
```

**CI Matrix Configuration:**
- **Operating Systems**: Ubuntu, macOS, Windows
- **Python Versions**: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Caching**: pip cache based on `pyproject.toml` hash
- **Pre-commit**: Runs only on Python 3.13 + Ubuntu

Sources: [.github/workflows/ci.yml:1-51]()

### Security Scanning

The project implements OSSF Scorecard for security assessment with automated SARIF uploads.

**Security Workflow:**
- **Trigger**: Weekly schedule, push to main, branch protection changes
- **Scorecard**: `ossf/scorecard-action@05b42c624433fc40578a4040d5cf5e36ddca8cde`
- **Upload**: GitHub CodeQL SARIF integration
- **Permissions**: Minimal required permissions with write access for security events

Sources: [.github/workflows/scorecard.yml:1-40]()

## Deployment Strategies

The gitingest system supports multiple deployment strategies to accommodate different use cases and environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DEV["Developer Machine"]
        LOCALTEST["Local Testing"]
        VSCODE["VS Code Debug"]
    end
    
    subgraph "CI/CD"
        GITHUB["GitHub Actions"]
        MATRIX["Matrix Testing"]
        SECURITY["Security Scan"]
        BUILD["Build Artifacts"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI Package"]
        DOCKER["Docker Hub"]
        EXTENSIONS["Browser Extensions"]
        SELFHOST["Self-hosted"]
    end
    
    subgraph "Deployment Targets"
        CLI["Command Line"]
        WEB["Web Service"]
        BROWSER["Browser Extension"]
        PACKAGE["Python Package"]
    end
    
    DEV --> GITHUB
    LOCALTEST --> GITHUB
    VSCODE --> GITHUB
    
    GITHUB --> MATRIX
    MATRIX --> SECURITY
    SECURITY --> BUILD
    
    BUILD --> PYPI
    BUILD --> DOCKER
    BUILD --> EXTENSIONS
    BUILD --> SELFHOST
    
    PYPI --> CLI
    PYPI --> PACKAGE
    DOCKER --> WEB
    EXTENSIONS --> BROWSER
    SELFHOST --> WEB
```

**Package Distribution:**
- **PyPI**: `pip install gitingest` for CLI and Python API
- **Docker**: Containerized web service deployment
- **Browser Extensions**: Chrome Web Store, Firefox Add-ons, Edge Add-ons
- **Self-hosted**: Direct deployment from source

**Entry Points:**
- CLI: `gitingest` command via `gitingest.__main__:main`
- Web: FastAPI server with uvicorn
- Extensions: URL rewriting to web service
- Python API: `from gitingest import ingest`

Sources: [pyproject.toml:47-48](), [pyproject.toml:50-52]()

### Dependency Management

The project uses Dependabot for automated dependency updates with grouped development dependencies.

**Dependabot Configuration:**
```yaml
package-ecosystem: "pip"
schedule: { interval: "weekly" }
groups:
  dev-py:
    dependency-type: "development"
    update-types: ["minor", "patch"]
```

**GitHub Actions Updates:**
- Weekly scanning for action version updates
- Security-focused dependency monitoring
- Automated PR creation for updates

Sources: [.github/dependabot.yml:1-18]()

### Build and Release Process

The build system uses setuptools with automatic package discovery and inclusion of static assets.

**Build Configuration:**
```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[tool.setuptools]
packages = {find = {where = ["src"]}}
include-package-data = true
```

**Release Artifacts:**
- Python wheel distribution
- Source distribution (sdist)
- Docker images
- Browser extension packages

Sources: [pyproject.toml:54-60]()

---

