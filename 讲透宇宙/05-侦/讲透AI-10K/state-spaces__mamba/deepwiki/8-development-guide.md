<!-- source: DeepWiki mcp.deepwiki.com · repo state-spaces/mamba · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [usage.md](usage.md)

</details>



This document provides an overview of the development workflow for contributors to the Mamba repository. It covers build system architecture, environment configuration, and testing strategies. For detailed instructions on setting up your local environment, see [Local Development Setup](#8.1). For information about running tests and verification procedures, see [Testing and Verification](#8.2).

For installation instructions as an end user (not a developer), see [Installation & Setup](#1.1). For understanding the CI/CD pipeline that builds release artifacts, see [CI/CD Pipeline](#7).

## Development Workflow Overview

The Mamba development workflow follows a standard pattern: edit source files, rebuild extensions, run tests, and benchmark performance. The build system supports both rapid local iteration and comprehensive CI testing across multiple platform configurations.

```mermaid
graph TB
    subgraph "Source Modification"
        PY["Python Sources<br/>mamba_ssm/**/*.py"]
        CUDA["CUDA/C++ Sources<br/>csrc/selective_scan/*.cu<br/>csrc/selective_scan/*.cpp"]
        TRITON["Triton Kernels<br/>mamba_ssm/ops/triton/*.py"]
        TILE["TileLang Kernels<br/>mamba_ssm/ops/tilelang/*.py"]
    end
    
    subgraph "Build Configuration"
        ENV["Environment Variables<br/>MAMBA_FORCE_BUILD<br/>MAMBA_SKIP_CUDA_BUILD<br/>MAMBA_FORCE_CXX11_ABI<br/>MAMBA_LOCAL_VERSION"]
        SETUP["setup.py<br/>CUDAExtension definitions<br/>Version detection<br/>Wheel caching"]
        PYPROJ["pyproject.toml<br/>Dependencies<br/>Build requirements"]
    end
    
    subgraph "Build Process"
        CACHE_CHECK["Check for<br/>Pre-built Wheel<br/>get_wheel_url()"]
        COMPILE["Compile Extensions<br/>BuildExtension<br/>nvcc/hipcc"]
        INSTALL["Install Package<br/>pip install -e .<br/>python setup.py develop"]
    end
    
    subgraph "Testing"
        REF["Reference Implementations<br/>selective_scan_ref<br/>ssd_minimal.py"]
        BENCH["Benchmarks<br/>benchmark_generation_mamba_simple.py"]
        IMPORT["Import Test<br/>import mamba_ssm"]
    end
    
    PY --> INSTALL
    CUDA --> COMPILE
    TRITON --> INSTALL
    TILE --> INSTALL
    
    ENV --> SETUP
    PYPROJ --> SETUP
    SETUP --> CACHE_CHECK
    
    CACHE_CHECK -->|"Wheel found"| INSTALL
    CACHE_CHECK -->|"Not found or<br/>FORCE_BUILD"| COMPILE
    COMPILE --> INSTALL
    
    INSTALL --> IMPORT
    INSTALL --> REF
    INSTALL --> BENCH
    
    REF -->|"Validates"| CUDA
    REF -->|"Validates"| TRITON
```

**Development Flow**: Developers modify Python, CUDA, Triton, or TileLang source files. The build system (controlled by environment variables) decides whether to download pre-built wheels or compile from source. After installation, the package can be tested through imports, reference implementations, or benchmarks.

Sources: [setup.py:1-403](), [README.md:20-38](), [mamba_ssm/ops/selective_scan_interface.py:100-150](), [mamba_ssm/modules/ssd_minimal.py:1-50]()

## Build System Architecture

The Mamba build system consists of two configuration files that work together to manage dependencies, extension compilation, and package distribution.

### Configuration Files

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `pyproject.toml` | PEP 517/518 project metadata | Dependencies, build requirements, optional features |
| `setup.py` | Extension compilation logic | CUDA extension building, wheel caching, version management |

#### pyproject.toml Structure

[pyproject.toml:1-48]() defines the project metadata and dependencies:

- **Core dependencies** [pyproject.toml:18-26](): `torch`, `triton`, `ninja`, `einops`, `transformers`, `packaging`
- **Optional dependencies** [pyproject.toml:30-36](): `causal-conv1d` for optimized convolutions, `pytest` for development, and `tilelang` for Mamba3 training kernels.
- **Build system requirements** [pyproject.toml:39-47](): Specifies tools needed during package building.

#### setup.py Architecture

[setup.py:1-403]() implements the complete build logic:

```mermaid
graph TB
    subgraph "Version Detection"
        GET_VER["get_package_version()<br/>Reads __init__.py<br/>Applies MAMBA_LOCAL_VERSION"]
    end
    
    subgraph "Platform Detection"
        GET_PLAT["get_platform()<br/>Returns linux_x86_64<br/>macosx_*_x86_64<br/>win_amd64"]
        GET_CUDA["get_cuda_bare_metal_version()<br/>Parses nvcc -V"]
        GET_HIP["get_hip_version()<br/>Parses hipcc --version"]
    end
    
    subgraph "Extension Configuration"
        CC_FLAG["Compute Capability Flags<br/>sm_75, sm_80, sm_87<br/>sm_90, sm_100, etc"]
        COMPILE_ARGS["extra_compile_args<br/>-O3 -std=c++17<br/>--use_fast_math<br/>--expt-relaxed-constexpr"]
        EXT_DEF["CUDAExtension<br/>name='selective_scan_cuda'<br/>sources=[*.cpp, *.cu]"]
    end
    
    subgraph "Wheel Caching"
        GET_URL["get_wheel_url()<br/>Constructs versioned URL<br/>cu{VER}torch{VER}cxx11abi{ABI}"]
        CACHE_CMD["CachedWheelsCommand<br/>bdist_wheel override<br/>urllib.request.urlretrieve"]
    end
    
    GET_VER --> GET_URL
    GET_PLAT --> GET_URL
    GET_CUDA --> GET_URL
    GET_CUDA --> CC_FLAG
    GET_HIP --> GET_URL
    
    CC_FLAG --> COMPILE_ARGS
    COMPILE_ARGS --> EXT_DEF
    
    GET_URL --> CACHE_CMD
    EXT_DEF --> CACHE_CMD
```

**Build Configuration Flow**: Version and platform detection inform both extension compilation flags and wheel URL construction. The `CachedWheelsCommand` attempts to download pre-built wheels before falling back to compilation.

Sources: [setup.py:35-44](), [setup.py:271-280](), [setup.py:282-324](), [setup.py:327-360]()

## Environment Variables

The build system respects several environment variables that control compilation behavior and runtime kernel tuning. These are particularly important for local development and CI customization.

### Core Build Variables

```mermaid
graph LR
    subgraph "Environment Variables"
        FORCE["MAMBA_FORCE_BUILD<br/>(TRUE/FALSE)"]
        SKIP["MAMBA_SKIP_CUDA_BUILD<br/>(TRUE/FALSE)"]
        CXX11["MAMBA_FORCE_CXX11_ABI<br/>(TRUE/FALSE)"]
        LOCAL["MAMBA_LOCAL_VERSION<br/>(string)"]
    end
    
    subgraph "Build Behavior"
        CACHE["Wheel Cache Lookup<br/>CachedWheelsCommand.run()"]
        COMPILE["Extension Compilation<br/>BuildExtension"]
        ABI["torch._C._GLIBCXX_USE_CXX11_ABI"]
        VERSION["Package Version String"]
    end
    
    FORCE -->|"TRUE: skip"| CACHE
    FORCE -->|"FALSE: check"| CACHE
    SKIP -->|"TRUE: no ext_modules"| COMPILE
    CXX11 -->|"TRUE: set True"| ABI
    LOCAL -->|"append to"| VERSION
```

**Environment Variable Effects**: These variables control critical build decisions, from whether to download pre-built wheels to which C++ ABI to use.

| Variable | Default | Effect | Use Case |
|----------|---------|--------|----------|
| `MAMBA_FORCE_BUILD` | `FALSE` | Skips pre-built wheel download | Testing local modifications |
| `MAMBA_SKIP_CUDA_BUILD` | `FALSE` | Omits CUDA extension compilation | Creating source distributions |
| `MAMBA_FORCE_CXX11_ABI` | `FALSE` | Forces C++11 ABI regardless of PyTorch | NGC container compatibility |
| `MAMBA_LOCAL_VERSION` | (unset) | Appends local version suffix | Development builds, CI variants |

Sources: [setup.py:39-44](), [setup.py:210-211](), [setup.py:275-279](), [setup.py:335-359]()

### Runtime Tuning Variables

For Mamba2 and Mamba3 Triton kernels, several environment variables control autotuning and determinism:
- **`MAMBA_DETERMINISTIC`**: When set, kernels use deterministic algorithms (e.g., avoiding atomic additions in backward passes).
- **`TRITON_AUTOTUNE_BLOCK_SIZE_*`**: Allows manual override of Triton block sizes for specific kernels.

For details, see [Local Development Setup](#8.1).

## Extension Compilation Details

The package compiles a single CUDA extension named `selective_scan_cuda` that provides the core SSM operations for Mamba1. Mamba2 and Mamba3 rely more heavily on Triton and TileLang kernels.

### Extension Source Files

[setup.py:250-268]() defines the `CUDAExtension`:

```mermaid
graph TB
    subgraph "C++ Interface"
        CPP["selective_scan.cpp<br/>Python bindings<br/>Forward/backward dispatch"]
    end
    
    subgraph "Forward Kernels"
        FWD_FP32["selective_scan_fwd_fp32.cu<br/>Float32 implementation"]
        FWD_FP16["selective_scan_fwd_fp16.cu<br/>Float16 implementation"]
        FWD_BF16["selective_scan_fwd_bf16.cu<br/>BFloat16 implementation"]
    end
    
    subgraph "Backward Kernels - Real"
        BWD_FP32_R["selective_scan_bwd_fp32_real.cu"]
        BWD_FP16_R["selective_scan_bwd_fp16_real.cu"]
        BWD_BF16_R["selective_scan_bwd_bf16_real.cu"]
    end
    
    subgraph "Backward Kernels - Complex"
        BWD_FP32_C["selective_scan_bwd_fp32_complex.cu"]
        BWD_FP16_C["selective_scan_bwd_fp16_complex.cu"]
        BWD_BF16_C["selective_scan_bwd_bf16_complex.cu"]
    end
    
    CPP --> FWD_FP32
    CPP --> FWD_FP16
    CPP --> FWD_BF16
    CPP --> BWD_FP32_R
    CPP --> BWD_FP16_R
    CPP --> BWD_BF16_R
    CPP --> BWD_FP32_C
    CPP --> BWD_FP16_C
    CPP --> BWD_BF16_C
```

**Extension Structure**: The C++ file provides Python bindings and dispatches to type-specific CUDA kernels. Separate kernels for real and complex variants optimize for different SSM configurations.

Sources: [setup.py:250-268]()

## Testing and Evaluation

The Mamba repository employs a multi-layered testing approach to ensure correctness and performance. Detailed testing procedures are covered in [Testing and Verification](#8.2).

### Testing Strategy

1. **Correctness**: Reference implementations like `selective_scan_ref` validate optimized CUDA and Triton kernels.
2. **Regression**: Scripts like `tests/ops/test_mamba3_mimo.py` ensure new features (like Mamba3) maintain parity with reference math.
3. **Determinism**: `test_determinism.py` and `benchmark_determinism_kernels.py` verify that outputs are consistent across runs.

Sources: [mamba_ssm/ops/selective_scan_interface.py:100-150](), [README.md:195-210]()

### Evaluation and Benchmarking

To evaluate model performance on standard NLP tasks, Mamba integrates with the `lm-evaluation-harness`.

- **LM Eval**: Run zero-shot evaluations using `evals/lm_harness_eval.py`.
- **Generation Benchmarks**: Measure throughput and latency with `benchmarks/benchmark_generation_mamba_simple.py`.

For details, see [Evaluation and Benchmarking](#8.3).

Sources: [README.md:139-164](), [README.md:166-187]()

## Reference Documentation

For more detailed information on specific development topics:

- **Local environment setup and dependencies**: [Local Development Setup](#8.1)
- **Testing procedures and reference implementations**: [Testing and Verification](#8.2)
- **LM Harness and Benchmarking**: [Evaluation and Benchmarking](#8.3)
- **Extension compilation details**: [Extension Building Process](#6.2)
- **CI/CD build matrix**: [Build Matrix Strategy](#7.2)
- **Wheel distribution**: [Wheel Distribution Strategy](#6.3)

Sources: [setup.py:1-403](), [README.md:1-244](), [pyproject.toml:1-48]()

---

