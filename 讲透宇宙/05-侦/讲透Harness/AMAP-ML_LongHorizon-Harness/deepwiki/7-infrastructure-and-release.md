<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · page 7 Infrastructure and Release · fetched 2026-11-13 -->

# Infrastructure and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)

</details>



This section covers the lifecycle management of the **LongHorizon-Harness** codebase, including its packaging configuration, automated CI/CD pipelines, and local development environment setup. The project utilizes modern Python standards (PEP 639, PEP 621) and GitHub Actions to ensure reproducible builds and secure releases to PyPI.

## Infrastructure Overview

The project infrastructure is designed to support both rapid local iteration and stable versioned releases. It bridges the gap between the "Natural Language Space" (where task instructions and role prompts reside) and the "Code Entity Space" (where agents and environments are orchestrated) by providing a consistent toolchain for building, testing, and deploying the harness.

### Codebase Infrastructure Components

The following diagram illustrates how the infrastructure components interact with the source code and external registries.

**Infrastructure Component Interaction**
```mermaid
graph TD
    subgraph "Local Development"
        A[".gitignore"] --> B["Local Workspace"]
        C["pyproject.toml"] --> B
        D["*.mcp.json"] --> B
    end

    subgraph "CI/CD Pipeline (GitHub Actions)"
        E[".github/workflows/release.yml"]
        F["build job"]
        G["pypi job"]
        H["github-release job"]
        
        E --> F
        F -- "Artifacts (dist/)" --> G
        G -- "OIDC Trusted Publishing" --> I["PyPI (lh-harness)"]
        G --> H
        H -- "Release Notes" --> J["GitHub Releases"]
    end

    B -- "git push tag v*" --> E
```
**Sources:** [.github/workflows/release.yml:1-93](), [.gitignore:1-37]()

---

## [Release Pipeline](#7.1)

The release process is fully automated via GitHub Actions, triggered by version tags (e.g., `v1.2.3`). The pipeline ensures that the package version defined in `pyproject.toml` strictly matches the git tag before proceeding with publication.

### Key Pipeline Features
*   **Automated Validation**: Uses `tomllib` to extract the project version and compare it against the `GITHUB_REF_NAME` to prevent version mismatch [ .github/workflows/release.yml:37-46 ]().
*   **Strict Metadata Checks**: Employs `twine >= 7` to validate PEP 639 license metadata and ensure descriptions render correctly on PyPI [ .github/workflows/release.yml:28-35 ]().
*   **Trusted Publishing**: Utilizes OpenID Connect (OIDC) for PyPI publication, eliminating the need for long-lived API tokens [ .github/workflows/release.yml:62-73 ]().
*   **Release Synchronization**: A concurrency group `release-${{ github.ref }}` prevents duplicate or overlapping release runs [ .github/workflows/release.yml:12-14 ]().

For detailed documentation on the build jobs, security permissions, and versioning logic, see **[Release Pipeline](#7.1)**.

**Sources:** [.github/workflows/release.yml:1-93]()

---

## [Development Environment and Tooling](#7.2)

The development environment is optimized for AI-assisted coding and robust local testing. It includes specific configurations for ignoring transient run data and managing secrets.

### Tooling Highlights
*   **Packaging**: Managed via `pyproject.toml` (PEP 621), specifying dependencies and entry points for the `lh-harness` CLI.
*   **Artifact Management**: The `.gitignore` is configured to exclude local run outputs (`runs/`, `logs/`, `results/`) and temporary directories while preserving the core harness logic [ .gitignore:20-24 ]().
*   **Secret Protection**: Strict patterns for `.env` files and local shell scripts ensure API keys and credentials are not committed to version control [ .gitignore:26-30 ]().
*   **AI-Assisted Development**: Support for Model Context Protocol (MCP) via `*.mcp.json` files, allowing agents like Claude Code to interface with the harness's specialized tools [ .gitignore:31-31 ]().

For instructions on setting up the environment, configuring Python 3.12, and using the MCP integration, see **[Development Environment and Tooling](#7.2)**.

**Sources:** [.gitignore:1-37]()

---

### Infrastructure Mapping

This table maps infrastructure requirements to the specific files and entities responsible for their implementation.

| Requirement | Code Entity / File | Implementation Detail |
| :--- | :--- | :--- |
| **Version Control** | `pyproject.toml` | `[project] version` metadata |
| **Dependency Management** | `pyproject.toml` | `dependencies` and `optional-dependencies` |
| **CI/CD Orchestration** | `.github/workflows/release.yml` | Three-job workflow: `build`, `pypi`, `github-release` |
| **Output Isolation** | `.gitignore` | Ignores `runs/`, `logs/`, and `results/` |
| **OIDC Auth** | `.github/workflows/release.yml` | `permissions: id-token: write` |
| **Local AI Config** | `*.mcp.json` | Local MCP server configurations for AI tools |

**Sources:** [.github/workflows/release.yml:62-63](), [.gitignore:20-31]()

---

