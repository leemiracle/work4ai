<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 6 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format-ignore](.clang-format-ignore)
- [.isort.cfg](.isort.cfg)
- [CONTRIBUTE.md](CONTRIBUTE.md)

</details>



This page provides an overview of the development infrastructure, tools, and workflows for contributing to or learning from LeetCUDA. It covers code quality standards, build processes, performance validation, and contribution guidelines. For specific details on adding new kernels and code style, see [Contributing to LeetCUDA](#6.1). For build system details, see [Building and Compilation](#6.2). For performance testing, see [Benchmarking Tools](#6.3).

## Overview

LeetCUDA is primarily a learning-oriented repository following the philosophy of "using first, then using well" [CONTRIBUTE.md:4](). The development infrastructure supports both learners implementing kernels for educational purposes and contributors adding optimized implementations. The system provides pre-commit hooks, benchmarking tools, visualization utilities, and integration with external high-performance libraries.

**Sources:** [CONTRIBUTE.md:1-33]()

## Development Workflow

The complete development cycle involves forking the repository, setting up development tools, implementing kernels, validating performance, and submitting contributions through pull requests.

### Development Cycle Overview

```mermaid
graph TB
    subgraph "Repository Setup"
        FORK["Fork xlite-dev/LeetCUDA<br/>to personal GitHub"]
        CLONE["git clone<br/>personal fork"]
        SUBMODULE["git submodule update<br/>--init --recursive --force"]
    end
    
    subgraph "Development Environment"
        PRECOMMIT_INSTALL["pip3 install pre-commit<br/>pre-commit install"]
        BRANCH["git checkout -b<br/>feature-branch"]
    end
    
    subgraph "Implementation Phase"
        KERNEL_DIR["Create kernel in<br/>kernels/kernel_type/"]
        IMPL_FILE["Implement .cu file<br/>with CUDA kernels"]
        BIND_FILE["Add PyBind11 bindings<br/>for Python interface"]
        TEST_FILE["Add test/benchmark<br/>in Python"]
    end
    
    subgraph "Quality Assurance"
        PRECOMMIT_RUN["pre-commit run<br/>--all-files"]
        FORMAT_CHECK["Check .clang-format-ignore<br/>and .isort.cfg"]
        BUILD_TEST["Build and run<br/>unit tests"]
        BENCHMARK["run_benchmark.py<br/>performance validation"]
    end
    
    subgraph "Submission"
        COMMIT["git commit -m<br/>'feat: add xxx kernel'"]
        PUSH["git push origin<br/>feature-branch"]
        PR["Open Pull Request<br/>to LeetCUDA:main"]
    end
    
    FORK --> CLONE
    CLONE --> SUBMODULE
    SUBMODULE --> PRECOMMIT_INSTALL
    PRECOMMIT_INSTALL --> BRANCH
    BRANCH --> KERNEL_DIR
    KERNEL_DIR --> IMPL_FILE
    IMPL_FILE --> BIND_FILE
    BIND_FILE --> TEST_FILE
    TEST_FILE --> PRECOMMIT_RUN
    PRECOMMIT_RUN --> FORMAT_CHECK
    FORMAT_CHECK --> BUILD_TEST
    BUILD_TEST --> BENCHMARK
    BENCHMARK --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
```

**Sources:** [CONTRIBUTE.md:10-32]()

## Code Quality Standards

LeetCUDA enforces code quality through automated pre-commit hooks that check formatting, linting, and style consistency before commits are accepted.

### Pre-commit Configuration

| Component | Purpose | Configuration File |
|-----------|---------|-------------------|
| `pre-commit` | Git hook framework | `.pre-commit-config.yaml` |
| `clang-format` | C++/CUDA code formatting | `.clang-format` |
| `clang-format-ignore` | Exclude specific directories | `.clang-format-ignore` |
| `isort` | Python import sorting | `.isort.cfg` |
| `black` | Python code formatting | Profile configured in `.isort.cfg` |

The pre-commit system is installed and activated using:

```bash
pip3 install pre-commit
pre-commit install
pre-commit run --all-files
```

**Sources:** [CONTRIBUTE.md:6-20](), [.clang-format-ignore:1-5](), [.isort.cfg:1-3]()

### Formatting Exclusions

Certain directories are excluded from automatic formatting to preserve upstream code style:

```mermaid
graph LR
    subgraph "Formatted Directories"
        KERNELS["kernels/"]
        TESTS["tests/"]
        SCRIPTS["scripts/"]
    end
    
    subgraph "Excluded from Formatting"
        FFPA["ffpa-attn-mma/"]
        HGEMM["hgemm-tensorscores-mma/"]
        THIRD["third-party/"]
        SLIDES["slides/"]
    end
    
    CLANG_IGNORE[".clang-format-ignore"]
    
    CLANG_IGNORE -.excludes.-> FFPA
    CLANG_IGNORE -.excludes.-> HGEMM
    CLANG_IGNORE -.excludes.-> THIRD
    CLANG_IGNORE -.excludes.-> SLIDES
```

**Sources:** [.clang-format-ignore:1-5]()

## Project Structure and Organization

Understanding the repository structure is essential for adding new kernels and navigating the codebase effectively.

### Directory Layout and Purpose

```mermaid
graph TB
    subgraph "LeetCUDA Repository Root"
        README["README.md<br/>Main documentation"]
        CONTRIBUTE["CONTRIBUTE.md<br/>Developer guide"]
        
        subgraph "Kernel Implementations"
            KERNELS_DIR["kernels/"]
            ELEM["kernels/elementwise/<br/>Easy kernels"]
            ACTIV["kernels/activations/<br/>Easy kernels"]
            NORM["kernels/norm/<br/>Medium kernels"]
            TRANS["kernels/transpose/<br/>Medium kernels"]
            REDUCE["kernels/reduce/<br/>Medium kernels"]
            GEMM["kernels/gemm/<br/>Hard kernels"]
            ATTN["kernels/attention/<br/>Hard+ kernels"]
        end
        
        subgraph "External High-Performance Libs"
            FFPA_DIR["ffpa-attn-mma/<br/>Submodule: Hard++ FFPA"]
            HGEMM_DIR["hgemm-tensorscores-mma/<br/>Submodule: Hard HGEMM"]
            THIRD["third-party/<br/>CUTLASS, etc."]
        end
        
        subgraph "Development Tools"
            SCRIPTS["scripts/<br/>Visualization tools"]
            BENCH["benchmarks/<br/>Performance tests"]
        end
        
        subgraph "Configuration"
            PRECOMMIT_CFG[".pre-commit-config.yaml"]
            CLANG_FMT[".clang-format"]
            CLANG_IGN[".clang-format-ignore"]
            ISORT[".isort.cfg"]
        end
    end
    
    CONTRIBUTE -.references.-> ELEM
    ELEM -.example for.-> CONTRIBUTE
    
    PRECOMMIT_CFG --> CLANG_FMT
    PRECOMMIT_CFG --> ISORT
    CLANG_FMT --> CLANG_IGN
```

**Sources:** [CONTRIBUTE.md:23](), [.clang-format-ignore:1-5]()

## Kernel Development Template

New kernels should follow the established patterns in existing kernel directories. The `kernels/elementwise/` directory serves as the canonical example for structure and organization.

### Kernel Directory Structure

A typical kernel implementation directory contains:

| File Type | Purpose | Example |
|-----------|---------|---------|
| `*.cu` | CUDA kernel implementation | `elementwise_f32.cu` |
| `*.cuh` | Header files with declarations | `elementwise.cuh` |
| Python binding | PyBind11 interface | Inline in `.cu` or separate |
| Test script | Validation and correctness | `test_elementwise.py` |
| Benchmark script | Performance measurement | `benchmark_elementwise.py` |

### Adding a New Kernel Workflow

```mermaid
graph LR
    subgraph "Step 1: Create Structure"
        DIR["Create kernels/new_kernel/"]
        CU["Add new_kernel.cu"]
        CUH["Add new_kernel.cuh"]
    end
    
    subgraph "Step 2: Implement"
        KERNEL["Write __global__ kernels"]
        LAUNCHER["Write host launcher functions"]
        PYBIND["Add PYBIND11_MODULE"]
    end
    
    subgraph "Step 3: Test"
        TEST_PY["Add test_new_kernel.py"]
        VALIDATE["Validate correctness"]
        BENCH_PY["Add benchmark script"]
    end
    
    subgraph "Step 4: Submit"
        ADD["git add ."]
        COMMIT["git commit -m 'feat: add xxx'"]
        PUSH["git push"]
        PR_OPEN["Open PR"]
    end
    
    DIR --> CU --> CUH
    CUH --> KERNEL --> LAUNCHER --> PYBIND
    PYBIND --> TEST_PY --> VALIDATE --> BENCH_PY
    BENCH_PY --> ADD --> COMMIT --> PUSH --> PR_OPEN
```

**Sources:** [CONTRIBUTE.md:22-32]()

## Build and Test Integration

The build system uses PyTorch's extension mechanism to compile CUDA kernels with appropriate compiler flags and optimization settings.

### Compilation Pipeline

```mermaid
graph TB
    subgraph "Build Process"
        SETUP["setup.py or<br/>torch.utils.cpp_extension"]
        NVCC["nvcc compiler<br/>with flags"]
        GENCODE["--gencode arch=compute_XX<br/>device-specific"]
        SHARED["Build .so library"]
    end
    
    subgraph "Python Integration"
        IMPORT["import kernel_module"]
        TORCH_TENSOR["torch.Tensor inputs"]
        KERNEL_CALL["kernel_module.function()"]
        OUTPUT["torch.Tensor outputs"]
    end
    
    subgraph "Testing"
        UNIT["Unit tests<br/>correctness"]
        PERF["Performance tests<br/>TFLOPS measurement"]
        COMPARE["Comparison with<br/>reference implementations"]
    end
    
    SETUP --> NVCC
    NVCC --> GENCODE
    GENCODE --> SHARED
    SHARED --> IMPORT
    IMPORT --> TORCH_TENSOR
    TORCH_TENSOR --> KERNEL_CALL
    KERNEL_CALL --> OUTPUT
    OUTPUT --> UNIT
    UNIT --> PERF
    PERF --> COMPARE
```

**Sources:** [CONTRIBUTE.md:1-33]()

## Performance Validation Workflow

Performance validation compares kernel implementations against baseline references using standardized benchmarking methodology.

### Benchmarking Components

| Component | Purpose | Metrics |
|-----------|---------|---------|
| `run_benchmark` | Automated performance testing | TFLOPS, latency, throughput |
| Warmup iterations | Eliminate cold start effects | Configurable count |
| Reference baselines | Comparison targets | cuBLAS, cuDNN, FA2, SDPA |
| TFLOPS calculation | Standardized performance metric | Based on theoretical ops |

### Performance Comparison Flow

```mermaid
graph LR
    subgraph "Baseline References"
        CUBLAS["cuBLAS<br/>GEMM reference"]
        FA2["FlashAttention-2<br/>Attention reference"]
        SDPA["SDPA/xFormers<br/>Alternative reference"]
    end
    
    subgraph "LeetCUDA Implementation"
        KERNEL["Custom CUDA kernel"]
        WARMUP["Warmup iterations"]
        MEASURE["Measurement iterations"]
        TFLOPS["Calculate TFLOPS"]
    end
    
    subgraph "Validation"
        COMPARE["Performance ratio<br/>vs baseline"]
        REPORT["Generate report<br/>tables/charts"]
        VALIDATE["Validate correctness<br/>numerical accuracy"]
    end
    
    CUBLAS --> COMPARE
    FA2 --> COMPARE
    SDPA --> COMPARE
    
    KERNEL --> WARMUP
    WARMUP --> MEASURE
    MEASURE --> TFLOPS
    TFLOPS --> COMPARE
    COMPARE --> REPORT
    REPORT --> VALIDATE
```

**Sources:** [CONTRIBUTE.md:1-33]()

## Development Tools and Utilities

LeetCUDA provides specialized tools for debugging and understanding complex memory access patterns and performance characteristics.

### Tool Suite

| Tool | Location | Purpose |
|------|----------|---------|
| Swizzle visualizer | `scripts/` | Visualize SMEM access patterns |
| Benchmark suite | `benchmarks/` | Automated performance testing |
| Pre-commit hooks | `.pre-commit-config.yaml` | Code quality enforcement |
| Profiling scripts | Various | NVIDIA Nsight integration |

### Debugging Memory Patterns

For complex shared memory layouts, especially in GEMM and attention kernels, visualization tools help understand and debug bank conflicts:

```mermaid
graph TB
    subgraph "Swizzle Pattern Analysis"
        LAYOUT["Shared memory layout<br/>with swizzling"]
        VIZ_SCRIPT["print_swizzle_layout.py"]
        OUTPUT["Visual representation<br/>of access pattern"]
        DEBUG["Identify bank conflicts"]
    end
    
    subgraph "Performance Impact"
        CONFLICT["Bank conflict detected"]
        ADJUST["Adjust swizzle parameters"]
        RETEST["Re-benchmark"]
        OPTIMIZE["Improved throughput"]
    end
    
    LAYOUT --> VIZ_SCRIPT
    VIZ_SCRIPT --> OUTPUT
    OUTPUT --> DEBUG
    DEBUG --> CONFLICT
    CONFLICT --> ADJUST
    ADJUST --> RETEST
    RETEST --> OPTIMIZE
```

**Sources:** [CONTRIBUTE.md:1-33]()

## Contribution Philosophy

LeetCUDA emphasizes learning and exploration over absolute performance optimization, following the principle of "using first, then using well".

### Development Priorities

```mermaid
graph LR
    subgraph "Primary Goals"
        LEARN["Learning CUDA<br/>kernel implementation"]
        PRACTICE["Practice optimization<br/>techniques"]
        UNDERSTAND["Understand performance<br/>tradeoffs"]
    end
    
    subgraph "Secondary Goals"
        PERF["Competitive performance<br/>vs baselines"]
        COMPLETE["Feature completeness"]
        DOC["Documentation quality"]
    end
    
    subgraph "Non-Goals"
        PROD["Production-ready<br/>general-purpose library"]
        OPTIMAL["Absolute optimal<br/>performance"]
    end
    
    LEARN --> PRACTICE
    PRACTICE --> UNDERSTAND
    UNDERSTAND --> PERF
    PERF --> COMPLETE
    COMPLETE --> DOC
    
    UNDERSTAND -.not primary.-> PROD
    PERF -.not primary.-> OPTIMAL
```

The repository welcomes any kernel implementation, whether naive or optimized, as each contributes to the learning progression. For production use cases requiring optimal performance, the contribution guide recommends using official implementations like cuBLAS, cuDNN, FlashAttention, or TensorRT [CONTRIBUTE.md:4]().

**Sources:** [CONTRIBUTE.md:3-5]()

## Integration with External Libraries

LeetCUDA integrates several high-performance external libraries as submodules for advanced implementations.

### External Dependency Structure

```mermaid
graph TB
    subgraph "LeetCUDA Core"
        MAIN["Main Repository"]
    end
    
    subgraph "Submodules (Excluded from Formatting)"
        FFPA["ffpa-attn-mma/<br/>FFPA Attention (Hard++)"]
        HGEMM["hgemm-tensorscores-mma/<br/>HGEMM Library (Hard)"]
        CUTLASS["third-party/cutlass<br/>NVIDIA CUTLASS"]
    end
    
    subgraph "Update Process"
        INIT["git submodule update<br/>--init --recursive --force"]
        SYNC["Sync with upstream"]
        BUILD["Build as part of<br/>main project"]
    end
    
    MAIN --> FFPA
    MAIN --> HGEMM
    MAIN --> CUTLASS
    
    FFPA --> INIT
    HGEMM --> INIT
    CUTLASS --> INIT
    INIT --> SYNC
    SYNC --> BUILD
```

These submodules are excluded from formatting [.clang-format-ignore:1-3]() to preserve their original code style and facilitate upstream synchronization.

**Sources:** [.clang-format-ignore:1-5](), [CONTRIBUTE.md:14-15]()

## Quick Reference Commands

### Essential Development Commands

| Task | Command |
|------|---------|
| Fork and clone | `git clone git@github.com:your-github-page/your-fork-LeetCUDA.git` |
| Update submodules | `git submodule update --init --recursive --force` |
| Install pre-commit | `pip3 install pre-commit` |
| Enable hooks | `pre-commit install` |
| Run checks | `pre-commit run --all-files` |
| Create branch | `git checkout -b feature-branch` |
| Commit changes | `git commit -m "feat: add xxx kernel"` |
| Push changes | `git push origin feature-branch` |

### Development Checklist

- [ ] Fork repository and clone locally
- [ ] Update all submodules
- [ ] Install and configure pre-commit hooks
- [ ] Create feature branch
- [ ] Implement kernel following examples in `kernels/elementwise/`
- [ ] Add tests and benchmarks
- [ ] Run pre-commit checks
- [ ] Build and verify correctness
- [ ] Benchmark against baselines
- [ ] Commit with descriptive message
- [ ] Push and open pull request

**Sources:** [CONTRIBUTE.md:10-32]()

---

