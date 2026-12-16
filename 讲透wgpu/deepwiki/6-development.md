<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · page 6 Development · fetched 2026-11-18 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/other.md](.github/ISSUE_TEMPLATE/other.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cts.yml](.github/workflows/cts.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/generate.yml](.github/workflows/generate.yml)
- [.github/workflows/lazy.yml](.github/workflows/lazy.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/shaders.yml](.github/workflows/shaders.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/release-checklist.md](docs/release-checklist.md)
- [docs/testing.md](docs/testing.md)
- [renovate.json](renovate.json)
- [taplo.toml](taplo.toml)

</details>



This page provides an introduction to the development environment, tooling, and processes for contributing to the `wgpu` repository. It covers the high-level architecture of the build workspace, minimum supported Rust versions (MSRV), task automation, and links to detailed child pages for CI/CD, testing, build systems, and contribution guidelines.

For detailed information, refer to the child pages:
- [CI/CD Pipeline](#6.1) — GitHub Actions workflows, composite install actions, environment variables, and MSRV policies.
- [Testing](#6.2) — The `gpu_test` harness, integration tests, validation tests, compilation tests, and `cargo xtask test`.
- [Contributing Guidelines](#6.3) — Issue templates, PR workflow, review checklists, release checklists, and project governance.
- [Build System and Workspace](#6.4) — Cargo workspace layout, feature flags, build scripts, `xtask` automation commands, and `deny.toml` policies.

---

## Repository Structure and Workspace Overview

The `wgpu` repository is organized as a Cargo workspace containing multiple interdependent crates. The core graphics library is partitioned into distinct layers, ranging from the public API down to the hardware abstraction layer and shader compiler.

| Crate | Path | Purpose |
|-------|------|---------|
| `wgpu` | `wgpu/` | Public Rust API surface [README.md:8-10]() |
| `wgpu-core` | `wgpu-core/` | Core implementation, state tracking, and validation [.github/workflows/ci.yml:26-28]() |
| `wgpu-hal` | `wgpu-hal/` | Unsafe hardware abstraction layer [.github/workflows/ci.yml:26-28]() |
| `wgpu-types` | `wgpu-types/` | Shared types, limits, and feature flags [.github/workflows/ci.yml:26-28]() |
| `naga` | `naga/` | Shader compiler and validator [.github/workflows/ci.yml:26-28]() |
| `xtask` | `xtask/` | Development task automation and build tools [.github/workflows/cts.yml:176-176]() |

For details on workspace configuration and feature flags, see [Build System and Workspace](#6.4).

Sources: [.github/workflows/ci.yml:25-31](), [.github/workflows/cts.yml:175-177](), [README.md:8-10]()

---

## Development Environment Setup

Setting up a local development environment for `wgpu` requires matching the toolchain versions and installing necessary graphics SDKs.

### MSRV Policy

`wgpu` enforces a tiered Minimum Supported Rust Version (MSRV) policy to balance modern tooling benefits with downstream consumer requirements (such as Firefox and Servo):

| Component | MSRV | Environment Variable | Description |
|-----------|------|---------------------|-------------|
| `wgpu` | **1.87** | `WGPU_MSRV` | Aligned with Servo's MSRV requirements [README.md:109-121]() |
| `wgpu-core`, `wgpu-hal`, `wgpu-types`, `naga` | **1.87** | `CORE_MSRV` | Aligned with Firefox nightly requirements [.github/workflows/ci.yml:26-28](), [README.md:110-110]() |
| Repository Infrastructure (`xtask`, tests) | **1.93** | `REPO_MSRV` | Uses modern Rust features for tooling [.github/workflows/ci.yml:23-23]() |

Sources: [.github/workflows/ci.yml:22-29](), [README.md:98-113]()

### Essential Development Tools

Contributors need the following tools installed locally:
- **Rust Toolchain**: Managed automatically via `rustup` and `rust-toolchain.toml` [CONTRIBUTING.md:105-108]().
- **Vulkan SDK**: Required for Vulkan validation layers and `naga` testing [CONTRIBUTING.md:110-111]().
- **Shader Compilers**: `dxc` and `fxc` for HLSL validation on Windows [README.md:88-88]().
- **Tombi**: For maintaining TOML file formatting [CONTRIBUTING.md:109-109]().

Sources: [CONTRIBUTING.md:101-112](), [README.md:88-88]()

---

## Development Tools and Task Runner

The repository uses `cargo xtask` as a unified task runner for cross-platform automation, testing, and shader validation.

```mermaid
graph TD
    subgraph "xtask Commands"
        A[run-wasm]
        B[cts]
        C[validate]
    end

    subgraph "Workflows"
        PUBLISH_WF[.github/workflows/publish.yml]
        CTS_WF[.github/workflows/cts.yml]
        SHADERS_WF[.github/workflows/shaders.yml]
    end

    PUBLISH_WF -- "invokes" --> A
    CTS_WF -- "invokes" --> B
    SHADERS_WF -- "invokes" --> C

    A -- "Builds" --> "cargo build --target wasm32-unknown-unknown"
    B -- "Executes" --> "cts_runner"
    C -- "Runs" --> "External Validators"
```

Sources: [.github/workflows/publish.yml:67-68](), [.github/workflows/cts.yml:175-177](), [.github/workflows/shaders.yml:67-70]()

Common automation commands include:
```bash
# Run WebGPU conformance tests with backend filtering
cargo xtask cts --backend dx12 --filter 'webgpu:api,validation,*'

# Build WASM examples for local verification
cargo xtask run-wasm --no-serve

# Validate Naga shaders for MSL or HLSL
cd naga && cargo xtask validate msl
cd naga && cargo xtask validate hlsl dxc
```

Sources: [.github/workflows/publish.yml:67-68](), [.github/workflows/cts.yml:175-177](), [.github/workflows/shaders.yml:67-70]()

---

## CI/CD Pipeline Overview

The `wgpu` project uses GitHub Actions for continuous integration, multi-platform testing, shader verification, and documentation deployment. 

For full details on workflow configurations, composite actions, and environment variables, see [CI/CD Pipeline](#6.1).

Sources: [.github/workflows/ci.yml:1-50](), [.github/workflows/shaders.yml:1-30]()

---

## Testing Infrastructure

Testing spans unit tests, integration tests via the `gpu_test` harness, validation test suites, and shader round-trip conversion checks.

For detailed information on test categories and execution commands, see [Testing](#6.2).

Sources: [docs/testing.md]()

---

## Contribution Process

Contributions are welcomed via GitHub pull requests. Contributors should adhere to the project governance model and review checklists.

For detailed guidelines on filing issues, structuring PRs, and review expectations, see [Contributing Guidelines](#6.3).

Sources: [CONTRIBUTING.md:1-36](), [.github/pull_request_template.md:31-42]()

---

