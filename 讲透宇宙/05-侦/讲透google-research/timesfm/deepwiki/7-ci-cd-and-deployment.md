<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/timesfm · page 7 CI/CD and Deployment · fetched 2026-11-24 -->

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/manual_publish.yml](.github/workflows/manual_publish.yml)
- [requirements.txt](requirements.txt)

</details>



This page documents the automated build, packaging, and deployment infrastructure for the TimesFM project. The project utilizes a modern Python toolchain centered around `uv` for dependency management and GitHub Actions for continuous integration and distribution.

## Overview

The TimesFM deployment infrastructure manages the transition from source code to a consumable library. It handles automated testing of framework-specific extras (PyTorch and Flax), pins reproducible dependency trees, and automates the release process to PyPI.

The pipeline consists of three primary stages:
1.  **Dependency Management**: Using `uv` to install high-level requirements and build dependencies.
2.  **Continuous Integration (CI)**: Automated builds triggered on every push and pull request to ensure the package can be built with all optional dependencies.
3.  **Package Distribution**: Manual workflows to build artifacts and upload them to the Python Package Index (PyPI).

### CI/CD System Architecture

The following diagram maps the CI/CD conceptual flow to the specific workflow files and tools used in the repository.

```mermaid
graph TD
    subgraph "Triggers"
        PushPR["Push / PR to master"]
        Manual["Manual Dispatch"]
    end

    subgraph "GitHub Actions Workflows"
        MainWF[".github/workflows/main.yml"]
        PublishWF[".github/workflows/manual_publish.yml"]
    end

    subgraph "Toolchain & Code Entities"
        UV["uv (Astral)"]
        BuildModule["python -m build"]
        Twine["twine"]
        PyProject["pyproject.toml"]
    end

    PushPR --> MainWF
    Manual --> PublishWF

    MainWF -->|"uv venv"| UV
    MainWF -->|"uv pip install build \".[torch,flax]\""| BuildModule
    
    PublishWF -->|"uv pip install build twine"| UV
    PublishWF --> BuildModule
    BuildModule -->|"dist/*"| Twine
    Twine -->|"PYPI_API_TOKEN"| PyPI["PyPI Registry"]

    style MainWF stroke-dasharray: 5 5
    style PublishWF stroke-dasharray: 5 5
```

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

## GitHub Actions Workflows

TimesFM utilizes two distinct GitHub Action workflows to manage the lifecycle of the codebase, standardizing on Python 3.11 and the `uv` tool for high-performance package installation and environment management.

For details on each workflow step, uv bootstrapping, and how torch/flax extras are installed, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/main.yml:1-28](), [.github/workflows/manual_publish.yml:1-29]()

## Package Distribution

TimesFM is distributed as a standard Python wheel and source distribution. The project uses the `build` module (via `python -m build`) alongside `pyproject.toml` configurations and locked dependencies in `requirements.txt`.

For details on packaging, extras definitions, `uv pip compile` pinning, twine uploads, and licensing files, see [Package Distribution](#7.2).

Sources: [.github/workflows/main.yml:24-28](), [.github/workflows/manual_publish.yml:21-29](), [requirements.txt:1-2]()

## Version Control and Artifacts

The repository maintains a strict separation between source code and generated artifacts.

### Build Artifact Mapping

The following diagram bridges the file system structure to the build artifacts generated during the CI/CD process.

```mermaid
graph LR
    subgraph "Source Space"
        SRC["src/timesfm/"]
        CFG["pyproject.toml"]
    end

    subgraph "Build Space (Local/CI)"
        VENV[".venv/"]
        DIST["dist/"]
        ReqTxt["requirements.txt"]
    end

    subgraph "Release Space"
        WHL["timesfm-*.whl"]
        TAR["timesfm-*.tar.gz"]
    end

    SRC -->|"python -m build"| DIST
    CFG -->|"python -m build"| DIST
    CFG -->|"uv pip compile"| ReqTxt
    DIST --> WHL
    DIST --> TAR
```

Sources: [.github/workflows/main.yml:27-28](), [.github/workflows/manual_publish.yml:23-24](), [requirements.txt:1-2]()

---

