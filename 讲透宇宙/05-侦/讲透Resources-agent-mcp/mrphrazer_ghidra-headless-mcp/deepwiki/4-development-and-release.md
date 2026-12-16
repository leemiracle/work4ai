<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/ghidra-headless-mcp · page 4 Development and Release · fetched 2026-11-16 -->

# Development and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)

</details>



This section provides an overview of the development lifecycle for `ghidra-headless-mcp`, including the project's configuration, quality assurance tooling, and the formalized release pipeline. The project utilizes a modern Python stack centered around `setuptools` and `ruff` to maintain a high-performance MCP server that bridges Python and the Ghidra JVM.

### Development Lifecycle Overview

The development workflow is designed to handle the unique challenge of testing a system that interacts with a heavy Java-based dependency (`Ghidra`). To facilitate rapid iteration, the workflow distinguishes between "fake" backend development (which requires no Ghidra installation) and "live" integration testing.

The following diagram illustrates the relationship between development activities and the code entities that manage them:

**Development and Tooling Mapping**
```mermaid
graph TD
    subgraph "Project Configuration"
        A["pyproject.toml"] -- "defines" --> B["setuptools Build"]
        A -- "configures" --> C["Ruff Linter/Formatter"]
        A -- "categorizes" --> D["Pytest Markers"]
    end

    subgraph "Quality Gates"
        E["ruff check"] -- "validates" --> F["ghidra_headless_mcp/"]
        G["pytest -m 'not live'"] -- "exercises" --> H["fake_ghidra.py"]
        I["pytest -m 'live'"] -- "exercises" --> J["backend.py"]
    end

    subgraph "Release Assets"
        K["_version.py"] -- "exports" --> L["__version__"]
        M["CHANGELOG.md"] -- "tracks" --> N["Semantic Versions"]
    end

    B --> L
    D --> G
    D --> I
```
Sources: [pyproject.toml:1-81](), [ghidra_headless_mcp/_version.py:1-1](), [RELEASING.md:12-13]()

### Project Configuration and Tooling

The project uses `pyproject.toml` as the single source of truth for build requirements, dependencies, and tool configurations. Key aspects include:

*   **Build System**: Uses `setuptools` with dynamic versioning pulled from `ghidra_headless_mcp._version.__version__` [pyproject.toml:35-39]().
*   **Dependencies**: The primary runtime dependency is `pyghidra>=3.0.2` [pyproject.toml:21-23]().
*   **Linting**: `ruff` is configured with a strict selection of rules (including `flake8-bugbear`, `isort`, and `Pylint`) [pyproject.toml:57-58](). Specific overrides are applied to large dispatcher modules like `fake_ghidra.py` and `fuzzer.py` to allow for the complex conditional logic required by Ghidra's API [pyproject.toml:71-76]().
*   **Test Organization**: `pytest` markers (`live`, `slow`, `socket`) allow developers to run targeted subsets of the suite depending on whether a Ghidra installation is available [pyproject.toml:46-50]().

For details, see [Project Configuration and Tooling](#4.1).

### Release Process

The release process is a strictly gated workflow ensuring that every versioned tag meets quality standards across both simulated and live environments.

**Release Pipeline Flow**
```mermaid
graph LR
    subgraph "Manual Preparation"
        V["Update _version.py"] --> C["Update CHANGELOG.md"]
        C --> G["Local Gates"]
    end

    subgraph "Local Gates (RELEASING.md)"
        G --> R["ruff check/format"]
        R --> TF["pytest (fake)"]
        TF --> TL["pytest (live)"]
    end

    subgraph "GitHub Actions CI"
        TL --> Tag["git tag vX.Y.Z"]
        Tag --> GH["lint-format"]
        GH --> PB["package-build"]
        PB --> FT["fake-backend-tests"]
        FT --> LT["live-ghidra-tests"]
    end
```
Sources: [RELEASING.md:9-35](), [CHANGELOG.md:10-17]()

The release workflow involves:
1.  **Versioning**: Updating `ghidra_headless_mcp/_version.py` [RELEASING.md:12]().
2.  **Verification**: Running the full test suite, including the `live` gate which requires `GHIDRA_INSTALL_DIR` to be set [RELEASING.md:20]().
3.  **Artifact Creation**: Building a clean wheel from a `git archive` to ensure no local uncommitted files are included in the distribution [RELEASING.md:22-23, 41]().
4.  **CI Validation**: GitHub Actions mirror the local gates, running `lint-format`, `package-build`, and both backend test suites before a release is considered stable [RELEASING.md:31-35]().

For details, see [Release Process](#4.2).

---

