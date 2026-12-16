<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 5 Installation and Building · fetched 2026-11-24 -->

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and building the Block-Sparse-Attention library. It covers system requirements, installation methods, the build system architecture, and Continuous Integration (CI) details.

## 1. Requirements

Before installing Block-Sparse-Attention, ensure your system meets the following requirements. The library is highly specialized for NVIDIA GPUs and specific software stacks.

| Requirement | Supported Versions |
|-------------|-------------------|
| **Operating System** | Linux (Ubuntu 20.04 recommended for compatibility) |
| **Python** | 3.7, 3.8, 3.9, 3.10, 3.11 |
| **PyTorch** | 1.12.1, 1.13.1, 2.0.1, 2.1.1, 2.2.0 |
| **CUDA Toolkit** | 11.7, 11.8, 12.2 |
| **GPU Architecture** | SM80+ (Ampere A100, Hopper H100, Blackwell B200) |
| **Compiler** | C++17 compatible (GCC 7+), NVCC |

For a complete list of version compatibility matrices and hardware constraints, see [Requirements](#5.1).

Sources: [.github/workflows/publish.yml:45-53](), [setup.py:165-170]()

## 2. Build System

The library uses a `setuptools` based build system with a custom `CachedWheelsCommand` to manage pre-built binaries and local compilation.

### 2.1 Build Architecture and Code Entities
The build process bridges Python configuration with low-level CUDA compilation. The following diagram maps the build components to the codebase:

```mermaid
flowchart TD
    A["setup.py"] --> B["CachedWheelsCommand"]
    B --> C{"Check Environment"}
    
    subgraph "Logic Entities"
        C --> D["add_cuda_gencodes()"]
        C --> E["append_nvcc_threads()"]
        C --> F["BuildExtension (Ninja)"]
    end

    subgraph "Code Components"
        F --> G["flash_api.cpp (Bindings)"]
        G --> H["csrc/cutlass (Submodule)"]
        F --> I["CUDAExtension"]
    end

    D --> J["sm_80, sm_90, sm_100, sm_120"]
    E --> K["NVCC_THREADS"]
```

Sources: [setup.py:78-128](), [setup.py:144-146](), [setup.py:154-154](), [setup.py:302-302]()

### 2.2 Key Environment Variables
Users can influence the build process using these variables:
- `BLOCK_SPARSE_ATTN_FORCE_BUILD`: Set to `TRUE` to bypass wheel caching and compile locally [setup.py:45]().
- `BLOCK_SPARSE_ATTN_SKIP_CUDA_BUILD`: Set to `TRUE` for source-only distributions (e.g., for CI `sdist`) [setup.py:46]().
- `BLOCK_SPARSE_ATTN_CUDA_ARCHS`: Semicolon-separated list of architectures to target (default: `80;90;100;110;120`) [setup.py:51]().
- `MAX_JOBS`: Limits parallel compilation processes to prevent OOM during build [.github/workflows/publish.yml:149]().

For detailed information on kernel specialization and Ninja integration, see [Build System](#5.2).

## 3. Continuous Integration (CI)

The library employs a robust CI/CD pipeline via GitHub Actions to automate the creation of wheels across a matrix of environments.

### 3.1 CI Build Pipeline
The pipeline is triggered by version tags (e.g., `v1.0.0`) and manages complex dependencies:

```mermaid
flowchart LR
    subgraph "GitHub Actions: publish.yml"
        T["Tag v*"] --> M["Build Matrix"]
        M --> P["Python 3.7-3.11"]
        M --> C["CUDA 11.8/12.2"]
        M --> A["CXX11 ABI (True/False)"]
        
        M --> B["build_wheels Job"]
        B --> S["Set up Swap (10GB)"]
        B --> D["Free Disk Space"]
        D --> W["python setup.py bdist_wheel"]
        W --> R["Release to GitHub/PyPI"]
    end
```

### 3.2 Matrix Constraints
The CI handles specific versioning logic, such as:
- Excluding Python 3.7 for PyTorch >= 2.0 [.github/workflows/publish.yml:58-64]().
- Managing CXX11 ABI differences between standard PyTorch wheels and NVCR images [.github/workflows/publish.yml:49-53]().

For details on wheel naming conventions and runner resource management, see [Continuous Integration](#5.3).

## 4. Installation Steps

### 4.1 From Source
To install locally with full CUDA compilation:
```bash
# Ensure submodules are present
git submodule update --init --recursive

# Install dependencies
pip install packaging ninja torch

# Build and install
BLOCK_SPARSE_ATTN_FORCE_BUILD=TRUE python setup.py install
```

### 4.2 Verifying Installation
After installation, verify the extension is correctly loaded in Python:
```python
import torch
import block_sparse_attn
print(block_sparse_attn.__version__)
```

Sources: [setup.py:154-154](), [setup.py:45-45]()

---

