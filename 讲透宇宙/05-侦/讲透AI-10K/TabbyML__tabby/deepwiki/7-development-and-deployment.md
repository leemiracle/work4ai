<!-- source: DeepWiki mcp.deepwiki.com · repo TabbyML/tabby · page 7 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autofix-rust.yml](.github/workflows/autofix-rust.yml)
- [.github/workflows/bloat.yml](.github/workflows/bloat.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-rust.yml](.github/workflows/test-rust.yml)
- [ci/package-from-upstream.sh](ci/package-from-upstream.sh)
- [ci/prepare_build_environment.sh](ci/prepare_build_environment.sh)

</details>



This document provides an overview of Tabby's development workflows, CI/CD pipelines, and deployment options. It covers local development setup, the continuous integration testing and build processes, and high-level deployment strategies.

For detailed information about the binary build and release process across multiple platforms, see [Build and Release Pipeline](#7.1). For Docker-specific deployment configurations and container builds, see [Docker Deployment](#7.2). For documentation website management, see [Documentation Website](#7.3).

## Development Workflow

Tabby uses a Rust workspace structure with support for multiple build configurations targeting CPU, CUDA, ROCm, and Vulkan backends. Development requires the Rust toolchain (version 1.82.0), system dependencies, and optional GPU toolkits for accelerated builds.

### Local Development Setup

**Development Environment Setup**

```mermaid
graph TB
    subgraph "Repository Setup"
        Clone["git clone --recurse-submodules<br/>github.com/TabbyML/tabby"]
        Submodules["llama.cpp submodule<br/>crates/llama-cpp-server/llama.cpp"]
    end
    
    subgraph "System Dependencies"
        PrepareScript["ci/prepare_build_environment.sh"]
        Linux["apt-get install protobuf-compiler<br/>libopenblas-dev sqlite3 graphviz<br/>libcurl4-openssl-dev"]
        MacOS["brew install protobuf"]
        Mailpit["mailpit for email testing"]
    end
    
    subgraph "Rust Environment"
        RustToolchain["rustup toolchain install 1.82.0"]
        Components["clippy, rustfmt components"]
        Sccache["sccache for build caching"]
    end
    
    subgraph "Build and Test"
        CargoBuild["cargo build --release<br/>--package tabby"]
        CargoTest["cargo test --bin tabby --lib"]
        CargoDoc["cargo test --doc"]
    end
    
    Clone --> Submodules
    Submodules --> PrepareScript
    PrepareScript --> Linux
    PrepareScript --> MacOS
    PrepareScript --> Mailpit
    
    Linux --> RustToolchain
    MacOS --> RustToolchain
    RustToolchain --> Components
    Components --> Sccache
    
    Sccache --> CargoBuild
    CargoBuild --> CargoTest
    CargoTest --> CargoDoc
```

**Sources:** [ci/prepare_build_environment.sh:1-46](), [.github/workflows/test-rust.yml:30-76](), [.github/workflows/release.yml:24]()

The `ci/prepare_build_environment.sh` script handles platform-specific dependency installation. On Linux with `apt-get`, it installs protobuf-compiler, libopenblas-dev, sqlite3, graphviz, and libcurl4-openssl-dev. On macOS, it uses Homebrew to install protobuf. Both platforms install mailpit for email testing during development.

### Build Configurations and Features

**Tabby Build Matrix**

```mermaid
graph LR
    subgraph "Cargo Workspace"
        TabbyPackage["tabby package<br/>crates/tabby"]
        LlamaCppServer["llama-cpp-server package<br/>crates/llama-cpp-server"]
    end
    
    subgraph "Build Features"
        DefaultFeatures["default features<br/>includes ee edition"]
        NoDef["--no-default-features"]
        ProdFeature["prod feature<br/>production optimizations"]
        StaticSSL["static-ssl feature<br/>static OpenSSL linking"]
        CudaFeature["cuda feature<br/>NVIDIA acceleration"]
        RocmFeature["rocm feature<br/>AMD acceleration"]
        VulkanFeature["vulkan feature<br/>cross-platform GPU"]
        BinaryFeature["binary feature<br/>llama-server standalone"]
    end
    
    subgraph "Build Outputs"
        TabbyBin["target/release/tabby"]
        LlamaServerBin["target/release/llama-server"]
    end
    
    TabbyPackage --> NoDef
    TabbyPackage --> DefaultFeatures
    NoDef --> ProdFeature
    NoDef --> StaticSSL
    DefaultFeatures --> ProdFeature
    
    LlamaCppServer --> BinaryFeature
    BinaryFeature --> CudaFeature
    BinaryFeature --> RocmFeature
    BinaryFeature --> VulkanFeature
    
    TabbyPackage --> TabbyBin
    LlamaCppServer --> LlamaServerBin
```

**Sources:** [.github/workflows/release.yml:138-148](), [.github/workflows/release.yml:40-50]()

| Build Configuration | Features | Purpose |
|---------------------|----------|---------|
| Community Edition | `--no-default-features --features prod` | Tabby without enterprise features |
| Enterprise Edition | `--features prod` | Full Tabby with GraphQL, auth, thread management |
| Static Linux | `--no-default-features --features static-ssl,prod` | Linux binary with static OpenSSL |
| llama-server CPU | `--features binary` | Standalone inference server |
| llama-server CUDA | `--features binary,cuda` | CUDA-accelerated inference |

**Sources:** [.github/workflows/release.yml:138-148](), [.github/workflows/release.yml:40-50]()

## CI/CD Pipeline Overview

Tabby's CI/CD pipeline uses GitHub Actions with five main workflows: testing (`test-rust.yml`), code quality (`autofix-rust.yml`), binary size monitoring (`bloat.yml`), release builds (`release.yml`), and Docker images (`docker.yml`). The workflows run on pull requests, main branch commits, and version tag pushes.

### GitHub Actions Workflows

**CI/CD Workflow Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request to main"]
        MainPush["Push to main"]
        TagPush["Push tag v* or nightly"]
        Schedule["Scheduled cron"]
    end
    
    subgraph "Quality Gates"
        TestRust["test-rust.yml<br/>cargo test --bin tabby --lib<br/>cargo test --doc"]
        Autofix["autofix-rust.yml<br/>cargo fmt<br/>cargo clippy<br/>cargo machete"]
        Bloat["bloat.yml<br/>cargo-bloat-action<br/>binary size analysis"]
    end
    
    subgraph "Build and Release"
        ReleaseYml["release.yml<br/>release-llama-server-binary<br/>release-binary<br/>package-from-upstream"]
        DockerYml["docker.yml<br/>docker-build job<br/>CUDA and ROCm variants"]
    end
    
    subgraph "Build Caching"
        Sccache["sccache-action<br/>SCCACHE_GHA_ENABLED=true"]
        CargoCache["actions/cache<br/>~/.cargo/registry<br/>~/.cargo/git"]
    end
    
    subgraph "Artifacts"
        Binaries["Release binaries<br/>tabby_*<br/>llama-server_*"]
        Packages["Distribution packages<br/>.zip, .tar.gz"]
        DockerImages["Docker images<br/>tabbyml/tabby"]
    end
    
    PR --> TestRust
    PR --> Autofix
    PR --> Bloat
    
    MainPush --> Bloat
    
    TagPush --> ReleaseYml
    TagPush --> DockerYml
    Schedule --> DockerYml
    
    TestRust --> Sccache
    Autofix --> Sccache
    ReleaseYml --> Sccache
    
    Sccache --> CargoCache
    
    ReleaseYml --> Binaries
    Binaries --> Packages
    DockerYml --> DockerImages
```

**Sources:** [.github/workflows/test-rust.yml:1-124](), [.github/workflows/autofix-rust.yml:1-70](), [.github/workflows/bloat.yml:1-65](), [.github/workflows/release.yml:1-336]()

### Test and Quality Workflows

**test-rust.yml Workflow**

The test workflow runs on pull requests affecting Rust code paths. It executes three test suites:

1. **Doc tests**: `cargo test --doc` validates code examples in documentation
2. **Community build tests**: `cargo test --bin tabby --no-default-features` ensures the non-enterprise build compiles
3. **Full unit tests**: `cargo test --bin tabby --lib` runs all unit tests

The workflow also generates code coverage using `cargo-llvm-cov` and uploads to Codecov.

**Sources:** [.github/workflows/test-rust.yml:68-76](), [.github/workflows/test-rust.yml:113-116]()

**autofix-rust.yml Workflow**

The autofix workflow automatically formats and lints code on pull requests using the nightly Rust toolchain:

1. `make fix`: Runs `cargo fmt` and applies formatting fixes
2. `make update-graphql-schema`: Updates GraphQL schema definitions
3. `cargo clippy`: Runs linter checks
4. `cargo machete`: Detects unused dependencies

Changes are automatically committed back to the pull request via `autofix-ci/action`.

**Sources:** [.github/workflows/autofix-rust.yml:38-41](), [.github/workflows/autofix-rust.yml:65-69]()

**bloat.yml Workflow**

The bloat workflow monitors binary size growth using `cargo-bloat-action`. It analyzes the compiled `tabby` binary and comments on pull requests with size comparison data, helping prevent unintentional binary bloat.

**Sources:** [.github/workflows/bloat.yml:61-65]()

### Release Build Pipeline

**Multi-Platform Build Matrix**

```mermaid
graph TB
    subgraph "Release Workflow Jobs"
        LlamaJob["release-llama-server-binary<br/>Builds llama-server"]
        TabbyJob["release-binary<br/>Builds tabby"]
        PackageJob["package-from-upstream<br/>Creates distribution bundles"]
        PreReleaseJob["pre-release<br/>Publishes to GitHub"]
    end
    
    subgraph "Build Matrix - llama-server"
        MacLlama["aarch64-apple-darwin<br/>--features binary"]
        LinuxLlama["x86_64-manylinux_2_28<br/>--features binary"]
        CudaLlama["x86_64-manylinux_2_28-cuda123<br/>--features binary,cuda"]
    end
    
    subgraph "Build Matrix - tabby"
        MacTabby["aarch64-apple-darwin<br/>--no-default-features --features prod"]
        LinuxTabby["x86_64-manylinux_2_28<br/>--no-default-features --features static-ssl,prod"]
        WindowsTabby["x86_64-windows-msvc<br/>--no-default-features --features prod"]
    end
    
    subgraph "Package from Upstream"
        WindowsCPU["win-cpu-x64"]
        WindowsCUDA["win-cuda-12.4-x64"]
        WindowsVulkan["win-vulkan-x64"]
        LinuxVulkan["ubuntu-vulkan-x64"]
    end
    
    LlamaJob --> MacLlama
    LlamaJob --> LinuxLlama
    LlamaJob --> CudaLlama
    
    TabbyJob --> MacTabby
    TabbyJob --> LinuxTabby
    TabbyJob --> WindowsTabby
    
    PackageJob --> WindowsCPU
    PackageJob --> WindowsCUDA
    PackageJob --> WindowsVulkan
    PackageJob --> LinuxVulkan
    
    MacLlama --> PreReleaseJob
    LinuxLlama --> PreReleaseJob
    CudaLlama --> PreReleaseJob
    MacTabby --> PreReleaseJob
    LinuxTabby --> PreReleaseJob
    WindowsTabby --> PreReleaseJob
    
    WindowsCPU --> PreReleaseJob
    WindowsCUDA --> PreReleaseJob
    WindowsVulkan --> PreReleaseJob
    LinuxVulkan --> PreReleaseJob
```

**Sources:** [.github/workflows/release.yml:27-124](), [.github/workflows/release.yml:125-214](), [.github/workflows/release.yml:215-254]()

The release workflow consists of three parallel jobs that build binaries, followed by packaging and publishing:

1. **release-llama-server-binary**: Compiles `llama-server` for three platforms using build containers
   - macOS ARM64: Native build on `macos-latest`
   - Linux x64 CPU: Built in `quay.io/pypa/manylinux_2_28_x86_64` container
   - Linux x64 CUDA 12.3: Built in CUDA-enabled manylinux container

2. **release-binary**: Compiles `tabby` for three platforms
   - macOS ARM64: Production build without default features
   - Linux x64: Static SSL build for maximum compatibility
   - Windows x64: MSVC toolchain build

3. **package-from-upstream**: Downloads official llama.cpp releases for Vulkan variants
   - Uses `ci/package-from-upstream.sh` to fetch binaries from ggml-org/llama.cpp releases
   - Combines with built `tabby` binary to create complete packages

**Sources:** [.github/workflows/release.yml:32-50](), [.github/workflows/release.yml:134-148](), [ci/package-from-upstream.sh:1-54]()

### Build Environment and Caching

All CI jobs use build acceleration techniques:

| Caching Mechanism | Purpose | Configuration |
|-------------------|---------|---------------|
| `sccache` | Compiler output caching | `SCCACHE_GHA_ENABLED=true`, `RUSTC_WRAPPER=sccache` |
| Cargo registry cache | Dependency caching | `~/.cargo/registry`, `~/.cargo/git` with hash-based keys |
| Docker layer cache | Container build caching | BuildKit cache mounts in Dockerfiles |

**Sources:** [.github/workflows/release.yml:52-56](), [.github/workflows/release.yml:82-95]()

The `CARGO_INCREMENTAL=0` environment variable disables incremental compilation to ensure reproducible builds and optimize for CI caching strategies.

**Sources:** [.github/workflows/release.yml:55]()

## Deployment Options

Tabby can be deployed using pre-built binaries, Docker containers, or source builds. The official distribution provides binaries for macOS ARM64, Linux x64 (CPU/CUDA/Vulkan), and Windows x64 (CPU/CUDA/Vulkan). Docker images are available with CUDA and ROCm GPU acceleration.

### Binary Distribution Structure

**Release Artifact Bundling**

```mermaid
graph TB
    subgraph "Build Artifacts"
        TabbyBinaries["tabby_* artifacts<br/>from release-binary job"]
        LlamaBinaries["llama-server_* artifacts<br/>from release-llama-server-binary job"]
        UpstreamPackages["Upstream llama.cpp packages<br/>from package-from-upstream job"]
    end
    
    subgraph "Bundle Creation Logic"
        MatchPlatforms["Match platform suffixes:<br/>llamav contains tabbyv"]
        CreateRelease["release_dir = tabby_$llamav<br/>Copy both binaries"]
        Archive["Windows: .zip<br/>macOS/Linux: .tar.gz"]
    end
    
    subgraph "Distribution Packages"
        MacPackage["tabby_aarch64-apple-darwin.tar.gz<br/>tabby + llama-server"]
        LinuxCPU["tabby_x86_64-manylinux_2_28.tar.gz<br/>tabby + llama-server"]
        LinuxCUDA["tabby_x86_64-manylinux_2_28-cuda123.tar.gz<br/>tabby + llama-server"]
        WindowsCPU["tabby_x86_64-windows-msvc-cpu.zip<br/>tabby.exe + llama-server.exe + DLLs"]
        WindowsCUDA["tabby_x86_64-windows-msvc-cuda124.zip<br/>tabby.exe + llama-server.exe + CUDA DLLs"]
        WindowsVulkan["tabby_x86_64-windows-msvc-vulkan.zip<br/>tabby.exe + llama-server.exe + Vulkan DLLs"]
        LinuxVulkan["tabby_x86_64-manylinux_2_28-vulkan.tar.gz<br/>tabby + llama-server + .so files"]
    end
    
    TabbyBinaries --> MatchPlatforms
    LlamaBinaries --> MatchPlatforms
    UpstreamPackages --> MatchPlatforms
    
    MatchPlatforms --> CreateRelease
    CreateRelease --> Archive
    
    Archive --> MacPackage
    Archive --> LinuxCPU
    Archive --> LinuxCUDA
    Archive --> WindowsCPU
    Archive --> WindowsCUDA
    Archive --> WindowsVulkan
    Archive --> LinuxVulkan
```

**Sources:** [.github/workflows/release.yml:268-322](), [ci/package-from-upstream.sh:17-53]()

The pre-release job combines `tabby` and `llama-server` binaries by matching platform suffixes. For example, `llama-server_x86_64-manylinux_2_28-cuda123` is bundled with `tabby_x86_64-manylinux_2_28` to create `tabby_x86_64-manylinux_2_28-cuda123.tar.gz`. Windows packages use `.zip` format, while macOS and Linux use `.tar.gz`. Executables are made executable with `chmod +x` before archiving.

**Sources:** [.github/workflows/release.yml:295-320]()

The `package-from-upstream` job uses `ci/package-from-upstream.sh` to download official llama.cpp release binaries for Vulkan variants. The script:

1. Fetches the latest llama.cpp release tag from the submodule
2. Downloads the appropriate platform package (e.g., `llama-b4315-bin-win-vulkan-x64.zip`)
3. Extracts and combines with the built `tabby` binary
4. Creates the final distribution package

**Sources:** [ci/package-from-upstream.sh:10-53]()

### Docker Container Deployment

Docker deployment is covered in detail in [Docker Deployment](#7.2). The workflow builds multi-stage images with GPU acceleration:

- **CUDA images**: Built from `docker/Dockerfile.cuda` with NVIDIA CUDA 12.4.1 runtime
- **ROCm images**: Built from `docker/Dockerfile.rocm` with AMD ROCm 5.7.1 runtime
- Published to both `ghcr.io/tabbyml/tabby` and `docker.io/tabbyml/tabby`

**Quick Start Docker Command:**

```bash
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda
```

This command starts Tabby with GPU acceleration, exposes port 8080 for the web UI and API, and mounts `$HOME/.tabby` as the data directory (`TABBY_ROOT=/data` inside the container).

See [Docker Deployment](#7.2) for detailed container configuration, multi-stage build architecture, and orchestration examples.

## Deployment Configuration

Tabby supports multiple deployment scenarios from local development to production container orchestration. The deployment configuration focuses on GPU acceleration, data persistence, and scalability.

### Container Runtime Environment

```mermaid
graph LR
    subgraph "Container Environment"
        TabbyBinary["tabby binary<br/>/opt/tabby/bin/tabby"]
        LlamaServer["llama-server<br/>/opt/tabby/bin/llama-server"]
        DataMount["Data Volume<br/>/data -> TABBY_ROOT"]
    end
    
    subgraph "GPU Acceleration"
        CudaLibs["CUDA Libraries<br/>LD_LIBRARY_PATH"]
        NvidiaMl["libnvidia-ml.so<br/>GPU stats"]
        RocmLibs["ROCm Libraries<br/>rocblas, hipblas"]
    end
    
    subgraph "External Tools"
        GitClient["Git client<br/>repository cloning"]
        Katana["katana 1.1.2<br/>web crawler"]
        SshClient["SSH client<br/>private repos"]
    end
    
    subgraph "Network Ports"
        WebUI["Port 8080<br/>Web interface"]
        API["Port 8080<br/>REST API"]
    end
    
    TabbyBinary --> DataMount
    LlamaServer --> CudaLibs
    LlamaServer --> RocmLibs
    
    TabbyBinary --> GitClient
    TabbyBinary --> Katana
    GitClient --> SshClient
    
    TabbyBinary --> WebUI
    TabbyBinary --> API
```

**Sources:** [docker/Dockerfile.cuda:63-91](), [docker/Dockerfile.rocm:48-78]()

### Quick Start Deployment

The standard Docker deployment command provides GPU acceleration, data persistence, and both completion and chat model serving:

```bash
docker run -it \
  --gpus all -p 8080:8080 -v $HOME/.tabby:/data \
  tabbyml/tabby \
  serve --model StarCoder-1B --device cuda --chat-model Qwen2-1.5B-Instruct
```

**Sources:** [README.md:87-92]()

This deployment configuration demonstrates the key deployment parameters:
- `--gpus all`: GPU access for CUDA/ROCm acceleration
- `-p 8080:8080`: Web UI and API port mapping  
- `-v $HOME/.tabby:/data`: Persistent data storage
- `serve`: Tabby server command
- `--model StarCoder-1B`: Code completion model
- `--device cuda`: GPU device selection
- `--chat-model Qwen2-1.5B-Instruct`: Chat functionality model

**Sources:** [README.md:87-92]()

---

