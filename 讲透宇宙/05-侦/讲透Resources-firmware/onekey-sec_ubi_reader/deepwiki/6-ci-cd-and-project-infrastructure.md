<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 6 CI/CD and Project Infrastructure · fetched 2026-11-16 -->

# CI/CD and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)

</details>



This section covers the automated workflows, build configuration, and packaging standards that maintain the `ubi_reader` codebase. The project uses **Poetry** for dependency management and **GitHub Actions** for continuous integration and delivery.

### Infrastructure Overview

The infrastructure ensures that `ubi_reader` remains compatible with modern Python environments (>= 3.10) and provides a seamless installation experience via PyPI.

#### System-to-Code Map: Infrastructure Entities

The following diagram maps high-level infrastructure concepts to the specific files and configurations in the repository.

| Infrastructure Concept | Code Entity / File Path |
| :--- | :--- |
| **Package Metadata** | `[pyproject.toml:1-8]()` |
| **CLI Entry Points** | `[pyproject.toml:37-43]()` |
| **Build Backend** | `poetry.core.masonry.api` `[pyproject.toml:17-17]()` |
| **Automation Triggers** | `.github/workflows/` |
| **Type Compliance** | `ubireader/py.typed` |

#### Infrastructure Interaction Flow

This diagram illustrates how the build system and CI workflows interact to move code from the repository to the end-user.

```mermaid
graph TD
    subgraph "Local Development"
        A["pyproject.toml"] --> B["Poetry Lock"]
        B --> C["Local Environment"]
    end

    subgraph "GitHub Actions CI/CD"
        D["check-mergeable.yml"] -- "Validates" --> E["Pull Request"]
        F["release.yml"] -- "Triggered by" --> G["GitHub Release Tag"]
        G --> H["Poetry Build/Publish"]
    end

    subgraph "Distribution"
        H --> I["PyPI"]
        I --> J["pip install ubi-reader"]
    end

    A -- "Defines Dependencies" --> H
    A -- "Defines Scripts" --> J
```
**Sources:** `[.github/workflows/check-mergeable.yml:1-34]()`, `[.github/workflows/release.yml:1-28]()`, `[pyproject.toml:1-44]()`.

---

### Build System and Packaging

The project utilizes `pyproject.toml` as the single source of truth for build requirements and metadata. It specifies **Poetry** as the build backend `[pyproject.toml:15-17]()`.

Key components of the build system include:
*   **Dependency Management**: Strict versioning for core libraries like `lzallright` and `cryptography` `[pyproject.toml:10-14]()`.
*   **Console Scripts**: Mapping of CLI commands (e.g., `ubireader_extract_files`) to their respective entry point functions in the `ubireader.scripts` package `[pyproject.toml:37-43]()`.
*   **Type Hinting**: Inclusion of a `py.typed` marker (PEP 561) to signal to type checkers that the package provides inline type hints.

For details, see [Build System and Packaging](#6.1).

**Sources:** `[pyproject.toml:1-44]()`.

---

### GitHub Actions Workflows

Automated workflows are defined in the `.github/workflows/` directory to enforce code quality and automate the release process.

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| **Check Branch Status** | `pull_request` | Ensures a linear git history and verifies that the PR is rebased on the target branch `[.github/workflows/check-mergeable.yml:1-34]()`. |
| **PyPI Release** | `release (created)` | Automatically builds the wheel and source distribution using Poetry and publishes them to PyPI using a secure token `[.github/workflows/release.yml:1-28]()`. |

The release workflow specifically targets **Ubuntu 24.04** and uses **Python 3.10** for the build environment `[.github/workflows/release.yml:9-16]()`.

For details, see [GitHub Actions Workflows](#6.2).

**Sources:** `[.github/workflows/check-mergeable.yml:1-34]()`, `[.github/workflows/release.yml:1-28]()`.

---

### Testing and Linting Configuration

The project infrastructure includes pre-configured settings for several quality assurance tools:
*   **Pytest**: Configured with `pytest-cov` to enforce a 90% code coverage threshold and ignore build artifacts `[pyproject.toml:19-28]()`.
*   **Vulture**: Paths defined for dead code detection in both the library and script directories `[pyproject.toml:30-32]()`.
*   **Pyright**: Configured to exclude build directories for static type analysis `[pyproject.toml:34-35]()`.

**Sources:** `[pyproject.toml:19-35]()`.

---

