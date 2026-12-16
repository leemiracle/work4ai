<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 8 CI/CD and Automation · fetched 2026-11-19 -->

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [examples/text_embed_cache_bench.rs](examples/text_embed_cache_bench.rs)
- [examples/text_embedding.rs](examples/text_embedding.rs)
- [src/types/embedding.rs](src/types/embedding.rs)
- [tests/crash_recovery.rs](tests/crash_recovery.rs)
- [tests/doctor_recovery.rs](tests/doctor_recovery.rs)

</details>



This document covers the continuous integration and continuous deployment infrastructure for Memvid, including GitHub Actions workflows, Docker image builds, multi-platform testing, and release automation. For information about the build system and local development setup, see [Development Guide](#7) and [Build System and Makefile](#7.2). For Docker usage and deployment, see [Docker Usage](#6).

## Overview

Memvid's CI/CD pipeline ensures code quality and reliability through automated testing on multiple platforms, static analysis, and streamlined release processes. The system uses GitHub Actions for orchestration and produces both Rust artifacts and Docker images for the CLI tool.

**Key Components:**
- Multi-platform CI testing (Ubuntu, macOS, Windows)
- Automated Docker image builds with multi-architecture support
- Cargo caching and Docker layer caching for performance
- Static analysis with Clippy and rustfmt
- Tag-based release automation

---

## Continuous Integration Workflow

This section provides a high-level overview of the continuous integration workflow. For detailed information on the GitHub Actions CI workflow, including multi-platform testing, formatting checks, and Clippy linting, see [Continuous Integration Workflow](#8.1).

### Workflow Structure

The CI workflow defined in `.github/workflows/ci.yml` runs on every push to `main` and on all pull requests. It consists of two parallel jobs: `test` and `lint`.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull Request"]
    end
    
    subgraph "CI Workflow"
        Checkout["actions/checkout@v6.0.1"]
        
        subgraph "Test Job (Matrix)"
            TestUbuntu["Test: ubuntu-latest"]
            TestMacOS["Test: macos-latest"]
            TestWindows["Test: windows-latest"]
            
            TestUbuntu --> CargoTest1["cargo test --verbose"]
            TestMacOS --> CargoTest2["cargo test --verbose"]
            TestWindows --> CargoTest3["cargo test --verbose --test-threads=1"]
        end
        
        subgraph "Lint Job"
            LintSetup["Install rustfmt + clippy"]
            CargoFmt["cargo fmt --all -- --check"]
            CargoClippy["cargo clippy -- -D warnings -A clippy::non_std_lazy_statics"]
        end
    end
    
    PushMain --> Checkout
    PullRequest --> Checkout
    
    Checkout --> TestUbuntu
    Checkout --> TestMacOS
    Checkout --> TestWindows
    Checkout --> LintSetup
    
    LintSetup --> CargoFmt
    CargoFmt --> CargoClippy
```

Sources: [.github/workflows/ci.yml:1-64]()

### Matrix Testing Strategy

The test job uses a matrix strategy to run tests across three operating systems simultaneously:

| Platform | OS Version | Rust Toolchain | Special Flags |
|----------|-----------|----------------|---------------|
| Ubuntu | ubuntu-latest | stable | None |
| macOS | macos-latest | stable | None |
| Windows | windows-latest | stable | `--test-threads=1` |

The Windows platform uses `--test-threads=1` to serialize test execution, which prevents file locking conflicts that occur with parallel tests due to Windows' stricter file locking semantics [.github/workflows/ci.yml:45]().

**Platform-Specific Considerations:**

Some tests are explicitly disabled on Windows due to file locking constraints. For example, the `doctor_recovers_from_corrupted_commit_footer_single_commit` test uses the conditional compilation directive:

```rust
#[cfg(not(target_os = "windows"))]
```

This is necessary because Windows file locking prevents proper corruption simulation required for testing crash recovery mechanisms [tests/crash_recovery.rs:7]().

Sources: [.github/workflows/ci.yml:14-45](), [tests/crash_recovery.rs:1-62]()

### Caching Strategy

The workflow implements aggressive caching to reduce build times:

```mermaid
graph LR
    subgraph "Cache Key Generation"
        OS["runner.os"]
        CargoToml["Cargo.toml hash"]
        CacheKey["Cache Key:<br/>$OS-cargo-$HASH"]
    end
    
    subgraph "Cached Paths"
        CargoBin["~/.cargo/bin/"]
        RegistryIndex["~/.cargo/registry/index/"]
        RegistryCache["~/.cargo/registry/cache/"]
        GitDB["~/.cargo/git/db/"]
        Target["target/"]
    end
    
    OS --> CacheKey
    CargoToml --> CacheKey
    
    CacheKey --> CargoBin
    CacheKey --> RegistryIndex
    CacheKey --> RegistryCache
    CacheKey --> GitDB
    CacheKey --> Target
```

The cache uses `actions/cache@v5.0.1` with a composite key based on the OS and `Cargo.toml` hash. This ensures that dependency changes trigger cache invalidation while preserving builds across unchanged dependency trees [.github/workflows/ci.yml:30-39]().

Sources: [.github/workflows/ci.yml:30-39]()

### Static Analysis

The `lint` job performs two checks:

1. **Format Checking:** Runs `cargo fmt --all -- --check` to ensure code follows Rust formatting conventions [.github/workflows/ci.yml:60]()

2. **Clippy Linting:** Runs `cargo clippy -- -D warnings -A clippy::non_std_lazy_statics` which:
   - Treats all clippy warnings as errors (`-D warnings`)
   - Allows the `non_std_lazy_statics` pattern (`-A clippy::non_std_lazy_statics`), which is used for lazy static initialization in the codebase [.github/workflows/ci.yml:63]()

Sources: [.github/workflows/ci.yml:47-64]()

### Environment Configuration

The workflow sets global environment variables for all jobs:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CARGO_TERM_COLOR` | `always` | Enable colored cargo output |
| `RUST_BACKTRACE` | `1` | Show full backtraces on panic |

These variables improve debugging by ensuring full error context is available in CI logs [.github/workflows/ci.yml:9-11]().

Sources: [.github/workflows/ci.yml:9-11]()

---

## Docker Release Pipeline

This section provides a high-level overview of the Docker release pipeline. For detailed information on automated Docker image building, publishing, version tagging, and multi-architecture support, see [Docker Release Pipeline](#8.2).

### Release Workflow

The Docker release workflow in `.github/workflows/docker-release.yml` automates the building and publishing of multi-architecture Docker images for the Memvid CLI.

```mermaid
graph TB
    subgraph "Trigger Conditions"
        TagPush["Git Tag Push<br/>(v*)"]
        ManualDispatch["workflow_dispatch<br/>(Manual Trigger)"]
    end
    
    subgraph "Setup Phase"
        Checkout["actions/checkout@v6.0.1"]
        QEMU["docker/setup-qemu-action@v3.7.0<br/>Enable ARM emulation"]
        Buildx["docker/setup-buildx-action@v3.12.0<br/>Multi-platform builder"]
        Login["docker/login-action@v3.6.0<br/>DOCKERHUB_USERNAME<br/>DOCKERHUB_TOKEN"]
    end
    
    subgraph "Version Extraction"
        ExtractVersion["Extract version from tag<br/>${GITHUB_REF#refs/tags/v}"]
    end
    
    subgraph "Build & Push"
        BuildPush["docker/build-push-action@v6.18.0"]
        
        subgraph "Build Targets"
            AMD64["linux/amd64"]
            ARM64["linux/arm64"]
        end
        
        subgraph "Tag Strategy"
            Latest["memvid/cli:latest"]
            Versioned["memvid/cli:$VERSION"]
        end
        
        subgraph "Cache Strategy"
            CacheFrom["cache-from: type=gha"]
            CacheTo["cache-to: type=gha,mode=max"]
        end
    end
    
    TagPush --> Checkout
    ManualDispatch --> Checkout
    
    Checkout --> QEMU
    QEMU --> Buildx
    Buildx --> Login
    Login --> ExtractVersion
    ExtractVersion --> BuildPush
    
    BuildPush --> AMD64
    BuildPush --> ARM64
    BuildPush --> Latest
    BuildPush --> Versioned
    BuildPush --> CacheFrom
    BuildPush --> CacheTo
```

Sources: [.github/workflows/docker-release.yml:1-51]()

### Trigger Mechanisms

The workflow activates under two conditions:

1. **Tag Push:** Automatically triggers when a tag matching the pattern `v*` is pushed (e.g., `v2.0.131`) [.github/workflows/docker-release.yml:5-6]()
2. **Manual Dispatch:** Can be manually triggered via the GitHub Actions UI using `workflow_dispatch` [.github/workflows/docker-release.yml:7]()

Sources: [.github/workflows/docker-release.yml:3-7]()

### Multi-Architecture Build

The workflow uses QEMU and Docker Buildx to produce images for both `linux/amd64` and `linux/arm64` platforms:

| Step | Action | Purpose |
|------|--------|---------|
| QEMU Setup | `docker/setup-qemu-action@v3.7.0` | Enable ARM64 emulation on x86 runners |
| Buildx Setup | `docker/setup-buildx-action@v3.12.0` | Configure multi-platform builder |
| Build | `docker/build-push-action@v6.18.0` | Build for both platforms simultaneously |

The build action specifies `platforms: linux/amd64,linux/arm64` to create a multi-arch manifest that Docker automatically resolves based on the host architecture [.github/workflows/docker-release.yml:44]().

Sources: [.github/workflows/docker-release.yml:24-28](), [.github/workflows/docker-release.yml:44]()

### Version Tagging Strategy

The workflow extracts the version number from the Git tag and creates two Docker image tags:

```bash
VERSION=${GITHUB_REF#refs/tags/v}  # Extract version from refs/tags/v2.0.131 → 2.0.131
```

Images are published with both tags:
- `memvid/cli:latest` (always points to most recent build)
- `memvid/cli:$VERSION` (immutable version-specific tag, e.g., `memvid/cli:2.0.131`)

This allows users to pin to specific versions or track the latest release [.github/workflows/docker-release.yml:36-48]().

Sources: [.github/workflows/docker-release.yml:36-48]()

### GitHub Actions Cache Integration

The workflow uses GitHub Actions cache for Docker layers to speed up subsequent builds:

```yaml
cache-from: type=gha
cache-to: type=gha,mode=max
```

The `mode=max` setting caches all layers (not just the final image), maximizing cache hit rates across builds [.github/workflows/docker-release.yml:49-50]().

Sources: [.github/workflows/docker-release.yml:49-50]()

### Docker Image Structure

The published Docker image is built from `docker/cli/Dockerfile`:

```mermaid
graph TB
    subgraph "Base Image"
        Ubuntu["ubuntu:24.04"]
    end
    
    subgraph "System Dependencies"
        SysDeps["ca-certificates<br/>curl<br/>libssl3"]
        NodeJS["Node.js 24.x<br/>(from nodesource)"]
    end
    
    subgraph "Application Layer"
        NPM["npm install -g<br/>memvid-cli@latest"]
        Cache["npm cache clean"]
    end
    
    subgraph "Security & Runtime"
        User["useradd -m memvid<br/>(non-root user)"]
        Workdir["/data<br/>(working directory)"]
        Entrypoint["ENTRYPOINT: memvid"]
        DefaultCmd["CMD: --help"]
    end
    
    Ubuntu --> SysDeps
    Ubuntu --> NodeJS
    SysDeps --> NPM
    NodeJS --> NPM
    NPM --> Cache
    Cache --> User
    User --> Workdir
    Workdir --> Entrypoint
    Entrypoint --> DefaultCmd
```

**Key Design Decisions:**

- **Base Image:** Ubuntu 24.04 for stability and wide compatibility [docker/cli/Dockerfile:2]()
- **Node.js 24:** Latest LTS for running the CLI (installed via NodeSource repository) [docker/cli/Dockerfile:16]()
- **Non-root User:** Creates `memvid` user for security best practices [docker/cli/Dockerfile:25-26]()
- **Pinned Version:** The Dockerfile specifies version `2.0.131` in labels but installs `memvid-cli@latest` [docker/cli/Dockerfile:9](), [docker/cli/Dockerfile:21]()
- **Working Directory:** `/data` is set as the default location for `.mv2` files [docker/cli/Dockerfile:29]()

Sources: [docker/cli/Dockerfile:1-34]()

### Docker Ignore Configuration

The `.dockerignore` file prevents unnecessary files from being copied into the Docker build context:

```
node_modules
npm-debug.log
.git
.gitignore
*.md
.env
.DS_Store
```

This reduces build context size and build time, especially by excluding `node_modules` and `.git` directories [docker/cli/.dockerignore:1-8]().

Sources: [docker/cli/.dockerignore:1-8]()

---

## Testing Infrastructure

### Test Categories

Memvid's test suite includes several categories of tests that are executed during CI:

```mermaid
graph TB
    subgraph "Test Execution"
        CargoTest["cargo test --verbose"]
    end
    
    subgraph "Unit Tests"
        EmbedTypes["types::embedding tests<br/>MockProvider"]
        ConfigTests["EmbeddingConfig variants"]
    end
    
    subgraph "Integration Tests"
        CrashRecovery["crash_recovery.rs<br/>doctor_recovers_from_corrupted_commit_footer_single_commit"]
        FileCorruption["Simulated file corruption<br/>Footer corruption scenarios"]
        DoctorSystem["Doctor system validation<br/>DoctorStatus checks"]
    end
    
    subgraph "Example Tests"
        TextEmbed["text_embedding.rs<br/>LocalTextEmbedder usage"]
        CacheBench["text_embed_cache_bench.rs<br/>Cache performance"]
    end
    
    subgraph "Platform Guards"
        WindowsSkip["#[cfg(not(target_os = windows))]<br/>Skip on Windows"]
    end
    
    CargoTest --> UnitTests
    CargoTest --> IntegrationTests
    CargoTest --> ExampleTests
    
    IntegrationTests --> WindowsSkip
```

Sources: [tests/crash_recovery.rs:1-62](), [src/types/embedding.rs:199-318](), [examples/text_embedding.rs:1-179](), [examples/text_embed_cache_bench.rs:1-140]()

### Crash Recovery Testing

The `crash_recovery.rs` test suite validates the robustness of Memvid's crash recovery mechanisms:

**Test: `doctor_recovers_from_corrupted_commit_footer_single_commit`**

This test simulates a crash during commit by:

1. Creating a `.mv2` file and committing data [tests/crash_recovery.rs:13-16]()
2. Manually corrupting the last 16 bytes of the commit footer [tests/crash_recovery.rs:28-29]()
3. Verifying that `open_read_only` fails with `InvalidToc` error [tests/crash_recovery.rs:34-48]()
4. Confirming that exclusive `open` can recover the TOC [tests/crash_recovery.rs:51]()
5. Running `Memvid::doctor` to repair and verify healing [tests/crash_recovery.rs:54-59]()
6. Verifying that `open_read_only` succeeds after repair [tests/crash_recovery.rs:61]()

This test is skipped on Windows due to file locking preventing corruption simulation:

```rust
#[cfg(not(target_os = "windows"))]
```

Sources: [tests/crash_recovery.rs:6-62]()

### Embedding System Testing

Unit tests for the embedding system validate the `EmbeddingProvider` trait and configuration:

**Mock Provider Tests:**
- `test_mock_provider`: Validates trait implementation with a mock [src/types/embedding.rs:228-235]()
- `test_batch_default_impl`: Tests default batch embedding implementation [src/types/embedding.rs:237-244]()
- `test_configs`: Verifies embedding configurations (OpenAI, Nomic, BGE) [src/types/embedding.rs:246-256]()

**Integration Test: `test_local_text_embedder_integration`**

This test validates the `LocalTextEmbedder` implementation:
- Checks `EmbeddingProvider` trait methods (`kind`, `model`, `dimension`, `is_ready`) [src/types/embedding.rs:277-280]()
- Tests single text embedding with normalization validation [src/types/embedding.rs:283-302]()
- Tests batch processing functionality [src/types/embedding.rs:305-316]()

The test gracefully skips if the BGE-small model is not downloaded, printing instructions for model setup [src/types/embedding.rs:268-274]().

Sources: [src/types/embedding.rs:199-318]()

### Example-Based Testing

The `examples/` directory contains runnable examples that serve as both documentation and integration tests:

**`text_embedding.rs`:**
- Demonstrates `LocalTextEmbedder` usage with BGE-small model [examples/text_embedding.rs:52-60]()
- Shows semantic similarity computation with cosine distance [examples/text_embedding.rs:76-88]()
- Illustrates batch processing and search ranking [examples/text_embedding.rs:96-147]()
- Documents model unloading for memory management [examples/text_embedding.rs:149-154]()

**`text_embed_cache_bench.rs`:**
- Benchmarks embedding cache performance [examples/text_embed_cache_bench.rs:54-79]()
- Compares cached vs uncached performance with repeated texts [examples/text_embed_cache_bench.rs:84-105]()
- Reports cache statistics (hits, misses, hit rate) [examples/text_embed_cache_bench.rs:73-79]()

These examples run with feature flags: `cargo run --example text_embedding --features vec` [examples/text_embedding.rs:25]().

Sources: [examples/text_embedding.rs:1-179](), [examples/text_embed_cache_bench.rs:1-140]()

---

## Security and Secrets Management

### Docker Hub Credentials

The Docker release workflow uses GitHub Secrets for authentication:

| Secret Name | Usage | Reference |
|-------------|-------|-----------|
| `DOCKERHUB_USERNAME` | Docker Hub username | [.github/workflows/docker-release.yml:33]() |
| `DOCKERHUB_TOKEN` | Docker Hub access token | [.github/workflows/docker-release.yml:34]() |

These secrets must be configured in the repository settings under Settings → Secrets and variables → Actions.

Sources: [.github/workflows/docker-release.yml:30-34]()

### GitHub Actions Permissions

The Docker release job declares explicit permissions:

```yaml
permissions:
  contents: read
  packages: write
```

This follows the principle of least privilege:
- `contents: read` allows checking out the repository
- `packages: write` allows publishing Docker images (though this example publishes to Docker Hub, not GitHub Packages)

Sources: [.github/workflows/docker-release.yml:16-18]()

---

## Build Artifact Management

### Cargo Build Artifacts

The CI workflow produces the following artifacts during the `test` job:

```mermaid
graph LR
    subgraph "Build Process"
        CargoBuild["cargo build --verbose"]
    end
    
    subgraph "Artifacts"
        Binary["target/debug/memvid<br/>(or .exe on Windows)"]
        Libs["target/debug/*.rlib<br/>(Rust libraries)"]
        Deps["target/debug/deps/*<br/>(Dependencies)"]
    end
    
    subgraph "Test Artifacts"
        TestBins["target/debug/*-*<br/>(Test executables)"]
        TestResults["Test output logs"]
    end
    
    CargoBuild --> Binary
    CargoBuild --> Libs
    CargoBuild --> Deps
    
    CargoTest["cargo test --verbose"] --> TestBins
    CargoTest --> TestResults
```

These artifacts are cached between runs using the cache action but are not published to GitHub Releases (for published releases, see the Docker images).

Sources: [.github/workflows/ci.yml:30-45]()

### Docker Image Distribution

Docker images are published to Docker Hub at `memvid/cli`:

- **Registry:** `docker.io` (Docker Hub) [.github/workflows/docker-release.yml:10]()
- **Image Name:** `memvid/cli` [.github/workflows/docker-release.yml:11]()
- **Architectures:** `linux/amd64`, `linux/arm64` [.github/workflows/docker-release.yml:44]()
- **Tags:** `latest` and version-specific (e.g., `2.0.131`) [.github/workflows/docker-release.yml:46-48]()

Users can pull the image with:
```bash
docker pull memvid/cli:latest
docker pull memvid/cli:2.0.131
```

Sources: [.github/workflows/docker-release.yml:10-48]()

---

## Workflow Dependencies and Actions Versioning

### GitHub Actions Dependencies

All GitHub Actions are pinned to specific SHA hashes for security and reproducibility:

| Action | Version | SHA Hash | Purpose |
|--------|---------|----------|---------|
| `actions/checkout` | v6.0.1 | `8e8c483...` | Repository checkout |
| `actions/cache` | v5.0.1 | `9255dc7...` | Cargo dependency caching |
| `docker/setup-qemu-action` | v3.7.0 | `c7c5346...` | ARM64 emulation |
| `docker/setup-buildx-action` | v3.12.0 | `8d2750c...` | Multi-platform builder |
| `docker/login-action` | v3.6.0 | `5e57cd1...` | Docker Hub login |
| `docker/build-push-action` | v6.18.0 | `2634353...` | Image build and push |

This pinning strategy prevents supply chain attacks by ensuring that the exact action code is used, even if a tag is moved to point to malicious code.

Sources: [.github/workflows/ci.yml:23](), [.github/workflows/ci.yml:31](), [.github/workflows/docker-release.yml:22](), [.github/workflows/docker-release.yml:25](), [.github/workflows/docker-release.yml:28](), [.github/workflows/docker-release.yml:31](), [.github/workflows/docker-release.yml:41]()

### Rust Toolchain Management

The workflows use `dtolnay/rust-toolchain@stable` to install the Rust toolchain [.github/workflows/ci.yml:26](), [.github/workflows/ci.yml:54](). This action automatically installs the latest stable Rust version, ensuring CI always tests against the current stable release.

Sources: [.github/workflows/ci.yml:25-28](), [.github/workflows/ci.yml:53-54]()

---

