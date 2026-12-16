<!-- source: DeepWiki mcp.deepwiki.com · repo gleam-lang/gleam · page 8 CI/CD and Release · fetched 2026-11-17 -->

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/build-container/action.yml](.github/actions/build-container/action.yml)
- [.github/actions/build-release/action.yml](.github/actions/build-release/action.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-containers.yaml](.github/workflows/release-containers.yaml)
- [.github/workflows/release-nightly.yaml](.github/workflows/release-nightly.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [compiler-cli/src/new.rs](compiler-cli/src/new.rs)
- [compiler-cli/src/new/tests.rs](compiler-cli/src/new/tests.rs)
- [containers/elixir-alpine.dockerfile](containers/elixir-alpine.dockerfile)
- [containers/elixir-slim.dockerfile](containers/elixir-slim.dockerfile)
- [containers/elixir.dockerfile](containers/elixir.dockerfile)
- [containers/erlang-alpine.dockerfile](containers/erlang-alpine.dockerfile)
- [containers/erlang-slim.dockerfile](containers/erlang-slim.dockerfile)
- [containers/erlang.dockerfile](containers/erlang.dockerfile)
- [containers/node-alpine.dockerfile](containers/node-alpine.dockerfile)
- [containers/node-slim.dockerfile](containers/node-slim.dockerfile)
- [containers/node.dockerfile](containers/node.dockerfile)
- [containers/scratch.dockerfile](containers/scratch.dockerfile)
- [licence-bundler/.gitignore](licence-bundler/.gitignore)
- [licence-bundler/README.md](licence-bundler/README.md)
- [licence-bundler/gleam.toml](licence-bundler/gleam.toml)
- [licence-bundler/manifest.toml](licence-bundler/manifest.toml)
- [licence-bundler/src/licence_bundler.gleam](licence-bundler/src/licence_bundler.gleam)
- [licence-bundler/test/licence_bundler_test.gleam](licence-bundler/test/licence_bundler_test.gleam)

</details>



This document provides an overview of the continuous integration, testing, release pipeline, and distribution infrastructure for the Gleam compiler. It covers the GitHub Actions workflows that validate pull requests, build release binaries, generate security artifacts, and publish container images.

For detailed information about specific aspects, see:
- [Continuous Integration](#8.1) for CI matrix testing and validation
- [Release Pipeline](#8.2) for binary builds, code signing, and SBoM generation
- [Container Images](#8.3) for multi-platform Docker image builds

## Workflow Architecture

The Gleam repository uses four primary GitHub Actions workflows that orchestrate testing, building, and distribution:

Title: Gleam CI/CD Workflow Orchestration
```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(ci.yaml)"]
        MainPush["Push to main<br/>(ci.yaml)"]
        TagPush["Version Tag v*<br/>(release.yaml)"]
        Schedule["Daily at 00:45 UTC<br/>(release-nightly.yaml)"]
        Published["Release Published<br/>(release-containers.yaml)"]
    end
    
    subgraph "Workflows"
        CI[".github/workflows/ci.yaml<br/>Test & Validate"]
        Release[".github/workflows/release.yaml<br/>Build Tagged Release"]
        Nightly[".github/workflows/release-nightly.yaml<br/>Build Nightly Release"]
        Containers[".github/workflows/release-containers.yaml<br/>Publish Containers"]
    end
    
    subgraph "Shared Actions"
        BuildRelease[".github/actions/build-release<br/>Build & Sign Binaries"]
        BuildContainer[".github/actions/build-container<br/>Build Docker Images"]
    end
    
    subgraph "Outputs"
        Artifacts["GitHub Artifacts<br/>Test Results"]
        GHRelease["GitHub Releases<br/>Binary Archives"]
        GHCR["ghcr.io/gleam-lang<br/>Container Registry"]
    end
    
    PR --> CI
    MainPush --> CI
    TagPush --> Release
    Schedule --> Nightly
    Published --> Containers
    
    CI --> Artifacts
    
    Release --> BuildRelease
    Nightly --> BuildRelease
    
    BuildRelease --> GHRelease
    
    Nightly --> BuildContainer
    Containers --> BuildContainer
    
    BuildContainer --> GHCR
```

**Sources:** [.github/workflows/ci.yaml:1-10](), [.github/workflows/release.yaml:1-5](), [.github/workflows/release-nightly.yaml:1-6](), [.github/workflows/release-containers.yaml:1-5]()

## Build Matrix and Targets

The CI and release pipelines test and build for multiple platforms and architectures. The matrix is defined across `ci.yaml` and `release.yaml` workflows:

| Target | Operating System | Architecture | Cargo Tool | Integration Tests |
|--------|-----------------|--------------|------------|-------------------|
| `x86_64-unknown-linux-gnu` | ubuntu-latest | x86-64 | cargo | ✓ |
| `x86_64-unknown-linux-musl` | ubuntu-latest | x86-64 | cross | ✓ |
| `aarch64-unknown-linux-gnu` | ubuntu-latest | aarch64 | cross | ✗ (cross-compile) |
| `aarch64-unknown-linux-musl` | ubuntu-latest | aarch64 | cross | ✗ (cross-compile) |
| `x86_64-apple-darwin` | macos-15-intel | x86_64 | cargo | ✓ |
| `aarch64-apple-darwin` | macos-latest | arm64 | cargo | ✓ |
| `x86_64-pc-windows-msvc` | windows-2022 | x86-64 | cargo | ✓ |
| `aarch64-pc-windows-msvc` | windows-11-arm | arm64 | cargo | ✗ |
| `wasm32-unknown-unknown` | ubuntu-latest | wasm | wasm-pack | N/A |

**Runtime Environment Versions:**
- Erlang/OTP: 29 [[.github/workflows/ci.yaml:103-103]()]
- Elixir: 1.19 [[.github/workflows/ci.yaml:104-104]()]
- Rebar3: 3 [[.github/workflows/ci.yaml:105-105]()]
- Node.js: 25 [[.github/workflows/ci.yaml:110-110]()]
- Deno: 2.2 [[.github/workflows/ci.yaml:115-115]()]
- Bun: 1.2 [[.github/workflows/ci.yaml:120-120]()]

**Sources:** [.github/workflows/ci.yaml:28-79](), [.github/workflows/release.yaml:23-59]()

## Test Coverage

The CI workflow executes multiple categories of tests to ensure correctness across platforms and targets:

Title: CI Test Execution Flow
```mermaid
graph LR
    subgraph "Unit Tests"
        CargoTest["cargo test --workspace<br/>Rust unit tests"]
    end
    
    subgraph "Integration Tests"
        ProjectErlang["test/project_erlang/<br/>Erlang target"]
        ProjectJS["test/project_javascript/<br/>JavaScript target"]
        Export["gleam export<br/>erlang-shipment,<br/>package-interface"]
    end
    
    subgraph "Language Tests"
        LangErlang["test/language/<br/>Erlang runtime"]
        LangNode["test/language/<br/>Node.js runtime"]
        LangDeno["test/language/<br/>Deno runtime"]
        LangBun["test/language/<br/>Bun runtime"]
    end
    
    Matrix["Test Matrix<br/>7 platforms"] --> CargoTest
    Matrix --> ProjectErlang
    Matrix --> LangErlang
    
    ProjectErlang --> Export
    LangErlang --> LangNode
    LangErlang --> LangDeno
    LangErlang --> LangBun
```

**Sources:** [.github/workflows/ci.yaml:152-168](), [.github/workflows/ci.yaml:169-212]()

## Release Artifact Generation

When a version tag (e.g., `v1.0.0`) is pushed, the release pipeline generates multiple artifacts for distribution:

Title: Release Artifact Production Pipeline
```mermaid
graph TB
    subgraph "Build Process"
        Source["Source Code<br/>git tag v*"]
        Compile["cargo build --release<br/>or wasm-pack build"]
        Sign["Windows Code Signing<br/>azure/trusted-signing-action"]
        Archive["Create Archive<br/>7z or tar"]
    end
    
    subgraph "Security Artifacts"
        SBoM["Software Bill of Materials<br/>cargo-sbom install"]
        Hashes["Checksums<br/>sha256sum / sha512sum"]
        Provenance["SLSA Provenance<br/>github/attestation-action"]
    end
    
    subgraph "Distribution"
        GHRelease["GitHub Release<br/>gh release create"]
        Assets["Release Assets<br/>Per-platform archives"]
    end
    
    Source --> Compile
    Compile --> Sign
    Sign --> Archive
    
    Archive --> SBoM
    Archive --> Hashes
    Archive --> Provenance
    
    Archive --> Assets
    SBoM --> Assets
    Hashes --> Assets
    Provenance --> Assets
    
    Assets --> GHRelease
```

**Sources:** [.github/actions/build-release/action.yml:60-155](), [.github/workflows/release.yaml:94-116]()

## Security and Supply Chain Features

The release pipeline implements several security best practices:

### Windows Code Signing

Windows binaries are signed using Azure Trusted Signing to establish authenticity [[.github/actions/build-release/action.yml:109-118]()]:

The signing process uses federated OIDC credentials via `azure/login` [[.github/actions/build-release/action.yml:122-128]()] and the `azure/artifact-signing-action` [[.github/actions/build-release/action.yml:129-141]()] to sign `gleam.exe` [[.github/actions/build-release/action.yml:136-136]()].

### Software Bill of Materials (SBoM)

SBoM formats (SPDX and CycloneDX) are generated using `cargo install cargo-sbom@~0.9.1` [[.github/actions/build-release/action.yml:65-69]()]. These files are included in the release outputs [[.github/actions/build-release/action.yml:51-52]()].

### SLSA Provenance Attestation

SLSA provenance and attestations are generated during the release process [[.github/workflows/release.yaml:19-21]()] and nightly builds [[.github/workflows/release-nightly.yaml:51-52]()]. This cryptographically links the binary to the source repository and build environment.

## Nightly Builds

The nightly workflow runs daily via cron schedule [[.github/workflows/release-nightly.yaml:6-6]()]. It includes logic to skip runs if no commits occurred in the last 24 hours [[.github/workflows/release-nightly.yaml:32-36]()].

The script `./bin/add-nightly-suffix-to-versions.sh` is used to update version strings before building [[.github/workflows/release-nightly.yaml:100-102]()].

**Sources:** [.github/workflows/release-nightly.yaml:1-133]()

## Container Image Distribution

Container images are built for 10 different base images [[.github/workflows/release-containers.yaml:20-30]()]:

| Base Image | Purpose |
|------------|----------|
| `scratch` | Minimal static binary [[.github/workflows/release-containers.yaml:21-21]()] |
| `erlang` | Default BEAM runtime [[.github/workflows/release-containers.yaml:22-22]()] |
| `node` | JavaScript runtime [[.github/workflows/release-containers.yaml:28-28]()] |
| `elixir` | Elixir interoperability [[.github/workflows/release-containers.yaml:25-25]()] |

All images support multi-platform builds (amd64/arm64) using `docker/build-push-action` [[.github/actions/build-container/action.yml:75-80]()].

**Sources:** [.github/workflows/release-containers.yaml:1-45](), [.github/actions/build-container/action.yml:1-114]()

## Generated Project CI

When users run `gleam new` [[compiler-cli/src/new.rs:248-251]()], the CLI generates a basic GitHub Actions workflow at `.github/workflows/test.yml` [[compiler-cli/src/new.rs:75-75]()].

Title: Generated Project CI Template
```mermaid
graph TD
    Start["on: push/pull_request"] --> Checkout["actions/checkout@v7"]
    Checkout --> SetupBEAM["erlef/setup-beam@v1"]
    SetupBEAM --> Deps["gleam deps download"]
    Deps --> Test["gleam test"]
    Test --> Format["gleam format --check src test"]
```

The template uses fixed versions for Erlang and Gleam based on compiler constants:
- `ERLANG_OTP_VERSION`: "29" [[compiler-cli/src/new.rs:23-23]()]
- `REBAR3_VERSION`: "3" [[compiler-cli/src/new.rs:24-24]()]
- `ELIXIR_VERSION`: "1" [[compiler-cli/src/new.rs:25-25]()]

**Sources:** [compiler-cli/src/new.rs:150-175](), [compiler-cli/src/new/tests.rs:33-33]()

---

