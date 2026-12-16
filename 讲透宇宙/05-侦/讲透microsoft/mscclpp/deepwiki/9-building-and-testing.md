<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 9 Building and Testing · fetched 2026-11-24 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/integration-test.yml](.azure-pipelines/integration-test.yml)
- [.azure-pipelines/multi-nodes-test.yml](.azure-pipelines/multi-nodes-test.yml)
- [.azure-pipelines/ut.yml](.azure-pipelines/ut.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/deploy/deploy.sh](test/deploy/deploy.sh)

</details>



This page covers the MSCCL++ build system configuration, library compilation, comprehensive testing infrastructure, and development workflow. MSCCL++ utilizes a unified build system for both NVIDIA and AMD platforms and includes a robust suite of unit, multi-process, and performance tests.

For details on specific areas, see the child pages:
- [Build System](#9.1) — Detailed CMake configuration, GPU detection, and dependency management.
- [Testing Infrastructure](#9.2) — Coverage of unit tests, multi-process tests, and benchmarks.
- [CI/CD Pipeline](#9.3) — Azure Pipelines and GitHub Actions integration.

## Build System Overview

The MSCCL++ build system is based on CMake and is designed to handle cross-platform GPU development. It automatically detects the hardware environment (NVIDIA CUDA or AMD ROCm) and configures the compilation flags accordingly [CMakeLists.txt:75-102]().

```mermaid
flowchart TB
    subgraph "Input Space"
        V["VERSION file"]
        C["CMakeLists.txt"]
        OPT["Build Options"]
    end

    subgraph "Logic Space (CMake)"
        DET["CheckNvidiaGpu / CheckAmdGpu"]
        FEAT["Feature Configuration"]
        DEP["Dependency Resolution"]
    end

    subgraph "Code Entity Space (Targets)"
        OBJ["mscclpp_obj (Object Lib)"]
        SH["mscclpp (Shared Lib)"]
        ST["mscclpp_static (Static Lib)"]
        UT["unit_tests (Executable)"]
    end

    V --> DET
    C --> DET
    OPT --> FEAT
    DET --> FEAT
    FEAT --> DEP
    DEP --> OBJ
    OBJ --> SH
    OBJ --> ST
    ST --> UT
```
**Build System Flow**

Sources: [CMakeLists.txt:4-102](), [test/CMakeLists.txt:42-53]()

### GPU Detection and Configuration
The build system prioritizes NVIDIA/CUDA if both platforms are detected [CMakeLists.txt:79-82](). It also supports a bypass mode (`MSCCLPP_BYPASS_GPU_CHECK`) for containerized builds or environments where GPUs are not accessible during compilation [CMakeLists.txt:63-74]().

- **CUDA:** Requires version 11.8 or higher. It automatically sets architectures (e.g., SM80, SM90) based on the toolkit version [CMakeLists.txt:170-182]().
- **ROCm:** Uses `hipcc` and sets the `__HIP_PLATFORM_AMD__` definition [test/CMakeLists.txt:13-20]().

Sources: [CMakeLists.txt:63-102](), [test/CMakeLists.txt:13-20]()

## Testing Infrastructure

MSCCL++ employs a tiered testing strategy to ensure correctness and performance across various transport layers and collective algorithms.

### Test Categories
| Test Type | Description | Target/Script |
|-----------|-------------|---------------|
| **Unit Tests** | Single-process functional tests for core components. | `unit_tests` [test/CMakeLists.txt:48-52]() |
| **Multi-Process Unit Tests** | Tests requiring MPI coordination to validate inter-process logic. | `mp_unit_tests` [test/CMakeLists.txt:55-59]() |
| **Collective Benchmarks** | Performance validation for AllReduce, AllGather, etc. | `mscclpp-test` [test/CMakeLists.txt:61-62]() |
| **Integration Tests** | End-to-end validation in real GPU clusters. | `integration-test.yml` [.azure-pipelines/integration-test.yml:29-69]() |

### Multi-Process Execution
Most tests use MPI for synchronization and rank discovery. The `add_test_executable` function in CMake wraps these tests with a `run_mpi_test.sh` script to facilitate execution across multiple ranks [test/CMakeLists.txt:22-31]().

Sources: [test/CMakeLists.txt:22-62](), [.azure-pipelines/ut.yml:31-151]()

## CI/CD and Quality Assurance

The codebase is continuously validated through Azure Pipelines and GitHub Actions.

```mermaid
flowchart LR
    subgraph "Quality Gates"
        direction TB
        QL["CodeQL Analysis"]
        UT["Unit Tests (A100/H100/MI300X)"]
        IT["Integration Tests"]
        MN["Multi-Node Tests"]
    end

    subgraph "Environments"
        direction TB
        C11["CUDA 11.8"]
        C12["CUDA 12.9"]
        R6["ROCm 6.2"]
    end

    QL --- C11
    UT --- C12
    IT --- R6
    MN --- C12
```
**CI Validation Matrix**

- **CodeQL:** Performs static analysis for C++ and Python to identify security vulnerabilities [.github/workflows/codeql-analysis.yml:28-117]().
- **Multi-Node Testing:** Automated deployment to VM Scale Sets to run tests across nodes using `parallel-ssh` and Docker [test/deploy/deploy.sh:24-62]().
- **Performance Baselines:** Integration tests compare current results against baseline files (e.g., `perf_ndmv5.jsonl`) to detect regressions [.azure-pipelines/integration-test.yml:67]().

Sources: [.github/workflows/codeql-analysis.yml:1-117](), [.azure-pipelines/multi-nodes-test.yml:26-96](), [test/deploy/deploy.sh:1-64]()

## Development Workflow

Contributors can use the provided Dockerfiles and devcontainer configurations to establish a consistent environment. The build supports code coverage reporting using `lcov` when `MSCCLPP_ENABLE_COVERAGE` is enabled [CMakeLists.txt:105-154]().

**Key Build Options:**
- `MSCCLPP_BUILD_TESTS`: Enables building the test suite [CMakeLists.txt:50]().
- `MSCCLPP_BUILD_PYTHON_BINDINGS`: Compiles the Python interface [CMakeLists.txt:51]().
- `MSCCLPP_NPKIT_FLAGS`: Enables NpKit profiling instrumentation [CMakeLists.txt:58]().

Sources: [CMakeLists.txt:49-61](), [CMakeLists.txt:105-154]()

---

