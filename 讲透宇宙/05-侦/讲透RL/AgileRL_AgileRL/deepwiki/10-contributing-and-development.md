<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 10 Contributing and Development · fetched 2026-11-13 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-status.yml](.github/workflows/ci-status.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [scripts/check-extras.py](scripts/check-extras.py)

</details>



This document covers the development workflow, quality gates, and release process for AgileRL. It provides a high-level overview for developers interested in contributing to the codebase.

## Development Workflow Overview

The AgileRL development workflow emphasizes code quality, automated testing, and a streamlined release process. Contributions are guided by pre-commit hooks, continuous integration (CI), and a structured release mechanism.

### Development Workflow Diagram

```mermaid
graph TD
    A[Start Development] --> B{Code Changes};
    B --> C[Run `just typecheck`];
    C --> D[Run `just test`];
    D --> E[Install Pre-commit Hooks];
    E --> F[Commit Changes];
    F --> G{Pre-commit Hooks Pass?};
    G -- No --> F;
    G -- Yes --> H[Push to GitHub];
    H --> I[CI Pipeline Triggered];
    I --> J{CI Checks Pass?};
    J -- No --> B;
    J -- Yes --> K[Code Review];
    K --> L{Approved?};
    L -- No --> B;
    L -- Yes --> M[Merge to `main`];
    M --> N[Release Process];
```
Sources: [CONTRIBUTING.md:33-48]()

## Quality Gates

AgileRL enforces strict quality gates at various stages of the development cycle to maintain code integrity and reliability. These include local pre-commit checks and comprehensive CI workflows.

### Pre-commit Hooks

Pre-commit hooks are configured to run automatically before each commit, ensuring that code adheres to formatting, linting, and other quality standards. This prevents common issues from reaching the main codebase.

For details, see [Tooling, Pre-commit and CI](#10.1).

#### Pre-commit Configuration

```mermaid
graph TD
    subgraph "Pre-commit Hooks (.pre-commit-config.yaml)"
        A[check-symlinks] --> B[destroyed-symlinks];
        B --> C[trailing-whitespace];
        C --> D[end-of-file-fixer];
        D --> E[check-yaml];
        E --> F[check-toml];
        F --> G[check-ast];
        G --> H[check-added-large-files];
        H --> I[check-merge-conflict];
        I --> J[check-executables-have-shebangs];
        J --> K[check-shebang-scripts-are-executable];
        K --> L[detect-private-key];
        L --> M[debug-statements];
        M --> N[mixed-line-ending];
        N --> O[codespell];
        O --> P[ruff-check];
        P --> Q[ruff-format];
        Q --> R[yamlfmt];
        R --> S[uv-lock];
        S --> T[arena-symlink];
        T --> U[check-extras];
        U --> V[ty];
        V --> W[codeql-python];
    end
```
Sources: [.pre-commit-config.yaml:1-89]()

### Continuous Integration (CI)

The CI pipeline, powered by GitHub Actions, runs a suite of checks on every pull request and push to `main`. This includes linting, formatting, type checking, and extensive testing across different operating systems.

For details, see [Tooling, Pre-commit and CI](#10.1).

#### CI Workflow Overview

```mermaid
graph TD
    A[Pull Request / Push to main] --> B(GitHub Actions);
    B --> C{Linux Tests};
    B --> D{macOS Tests};
    B --> E{Windows Tests};
    B --> F{Type Checks};
    B --> G{CodeQL Analysis};

    C --> C1[Run `reusable-linux.yml`];
    D --> D1[Run `reusable-macos.yml`];
    E --> E1[Run `reusable-windows.yml`];
    F --> F1[Run `reusable-type-checks.yml`];
    G --> G1[Run `codeql.yml`];

    C1 & D1 & E1 & F1 & G1 --> H[All Checks Pass?];
    H -- No --> I[Fail PR / Notify];
    H -- Yes --> J[Allow Merge];
```
Sources: [.github/workflows/ci.yml:1-39](), [.github/workflows/codeql.yml:1-45]()

## Testing Infrastructure

AgileRL utilizes `pytest` for its testing framework, with a structured `tests/` directory, `conftest.py` fixtures, and helper functions to facilitate robust and reproducible tests. Special attention is given to LLM-related testing with `tiny_llm` assets.

For details, see [Testing Infrastructure](#10.2).

## Release Process

The release process involves building, checking, and publishing the `agilerl` and `agilerl-arena` packages to PyPI. This is managed through `justfile` commands and `uv` for dependency resolution and packaging.

For details, see [Release, Packaging and Docs Build](#10.3).

### Dual-Package Publishing Workflow

AgileRL maintains a dual-package structure (`agilerl` and `agilerl-arena`), which requires a specific publishing order due to inter-package dependencies. The `justfile` orchestrates this process.

```mermaid
graph TD
    A[Start Release] --> B[clean-dist];
    B --> C[check-extras];
    C --> D[build];
    D --> E[check-dist];
    E --> F[publish-arena];
    F --> G[publish-core];
    G --> H[End Release];

    subgraph "justfile Commands"
        B["`just clean-dist`"]
        C["`just check-extras`"]
        D["`just build`"]
        E["`just check-dist`"]
        F["`just publish-arena`"]
        G["`just publish-core`"]
    end

    subgraph "Package Dependencies"
        F -- "agilerl depends on agilerl-arena" --> G;
    end
```
Sources: [justfile:17-47]()

The `check-extras.py` script plays a crucial role in validating the `agilerl-arena` requirement and ensuring that the `all` extra correctly unions all other extras, preventing dependency drift [scripts/check-extras.py:1-284](). This script ensures that the `agilerl-arena` dependency is either an exact pin during build or a compatible range in committed code [scripts/check-extras.py:173-193]().

### Documentation Build

The project documentation is built using Sphinx and hosted on ReadTheDocs. The `justfile` includes a command to build and serve the documentation locally for development and review.

For details, see [Release, Packaging and Docs Build](#10.3).
Sources: [justfile:52-55]()

---

