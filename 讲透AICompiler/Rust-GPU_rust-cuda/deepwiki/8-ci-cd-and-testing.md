<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 8 CI/CD and Testing · fetched 2026-11-17 -->

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_linux.yml](.github/workflows/ci_linux.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [.github/workflows/container_images.yml](.github/workflows/container_images.yml)
- [.github/workflows/deploy_guide.yml](.github/workflows/deploy_guide.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [container/rockylinux9-cuda12/Dockerfile](container/rockylinux9-cuda12/Dockerfile)
- [container/rockylinux9-cuda13/Dockerfile](container/rockylinux9-cuda13/Dockerfile)
- [container/ubuntu24-cuda12-llvmdebug/Dockerfile](container/ubuntu24-cuda12-llvmdebug/Dockerfile)
- [container/ubuntu24-cuda12/Dockerfile](container/ubuntu24-cuda12/Dockerfile)
- [container/ubuntu24-cuda13/Dockerfile](container/ubuntu24-cuda13/Dockerfile)
- [crates/cudnn-sys/build/cudnn_sdk.rs](crates/cudnn-sys/build/cudnn_sdk.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



This document describes the continuous integration, deployment, and testing infrastructure for the Rust-CUDA project. It covers the GitHub Actions workflows that build and test the codebase across multiple platforms, the Docker container images that provide consistent build environments, and the compile-test framework that validates compiler output. For information about the compiler backend itself, see [NVVM Compiler Backend](#3). For details on building projects with `CudaBuilder`, see [Build System](#4).

## Overview

The CI/CD infrastructure serves three primary functions:

1.  **Code Quality Validation** - Running `rustfmt`, `clippy`, and documentation checks on every pull request and push to main.
2.  **Cross-Platform Testing** - Building and testing across multiple OS distributions (Ubuntu 24.04, Rocky Linux 9) and architectures (x86_64, ARM64) with different CUDA versions (12.8.1, 13.0.2).
3.  **Compiler Output Validation** - Using the `compiletests` framework to verify that `rustc_codegen_nvvm` generates correct PTX code for various compute capabilities.

The infrastructure uses GitHub Actions for orchestration and custom Docker containers that include CUDA, LLVM 7.1.0 (with NVPTX target), and the Rust toolchain.

## CI Workflow Structure

The main CI workflow for Linux is defined in `.github/workflows/ci_linux.yml` and utilizes Docker containers to provide a reproducible environment.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(paths-ignore: **.md)"]
        Push["Push to main<br/>(paths-ignore: **.md)"]
    end
    
    subgraph "Build Job (Matrix)"
        Variance["Strategy Matrix:<br/>Ubuntu 24 / Rocky 9<br/>CUDA 12 / CUDA 13<br/>x86_64 / ARM64"]
        StartCont["Start Docker Container<br/>(ghcr.io/rust-gpu/...)"]
        Verify["Verify CUDA + Rust<br/>nvcc --version"]
        Rustfmt["cargo fmt --check"]
        BuildRaw["cargo build -p cust_raw<br/>--all-features"]
        BuildWS["cargo build --workspace"]
        Clippy["cargo clippy"]
        Test["cargo test --workspace<br/>(exclude GPU-dependent)"]
        Doc["cargo doc --workspace<br/>(exclude llvm19 crates)"]
        
        Variance --> StartCont
        StartCont --> Verify
        Verify --> Rustfmt
        Rustfmt --> BuildRaw
        BuildRaw --> BuildWS
        BuildWS --> Clippy
        Clippy --> Test
        Test --> Doc
    end
    
    subgraph "Compiletest Job"
        Image["Image: Ubuntu 24 / CUDA 12"]
        FmtUI["rustfmt --check<br/>tests/compiletests/ui/**/*.rs"]
        RunCT["cargo run -p compiletests<br/>--target-arch compute_61,75,90"]
        
        Image --> FmtUI
        FmtUI --> RunCT
    end
    
    PR --> Variance
    Push --> Variance
    PR --> Image
    Push --> Image
```

**Build Job Matrix Strategy**
The build job runs across several platform configurations to ensure compatibility:
*   **Ubuntu 24.04** with CUDA 12.8.1 and 13.0.2 (x86_64 and ARM64).
*   **RockyLinux 9** with CUDA 12.8.1 and 13.0.2 (x86_64).

**Sources:** [.github/workflows/ci_linux.yml:17-42](), [.github/workflows/ci_linux.yml:174-191]()

### Build and Test Job Details

The build job performs the following checks:
1.  **Environment Verification**: Confirms `nvcc` and `rustup` are correctly configured within the container [.github/workflows/ci_linux.yml:112-117]().
2.  **Code Formatting**: Runs `cargo fmt` across the entire workspace [.github/workflows/ci_linux.yml:119-123]().
3.  **Binding Generation**: Specifically builds `cust_raw` with all features to ensure FFI bindings compile [.github/workflows/ci_linux.yml:125-129]().
4.  **Workspace Test**: Runs `cargo test` while excluding crates that require a physical NVIDIA GPU (`blastoff`, `cudnn`, `cust`) [.github/workflows/ci_linux.yml:145-153]().
5.  **Documentation**: Checks that documentation builds without warnings, handling crates with optional LLVM 19 features separately [.github/workflows/ci_linux.yml:160-168]().

For details, see [CI Workflows](#8.1).

## Windows CI Workflow

The Windows CI workflow in `.github/workflows/ci_windows.yml` runs on native runners and manages CUDA installation dynamically.

| Difference | Linux CI | Windows CI |
| :--- | :--- | :--- |
| **Environment** | Docker Containers | Native `windows-latest` |
| **CUDA Install** | Pre-installed in Image | `Jimver/cuda-toolkit` action |
| **LLVM** | Pre-installed (LLVM 7) | Static Link (`LLVM_LINK_STATIC: 1`) |
| **Exclusions** | `blastoff`, `cudnn`, `cust` | `cudnn`, `cudnn-sys`, `cust` |

**Sources:** [.github/workflows/ci_windows.yml:18-61](), [.github/workflows/ci_windows.yml:118-124]()

## Container Images

The project maintains custom Docker images to ensure a consistent environment containing CUDA, LLVM 7.1.0, and the required Rust toolchain.

```mermaid
graph TB
    subgraph "Container Layers"
        Base["NVIDIA CUDA Devel Base<br/>(Ubuntu 24.04 / Rocky 9)"]
        LLVMBuild["LLVM 7.1.0 Source Build<br/>(Target: X86/AArch64;NVPTX)"]
        RustInstall["Rustup + Toolchain<br/>(rust-toolchain.toml)"]
        EnvConfig["ENV LLVM_LINK_STATIC=1<br/>LD_LIBRARY_PATH=.../nvvm/lib64"]
        
        Base --> LLVMBuild
        LLVMBuild --> RustInstall
        RustInstall --> EnvConfig
    end
```

**Sources:** [container/ubuntu24-cuda12/Dockerfile:1-90](), [container/rockylinux9-cuda12/Dockerfile:1-93]()

For details, see [Container Images](#8.2).

## Compile Tests Framework

The `compiletests` framework validates the PTX generated by `rustc_codegen_nvvm`. It uses UI tests to compare compiler output against expected `.stderr` files and validates the generated PTX against specific CUDA compute capabilities.

### Test Execution Flow
1.  **Backend Discovery**: Locates the `rustc_codegen_nvvm` library in `target/debug` or `target/release` [.tests/compiletests/src/main.rs:65-66]().
2.  **Dependency Building**: Builds `cuda-std` and other core dependencies for the `nvptx64-nvidia-cuda` target [.tests/compiletests/src/main.rs:204-205]().
3.  **Architecture Matrix**: Runs the test suite for multiple architectures (e.g., `compute_61`, `compute_75`, `compute_90`) [.tests/compiletests/src/main.rs:190]().

**Sources:** [tests/compiletests/src/main.rs:15-19](), [tests/compiletests/src/main.rs:160-165]()

For details, see [Compile Tests](#8.3).

## Running Tests Locally

Developers can run the same test suite locally by setting up the environment variables and using the `compiletests` crate.

| Step | Command / Action |
| :--- | :--- |
| **Build Backend** | `cargo build -p rustc_codegen_nvvm` |
| **Run UI Tests** | `cargo run -p compiletests --release -- --target-arch compute_75` |
| **Bless Tests** | Add `--bless` to update expected output files |

For details, see [Running Tests Locally](#8.4).

## Documentation Deployment

The user guide is automatically deployed to GitHub Pages via `.github/workflows/deploy_guide.yml`. It uses `mdbook` to compile the contents of the `guide/` directory whenever changes are pushed to the `main` branch [.github/workflows/deploy_guide.yml:4-6]().

**Sources:** [.github/workflows/deploy_guide.yml:28-37]()

---

