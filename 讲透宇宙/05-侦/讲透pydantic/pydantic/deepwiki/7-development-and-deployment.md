<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic · page 7 Development and Deployment · fetched 2026-11-25 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/dependencies-check.yml](.github/workflows/dependencies-check.yml)
- [.github/workflows/docs-update.yml](.github/workflows/docs-update.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/third-party.yml](.github/workflows/third-party.yml)
- [.github/workflows/update-pydantic-people.yml](.github/workflows/update-pydantic-people.yml)
- [.github/workflows/upload-previews.yml](.github/workflows/upload-previews.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [build-docs.sh](build-docs.sh)
- [pyproject.toml](pyproject.toml)
- [release/README.md](release/README.md)
- [tests/conftest.py](tests/conftest.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides an overview of Pydantic's development infrastructure and deployment processes. It covers the project's configuration management, version control, release automation, and the integration of the Python-Rust monorepo. For detailed information about specific subsystems, see:

- Testing infrastructure and test organization: [Testing Framework](#7.1)
- Continuous integration and automated workflows: [CI/CD Pipeline](#7.2)
- Documentation generation and publishing: [Documentation System](#7.3)
- Dependency management and versioning: [Versioning and Dependencies](#7.4)
- Release scripts and PyPI publishing: [Release Process](#7.5)

## Overview

Pydantic uses a modern Python development toolchain centered around `uv` for dependency management and workspace orchestration. The project maintains both Pydantic (pure Python) and `pydantic-core` (Rust) in a single repository workspace [uv.lock:12-15](), with automated release processes and comprehensive testing across multiple Python versions (3.10–3.15) and platforms [.github/workflows/ci.yml:26]().

### Development Lifecycle

```mermaid
flowchart TB
    DEV["Developer<br/>Local Changes"]
    
    subgraph "Local Development"
        EDIT["Edit Code"]
        PRECOMMIT["pre-commit hooks<br/>ruff, pyright"]
        UNITTEST["Run Tests<br/>pytest"]
    end
    
    subgraph "Version Control"
        BRANCH["Feature Branch"]
        PR["Pull Request"]
        MAIN["main branch"]
    end
    
    subgraph "CI/CD"
        LINT["Lint Job"]
        TEST["Test Matrix (3.10-3.15)"]
        CORE_BUILD["pydantic-core Build"]
        DOCS["Docs Build"]
    end
    
    subgraph "Release Process"
        PREPARE["prepare.py"]
        PUSH["push.py"]
        TAG["Git Tag"]
        PUBLISH["Publish to PyPI"]
    end
    
    DEV --> EDIT
    EDIT --> PRECOMMIT
    PRECOMMIT --> UNITTEST
    UNITTEST --> BRANCH
    BRANCH --> PR
    
    PR --> LINT
    PR --> TEST
    PR --> CORE_BUILD
    PR --> DOCS
    
    LINT --> MAIN
    TEST --> MAIN
    CORE_BUILD --> MAIN
    DOCS --> MAIN
    
    MAIN --> PREPARE
    PREPARE --> PUSH
    PUSH --> TAG
    TAG --> PUBLISH
```

**Development Lifecycle Diagram**

Sources: [pyproject.toml:1-140](), [.github/workflows/ci.yml:1-111](), [uv.lock:1-15]()

## Project Configuration

### pyproject.toml Structure

The `pyproject.toml` file is the central configuration hub, defining build requirements via `hatchling` [pyproject.toml:1-3]() and tool configurations for the entire workspace.

| Section | Purpose | Key Contents |
|---------|---------|--------------|
| `[build-system]` | Build backend | `hatchling` with `hatch-fancy-pypi-readme` |
| `[project]` | Metadata | Name, authors, and strict `pydantic-core` versioning |
| `[dependency-groups]` | Dev tools | `dev`, `docs`, `linting`, `testing-extra`, `typechecking` |
| `[tool.uv]` | Workspace | Defines `pydantic-core` as a workspace member |
| `[tool.pytest]` | Testing | Markers like `skip_json_schema_validation` |

Sources: [pyproject.toml:1-216]()

### Dependency Groups and Workspace

The project uses `uv` workspaces to manage the relationship between the Python frontend and Rust backend.

```mermaid
graph TB
    subgraph "Workspace: pydantic"
        ROOT["pyproject.toml"]
        PY_SRC["pydantic/"]
        TESTS["tests/"]
    end
    
    subgraph "Workspace Member: pydantic-core"
        CORE_DIR["pydantic-core/"]
        RUST_SRC["src/"]
        MATURIN["Cargo.toml"]
    end
    
    subgraph "Dependency Groups"
        LINT["linting: ruff, pyright"]
        TEST["dev: pytest, coverage"]
        DOCS["docs: mkdocs, material"]
    end
    
    ROOT -- "workspace member" --> CORE_DIR
    LINT -- "checks" --> PY_SRC
    TEST -- "validates" --> PY_SRC
    TEST -- "validates" --> CORE_DIR
```

**Workspace Organization Diagram**

Sources: [pyproject.toml:204-216](), [uv.lock:1-16](), [Makefile:2]()

## Version Management

### Version Information System

Pydantic enforces strict compatibility between the Python package and the compiled Rust `pydantic-core` binary through version alignment and runtime checks. For details on how dependency versions and core compatibility requirements are maintained, see [Versioning and Dependencies](#7.4).

Sources: [pyproject.toml:46-52](), [uv.lock:1-16]()

## Release Process

The release process is semi-automated, moving from local preparation to GitHub-hosted CI builds and PyPI publishing. For comprehensive documentation on the release scripts (`prepare.py`, `push.py`), changelog generation (`HISTORY.md`), and the monorepo merge strategy, see [Release Process](#7.5).

Sources: [.github/workflows/ci.yml:70-74]()

## Tool Configuration

### Makefile
The `Makefile` provides a unified interface for local development tasks [Makefile:1-148]():
- `make install`: Sets up the `uv` environment and pre-commit hooks [Makefile:13-17]().
- `make lint`: Runs both Python (`ruff`) and Rust (`cargo fmt`) linters [Makefile:42-43]().
- `make test`: Executes the `pytest` suite with parallel thread support [Makefile:73-75]().
- `make test-mypy`: Specifically runs integration tests for the Mypy plugin [Makefile:53-55]().

### Linting and Type Checking
- **Ruff**: Configured via pre-commit and `Makefile` targets for automated formatting and linting [Makefile:27-36](), [.github/workflows/ci.yml:20-48]().
- **Pyright**: Used for static type analysis in pre-commit and CI checks [.pre-commit-config.yaml:49-54]().
- **CodSpeed**: Integrated via GitHub Actions for performance regression testing [.github/workflows/codspeed.yml:1-63]().

Sources: [Makefile:1-148](), [.pre-commit-config.yaml:1-54](), [.github/workflows/codspeed.yml:1-63]()

---

