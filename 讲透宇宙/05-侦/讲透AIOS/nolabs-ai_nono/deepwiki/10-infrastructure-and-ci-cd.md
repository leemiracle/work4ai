<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 10 Infrastructure and CI/CD · fetched 2026-11-16 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs-dispatch.yml](.github/workflows/docs-dispatch.yml)
- [.github/workflows/pr-label.yml](.github/workflows/pr-label.yml)
- [.github/workflows/pr-summary.yml](.github/workflows/pr-summary.yml)
- [.github/workflows/project-automation.yml](.github/workflows/project-automation.yml)
- [Makefile](Makefile)
- [crates/nono-cli/src/approval_runtime.rs](crates/nono-cli/src/approval_runtime.rs)
- [scripts/run_all_tests.sh](scripts/run_all_tests.sh)
- [scripts/wsl-dev.sh](scripts/wsl-dev.sh)

</details>



This section provides an overview of the build, test, release, and packaging infrastructure for `nono`. The project utilizes GitHub Actions for continuous integration and delivery, ensuring cross-platform compatibility across Linux and macOS, binary portability, and secure artifact distribution.

## CI/CD Architecture Overview

The automation infrastructure is designed around workflows that handle code quality, multi-platform binary distribution, containerization, and supply chain security.

Title: "CI/CD Workflow Relationships"
```mermaid
graph TD
    subgraph "Development"
        PR["Pull Request"]
        Push["Push to Main"]
    end

    subgraph "CI Pipeline"
        CI["ci.yml"]
        Lint["Linting/Fmt"]
        Test["Unit/Integration Tests"]
        Portability["Portability Check (objdump)"]
    end

    subgraph "Release Process"
        Tag["Git Tag (v*)"]
        Rel["release.yml"]
        Cross["Cross-Compilation (cross)"]
        Attest["Attest (Actions Attest)"]
    end

    subgraph "Distribution"
        Img["image-build.yml"]
        GHCR["GHCR.io (Docker)"]
        Bin["GitHub Release (Tar/Deb/Rpm)"]
    end

    PR --> CI
    Push --> CI
    CI --> Lint
    CI --> Test
    CI --> Portability

    Tag --> Rel
    Rel --> Cross
    Rel --> Attest
    Attest --> Bin
    
    Rel -- "completed" --> Img
    Img --> GHCR
```
Sources: [.github/workflows/ci.yml:1-8]()

Title: "Mapping Automation Workflows and Scripts to Code Entities"
```mermaid
graph LR
    subgraph "Automation and Scripts"
        W_CI[".github/workflows/ci.yml"]
        MK["Makefile"]
        TST_SH["scripts/run_all_tests.sh"]
        WSL_SH["scripts/wsl-dev.sh"]
    end

    subgraph "Code Components"
        CLI["crates/nono-cli"]
        CORE["crates/nono"]
        PROXY["crates/nono-proxy"]
        FFI["bindings/c"]
    end

    W_CI -- "verifies" --> FFI
    W_CI -- "tests" --> CLI
    MK -- "builds target" --> CORE
    MK -- "runs clippy" --> PROXY
    TST_SH -- "orchestrates" --> CLI
    WSL_SH -- "syncs workspace" --> CORE
```
Sources: [.github/workflows/ci.yml:168-189](), [Makefile:21-28](), [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35]()

---

## CI Pipeline
The CI pipeline (`ci.yml`) is the primary gatekeeper for code quality. It executes on every pull request and push to the `main` branch, featuring change detection, `actionlint`, `shellcheck`, cargo tests, FFI header synchronization, and portability assertions.

For details, see [CI Pipeline](#10.1).

Sources: [.github/workflows/ci.yml:1-120]()

---

## Release and Packaging
The release workflow manages the production of optimized binaries for multiple architectures, cross-compilation via `cross`, Crates.io publishing, and SLSA provenance attestation.

For details, see [Release and Packaging](#10.2).

Sources: [.github/workflows/ci.yml:1-8]()

---

## Container Images and Docker
`nono` provides official container images via GitHub Container Registry (GHCR) using multi-platform manifests and various `Dockerfile` variants (standard, CI, musl, chainguard).

For details, see [Container Images and Docker](#10.3).

Sources: [.github/workflows/image-build.yml:1-7]()

---

## Testing Infrastructure
The testing infrastructure combines cargo unit/integration tests with script-based suites (`scripts/run_all_tests.sh`) and WSL2 development workflows (`scripts/wsl-dev.sh`).

For details, see [Testing Infrastructure](#10.4).

Sources: [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35](), [Makefile:9-66]()

---

## Local Development and Build Targets

Local orchestration is driven by `Makefile` targets and development scripts:

| Target / Script | Description |
| :--- | :--- |
| `make build` | Builds the core library (`nono`) and CLI (`nono-cli`) [Makefile:19-25]() |
| `make test` | Runs all workspace tests using `cargo test --workspace` [Makefile:50-54]() |
| `make check` | Runs `clippy` linter and format verification [Makefile:90-103]() |
| `scripts/run_all_tests.sh` | Orchestrates parallel execution of shell integration test suites [scripts/run_all_tests.sh:1-45]() |
| `scripts/wsl-dev.sh` | Syncs Windows checkouts to WSL2, builds, and runs WSL2 tests [scripts/wsl-dev.sh:1-35]() |

Sources: [Makefile:1-115](), [scripts/run_all_tests.sh:1-45](), [scripts/wsl-dev.sh:1-35]()

---

