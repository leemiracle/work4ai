<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/FastUI · page 6 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [src/python-fastui/fastui/types.py](src/python-fastui/fastui/types.py)

</details>



This page covers instructions for developers who want to contribute to FastUI, linking to child pages. For information on using FastUI in your own applications, see [Overview](#1).

## Project Structure Overview

FastUI is organized into several interconnected packages:

**Diagram: FastUI Repository Structure**
```mermaid
graph TD
    subgraph "FastUI Repository"
        PythonFastUI["src/python-fastui/fastui<br>(Python Package)"]
        NpmFastUI["src/npm-fastui<br>(TypeScript Core)"]
        NpmFastUIBootstrap["src/npm-fastui-bootstrap<br>(Bootstrap Implementation)"]
        NpmFastUIPrebuilt["src/npm-fastui-prebuilt<br>(Prebuilt Frontend Files)"]
        Demo["demo/<br>(Example App)"]
        Tests["Tests<br>(src/python-fastui/tests & demo/tests.py)"]
        Docs["Documentation<br>(MkDocs)"]
    end
    
    PythonFastUI --> NpmFastUI
    NpmFastUI --> NpmFastUIBootstrap
    NpmFastUIBootstrap --> NpmFastUIPrebuilt
    PythonFastUI --> NpmFastUIPrebuilt
    PythonFastUI --> Demo
    Tests --> PythonFastUI
    Tests --> Demo
    Docs --> PythonFastUI
    Docs --> NpmFastUI
```

Sources: [Makefile:1-67](), [pyproject.toml:1-40]()

## Setup & Installation

For details, see Setup & Installation (#6.1). Instructions for setting up the development environment involve Makefile targets, requirements files, and npm workspaces [Makefile:4-9]().

Sources: [Makefile:4-9](), [Makefile:12-15]()

## Code Quality & Standards

For details, see Code Quality & Standards (#6.2). This covers lint/format/typecheck tooling including `ruff`, `pre-commit`, `eslint`, `prettier`, and `tsconfig` configuration [Makefile:28-41](), [.pre-commit-config.yaml:1-49]().

**Diagram: Pre-commit Hook Flow**
```mermaid
flowchart LR
    subgraph "Pre-commit Hooks"
        direction TB
        PythonHooks["Python Hooks"]
        JsHooks["JavaScript Hooks"]
        OtherHooks["Other Hooks"]
    end
    
    subgraph "Python Checks"
        PythonFormat["python-format"]
        PythonTypecheck["python-typecheck"]
        PythonGenerateTs["python-generate-ts"]
    end
    
    subgraph "JavaScript Checks"
        JsPrettier["js-prettier"]
        JsLint["js-lint"]
        JsTypecheck["js-typecheck"]
    end
    
    subgraph "Other Checks"
        NoCommitToBranch["no-commit-to-branch"]
        CheckYaml["check-yaml"]
        CheckToml["check-toml"]
        EofFixer["end-of-file-fixer"]
        TrailingWhitespace["trailing-whitespace"]
    end
    
    PythonHooks --> PythonFormat
    PythonHooks --> PythonTypecheck
    PythonHooks --> PythonGenerateTs
    
    JsHooks --> JsPrettier
    JsHooks --> JsLint
    JsHooks --> JsTypecheck
    
    OtherHooks --> NoCommitToBranch
    OtherHooks --> CheckYaml
    OtherHooks --> CheckToml
    OtherHooks --> EofFixer
    OtherHooks --> TrailingWhitespace
```

Sources: [.pre-commit-config.yaml:1-49]()

## Testing

For details, see Testing (#6.3). The test suite includes Python tests, demo tests, and JSON-schema parity checks using `pytest` [Makefile:42-45]().

Sources: [Makefile:42-48]()

## CI/CD & Release

For details, see CI/CD & Release (#6.4). The continuous integration and delivery pipeline uses GitHub Actions for automation, dependabot for dependency updates, version bumping, and publishing packages to PyPI and npm.

Sources: [Makefile:1-67]()

## Documentation

For details, see Documentation (#6.5). The guide explains writing and building documentation with `mkdocs`, `typedoc`, and helper scripts like `build-docs.sh` [Makefile:58-64]().

Sources: [Makefile:58-64]()

---

