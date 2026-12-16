<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 9 Development and Deployment · fetched 2026-11-17 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd-ci.yml](.github/workflows/amd-ci.yml)
- [.github/workflows/checkstyle.yml](.github/workflows/checkstyle.yml)
- [.github/workflows/intel-ci.yml](.github/workflows/intel-ci.yml)
- [.github/workflows/merge-queue-failure.yml](.github/workflows/merge-queue-failure.yml)
- [.github/workflows/nvi-ci.yml](.github/workflows/nvi-ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [dev/modal/tests.py](dev/modal/tests.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the development workflow, build system, and CI/CD pipeline for the Liger Kernel project. It provides guidance for developers contributing to the project, including project structure, package configuration, automated testing infrastructure, and debugging tools.

For information about the testing framework and validation procedures, see [Testing and Quality Assurance](#8). For details about kernel implementations, see [Optimized Kernels](#4).

## Project Structure and Build System

The Liger Kernel project uses a modern Python packaging setup with hardware-aware dependency management and a two-wheel architecture. For deep technical details on the build system and src layout, see [Project Structure and Build System](#9.1).

### Package Configuration

**Package Metadata and Build System**

```mermaid
graph TB
    A["pyproject.toml"] --> B["build-system"]
    A --> C["project"]
    A --> D["tool configurations"]
    
    B --> E["setuptools>=42"]
    B --> F["wheel"]
    B --> G["setuptools-scm"]
    
    C --> H["name: liger_kernel"]
    C --> I["version: 0.8.2"]
    C --> J["dynamic dependencies"]
    
    D --> K["tool.pytest.ini_options"]
    D --> L["tool.coverage"]
    D --> M["tool.ruff"]
    
    K --> N["pythonpath, log_cli, testpaths"]
    L --> O["branch coverage, parallel execution"]
    M --> P["line-length: 120, target: py310"]
```

The [pyproject.toml:1-79]() file centralizes all package configuration:

| Configuration Section | Purpose | Key Settings |
|----------------------|---------|--------------|
| `[build-system]` | Package building | `setuptools>=42`, `wheel`, `setuptools-scm` |
| `[project]` | Package metadata | `name`, `version: 0.8.2`, `dynamic dependencies` |
| `[tool.setuptools]` | Package discovery | `package-dir: {"": "src"}`, include `liger_kernel*` |
| `[tool.pytest.ini_options]` | Test configuration | `pythonpath`, `testpaths: ["test/"]`, log level |
| `[tool.coverage]` | Coverage reporting | Branch coverage, parallel execution (multiprocessing) |
| `[tool.ruff]` | Code quality | Line length 120, Python 3.10, lint/format rules |

Sources: [pyproject.toml:1-79]()

### Hardware-Aware Dependency Management

The `setup.py` implements automatic hardware detection to determine appropriate `torch` and `triton` versions.

**Detection Logic** [setup.py:106-131]():

1. **NVIDIA CUDA**: Executes `nvidia-smi` command.
2. **AMD ROCm**: Executes `rocm-smi` command.
3. **Intel XPU**: Checks `xpu-smi` or `sycl-ls` [setup.py:71-89]().
4. **Ascend NPU**: Checks `npu-smi info` [setup.py:92-103]().
5. **CPU Fallback**: Returns "cpu" if no GPU detected.

**Platform-Specific Dependencies** [setup.py:11-30]():

| Platform | Dependencies |
|----------|--------------|
| `cuda` or `cpu` | `torch>=2.1.2`, `triton>=2.3.1` |
| `rocm` | `triton>=3.0.0` |
| `xpu` | `torch>=2.6.0` |
| `npu` | `torch==2.7.1`, `torch_npu==2.7.1`, `triton-ascend==3.2.1` |

**Optional Dependency Groups** [setup.py:32-68]():
- `cutedsl`: `nvidia-cutlass-dsl>=4.6.0`, `apache-tvm-ffi>=0.1.0` (for B200/H100 native kernels).
- `cutile`: `cuda-tile`.
- `dev`: Comprehensive suite including `transformers>=4.52.0`, `ruff`, `pytest`, and `prek`.

Sources: [setup.py:11-68](), [setup.py:106-131]()

### Development Automation with Makefile

The [Makefile:1-88]() provides standardized development commands:

- `make checkstyle` [Makefile:34-41](): Runs `ruff check` and `ruff format` to ensure code quality.
- `make test` [Makefile:7-11](): Runs unit tests, ignoring convergence and CuTe DSL tests.
- `make test-convergence` [Makefile:45-52](): Executes convergence tests in both fp32 and bf16 with `HF_DATASETS_OFFLINE=1`.
- `make test-cutedsl` [Makefile:15-16](): Runs CuTe DSL specific tests using `LIGER_KERNEL_IMPL=cutedsl`.
- `make run-benchmarks` [Makefile:61-69](): Executes all benchmark scripts in `benchmark/scripts/`.

Sources: [Makefile:1-88]()

## CI/CD Pipeline

The project utilizes GitHub Actions and Modal cloud to ensure stability across hardware backends. For a detailed breakdown of workflows, see [CI/CD Pipeline](#9.2).

### Multi-Platform CI

```mermaid
graph TB
    subgraph "GitHub Actions"
        A["NVIDIA GPU (via Modal)"]
        B["AMD GPU (linux-mi300)"]
        C["Intel GPU (linux-max1550)"]
        D["Checkstyle"]
    end
    
    A --> E["modal run liger_correctness_tests"]
    B --> F["make test + test-convergence"]
    C --> G["container: intel/oneapi-basekit"]
    D --> H["make checkstyle"]
    
    subgraph "Modal Cloud"
        E --> I["H100! GPU"]
        I --> J["transformers 4.52.0 (oldest)"]
        I --> K["transformers latest"]
    end
```

**Workflow Highlights**:
- **NVIDIA GPU CI**: Uses Modal to run tests on H100 GPUs [nvi-ci.yml:1-121](). It tests against both the latest and the oldest supported transformers versions (4.52.0) [dev/modal/tests.py:9-13]().
- **AMD GPU CI**: Runs on `linux-mi300-gpu-1` runners using ROCm 7.1 [amd-ci.yml:33-62]().
- **Intel GPU CI**: Uses a privileged container with `intel/oneapi-basekit` to access XPU devices [intel-ci.yml:27-64]().
- **Merge Queue Failure Handler**: Automatically comments on and reopens PRs if they fail during the merge group validation [merge-queue-failure.yml:1-79]().

Sources: [.github/workflows/nvi-ci.yml](), [.github/workflows/amd-ci.yml](), [.github/workflows/intel-ci.yml](), [dev/modal/tests.py](), [.github/workflows/merge-queue-failure.yml]()

## Contributing Guide

Developers are encouraged to contribute new model support and kernel optimizations. For a complete guide, see [Contributing Guide](#9.3).

### Development Workflow
1. **Setup**: Install with dev extras: `pip install -e ".[dev]"` [setup.py:53]().
2. **Formatting**: Use `ruff` as configured in [pyproject.toml:49-79]().
3. **Testing**: New kernels must include unit tests in `test/` and convergence tests in `test/convergence/` [Makefile:45-52]().
4. **AI Skill**: Use the `liger-autopatch` AI skill for automated model patching assistance.

Sources: [pyproject.toml:49-79](), [Makefile:1-52]()

## Environment Reporting and Debugging

For issues related to specific hardware or library versions, Liger Kernel provides utilities to capture environment state. For debugging strategies and reporting templates, see [Environment Reporting and Debugging](#9.4).

- **Environment Report**: Use the `print_env_report` utility to gather diagnostic info (PyTorch version, Triton version, detected hardware).
- **Checkstyle**: Ensure local environment matches CI by running `make checkstyle` which uses requirements from `dev/fmt-requirements.txt` [checkstyle.yml:36]().

Sources: [.github/workflows/checkstyle.yml:36](), [dev/fmt-requirements.txt:1]()

---

