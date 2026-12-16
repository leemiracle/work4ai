<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 8 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitmodules](.gitmodules)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides information for developers who want to contribute to or extend the `fouroversix` project. It covers repository structure, development environment setup, build system configuration, testing procedures, and code quality standards.

For information about the internal implementation details of kernels and bindings, see [Implementation Details](#6). For information about using the library as an end-user, see [Getting Started](#2) and [API Reference](#3).

---

## Project Structure

The `fouroversix` repository is organized into several key directories, each serving a specific purpose in the system architecture.

```mermaid
graph TB
    subgraph "Repository Root [/]"
        SrcDir["src/fouroversix/"]
        Scripts["scripts/"]
        Tests["tests/"]
        ThirdParty["third_party/"]
        Config["Config Files"]
    end
    
    subgraph "src/fouroversix/ [Package]"
        API["API Layer<br/>__init__.py<br/>ops.py<br/>ptq.py"]
        Integrations["integrations/<br/>vllm_quantization.py"]
        Kernels["kernels/<br/>triton/"]
        Matmul["matmul/<br/>cutlass/"]
        Quantize["quantize/<br/>cuda/<br/>pytorch/"]
    end
    
    subgraph "third_party/ [Submodules]"
        CUTLASS["cutlass/"]
        Flame["flame/"]
        AWQ["llm-awq/"]
        Qutlass["qutlass/"]
    end
    
    Config --> PyProj["pyproject.toml"]
    Config --> Setup["setup.py"]
    
    SrcDir --> API
    SrcDir --> Integrations
    SrcDir --> Kernels
    SrcDir --> Matmul
    SrcDir --> Quantize
```

For details, see [Project Structure](#8.1).

**Sources:** [.gitmodules:1-22](), [pyproject.toml:1-136](), [setup.py:1-19]()

---

## Development Setup

Setting up a development environment for `fouroversix` requires specific hardware, dependencies, and build tools.

### Prerequisites

**Hardware Requirements:**
- **NVIDIA Blackwell GPU**: Required for hardware-native NVFP4 support (CUDA/CUTLASS backends).
- **CUDA Toolkit**: Version 12.8+ is recommended for Blackwell support [setup.py:68-70]().

**Software Dependencies:**
The project uses `pyproject.toml` to manage dependencies, categorized by use case:
- **Core**: `torch>=2.7.0` [pyproject.toml:23]().
- **Evals**: Includes `modal`, `lm-eval`, and `inspect-ai` [pyproject.toml:36-49]().
- **Docs**: `mkdocs-material` [pyproject.toml:31-35]().

### Fast Build Options
The `setup.py` script includes a `NinjaBuildExtension` that optimizes compilation by detecting system resources and parallelizing jobs [setup.py:170-196](). Developers can use `FORCE_BUILD=1` to bypass wheel caching and ensure a fresh compilation [setup.py:143-144]().

For details, see [Development Setup](#8.2).

**Sources:** [pyproject.toml:22-50](), [setup.py:170-196]()

---

## Testing

The project uses `pytest` for its test suite, located in the `tests/` directory [pyproject.toml:51-52]().

### Test Suite Structure
- **Quantization Tests**: Verify tensor-level FP4 conversion accuracy.
- **Matmul Tests**: Compare backend outputs (CUDA, Triton, Reference) for consistency.
- **Backend Consistency**: Ensure that specialized hardware kernels match the behavior of the PyTorch reference implementation [pyproject.toml:124-126]().

For details, see [Testing](#8.3).

**Sources:** [pyproject.toml:51-52](), [pyproject.toml:127-130]()

---

## Training with FP4

`fouroversix` supports training and Quantization-Aware Training (QAT) using the **Quartet II** method. This is facilitated through integration with the `flame` training framework, included as a submodule [/.gitmodules:19-21]().

Key components for training:
- **Triton Kernels**: Support for backward pass and stochastic rounding [pyproject.toml:103-108]().
- **Custom Modules**: Quantized linear layers that handle gradient flow during training.

For details, see [Training with FP4](#8.4).

**Sources:** [.gitmodules:19-21](), [pyproject.toml:103-117]()

---

## CI/CD Pipeline

The project utilizes GitHub Actions for automated building, testing, and deployment.

```mermaid
graph TD
    subgraph "CI/CD Workflows [.github/workflows/]"
        Lint["pre-commit.yml<br/>(Ruff)"]
        Build["build.yml<br/>(Manual Trigger)"]
        Publish["publish.yml<br/>(Tag Trigger)"]
        Template["_build.yml<br/>(Reusable Template)"]
    end

    subgraph "Build Matrix [publish.yml]"
        OS["Ubuntu 22.04 / ARM"]
        Py["Python 3.10 - 3.14"]
        Torch["Torch 2.8 - 2.10"]
        CUDA["CUDA 12.9 - 13.0"]
    end

    Lint -->|"Success"| Build
    Publish --> Template
    Template -->|"Matrix"| OS
```

The pipeline builds wheels for a variety of Python and PyTorch versions, specifically handling the C++11 ABI compatibility issues required for different environments like NVIDIA NGC containers [/.github/workflows/publish.yml:47-51]().

For details, see [CI/CD Pipeline](#8.5).

**Sources:** [.github/workflows/publish.yml:35-75](), [.github/workflows/_build.yml:1-165]()

---

## License and Contributing

### License
The project is licensed under the **MIT License** [pyproject.toml:20]().

### Contributing
- **Code Style**: Enforced via `ruff`. The configuration includes strict rules for imports and formatting, with specific overrides for Triton kernels and setup scripts [pyproject.toml:54-133]().
- **Submodules**: Contributors must maintain submodules like `cutlass` and `qutlass` when updating hardware-level features [/.gitmodules:1-12]().

For details, see [License and Contributing](#8.6).

**Sources:** [pyproject.toml:20](), [pyproject.toml:54-133](), [.gitmodules:1-22]()

---

