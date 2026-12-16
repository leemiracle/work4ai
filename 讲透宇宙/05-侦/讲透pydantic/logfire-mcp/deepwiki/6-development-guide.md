<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire-mcp · page 6 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This guide is for developers who want to contribute to or modify the logfire-mcp codebase. It covers the development environment setup, testing infrastructure, code quality tooling, and documentation workflows.

For information about installing and using logfire-mcp as an end user, see [Getting Started](#2). For details about the internal architecture, see [Architecture](#4).

## Overview

The logfire-mcp project uses modern Python tooling to maintain code quality and developer productivity. The development workflow is built around four key components:

1. **Environment Management**: Using `uv` for fast, reproducible dependency resolution
2. **Testing**: Using `pytest` with VCR cassettes for deterministic HTTP replay
3. **Code Quality**: Using `ruff` for linting/formatting and `pyright` for type checking
4. **Documentation**: Using Jinja templates for dynamic README generation

```mermaid
graph TB
    subgraph "Development Entry Points"
        MAKE[Makefile<br/>Task Automation]
        PRECOMMIT[.pre-commit-config.yaml<br/>Git Hooks]
    end
    
    subgraph "Core Tools"
        UV[uv<br/>Package Manager]
        PYTEST[pytest<br/>Test Runner]
        RUFF[ruff<br/>Linter/Formatter]
        PYRIGHT[pyright<br/>Type Checker]
        JINJA[Jinja2<br/>Template Engine]
    end
    
    subgraph "Configuration Files"
        PYPROJECT[pyproject.toml<br/>Project Metadata]
        UVLOCK[uv.lock<br/>Locked Dependencies]
    end
    
    subgraph "Source Artifacts"
        SRC[logfire_mcp/*.py]
        TESTS[tests/*.py]
        TEMPLATE[README.md.jinja]
    end
    
    MAKE -->|orchestrates| UV
    MAKE -->|runs| PYTEST
    MAKE -->|runs| RUFF
    MAKE -->|runs| PYRIGHT
    
    PRECOMMIT -->|triggers| RUFF
    PRECOMMIT -->|triggers| PYRIGHT
    
    UV -->|reads| PYPROJECT
    UV -->|generates| UVLOCK
    PYTEST -->|tests| SRC
    PYTEST -->|executes| TESTS
    RUFF -->|formats/lints| SRC
    RUFF -->|formats/lints| TESTS
    PYRIGHT -->|type-checks| SRC
    JINJA -->|renders| TEMPLATE
    
    style PYPROJECT fill:#f9f9f9
    style MAKE fill:#f9f9f9
```

**Diagram: Development Toolchain Architecture**

Sources: [Makefile:1-50](), [pyproject.toml:1-81]()

## Development Workflow

The typical development cycle follows this pattern:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant UV as uv
    participant PreCommit as pre-commit
    participant Tests as pytest
    participant CI as GitHub Actions
    
    Dev->>UV: make install
    UV->>UV: uv sync --frozen
    UV->>PreCommit: pre-commit install
    
    Dev->>Dev: Make code changes
    Dev->>Dev: git commit
    
    PreCommit->>PreCommit: Run ruff format
    PreCommit->>PreCommit: Run ruff check
    PreCommit->>PreCommit: Run pyright
    
    alt Hooks Pass
        PreCommit-->>Dev: Commit allowed
        Dev->>CI: git push
        CI->>CI: Run lint job
        CI->>Tests: Run test job (3.11-3.13)
        CI->>CI: Build artifacts
    else Hooks Fail
        PreCommit-->>Dev: Commit blocked
        Dev->>Dev: Fix issues
    end
```

**Diagram: Development Commit Flow**

Sources: [Makefile:12-14](), [Makefile:36-36]()

## Key Development Commands

The `Makefile` provides convenient targets for all development tasks. These commands use `uv run` to execute tools within the project's virtual environment without manual activation:

| Command | Purpose | Makefile Target |
|---------|---------|-----------------|
| `make install` | Install dependencies and pre-commit hooks | [Makefile:12-14]() |
| `make format` | Auto-format code with ruff | [Makefile:17-19]() |
| `make lint` | Check code style without modifications | [Makefile:22-24]() |
| `make typecheck` | Run pyright type checker | [Makefile:27-29]() |
| `make test` | Run pytest test suite | [Makefile:32-33]() |
| `make all` | Run format, lint, typecheck, and test | [Makefile:36-36]() |

The `make all` target represents the complete validation pipeline that mirrors CI checks.

Sources: [Makefile:1-50]()

## Tool Configuration

All development tools are configured through `pyproject.toml`:

```mermaid
graph LR
    subgraph "pyproject.toml Configuration"
        BUILD["[build-system]<br/>hatchling<br/>uv-dynamic-versioning"]
        PROJECT["[project]<br/>name, version<br/>dependencies"]
        DEPS["[dependency-groups]<br/>dev dependencies"]
        RUFF_CONF["[tool.ruff]<br/>line-length: 120<br/>select/ignore rules"]
        SNAPSHOT["[tool.inline-snapshot]<br/>format-command"]
    end
    
    BUILD --> HATCH[hatchling]
    BUILD --> UVDYN[uv-dynamic-versioning]
    PROJECT --> RUNTIME[Runtime deps:<br/>logfire>=3.7.1<br/>mcp[cli]>=1.10.0<br/>python-dotenv>=1.1.1]
    DEPS --> DEV[Dev deps:<br/>ruff, pyright<br/>pytest-recording<br/>inline-snapshot]
    RUFF_CONF --> RUFF_TOOL[ruff tool]
    SNAPSHOT --> INLINE[inline-snapshot]
    
    style BUILD fill:#f9f9f9
    style RUFF_CONF fill:#f9f9f9
```

**Diagram: pyproject.toml Configuration Sections**

Key configuration highlights:

- **Line length**: 120 characters ([pyproject.toml:54-54]())
- **Quote style**: Single quotes for inline, double for multiline ([pyproject.toml:67-67]())
- **Python requirement**: `>=3.11` ([pyproject.toml:22-22]())
- **Ruff rules**: Extended select includes Q, RUF100, C90, UP, I, TID251 ([pyproject.toml:57-65]())

Sources: [pyproject.toml:1-81]()

## Dependency Management with uv

The project uses `uv` for dependency management, which provides:

1. **Fast resolution**: Rust-based resolver for quick dependency calculations
2. **Reproducible builds**: `uv.lock` pins exact versions across all platforms
3. **Workspaces**: Support for development dependencies separate from runtime

The dependency resolution flow:

```mermaid
graph TB
    PYPROJECT[pyproject.toml<br/>declares dependencies]
    RESOLVE[uv resolve<br/>dependency resolution]
    LOCK[uv.lock<br/>locked versions]
    SYNC[uv sync<br/>install packages]
    VENV[.venv/<br/>virtual environment]
    
    PYPROJECT -->|input| RESOLVE
    RESOLVE -->|generates| LOCK
    LOCK -->|input| SYNC
    SYNC -->|creates| VENV
    
    PYPROJECT -.->|changes trigger| RESOLVE
    
    style LOCK fill:#f9f9f9
    style VENV fill:#f9f9f9
```

**Diagram: uv Dependency Management Flow**

The `--frozen` flag in `make install` ensures that `uv.lock` is not modified, using only pre-resolved dependencies for reproducibility.

Sources: [Makefile:13-13](), [pyproject.toml:33-33](), [pyproject.toml:44-51]()

## Pre-commit Hooks

The pre-commit framework runs automated checks before each commit. Configuration is stored in `.pre-commit-config.yaml` (referenced but not shown in source files). The hooks enforce:

- **Code formatting**: Ensures consistent style via `ruff format`
- **Linting**: Catches common issues via `ruff check`  
- **Type checking**: Validates type annotations via `pyright`

These checks prevent commits that would fail CI, providing fast feedback during development.

Sources: [Makefile:8-9](), [Makefile:14-14]()

## Next Steps

For detailed information on specific development topics, see:

- **[Development Environment Setup](#6.1)**: Complete instructions for setting up uv, pre-commit, and dependencies
- **[Running Tests](#6.2)**: Understanding the test infrastructure, fixtures, and VCR cassettes
- **[Code Quality and Linting](#6.3)**: Deep dive into ruff and pyright configuration and usage
- **[Documentation Generation](#6.4)**: How the README.md is dynamically generated from templates

For information about the CI/CD pipeline and release process, see [CI/CD and Publishing](#8).

Sources: [Makefile:1-50](), [pyproject.toml:1-81]()

---

