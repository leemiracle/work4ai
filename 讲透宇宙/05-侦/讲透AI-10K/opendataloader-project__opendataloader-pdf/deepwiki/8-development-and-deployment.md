<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 8 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [java/opendataloader-pdf-cli/pom.xml](java/opendataloader-pdf-cli/pom.xml)
- [java/opendataloader-pdf-core/pom.xml](java/opendataloader-pdf-core/pom.xml)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java)
- [python/opendataloader-pdf/.gitignore](python/opendataloader-pdf/.gitignore)
- [python/opendataloader-pdf/hatch_build.py](python/opendataloader-pdf/hatch_build.py)
- [scripts/build-all.sh](scripts/build-all.sh)
- [scripts/build-python.sh](scripts/build-python.sh)
- [scripts/test-python.sh](scripts/test-python.sh)
- [scripts/verify-python-sdist.sh](scripts/verify-python-sdist.sh)

</details>



This document covers the development workflow, build coordination, benchmarking, and deployment strategies for the `opendataloader-pdf` monorepo. It explains how the multi-language codebase is built, tested, and released across different package registries.

## Development Workflow Overview

The `opendataloader-pdf` project uses a monorepo structure with coordinated builds across Java, Python, and Node.js ecosystems. The development workflow centers around a single-source-of-truth for configuration and automated multi-language releases.

### Development Synchronization Flow
```mermaid
graph TD
    subgraph "Java Core Space"
    J_SRC["Java Source (Config.java)"] --> J_CLI["CLIOptions.java"]
    J_CLI --> OPT_JSON["options.json (Generated)"]
    end

    subgraph "Automation Scripts"
    OPT_JSON --> SYNC_SCR["generate-options.mjs"]
    SYNC_SCR --> PY_GEN["cli_options_generated.py"]
    SYNC_SCR --> TS_GEN["options.ts"]
    end

    subgraph "Local Verification"
    PY_GEN --> PY_TEST["scripts/test-python.sh"]
    TS_GEN --> NODE_TEST["scripts/build-node.sh"]
    J_CLI --> J_TEST["scripts/build-java.sh"]
    end

    PY_TEST & NODE_TEST & J_TEST --> BENCH["scripts/bench.sh"]
```

The workflow ensures that all language packages maintain synchronization while respecting each ecosystem's conventions. A critical requirement is running the synchronization pipeline after any Java CLI option changes to prevent breaking the wrappers.

Sources: [scripts/build-all.sh:1-82](), [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/cli/CLIOptionsContentSafetyTest.java:30-37]()

## Monorepo Structure and Version Management

The project maintains a unified version across all language packages through coordinated scripts.

| Component | Location | Build Tool | Role |
|-----------|----------|------------|------|
| Java Core | `java/opendataloader-pdf-core/` | Maven | Core processing logic and `Config` entity [[java/opendataloader-pdf-core/pom.xml:31-35]()] |
| Java CLI | `java/opendataloader-pdf-cli/` | Maven (Shade) | Standalone executable for wrappers [[java/opendataloader-pdf-cli/pom.xml:66-72]()] |
| Python Wrapper | `python/opendataloader-pdf/` | `uv` / `hatch` | Pythonic interface to Java CLI [[python/opendataloader-pdf/hatch_build.py:10-15]()] |
| Node.js Wrapper | `node/opendataloader-pdf/` | `pnpm` / `tsup` | TypeScript interface to Java CLI |

The version is managed during the release workflow, where a Git tag (e.g., `v1.11.0`) initializes the `VERSION` environment variable used by `build-all.sh` to update `pom.xml`, `pyproject.toml`, and `package.json` [.github/workflows/release.yml:25-31](), [scripts/build-all.sh:43-69]().

For details, see [Build System and Scripts](#8.1).

Sources: [scripts/build-all.sh:13-72](), [.github/workflows/release.yml:12-31](), [java/opendataloader-pdf-core/pom.xml:24-32]()

## CI/CD Pipeline

The release process is automated via GitHub Actions, triggered by pushing a version tag.

### CI/CD Release Pipeline
```mermaid
graph TD
    TAG["Git Tag (v*)"] --> SETUP["Setup Environment"]
    
    subgraph "Environment Matrix"
    SETUP --> J21["Java 21 (Temurin)"]
    SETUP --> P312["Python 3.12 (uv)"]
    SETUP --> N20["Node 20 (pnpm)"]
    end

    J21 & P312 & N20 --> BUILD_ALL["scripts/build-all.sh"]
    
    subgraph "Deployment Registries"
    BUILD_ALL --> MAVEN["Maven Central (Java)"]
    BUILD_ALL --> PYPI["PyPI (Python)"]
    BUILD_ALL --> NPM["npm Registry (Node)"]
    BUILD_ALL --> GITHUB["GitHub Release (CLI ZIP)"]
    end

    GITHUB --> DOCS["Sync Reference Docs to opendataloader.org"]
```

The pipeline performs a full build and test of all packages before deployment [.github/workflows/release.yml:67-68](). It also packages the Java CLI as a standalone ZIP containing the shaded JAR, README, and license files for GitHub Releases [.github/workflows/release.yml:99-111]().

For details, see [CI/CD Pipeline](#8.2).

Sources: [.github/workflows/release.yml:33-124](), [scripts/build-python.sh:26-34]()

## Benchmarking and Quality Gates

To ensure document extraction quality does not regress, the project employs a benchmarking suite.

*   **Verification Scripts**: The `verify-python-sdist.sh` script ensures that the Python source distribution correctly includes the Java JAR and legal files, which are normally gitignored [scripts/verify-python-sdist.sh:34-39]().
*   **Quality Gates**: CI workflows run benchmarking tools to compare results against defined thresholds. If metrics like TEDS (Table extraction) or NID (Layout) drop, the build fails.
*   **Hatch Build Hooks**: The Python build process uses `CustomBuildHook` to dynamically pull the latest `opendataloader-pdf-cli.jar` from the Java target directory into the Python package [python/opendataloader-pdf/hatch_build.py:39-57]().

For details, see [Benchmarking and Quality Gates](#8.3).

Sources: [scripts/verify-python-sdist.sh:1-68](), [python/opendataloader-pdf/hatch_build.py:10-70]()

## Deployment Strategy and Registries

The project targets three primary registries to provide native experiences for different developers:

1.  **Maven Central**: The `opendataloader-pdf-core` and `opendataloader-pdf-cli` artifacts are deployed using the `release` profile [.github/workflows/release.yml:73-76]().
2.  **PyPI**: The Python wrapper is published using `uv build` and the standard PyPI publish action [.github/workflows/release.yml:83-87](), [scripts/build-python.sh:27]().
3.  **npm**: The Node.js/TypeScript wrapper is published via `pnpm publish` [.github/workflows/release.yml:89-94]().

### Build Prerequisites
The `build-all.sh` script enforces that the local environment has `java`, `mvn`, `uv`, `node`, and `pnpm` installed before attempting a full build [scripts/build-all.sh:22-26]().

Sources: [.github/workflows/release.yml:73-95](), [scripts/build-all.sh:20-28](), [scripts/build-python.sh:13-14]()

---

