<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_build.sh](.github/workflows/rocm_setup_build.sh)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [compiler/Cargo.toml](compiler/Cargo.toml)
- [cuda_types/Cargo.toml](cuda_types/Cargo.toml)
- [cuda_types/src/cusparse.rs](cuda_types/src/cusparse.rs)
- [ptxas/Cargo.toml](ptxas/Cargo.toml)
- [ptxas/src/main.rs](ptxas/src/main.rs)
- [xtask/Cargo.toml](xtask/Cargo.toml)
- [xtask/src/main.rs](xtask/src/main.rs)
- [zluda_bindgen/src/main.rs](zluda_bindgen/src/main.rs)
- [zluda_common/Cargo.toml](zluda_common/Cargo.toml)
- [zluda_precompile/Cargo.toml](zluda_precompile/Cargo.toml)
- [zluda_precompile/src/main.rs](zluda_precompile/src/main.rs)

</details>



This page describes ZLUDA's development infrastructure, including workspace organization, build system, CI/CD pipelines, and environment setup. For detailed information about specific subsystems, see [Workspace Organization](#8.1), [Build System (xtask)](#8.2), [CI/CD Pipelines](#8.3), [ROCm Environment Setup](#8.4), and [Platform Abstraction Layer](#8.5).

The development infrastructure supports building, testing, and packaging ZLUDA across Linux and Windows platforms with AMD GPU hardware. It manages a 42-crate workspace, multiple build profiles optimized for different use cases, automated testing with parallel execution, and platform-specific environment configuration.

## Workspace Organization

ZLUDA uses a Cargo workspace containing 42 crates organized into functional categories. The workspace is defined in `Cargo.toml` with a unified dependency resolution strategy.

### Code Entity Map: Crate Categories
The following diagram maps the high-level functional categories to the specific crates found in the filesystem.

```mermaid
graph TD
    subgraph "Core & API (zluda, zluda_common, etc)"
        zluda["zluda (nvcuda.so/dll)"]
        zluda_common["zluda_common"]
        cuda_types["cuda_types"]
        dark_api["dark_api"]
    end
    
    subgraph "PTX Pipeline (ptx, ptx_parser)"
        ptx["ptx (Transformation Passes)"]
        ptx_parser["ptx_parser (Lexer/Parser)"]
        compiler["compiler (zoc)"]
    end
    
    subgraph "Library Emulation (zluda_blas, zluda_dnn, etc)"
        zluda_blas["zluda_blas"]
        zluda_dnn["zluda_dnn"]
        zluda_ml["zluda_ml"]
        zluda_sparse["zluda_sparse"]
    end
    
    subgraph "External Bindings (ext/)"
        hip_sys["hip_runtime-sys"]
        rocblas_sys["rocblas-sys"]
        miopen_sys["miopen-sys"]
    end

    zluda --> ptx
    zluda --> cuda_types
    zluda_blas --> rocblas_sys
    zluda_dnn --> miopen_sys
    compiler --> ptx
```

**Workspace Members by Category**

| Category | Crates | Purpose |
|----------|--------|---------|
| Core Infrastructure | `zluda`, `zluda_common`, `cuda_types`, `cuda_macros` | Main driver implementation and shared utilities [cuda_types/Cargo.toml:1-15](), [zluda_common/Cargo.toml:1-15]() |
| PTX Compilation | `ptx`, `ptx_parser`, `ptx_parser_macros`, `compiler` | PTX to LLVM IR translation pipeline and `zoc` binary [compiler/Cargo.toml:1-20]() |
| API Libraries | `zluda_blas`, `zluda_dnn`, `zluda_ml`, `zluda_sparse`, `zluda_fft` | CUDA library implementations mapping to ROCm [cuda_types/src/cusparse.rs:1-30]() |
| FFI Bindings | `hip_runtime-sys`, `rocblas-sys`, `miopen-sys`, `rocsparse-sys` | Raw bindings to ROCm components [zluda_bindgen/src/main.rs:28-42]() |
| Tracing | `zluda_trace`, `zluda_trace_common`, `zluda_trace_blas` | API call logging infrastructure |
| Build & Support | `xtask`, `zluda_bindgen`, `zluda_inject`, `zluda_redirect` | Automation and injection tools [xtask/Cargo.toml:1-12]() |

**Sources:** [cuda_types/Cargo.toml:1-18](), [zluda_common/Cargo.toml:1-18](), [compiler/Cargo.toml:1-23](), [xtask/Cargo.toml:1-21]()

## Build Configuration

### Build Profiles

ZLUDA defines specific build profiles to balance compilation speed and runtime performance. Notably, the `dev` profile uses Release-mode LLVM to ensure development isn't hindered by LLVM's debug performance.

| Profile | Configuration | Use Case |
|---------|---------------|----------|
| `dev` | LLVM in Release mode | Default development |
| `release` | Standard optimizations | Testing and PR validation [.github/workflows/pr_master.yml:8]() |
| `release-lto` | `lto = true`, `codegen-units = 1` | Production builds via GitHub Actions [.github/workflows/push_master.yml:9]() |

### xtask Build Automation

The `xtask` crate provides custom build automation through the `cargo xtask` command. It handles complex packaging requirements like creating Linux symlinks and bundling Windows-specific DLLs.

```mermaid
graph TD
    subgraph "xtask Command Flow"
        entry["xtask/src/main.rs: main()"]
        build_cmd["Build(Build)"]
        zip_cmd["Zip(Build)"]
        
        metadata["Project::try_new(Package)"]
        zluda_meta["ZludaMetadata (from Cargo.toml)"]
    end
    
    subgraph "Platform Logic"
        linux_links["Project::linux_symlinks()"]
        win_paths["Project::additional_windows_paths()"]
    end

    entry --> build_cmd
    entry --> zip_cmd
    zip_cmd --> metadata
    metadata --> zluda_meta
    zluda_meta --> linux_links
    zluda_meta --> win_paths
```

**Sources:** [xtask/src/main.rs:6-15](), [xtask/src/main.rs:53-81](), [xtask/src/main.rs:122-135](), [xtask/src/main.rs:137-180]()

## CI/CD Pipeline Architecture

ZLUDA uses GitHub Actions for continuous integration. The pipeline is split into PR validation, master branch builds (which create pre-releases), and scheduled nightly tests.

### Workflow Summary

| Workflow | Trigger | Key Tasks |
|----------|---------|-----------|
| `pr_master.yml` | Pull Request | Whitespace/Format check, Linux/Windows build, AMD GPU unit tests [.github/workflows/pr_master.yml:1-5]() |
| `push_master.yml` | Push to master | Release-LTO builds, GitHub Pre-release creation, Version tagging [.github/workflows/push_master.yml:1-10]() |
| `nightly_tests.yml` | Scheduled/Call | 24-shard parallel execution against `ptx_tests` repository [.github/workflows/nightly_tests.yml:1-15]() |

**Automated Versioning:**
On every push to master, ZLUDA calculates a preview version based on the last tag and commit offset:
`VERSION=$next_version-preview.$offset` [.github/workflows/push_master.yml:49-55]()

**Sources:** [.github/workflows/pr_master.yml:16-45](), [.github/workflows/push_master.yml:41-65](), [.github/workflows/nightly_tests.yml:33-54]()

## ROCm Environment Setup

The infrastructure includes scripts to pin ROCm and AMDGPU driver versions, ensuring reproducibility across CI runners and developer machines.

### Build vs. Runtime Setup
- **Build (`rocm_setup_build.sh`):** Installs development headers (`hip-dev`, `rocblas-dev`, `miopen-hip-dev`) required for `zluda_bindgen` and compilation [.github/workflows/rocm_setup_build.sh:14]().
- **Runtime (`rocm_setup_run.sh`):** Installs minimal runtime libraries and configures `udev` rules for GPU access (`/dev/kfd` and `/dev/dri/renderD*`) [.github/workflows/rocm_setup_run.sh:25-28]().

**Sources:** [.github/workflows/rocm_setup_build.sh:1-18](), [.github/workflows/rocm_setup_run.sh:1-29]()

## Platform Abstraction Layer

ZLUDA manages platform differences (Windows vs. Unix) primarily through conditional compilation in `Cargo.toml` and `zluda_common`.

- **Windows:** Uses `zluda_windows` for platform-specific utilities and `zip` for packaging [zluda_common/Cargo.toml:16-17](), [xtask/Cargo.toml:18-20]().
- **Unix:** Uses `rocm_smi-sys` for management and `tar/flate2` for packaging [cuda_types/Cargo.toml:16-17](), [xtask/Cargo.toml:14-16]().

The binding generator `zluda_bindgen` also accounts for platform differences, such as excluding certain foreign modules on Windows [zluda_bindgen/src/main.rs:83-86]().

**Sources:** [zluda_bindgen/src/main.rs:26-51](), [cuda_types/Cargo.toml:16-18](), [zluda_common/Cargo.toml:16-18](), [xtask/Cargo.toml:14-20]()

---

