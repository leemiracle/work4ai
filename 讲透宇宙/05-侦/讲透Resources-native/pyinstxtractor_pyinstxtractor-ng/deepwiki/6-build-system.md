<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



This document describes the automated build and release processes for PyInstxtractor-NG. It covers the creation of standalone executables for multiple platforms and the publication of the package to PyPI.

For information about development setup and building from source code, see [Development Guide](#7) and [Building from Source](#7.2).

## Build System Overview

PyInstxtractor-NG uses GitHub Actions to automate the build and release process. The build system consists of two main workflows:

1. A build workflow for creating standalone executables for Linux and Windows
2. A PyPI publishing workflow for packaging and distributing via the Python Package Index

These workflows support multiple distribution channels, providing flexibility for users who may prefer different installation methods.

```mermaid
flowchart TD
    A["Source Code"] --> B["GitHub Actions"]
    B --> C["Build Workflow"]
    B --> D["PyPI Publish Workflow"]
    
    C --> E["Linux Build"]
    C --> F["Windows Build"]
    
    E --> G["Linux Executable"]
    F --> H["Windows Executable"]
    
    G --> I["GitHub Release"]
    H --> I
    
    D --> J["PyPI Package"]
    
    I --> K["Direct Download"]
    J --> L["pip install pyinstxtractor-ng"]
```

Sources: [.github/workflows/build.yaml:1-61](), [.github/workflows/publish.yml:1-37]()

## Executable Build Workflow

The executable build process is implemented as a GitHub Actions workflow that is manually triggered. It creates standalone executables for both Linux and Windows platforms, packages them, and creates a GitHub release.

### Build Process Architecture

```mermaid
flowchart TD
    A["Manual Trigger\nworkflow_dispatch"] --> B["GitHub Actions"]
    
    B --> C["build-linux job"]
    B --> D["build-windows job"]
    
    C --> C1["Setup micromamba\nPython 3.8 environment"]
    C1 --> C2["Install dependencies"]
    C2 --> C3["PyInstaller\nSingle-file build"]
    
    D --> D1["Setup Python 3.8"]
    D1 --> D2["Install dependencies"]
    D2 --> D3["PyInstaller\nSingle-file build"]
    
    C3 --> E1["Linux Executable"]
    D3 --> E2["Windows Executable"]
    
    E1 --> F["Date-tagged Release\n(YYYY.MM.DD)"]
    E2 --> F
```

Sources: [.github/workflows/build.yaml:1-61]()

### Linux Build Process

The Linux build utilizes micromamba to create an isolated Python environment:

1. The workflow runs on Ubuntu latest
2. micromamba is installed and creates a Python 3.8 environment
3. Development dependencies are installed from requirements-dev.txt
4. PyInstaller creates a single-file executable named "pyinstxtractor-ng"
5. A release date is set in YYYY.MM.DD format
6. A GitHub release is created with this date as the tag

The key part of the Linux build process is:

```
./bin/micromamba run -r ~/micromamba -n py38 pyinstaller -F pyinstxtractor_ng.py --name pyinstxtractor-ng
```

Sources: [.github/workflows/build.yaml:5-35]()

### Windows Build Process

The Windows build follows a similar pattern but uses GitHub Actions' built-in Python support:

1. The workflow runs on Windows 2022
2. Python 3.8 is set up using actions/setup-python
3. Development dependencies are installed from requirements-dev.txt
4. PyInstaller creates a single-file executable named "pyinstxtractor-ng.exe"
5. The same release date is used as in the Linux build
6. The Windows executable is added to the same GitHub release

Sources: [.github/workflows/build.yaml:38-61]()

### Release Management

Both build jobs contribute to a single GitHub release with these characteristics:

- Tagged and named with the current date (YYYY.MM.DD format)
- Created initially as a draft release for review
- Contains both Linux and Windows executables
- Uses the `allowUpdates: true` flag to enable both jobs to update the same release

Sources: [.github/workflows/build.yaml:27-35](), [.github/workflows/build.yaml:53-61]()

## PyPI Publishing Workflow

The PyPI publishing workflow is separate from the executable build workflow and uses Poetry for package management.

```mermaid
flowchart TD
    A["Manual Trigger\nworkflow_dispatch"] --> B["pypi-publish job"]
    B --> C["Checkout code"]
    C --> D["Setup Python 3.12"]
    D --> E["Install Poetry 2.0.0"]
    E --> F["Install dependencies"]
    F --> G["Build package with Poetry"]
    G --> H["Publish to PyPI"]
```

Sources: [.github/workflows/publish.yml:1-37]()

The PyPI publication process includes:

1. Checking out the source code
2. Setting up Python 3.12 (note that this differs from the executable build which uses 3.8)
3. Installing Poetry 2.0.0
4. Installing project dependencies
5. Building the package with `poetry build`
6. Publishing to PyPI using the official PyPA GitHub Action

The workflow uses OpenID Connect (OIDC) token-based authentication for secure publication to PyPI.

Sources: [.github/workflows/publish.yml:1-37]()

## Build System Dependencies

The build system relies on several key components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.8 (executables)<br>3.12 (PyPI) | Runtime environment |
| PyInstaller | from requirements-dev.txt | Creates standalone executables |
| micromamba | latest | Environment manager for Linux build |
| Poetry | 2.0.0 | Package management for PyPI |
| GitHub Actions | N/A | CI/CD platform |

```mermaid
graph TD
    subgraph "Build Dependencies"
        A["requirements-dev.txt"] --> B["PyInstaller"]
        A --> C["Other dev dependencies"]
    end
    
    subgraph "PyPI Publishing"
        D["pyproject.toml"] --> E["Poetry"]
        E --> F["Package dependencies"]
    end
    
    B --> G["Standalone Executables"]
    F --> H["PyPI Package"]
```

Sources: [.github/workflows/build.yaml:21-22](), [.github/workflows/build.yaml:46](), [.github/workflows/publish.yml:25-34]()

## Release Process Workflow

The complete release process typically follows these steps:

1. Code changes are committed and pushed to the repository
2. Maintainers manually trigger the build workflow
3. GitHub Actions builds the Linux and Windows executables
4. A draft release is created with both executables
5. Maintainers review and publish the release when ready
6. The PyPI publishing workflow is triggered separately
7. The package is published to PyPI, making it available via pip

This separation allows for flexibility in release timing and coordination between binary releases and PyPI updates.

Sources: [.github/workflows/build.yaml:2](), [.github/workflows/publish.yml:2]()

---

