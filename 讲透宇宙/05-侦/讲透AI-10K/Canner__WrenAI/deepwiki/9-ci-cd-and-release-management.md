<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 9 CI/CD and Release Management · fetched 2026-11-19 -->

# CI/CD and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/wren-ci.yml](.github/workflows/wren-ci.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [core/wren/CHANGELOG.md](core/wren/CHANGELOG.md)
- [core/wren/README.md](core/wren/README.md)
- [core/wren/pyproject.toml](core/wren/pyproject.toml)
- [core/wren/src/wren/memory/embeddings.py](core/wren/src/wren/memory/embeddings.py)
- [core/wren/tests/unit/test_index_backend.py](core/wren/tests/unit/test_index_backend.py)
- [core/wren/uv.lock](core/wren/uv.lock)
- [examples/serve-agent/README.md](examples/serve-agent/README.md)
- [release-please-config.json](release-please-config.json)

</details>



This page documents the automation infrastructure used to build, test, and distribute the WrenAI ecosystem. The project utilizes a monorepo structure with independent versioning for various components across Rust, Python, and TypeScript/WASM.

## Overview of Release Orchestration

WrenAI uses **release-please** to automate versioning and changelog generation based on Conventional Commits. The release process is governed by two primary workflows:

1.  **Stable Releases**: Triggered automatically when a release PR from `release-please` is merged into `main` [` .github/workflows/release-please.yml:4-6`]().
2.  **RC (Release Candidate) Releases**: Manually triggered via `workflow_dispatch` to test features before a stable release [` .github/workflows/rc-release.yml:4-5`]().

### Release Version Tracking
Versions are tracked in two configuration files at the repository root:
*   `release-please-config.json`: Defines the packages, their paths, and component names [`release-please-config.json:6-121`](). It maps components like `wren` to their directory `core/wren` [`release-please-config.json:20-21`]().
*   `.release-please-manifest.json`: Stores the current version for every managed package [` .github/workflows/release-please.yml:42-42`]().

### Release Flow Diagram
The following diagram illustrates how code changes flow from commits to published artifacts.

**WrenAI Release Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Commits"
        [ "feat: add snowflake support" ] --> [ "Pull Request" ]
        [ "fix: resolve join ambiguity" ] --> [ "Pull Request" ]
        [ "Pull Request" ] --> [ "Merge to main" ]
    end

    subgraph "Release_Orchestration_Logic"
        [ "Merge to main" ] --> [ "release-please-action" ]
        [ "release-please-action" ] --> [ "Release PR Created/Updated" ]
        [ "Release PR Created/Updated" ] -- "Merge PR" --> [ "release-please.yml" ]
        
        [ "workflow_dispatch" ] --> [ "rc-release.yml" ]
    end

    subgraph "Artifact_Publishing_Jobs"
        [ "release-please.yml" ] -- "calls" --> [ "publish-wren.yml" ]
        [ "release-please.yml" ] -- "calls" --> [ "publish-wren-core-py.yml" ]
        [ "rc-release.yml" ] -- "calls" --> [ "publish-wren-core-wasm-rc.yml" ]
    end

    [ "publish-wren.yml" ] --> [ "PyPI: wrenai" ]
    [ "publish-wren-core-wasm-rc.yml" ] --> [ "npm: @rc tag" ]
```
Sources: [` .github/workflows/release-please.yml:1-37`](), [` .github/workflows/rc-release.yml:1-20`](), [`release-please-config.json:1-127`]()

---

## Component Publishing

The monorepo contains several distinct packages, each with its own publishing logic and target registry.

### Python Packages (PyPI)
The following packages are published to PyPI using GitHub's Trusted Publishing (OIDC):
*   `wren-core-py`: Rust-based Python bindings [` .github/workflows/release-please.yml:44-54`]().
*   `wren`: The main `wrenai` CLI and SDK [` .github/workflows/release-please.yml:68-78`]().
*   `wren-langchain` & `wren-pydantic`: Agent framework toolkits [` .github/workflows/release-please.yml:93-114`]().

The `wren-core-py` release includes a synchronization step: `sync-wren-core-py-lock.yml` automatically opens a PR to bump the `uv.lock` and `pyproject.toml` floor in the downstream `core/wren` package [` .github/workflows/sync-wren-core-py-lock.yml:1-5`]().

### Rust Crates (crates.io)
The core Rust logic is published to crates.io. Because these crates have internal dependencies, they are published "bottom-up":
1.  `wren-manifest-macro` [` .github/workflows/publish-wren-crates.yml:59-62`]()
2.  `wren-core-base` [` .github/workflows/publish-wren-crates.yml:64-67`]()
3.  `wren-semantic-core` [` .github/workflows/publish-wren-crates.yml:69-72`]()

### WebAssembly (npm)
The `wren-core-wasm` package is published to npm. It utilizes two different authentication methods:
*   **Stable**: Uses OIDC-based Trusted Publishing [` .github/workflows/publish-wren-core-wasm.yml:29-32`]().
*   **RC**: Uses a classic `NPM_TOKEN` secret because npm limits a package to a single Trusted Publisher [` .github/workflows/publish-wren-core-wasm-rc.yml:4-7`]().

The build uses `wasm-pack` with the `--target web` flag [` .github/workflows/publish-wren-core-wasm.yml:84-84`]().

---

## Build System and Tooling

WrenAI employs a multi-language build system managed primarily through GitHub Actions and standard package managers.

| Package | Language | Build Tool | Dependency Manager |
| :--- | :--- | :--- | :--- |
| `wren-core` | Rust | `cargo` | `Cargo` |
| `wren-core-py` | Rust/Python | `maturin` | `uv` / `Cargo` |
| `wren-core-wasm`| Rust/TS | `wasm-pack` | `npm` |
| `wren` (CLI) | Python | `hatchling` | `uv` |

The `wren` package uses `uv` for dependency management and `just` as a task runner for local development commands. The CI pipeline `wren-ci.yml` executes linting and unit tests for the Python SDK, including specific connector tests for PostgreSQL and MySQL [` .github/workflows/wren-ci.yml:80-93`]().

For details, see [Build System and Tooling](#9.1).

Sources: [` .github/workflows/wren-ci.yml:1-132`](), [`release-please-config.json:6-121`](), [` .github/workflows/publish-wren-core-wasm.yml:38-59`]()

---

## Documentation and Sync

Documentation is maintained within the `docs/` directory and synchronized to external platforms.
*   **Sync Logic**: A specialized workflow handles the propagation of documentation updates to the production site.
*   **Integration**: Quickstart guides are provided for over 50 AI client integrations.

For details, see [Documentation and Sync](#9.2).

---

## Versioning and RC Workflow

The `rc-release.yml` workflow allows developers to trigger a release candidate for any specific component [` .github/workflows/rc-release.yml:5-15`](). It determines the next version by inspecting the pending `release-please` branch to find the projected version number [` .github/workflows/rc-release.yml:58-66`]().

For Python packages, the version is converted to PEP 440 format (e.g., `0.25.0-rc.1` becomes `0.25.0rc1`) [` .github/workflows/rc-release.yml:112-113`]().

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        [ "release-please-config.json" ]
        [ ".release-please-manifest.json" ]
        [ "Cargo.toml" ]
        [ "uv.lock" ]
        [ "pyproject.toml" ]
    end

    subgraph "Automation_Workflows"
        [ "release-please.yml" ]
        [ "rc-release.yml" ]
        [ "sync-wren-core-py-lock.yml" ]
    end

    [ "release-please.yml" ] -- "reads config" --> [ "release-please-config.json" ]
    [ "release-please.yml" ] -- "updates version" --> [ ".release-please-manifest.json" ]
    [ "rc-release.yml" ] -- "calculates next version" --> [ "release-please-config.json" ]
    [ "sync-wren-core-py-lock.yml" ] -- "uv add rewrites" --> [ "pyproject.toml" ]
    [ "sync-wren-core-py-lock.yml" ] -- "updates" --> [ "uv.lock" ]
```
Sources: [` .github/workflows/release-please.yml:38-43`](), [` .github/workflows/rc-release.yml:72-85`](), [` .github/workflows/sync-wren-core-py-lock.yml:65-81`](), [`release-please-config.json:1-127`]()

---

