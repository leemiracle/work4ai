<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 14 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/model-catalog.yml](.github/workflows/model-catalog.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [controller/.custom-gcl.yml](controller/.custom-gcl.yml)
- [controller/Makefile](controller/Makefile)
- [controller/hack/utils/oss_compliance/osa_provided.md](controller/hack/utils/oss_compliance/osa_provided.md)
- [controller/test/setup/setup-kind-ci.sh](controller/test/setup/setup-kind-ci.sh)
- [crates/agentgateway/src/proxy/admission.rs](crates/agentgateway/src/proxy/admission.rs)
- [crates/cel-fork/cel/src/parser/parser.rs](crates/cel-fork/cel/src/parser/parser.rs)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tools/go.mod](tools/go.mod)
- [tools/go.sum](tools/go.sum)

</details>



This page serves as the parent guide for the AgentGateway development ecosystem. It outlines the overall development setup, build orchestration, testing frameworks, contribution workflows, configuration migration systems, and CI/CD pipelines.

For detailed information on specific development topics, refer to the following child sections:
- **Workspace Structure**: Cargo layout, Go modules, and polyglot architecture. See [Workspace Structure](#14.1).
- **Build System and Tools**: `Makefile` targets, build features, code generation, and developer tools. See [Build System and Tools](#14.2).
- **CI/CD Pipeline**: GitHub Actions workflows, multi-platform container builds, and code signing. See [CI/CD Pipeline](#14.3).
- **Testing Framework**: Unit, integration, E2E, fuzz, and conformance test suites. See [Testing Framework](#14.4).
- **Contributing Guidelines**: Contribution workflows, coding standards, linting, and design specs. See [Contributing Guidelines](#14.5).
- **Config Import and Migration**: External configuration importers and migration handlers. See [Config Import and Migration](#14.6).

---

## High-Level Development Architecture

The development architecture spans multiple runtimes, including a Rust-based data plane workspace, a Go-based Kubernetes controller workspace, a Node/pnpm web UI dashboard, and toolchain configurations defined by `rust-toolchain.toml` [rust-toolchain.toml:1-3]() and `go.mod` [go.mod:1-69]().

### Development Architecture to Code Entities

```mermaid
%% Development Architecture to Code Entities
graph TB
    subgraph "NaturalLanguageSpace"
        Developer["DeveloperWorkspace"]
        BuildSystem["BuildAndOrchestration"]
        Validation["TestingAndQuality"]
    end

    subgraph "CodeEntitySpace"
        CargoToml["Cargo.toml"]
        GoMod["go.mod"]
        RustToolchain["rust-toolchain.toml"]
        MakeFile["Makefile"]
        WorkflowCI[".github/workflows/pull_request.yml"]
        DockerBuild["Dockerfile"]
    end

    Developer --> RustToolchain
    Developer --> GoMod
    BuildSystem --> MakeFile
    BuildSystem --> CargoToml
    BuildSystem --> DockerBuild
    Validation --> WorkflowCI
```
Sources: [rust-toolchain.toml:1-3](), [go.mod:1-69](), [Makefile:1-158](), [.github/workflows/pull_request.yml:1-189](), [Dockerfile:1-113]()

---

## 14.1 Workspace Structure

The AgentGateway codebase utilizes a multi-crate Cargo workspace in Rust and a Go module structure for the Kubernetes controller and tools. The Rust side is divided into focused crates under the `crates/` directory, while Go modules (`go.mod`) manage controller logic, CRD generation, and integration tests [go.mod:1-69]().

For detailed crate boundaries, module organization, and polyglot architecture patterns, see [Workspace Structure](#14.1).

Sources: [go.mod:1-69]()

---

## 14.2 Build System and Tools

Build tasks, code generation, compilation workflows, and container packaging are managed via the top-level `Makefile`, `Cargo.toml` feature flags, and multi-stage `Dockerfile` definitions [Makefile:67-158](), [Dockerfile:1-113](). Key targets handle embedding the web UI (`ui`), compiling release binaries, running linters (`lint`, `clippy`), and running config validations [Makefile:67-158]().

For details on Makefile targets, cross-compilation parameters, and container workflows, see [Build System and Tools](#14.2).

### Build and Container Packaging Flow

```mermaid
%% Build and Container Packaging Flow
graph TB
    subgraph "NaturalLanguageSpace"
        BuildTasks["BuildOrchestration"]
        ContainerPackaging["ContainerPackaging"]
    end

    subgraph "CodeEntitySpace"
        MakeFileTarget["Makefile"]
        DockerFileSpec["Dockerfile"]
        CargoConfig["Cargo.toml"]
        ReleaseWorkflow[".github/workflows/release.yml"]
    end

    BuildTasks --> MakeFileTarget
    BuildTasks --> CargoConfig
    ContainerPackaging --> DockerFileSpec
    ContainerPackaging --> ReleaseWorkflow
```
Sources: [Makefile:67-158](), [Dockerfile:1-113](), [.github/workflows/release.yml:1-203]()

---

## 14.3 CI/CD Pipeline

Automated validation, packaging, multi-architecture container builds, and releases are driven by GitHub Actions workflows (`pull_request.yml`, `release.yml`). These workflows govern pull request checks, proxy and controller test matrices, release artifact publishing, and artifact provenance signatures via `cosign` [.github/workflows/release.yml:1-203](), [.github/workflows/pull_request.yml:1-189]().

For details on workflow configuration, caching strategies, and release signing, see [CI/CD Pipeline](#14.3).

Sources: [.github/workflows/release.yml:1-203](), [.github/workflows/pull_request.yml:1-189]()

---

## 14.4 Testing Framework

Testing spans unit verification, integration test suites, fuzz targets, snapshot/golden test comparisons, and Kubernetes-based end-to-end and conformance test frameworks executed via `make test` or Go test invocations [Makefile:105-110](), [.github/workflows/pull_request.yml:60-61](). The project validates gateway routing, security policies, and controllers using structured test suites.

For deep dives into test harness layout, mock servers, controller test helpers, and conformance suites, see [Testing Framework](#14.4).

Sources: [Makefile:105-110](), [.github/workflows/pull_request.yml:60-61]()

---

## 14.5 Contributing Guidelines

Contributing to AgentGateway requires adhering to established code style guidelines, formatting requirements (`cargo fmt`), strict linting checks (`cargo clippy`, `golangci-lint`), and proper submission protocols via pull requests [Makefile:86-103](), [controller/Makefile:129-135](). Architectural changes and new subsystem proposals must follow design documentation procedures.

For contribution prerequisites, lint configurations, and PR requirements, see [Contributing Guidelines](#14.5).

Sources: [Makefile:86-103](), [controller/Makefile:129-135]()

---

## 14.6 Config Import and Migration

To support smooth user adoption and configuration evolution, AgentGateway includes built-in migration handlers and import utilities. These facilities handle parsing external control plane configurations and upgrading legacy local configuration schemas via dedicated CLI commands and validation scripts [Makefile:138-158]().

For implementation details on importer logic, migration CLI commands, and test verification, see [Config Import and Migration](#14.6).

Sources: [Makefile:138-158]()

---

