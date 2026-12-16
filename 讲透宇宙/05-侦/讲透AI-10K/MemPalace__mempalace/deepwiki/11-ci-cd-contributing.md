<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 11 CI/CD & Contributing · fetched 2026-11-19 -->

# CI/CD & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release-native.yml](.github/workflows/release-native.yml)
- [.github/workflows/version-guard.yml](.github/workflows/version-guard.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [crates/mempalace-py/Cargo.toml](crates/mempalace-py/Cargo.toml)
- [crates/mempalace-py/pyproject.toml](crates/mempalace-py/pyproject.toml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [scripts/check_versions.py](scripts/check_versions.py)
- [tests/test_version_consistency.py](tests/test_version_consistency.py)
- [tests/test_version_guard.py](tests/test_version_guard.py)
- [website/.vitepress/config.mts](website/.vitepress/config.mts)

</details>



This page provides an overview of release engineering, automated testing workflows, and project contribution standards for MemPalace. The codebase relies on a multi-OS GitHub Actions pipeline, strict version guards across Python and Rust components, and automated publishing pipelines to maintain reliability across diverse developer environments and AI execution harnesses.

For deep technical details, see the child pages:
- **[CI Pipeline & Quality Gates](#11.1)**
- **[Developer Guide & Project Conventions](#11.2)**
- **[Rust Workspace (crates/)](#11.3)**

---

### CI/CD Architecture Overview

The MemPalace automation ecosystem coordinates Python linting, multi-platform test matrices, Rust workspace checks, documentation generation, and OIDC-based PyPI publishing. 

#### System Workflow: CI/CD Execution Pipeline
The following diagram maps the high-level CI/CD stages to their respective configuration files and execution scripts in the codebase:

```mermaid
graph TD
    subgraph "Trigger_Stage" ["Triggers & Version Guard"]
        "Push_PR"[".github/workflows/ci.yml"] --> "Version_Check"[".github/workflows/version-guard.yml"]
        "Version_Check" --> "Scripts_Verify"["scripts/check_versions.py"]
    end

    subgraph "Test_Matrix" ["Multi-OS Testing"]
        "Push_PR" --> "Linux_Job"["ubuntu-latest (Python 3.10-3.13)"]
        "Push_PR" --> "Win_Job"["windows-latest (HNSW Retry)"]
        "Push_PR" --> "Mac_Job"["macos-latest"]
        "Push_PR" --> "Rust_Job"[".github/workflows/release-native.yml"]
    end

    subgraph "Deployment" ["Publishing & Docs"]
        "Tag_Push"[".github/workflows/publish.yml"] --> "PyPI_OIDC"["Trusted Publishing (PyPI)"]
        "Dev_Push"[".github/workflows/deploy-docs.yml"] --> "VitePress_Build"["website/.vitepress/config.mts"]
    end

    "Linux_Job" & "Win_Job" & "Mac_Job" & "Rust_Job" --> "Merge_Gate"["Quality Gates Passed"]
```
Sources: [.github/workflows/ci.yml:1-131](), [.github/workflows/version-guard.yml:1-68](), [scripts/check_versions.py:1-39](), [.github/workflows/publish.yml:1-124](), [.github/workflows/deploy-docs.yml:1-53]()

---

### 11.1 CI Pipeline & Quality Gates

The CI pipeline executes comprehensive validation across Linux, Windows, and macOS environments [.github/workflows/ci.yml:10-107](). It enforces linting parity using exact tool version pins [.github/workflows/ci.yml:98-100](), [tests/test_version_consistency.py:65-97](), monitors code coverage thresholds, and cross-checks version manifests across the repository [.github/workflows/version-guard.yml:33-39]().

For detailed information on the test matrix, error retry workarounds for Windows HNSW segments, version guards, and documentation deployments, see **[CI Pipeline & Quality Gates](#11.1)**.

Sources: [.github/workflows/ci.yml:1-131](), [.github/workflows/version-guard.yml:1-68](), [tests/test_version_consistency.py:65-97](), [.github/workflows/deploy-docs.yml:1-67]()

---

### 11.2 Developer Guide & Project Conventions

Contributing to MemPalace requires adherence to established project conventions regarding code organization, styling, dependency management, and commit formatting. 

#### Entity Mapping: Contribution Touchpoints
The following diagram connects common contribution workflows to their respective target files and modules within the codebase:

```mermaid
graph LR
    subgraph "Contributor_Actions" ["Contribution Workflows"]
        "Action_Version"[["Bump Package Version"]]
        "Action_MCP"[["Add MCP Tool"]]
        "Action_Native"[["Build Rust Extension"]]
    end

    subgraph "Code_Entities" ["Target Code Entities"]
        "Entity_Version"["mempalace/version.py"]
        "Entity_Manifest"[".github/workflows/version-guard.yml"]
        "Entity_Server"["mempalace/mcp_server.py"]
        "Entity_Cargo"["crates/mempalace-py/Cargo.toml"]
        "Entity_Maturin"["crates/mempalace-py/pyproject.toml"]
    end

    "Action_Version" --> "Entity_Version"
    "Action_Version" --> "Entity_Manifest"
    "Action_MCP" --> "Entity_Server"
    "Action_Native" --> "Entity_Cargo"
    "Action_Native" --> "Entity_Maturin"
```
Sources: [.github/workflows/version-guard.yml:8-21](), [crates/mempalace-py/Cargo.toml:1-20](), [crates/mempalace-py/pyproject.toml:1-14]()

For comprehensive instructions on setting up a local development environment (`pip install -e '.[dev]'`), code style rules, and commit guidelines, see **[Developer Guide & Project Conventions](#11.2)**.

Sources: [CONTRIBUTING.md:1-138](), [docs/RELEASING.md:1-119](), [tests/test_version_consistency.py:1-97]()

---

### 11.3 Rust Workspace (crates/)

MemPalace incorporates a high-performance Rust core workspace located under `crates/`. This workspace houses `mempalace-core` for vector and storage primitives, `mempalace-py` which exposes PyO3 Python bindings, and `mempalace-cli` for standalone binary packaging.

For details on the Cargo workspace layout, PyO3 extension integration, and native wheel compilation via Maturin, see **[Rust Workspace (crates/)](#11.3)**.

Sources: [crates/mempalace-py/Cargo.toml:1-20](), [crates/mempalace-py/pyproject.toml:1-14](), [.github/workflows/release-native.yml:1-106]()

---

