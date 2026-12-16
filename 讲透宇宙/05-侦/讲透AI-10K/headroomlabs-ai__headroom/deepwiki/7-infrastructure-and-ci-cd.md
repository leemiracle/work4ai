<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 7 Infrastructure and CI/CD · fetched 2026-11-19 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.release-please-config.json](.release-please-config.json)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [tests/test_google_multimodal_e2e.py](tests/test_google_multimodal_e2e.py)
- [tests/test_mcp_dependency_contract.py](tests/test_mcp_dependency_contract.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)

</details>



This section provides an overview of the build, test, and release infrastructure that powers Headroom. The system is designed to handle a multi-language monorepo containing Rust cores, Python bindings, and TypeScript SDKs, ensuring cross-platform compatibility and high-performance delivery through automated pipelines [.github/workflows/ci.yml:1-12](), [docs/content/docs/releases.mdx:6-10]().

## CI/CD Architecture Overview

Headroom's infrastructure is built primarily on GitHub Actions, utilizing a matrix of specialized workflows to handle linting, cross-platform compilation, and multi-registry publishing [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:28-36]().

### Core Workflow Relationships

The following diagram illustrates how the primary workflows interact to move code from a Pull Request to a multi-platform release.

**CI/CD Pipeline Flow**
```mermaid
graph TD
    subgraph "Verification Phase"
        PR["Pull Request"] --> CI["ci.yml"]
        PR --> RUST_CI["rust.yml"]
        PR --> EVAL["eval.yml"]
        PR --> PR_HEALTH["pr-health.yml"]
    end

    subgraph "Build & Test Phase"
        CI --> LINT["lint (ruff/mypy)"]
        CI --> BW["build-wheel (maturin)"]
        BW --> TEST["test (pytest-split shards)"]
        RUST_CI --> RTEST["cargo test"]
        EVAL --> SMOKE["smoke-test (CCR round-trip)"]
    end

    subgraph "Release Phase"
        MERGE["Merge to main"] --> RP["release-please (bot)"]
        RP --> REL["release.yml"]
        REL --> BWH["build-wheels (matrix)"]
        BWH --> SIG["smoke-import-wheels (gate)"]
        SIG --> PUB["Publishing Jobs"]
    end

    LINT & TEST & RTEST & SMOKE --> MERGE
    PUB --> PYPI["PyPI (headroom-ai)"]
    PUB --> NPM["npm (headroom-ai/openclaw)"]
    PUB --> DOCKER["GHCR (headroom Docker)"]
```
Sources: [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:28-36](), [docs/content/docs/releases.mdx:67-74]()

---

## CI Workflows and Testing

The CI suite is optimized for speed and parallel execution. It utilizes `pytest-split` to shard tests across multiple runners and caches heavy dependencies like HuggingFace embedding models and Rust build artifacts to minimize turnaround time [.github/workflows/ci.yml:1-10]().

Key components include:
*   **Intelligent Path Filtering**: Skips heavy Rust builds or E2E tests for documentation-only changes using `dorny/paths-filter` [.github/workflows/ci.yml:52-102](). The `rust.yml` workflow also uses path filtering to determine if Rust-specific jobs should run, ensuring that non-Rust changes do not trigger unnecessary builds [.github/workflows/rust.yml:49-57]().
*   **PR Health & Governance**: Validates PR template compliance and handles commit linting. The `commitlint` job ensures all PRs follow the conventional commit specification required for automated versioning [docs/content/docs/releases.mdx:60-61]().
*   **E2E Test Harness**: Includes specialized Docker-based E2E tests for the `headroom init` flow and native wrapper tests. The `simulator-e2e` job in `rust.yml` runs end-to-end tests for the simulator-backed proxy across Ubuntu, macOS, and Windows [.github/workflows/rust.yml:148-157]().
*   **SBOM/Security Scanning**: The `publish.yml` workflow includes a step to generate a Software Bill of Materials (SBOM) using `cyclonedx-bom` [.github/workflows/publish.yml:45-49](), which is then uploaded to the release [.github/workflows/publish.yml:51-53]().

For details, see [CI Workflows and Testing](#7.1).

Sources: [.github/workflows/ci.yml:3-15](), [.github/workflows/rust.yml:49-57](), [.github/workflows/rust.yml:148-157](), [docs/content/docs/releases.mdx:60-61](), [.github/workflows/publish.yml:45-49](), [.github/workflows/publish.yml:51-53]()

---

## Release Pipeline and Versioning

Headroom uses `release-please` to manage semantic versioning based on Conventional Commits. A single source of truth version is synchronized across all sub-packages during the release process using specialized scripts [docs/content/docs/releases.mdx:6-10](), [docs/content/docs/releases.mdx:30-48]().

### Version Synchronization and Multi-Platform Wheels

The release pipeline ensures that the Rust extension is compiled for multiple architectures and that the resulting Python wheels are verified before they are published [docs/content/docs/releases.mdx:96-104]().

**Release Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        PYP["pyproject.toml"]
        TSK["sdk/typescript/package.json"]
        OCL["plugins/openclaw/package.json"]
        OPC["plugins/opencode/package.json"]
        VER_PY["headroom/_version.py"]
    end

    subgraph "Automation Scripts"
        VSYNC["scripts/version-sync.py"]
        VVER["scripts/verify-versions.py"]
        REL_VER["headroom/release_version.py"]
    end

    REL_VER -- "computes version" --> VSYNC
    PYP -- "source of truth" --> VSYNC
    VSYNC -- "updates" --> TSK
    VSYNC -- "updates" --> OCL
    VSYNC -- "updates" --> OPC
    VSYNC -- "updates" --> VER_PY
    VVER -- "validates" --> PYP & TSK & OCL & OPC & VER_PY
```
Sources: [.github/workflows/release.yml:145-152](), [docs/content/docs/releases.mdx:37-46](), [.release-please-config.json:16-30]()

The `release.yml` workflow manages:
*   **Version Detection**: `headroom/release_version.py` computes the next version by analyzing git tags and conventional commits [.github/workflows/release.yml:117-123](). The `detect-version` job resolves the version from the release tag or manual input [.github/workflows/release.yml:79-123]().
*   **Maturin Build Matrix**: The `build-wheels` job builds Python wheels for various platforms, including Linux x86_64, Linux arm64, Apple Silicon macOS, Intel macOS, and Windows x86_64 [docs/content/docs/releases.mdx:96-97]().
*   **Glibc Compatibility Shim**: Linux wheels are audited for `glibc` symbol compatibility to ensure broad system compatibility [docs/content/docs/releases.mdx:97]().
*   **Smoke Import Gates**: The `smoke-import-wheels` job installs the built wheels into representative environments and attempts to import `headroom._core` to catch ABI or `glibc` mismatches before publishing [docs/content/docs/releases.mdx:102-104]().
*   **Multi-Registry Dispatch**: Concurrent publishing to PyPI, npmjs.org, and GitHub Packages [docs/content/docs/releases.mdx:106-118]().

For details, see [Release Pipeline and Versioning](#7.2).

Sources: [.github/workflows/release.yml:145-152](), [docs/content/docs/releases.mdx:37-46](), [docs/content/docs/releases.mdx:96-97](), [docs/content/docs/releases.mdx:102-104](), [docs/content/docs/releases.mdx:106-118](), [.github/workflows/release.yml:79-123]()

---

## Docker and Deployment

Docker images are built using `docker-bake.hcl` to support multi-arch manifests (`linux/amd64` and `linux/arm64`) natively [.github/workflows/docker.yml:41-50]().

*   **Native Runners**: The `docker.yml` workflow uses native `ubuntu-24.04-arm` runners to avoid the overhead of QEMU emulation, significantly reducing build times [.github/workflows/docker.yml:41-50]().
*   **Image Variants**: Headroom publishes several image variants, including `runtime`, `nonroot`, `code`, and `slim` versions [.github/workflows/docker.yml:61-69]().
*   **Registry Hygiene**: Image names are normalized to lowercase to ensure compatibility with GitHub Container Registry (GHCR) [.github/workflows/docker.yml:77-81](). The `test_public_docker_instructions_use_the_current_organization_package` test ensures that public documentation refers to the correct GHCR package [tests/test_release_workflows.py:159-176]().
*   **Latest Tag Promotion**: The `:latest` tag is carefully managed to ensure only the root image variant promotes to it, preventing unintended variants from becoming the default [.github/workflows/docker.yml:61-69]().

For details, see [Release Pipeline and Versioning](#7.2).

Sources: [.github/workflows/docker.yml:41-50](), [.github/workflows/docker.yml:61-69](), [.github/workflows/docker.yml:77-81](), [tests/test_release_workflows.py:159-176]()

---

## Benchmarks and Evaluation Framework

The `eval.yml` workflow runs a suite of compression quality and performance benchmarks [.github/workflows/eval.yml:1-12]().

*   **CCR Round-trip**: A zero-cost integrity check using `CompressionOnlyRunner` to ensure lossless reconstruction of compressed data [.github/workflows/eval.yml:52-61]().
*   **Tool Schema Compaction**: Evaluates the `SmartCrusher`'s ability to reduce token counts in tool definitions while maintaining structural integrity [.github/workflows/eval.yml:63-71]().
*   **Tier 1 Suite**: A weekly job that runs live evals against models like `gpt-4o-mini` to track real-world compression performance [.github/workflows/eval.yml:90-136](). This job is skipped if `OPENAI_API_KEY` is not configured [.github/workflows/eval.yml:123-131]().
*   **Information Retention**: Measures the recall of specific facts (e.g., ground-truth answers in HotpotQA) after context compression [.github/workflows/eval.yml:142-152]().

For details, see [Benchmarks and Evaluation Framework](#7.3).

Sources: [.github/workflows/eval.yml:52-61](), [.github/workflows/eval.yml:63-71](), [.github/workflows/eval.yml:90-136](), [.github/workflows/eval.yml:123-131](), [.github/workflows/eval.yml:142-152]()

---

