<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 11 Testing and Continuous Integration · fetched 2026-11-19 -->

# Testing and Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-tinygrad/action.yml](.github/actions/setup-tinygrad/action.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [extra/hcq/hcq_smi.py](extra/hcq/hcq_smi.py)
- [test/external/speed_v_theoretical.py](test/external/speed_v_theoretical.py)
- [tinygrad/helpers.py](tinygrad/helpers.py)
- [tinygrad/runtime/support/compiler_cuda.py](tinygrad/runtime/support/compiler_cuda.py)
- [tinygrad/runtime/support/compiler_qcom.py](tinygrad/runtime/support/compiler_qcom.py)
- [tinygrad/runtime/support/compileserver.py](tinygrad/runtime/support/compileserver.py)

</details>



This page provides an overview of tinygrad's testing infrastructure, continuous integration (CI) workflows, and continuous benchmarking systems. These systems ensure mathematical correctness, cross-backend compatibility, and peak hardware performance across diverse compute substrates.

## Overview

Tinygrad employs a multi-layered testing strategy that bridges high-level `Tensor` operations with low-level hardware execution. The infrastructure is designed to validate the entire compilation pipeline—from `UOp` graph rewrites to device-specific kernel generation—across CPUs, GPUs, and specialized accelerators.

**Key Infrastructure Components:**
- **Unit Testing Framework**: Core logic validation across `test/unit/`, `test/backend/`, `test/null/`, and `test/device/` directories. For details, see [Unit Testing Framework](#11.1).
- **Continuous Integration (CI)**: Automated GitHub Actions workflows that run on every pull request and push to master, covering linting, type checking, and functional tests [[.github/workflows/test.yml:10-15]](.github/workflows/test.yml).
- **Performance Benchmarking**: Automated performance regression detection and peak TFLOPS validation on self-hosted hardware. For details, see [Performance Benchmarking](#11.3).
- **Custom Kernel Libraries and Optimization Strategies**: Verification of BEAM search, hand-coded heuristics, and tensor core utilization. For details, see [Custom Kernel Libraries and Optimization Strategies](#11.4).
- **Process Replay**: A consistency validation system that records and replays graph transformations to detect regressions in the optimizer by comparing `HEAD` against `master` [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml).

Sources: [[.github/workflows/test.yml:10-15]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml)

## CI/CD Workflows

Tinygrad's CI is primarily driven by GitHub Actions, organized into functional jobs that target different layers of the stack. Environment setup is standardized via the `setup-tinygrad` composite action, which manages `uv` caching, Python dependencies, and hardware-specific toolchains [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml).

### Test Workflow Hierarchy

```mermaid
graph TD
  subgraph "Quality Control"
    DocsJob["Docs"]
    TorchBackendJob["Torch Backend Tests"]
    TorchBackendTrainJob["Torch Backend Training"]
  end

  subgraph "Functional Validation"
    PythonBackendJob["Python Backend"]
  end

  subgraph "Platform Specific Tests"
    MacOSUnitJob["MacOS unit"]
    MacOSUnitMockJob["MacOS unit mock"]
    MacOSMetalJob["MacOS DEV METAL"]
    MacOSOtherDevJob["MacOS DEV ..."]
    WindowsDevJob["Windows DEV ..."]
  end

  DocsJob --> TorchBackendJob
  TorchBackendJob --> TorchBackendTrainJob
  TorchBackendTrainJob --> PythonBackendJob
  PythonBackendJob --> MacOSUnitJob
  MacOSUnitJob --> MacOSUnitMockJob
  MacOSUnitMockJob --> MacOSMetalJob
  MacOSMetalJob --> MacOSOtherDevJob
  MacOSOtherDevJob --> WindowsDevJob
```
Sources: [[.github/workflows/test.yml:23-139]](.github/workflows/test.yml), [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml)

**Key CI Jobs:**

- **Docs (`docs`)**: Builds the wheel and validates `beautiful_mnist.py` as an external package, ensuring the core library remains lightweight and functional with zero external dependencies [[.github/workflows/test.yml:23-58]](.github/workflows/test.yml).
- **Torch Backend (`torchbackend`, `torchbackendtrain`)**: Validates the `TINY_BACKEND=1` integration, allowing tinygrad to serve as a backend for PyTorch, including multi-GPU and kernel fusion tests [[.github/workflows/test.yml:63-102]](.github/workflows/test.yml).
- **Python Backend (`bepython`)**: Uses the pure Python emulator (`DEV=PYTHON`) to test dtypes and ops. This includes emulating hardware-specific Tensor Cores for Metal, AMD (gfx1100, gfx950, gfx1201), and NVIDIA (sm_80) [[.github/workflows/test.yml:104-139]](.github/workflows/test.yml).

Sources: [[.github/workflows/test.yml:23-139]](.github/workflows/test.yml), [[.github/actions/setup-tinygrad/action.yml:55-130]](.github/actions/setup-tinygrad/action.yml)

## Logic and Model Validation

Tinygrad employs specific tools to ensure the correctness of complex model architectures and external format imports.

- **Process Replay**: Captures `UOp` graphs and compares the output of `to_program` between the current branch and `master` [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml). It detects changes in generated kernel code and is enforced via `ASSERT_PROCESS_REPLAY=1` [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml). The `test/external/process_replay/reset.py` script is used to clear replay data [[.github/workflows/benchmark.yml:117]](.github/workflows/benchmark.yml).
- **Compiler Servers**: For certain compilers like QCOM and CUDA, a server process handles compilation to support cross-architecture and containerized environments [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py). This ensures consistent binary generation across CI runners.

Sources: [[.github/workflows/benchmark.yml:5-6,117]](.github/workflows/benchmark.yml), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py)

## Continuous Benchmarking

Performance is tracked on self-hosted runners equipped with specific hardware, including Mac (Metal), NVIDIA (NV), and AMD (AMD) [[.github/workflows/benchmark.yml:84-91]](.github/workflows/benchmark.yml).

### Performance Tracking Metrics

Tinygrad tracks hardware utilization and step times during benchmark runs:

| Metric                | Code Entity       | Description                                                                |
|-----------------------|-------------------|----------------------------------------------------------------------------|
| **Memory Limits**      | `MAX_BUFFER_SIZE` | Enforced in CI (e.g., 300MB) to ensure tests fit within runner memory [[.github/actions/setup-tinygrad/action.yml:65]](.github/actions/setup-tinygrad/action.yml). |
| **Step Time**          | `ASSERT_MIN_STEP_TIME` | Ensures model training/inference speed does not regress [[.github/workflows/benchmark.yml:156,160]](.github/workflows/benchmark.yml). |
| **Process Replay**     | `CAPTURE_PROCESS_REPLAY` | Captures data during benchmarks for later validation [[.github/workflows/benchmark.yml:5]](.github/workflows/benchmark.yml). |

Sources: [[.github/actions/setup-tinygrad/action.yml:65]](.github/actions/setup-tinygrad/action.yml), [[.github/workflows/benchmark.yml:5,156,160]](.github/workflows/benchmark.yml)

## Testing Infrastructure and Code Entities

The following diagram maps the natural language testing concepts to the specific code entities and files implementing them:

```mermaid
graph LR
    subgraph "CI Workflows"
        TestWorkflow[".github/workflows/test.yml"]
        BenchmarkWorkflow[".github/workflows/benchmark.yml"]
    end

    subgraph "Setup Actions"
        SetupTinygrad[".github/actions/setup-tinygrad/action.yml"]
    end

    subgraph "Core Testing Components"
        TestHelpers["tinygrad/helpers.py"]
        TestUnit["test/unit/"]
        TestBackend["test/backend/"]
        TestNull["test/null/"]
        TestDevice["test/device/"]
        TestOpt["test/opt/"]
        TestModels["test/models/"]
        ProcessReplay["test/external/process_replay/"]
        MockGPU["test/mockgpu/"]
    end

    subgraph "Compiler Support"
        CompilerCuda["tinygrad/runtime/support/compiler_cuda.py"]
        CompilerQcom["tinygrad/runtime/support/compiler_qcom.py"]
        CompileServer["tinygrad/runtime/support/compileserver.py"]
    end

    TestWorkflow --> SetupTinygrad
    BenchmarkWorkflow --> SetupTinygrad

    SetupTinygrad -- "installs deps for" --> TestUnit
    SetupTinygrad -- "installs deps for" --> TestBackend
    SetupTinygrad -- "installs deps for" --> TestNull
    SetupTinygrad -- "installs deps for" --> TestDevice
    SetupTinygrad -- "installs deps for" --> TestOpt
    SetupTinygrad -- "installs deps for" --> TestModels

    TestUnit -- "uses" --> TestHelpers
    TestNull -- "includes" --> MockGPU

    ProcessReplay -- "captures and asserts" --> BenchmarkWorkflow
    CompilerCuda -- "used by backend" --> CompilerCuda
    CompilerQcom -- "used by backend" --> CompilerQcom
    CompileServer -- "provides service for" --> CompileServer
```
Sources: [[.github/workflows/test.yml:1-156]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:1-123]](.github/workflows/benchmark.yml), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py)

**Code Mapping Details:**

- **Process Replay**: The `CAPTURE_PROCESS_REPLAY` environment variable controls capture during tests and benchmarks [[.github/workflows/test.yml:5]](.github/workflows/test.yml); validation is enabled via `ASSERT_PROCESS_REPLAY` [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml).
- **Helper Functions**: Common utilities used across the library and tests are defined in `tinygrad/helpers.py` [[tinygrad/helpers.py:1-108]](tinygrad/helpers.py).
- **Compiler Servers**: The generic compiler server implemented in `compileserver.py` supports compilations triggered remotely or inside containers, used by CUDA and QCOM backends [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py), [[tinygrad/runtime/support/compiler_cuda.py:46-63]](tinygrad/runtime/support/compiler_cuda.py), [[tinygrad/runtime/support/compiler_qcom.py:10-44]](tinygrad/runtime/support/compiler_qcom.py).

Sources: [[.github/workflows/test.yml:5]](.github/workflows/test.yml), [[.github/workflows/benchmark.yml:6]](.github/workflows/benchmark.yml), [[tinygrad/helpers.py:1-108]](tinygrad/helpers.py), [[tinygrad/runtime/support/compileserver.py:1-13]](tinygrad/runtime/support/compileserver.py), [[tinygrad/runtime/support/compiler_cuda.py:46-63]](tinygrad/runtime/support/compiler_cuda.py), [[tinygrad/runtime/support/compiler_qcom.py:10-44]](tinygrad/runtime/support/compiler_qcom.py)

## Sub-Pages

For more detailed information on specific testing and CI topics, refer to the following sub-pages:

- [Unit Testing Framework](#11.1) — Test organization across `test/unit/`, `test/backend/`, `test/null/`, `test/device/`, `test/opt/`, `test/models/`; shared `test/helpers.py`; process replay validation; and CI workflow jobs.
- [GPU Emulation and MockGPU](#11.2) — The `test/mockgpu/` infrastructure simulating AMD/NV/CUDA/AM drivers and USB devices, the AMD shader emulator (`emu.py`, `pcode.py`), and `test/amd` hardware instruction tests.
- [Performance Benchmarking](#11.3) — Continuous benchmarking infrastructure across hardware platforms, `speed_v_theoretical.py` for peak performance validation, GEMM benchmark tooling in `extra/gemm/`, and `mmapeak`.
- [Custom Kernel Libraries and Optimization Strategies](#11.4) — BEAM search and heuristic kernel search, tensor cores, plus the `extra/thunder/` ThunderKittens-style tile DSL and handwritten Flash Attention / GEMM / MoE kernels for AMD, CUDA and Metal, and `extra/gptoss_kernels` & `extra/llama_kernels`.

Sources: [[.github/workflows/test.yml:1-156]](.github/workflows/test.yml)

---

