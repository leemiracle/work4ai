<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/jumanji · page 5 Development and Deployment · fetched 2026-11-13 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs_deploy.yml](.github/workflows/docs_deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [jumanji/version.py](jumanji/version.py)
- [requirements/requirements-dev.txt](requirements/requirements-dev.txt)

</details>



This document provides information about the development process, package structure, and deployment mechanisms for the Jumanji codebase. It covers version management, development environment setup, and the CI/CD pipelines used for package and documentation deployment. For more detailed information on specific aspects, see:

- [Package Structure](#5.1)
- [Documentation System](#5.2)
- [Testing and Quality Assurance](#5.3)

## Version Management

Jumanji follows semantic versioning principles. The version is maintained in a dedicated file:

```python
__version__ = "1.1.0"
```

This version string is used throughout the codebase and in the deployment process to ensure consistency across documentation, package metadata, and releases.

Sources: [jumanji/version.py:15-15]()

## Development Environment Setup

### Development Dependencies

Jumanji uses a comprehensive set of development tools for testing, documentation generation, code quality assurance, and deployment. These dependencies are specified in the requirements-dev.txt file:

| Category | Tools |
|----------|-------|
| Testing | pytest, pytest-cov, pytest-mock, pytest-parallel, pytest-xdist |
| Documentation | mkdocs, mkdocs-material, mkdocstrings, mkdocs-mermaid2-plugin |
| Code Quality | mypy, pre-commit, coverage |
| Other | livereload, pymdown-extensions, testfixtures |

### Development Tools Architecture

**Jumanji Development Tooling Structure**

```mermaid
graph TD
    A["Development Environment"] --> B["Testing Tools"]
    A --> C["Documentation Tools"]
    A --> D["Code Quality Tools"]
    
    B --> B1["pytest"]
    B --> B2["pytest-cov"]
    B --> B3["pytest-parallel"]
    B --> B4["pytest-xdist"]
    
    C --> C1["mkdocs"]
    C --> C2["mkdocs-material"]
    C --> C3["mkdocstrings[python]"]
    C --> C4["mkdocs-mermaid2-plugin"]
    
    D --> D1["mypy"]
    D --> D2["pre-commit"]
    D --> D3["coverage"]
```

Sources: [requirements/requirements-dev.txt:1-22]()

## Continuous Integration and Deployment

Jumanji uses GitHub Actions for automated deployment of both the package to PyPI and the documentation to GitHub Pages.

### Package Deployment Workflow

When a new release is published on GitHub, the release workflow automatically builds and publishes the package to PyPI.

**PyPI Release Process**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant WF as "release.yml workflow"
    participant PYPI as "PyPI"
    
    DEV->>GH: "Create Release"
    GH->>WF: "Trigger workflow"
    Note over WF: "Runs on ubuntu-latest"
    WF->>WF: "actions/checkout@v4"
    WF->>WF: "actions/setup-python@v5"
    WF->>WF: "pip install --upgrade pip hatch twine"
    WF->>WF: "hatch build"
    WF->>PYPI: "twine upload dist/*"
    Note over PYPI: "Package published"
```

The key components of the release workflow include:
- Triggered by the publication of a GitHub release
- Uses `hatch` to build the package
- Uses `twine` to upload to PyPI
- Authentication via PyPI token stored in GitHub Secrets

Sources: [.github/workflows/release.yml:1-28]()

### Documentation Deployment Workflow

The documentation is automatically deployed to GitHub Pages whenever changes are pushed to the main branch.

**Documentation Deployment Process**

```mermaid
flowchart TD
    A["Push to main branch"] --> B["docs_deploy.yml workflow"]
    B --> C["python:3.12.6 container"]
    C --> D["Install dependencies"]
    D --> E["Checkout repository"]
    E --> F["Install package with dev dependencies"]
    F --> G["Configure Git trust directories"]
    G --> H["Build docs with mkdocs"]
    H --> I["Deploy to GitHub Pages"]
    
    D --> |"apt-get install rsync"| D1
    F --> |"pip install .[dev]"| F1
    H --> |"mkdocs build --verbose --site-dir docs_public"| H1
    I --> |"JamesIves/github-pages-deploy-action@v4"| I1
```

The documentation workflow:
1. Runs on push to the main branch
2. Uses a Python 3.12.6 container
3. Installs the package with development dependencies
4. Configures Git security settings
5. Builds documentation using MkDocs
6. Deploys to GitHub Pages using a dedicated action

Sources: [.github/workflows/docs_deploy.yml:1-36]()

## Development and Deployment Lifecycle

The following diagram illustrates the complete development and deployment lifecycle for Jumanji:

**Jumanji Development Lifecycle**

```mermaid
flowchart TD
    A["Local Development"] --> B["Feature Branch"]
    B --> C["Testing & Quality Checks"]
    C --> D["Pull Request"]
    D --> E["Code Review"]
    E --> F["Merge to main"]
    
    F --> G["Documentation Deployment"]
    F --> H["Version Update"]
    H --> I["GitHub Release"]
    I --> J["PyPI Deployment"]
    
    C --> |"pytest"| C1
    C --> |"mypy"| C2
    C --> |"pre-commit"| C3
    
    G --> |"docs_deploy.yml"| G1
    J --> |"release.yml"| J1
    
    H --> |"Update version.py"| H1
```

This diagram shows how code flows from development through testing, review, and eventual deployment to both PyPI (for the package) and GitHub Pages (for documentation).

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28](), [.github/workflows/docs_deploy.yml:1-36]()

## Project Structure and Organization

The Jumanji project follows a modular organization that separates core components, environments, training systems, and supporting utilities.

**Jumanji Repository Structure**

```mermaid
graph TD
    A["Jumanji Repository"] --> B["Source Code (jumanji/)"]
    A --> C["Documentation (docs/)"]
    A --> D["CI/CD (.github/)"]
    A --> E["Configuration Files"]
    
    B --> B1["Core Environment Framework"]
    B --> B2["Environment Categories"]
    B --> B3["Training System"]
    B --> B4["Wrappers"]
    B --> B5["version.py"]
    
    D --> D1["Workflows"]
    D1 --> D1a["release.yml"]
    D1 --> D1b["docs_deploy.yml"]
    
    E --> E1["requirements/"]
    E --> E2["pyproject.toml"]
    E --> E3["mkdocs.yml"]
```

The key directories and files include:
- `jumanji/`: Main package code
- `docs/`: Documentation source files
- `.github/workflows/`: CI/CD workflow definitions
- `requirements/`: Dependency specifications
- Configuration files: `pyproject.toml`, `mkdocs.yml`

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28](), [.github/workflows/docs_deploy.yml:1-36](), [requirements/requirements-dev.txt:1-22]()

## Package Distribution Process

The package distribution process starts with a version update and culminates in a PyPI release. This process ensures that users can easily install Jumanji using pip.

**Package Release and Distribution Process**

```mermaid
graph LR
    A["Update version.py"] --> B["Create GitHub Release"]
    B --> C["Trigger release.yml workflow"]
    C --> D["Build package with hatch"]
    D --> E["Upload to PyPI with twine"]
    E --> F["Available for pip install"]
    
    A --> |"__version__ = '1.1.0'"| A1
    D --> |"Creates dist/ directory"| D1
    E --> |"Uses PYPI_TOKEN"| E1
    F --> |"pip install jumanji"| F1
```

The package is built using `hatch` and uploaded to PyPI using `twine`. Authentication is handled through a PyPI token stored in GitHub Secrets.

Sources: [jumanji/version.py:15-15](), [.github/workflows/release.yml:1-28]()

## Summary

Jumanji's development and deployment infrastructure focuses on automation and quality assurance. The key components are:

1. Semantic versioning tracked in a dedicated file
2. Comprehensive development dependencies for testing, documentation, and code quality
3. Automated package deployment to PyPI via GitHub Actions
4. Automated documentation deployment to GitHub Pages
5. Structured development workflow with quality checks at multiple stages

This infrastructure ensures consistent releases, up-to-date documentation, and maintains code quality standards.

---

