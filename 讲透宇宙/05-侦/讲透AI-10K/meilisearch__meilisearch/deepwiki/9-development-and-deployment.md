<!-- source: DeepWiki mcp.deepwiki.com · repo meilisearch/meilisearch · page 9 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/check-release.sh](.github/scripts/check-release.sh)
- [.github/scripts/is-latest-release.sh](.github/scripts/is-latest-release.sh)
- [.github/workflows/bench-manual.yml](.github/workflows/bench-manual.yml)
- [.github/workflows/bench-pr.yml](.github/workflows/bench-pr.yml)
- [.github/workflows/bench-push-indexing.yml](.github/workflows/bench-push-indexing.yml)
- [.github/workflows/flaky-tests.yml](.github/workflows/flaky-tests.yml)
- [.github/workflows/fuzzer-indexing.yml](.github/workflows/fuzzer-indexing.yml)
- [.github/workflows/latest-git-tag.yml](.github/workflows/latest-git-tag.yml)
- [.github/workflows/publish-apt-brew-pkg.yml](.github/workflows/publish-apt-brew-pkg.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [.github/workflows/publish-release-assets.yml](.github/workflows/publish-release-assets.yml)
- [.github/workflows/test-suite.yml](.github/workflows/test-suite.yml)
- [.github/workflows/update-cargo-toml-version.yml](.github/workflows/update-cargo-toml-version.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [TESTING.md](TESTING.md)
- [crates/index-scheduler/src/upgrade/mod.rs](crates/index-scheduler/src/upgrade/mod.rs)
- [crates/meilisearch-types/src/versioning.rs](crates/meilisearch-types/src/versioning.rs)
- [documentation/release.md](documentation/release.md)

</details>



This document describes the development workflows, testing strategies, CI/CD pipelines, and deployment procedures for Meilisearch. It covers how code changes flow from pull requests through automated testing and validation to final deployment as Docker images, binaries, and packages.

For detailed information about:
- Project structure and workspace organization, see [Project Structure](#9.1)
- CI/CD pipeline specifics, see [CI/CD Pipeline](#9.2)
- Docker image builds and container signing, see [Docker Deployment](#9.3)
- Testing framework and benchmarking, see [Testing Framework](#9.4)

## Development Workflow Overview

The development workflow begins with pull requests that trigger automated testing and validation. The system enforces code quality through multiple validation stages before code reaches the `main` branch.

### Pull Request Validation Pipeline

```mermaid
graph TB
    subgraph "Pull Request Triggers"
        PR["Pull Request<br/>Created/Updated"]
        Comment["Issue Comment<br/>/bench"]
    end
    
    subgraph "Automated Checks"
        Test["Test Suite<br/>test-suite.yml"]
        Clippy["Code Linting<br/>clippy --deny warnings"]
        Fmt["Code Formatting<br/>rustfmt --check"]
        OpenAPI["OpenAPI Validation<br/>openapi-generator"]
    end
    
    subgraph "Optional Benchmarks"
        BenchPR["Benchmark PR<br/>bench-pr.yml"]
        BenchComp["Benchmark Comparison<br/>critcmp vs main"]
    end
    
    subgraph "Test Matrix"
        Linux["Linux Tests<br/>ubuntu-22.04<br/>ubuntu-22.04-arm"]
        Windows["Windows Tests<br/>windows-2022"]
        MacOS["macOS Tests<br/>macos-14"]
        Enterprise["Enterprise Tests<br/>--features enterprise"]
    end
    
    PR --> Test
    PR --> Clippy
    PR --> Fmt
    PR --> OpenAPI
    Comment --> BenchPR
    
    Test --> Linux
    Test --> Windows
    Test --> MacOS
    Test --> Enterprise
    
    BenchPR --> BenchComp
    
    style PR fill:#f9f9f9
    style Test fill:#f9f9f9
```
**Sources:** [.github/workflows/test-suite.yml:1-46](), [.github/workflows/bench-pr.yml:1-83](), [CONTRIBUTING.md:62-69]()

The test suite runs on multiple platforms and feature combinations:

| Platform | Runner | Feature Variants | Trigger |
|----------|--------|-----------------|---------|
| Linux x64 | `ubuntu-22.04` | `""`, `--features enterprise` | PR, Schedule, Dispatch |
| Linux ARM | `ubuntu-22.04-arm` | `""`, `--features enterprise` | PR, Schedule, Dispatch |
| Windows | `windows-2022` | `""`, `--features enterprise` | PR (not merge group) |
| macOS | `macos-14` | `""`, `--features enterprise` | Schedule, Dispatch |

**Sources:** [.github/workflows/test-suite.yml:17-83]()

## Continuous Integration Architecture

The CI architecture ensures stability through specialized test runs and automated database migration checks.

### Quality Monitoring
- **Flaky Test Detection**: Uses `cargo-flaky` to run tests 100 times in critical crates like `index-scheduler` and `meilisearch`. [.github/workflows/flaky-tests.yml:27-36]()
- **Database Upgrades**: Validates that databases from previous minor versions can be upgraded via `--upgrade-db`. [documentation/release.md:12-12]()
- **Legacy Indexer Testing**: A specific job `test-legacy-indexer` ensures compatibility when `MEILI_EXPERIMENTAL_NO_EDITION_2024_FOR_SETTINGS` is enabled. [.github/workflows/test-suite.yml:140-162]()

### Performance Monitoring
Benchmarks are executed on dedicated `benchmarks` runners. Results are uploaded to a dashboard for comparison against the `main` branch performance. [.github/workflows/bench-pr.yml:16-16](), [.github/workflows/bench-pr.yml:75-79]()

## Release and Deployment Pipeline

Meilisearch follows a weekly release cycle and an automated publication pipeline for binaries, Docker images, and packages.

```mermaid
graph TB
    subgraph "Version Preparation"
        Manual["Manual Trigger<br/>update-cargo-toml-version.yml"]
        UpdateVersion["Update Cargo.toml<br/>sd utility"]
        CargoLock["Update Cargo.lock<br/>cargo build"]
    end
    
    subgraph "Release Tagging"
        Tag["Push Tag<br/>vX.Y.Z"]
        ValidateTag["Validate Release<br/>check-release.sh"]
    end
    
    subgraph "Build & Publish"
        DockerBuild["Docker Build<br/>amd64 + arm64"]
        BinaryBuild["Binary Build<br/>6 Platforms"]
        DebianPkg["Debian Package<br/>cargo-deb"]
        Homebrew["Homebrew Formula<br/>Bump PR"]
    end
    
    subgraph "Publication Targets"
        DockerHub["Docker Hub<br/>getmeili/meilisearch"]
        GitHubRelease["GitHub Release<br/>Assets + OpenAPI"]
        AptRepo["APT Repository<br/>Gemfury"]
    end
    
    Manual --> UpdateVersion
    UpdateVersion --> CargoLock
    Tag --> ValidateTag
    
    ValidateTag --> DockerBuild
    ValidateTag --> BinaryBuild
    ValidateTag --> DebianPkg
    
    DockerBuild --> DockerHub
    BinaryBuild --> GitHubRelease
    DebianPkg --> AptRepo
    ValidateTag --> Homebrew
```
**Sources:** [.github/workflows/update-cargo-toml-version.yml:1-49](), [.github/workflows/publish-docker-images.yml:1-110](), [.github/workflows/publish-release-assets.yml:1-108](), [.github/workflows/publish-apt-brew-pkg.yml:1-62]()

### Release Validation
The `check-release.sh` script ensures that the Git tag matches the version defined in `Cargo.toml` and `Cargo.lock` before publication proceeds. [.github/scripts/check-release.sh:1-42]()

### Docker Tag Strategy
- **Stable**: Pushes `vX.Y.Z`, `vX.Y`, `vX`, and `latest`.
- **Nightly**: Pushes a `nightly` tag daily from the `main` branch.
- **Enterprise**: Builds with `--features enterprise` and pushes to `getmeili/meilisearch-enterprise`.

**Sources:** [.github/workflows/publish-docker-images.yml:64-69](), [.github/workflows/publish-docker-images.yml:32-34]()

## Docker Build Process

The project uses a multi-stage `Dockerfile` to produce small, secure runtime images based on Alpine Linux.

```mermaid
graph LR
    subgraph "Stage: compiler"
        RustAlpine["rust:1.89-alpine3.22"]
        BuildDeps["apk add build-base<br/>openssl-dev"]
        CargoBuild["cargo build --release<br/>meilisearch + meilitool"]
    end
    
    subgraph "Stage: runtime"
        Alpine["alpine:3.22"]
        RuntimeDeps["apk add libgcc tini curl"]
        BinCopy["COPY --from=compiler<br/>/target/release/meilisearch"]
        Entry["ENTRYPOINT [tini, --]<br/>CMD /bin/meilisearch"]
    end
    
    RustAlpine --> BuildDeps
    BuildDeps --> CargoBuild
    CargoBuild --> BinCopy
    Alpine --> RuntimeDeps
    RuntimeDeps --> BinCopy
    BinCopy --> Entry
```
**Sources:** [Dockerfile:1-47]()

### Key Build Metadata
The build process embeds Git metadata into the binary using `vergen` environment variables:
- `VERGEN_GIT_SHA`: `COMMIT_SHA`
- `VERGEN_GIT_COMMIT_TIMESTAMP`: `COMMIT_DATE`
- `VERGEN_GIT_DESCRIBE`: `GIT_TAG`

**Sources:** [Dockerfile:8-12]()

## Testing Framework

Meilisearch employs a layered testing strategy to ensure reliability across different components.

- **Unit and Integration Tests**: Standard Rust tests triggered via `cargo test`. [CONTRIBUTING.md:64-66]()
- **Snapshot Testing**: Uses `insta` for managing expected outputs. The codebase provides custom macros to store snapshot hashes rather than full text to keep the repository size manageable. [CONTRIBUTING.md:92-105]()
- **Ollama Integration**: Tests vector search capabilities by pulling `nomic-embed-text` and `all-minilm` models into a local Ollama instance during CI. [.github/workflows/test-suite.yml:105-139]()
- **OpenAPI Validation**: Ensures the `meilisearch-openapi.json` generated by the `openapi-generator` crate remains accurate. [.github/workflows/publish-release-assets.yml:109-131]()

For details, see [Testing Framework](#9.4).

---

