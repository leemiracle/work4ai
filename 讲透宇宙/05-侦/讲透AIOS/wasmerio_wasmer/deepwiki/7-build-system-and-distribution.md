<!-- source: DeepWiki mcp.deepwiki.com · repo wasmerio/wasmer · page 7 Build System and Distribution · fetched 2026-11-16 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cross-linux-aarch64/Dockerfile](.github/cross-linux-aarch64/Dockerfile)
- [.github/cross-linux-riscv64/Dockerfile](.github/cross-linux-riscv64/Dockerfile)
- [.github/cross-linux-riscv64/config.toml](.github/cross-linux-riscv64/config.toml)
- [.github/s3-cache-cleanup.py](.github/s3-cache-cleanup.py)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/cache-bucket-cleanup.yaml](.github/workflows/cache-bucket-cleanup.yaml)
- [.github/workflows/check-public-api.yaml](.github/workflows/check-public-api.yaml)
- [.github/workflows/cloudcompiler.yaml](.github/workflows/cloudcompiler.yaml)
- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.github/workflows/wasmer-config.yaml](.github/workflows/wasmer-config.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [lib/c-api/Cargo.toml](lib/c-api/Cargo.toml)
- [lib/cli/Cargo.toml](lib/cli/Cargo.toml)
- [lib/journal/Cargo.toml](lib/journal/Cargo.toml)
- [lib/sys-utils/Cargo.toml](lib/sys-utils/Cargo.toml)
- [lib/virtual-fs/Cargo.toml](lib/virtual-fs/Cargo.toml)
- [lib/virtual-net/Cargo.toml](lib/virtual-net/Cargo.toml)
- [lib/wai-bindgen-wasmer/Cargo.toml](lib/wai-bindgen-wasmer/Cargo.toml)
- [lib/wasi-types/Cargo.toml](lib/wasi-types/Cargo.toml)
- [lib/wasix/Cargo.toml](lib/wasix/Cargo.toml)
- [tests/lib/wast/Cargo.toml](tests/lib/wast/Cargo.toml)

</details>



This document describes Wasmer's build infrastructure, testing framework, cross-compilation tooling, and distribution processes. It covers how the project is compiled across platforms and architectures, how different compiler backends are selected, and how release artifacts are created and distributed.

For information about the CLI commands used to compile WebAssembly modules, see [AOT Compilation (create-exe, create-obj)](#5.2). For information about the overall workspace structure, see [Workspace and Package Structure](#1.3).

## Purpose and Scope

Wasmer's build system coordinates compilation of 70+ crates across multiple platforms (Linux, macOS, Windows, FreeBSD), architectures (x86_64, ARM64, RISC-V, LoongArch64), and compiler backends (Cranelift, LLVM, Singlepass, V8, WAMR, wasmi). This page documents:

- **Makefile-based build orchestration** for local and CI builds
- **Cargo workspace configuration** and feature flag management
- **Multi-stage testing pipeline** (stages 0-7)
- **Cross-compilation infrastructure** using Docker and Zig
- **GitHub Actions workflows** for testing and releases
- **Distribution packaging** of binaries and C API artifacts

## Build Orchestration via Makefile

The primary build orchestration is handled by [Makefile:1-1400]() which implements platform detection, compiler selection, and manages the build matrix.

### Platform and Architecture Detection

```mermaid
graph TB
    Start["Makefile Entry"]
    DetectOS{"Detect OS<br/>(lines 54-73)"}
    DetectArch{"Detect Architecture<br/>(lines 75-91)"}
    
    Start --> DetectOS
    DetectOS -->|Windows| Windows["IS_WINDOWS=1<br/>IS_AMD64=1"]
    DetectOS -->|"uname -s"| UnixCheck
    
    UnixCheck -->|Darwin| Darwin["IS_DARWIN=1"]
    UnixCheck -->|Linux| Linux["IS_LINUX=1"]
    UnixCheck -->|FreeBSD| FreeBSD["IS_FREEBSD=1"]
    
    Darwin --> DetectArch
    Linux --> DetectArch
    FreeBSD --> DetectArch
    
    DetectArch -->|"x86_64/amd64"| AMD64["IS_AMD64=1"]
    DetectArch -->|"aarch64/arm64"| ARM64["IS_AARCH64=1"]
    DetectArch -->|riscv64| RISCV["IS_RISCV64=1"]
    DetectArch -->|loongarch64| LOONG["IS_LOONGARCH64=1"]
    
    Windows --> CompilerMatrix
    AMD64 --> CompilerMatrix
    ARM64 --> CompilerMatrix
    RISCV --> CompilerMatrix
    LOONG --> CompilerMatrix
    
    CompilerMatrix["Select Available Compilers<br/>(lines 114-264)"]
```

**Sources:** [Makefile:42-95]()

The Makefile starts by detecting the host platform and architecture to determine which compilers and engines are available:

| Variable | Set When | Purpose |
|----------|----------|---------|
| `IS_DARWIN` | macOS detected | Enable macOS-specific build options |
| `IS_LINUX` | Linux detected | Enable Linux-specific features |
| `IS_WINDOWS` | Windows detected | Use Windows build tools |
| `IS_FREEBSD` | FreeBSD detected | Enable BSD-specific features |
| `IS_AMD64` | x86_64/amd64 arch | All compilers available |
| `IS_AARCH64` | ARM64 arch | Cranelift, LLVM, Singlepass (no Windows) |
| `IS_RISCV64` | RISC-V 64 arch | Cranelift, LLVM only |
| `IS_LOONGARCH64` | LoongArch64 arch | LLVM only |

**Sources:** [Makefile:42-95]()

### Compiler Selection Matrix

```mermaid
graph LR
    subgraph "Compiler Availability Detection"
        CraneliftCheck["Cranelift Check<br/>(lines 132-144)"]
        LLVMCheck["LLVM Check<br/>(lines 151-172)"]
        SinglepassCheck["Singlepass Check<br/>(lines 194-213)"]
        V8Check["V8 Check<br/>(lines 220-230)"]
        WAMRCheck["WAMR Check<br/>(lines 236-247)"]
        WasmiCheck["wasmi Check<br/>(lines 253-264)"]
    end
    
    CraneliftCheck -->|Available| CompilersVar["compilers variable"]
    LLVMCheck -->|"llvm-config found"| CompilersVar
    SinglepassCheck -->|"AMD64 or ARM64"| CompilersVar
    V8Check -->|"ENABLE_V8=1"| BuildCompilersVar["build_compilers variable"]
    WAMRCheck -->|"ENABLE_WAMR=1"| BuildCompilersVar
    WasmiCheck -->|"ENABLE_WASMI=1"| BuildCompilersVar
    
    CompilersVar --> EnginesPairs["compilers_engines<br/>(lines 284-328)"]
    BuildCompilersVar --> EnginesPairs
    
    EnginesPairs --> Features["compiler_features<br/>(line 342)"]
    EnginesPairs --> CAPIFeatures["capi_compiler_features<br/>(line 349)"]
```

**Sources:** [Makefile:104-355]()

The build system automatically detects available compilers:

- **Cranelift** [Makefile:132-144](): Available on all platforms except LoongArch64
- **LLVM** [Makefile:151-172](): Requires `llvm-config` or `llvm-config-21`; sets `LLVM_SYS_211_PREFIX`
- **Singlepass** [Makefile:194-213](): AMD64 and ARM64 only (not Windows ARM64)
- **V8, WAMR, wasmi** [Makefile:220-264](): Optional interpreters, enabled via environment variables

Compiler features are combined into comma-separated lists for Cargo:

```makefile
compiler_features := --features cranelift,singlepass,llvm,wasmer-artifact-create,...
```

**Sources:** [Makefile:337-349]()

### Build Targets

```mermaid
graph TB
    subgraph "Primary Build Targets"
        BuildWasmer["build-wasmer<br/>(line 452)"]
        BuildCAPI["build-capi<br/>(line 563)"]
        BuildCAPIHeadless["build-capi-headless<br/>(line 609)"]
        BuildWasmerHeadless["build-wasmer-headless-minimal<br/>(line 489)"]
    end
    
    subgraph "Compiler-Specific C API Targets"
        BuildSinglepass["build-capi-singlepass<br/>(line 567)"]
        BuildCranelift["build-capi-cranelift<br/>(line 575)"]
        BuildLLVM["build-capi-llvm<br/>(line 583)"]
        BuildV8["build-capi-v8<br/>(line 591)"]
    end
    
    BuildWasmer -->|"cargo build<br/>lib/cli"| WasmerBinary["wasmer CLI binary<br/>target/release/wasmer"]
    BuildCAPI -->|"cargo build<br/>lib/c-api"| CAPILib["libwasmer.so/dylib/dll"]
    BuildCAPIHeadless -->|"CARGO_TARGET_DIR=target/headless"| HeadlessLib["Headless C API<br/>Pre-compiled only"]
    BuildWasmerHeadless -->|"Optimized for size"| MinimalBinary["wasmer-headless<br/>Stripped binary"]
    
    BuildSinglepass --> CAPILib
    BuildCranelift --> CAPILib
    BuildLLVM --> CAPILib
    BuildV8 --> CAPILib
```

**Sources:** [Makefile:436-616]()

Key build targets:

| Target | Command | Output | Features |
|--------|---------|--------|----------|
| `build-wasmer` | `cargo build --manifest-path lib/cli/Cargo.toml` | `wasmer` CLI | All enabled compilers |
| `build-capi` | `cargo build --manifest-path lib/c-api/Cargo.toml` | `libwasmer.{so,dylib,dll}` | C API with compilers |
| `build-capi-headless` | Uses `CARGO_TARGET_DIR=target/headless` | Headless C API | Pre-compiled artifacts only |
| `build-wasmer-headless-minimal` | Optimized profile | Minimal `wasmer-headless` | Size-optimized, stripped |

**Sources:** [Makefile:452-616]()

### Multi-Stage Testing Pipeline

```mermaid
graph TB
    Stage0["Stage 0: WAST Tests<br/>test-stage-0-wast<br/>(line 629)"]
    Stage1["Stage 1: Package Tests<br/>test-stage-1-test-all<br/>(line 633)"]
    Stage2["Stage 2: Cranelift no-std<br/>test-stage-2-test-compiler-cranelift-nostd<br/>(line 636)"]
    Stage3["Stage 3: Singlepass no-std<br/>test-stage-3-test-compiler-singlepass-nostd<br/>(line 638)"]
    Stage4["Stage 4: CLI Tests<br/>test-stage-4-wasmer-cli<br/>(line 640)"]
    Stage5["Stage 5: Examples<br/>test-stage-5-test-examples<br/>(line 645)"]
    Stage6["Stage 6: Examples Release<br/>test-stage-6-test-examples-release<br/>(line 647)"]
    Stage7["Stage 7: C API Integration<br/>test-stage-7-capi-integration-tests<br/>(line 650)"]
    
    Stage0 -->|"cargo test<br/>(compiler_features)"| Stage1
    Stage1 -->|"cargo nextest run<br/>--workspace"| Stage2
    Stage2 -->|"lib/compiler-cranelift<br/>--no-default-features"| Stage3
    Stage3 -->|"lib/compiler-singlepass<br/>--no-default-features"| Stage4
    Stage4 -->|"lib/cli tests<br/>lib/virtual-fs tests"| Stage5
    Stage5 -->|"--examples"| Stage6
    Stage6 -->|"--examples --release"| Stage7
    Stage7 -->|"C API tests<br/>C API examples"| Complete["Testing Complete"]
```

**Sources:** [Makefile:629-652]()

The testing is organized into 8 stages (0-7):

- **Stage 0** [Makefile:629-630](): WAST spec tests validating compiler correctness
- **Stage 1** [Makefile:633-635](): Full workspace tests using `cargo nextest` and doctests
- **Stages 2-3** [Makefile:636-639](): Compiler-specific tests with `no-default-features` to verify minimal builds
- **Stage 4** [Makefile:640-642](): CLI and virtual filesystem tests
- **Stages 5-6** [Makefile:645-648](): Example tests in debug and release modes
- **Stage 7** [Makefile:650-652](): C API integration tests and examples

Tests exclude certain packages via `exclude_tests` variable [Makefile:176-180]().

**Sources:** [Makefile:624-660]()

## Cargo Workspace Configuration

```mermaid
graph TB
    RootCargo["Cargo.toml<br/>(Workspace Root)"]
    
    subgraph "Workspace Members (70+ crates)"
        API["lib/api<br/>wasmer"]
        CLI["lib/cli<br/>wasmer-cli"]
        CAPI["lib/c-api<br/>wasmer-c-api"]
        CompilerCranelift["lib/compiler-cranelift"]
        CompilerLLVM["lib/compiler-llvm"]
        CompilerSinglepass["lib/compiler-singlepass"]
        Compiler["lib/compiler"]
        WASIX["lib/wasix"]
        VM["lib/vm"]
        Types["lib/types"]
        VirtualFS["lib/virtual-fs"]
        VirtualNet["lib/virtual-net"]
        VirtualIO["lib/virtual-io"]
    end
    
    RootCargo --> API
    RootCargo --> CLI
    RootCargo --> CAPI
    RootCargo --> CompilerCranelift
    RootCargo --> CompilerLLVM
    RootCargo --> CompilerSinglepass
    RootCargo --> Compiler
    RootCargo --> WASIX
    RootCargo --> VM
    RootCargo --> Types
    RootCargo --> VirtualFS
    RootCargo --> VirtualNet
    RootCargo --> VirtualIO
    
    subgraph "Workspace Configuration"
        WorkspacePackage["[workspace.package]<br/>(lines 77-84)"]
        WorkspaceDeps["[workspace.dependencies]<br/>(lines 86-326)"]
    end
    
    RootCargo --> WorkspacePackage
    RootCargo --> WorkspaceDeps
    
    WorkspacePackage --> Version["version = 7.1.0-alpha.1"]
    WorkspacePackage --> Edition["edition = 2024"]
    WorkspacePackage --> RustVersion["rust-version = 1.91"]
```

**Sources:** [Cargo.toml:1-605]()

The workspace is defined in [Cargo.toml:37-73]() with shared metadata in [Cargo.toml:77-84]():

```toml
[workspace.package]
version = "7.1.0-alpha.1"
edition = "2024"
rust-version = "1.91"
```

**Sources:** [Cargo.toml:77-84]()

### Feature Flags

```mermaid
graph LR
    DefaultFeatures["default features<br/>(line 363)"]
    
    DefaultFeatures --> Wat["wat"]
    DefaultFeatures --> Wast["wast"]
    DefaultFeatures --> Cache["cache"]
    DefaultFeatures --> WASI["wasi"]
    DefaultFeatures --> Middlewares["middlewares"]
    
    CompilerFeatures["Compiler Features"]
    CompilerFeatures --> Cranelift["cranelift<br/>(line 386)"]
    CompilerFeatures --> LLVM["llvm<br/>(line 387)"]
    CompilerFeatures --> Singlepass["singlepass<br/>(line 385)"]
    
    BackendFeatures["Backend Features"]
    BackendFeatures --> JSC["jsc<br/>(line 367)"]
    BackendFeatures --> V8Feat["v8<br/>(line 373)"]
    BackendFeatures --> WAMR["wamr<br/>(line 370)"]
    BackendFeatures --> Wasmi["wasmi<br/>(line 376)"]
    
    ArtifactFeatures["Artifact Features"]
    ArtifactFeatures --> WasmerArtifactLoad["wasmer-artifact-load<br/>(line 389)"]
    ArtifactFeatures --> WasmerArtifactCreate["wasmer-artifact-create<br/>(line 390)"]
    ArtifactFeatures --> StaticArtifactLoad["static-artifact-load<br/>(line 391)"]
    ArtifactFeatures --> StaticArtifactCreate["static-artifact-create<br/>(line 392)"]
```

**Sources:** [Cargo.toml:360-404]()

Key features defined in [Cargo.toml:360-404]():

| Feature | Dependencies | Purpose |
|---------|-------------|---------|
| `cranelift` | `wasmer-compiler-cranelift` | Enable Cranelift compiler |
| `llvm` | `wasmer-compiler-llvm` | Enable LLVM compiler |
| `singlepass` | `wasmer-compiler-singlepass` | Enable Singlepass compiler |
| `v8` | `wasmer/v8` | Enable V8 backend |
| `wamr` | `wasmer/wamr` | Enable WAMR backend |
| `wasmi` | `wasmer/wasmi` | Enable wasmi backend |
| `wasmer-artifact-create` | Enables AOT compilation | Create serialized artifacts |
| `static-artifact-create` | Enables static object generation | Create `.o` files |

**Sources:** [Cargo.toml:360-404]()

### Development Profile Optimizations

Even debug builds optimize critical crates for performance [Cargo.toml:412-429]():

```toml
[profile.dev.package.cranelift-codegen]
opt-level = 3
[profile.dev.package.wasmparser]
opt-level = 3
[profile.dev.package.rkyv]
opt-level = 3
```

**Sources:** [Cargo.toml:409-429]()

## Cross-Compilation Infrastructure

Wasmer supports cross-compilation to multiple architectures using specialized Docker containers and build tools.

```mermaid
graph TB
    subgraph "Cross-Compilation Targets"
        RISCV["RISC-V 64<br/>riscv64gc-unknown-linux-gnu"]
        ARM64Linux["ARM64 Linux<br/>aarch64-unknown-linux-gnu"]
        WindowsGNU["Windows GNU<br/>x86_64-pc-windows-gnu"]
    end
    
    subgraph "RISC-V Build Environment"
        RISCVDocker[".github/cross-linux-riscv64/Dockerfile<br/>(lines 1-77)"]
        RISCVDocker --> RISCVToolchain["riscv64-linux-gnu-gcc<br/>QEMU user static"]
        RISCVDocker --> OpenSSLBuild["Custom OpenSSL build<br/>build_openssl.sh"]
        RISCVDocker --> RustTarget["rustup target add<br/>riscv64gc-unknown-linux-gnu"]
    end
    
    subgraph "Windows GNU Environment"
        XWin["xwin tool<br/>Windows SDK extraction"]
        MinGW["mingw-w64<br/>Cross-compiler"]
        XWin --> WinSDK["WinSDK libs<br/>WS2_32, KERNEL32, etc."]
    end
    
    subgraph "Build Process"
        MakefileTarget["make build-capi<br/>CARGO_TARGET=riscv64gc-unknown-linux-gnu"]
        DockerRun["docker run wasmer/riscv64 cargo"]
    end
    
    RISCV --> RISCVDocker
    WindowsGNU --> XWin
    WindowsGNU --> MinGW
    
    MakefileTarget --> DockerRun
    DockerRun --> RISCVToolchain
```

**Sources:** [.github/cross-linux-riscv64/Dockerfile:1-77](), [.github/workflows/build.yml:295-366]()

### RISC-V Cross-Compilation

The RISC-V build uses a custom Docker image [.github/cross-linux-riscv64/Dockerfile:1-77]():

1. **Base Setup** [.github/cross-linux-riscv64/Dockerfile:1-24](): Debian stable with cross-compilation tools
2. **Rust Toolchain** [.github/cross-linux-riscv64/Dockerfile:29-31](): Installs Rust 1.91
3. **Docker-in-Docker** [.github/cross-linux-riscv64/Dockerfile:33-42](): Enables nested container builds
4. **RISC-V Toolchain** [.github/cross-linux-riscv64/Dockerfile:44-62]():
   - `gcc-riscv64-linux-gnu` and `g++-riscv64-linux-gnu`
   - QEMU user emulation
   - Environment variables for cross-compilation:
     ```dockerfile
     ENV CARGO_TARGET_RISCV64GC_UNKNOWN_LINUX_GNU_LINKER="riscv64-linux-gnu-gcc"
     ```
5. **Custom OpenSSL** [.github/cross-linux-riscv64/Dockerfile:70-73](): Compiled for RISC-V target

**Sources:** [.github/cross-linux-riscv64/Dockerfile:1-77]()

Build invocation in CI [.github/workflows/test.yaml:481-487]():

```yaml
env:
  CARGO_BINARY: docker run -v ${GITHUB_WORKSPACE}:/project -w /project wasmer/riscv64 cargo
  CARGO_TARGET: riscv64gc-unknown-linux-gnu
```

**Sources:** [.github/workflows/test.yaml:466-507]()

### Windows GNU Cross-Compilation

Windows GNU builds use `xwin` to extract Windows SDK [.github/workflows/build.yml:314-336]():

```yaml
- name: Install Windows 10 SDK with xwin
  run: |
    git clone https://github.com/wasmerio/xwin --depth=1 /tmp/xwin
    /tmp/xwin/target/release/xwin --accept-license splat --output /tmp/xwindownload
    cp /tmp/xwindownload/sdk/lib/$SDK_VERSION/um/x86_64/WS2_32.lib /tmp/winsdk/
```

Build configuration [.github/workflows/build.yml:342-353]():

```yaml
env:
  RUSTFLAGS: -Cpanic=abort
  CARGO_TARGET: x86_64-pc-windows-gnu
  ENABLE_LLVM: 0
```

**Sources:** [.github/workflows/build.yml:295-366]()

## CI/CD Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TestWorkflow[".github/workflows/test.yaml<br/>Main testing pipeline"]
        BuildWorkflow[".github/workflows/build.yml<br/>Release builds"]
        DocsWorkflow[".github/workflows/documentation.yaml<br/>API docs"]
        BenchWorkflow[".github/workflows/benchmark.yaml<br/>Performance tracking"]
    end
    
    subgraph "Test Workflow Jobs"
        Lint["lint<br/>(lines 52-103)"]
        TestNodeJS["test_nodejs<br/>(lines 115-152)"]
        TestWASIFYI["test_wasi_fyi<br/>(lines 154-198)"]
        TestWASIX["test_wasix<br/>(lines 205-270)"]
        BuildRISCV["build_linux_riscv64<br/>(lines 441-507)"]
        BuildMatrix["build matrix<br/>(lines 509-1400+)"]
    end
    
    subgraph "Build Workflow Jobs"
        BuildLinuxX64["linux-x64"]
        BuildLinuxARM64["linux-arm64"]
        BuildMacOSX64["macos-x64"]
        BuildMacOSARM["macos-arm"]
        BuildWindowsX64["windows-x64"]
        BuildWindowsGNU["windows-gnu"]
    end
    
    TestWorkflow --> Lint
    TestWorkflow --> TestNodeJS
    TestWorkflow --> TestWASIFYI
    TestWorkflow --> TestWASIX
    TestWorkflow --> BuildRISCV
    TestWorkflow --> BuildMatrix
    
    BuildWorkflow --> BuildLinuxX64
    BuildWorkflow --> BuildLinuxARM64
    BuildWorkflow --> BuildMacOSX64
    BuildWorkflow --> BuildMacOSARM
    BuildWorkflow --> BuildWindowsX64
    BuildWorkflow --> BuildWindowsGNU
    
    BuildMatrix --> Artifacts["Upload Artifacts<br/>capi, wasmer binary"]
    BuildLinuxX64 --> ReleaseArtifacts["GitHub Release<br/>wasmer-linux-amd64.tar.gz"]
```

**Sources:** [.github/workflows/test.yaml:1-1400](), [.github/workflows/build.yml:1-500]()

### Test Workflow (test.yaml)

The main testing workflow [.github/workflows/test.yaml:1-1400]() runs on:
- Push to `main`, `with-ci-*`, `v3.0.x`, `v3.1.x` branches
- Pull requests
- Manual workflow dispatch

Key jobs:

| Job | Purpose | Key Steps |
|-----|---------|-----------|
| `lint` [test.yaml:52-103]() | Code quality | `make lint`, `make lint-js` |
| `test_nodejs` [test.yaml:115-152]() | JS/WASM tests | `make test-js` with wasm-pack |
| `test_wasi_fyi` [test.yaml:154-198]() | WASI test suite | `make test-wasi-fyi` |
| `test_wasix` [test.yaml:205-270]() | WASIX tests | `make test-wasix` with wasixcc |
| `build_linux_riscv64` [test.yaml:441-507]() | RISC-V builds | Docker-based cross-compilation |
| `build` matrix [test.yaml:509-1400+]() | Multi-platform | Matrix of OS × build types |

**Sources:** [.github/workflows/test.yaml:1-1400]()

### Build Workflow (build.yml)

Release builds [.github/workflows/build.yml:1-500]() triggered by:
- Pushes to `main`
- Version tags matching `[0-9]+.[0-9]+.[0-9]+*`
- Manual dispatch

Build matrix [.github/workflows/build.yml:46-103]():

| Platform | OS | LLVM URL | Compilers |
|----------|-----|----------|-----------|
| `linux-arm64` | ubuntu-22.04-arm | llvm-linux-aarch64.tar.xz | LLVM, wasmi, WAMR |
| `linux-x64` | ubuntu-22.04 | llvm-linux-amd64.tar.xz | LLVM, wasmi, WAMR |
| `macos-x64` | macos-15-intel | llvm-darwin-amd64.tar.xz | LLVM, wasmi, WAMR |
| `macos-arm` | depot-macos-14 | llvm-darwin-aarch64.tar.xz | LLVM, wasmi, WAMR |
| `windows-x64` | windows-2022 | llvm-windows-amd64.tar.xz | LLVM, wasmi |
| `windows-gnu` | ubuntu-22.04 | (none) | No LLVM |

Build steps [.github/workflows/build.yml:211-293]():
1. **C API headless**: `make build-capi-headless && make package-capi-headless`
2. **C API**: `make build-capi && make package-capi`
3. **Wasmer binary**: `make build-wasmer`
4. **Minimal headless**: `make build-wasmer-headless-minimal` (size-optimized)
5. **Distribution**: `make distribution`

**Sources:** [.github/workflows/build.yml:1-500]()

### Caching Strategy

The workflows use Cloudflare R2 for caching [.github/workflows/test.yaml:78-92]():

```yaml
uses: whywaita/actions-cache-s3@v2
with:
  path: |
    ~/.cargo/*
    ./target/*
  key: cache-v${{ env.S3_CACHE_VERSION }}-${{ hashFiles('Cargo.lock') }}-wasmer-make-lint-linux-x64
  aws-s3-bucket: wasmer-rust-artifacts-cache
```

Cache cleanup runs daily [.github/workflows/cache-bucket-cleanup.yaml:1-32]() to remove objects older than 7 days.

**Sources:** [.github/workflows/test.yaml:78-92](), [.github/workflows/cache-bucket-cleanup.yaml:1-32](), [.github/s3-cache-cleanup.py:1-45]()

## Distribution and Packaging

```mermaid
graph TB
    subgraph "Build Outputs"
        WasmerBinary["wasmer CLI<br/>target/release/wasmer"]
        WasmerHeadless["wasmer-headless<br/>target/HOST_TARGET/release/wasmer-headless"]
        CAPILibrary["libwasmer.{so,dylib,dll}<br/>target/release/"]
        CAPIHeadless["libwasmer headless<br/>target/headless/"]
    end
    
    subgraph "Package Structure"
        PackageDir["package/<br/>Distribution root"]
        BinDir["package/bin/<br/>Executables"]
        LibDir["package/lib/<br/>Libraries"]
        IncludeDir["package/include/<br/>C headers"]
        WinSDKDir["package/winsdk/<br/>Windows SDK libs"]
    end
    
    subgraph "Distribution Targets"
        MakeDist["make distribution<br/>(Makefile)"]
        MakeDistGNU["make distribution-gnu<br/>(Makefile)"]
    end
    
    WasmerBinary --> BinDir
    WasmerHeadless --> BinDir
    CAPILibrary --> LibDir
    CAPIHeadless --> LibDir
    
    BinDir --> PackageDir
    LibDir --> PackageDir
    IncludeDir --> PackageDir
    WinSDKDir --> PackageDir
    
    PackageDir --> DistTarball["dist/<br/>wasmer-{platform}-{arch}.tar.gz"]
    
    MakeDist --> DistTarball
    MakeDistGNU --> DistTarball
```

**Sources:** [Makefile:772-1400](), [.github/workflows/build.yml:284-293]()

### Distribution Process

The `make distribution` target packages all artifacts:

1. **Create package directory structure** [Makefile:772-850]()
2. **Copy binaries**: `wasmer` CLI, potentially `wasmer-headless`
3. **Copy libraries**: `libwasmer.{so,dylib,dll}`, both regular and headless versions
4. **Copy headers**: C API headers generated by `cbindgen` [lib/c-api/Cargo.toml:149]()
5. **Create tarball**: `dist/wasmer-{platform}-{arch}.tar.gz`

For Windows GNU builds, `make distribution-gnu` [.github/workflows/build.yml:354-366]() includes Windows SDK libraries.

**Sources:** [Makefile:772-1400](), [.github/workflows/build.yml:284-366]()

### Artifact Upload

CI uploads artifacts for each platform [.github/workflows/build.yml:287-293]():

```yaml
- name: Upload Artifacts
  uses: actions/upload-artifact@v4
  with:
    name: ${{ matrix.artifact_name }}
    path: dist
    retention-days: 2
```

Artifact names [.github/workflows/build.yml:50-102]():
- `wasmer-linux-aarch64`
- `wasmer-linux-amd64`
- `wasmer-darwin-amd64`
- `wasmer-darwin-arm64`
- `wasmer-windows-amd64`
- `wasmer-windows-gnu64`

**Sources:** [.github/workflows/build.yml:287-293](), [.github/workflows/test.yaml:500-507]()

## CLI Binary Distribution

The `wasmer-cli` crate [lib/cli/Cargo.toml:1-320]() includes metadata for `cargo-binstall` [lib/cli/Cargo.toml:286-316]():

```toml
[package.metadata.binstall]
pkg-fmt = "tgz"

[package.metadata.binstall.overrides.x86_64-unknown-linux-gnu]
pkg-url = "{ repo }/releases/download/v{ version }/wasmer-linux-amd64.{ archive-format }"
bin-dir = "bin/{ bin }"
```

This allows users to install pre-built binaries:
```bash
cargo binstall wasmer-cli
```

**Sources:** [lib/cli/Cargo.toml:286-316]()

## C API Header Generation

C API headers are auto-generated using `cbindgen` [lib/c-api/Cargo.toml:148-150]():

```toml
[build-dependencies]
cbindgen = { workspace = true, default-features = false }
```

The build script generates `wasmer.h` from Rust source with doc comments. The Makefile target `build-docs-capi` [Makefile:555-561]() temporarily renames the library to avoid conflicts:

```makefile
sed "$(SEDI)" -e 's/name = "wasmer"/name = "wasmer_c_api"/' lib/c-api/Cargo.toml
cargo doc --manifest-path lib/c-api/Cargo.toml --no-deps --features wat,compiler,cranelift,wasi
sed "$(SEDI)" -e 's/name = "wasmer_c_api"/name = "wasmer"/' lib/c-api/Cargo.toml
```

**Sources:** [Makefile:555-561](), [lib/c-api/Cargo.toml:148-150]()

## Documentation Building

API documentation is built and published automatically [.github/workflows/documentation.yaml:1-42]():

```yaml
- name: Build & package documentation
  run: make package-docs
- name: Publish documentation
  uses: peaceiris/actions-gh-pages@v3
  with:
    publish_dir: ./package/docs
```

The `make build-docs` target [Makefile:500-501]() builds all workspace documentation:

```makefile
cargo doc --release $(compiler_features) --features wasmer/experimental-async \
  --document-private-items --no-deps --workspace --exclude wasmer-c-api
```

**Sources:** [.github/workflows/documentation.yaml:1-42](), [Makefile:500-512]()

### docs.rs Configuration

Each crate includes metadata for docs.rs builds. For example, `wasmer-wasix` [lib/wasix/Cargo.toml:276-285]():

```toml
[package.metadata.docs.rs]
features = ["wasmer/sys", "wasmer/cranelift", "webc_runner_rt_wcgi", ...]
rustc-args = ["--cfg", "docsrs"]
```

The `make test-build-docs-rs-ci` target [Makefile:532-553]() verifies docs.rs builds locally using the same configuration.

**Sources:** [lib/wasix/Cargo.toml:276-285](), [Makefile:513-553]()

## Summary

The build system coordinates:

1. **Platform detection** and compiler selection via Makefile
2. **Cargo workspace** with 70+ crates and shared dependencies
3. **Multi-stage testing** (0-7) from WAST specs to integration tests
4. **Cross-compilation** using Docker (RISC-V, ARM64) and specialized tools (Zig, xwin)
5. **CI/CD pipelines** for testing, building, and releasing on multiple platforms
6. **Distribution** of binaries, C API libraries, and headers
7. **Documentation** generation and publishing

The modular design allows users to select specific compilers and backends via feature flags while maintaining compatibility across platforms and architectures.

**Sources:** [Makefile:1-1400](), [Cargo.toml:1-605](), [.github/workflows/test.yaml:1-1400](), [.github/workflows/build.yml:1-500]()

---

