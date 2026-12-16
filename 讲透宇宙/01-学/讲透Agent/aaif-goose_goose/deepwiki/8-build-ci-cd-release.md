<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · page 8 Build, CI/CD & Release · fetched 2026-11-13 -->

# Build, CI/CD & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/canary.yml](.github/workflows/canary.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-smoke-test.yml](.github/workflows/pr-smoke-test.yml)
- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-health-dashboard.yml](.github/workflows/update-health-dashboard.yml)
- [Justfile](Justfile)

</details>



This page provides a high-level overview of how Goose is built, tested, and released across multiple platforms. The project combines a Rust workspace for the core agent architecture and CLI, along with an Electron/TypeScript stack for the desktop application. The build system is unified through a `Justfile` task runner [Justfile:1-5](), while GitHub Actions drives the multi-platform CI/CD and release pipelines [.github/workflows/ci.yml:1-15](), [.github/workflows/release.yml:1-11]().

## Build System & Local Development

Goose uses `just` as its primary command runner to abstract complex compilation steps, cross-compilation targets, schema generation, and UI bundling [Justfile:1-155](). Development environments are bootstrapped and pinned via Hermit, ensuring consistent toolchain versions across local machines and CI runners [.github/workflows/ci.yml:45-48]().

Key build responsibilities include:
*   **Rust Compilation**: Building the core `goose` CLI and server binaries via `cargo` [Justfile:24-28]().
*   **UI Integration**: Managing dependencies and building the Electron frontend workspace inside `ui/desktop` [Justfile:87-91]().
*   **Schema & Type Generation**: Automatically validating and generating Model Context Protocol (MCP) schemas and TypeScript bindings from Rust definitions [Justfile:155-166]().

Title: Build Task Mapping to Code Entities

```mermaid
graph TD
    subgraph "TaskRunner"
        JUST["Justfile default"]
    end

    subgraph "BuildTasks"
        JB["release-binary"]
        JC["check-everything"]
        JACPA["check-acp-artifacts"]
        BL["build-lean"]
    end

    subgraph "CodeEntities"
        CARGO["Cargo.toml workspace"]
        CLI_BIN["crates/goose-cli"]
        ACP_SCHEMA["crates/goose/acp-schema.json"]
        ACP_META["crates/goose/acp-meta.json"]
        TS_GEN["ui/goose-acp-client/src/generated/"]
    end

    JUST --> JB
    JUST --> JC
    JUST --> JACPA
    JUST --> BL

    JB --> CARGO
    JB --> CLI_BIN
    JACPA --> ACP_SCHEMA
    JACPA --> ACP_META
    JACPA --> TS_GEN
```
Sources: [Justfile:1-18](), [Justfile:24-28](), [Justfile:155-166]()

For details on the Hermit toolchain, Nix configurations, devcontainer setups, and contributor workflows, see **[Local Development & Justfile](#8.1)**.

## CI/CD Workflows & Release Pipeline

The project relies on an extensive suite of GitHub Actions workflows to maintain code quality, verify security advisories, run integration smoke tests, and produce production-ready desktop bundles and container images [.github/workflows/ci.yml:1-15](), [.github/workflows/release.yml:1-120](), [.github/workflows/publish-docker.yml:1-20]().

Continuous integration validates code formatting [.github/workflows/ci.yml:69-84](), runs Rust unit/integration suites [.github/workflows/ci.yml:85-110](), checks Wasm compilation targets [.github/workflows/ci.yml:134-163](), and runs cargo-deny [sources: .github/workflows/cargo-deny.yml:1-30]() and OpenSSF Scorecard analyses [.github/workflows/scorecard.yml:1-40](). Release pipelines handle multi-platform desktop packaging (macOS, Windows, Linux), binary signing, SLSA build provenance attestations, and automatic publishing to container registries (GHCR) [.github/workflows/release.yml:1-120](), [.github/workflows/publish-docker.yml:55-72]().

Title: CI Workflow Entity Map

```mermaid
graph LR
    subgraph "WorkflowFiles"
        CI_WF[".github/workflows/ci.yml"]
        REL_WF[".github/workflows/release.yml"]
        CAN_WF[".github/workflows/canary.yml"]
        DOC_WF[".github/workflows/publish-docker.yml"]
        DENY_WF[".github/workflows/cargo-deny.yml"]
    end

    subgraph "WorkflowJobs"
        RUST_TEST["rust-build-and-test"]
        LEAN_BUILD["rust-build-lean"]
        BUNDLE_WIN["bundle-windows"]
        BUNDLE_MAC["bundle-macos-arm64"]
        DOCKER_PUB["docker"]
        DENY_CHECK["deny"]
    end

    CI_WF --> RUST_TEST
    CI_WF --> LEAN_BUILD
    REL_WF --> BUNDLE_WIN
    REL_WF --> BUNDLE_MAC
    CAN_WF --> BUNDLE_WIN
    DOC_WF --> DOCKER_PUB
    DENY_WF --> DENY_CHECK
```
Sources: [.github/workflows/ci.yml:85-133](), [.github/workflows/release.yml:53-94](), [.github/workflows/canary.yml:104-128](), [.github/workflows/publish-docker.yml:22-66](), [.github/workflows/cargo-deny.yml:18-29]()

For details on release orchestration, multi-platform bundling, Electron Forge configurations, container publishing, and self-update manifests, see **[CI/CD Workflows & Release Pipeline](#8.2)**.

---

