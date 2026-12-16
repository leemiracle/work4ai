<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/GhidraMCP · page 5 Build, Packaging and Testing · fetched 2026-11-16 -->

# Build, Packaging and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of the build, packaging, and testing infrastructure for GhidraMCP. The project employs a dual build system comprising a Java Gradle extension for Ghidra and a modern Python package (`uv`/`pyproject.toml`) for the MCP server, backed by a comprehensive GitHub Actions CI pipeline and pytest test suite.

For deep technical details, see the child pages:
- [Build System and CI](#5.1)
- [Testing](#5.2)

Sources: [.github/workflows/build.yml:1-60](), [pyproject.toml:1-44]()

## Build System and CI

GhidraMCP requires building two distinct components: the Java extension located under `extension/` and the Python package configured via `pyproject.toml`. The Java build uses Gradle to compile the extension and generate a release ZIP via `gradle buildExtension` [.github/workflows/build.yml:40-41](), while Python packaging is managed using `uv` and Hatchling [.github/workflows/build.yml:43-44](), [pyproject.toml:1-3]().

The continuous integration workflow is defined in `.github/workflows/build.yml` [.github/workflows/build.yml:1-60](). It provisions JDK 21 [.github/workflows/build.yml:19-23](), Gradle 8.14 [.github/workflows/build.yml:25-28](), and `uv` [.github/workflows/build.yml:30-31](), downloads a specified Ghidra release [.github/workflows/build.yml:33-37](), builds both artifacts, executes the pytest suite with the headless extension [.github/workflows/build.yml:46-47](), and assembles a unified release artifact directory [.github/workflows/build.yml:49-60]().

For detailed instructions on Gradle tasks, environment variables like `GHIDRA_INSTALL_DIR`, Python lockfiles, and CI steps, see [Build System and CI](#5.1).

Sources: [.github/workflows/build.yml:1-60](), [pyproject.toml:1-44]()

Diagram: Build and CI Pipeline Architecture
```mermaid
flowchart TD
    subgraph "CI Pipeline [.github/workflows/build.yml]"
        A["Checkout Code"] --> B["Setup JDK 21 & Gradle 8.14"]
        B --> C["Download & Extract Ghidra"]
        C --> D["Build Java Extension<br/>extension/gradle buildExtension"]
        C --> E["Build Python Package<br/>uv build"]
        D & E --> F["Run Pytest Suite<br/>uv run --extra headless pytest"]
        F --> G["Assemble Release Directory<br/>GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Artifacts"
        D --> Z1["extension/dist/*.zip"]
        E --> Z2["dist/*.whl"]
    end
```

Sources: [.github/workflows/build.yml:1-60]()

## Testing

The testing framework for GhidraMCP is built on top of `pytest` (configured in `pyproject.toml`) [pyproject.toml:34-44]() and includes unit tests for the backend, server, and CLI components, alongside headless end-to-end integration tests using `pyghidra` [pyproject.toml:24-25,42-44](). The test suite uses custom markers (such as `ghidra` for tests requiring `GHIDRA_INSTALL_DIR`) [pyproject.toml:44-44]() and leverages sample binary fixtures (ELF/EXE/C binaries) to validate analysis features and tool invocations.

For details on conftest fixtures, running headless integration tests, and sample binary generation scripts, see [Testing](#5.2).

Sources: [.github/workflows/build.yml:46-47](), [pyproject.toml:32-44]()

Diagram: Test Suite Structure
```mermaid
flowchart LR
    subgraph "Test Suite [pyproject.toml]"
        TP["pytest (testpaths = tests)"] --> U["Unit Tests<br/>(Backend / Server / CLI)"]
        TP --> H["Headless Integration Tests<br/>(pyghidra & headless extra)"]
        H --> FX["Binary Fixtures<br/>(ELF / EXE / C Samples)"]
    end
```

Sources: [.github/workflows/build.yml:46-47](), [pyproject.toml:32-44]()

---

