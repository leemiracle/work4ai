<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 8 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-env-build/action.yml](.github/actions/setup-env-build/action.yml)
- [.github/run-clang-format.py](.github/run-clang-format.py)
- [.github/selective_ci/selective_ci.py](.github/selective_ci/selective_ci.py)
- [.github/workflows/gpu_test_gh.yml](.github/workflows/gpu_test_gh.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/llama_inference/README.md](examples/llama_inference/README.md)
- [requirements-test.txt](requirements-test.txt)
- [tests/multiprocessing_utils.py](tests/multiprocessing_utils.py)

</details>



This guide provides essential information for developers contributing to xFormers, covering development environment setup, CI/CD workflows, testing procedures, and code quality standards. It focuses on the infrastructure and tooling needed to effectively develop, test, and maintain the xFormers codebase.

**Key Topics:**
- **Development Environment** (8.1): Setting up with micromamba, ccache, and local testing. For details, see [Development Environment](#8.1).
- **CI/CD Pipeline** (8.2): GitHub Actions workflows and release automation. For details, see [CI/CD Pipeline](#8.2).
- **Testing Framework** (8.3): pytest structure and selective CI system. For details, see [Testing Framework](#8.3).
- **Code Quality Standards** (8.4): Pre-commit hooks and linting tools. For details, see [Code Quality Standards](#8.4).

## Development Environment

### Micromamba Environment Setup

The xFormers project uses **micromamba** for fast, reproducible environment creation with intelligent caching. The setup process is automated in CI but can be replicated locally.

**Micromamba Environment Caching:**

```mermaid
graph TB
    subgraph "Environment Hash Computation"
        CONDA_CMD["CONDA_INSTALL_CMD"]
        REQ_FILES["requirement*.txt files"]
        HASH_INPUT["Concatenate command + files"]
        SHA224["hashlib.sha224()"]
        ENV_KEY["env_name_key (8 chars)"]
    end
    
    subgraph "Environment Management"
        ENV_PATH["$GHRUNNER_SHARED_DIR/tmp/$ARCH/$RUN_ID"]
        FINAL_ENV["env_{key}.txt"]
        PKG_DIR["pkgs-sm$ARCH/"]
        CACHE_CHECK["Check if env exists"]
    end
    
    subgraph "Installation Steps"
        MICROMAMBA["micromamba create"]
        PIP_CMAKE["pip install cmake"]
        PIP_TORCH["pip install torch (nightly)"]
        PIP_REQS["pip install -r requirements-benchmark.txt"]
    end
    
    CONDA_CMD --> HASH_INPUT
    REQ_FILES --> HASH_INPUT
    HASH_INPUT --> SHA224
    SHA224 --> ENV_KEY
    
    ENV_KEY --> FINAL_ENV
    ENV_KEY --> CACHE_CHECK
    CACHE_CHECK -->|"Not cached"| MICROMAMBA
    CACHE_CHECK -->|"Cached"| ENV_PATH
    
    MICROMAMBA --> PIP_CMAKE
    PIP_CMAKE --> PIP_TORCH
    PIP_TORCH --> PIP_REQS
    PIP_REQS --> FINAL_ENV
```

**Environment Key Components:**

| Component | Format | Purpose |
|-----------|--------|---------|
| Base hash | SHA224[:8] | Content-based versioning [ .github/actions/setup-env-build/action.yml:33 ]() |
| Architecture | `sm7.5`, `sm8.0`, `sm9.0a` | GPU-specific builds [ .github/actions/setup-env-build/action.yml:34 ]() |
| Weekly rotation | `YYYY-weekWW` | Periodic refresh for nightly builds [ .github/actions/setup-env-build/action.yml:36 ]() |

Sources: [.github/actions/setup-env-build/action.yml:18-63]()

### Ccache Configuration

The build system uses **ccache** to cache compilation results for both CUDA (`nvcc`) and C++ (`g++`) compilers, dramatically reducing rebuild times.

**Ccache Wrapper Setup:**

```mermaid
graph LR
    subgraph "Ccache Wrappers"
        NVCC_CCACHE["$CONDA_PREFIX/bin/nvcc-ccache"]
        GPP_CCACHE["$CONDA_PREFIX/bin/g++-ccache"]
    end
    
    subgraph "Wrapper Implementation"
        NVCC_SCRIPT["#!/bin/bash<br/>ccache nvcc $@"]
        GPP_SCRIPT["#!/bin/bash<br/>ccache g++ $@"]
    end
    
    subgraph "Build System Integration"
        PYTORCH_NVCC["PYTORCH_NVCC=nvcc-ccache"]
        CXX_VAR["CXX=g++-ccache"]
        CCACHE_DIR["CCACHE_DIR=$SHARED_DIR/ccache"]
    end
    
    subgraph "Cache Statistics"
        CCACHE_S["ccache -s"]
        HITS["Cache hits"]
        MISSES["Cache misses"]
        SIZE["Cache size"]
    end
    
    NVCC_CCACHE --> NVCC_SCRIPT
    GPP_CCACHE --> GPP_SCRIPT
    
    NVCC_SCRIPT --> PYTORCH_NVCC
    GPP_SCRIPT --> CXX_VAR
    
    PYTORCH_NVCC --> CCACHE_DIR
    CXX_VAR --> CCACHE_DIR
    
    CCACHE_DIR --> CCACHE_S
    CCACHE_S --> HITS
    CCACHE_S --> MISSES
    CCACHE_S --> SIZE
```

Sources: [.github/actions/setup-env-build/action.yml:97-117](), [.github/actions/setup-env-build/action.yml:133-139]()

### Dependency Management

The xFormers development environment requires several categories of dependencies managed through requirements files:

| File | Purpose | Key Dependencies |
|------|---------|-----------------|
| `requirements-test.txt` | Testing and code quality | `pytest`, `black`, `mypy`, `flake8` [ requirements-test.txt:5-20 ]() |
| `requirements.txt` | Core dependencies | Base library requirements [ requirements-test.txt:2 ]() |

**Test Dependencies:**
- **pytest** (9.0.3): Test runner with extensions like `pytest-cov`, `pytest-timeout`, and `pytest-random-order` [ requirements-test.txt:17-20 ]().
- **Static Analysis**: `black` (26.3.1), `ufmt` (2.8.0), `mypy` (1.10.0), `flake8` (6.1.0) [ requirements-test.txt:6-12 ]().
- **Optional Dependencies**: `fairscale` (≥0.4.5), `scipy` (≥1.7) for MoE tests [ requirements-test.txt:23-24 ]().

Sources: [requirements-test.txt:1-28]()

## CI/CD Pipeline

### GitHub Actions Workflows

The xFormers CI/CD system uses GitHub Actions with a matrix strategy to test and build across multiple configurations.

**GPU Test Runner Configuration:**

| Runner | GPU | SM Arch | Use Case |
|--------|-----|---------|----------|
| `h100-256GB` | H100 | 9.0a | Flash Attention 3, latest features [ .github/workflows/gpu_test_gh.yml:30-31 ]() |
| `4-core-ubuntu-gpu-t4` | T4 | 7.5 | Minimum supported GPU [ .github/workflows/gpu_test_gh.yml:32-33 ]() |

Sources: [.github/workflows/gpu_test_gh.yml:1-106]()

### Build Verification Checks

The CI pipeline includes several verification steps to ensure build quality:

**PyTorch Stable API Check:**
Ensures that non-stable PyTorch symbols (e.g., from `at::`, `c10::`) do not leak into the `xformers/_C.so` shared library [ .github/workflows/gpu_test_gh.yml:91-94 ]().

**CUDA Context Initialization Check:**
Verifies that importing `xformers` does not prematurely initialize the CUDA context [ .github/workflows/gpu_test_gh.yml:86-90 ]().

Sources: [.github/workflows/gpu_test_gh.yml:86-94](), [.github/actions/setup-env-build/action.yml:144-148]()

## Testing Framework

### Selective CI System

The selective CI system analyzes code changes to determine which tests need to run, significantly reducing CI time for Pull Requests.

**Selective CI Component Mapping:**

| Component | Files Monitored | Dependencies |
|-----------|-----------------|--------------|
| `attention` | `tests/test_mem_eff_attention.py`, etc. | `xformers/ops/fmha/*`, `third_party/cutlass` [ .github/selective_ci/selective_ci.py:36-53 ]() |
| `sp24` | `tests/test_sparsity24.py` | `xformers/ops/sp24.py` [ .github/selective_ci/selective_ci.py:58-66 ]() |
| `sequence_parallel_fused` | `tests/test_seqpar.py` | `xformers/ops/sequence_parallel_fused_ops.py` [ .github/selective_ci/selective_ci.py:68-79 ]() |

**Logic Flow:**
1. Identify modified files between `HEAD` and `base_commit` [ .github/selective_ci/selective_ci.py:121-125 ]().
2. Check if modified files match a component's `files` or `dependencies` [ .github/selective_ci/selective_ci.py:134-138 ]().
3. If no match, delete the component's test files to skip them in the test runner [ .github/selective_ci/selective_ci.py:144-148 ]().

Sources: [.github/selective_ci/selective_ci.py:1-157]()

### Multiprocessing Utilities

For distributed and sequence parallel testing, xFormers uses a custom `SafeMpContext` based on the `spawn` method to manage child processes and handle clean exits [ tests/multiprocessing_utils.py:17-19 ]().

Sources: [tests/multiprocessing_utils.py:17-68]()

## Code Quality Standards

### Pre-commit Hooks

The project enforces code quality through pre-commit hooks configured in `.pre-commit-config.yaml`.

**Active Hooks:**
- **Basic Checks**: Trailing whitespace, AST validation, merge conflict detection, and large file prevention [ .pre-commit-config.yaml:10-17 ]().
- **Formatting**: `ufmt` (combining `black` and `usort`) for consistent Python styling [ .pre-commit-config.yaml:19-25 ]().
- **Linting**: `flake8` with `flake8-copyright` [ .pre-commit-config.yaml:27-31 ]().
- **Type Checking**: `mypy` integration [ .pre-commit-config.yaml:33-36 ]().

Sources: [.pre-commit-config.yaml:1-37]()

### Contribution Guidelines

Contributors are expected to follow specific commit message formats consisting of a **type** (feat, fix, cleanup, refactor, perf, test, chore, docs) and a **subject** [ CONTRIBUTING.md:119-148 ]().

Sources: [CONTRIBUTING.md:1-153]()

---

