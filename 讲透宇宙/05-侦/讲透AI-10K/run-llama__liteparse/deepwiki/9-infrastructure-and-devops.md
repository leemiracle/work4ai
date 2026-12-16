<!-- source: DeepWiki mcp.deepwiki.com · repo run-llama/liteparse · page 9 Infrastructure and DevOps · fetched 2026-11-19 -->

# Infrastructure and DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-node.yml](.github/workflows/ci-node.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/ci-wasm.yml](.github/workflows/ci-wasm.yml)
- [.github/workflows/release-crates.yml](.github/workflows/release-crates.yml)
- [.github/workflows/release-node.yml](.github/workflows/release-node.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-wasm.yml](.github/workflows/release-wasm.yml)
- [scripts/build-musl-node.sh](scripts/build-musl-node.sh)

</details>



This section provides an overview of the LiteParse infrastructure, covering the automated pipelines that ensure code quality, manage package versioning, and distribute the software across Rust, Node.js, Python, WASM, and Docker. The system relies on GitHub Actions for Continuous Integration (CI) and Continuous Deployment (CD), utilizing cross-compilation toolchains and specialized scripts to bundle native dependencies like PDFium.

## CI/CD Pipeline Overview

The LiteParse development lifecycle is governed by two primary workflow categories: quality gates (CI) and distribution (CD).

### Continuous Integration (CI)
The CI suite validates every push and pull request to the `main` branch across Linux, macOS, and Windows. It enforces strict standards for code style, functional correctness, and cross-platform compatibility.

*   **Rust Validation**: Runs `cargo fmt` and `cargo clippy` to ensure code quality [.github/workflows/ci.yml:14-39]().
*   **Cross-Platform Testing**: Executes `cargo test` on Ubuntu, macOS, and Windows runners [.github/workflows/ci.yml:41-75]().
*   **Binding CI**: Specialized workflows (`ci-node.yml`, `ci-python.yml`, `ci-wasm.yml`) validate the language-specific wrappers and their native module builds [.github/workflows/ci-node.yml:1-216](), [.github/workflows/ci-python.yml:1-200](), [.github/workflows/ci-wasm.yml:1-125]().
*   **Docker Verification**: Ensures that both the base `Dockerfile` and the `full.Dockerfile` (including LibreOffice/ImageMagick) build successfully [.github/workflows/ci.yml:84-92]().

### Release and Distribution
Distribution is automated via `workflow_dispatch` triggers for each target ecosystem. These workflows handle version validation, tiered compilation (e.g., publishing `liteparse-pdfium-sys` before `liteparse`), and the injection of shared libraries (`pdfium.dll`, `libpdfium.so`) into final packages.

For details on the Rust crate hierarchy and CLI artifacts, see [Rust Crates and CLI Release Pipeline](#9.1).
For details on NPM, PyPI, and WASM distribution, see [Node.js and Python Release Pipelines](#9.2).
For details on E2E validation and documentation, see [CI Workflows and Documentation](#9.3).

**Sources:**
- [.github/workflows/ci.yml:1-92]()
- [.github/workflows/release-crates.yml:1-200]()
- [.github/workflows/release-python.yml:1-200]()
- [.github/workflows/release-node.yml:1-220]()

## System Orchestration Diagram

The following diagram illustrates how the various GitHub Actions workflows interact with the multi-language workspace and external registries.

**CI/CD Workflow Interaction**
```mermaid
graph TD
  subgraph "GitHub Repository"
    [Push/PR] --> CI_WF["ci.yml"]
    [Manual Trigger] --> REL_RUST["release-crates.yml"]
    [Manual Trigger] --> REL_PY["release-python.yml"]
    [Manual Trigger] --> REL_NODE["release-node.yml"]
    [Manual Trigger] --> REL_WASM["release-wasm.yml"]
  end

  subgraph "Verification (ci.yml)"
    CI_WF --> FMT["cargo fmt"]
    CI_WF --> CLIP["cargo clippy"]
    CI_WF --> TEST["cargo test (Win/Mac/Lin)"]
    CI_WF --> DOCKER["docker build"]
  end

  subgraph "Distribution"
    REL_RUST -- "cargo publish" --> CRATES["crates.io"]
    REL_RUST -- "release" --> GITHUB["GitHub Releases (CLI)"]
    REL_PY -- "maturin" --> PYPI["PyPI"]
    REL_NODE -- "napi" --> NPM["NPM Registry"]
    REL_WASM -- "wasm-pack" --> NPM_WASM["NPM (@liteparse-wasm)"]
  end
```
**Sources:**
- [.github/workflows/ci.yml:1-92]()
- [.github/workflows/release-crates.yml:57-73]()
- [.github/workflows/release-python.yml:121-126]()
- [.github/workflows/release-node.yml:130-157]()
- [.github/workflows/release-wasm.yml:68-70]()

## Release Matrix

LiteParse is distributed through multiple channels, requiring specific build tools and native dependency handling.

| Channel | Tooling | Native Handling |
| :--- | :--- | :--- |
| **Crates.io** | `cargo` | Tiered: `liteparse-pdfium-sys` → `liteparse-pdfium` → `liteparse` [.github/workflows/release-crates.yml:59-70](). |
| **CLI** | `cargo build` | Cross-compiled for x86_64 and ARM64; glibc container builds for Linux compatibility [.github/workflows/release-crates.yml:146-158](). |
| **PyPI** | `maturin` | `scripts/copy-pdfium.sh` and `zipfile` injection into `.whl` ZIP archives [.github/workflows/ci-python.yml:124-187](). |
| **NPM** | `napi-rs` | Platform-specific packages (e.g., `linux-x64-musl`) bundle `.node` and library dependencies via `ldd` discovery [.github/workflows/release-node.yml:42-85](), [scripts/build-musl-node.sh:31-58](). |
| **WASM** | `wasm-pack` | Static linking of `libpdfium.a` and post-processing for WASI/browser compatibility [.github/workflows/release-wasm.yml:68-70](). |

## Workflow-to-Code Mapping

This diagram maps the high-level DevOps processes to the specific files and scripts responsible for their execution, bridging the gap between CI/CD logic and the codebase.

**Infrastructure Mapping**
```mermaid
graph LR
  subgraph "Logic & Scripts"
    COPY_SH["packages/python/scripts/download-pdfium.sh"]
    MUSL_SH["scripts/build-musl-node.sh"]
    SMOKE_SH["scripts/smoke-test-musl-node.sh"]
  end

  subgraph "GitHub Actions Entities"
    REL_PY_JOB["release-python.yml"]
    CI_NODE_JOB["ci-node.yml"]
  end

  REL_PY_JOB -->|stages pdfium| COPY_SH
  CI_NODE_JOB -->|builds musl| MUSL_SH
  CI_NODE_JOB -->|validates musl| SMOKE_SH

  subgraph "Code Entities"
    MUSL_SH -->|invokes| NAPI_BIN["napi build"]
    NAPI_BIN -->|targets| NAPI_CRATE["crates/liteparse-napi"]
    SMOKE_SH -->|runs| NPM_TEST["npm test"]
  end
```
**Sources:**
- [.github/workflows/release-python.yml:109-117]()
- [.github/workflows/ci-node.yml:107-119]()
- [.github/workflows/ci-node.yml:208-216]()
- [scripts/build-musl-node.sh:23]()

---

### Sub-Pages
*   **[Rust Crates and CLI Release Pipeline](#9.1)**: Detailed look at crate publication order, version validation against `crates/liteparse/Cargo.toml`, and cross-compilation for ARM64.
*   **[Node.js and Python Release Pipelines](#9.2)**: Deep dive into `napi-rs` and `maturin` builds, including musl/Alpine support, glibc container strategies, and manual injection of PDFium shared libraries.
*   **[CI Workflows and Documentation](#9.3)**: Overview of the multi-platform CI matrix, browser-based WASM testing via Playwright, and documentation generation/syncing.

---

