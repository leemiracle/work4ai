<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · extra page CI/CD Pipeline · fetched 2026-11-13 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/🐛-bug-report.md](.github/ISSUE_TEMPLATE/🐛-bug-report.md)
- [.github/ISSUE_TEMPLATE/💡-feature-request.md](.github/ISSUE_TEMPLATE/💡-feature-request.md)
- [.github/scripts/update_version.py](.github/scripts/update_version.py)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/_docs_release.yml](.github/workflows/_docs_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/docs_test.yml](.github/workflows/docs_test.yml)
- [.github/workflows/e2e_type_check.yml](.github/workflows/e2e_type_check.yml)
- [.github/workflows/fast_check.yml](.github/workflows/fast_check.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/prek_autoupdate.yml](.github/workflows/prek_autoupdate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dev/README.md](dev/README.md)
- [dev/generate_cli_docs.py](dev/generate_cli_docs.py)
- [dev/run_cargo_test.sh](dev/run_cargo_test.sh)
- [dev/run_cargo_test_sdk_features.sh](dev/run_cargo_test_sdk_features.sh)
- [python/cocoindex/_version.py](python/cocoindex/_version.py)
- [python/cocoindex/_version_check.py](python/cocoindex/_version_check.py)
- [rust/sdk/cocoindex/src/connectors/iggy.rs](rust/sdk/cocoindex/src/connectors/iggy.rs)
- [rust/sdk/cocoindex/src/ops/code.rs](rust/sdk/cocoindex/src/ops/code.rs)
- [rust/sdk/cocoindex/src/resources/fs.rs](rust/sdk/cocoindex/src/resources/fs.rs)

</details>



This document describes CocoIndex's continuous integration and continuous deployment (CI/CD) infrastructure, including pre-commit quality gates, GitHub Actions workflows, multi-platform build matrix, release processes, version bumping, and Python 3.14 free-threaded support. For information about the Rust engine build system itself, see [PyO3 Integration and Build System](2.2.1).

## Overview

CocoIndex employs a multi-layered CI/CD strategy that enforces quality across local development (pre-commit hooks), pull request validation (CI workflows), and automated releases (deployment workflows). The system handles the complexity of building a hybrid Python-Rust package across multiple operating systems, CPU architectures, and Python versions, including support for Python 3.14 free-threaded mode (`3.14t`).

### System Workflow Diagram

The following diagram maps logical CI/CD stages to the specific GitHub Action workflow files and jobs defined in the codebase.

```mermaid
graph TB
    subgraph "Local Development"
        DevCommit["Developer commits code"]
        Prek["prek pre-commit hooks"]
        LocalBuild["Local maturin develop"]
    end
    
    subgraph "CI Triggers"
        PRTrigger["pull_request"]
        PushTrigger["push to main/v1"]
        TagTrigger["push tags (v*)"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "CI Workflows"
        CIWorkflow["CI.yml"]
        TestWorkflow["_test.yml"]
        FastCheck["fast_check.yml"]
        Links["links.yml"]
        E2ETypeCheck["e2e_type_check.yml"]
    end
    
    subgraph "Release Workflows"
        ReleaseWorkflow["release.yml"]
        Generate3P["generate-3p-notices"]
        BuildJob["build (multi-platform)"]
        TestABI3["test-abi3"]
        TestFreeThreaded["test-free-threaded"]
        SDist["sdist"]
    end
    
    subgraph "Artifacts & Deploy"
        Wheels["Platform wheels"]
        SourceDist["Source distribution"]
        ThirdParty["THIRD_PARTY_NOTICES.html"]
        PyPI["PyPI Package"]
        GHPages["GitHub Pages Docs"]
    end
    
    DevCommit --> Prek
    Prek --> LocalBuild
    
    PRTrigger --> CIWorkflow
    PushTrigger --> CIWorkflow
    ManualTrigger --> ReleaseWorkflow
    TagTrigger --> ReleaseWorkflow
    
    CIWorkflow --> TestWorkflow
    PRTrigger --> FastCheck
    PRTrigger --> Links
    PRTrigger --> E2ETypeCheck
    
    ReleaseWorkflow --> Generate3P
    Generate3P --> BuildJob
    Generate3P --> SDist
    BuildJob --> TestABI3
    BuildJob --> TestFreeThreaded
    SDist --> BuildJob
    
    BuildJob --> Wheels
    SDist --> SourceDist
    Generate3P --> ThirdParty
```

**Sources:** [.github/workflows/release.yml:1-196](), [.github/workflows/CI.yml:1-28](), [.github/workflows/_test.yml:1-150](), [.github/workflows/fast_check.yml:1-36](), [.github/workflows/e2e_type_check.yml:1-49]()

## Pre-Commit Quality Gates

The pre-commit system uses `prek` (a pre-commit hook manager) configured via [.pre-commit-config.yaml]() to enforce formatting, linting, type safety, and testing standards before code reaches CI.

### Configured Hooks and Code Entity Mapping

The project defines local and remote hooks [.pre-commit-config.yaml:1-136]() that map to specific check scripts and execution targets:

| Hook ID | Tool / Script | Purpose | Files Affected |
|---------|---------------|---------|----------------|
| `cargo-fmt` | `cargo fmt` [.pre-commit-config.yaml:36-41]() | Format Rust code | `*.rs` |
| `ruff-check` / `ruff-format` | Ruff [.pre-commit-config.yaml:43-50]() | Lint and format Python code | `*.py` |
| `uv-lock` | `uv-lock` [.pre-commit-config.yaml:51-56]() | Synchronize lockfile with `pyproject.toml` | `pyproject.toml` |
| `mypy-check` | `uv run mypy` [.pre-commit-config.yaml:59-65]() | Type check Python code | `python/`, `examples/`, `benchmarks/` |
| `maturin-develop` | `dev/run_maturin_develop.sh` [.pre-commit-config.yaml:66-72]() | Rebuild Rust extension locally | `rust/`, `python/` |
| `cargo-test` | `dev/run_cargo_test.sh` [.pre-commit-config.yaml:73-78]() | Run Rust tests | `rust/` |
| `pytest` | `uv run pytest python/` [.pre-commit-config.yaml:119-126]() | Run Python test suite | `python/` |
| `generate-cli-docs` | `dev/generate_cli_docs.py` [.pre-commit-config.yaml:127-136]() | Update CLI documentation from Click commands | `python/cocoindex/cli.py`, `docs/src/content/docs/cli.mdx` |
| `cargo-tree-sdk-no-pyo3` | `dev/check_sdk_no_pyo3.sh` [.pre-commit-config.yaml:112-118]() | Ensure pure SDK isolation from PyO3 | `rust/sdk/` |

### Natural Language to Code Entity Space: Quality Gates

The following diagram bridges the high-level quality gate categories to their exact implementation scripts and hook identifiers.

```mermaid
graph TD
    subgraph "Quality Categories"
        PythonQuality["Python Quality & Types"]
        RustQuality["Rust Build & Testing"]
        DocsGeneration["Documentation Sync"]
    end

    subgraph "Pre-Commit Hooks (.pre-commit-config.yaml)"
        HookMypy["mypy-check"]
        HookRuff["ruff-check & ruff-format"]
        HookMaturin["maturin-develop"]
        HookCargoTest["cargo-test"]
        HookCliDocs["generate-cli-docs"]
    end

    subgraph "Execution Scripts & Entrypoints"
        ScriptMypy["uv run mypy"]
        ScriptMaturin["dev/run_maturin_develop.sh"]
        ScriptCargoTest["dev/run_cargo_test.sh"]
        ScriptCliDocs["dev/generate_cli_docs.py"]
    end

    PythonQuality --> HookMypy --> ScriptMypy
    PythonQuality --> HookRuff
    RustQuality --> HookMaturin --> ScriptMaturin
    RustQuality --> HookCargoTest --> ScriptCargoTest
    DocsGeneration --> HookCliDocs --> ScriptCliDocs
```

**Sources:** [.pre-commit-config.yaml:1-136](), [dev/generate_cli_docs.py:1-19](), [dev/run_cargo_test.sh:1-79]()

## Continuous Integration Workflows

### Main CI Workflows

- **CI.yml**: Triggers on pull requests and pushes to `main` or `v1` branches when changes occur in `rust/`, `python/`, `*.toml`, or workflows [.github/workflows/CI.yml:1-21](). It delegates to `_test.yml`.
- **Fast Check (`fast_check.yml`)**: Runs lightweight formatting and linting checks via `prek` with heavy hooks skipped [.github/workflows/fast_check.yml:1-36]().
- **E2E Type Check (`e2e_type_check.yml`)**: Validates mypy type checking across Python matrix versions (`3.11`, `3.12`, `3.13`, `3.14`) [.github/workflows/e2e_type_check.yml:1-49]().

### Test Workflow (`_test.yml`)

The reusable workflow `_test.yml` runs comprehensive integration tests across a platform matrix [.github/workflows/_test.yml:1-150]():

1. **Build Matrix**: Standard builds on Python 3.11 across Linux (`ubuntu-latest`, `ubuntu-24.04-arm`), macOS (`macos-latest`, `macos-15-intel`), and Windows (`windows-latest`), plus Python 3.14 free-threaded builds on Linux, macOS, and Windows [.github/workflows/_test.yml:23-35]().
2. **Disk Space Reclamation**: On Linux runners, runs `jlumbroso/free-disk-space` to reclaim storage for large compilation caches [.github/workflows/_test.yml:60-70]().
3. **Toolchain Setup**: Installs `stable` rust toolchain with clippy [.github/workflows/_test.yml:86](), `protoc` via `arduino/setup-protoc` for protobuf compilation (`prost-build` for LanceDB/Qdrant) [.github/workflows/_test.yml:91-95](), and Python with freethreaded support enabled [.github/workflows/_test.yml:96-103]().
4. **Caching**: Uses `Swatinem/rust-cache` to cache Cargo dependencies keyed by runner, Python version, and free-threaded status [.github/workflows/_test.yml:109-121]().
5. **Execution**: Syncs Python dependencies via `uv sync` [.github/workflows/_test.yml:122-133]() and executes `prek` build-test hooks [.github/workflows/_test.yml:139-150]().

**Sources:** [.github/workflows/CI.yml:1-28](), [.github/workflows/_test.yml:1-150](), [.github/workflows/fast_check.yml:1-36](), [.github/workflows/e2e_type_check.yml:1-49]()

## Release Pipeline & Build Matrix

The release process is governed by [.github/workflows/release.yml](), triggering automatically on tag pushes matching `v*` or manually via `workflow_dispatch` [.github/workflows/release.yml:1-12]().

### Version Bumping and 3P Notices

1. **Version Update**: Before building, script `python ./.github/scripts/update_version.py` updates project versions across distribution files [.github/workflows/release.yml:27]().
2. **Third-Party Notices**: The `generate-3p-notices` job installs `cargo-about` via `cargo-binstall` and generates `THIRD_PARTY_NOTICES.html` from `about.hbs` [.github/workflows/release.yml:18-41]().

### Multi-Platform Wheel Matrix

The `build` job uses `PyO3/maturin-action@v1` [.github/workflows/release.yml:129-135]() to build wheels for ABI3 (Python 3.11+) and Python 3.14 free-threaded (`3.14t`):

| OS | Runner | Target | Python Version | Free-Threaded | Maturin Arguments |
|----|--------|--------|----------------|---------------|-------------------|
| Linux | `ubuntu-latest` | `x86_64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:50-56]() |
| Linux | `ubuntu-24.04-arm` | `aarch64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:57-63]() |
| macOS | `macos-latest` | `aarch64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:64-69]() |
| macOS | `macos-15-intel` | `x86_64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:70-75]() |
| Windows | `windows-latest` | `x64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:76-81]() |
| Linux | `ubuntu-latest` | `x86_64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:83-89]() |
| Linux | `ubuntu-24.04-arm` | `aarch64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:90-96]() |
| macOS | `macos-latest` | `aarch64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:97-102]() |
| Windows | `windows-latest` | `x64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:103-108]() |

### Verification Jobs

- **test-abi3**: Verifies that built wheels import correctly on Python 3.11, 3.12, 3.13, and 3.14 [.github/workflows/release.yml:142-158]().
- **test-free-threaded**: Verifies the free-threaded interpreter runs with GIL disabled (`sys._is_gil_enabled() == False`) and successfully imports `cocoindex` [.github/workflows/release.yml:159-176]().

**Sources:** [.github/workflows/release.yml:1-196]()

## Caching Strategy and Maintenance Workflows

### Caching Layers

1. **sccache**: Global compiler cache configured via `SCCACHE_GHA_ENABLED: "true"` and `mozilla-actions/sccache-action` [.github/workflows/_test.yml:41-44,80-85]().
2. **Cargo Cache**: Managed via `Swatinem/rust-cache@v2` targeting workspace dependency artifacts with cache recovery on failure [.github/workflows/_test.yml:109-121]().
3. **Lychee Link Check Cache**: [.github/workflows/links.yml]() caches link-check reports in `.lycheecache` to optimize daily validation [.github/workflows/links.yml:35-41]().

### Maintenance Workflows

- **Link Checker (`links.yml`)**: Validates documentation links daily and on pull requests using `lycheeverse/lychee-action` [.github/workflows/links.yml:1-63]().
- **Docs Test (`docs_test.yml`)**: Builds the Astro documentation site in `docs/` and verifies output integrity [.github/workflows/docs_test.yml:1-61]().
- **Docs Release (`_docs_release.yml`)**: Deploys the built documentation to the `gh-pages` branch of `cocoindex-io/docs` [.github/workflows/_docs_release.yml:1-73]().

**Sources:** [.github/workflows/release.yml:1-196](), [.github/workflows/_test.yml:1-150](), [.github/workflows/links.yml:1-63](), [.github/workflows/docs_test.yml:1-61](), [.github/workflows/_docs_release.yml:1-73]()

---

