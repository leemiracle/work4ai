# Page: Introduction to Mamba

# Introduction to Mamba

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Mamba state-space model architecture, its key features, architectural components, and relationship to traditional Transformer models. It introduces the conceptual foundations and maps them to the concrete implementation in the `mamba_ssm` Python package.

For detailed installation instructions and dependency management, see [Installation & Setup](#1.1). For information about the internal project organization, see [Project Structure](#1.2). For details on model architecture, see [Core Model Architecture](#2).

**Sources:** [README.md:1-25](), [mamba_ssm/__init__.py:1-8]()

---

## What is Mamba?

Mamba is a state-space model (SSM) architecture designed for efficient sequence modeling with **linear-time complexity** in sequence length. Unlike Transformer models which have quadratic attention complexity, Mamba achieves strong performance on information-dense tasks like language modeling while maintaining subquadratic computational cost.

The architecture has evolved through three primary research iterations:

1.  **Mamba: Linear-Time Sequence Modeling with Selective State Spaces** (Gu & Dao, 2023) - Introduces the original selective SSM mechanism [README.md:4-6]().
2.  **Transformers are SSMs: Generalized Models and Efficient Algorithms Through Structured State Space Duality** (Dao & Gu, 2024) - Introduces Mamba-2 with the SSD (State Space Dual) formulation [README.md:9-12]().
3.  **Mamba-3: Improved Sequence Modeling using State Space Principles** (Lahoti et al., 2025) - Introduces an inference-first architecture with improved scaling and RoPE integration [README.md:14-18]().

The key innovation is the **selective mechanism** that allows the SSM to dynamically adjust its recurrence based on input content, enabling it to filter information and focus on relevant context similarly to attention mechanisms, but with linear complexity.

**Sources:** [README.md:1-18]()

---

## Architecture Overview

The Mamba architecture consists of three primary abstraction levels:

```mermaid
graph TB
    subgraph "High-Level Models"
        LM["MambaLMHeadModel<br/>(Complete Language Model)"]
    end
    
    subgraph "Building Blocks"
        M1["Mamba Block<br/>(Original SSM)"]
        M2["Mamba2 Block<br/>(SSD-based)"]
        M3["Mamba3 Block<br/>(Inference-first)"]
    end
    
    subgraph "Core Operations"
        SCAN["selective_scan_fn<br/>(Selective Scan Primitive)"]
        INNER["mamba_inner_fn<br/>(Fused Block Operation)"]
        SSD["mamba_chunk_scan_combined<br/>(SSD Operation)"]
    end
    
    LM -->|"uses"| M1
    LM -->|"or uses"| M2
    LM -->|"or uses"| M3
    M1 -->|"calls"| SCAN
    M1 -->|"or calls"| INNER
    M2 -->|"calls"| SSD
    M3 -->|"calls"| SSD
    
    style LM stroke-dasharray: 5 5
    style M1 stroke-dasharray: 5 5
    style M2 stroke-dasharray: 5 5
    style M3 stroke-dasharray: 5 5
```

**Abstraction Levels:**

1.  **Complete Models**: `MambaLMHeadModel` [mamba_ssm/models/mixer_seq_simple.py:1-20]() provides full language models with embedding layers, stacked Mamba blocks, and language modeling heads for text generation tasks.
2.  **Building Blocks**: `Mamba` [mamba_ssm/modules/mamba_simple.py:1-20](), `Mamba2` [mamba_ssm/modules/mamba2.py:1-20](), and `Mamba3` [mamba_ssm/modules/mamba3.py:1-20]() classes implement individual SSM blocks that can be composed into custom architectures.
3.  **Core Operations**: `selective_scan_fn` and `mamba_inner_fn` [mamba_ssm/ops/selective_scan_interface.py:1-10]() expose the fundamental SSM computations for users building custom operations.

**Sources:** [README.md:47-109](), [mamba_ssm/__init__.py:3-7]()

---

## Public API Surface

The `mamba_ssm` package exposes its functionality through a clean public API defined in `mamba_ssm/__init__.py`. The following diagram maps user-facing concepts to specific code entities:

```mermaid
graph LR
    subgraph "Public Exports"
        direction TB
        
        MODELS["Model Classes"]
        OPS["Core Operations"]
        VERSION["Package Version"]
        
        MODELS --> LM["MambaLMHeadModel"]
        MODELS --> M1["Mamba"]
        MODELS --> M2["Mamba2"]
        MODELS --> M3["Mamba3"]
        
        OPS --> SCAN["selective_scan_fn"]
        OPS --> INNER["mamba_inner_fn"]
        
        VERSION --> VER["__version__ = '2.3.1'"]
    end
    
    subgraph "Source Modules"
        direction TB
        
        LM_SRC["models/mixer_seq_simple.py"]
        M1_SRC["modules/mamba_simple.py"]
        M2_SRC["modules/mamba2.py"]
        M3_SRC["modules/mamba3.py"]
        OPS_SRC["ops/selective_scan_interface.py"]
    end
    
    LM -.imported_from.-> LM_SRC
    M1 -.imported_from.-> M1_SRC
    M2 -.imported_from.-> M2_SRC
    M3 -.imported_from.-> M3_SRC
    SCAN -.imported_from.-> OPS_SRC
    INNER -.imported_from.-> OPS_SRC
```

### API Components

| Component | Type | Source File | Purpose |
| :--- | :--- | :--- | :--- |
| `MambaLMHeadModel` | Class | `models/mixer_seq_simple.py` | Complete language model with generation capabilities |
| `Mamba` | Class | `modules/mamba_simple.py` | Original Mamba SSM block |
| `Mamba2` | Class | `modules/mamba2.py` | Mamba-2 block with SSD formulation |
| `Mamba3` | Class | `modules/mamba3.py` | Mamba-3 inference-first architecture |
| `selective_scan_fn` | Function | `ops/selective_scan_interface.py` | Core selective scan operation (Algorithm 2 from paper) |
| `mamba_inner_fn` | Function | `ops/selective_scan_interface.py` | Fused operation combining convolution, projection, and scan |

**Sources:** [mamba_ssm/__init__.py:1-8]()

---

## Key Features

### Linear-Time Complexity
Mamba processes sequences in **O(N)** time with respect to sequence length N, compared to the **O(N²)** complexity of self-attention in Transformers. This is achieved through the recurrent formulation of state-space models.

### Selective Mechanism
The selective mechanism allows the model to:
*   **Filter irrelevant information** by adjusting the state transition dynamics based on input content.
*   **Focus on relevant context** without explicit attention patterns.
*   **Control information flow** through input-dependent parameters (delta, B, C matrices).

### Hardware-Aware Implementation
The implementation prioritizes GPU efficiency through:
*   **CUDA kernels** for core operations.
*   **Triton kernels** for flexible, auto-tuned GPU code.
*   **TileLang kernels** for high-performance training backends (Mamba3).
*   **Kernel fusion** to minimize memory bandwidth usage.

### Pretrained Models
The repository provides pretrained models on Hugging Face spanning 130M to 2.8B parameters, trained on 300B tokens from the Pile dataset.

| Parameters | Layers | Model Dimension | Models Available |
| :--- | :--- | :--- | :--- |
| 130M | 24 | 768 | mamba-130m, mamba2-130m |
| 370M | 48 | 1024 | mamba-370m, mamba2-370m |
| 790M | 48 | 1536 | mamba-790m, mamba2-780m |
| 1.4B | 48 | 2048 | mamba-1.4b, mamba2-1.3b |
| 2.8B | 64 | 2560 | mamba-2.8b, mamba2-2.7b |

**Sources:** [README.md:112-133](), [README.md:22-25]()

---

## Evolution of Mamba

### Mamba (Original)
**Implementation:** `Mamba` class in [mamba_ssm/modules/mamba_simple.py:1-20]()
Key characteristics: Original selective SSM, uses `selective_scan_fn`, typically uses a state dimension (`d_state`) of 16.

### Mamba2 (SSD)
**Implementation:** `Mamba2` class in [mamba_ssm/modules/mamba2.py:1-20]()
Key characteristics: Based on State Space Duality (SSD), uses larger state dimensions (64-128), and introduces chunk-based processing for improved training efficiency.

### Mamba3 (Inference-First)
**Implementation:** `Mamba3` class in [mamba_ssm/modules/mamba3.py:1-20]()
Key characteristics: Optimized for inference, supports SISO (Single-Input Single-Output) and MIMO (Multi-Input Multi-Output) modes, and integrates RoPE (Rotary Position Embeddings) via angle states.

**Sources:** [README.md:47-100](), [mamba_ssm/__init__.py:4-6]()

---

## Next Steps

For hands-on usage:
*   **Installation**: See [Installation & Setup](#1.1) for detailed installation instructions.
*   **Project Organization**: See [Project Structure](#1.2) to understand the codebase layout.
*   **Model Details**: See [Core Model Architecture](#2) for architectural details.
*   **Operations**: See [Selective State Space Operations](#3) for computational primitives.
*   **Performance**: See [GPU Acceleration](#4) for optimization details.
*   **Generation**: See [Text Generation](#5) for inference and sampling.

**Sources:** [README.md:1-244]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides instructions for installing the Mamba state space model package and setting up your environment to work with it. This guide covers installation options, system requirements, and troubleshooting common issues. For information about the project structure and repository organization, see [Project Structure](#1.2).

## 1. System Requirements

Before installing Mamba, ensure your system meets these requirements:

```mermaid
graph TD
    A["System Requirements"] --> B["Operating System: Linux"]
    A --> C["GPU: NVIDIA (CUDA) or AMD (ROCm)"]
    A --> D["Python: 3.9+"]
    A --> E["PyTorch: 1.12+"]
    
    C --> F["NVIDIA: CUDA 11.6+"]
    C --> G["AMD: ROCm 6.0+ (with patch) or 6.1+"]
    
    E --> H["Compatible with installed CUDA/ROCm"]
```

Sources: [README.md:35-41](), [setup.py:167-173](), [setup.py:148-159](), [pyproject.toml:9-9]()

### Hardware Requirements

- **GPU**: NVIDIA GPU (Turing architecture or newer recommended) or AMD GPU with ROCm support.
- **Memory**: Varies by model; larger variants like `mamba-2.8b` or `mamba2-2.7b` require significant VRAM for training and inference [README.md:125-132]().

### Software Requirements

- **Operating System**: Linux is the primary supported platform [README.md:36]().
- **CUDA**: Version 11.6 or newer for NVIDIA GPUs [setup.py:169-173]().
- **ROCm**: Version 6.0 (requires patch) or 6.1+ for AMD GPUs [setup.py:149-159]().
- **Python**: Version 3.9 or newer [pyproject.toml:9-9]().
- **PyTorch**: Version 1.12 or newer [README.md:38]().

## 2. Installation Options

Mamba provides several installation methods depending on your needs:

```mermaid
flowchart TD
    A["Installation Options"] --> B["PyPI Package\nInstallation"]
    A --> C["Source Installation"]
    
    B --> D["Basic Package\npip install mamba-ssm"]
    B --> E["With causal-conv1d\npip install mamba-ssm[causal-conv1d]"]
    B --> F["With dev tools\npip install mamba-ssm[dev]"]
    
    C --> G["Clone Repository\ngit clone https://github.com/state-spaces/mamba"]
    G --> H["Install from Source\npip install ."]
```

Sources: [README.md:28-31](), [pyproject.toml:30-36]()

### 2.1 Installing from PyPI

The simplest method is to install the package from PyPI. It is highly recommended to use `--no-build-isolation` to ensure `pip` uses your existing CUDA-enabled PyTorch instead of installing a CPU-only version in a temporary environment [README.md:33-34]().

```bash
pip install mamba-ssm --no-build-isolation
```

#### Optional Dependencies

You can install Mamba with additional optional dependencies defined in `pyproject.toml`:

- **With efficient causal convolution**:
  ```bash
  pip install mamba-ssm[causal-conv1d] --no-build-isolation
  ```
  This installs `causal-conv1d>=1.4.0`, which provides an optimized implementation of the 1D convolution layer used inside Mamba blocks [README.md:29-31](), [pyproject.toml:31-33]().

- **With development tools**:
  ```bash
  pip install mamba-ssm[dev]
  ```
  This installs `pytest` for running the test suite [pyproject.toml:34-36]().

### 2.2 Installing from Source

To install from source:

1. Clone the repository:
   ```bash
   git clone https://github.com/state-spaces/mamba
   cd mamba
   ```

2. Install the package:
   ```bash
   pip install . --no-build-isolation
   ```

## 3. Build System Architecture

When installing Mamba, the `setup.py` script manages the compilation of custom CUDA/HIP extensions.

### 3.1 Build Process Overview

The build system first attempts to find a pre-compiled wheel on GitHub to save time. If no matching wheel is found, it proceeds to a local source build.

```mermaid
graph TD
    A["pip install"] --> B["setup.py"]
    B --> C{"MAMBA_SKIP_CUDA_BUILD?"}
    
    C -->|"TRUE"| D["Skip CUDA build\nsdist only"]
    C -->|"FALSE"| E["CachedWheelsCommand"]
    
    E --> F{"MAMBA_FORCE_BUILD?"}
    
    F -->|"TRUE"| G["Build from source"]
    F -->|"FALSE"| H["get_wheel_url()"]
    
    H --> I["Construct wheel URL\nBASE_WHEEL_URL"]
    I --> J["Try download\nprebuilt wheel"]
    
    J -->|"Success"| K["Use prebuilt wheel"]
    J -->|"HTTPError"| G
    
    G --> L{"HIP_BUILD?"}
    
    L -->|"True"| M["check_if_hip_home_none()\nget_hip_version()"]
    L -->|"False"| N["check_if_cuda_home_none()\nget_cuda_bare_metal_version()"]
    
    M --> O["Setup HIP\ncc_flag"]
    N --> P["Setup CUDA\ncc_flag, compute capabilities"]
    
    O --> Q["CUDAExtension\nselective_scan_cuda"]
    P --> Q
    
    Q --> R["BuildExtension"]
    R --> S["Install package"]
    K --> S
    D --> S
```

Sources: [setup.py:327-360](), [setup.py:133-204](), [setup.py:37-44]()

### 3.2 Environment Variables

The build process can be configured using the following variables:

| Environment Variable | Default | Purpose |
|---------------------|---------|---------|
| `MAMBA_FORCE_BUILD` | `FALSE` | Skips the prebuilt wheel download and forces a local build [setup.py:41](). |
| `MAMBA_SKIP_CUDA_BUILD` | `FALSE` | Skips all CUDA/HIP compilation (useful for CI/sdist) [setup.py:42](). |
| `MAMBA_FORCE_CXX11_ABI` | `FALSE` | Forces the use of C++11 ABI, often required for NVIDIA NGC containers [setup.py:44](). |
| `ROCM_PATH` | (system) | Path to the ROCm installation for AMD builds [setup.py:145](). |

### 3.3 Prebuilt Wheel Strategy

The `CachedWheelsCommand` implements an optimization that attempts to download pre-compiled binaries from the GitHub Releases page based on the environment's specific metadata (Python version, CUDA version, PyTorch version, and platform) [setup.py:282-324](). If the download fails with a 404 error, the system automatically falls back to a source build [setup.py:355-360]().

### 3.4 CUDA Extension Compilation

The core of Mamba's performance comes from the `selective_scan_cuda` extension. This extension compiles several specialized kernels:

- **Forward Kernels**: `selective_scan_fwd_fp32.cu`, `selective_scan_fwd_fp16.cu`, `selective_scan_fwd_bf16.cu` [setup.py:252-254]().
- **Backward Kernels**: Specialized versions for real and complex values across fp32, fp16, and bf16 [setup.py:255-260]().

## 4. GPU Support

### 4.1 NVIDIA GPU Setup

The build system configures `nvcc` with flags for specific architectures based on the detected CUDA version.

| Compute Capability | Architecture | Min CUDA Version |
|-------------------|--------------|------------------|
| `sm_75`           | Turing       | 11.6             |
| `sm_80`, `sm_87`  | Ampere       | 11.6             |
| `sm_90`           | Hopper       | 11.8             |
| `sm_100`, `sm_120`| Blackwell    | 12.8             |
| `sm_103`, `sm_110`| Future       | 13.0             |

Sources: [setup.py:181-201]()

### 4.2 AMD GPU Setup

For AMD hardware, Mamba uses the HIP backend. 
- **Detection**: Triggered if `torch.version.hip` is true [setup.py:133]().
- **ROCm 6.0**: Requires a manual patch to `amd_hip_bf16.h` located in the ROCm include directory [README.md:211-223]().
- **ROCm 6.1+**: Fully supported without manual patching [setup.py:149-159]().

## 5. Core Dependencies

Mamba's dependency tree is managed via `pyproject.toml` and `setup.py`.

| Package | Purpose |
|---------|---------|
| `torch` | Core tensor and autograd framework [pyproject.toml:19](). |
| `triton` | Used for optimized fused kernels like `selective_state_update` [pyproject.toml:20](). |
| `ninja` | Required for parallelized C++/CUDA extension builds [pyproject.toml:21](). |
| `einops` | Facilitates complex tensor rearrangements [pyproject.toml:22](). |
| `transformers` | Integration for Mamba language models [pyproject.toml:23](). |

Sources: [pyproject.toml:18-26](), [setup.py:394-402]()

## 6. Troubleshooting

### 6.1 Common Installation Issues

- **`nvcc` not found**: Ensure the CUDA Toolkit is installed and `CUDA_HOME` is set. If using Docker, use the `devel` tags of PyTorch images [setup.py:118-122]().
- **C++11 ABI Mismatch**: If you see undefined symbol errors at runtime, try reinstalling with `MAMBA_FORCE_CXX11_ABI=TRUE` [setup.py:44]().
- **Build Isolation Errors**: If `pip` tries to install `torch-cpu`, always use the `--no-build-isolation` flag [README.md:33-34]().

### 6.2 Numerical Stability

Mamba is sensitive to precision. It is recommended to keep parameters in `float32` and use `bfloat16` for activations via AMP to maintain stability in the recurrent state updates [README.md:198-202]().

## 7. Verifying Installation

You can verify the installation by running a minimal forward pass of the `Mamba` or `Mamba2` blocks.

```python
import torch
from mamba_ssm import Mamba, Mamba2

# Test Mamba-1
model1 = Mamba(d_model=16, d_state=16, d_conv=4, expand=2).to("cuda")
x = torch.randn(2, 64, 16).to("cuda")
y1 = model1(x)
print(f"Mamba-1 output shape: {y1.shape}")

# Test Mamba-2
model2 = Mamba2(d_model=16, d_state=64, d_conv=4, expand=2).to("cuda")
y2 = model2(x)
print(f"Mamba-2 output shape: {y2.shape}")
```

Sources: [README.md:60-75](), [README.md:84-95]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)
- [mamba_ssm/models/__init__.py](mamba_ssm/models/__init__.py)
- [mamba_ssm/modules/__init__.py](mamba_ssm/modules/__init__.py)
- [mamba_ssm/ops/__init__.py](mamba_ssm/ops/__init__.py)

</details>



This document provides a technical overview of the Mamba repository structure, explaining the organization of directories and key files to help navigate the codebase. The project is structured to separate low-level hardware-accelerated kernels from high-level architectural abstractions.

## Repository Overview

The `mamba_ssm` package is organized into three primary layers: `ops` (computational primitives), `modules` (individual blocks like Mamba1, Mamba2, and Mamba3), and `models` (full sequence models like language model heads).

### Directory Organization

```mermaid
graph TD
    subgraph "mamba_ssm (Root Package)"
        OPS["ops/ (Kernels & Interfaces)"]
        MODS["modules/ (Architecture Blocks)"]
        MODELS["models/ (Full Model Architectures)"]
    end

    OPS --> TRITON["triton/ (Triton Kernels)"]
    OPS --> CUTE["cute/ (CuTe/CUDA Kernels)"]
    OPS --> TILE["tilelang/ (TileLang Kernels)"]
    OPS --> SSI["selective_scan_interface.py"]

    MODS --> M1["mamba_simple.py (Mamba1)"]
    MODS --> M2["mamba2.py (Mamba2)"]
    MODS --> M3["mamba3.py (Mamba3)"]

    MODELS --> MS["mixer_seq_simple.py (MambaLMHeadModel)"]
    MODELS --> CFG["config_mamba.py (MambaConfig)"]

    subgraph "External/Support"
        BENCH["benchmarks/"]
        TESTS["tests/"]
    end
```
Sources: [mamba_ssm/__init__.py:1-8](), [mamba_ssm/modules/mamba_simple.py:1-20](), [mamba_ssm/modules/mamba2.py:1-20](), [mamba_ssm/modules/mamba3.py:1-20]()

## Core Package Components

The main package exports key components through its `__init__.py` file, providing entry points for different generations of the Mamba architecture and the core functional interfaces.

```mermaid
graph LR
    subgraph "mamba_ssm/__init__.py"
        direction TB
        S["selective_scan_fn"]
        MI["mamba_inner_fn"]
        M1["Mamba (v1)"]
        M2["Mamba2"]
        M3["Mamba3"]
        LM["MambaLMHeadModel"]
    end

    S --- OPS["mamba_ssm.ops.selective_scan_interface"]
    MI --- OPS
    M1 --- MS["mamba_ssm.modules.mamba_simple"]
    M2 --- M2S["mamba_ssm.modules.mamba2"]
    M3 --- M3S["mamba_ssm.modules.mamba3"]
    LM --- MMS["mamba_ssm.models.mixer_seq_simple"]
```
Sources: [mamba_ssm/__init__.py:1-8]()

## Directory Details

### mamba_ssm/ops/
Contains the core operations that power Mamba models. This directory is highly specialized by backend:
- **`selective_scan_interface.py`**: The primary autograd wrapper for CUDA and reference implementations of the selective scan [mamba_ssm/ops/selective_scan_interface.py:1-10]().
- **`triton/`**: Contains Triton implementations for various operations, including the SSD (State Space Dual) chunk scan used in Mamba2 and the SISO/MIMO kernels for Mamba3.
- **`cute/mamba3/`**: Houses the `mamba3_step_fn` implemented using the CuTe library for optimized inference steps [mamba_ssm/__init__.py:6]().
- **`tilelang/mamba3/`**: Contains TileLang-based kernels for Mamba3 training operations.

### mamba_ssm/modules/
Houses the model block implementations. These are `nn.Module` subclasses that define the internal logic of a single Mamba layer:
- **`mamba_simple.py`**: The original Mamba (v1) block implementation [mamba_ssm/modules/mamba_simple.py:1-10]().
- **`mamba2.py`**: The Mamba2 block, utilizing the State Space Dual (SSD) formulation [mamba_ssm/modules/mamba2.py:1-10]().
- **`mamba3.py`**: The latest Mamba3 implementation, featuring SISO/MIMO modes and RoPE integration [mamba_ssm/modules/mamba3.py:1-10]().

### mamba_ssm/models/
Contains complete model architectures ready for tasks like language modeling:
- **`mixer_seq_simple.py`**: Defines `MambaLMHeadModel`, which wraps a backbone of Mamba blocks with an embedding layer and a language modeling head [mamba_ssm/models/mixer_seq_simple.py:1-10]().
- **`config_mamba.py`**: Defines `MambaConfig`, the centralized configuration class for all model variants.

## Component Architecture & Data Flow

The following diagram illustrates the relationship between high-level model entities and the low-level kernels they invoke.

```mermaid
graph TD
    subgraph "Model Space"
        LM["MambaLMHeadModel"]
    end

    subgraph "Module Space"
        M1["Mamba (v1)"]
        M2["Mamba2"]
        M3["Mamba3"]
    end

    subgraph "Operation Space (Kernels)"
        SS["selective_scan_fn (CUDA)"]
        SSD["mamba_chunk_scan_combined (Triton)"]
        M3K["mamba3_fwd_kernel (Triton/TileLang)"]
        M3S["mamba3_step_fn (CuTe)"]
    end

    LM --> M1
    LM --> M2
    LM --> M3

    M1 --> SS
    M2 --> SSD
    M3 --> M3K
    M3 -- "Inference" --> M3S
```
Sources: [mamba_ssm/__init__.py:1-8](), [mamba_ssm/models/mixer_seq_simple.py:1-50](), [mamba_ssm/modules/mamba3.py:1-100]()

## Implementation Flow: Mamba3 Example

Mamba3 demonstrates the complexity of the project structure, utilizing different backends for training vs. inference.

```mermaid
flowchart TD
    subgraph "mamba_ssm.modules.mamba3"
        M3F["Mamba3.forward()"]
        M3S["Mamba3.step()"]
    end

    subgraph "mamba_ssm.ops"
        direction LR
        TK["triton/mamba3: mamba3_fwd_kernel"]
        TL["tilelang/mamba3: mamba3_mimo_fwd"]
        CK["cute/mamba3: mamba3_step_fn"]
    end

    M3F -- "SISO Mode" --> TK
    M3F -- "MIMO Mode" --> TL
    M3S -- "Inference Step" --> CK
```
Sources: [mamba_ssm/modules/mamba3.py:1-50](), [mamba_ssm/__init__.py:6]()

## Usage Levels

The repository provides three levels of interface for users with different needs:

| Level | Component | Primary File | Purpose |
|-------|-----------|------|---------|
| **Low-level** | `selective_scan_fn`, `mamba_inner_fn` | `ops/selective_scan_interface.py` | Raw SSM primitives and autograd functions. |
| **Mid-level** | `Mamba`, `Mamba2`, `Mamba3` | `modules/mamba3.py` (etc.) | Modular blocks for custom architectures. |
| **High-level** | `MambaLMHeadModel` | `models/mixer_seq_simple.py` | End-to-end language models with HF integration. |

Sources: [mamba_ssm/__init__.py:1-8](), [mamba_ssm/models/mixer_seq_simple.py:1-20]()

## Build System & Extensions

The repository relies on compiled extensions for performance. The `setup.py` and `pyproject.toml` manage these dependencies:
- **`selective_scan_cuda`**: C++/CUDA implementation for the core scan [mamba_ssm/ops/selective_scan_interface.py:1-10]().
- **Triton**: Just-in-time compiled kernels for Mamba2 and Mamba3.
- **TileLang/CuTe**: Specialized backends for Mamba3 operations.

Sources: [mamba_ssm/__init__.py:1-8](), [mamba_ssm/ops/triton/k_activations.py:1-10]()

---

# Page: Core Model Architecture

# Core Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/__init__.py](mamba_ssm/distributed/__init__.py)
- [mamba_ssm/distributed/distributed_utils.py](mamba_ssm/distributed/distributed_utils.py)
- [mamba_ssm/models/config_mamba.py](mamba_ssm/models/config_mamba.py)
- [mamba_ssm/models/mixer_seq_simple.py](mamba_ssm/models/mixer_seq_simple.py)
- [mamba_ssm/modules/block.py](mamba_ssm/modules/block.py)
- [mamba_ssm/modules/mamba2_simple.py](mamba_ssm/modules/mamba2_simple.py)

</details>



## Purpose and Scope

This page describes the overall architecture of Mamba models, focusing on the hierarchical composition of components from the top-level `MambaLMHeadModel` down through the `MixerModel` backbone and individual `Block` layers. It covers how these components are instantiated, configured, and connected together to form complete models.

For details on specific block implementations, see:
- [Mamba1 and Mamba2 Blocks](#2.1) — Covers `Mamba`, `Mamba2`, and the SSD concept.
- [Mamba3 Block](#2.2) — Covers the inference-first architecture and RoPE integration.
- [Language Model Implementation](#2.3) — Covers `MambaLMHeadModel`, Hugging Face integration, and `MHA` hybrid layers.

## Architecture Hierarchy

The Mamba model architecture is organized in a hierarchical structure with clear separation of concerns:

```mermaid
graph TB
    subgraph "Top Level - Language Model"
        LM["MambaLMHeadModel<br/>(mixer_seq_simple.py:215)"]
        CONFIG["MambaConfig<br/>(config_mamba.py:5)"]
    end
    
    subgraph "Backbone - Sequence Model"
        MIXER["MixerModel<br/>(mixer_seq_simple.py:118)"]
        EMBED["nn.Embedding<br/>vocab_size → d_model"]
        NORM_F["Final Normalization<br/>LayerNorm/RMSNorm"]
    end
    
    subgraph "Layer Components"
        BLOCK["Block<br/>(block.py:10)"]
        CREATE["create_block()<br/>(mixer_seq_simple.py:29)"]
    end
    
    subgraph "Mixer Options"
        MAMBA1["Mamba<br/>(mamba_simple.py)"]
        MAMBA2["Mamba2<br/>(mamba2.py)"]
        MAMBA3["Mamba3<br/>(mamba3.py)"]
        MHA["MHA<br/>(mha.py)"]
    end
    
    subgraph "Additional Components"
        MLP["GatedMLP<br/>(mlp.py)"]
        NORM["LayerNorm/RMSNorm<br/>Pre-normalization"]
    end
    
    CONFIG --> LM
    LM --> MIXER
    LM --> HEAD["lm_head<br/>nn.Linear<br/>d_model → vocab_size"]
    
    MIXER --> EMBED
    MIXER --> LAYERS["layers: nn.ModuleList"]
    MIXER --> NORM_F
    
    LAYERS --> CREATE
    CREATE --> BLOCK
    
    BLOCK --> MIXER_CLS["mixer_cls"]
    BLOCK --> MLP_CLS["mlp_cls"]
    BLOCK --> NORM_CLS["norm_cls"]
    
    MIXER_CLS --> MAMBA1
    MIXER_CLS --> MAMBA2
    MIXER_CLS --> MAMBA3
    MIXER_CLS --> MHA
    
    MLP_CLS --> MLP
    NORM_CLS --> NORM
```

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:1-310](), [mamba_ssm/models/config_mamba.py:1-19](), [mamba_ssm/modules/block.py:10-41]()

## Component Breakdown

### MambaLMHeadModel

`MambaLMHeadModel` is the top-level class that represents a complete language model. It combines a `MixerModel` backbone with an embedding layer and language modeling head. For more details on LM-specific features like weight loading, see [Language Model Implementation](#2.3).

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `backbone` | `MixerModel` | Processes embedded sequences through blocks [mamba_ssm/models/mixer_seq_simple.py:254]() |
| `lm_head` | `nn.Linear` | Projects hidden states to vocabulary logits [mamba_ssm/models/mixer_seq_simple.py:257]() |
| `config` | `MambaConfig` | Configuration dataclass [mamba_ssm/models/config_mamba.py:5]() |

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:215-310]()

### MixerModel

`MixerModel` is the core backbone that processes sequences through a stack of mixer blocks. It implements a pre-normalization architecture where the residual connection precedes layer normalization [mamba_ssm/models/mixer_seq_simple.py:142-146]().

**Architecture Pattern:**

The model uses a residual-first pattern: `Add → LN → Mixer/MLP`. This enables fused operations for better performance.

```mermaid
graph LR
    INPUT["input_ids"] --> EMBED["embedding"]
    EMBED --> HIDDEN["hidden_states"]
    
    HIDDEN --> LAYER1["Layer 0"]
    LAYER1 --> LAYER2["Layer 1"]
    LAYER2 --> DOTS["..."]
    DOTS --> LAYERN["Layer n-1"]
    
    LAYERN --> NORM["norm_f<br/>(final normalization)"]
    NORM --> OUTPUT["output"]
    
    subgraph "Each Layer (Block)"
        direction TB
        RES["residual"] --> ADD["Add"]
        HS["hidden_states"] --> ADD
        ADD --> PRENORM["Pre-norm"]
        PRENORM --> MIXER["Mixer<br/>(Mamba/Mamba2/Mamba3/MHA)"]
        MIXER --> POSTNORM["Post-norm"]
        POSTNORM --> MLP_COMP["MLP (optional)"]
        MLP_COMP --> OUT["output"]
    end
```

**Key Features:**

- **Fused Add+Norm**: When `fused_add_norm=True`, the addition of residual and layer normalization are fused into a single Triton kernel [mamba_ssm/modules/block.py:57-66]().
- **FP32 Residuals**: When `residual_in_fp32=True`, residual connections are maintained in float32 for numerical stability [mamba_ssm/modules/block.py:54-55]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:118-212](), [mamba_ssm/modules/block.py:42-88]()

### Block Creation

The `create_block()` function instantiates individual layers with appropriate mixer and MLP components based on configuration. It supports selecting between "Mamba1" and "Mamba2" via the `ssm_cfg` [mamba_ssm/models/mixer_seq_simple.py:53-61](). Note that Mamba3 blocks use a specialized parameterization covered in [Mamba3 Block](#2.2).

**Configuration Parameters:**

| Parameter | Purpose |
|-----------|---------|
| `d_model` | Hidden dimension size [mamba_ssm/models/mixer_seq_simple.py:30]() |
| `d_intermediate` | MLP intermediate dimension (0 disables MLP) [mamba_ssm/models/mixer_seq_simple.py:67-72]() |
| `attn_layer_idx` | Layer indices that use MHA instead of SSM [mamba_ssm/models/mixer_seq_simple.py:33]() |
| `rms_norm` | Use RMSNorm instead of LayerNorm [mamba_ssm/models/mixer_seq_simple.py:64-66]() |

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:29-82]()

## Configuration Structure

The `MambaConfig` dataclass centralizes all model hyperparameters.

```mermaid
classDiagram
    class MambaConfig {
        +int d_model
        +int d_intermediate
        +int n_layer
        +int vocab_size
        +dict ssm_cfg
        +list attn_layer_idx
        +dict attn_cfg
        +bool rms_norm
        +bool residual_in_fp32
        +bool fused_add_norm
    }
    
    class MixerModel {
        +nn.Embedding embedding
        +nn.ModuleList layers
        +nn.Module norm_f
    }
    
    class MambaLMHeadModel {
        +MambaConfig config
        +MixerModel backbone
        +nn.Linear lm_head
    }
    
    MambaConfig --> MambaLMHeadModel
    MambaLMHeadModel --> MixerModel
```

**Sources:** [mamba_ssm/models/config_mamba.py:1-19]()

## Forward Pass Flow

The forward pass follows a clear data flow from token IDs to logits.

1. **`MambaLMHeadModel.forward`**: Calls the backbone to process the sequence and then projects to logits [mamba_ssm/models/mixer_seq_simple.py:274-284]().
2. **`MixerModel.forward`**: Embeds tokens and iterates through `Block` layers, passing `(hidden_states, residual)` [mamba_ssm/models/mixer_seq_simple.py:190-205]().
3. **`Block.forward`**: Handles residual addition, pre-normalization, the mixer operation (Mamba/MHA), and optional MLP [mamba_ssm/modules/block.py:42-88]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:190-212](), [mamba_ssm/modules/block.py:42-88]()

## Weight Initialization

The model uses a specialized initialization scheme adapted from GPT-2 [mamba_ssm/models/mixer_seq_simple.py:85-116]().

- **Embeddings**: Normal initialization with `initializer_range` [mamba_ssm/models/mixer_seq_simple.py:97-98]().
- **Residual Projections**: Weights for `out_proj.weight` and `fc2.weight` are scaled by $1/\sqrt{N_{residuals} \times N_{layers}}$ to account for accumulation on the residual path [mamba_ssm/models/mixer_seq_simple.py:107-115]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:86-116]()

## Inference Cache Allocation

For efficient autoregressive generation, models pre-allocate inference caches via `allocate_inference_cache`. This recursively calls the allocation method down to the mixer blocks [mamba_ssm/models/mixer_seq_simple.py:184-188]().

- **MixerModel**: Maps layer indices to their respective block caches [mamba_ssm/models/mixer_seq_simple.py:185-188]().
- **Block**: Delegates cache allocation to the underlying mixer (e.g., Mamba2) [mamba_ssm/modules/block.py:90-91]().

**Sources:** [mamba_ssm/models/mixer_seq_simple.py:184-188](), [mamba_ssm/modules/block.py:90-91]()

---

# Page: Mamba1 and Mamba2 Blocks

# Mamba1 and Mamba2 Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/__init__.py](mamba_ssm/distributed/__init__.py)
- [mamba_ssm/distributed/distributed_utils.py](mamba_ssm/distributed/distributed_utils.py)
- [mamba_ssm/modules/block.py](mamba_ssm/modules/block.py)
- [mamba_ssm/modules/mamba2.py](mamba_ssm/modules/mamba2.py)
- [mamba_ssm/modules/mamba2_simple.py](mamba_ssm/modules/mamba2_simple.py)
- [mamba_ssm/modules/mamba_simple.py](mamba_ssm/modules/mamba_simple.py)
- [mamba_ssm/modules/ssd_minimal.py](mamba_ssm/modules/ssd_minimal.py)
- [tests/ops/triton/test_ssd.py](tests/ops/triton/test_ssd.py)
- [tests/test_generation.py](tests/test_generation.py)

</details>



This page documents the `Mamba` (v1) and `Mamba2` block implementations, which are the core mixer layers used in Mamba models. These blocks implement selective state space mechanisms that replace attention in sequence modeling.

## Block Overview

The repository provides two main SSM block implementations:

1.  **Mamba**: Original selective SSM block from the Mamba paper (Algorithm 2), implemented in `mamba_simple.py` [mamba_ssm/modules/mamba_simple.py:31]().
2.  **Mamba2**: Enhanced block based on State Space Duality (SSD) from the Mamba-2 paper, implemented in `mamba2.py` [mamba_ssm/modules/mamba2.py:37]().

**Diagram: Block Class Hierarchy and Entity Mapping**

```mermaid
graph TB
    subgraph "mamba_ssm/modules/"
        Mamba_simple["mamba_simple.py<br/>class Mamba(nn.Module)"]
        Mamba2_py["mamba2.py<br/>class Mamba2(nn.Module)"]
        Mamba2_simple["mamba2_simple.py<br/>class Mamba2Simple(nn.Module)"]
        SSD_minimal["ssd_minimal.py<br/>def ssd_minimal_discrete"]
        Block_wrapper["block.py<br/>class Block(nn.Module)"]
    end
    
    subgraph "Core Operations (Natural Language Space -> Code Space)"
        SelectiveScan["Selective Scan Interface<br/>selective_scan_fn"]
        SSD_Combined["SSD Combined Triton Kernels<br/>mamba_chunk_scan_combined"]
        CausalConv["Causal 1D Convolution<br/>causal_conv1d_fn"]
    end
    
    Block_wrapper -- "wraps mixer" --> Mamba_simple
    Block_wrapper -- "wraps mixer" --> Mamba2_py
    Mamba2_py -. "reference" .-> Mamba2_simple
    Mamba2_py -. "SSD Concept" .-> SSD_minimal
    
    Mamba_simple -- "calls" --> SelectiveScan
    Mamba_simple -- "calls" --> CausalConv
    Mamba2_py -- "calls" --> SSD_Combined
    Mamba2_py -- "calls" --> CausalConv
```

Sources: [mamba_ssm/modules/mamba_simple.py:31-31](), [mamba_ssm/modules/mamba2.py:37-37](), [mamba_ssm/modules/mamba2_simple.py:24-24](), [mamba_ssm/modules/ssd_minimal.py:34-34](), [mamba_ssm/modules/block.py:10-10]()

## Common Block Structure

Both blocks follow a similar computational flow:

1.  **Input Projection** (`in_proj`): Linear layer expanding dimensions by factor `expand` [mamba_ssm/modules/mamba_simple.py:62](), [mamba_ssm/modules/mamba2.py:98]().
2.  **1D Convolution** (`conv1d`): Causal convolution for local context [mamba_ssm/modules/mamba_simple.py:64](), [mamba_ssm/modules/mamba2.py:105]().
3.  **SSM Transformation**: Selective state space operation for long-range dependencies.
4.  **Output Projection** (`out_proj`): Linear layer mapping back to `d_model` [mamba_ssm/modules/mamba_simple.py:117](), [mamba_ssm/modules/mamba2.py:148]().

**Diagram: Block Forward Pass Data Flow**

```mermaid
flowchart LR
    input["Input<br/>(B, L, d_model)"] --> in_proj["self.in_proj<br/>nn.Linear"]
    
    in_proj --> split["split/chunk"]
    
    split --> x["x branch"]
    split --> z["z branch (gate)"]
    
    x --> conv1d["self.conv1d<br/>nn.Conv1d or<br/>causal_conv1d_fn"]
    
    conv1d --> act["self.act<br/>(SiLU)"]
    
    act --> ssm["SSM Operation<br/>selective_scan_fn or<br/>mamba_chunk_scan_combined"]
    
    ssm --> y["y"]
    z --> silu_z["F.silu(z)"]
    
    y --> mul["y * silu(z)"]
    silu_z --> mul
    
    mul --> out_proj["self.out_proj<br/>nn.Linear"]
    
    out_proj --> output["Output<br/>(B, L, d_model)"]
```

Sources: [mamba_ssm/modules/mamba_simple.py:119-163](), [mamba_ssm/modules/mamba2.py:154-205]()

## Mamba Block (Mamba1)

The `Mamba` class implements the original selective SSM [mamba_ssm/modules/mamba_simple.py:31]().

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `d_model` | int | - | Model dimension D [mamba_ssm/modules/mamba_simple.py:34]() |
| `d_state` | int | 16 | SSM state dimension N [mamba_ssm/modules/mamba_simple.py:35]() |
| `d_conv` | int | 4 | Local convolution width [mamba_ssm/modules/mamba_simple.py:36]() |
| `expand` | int | 2 | Block expansion factor E [mamba_ssm/modules/mamba_simple.py:37]() |
| `dt_rank` | Union[int, str] | "auto" | Rank of Δ projection [mamba_ssm/modules/mamba_simple.py:38]() |
| `use_fast_path` | bool | True | Enable optimized fused CUDA kernels [mamba_ssm/modules/mamba_simple.py:46]() |

### Forward Pass Details

The `forward()` method performs:
1.  **Input projection**: `xz = self.in_proj(hidden_states)` [mamba_ssm/modules/mamba_simple.py:135]().
2.  **Split branches**: `x, z = xz.chunk(2, dim=1)` [mamba_ssm/modules/mamba_simple.py:162]().
3.  **Convolution**: Apply `causal_conv1d_fn` for local context [mamba_ssm/modules/mamba_simple.py:172]().
4.  **Project to SSM params**: `x_dbl = self.x_proj(x)` produces `dt, B, C` [mamba_ssm/modules/mamba_simple.py:182-183]().
5.  **Selective scan**: Calls `mamba_inner_fn` (fast path) [mamba_ssm/modules/mamba_simple.py:146]() or `selective_scan_fn` [mamba_ssm/modules/mamba_simple.py:13]().

## Mamba2 Block

The `Mamba2` class implements Structured State Space Duality (SSD) [mamba_ssm/modules/mamba2.py:37]().

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `d_state` | int | 128 | SSM state dimension (larger than Mamba1) [mamba_ssm/modules/mamba2.py:41]() |
| `headdim` | int | 64 | Head dimension for multi-head structure [mamba_ssm/modules/mamba2.py:45]() |
| `ngroups` | int | 1 | Number of groups for multi-head SSM [mamba_ssm/modules/mamba2.py:47]() |
| `rmsnorm` | bool | True | Use RMSNorm before output projection [mamba_ssm/modules/mamba2.py:50]() |
| `chunk_size` | int | 256 | Chunk size for SSD computation [mamba_ssm/modules/mamba2.py:59]() |

### Architectural Differences

*   **Multi-head Structure**: Mamba2 uses heads where `nheads = d_inner // headdim` [mamba_ssm/modules/mamba2.py:85]().
*   **Grouped SSM**: Parameters `B` and `C` are shared across heads within a group defined by `ngroups` [mamba_ssm/modules/mamba2.py:83]().
*   **SSD Kernels**: Uses `mamba_chunk_scan_combined` [mamba_ssm/modules/mamba2.py:31]() or `mamba_split_conv1d_scan_combined` [mamba_ssm/modules/mamba2.py:32]() which are Triton-based SSD implementations.

### Forward Pass Paths

Mamba2's `forward()` has a memory-efficient path (`use_mem_eff_path=True`) that uses `mamba_split_conv1d_scan_combined` to fuse the convolution and the SSM scan into a single kernel [mamba_ssm/modules/mamba2.py:181]().

Sources: [mamba_ssm/modules/mamba2.py:154-205](), [mamba_ssm/modules/mamba2_simple.py:136-157]()

## State Space Duality (SSD) Concept

SSD is the core mechanism in Mamba2, providing a duality between the state-space recurrence and a specific form of structured attention.

The `ssd_minimal.py` file provides a reference implementation of the discrete SSD recurrence:
1.  **Diagonal Blocks**: Intra-chunk output computation using `segsum` [mamba_ssm/modules/ssd_minimal.py:54-55]().
2.  **Off-diagonal Blocks**: Inter-chunk state passing [mamba_ssm/modules/ssd_minimal.py:64-69]().

**Diagram: SSD Minimal Logic**

```mermaid
graph TD
    subgraph "ssd_minimal_discrete(X, A, B, C)"
        X_in["X: (batch, length, n_heads, d_head)"]
        A_in["A: (batch, length, n_heads)"]
        
        Chunking["Rearrange into chunks of block_len"]
        
        Diag["Intra-chunk Recurrence (Y_diag)"]
        StatePass["Inter-chunk State Passing (new_states)"]
        OffDiag["State to Output Conversion (Y_off)"]
        
        Combine["Y = Y_diag + Y_off"]
    end
    
    X_in --> Chunking
    A_in --> Chunking
    Chunking --> Diag
    Chunking --> StatePass
    StatePass --> OffDiag
    Diag --> Combine
    OffDiag --> Combine
```

Sources: [mamba_ssm/modules/ssd_minimal.py:34-78]()

## The Block Wrapper

The `Block` class in `block.py` provides a standard wrapper for both Mamba and Mamba2 mixers [mamba_ssm/modules/block.py:10](). It handles:
*   **Residual Connections**: Supports `residual_in_fp32` [mamba_ssm/modules/block.py:27]().
*   **Normalization**: Supports `RMSNorm` and `LayerNorm`, including `fused_add_norm` optimizations [mamba_ssm/modules/block.py:28-29]().
*   **MLP Integration**: Can optionally wrap an MLP layer alongside the mixer [mamba_ssm/modules/block.py:31-33]().

Sources: [mamba_ssm/modules/block.py:10-88]()

## Comparison Summary

| Feature | Mamba (v1) | Mamba2 (SSD) |
| :--- | :--- | :--- |
| **State Dimension** | Small (16) | Large (128+) |
| **Recurrence** | Sequential Scan | Chunked Scan (SSD) |
| **Heads** | Single | Multi-head / Grouped |
| **Integration** | `mamba_inner_fn` | `mamba_chunk_scan_combined` |
| **Normalization** | Post-Mixer (External) | Integrated Gated RMSNorm |

Sources: [mamba_ssm/modules/mamba_simple.py:31-118](), [mamba_ssm/modules/mamba2.py:37-153]()

---

# Page: Mamba3 Block

# Mamba3 Block

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mamba3.png](assets/mamba3.png)
- [mamba_ssm/modules/mamba3.py](mamba_ssm/modules/mamba3.py)
- [mamba_ssm/ops/triton/angle_cumsum.py](mamba_ssm/ops/triton/angle_cumsum.py)

</details>



The Mamba3 architecture represents an evolution in the Mamba lineage, specifically designed with an **inference-first** philosophy. It introduces support for Multi-Input Multi-Output (MIMO) states, Rotary Position Embedding (RoPE) integration through learned angle states, and trapezoidal discretization to improve stability and performance in sequence modeling tasks.

## Architecture Overview

Mamba3 extends the Selective State Space Model (SSM) by parameterizing the state equations with heads, similar to Multi-Head Attention (MHA). It supports two primary operational modes:
1.  **SISO (Single-Input Single-Output):** Each head maintains its own independent state.
2.  **MIMO (Multi-Input Multi-Output):** Multiple inputs and outputs interact through a shared state of a specific rank, allowing for more complex dependencies within a block.

### Key Components
*   **Rotary Position Embeddings (RoPE):** Integrated via `angle` states that undergo a cumulative sum (`angle_dt`) to provide relative positional information within the SSM recurrence.
*   **Trapezoidal Discretization:** A more accurate discretization method for the continuous-time SSM compared to the standard Euler method used in earlier versions.
*   **Head-based Parameterization:** Parameters like $\Delta$ (dt), $A$, $B$, and $C$ are structured around heads (`nheads`) and groups (`ngroups`).

Sources: `[mamba_ssm/modules/mamba3.py:20-47]()`, `[mamba_ssm/modules/mamba3.py:58-78]()`.

## Code Entity Map: Mamba3 Structure

The following diagram maps the logical components of the Mamba3 architecture to their specific implementations in the `Mamba3` class.

**Mamba3 Class Composition**
```mermaid
graph TD
    subgraph "Mamba3 Module [mamba_ssm/modules/mamba3.py]"
        M3["Mamba3 Class"] --> INP["in_proj (nn.Linear)"]
        M3 --> DTB["dt_bias (nn.Parameter)"]
        M3 --> BCB["B_bias, C_bias (nn.Parameter)"]
        M3 --> NORM["B_norm, C_norm (RMSNormGated)"]
        M3 --> MIMO_P["mimo_x, mimo_z, mimo_o (nn.Parameter)"]
        M3 --> OUTP["out_proj (nn.Linear)"]
    end

    subgraph "Functional Operations"
        INP --> SPLIT["torch.split: z, x, B, C, dt, A, trap, angles"]
        SPLIT --> ADT["angle_dt (Triton Kernel)"]
        SPLIT --> SCAN["mamba3_siso_combined / mamba3_mimo_combined"]
    end
```
Sources: `[mamba_ssm/modules/mamba3.py:79-124]()`, `[mamba_ssm/modules/mamba3.py:148-165]()`.

## Data Flow and Discretization

The `forward` pass in `mamba3.py` processes the input $u$ through a large linear projection before splitting it into the various components required for the SSM scan.

### 1. Input Projection and Splitting
The input $u$ is projected to a dimension that accommodates gated branch $z$, input branch $x$, SSM matrices $B$ and $C$, and the time-varying parameters $\Delta$ (dt), $A$, and the trapezoidal rule coefficient.
*   **File Reference:** `[mamba_ssm/modules/mamba3.py:148-162]()`

### 2. Angle and DT Computation
Mamba3 utilizes a specialized Triton kernel, `angle_dt`, to compute the cumulative sum of angles scaled by the time step $\Delta$. This is essential for the RoPE-like effect in the state space.
*   **Function:** `angle_dt(angles, DT)`
*   **Implementation:** `[mamba_ssm/ops/triton/angle_cumsum.py:37-41]()`

### 3. State Space Recurrence (The Scan)
Depending on the `is_mimo` flag, the model dispatches to either the SISO or MIMO optimized kernels.
*   **SISO Path:** Uses `mamba3_siso_combined`.
*   **MIMO Path:** Uses `mamba3_mimo_combined` (implemented via TileLang).

| Parameter | Shape | Description |
| :--- | :--- | :--- |
| `x` | `(B, L, H, D)` | Input sequence per head |
| `dt` | `(B, L, H)` | Time delta per head |
| `A` | `(B, L, H)` | State transition parameter |
| `B`, `C` | `(B, L, R, G, N)` | Input/Output matrices (Rank $R$, Groups $G$) |

Sources: `[mamba_ssm/modules/mamba3.py:166-210]()`, `[mamba_ssm/ops/triton/angle_cumsum.py:87-111]()`.

## Inference Interface

Mamba3 is designed for efficient autoregressive generation via the `step` function. This function performs a single-step update of the SSM state, which is significantly faster than re-scanning the entire sequence.

### Step Function Logic
The `step` function handles the transition from the sequence-parallel training mode to the state-cached inference mode. It utilizes the `mamba3_step_fn` (often implemented using CuTe for high performance).

**Inference Step Data Flow**
```mermaid
graph LR
    U["Input u (1, 1, D)"] --> PROJ["in_proj"]
    PROJ --> PARAMS["Split Params (z, x, B, C, dt, A, etc.)"]
    
    subgraph "mamba3_step_fn [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py]"
        PARAMS --> ROT["apply_rotary_qk_inference_fwd"]
        ROT --> SSM["Update ssm_state"]
        SSM --> OUT["Compute y"]
    end
    
    OUT --> OPROJ["out_proj"]
    OPROJ --> FINAL["Output (1, 1, D)"]
```

### State Management
During inference, the model maintains several states in the `inference_params` cache:
*   `ssm_state`: The hidden state of the SSM.
*   `angle_dt_state`: The running cumulative sum of the RoPE angles.

Sources: `[mamba_ssm/modules/mamba3.py:255-290]()`, `[mamba_ssm/modules/mamba3.py:328-360]()`.

## Key Implementation Details

### Trapezoidal Discretization
Unlike Mamba1/2, Mamba3 explicitly computes a `trap` (trapezoidal) coefficient from the input projection. This coefficient adjusts the influence of the current and previous inputs on the state update, providing a more stable approximation of the underlying continuous system.
*   **Logic:** `[mamba_ssm/modules/mamba3.py:163-167]()`

### Parameter Initialization
The `dt_bias` is initialized using a log-uniform distribution between `dt_min` and `dt_max`, then transformed to ensure the initial $\Delta$ values are within a stable range.
*   **Initialization Code:** `[mamba_ssm/modules/mamba3.py:82-88]()`

### Normalization
The $B$ and $C$ matrices are normalized using `RMSNormGated` before being used in the scan operation. If `is_outproj_norm` is enabled, an additional normalization layer is applied to the output of the SSM before the final linear projection.
*   **Normalization Code:** `[mamba_ssm/modules/mamba3.py:97-98]()`, `[mamba_ssm/modules/mamba3.py:114-121]()`.

Sources: `[mamba_ssm/modules/mamba3.py:1-125]()`, `[mamba_ssm/ops/triton/angle_cumsum.py:1-41]()`.

---

# Page: Language Model Implementation

# Language Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/models/config_mamba.py](mamba_ssm/models/config_mamba.py)
- [mamba_ssm/models/mixer_seq_simple.py](mamba_ssm/models/mixer_seq_simple.py)
- [mamba_ssm/modules/mha.py](mamba_ssm/modules/mha.py)
- [mamba_ssm/modules/mlp.py](mamba_ssm/modules/mlp.py)
- [mamba_ssm/utils/hf.py](mamba_ssm/utils/hf.py)

</details>



This page documents the complete language model implementation built on top of the Mamba SSM architecture. It covers `MambaLMHeadModel`, the primary user-facing model class, along with its configuration system, initialization process, and integration with the Hugging Face ecosystem.

## Overview

The language model implementation consists of three primary components that define the model structure, hyperparameters, and loading utilities.

| Class / Function | File | Purpose |
|-------|------|---------|
| `MambaLMHeadModel` | [mamba_ssm/models/mixer_seq_simple.py:215-310]() | Complete language model with embedding, backbone, and LM head. |
| `MixerModel` | [mamba_ssm/models/mixer_seq_simple.py:118-212]() | Sequence model backbone consisting of stacked blocks. |
| `MambaConfig` | [mamba_ssm/models/config_mamba.py:4-19]() | Configuration dataclass for model hyperparameters. |
| `create_block` | [mamba_ssm/models/mixer_seq_simple.py:29-82]() | Factory function to instantiate blocks (Mamba1, Mamba2, or MHA). |

The architecture follows a standard language modeling pattern: token embeddings → backbone processing → language modeling head for next-token prediction.

Sources: [mamba_ssm/models/mixer_seq_simple.py:1-310](), [mamba_ssm/models/config_mamba.py:1-19]()

## Architecture Hierarchy

The following diagram maps the relationship between the high-level Language Model classes and the specific modules defined in the codebase.

```mermaid
graph TB
    LM["MambaLMHeadModel<br/>(mixer_seq_simple.py:215)"]
    CONFIG["MambaConfig<br/>(config_mamba.py:5)"]
    EMBED["nn.Embedding<br/>vocab_size × d_model"]
    BACKBONE["MixerModel<br/>(mixer_seq_simple.py:118)"]
    LMHEAD["nn.Linear<br/>d_model × vocab_size<br/>lm_head"]
    
    LAYERS["nn.ModuleList<br/>layers"]
    BLOCK_FACTORY["create_block()<br/>(mixer_seq_simple.py:29)"]
    BLOCK["Block<br/>(modules/block.py)"]
    NORMF["norm_f<br/>LayerNorm/RMSNorm"]
    
    MIXER_M1["Mamba (v1)<br/>(modules/mamba_simple.py)"]
    MIXER_M2["Mamba2<br/>(modules/mamba2.py)"]
    MIXER_MHA["MHA<br/>(modules/mha.py)"]
    MLP["GatedMLP<br/>(modules/mlp.py)"]
    
    CONFIG --> LM
    LM --> EMBED
    LM --> BACKBONE
    LM --> LMHEAD
    
    BACKBONE --> LAYERS
    LAYERS --> BLOCK_FACTORY
    BLOCK_FACTORY --> BLOCK
    BACKBONE --> NORMF
    
    BLOCK --> MIXER_M1
    BLOCK --> MIXER_M2
    BLOCK --> MIXER_MHA
    BLOCK --> MLP
    
    EMBED -.weight tied.-> LMHEAD
```

**MambaLMHeadModel Architecture**: The model is composed of an embedding layer, a `MixerModel` backbone containing stacked blocks, and a language modeling head. Each block contains a mixer component (Mamba, Mamba2, or MHA), optional `GatedMLP`, and normalization layers.

Sources: [mamba_ssm/models/mixer_seq_simple.py:215-270](), [mamba_ssm/models/mixer_seq_simple.py:29-82]()

## MambaConfig

The `MambaConfig` dataclass defines all model hyperparameters and configuration options.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `d_model` | int | 2560 | Model dimension (hidden size). [config_mamba.py:7]() |
| `d_intermediate` | int | 0 | MLP intermediate dimension (0 = no MLP). [config_mamba.py:8]() |
| `n_layer` | int | 64 | Number of layers in the backbone. [config_mamba.py:9]() |
| `vocab_size` | int | 50277 | Vocabulary size. [config_mamba.py:10]() |
| `ssm_cfg` | dict | {} | Config for SSM blocks (e.g., `layer="Mamba2"`). [config_mamba.py:11]() |
| `attn_layer_idx` | list | [] | Layer indices to use `MHA` instead of Mamba. [config_mamba.py:12]() |
| `attn_cfg` | dict | {} | Configuration passed to `MHA` layers. [config_mamba.py:13]() |
| `rms_norm` | bool | True | Use `RMSNorm` instead of `LayerNorm`. [config_mamba.py:14]() |
| `residual_in_fp32` | bool | True | Keep residuals in FP32 precision. [config_mamba.py:15]() |
| `fused_add_norm` | bool | True | Fuse residual addition with normalization. [config_mamba.py:16]() |
| `tie_embeddings` | bool | True | Tie embedding and LM head weights. [config_mamba.py:18]() |

The `ssm_cfg` dictionary is used by the `create_block` factory to determine which SSM version to instantiate ("Mamba1" or "Mamba2") [mamba_ssm/models/mixer_seq_simple.py:53-57]().

Sources: [mamba_ssm/models/config_mamba.py:4-19](), [mamba_ssm/models/mixer_seq_simple.py:43-61]()

## MixerModel Backbone

The `MixerModel` class [mamba_ssm/models/mixer_seq_simple.py:118-212]() implements the core sequence processing backbone.

### Initialization and Weight Setup

The initialization process [mamba_ssm/models/mixer_seq_simple.py:119-182]() follows these steps:
1. **Embedding**: Creates `nn.Embedding(vocab_size, d_model)` [line 140]().
2. **Layer Stack**: Iteratively calls `create_block` for `n_layer` iterations to build `self.layers` [lines 152-169]().
3. **Final Norm**: Instantiates `self.norm_f` using either `nn.LayerNorm` or `RMSNorm` [lines 171-173]().
4. **Initialization**: Calls `_init_weights` [line 175](). This function implements GPT-2 style scaling where output projections (`out_proj.weight`, `fc2.weight`) are scaled by `1/sqrt(n_layer)` [lines 107-115]().

### Forward Pass Data Flow

The forward pass [mamba_ssm/models/mixer_seq_simple.py:190-212]() implements a modified residual pattern: `Add -> LN -> Mixer`. This allows for performance optimizations through fused kernels.

```mermaid
graph TD
    INPUT["input_ids<br/>(batch, seq)"]
    EMB["self.embedding"]
    HIDDEN["hidden_states"]
    RESIDUAL["residual = None"]
    
    subgraph "Layer Loop"
        LAYER["layer: Block"]
    end
    
    FUSED_CHECK{"self.fused_add_norm?"}
    MANUAL_ADD["hidden + residual"]
    MANUAL_NORM["self.norm_f"]
    FUSED_OP["layer_norm_fn / rms_norm_fn<br/>(Friton fused)"]
    
    INPUT --> EMB
    EMB --> HIDDEN
    EMB --> RESIDUAL
    HIDDEN --> LAYER
    RESIDUAL --> LAYER
    LAYER -->|Update| HIDDEN
    LAYER -->|Update| RESIDUAL
    
    HIDDEN --> FUSED_CHECK
    RESIDUAL --> FUSED_CHECK
    
    FUSED_CHECK -->|False| MANUAL_ADD
    MANUAL_ADD --> MANUAL_NORM
    FUSED_CHECK -->|True| FUSED_OP
    
    MANUAL_NORM --> FINAL["Final hidden_states"]
    FUSED_OP --> FINAL
```

Sources: [mamba_ssm/models/mixer_seq_simple.py:118-212](), [mamba_ssm/models/mixer_seq_simple.py:142-150]()

## Block Creation Factory

The `create_block` function [mamba_ssm/models/mixer_seq_simple.py:29-82]() is the central factory for hybrid architecture support.

### Component Selection Logic
1. **Mixer Selection**: 
   - If `layer_idx` is in `attn_layer_idx`, it instantiates `MHA` [line 63]().
   - Otherwise, it checks `ssm_cfg.get("layer", "Mamba1")` to choose between `Mamba` (v1) and `Mamba2` [lines 53-61]().
2. **MLP Selection**: 
   - If `d_intermediate == 0`, it uses `nn.Identity` [line 68]().
   - Otherwise, it instantiates `GatedMLP` [line 70-72]().
3. **Normalization**: Chooses between `nn.LayerNorm` and `RMSNorm` [line 64-66]().

The resulting components are wrapped in a `Block` module [line 73-80](), which manages the residual connections and potential kernel fusion.

Sources: [mamba_ssm/models/mixer_seq_simple.py:29-82](), [mamba_ssm/modules/mlp.py:6-34](), [mamba_ssm/modules/mha.py:44-108]()

## MambaLMHeadModel

The `MambaLMHeadModel` class [mamba_ssm/models/mixer_seq_simple.py:215-310]() provides the full LM interface, inheriting from `GenerationMixin` for text generation.

### Key Features
- **Vocabulary Padding**: Automatically pads `vocab_size` to a multiple of `pad_vocab_size_multiple` (default 8) to optimize GPU kernel performance [lines 239-240]().
- **Weight Tying**: If `config.tie_embeddings` is True, the `lm_head.weight` is shared with `backbone.embedding.weight` [lines 267-269]().
- **Inference Caching**: Provides `allocate_inference_cache` which recursively calls the cache allocation methods of all internal layers (SSM or MHA) [lines 184-188](), [lines 271-272]().
- **Logit Slicing**: The `forward` method supports `num_last_tokens`, allowing the model to compute logits only for the end of a sequence during training or evaluation [lines 280-282]().

Sources: [mamba_ssm/models/mixer_seq_simple.py:215-284](), [mamba_ssm/models/config_mamba.py:17-18]()

## Hugging Face Integration

The model is designed to be compatible with the Hugging Face ecosystem via helper utilities.

### Loading and Saving
- **`from_pretrained`**: A class method that uses `load_config_hf` and `load_state_dict_hf` to fetch models from the Hub [lines 286-292]().
- **`save_pretrained`**: Manually saves the `config.json` and `pytorch_model.bin` to a local directory [lines 294-310]().
- **HF Utilities**: `load_config_hf` and `load_state_dict_hf` utilize the `transformers` library's `cached_file` utility to handle Hub downloads and caching [mamba_ssm/utils/hf.py:9-23]().

Sources: [mamba_ssm/models/mixer_seq_simple.py:286-310](), [mamba_ssm/utils/hf.py:1-23]()

---

# Page: Selective State Space Operations

# Selective State Space Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/tensor_parallel.py](mamba_ssm/distributed/tensor_parallel.py)
- [mamba_ssm/ops/selective_scan_interface.py](mamba_ssm/ops/selective_scan_interface.py)
- [mamba_ssm/utils/torch.py](mamba_ssm/utils/torch.py)

</details>



Selective State Space Operations are the core computational primitives that power Mamba models. This page introduces the fundamental SSM operations, their mathematical foundation, and the operational hierarchy implemented in the `mamba_ssm.ops` module. For detailed API specifications, see child pages [Selective Scan Interface](#3.1), [State Update Operations](#3.2), [Chunk-based State Computation](#3.3), and [Combined SSD Operations](#3.4).

## Overview of Selective State Space Models

Selective State Space Models extend traditional state space models by making the state transition parameters input-dependent, allowing the model to selectively choose which information to remember or forget based on the input. This selective mechanism enables efficient long-range dependency modeling without the quadratic complexity of attention mechanisms.

The key innovation is that the time-step dependency parameter ($\Delta$ or delta) is computed as a function of the input, allowing the model to adapt its memory retention dynamically.

## Operation Hierarchy

The SSM operations are organized in a three-tier hierarchy, from high-level complete operations to low-level kernel primitives:

**Diagram: SSM Operation Stack**
```mermaid
graph TB
    subgraph "High-Level Operations"
        SSF["selective_scan_fn<br/>mamba_ssm/ops/selective_scan_interface.py"]
        MIF["MambaInnerFn<br/>mamba_ssm/ops/selective_scan_interface.py"]
    end
    
    subgraph "Mid-Level Combined Operations"
        CHUNK["MambaChunkScanCombinedFn<br/>ssd_combined.py"]
        STATE_UP["selective_state_update<br/>selective_state_update.py"]
    end
    
    subgraph "Low-Level Kernel Primitives"
        CUMSUM["_chunk_cumsum_fwd/bwd<br/>ssd_chunk_state.py"]
        CHUNK_STATE["_chunk_state_fwd/bwd<br/>ssd_chunk_state.py"]
        STATE_PASS["_state_passing_fwd/bwd<br/>ssd_chunk_state.py"]
    end
    
    subgraph "Backend Implementations"
        CUDA["selective_scan_cuda<br/>C++/CUDA Extensions"]
        TRITON["Triton JIT Kernels<br/>GPU Optimized"]
    end
    
    SSF --> CUDA
    MIF --> SSF
    MIF --> CUDA
    
    CHUNK --> CUMSUM
    CHUNK --> CHUNK_STATE
    CHUNK --> STATE_PASS
    
    STATE_UP --> TRITON
    
    CUMSUM --> TRITON
    CHUNK_STATE --> TRITON
    STATE_PASS --> TRITON
```

Sources: [mamba_ssm/ops/selective_scan_interface.py:23-57](), [mamba_ssm/ops/selective_scan_interface.py:106-112](), [mamba_ssm/ops/selective_scan_interface.py:184-248]()

**Diagram: SSM Data Flow to Code Entities**
```mermaid
graph LR
    subgraph "Input Tensors"
        U["u: Input<br/>(B, D, L)"]
        XZ["xz: Gated Input<br/>(B, 2*D, L)"]
    end
    
    subgraph "Core Function Logic"
        SSF_LOGIC["SelectiveScanFn.forward<br/>selective_scan_interface.py"]
        MIF_LOGIC["MambaInnerFn.forward<br/>selective_scan_interface.py"]
    end
    
    subgraph "Parameters"
        DELTA["delta: dt_proj.weight<br/>(B, D, L)"]
        B_PARAM["B: x_proj.weight<br/>(B, N, L)"]
        C_PARAM["C: x_proj.weight<br/>(B, N, L)"]
        A_PARAM["A: A_log<br/>(D, N)"]
    end
    
    subgraph "Execution"
        CUDA_FWD["selective_scan_cuda.fwd"]
    end
    
    U --> SSF_LOGIC
    XZ --> MIF_LOGIC
    MIF_LOGIC --> DELTA
    MIF_LOGIC --> B_PARAM
    MIF_LOGIC --> C_PARAM
    
    DELTA --> SSF_LOGIC
    B_PARAM --> SSF_LOGIC
    C_PARAM --> SSF_LOGIC
    A_PARAM --> SSF_LOGIC
    
    SSF_LOGIC --> CUDA_FWD
```

Sources: [mamba_ssm/ops/selective_scan_interface.py:26-46](), [mamba_ssm/ops/selective_scan_interface.py:188-248]()

## Mathematical Foundation

Selective State Space Models extend traditional linear state space models by making key parameters input-dependent, enabling selective information flow. The discrete-time formulation implemented in `selective_scan_ref` is:

**State Update:**
`h(t) = exp(Δ(x) ⊙ A) ⊙ h(t-1) + (Δ(x) ⊙ B(x)) ⊙ u(t)`

**Output Computation:**
`y(t) = C(x) ⊙ h(t) + D ⊙ u(t)`

**Parameter Definitions:**

| Parameter | Shape | Code Symbol | Description |
|-----------|-------|-------------|-------------|
| $u(t)$ | (B, D, L) | `u` | Input sequence |
| $h(t)$ | (B, D, N) | `x` (in loop) | Hidden state (N = `dstate`) |
| $\Delta(x)$ | (B, D, L) | `delta` | Time-step parameter, input-dependent |
| $A$ | (D, N) | `A` | State transition matrix, learned |
| $B(x)$ | (B, N, L) | `B` | Input projection matrix, selective |
| $C(x)$ | (B, N, L) | `C` | Output projection matrix, selective |
| $D$ | (D,) | `D` | Skip connection weight |

Sources: [mamba_ssm/ops/selective_scan_interface.py:115-181](), [mamba_ssm/ops/selective_scan_interface.py:188-248]()

## Core Operations Overview

The `mamba_ssm.ops` module provides several categories of SSM operations:

### 1. High-Level Complete Operations

**`selective_scan_fn(...)`**
- Primary SSM operation interface using `SelectiveScanFn` autograd.
- Takes pre-computed parameters (`u`, `delta`, `A`, `B`, `C`).
- Backend: Dispatches to `selective_scan_cuda.fwd` for high-performance sequence processing.
- Implementation: [mamba_ssm/ops/selective_scan_interface.py:106-112]()

**`MambaInnerFn`**
- Complete Mamba block operation fused into a single autograd function.
- Combines: 1D convolution → parameter projection → selective scan → output projection.
- Supports activation gating (`z`) and optional RMS normalization for `B` and `C`.
- Implementation: [mamba_ssm/ops/selective_scan_interface.py:184-368]()

### 2. State Update Operations

**`selective_state_update(...)`**
- Single-step state update for incremental inference (decoding).
- Updates hidden state in-place for one time step.
- Optimized for autoregressive generation where sequence length $L=1$.
- Implementation details: [State Update Operations](#3.2)

### 3. Chunk-based and Distributed Operations

**`MambaChunkScanCombinedFn`**
- Processes sequences in chunks for memory efficiency and parallelization.
- Enables training on long sequences by avoiding the full $O(L)$ scan materialization.
- Implementation details: [Chunk-based State Computation](#3.3)

**`ParallelLinearFunc`**
- Provides distributed primitives for Tensor Parallelism.
- Implements `all_gather_raw` and `reduce_scatter_raw` fused with linear layers.
- Implementation: [mamba_ssm/distributed/tensor_parallel.py:23-98]()

## Core Operation: Selective Scan

The `selective_scan_fn` function is the primary interface for the selective scan operation. It manages tensor contiguity and shape rearrangement (e.g., squeezing `B` and `C` if they are 3D) before calling the CUDA backend.

The function returns the output tensor and optionally the `last_state` of shape `(batch, dim, dstate)`. Note that the gradient of the last state is not considered in the backward pass.

Sources: [mamba_ssm/ops/selective_scan_interface.py:26-56](), [mamba_ssm/ops/selective_scan_interface.py:106-112]()

### Selective Scan Reference Implementation

For understanding the algorithm, the repository provides `selective_scan_ref`. This implementation shows the explicit recurrence:
1. Apply `delta_bias` and `F.softplus` to `delta` [mamba_ssm/ops/selective_scan_interface.py:133-136]().
2. Discretize $A$ and $B$ using the time-step $\Delta$: `deltaA = torch.exp(...)` [mamba_ssm/ops/selective_scan_interface.py:150]().
3. Loop through sequence length $L$:
   - `x = deltaA[:, :, i] * x + deltaB_u[:, :, i]` [mamba_ssm/ops/selective_scan_interface.py:163]().
   - `y = torch.einsum('bdn,bn->bd', x, C[:, :, i])` [mamba_ssm/ops/selective_scan_interface.py:168]().

## Distributed Integration

Mamba supports large-scale training via Tensor Parallelism (TP). The `ColumnParallelLinear` and `RowParallelLinear` classes utilize `ParallelLinearFunc` to split model weights across multiple GPUs.

- **ColumnParallelLinear**: Splits the output dimension. Performs `all_gather` on input if `sequence_parallel` is enabled [mamba_ssm/distributed/tensor_parallel.py:111-148]().
- **RowParallelLinear**: Splits the input dimension. Performs `reduce_scatter` or `all_reduce` on the output to aggregate results [mamba_ssm/distributed/tensor_parallel.py:151-180]().

Sources: [mamba_ssm/distributed/tensor_parallel.py:1-180]()

---

# Page: Selective Scan Interface

# Selective Scan Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/distributed/tensor_parallel.py](mamba_ssm/distributed/tensor_parallel.py)
- [mamba_ssm/ops/selective_scan_interface.py](mamba_ssm/ops/selective_scan_interface.py)
- [mamba_ssm/utils/torch.py](mamba_ssm/utils/torch.py)

</details>



## Purpose and Scope

This page documents the high-level Python API for selective scan operations in Mamba models. The interface provides two primary functions: `selective_scan_fn` for core state-space model operations and `mamba_inner_fn` for complete Mamba block computation. Both functions implement custom PyTorch autograd operations with CUDA-accelerated forward and backward passes.

For lower-level chunk-based implementations, see [Chunk-based State Computation](3.3). For single-step state updates used in generation, see [State Update Operations](3.2). For the underlying Triton kernels, see [Triton Kernel Architecture](4.1).

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:1-420]()

## API Overview

The selective scan interface exposes two main entry points, each consisting of a user-facing function wrapper and an underlying `torch.autograd.Function` implementation:

| Function | Purpose | Autograd Class | CUDA Backend |
|----------|---------|----------------|--------------|
| `selective_scan_fn` | Core SSM scan operation | `SelectiveScanFn` | `selective_scan_cuda.fwd/bwd` |
| `mamba_inner_fn` | Complete Mamba block with conv1d + projection | `MambaInnerFn` | `selective_scan_cuda.fwd/bwd` + `causal_conv1d` |

### Architecture and Data Flow

The following diagram illustrates how the Python interface bridges the user-facing API to the underlying CUDA kernels and reference implementations.

```mermaid
graph TB
    subgraph "Public API [mamba_ssm/ops/selective_scan_interface.py]"
        API_SCAN["selective_scan_fn()<br/>(User-facing wrapper)"]
        API_INNER["mamba_inner_fn()<br/>(User-facing wrapper)"]
    end
    
    subgraph "PyTorch Autograd Integration"
        CLASS_SCAN["SelectiveScanFn<br/>(torch.autograd.Function)"]
        CLASS_INNER["MambaInnerFn<br/>(torch.autograd.Function)"]
    end
    
    subgraph "Forward/Backward Methods"
        SCAN_FWD["SelectiveScanFn.forward()"]
        SCAN_BWD["SelectiveScanFn.backward()"]
        INNER_FWD["MambaInnerFn.forward()"]
        INNER_BWD["MambaInnerFn.backward()"]
    end
    
    subgraph "CUDA Backend [selective_scan_cuda]"
        CUDA_FWD["selective_scan_cuda.fwd()"]
        CUDA_BWD["selective_scan_cuda.bwd()"]
        CONV_FWD["causal_conv1d_fwd_function()"]
        CONV_BWD["causal_conv1d_bwd_function()"]
    end
    
    subgraph "Reference Implementations"
        REF_SCAN["selective_scan_ref()"]
        REF_INNER["mamba_inner_ref()"]
    end
    
    API_SCAN --> CLASS_SCAN
    API_INNER --> CLASS_INNER
    
    CLASS_SCAN --> SCAN_FWD
    CLASS_SCAN --> SCAN_BWD
    CLASS_INNER --> INNER_FWD
    CLASS_INNER --> INNER_BWD
    
    SCAN_FWD --> CUDA_FWD
    SCAN_BWD --> CUDA_BWD
    INNER_FWD --> CUDA_FWD
    INNER_FWD --> CONV_FWD
    INNER_BWD --> CUDA_BWD
    INNER_BWD --> CONV_BWD
    
    REF_SCAN -.validates.-> API_SCAN
    REF_INNER -.validates.-> API_INNER
```

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:23-420](), [mamba_ssm/ops/selective_scan_interface.py:20]()

## SelectiveScanFn: Core Selective Scan Operation

### Function Signature and Parameters

The `selective_scan_fn` function [mamba_ssm/ops/selective_scan_interface.py:106-112]() wraps the `SelectiveScanFn.apply()` method to perform the core selective state-space scan operation.

**Parameters:**

| Parameter | Shape | Type | Description |
|-----------|-------|------|-------------|
| `u` | `(B, D, L)` | `torch.Tensor` | Input sequence |
| `delta` | `(B, D, L)` | `torch.Tensor` | Time-step discretization parameter |
| `A` | `(D, N)` | `torch.Tensor` | State transition matrix (can be complex) |
| `B` | `(D, N)` or `(B, N, L)` or `(B, G, N, L)` | `torch.Tensor` | Input-to-state matrix |
| `C` | `(D, N)` or `(B, N, L)` or `(B, G, N, L)` | `torch.Tensor` | State-to-output matrix |
| `D` | `(D,)` | `torch.Tensor` (optional) | Skip connection parameter |
| `z` | `(B, D, L)` | `torch.Tensor` (optional) | Gate values for output gating |
| `delta_bias` | `(D,)` | `torch.Tensor` (optional) | Bias added to delta (fp32) |
| `delta_softplus` | - | `bool` | Apply softplus to delta after bias |
| `return_last_state` | - | `bool` | Return final state for recurrent inference |

**Returns:**
- If `return_last_state=False`: `out` with shape `(B, D, L)`
- If `return_last_state=True`: `(out, last_state)` where `last_state` has shape `(B, D, N)`

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:106-112](), [mamba_ssm/ops/selective_scan_interface.py:115-182]()

### Forward Pass Implementation

The forward pass performs selective state-space scanning using the CUDA-optimized implementation.

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["u, delta, A, B, C<br/>(ensure contiguous)"]
        RESHAPE["Reshape B, C<br/>if dim==3 to dim==4"]
    end
    
    subgraph "CUDA Forward"
        CUDA_CALL["selective_scan_cuda.fwd()"]
        OUTPUT["out, x, out_z"]
    end
    
    subgraph "Context Saving"
        SAVE_CTX["ctx.save_for_backward()<br/>(u, delta, A, B, C, D, z, x)"]
        FLAGS["ctx.delta_softplus<br/>ctx.has_z<br/>ctx.squeeze_B/C"]
    end
    
    subgraph "Return"
        EXTRACT["last_state = x[:, :, -1, 1::2]"]
        RET["return out or (out, last_state)"]
    end
    
    INPUT --> RESHAPE
    RESHAPE --> CUDA_CALL
    CUDA_CALL --> OUTPUT
    OUTPUT --> SAVE_CTX
    OUTPUT --> EXTRACT
    SAVE_CTX --> FLAGS
    FLAGS --> RET
    EXTRACT --> RET
```

**Key implementation details:**

1. **Contiguity checks**: [mamba_ssm/ops/selective_scan_interface.py:28-39]() ensures all tensors are contiguous in memory before passing to CUDA.
2. **Dimension handling**: If `B` or `C` are 3D tensors `(B, N, L)`, they are reshaped to 4D `(B, 1, N, L)` for unified processing [mamba_ssm/ops/selective_scan_interface.py:40-45]().
3. **CUDA kernel invocation**: [mamba_ssm/ops/selective_scan_interface.py:46]() calls the compiled C++/CUDA extension.
4. **State extraction**: The last state is extracted from the full state tensor `x` at position `[:, :, -1, 1::2]` [mamba_ssm/ops/selective_scan_interface.py:49]().

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:25-56]()

### Backward Pass Implementation

The backward pass computes gradients for all input parameters.

```mermaid
graph TB
    subgraph "Input"
        DOUT["dout<br/>(gradient from next layer)"]
        CTX["ctx.saved_tensors<br/>(u, delta, A, B, C, D, z, x, out)"]
    end
    
    subgraph "CUDA Backward"
        CUDA_BWD["selective_scan_cuda.bwd()"]
        GRADS["du, ddelta, dA, dB, dC, dD, ddelta_bias, dz"]
    end
    
    subgraph "Gradient Reshaping"
        UNSQUEEZE["dB.squeeze(1) if squeeze_B<br/>dC.squeeze(1) if squeeze_C"]
    end
    
    subgraph "Return"
        RET_GRADS["return (du, ddelta, dA, dB, dC, dD, dz, ddelta_bias, None, None)"]
    end
    
    DOUT --> CUDA_BWD
    CTX --> CUDA_BWD
    CUDA_BWD --> GRADS
    GRADS --> UNSQUEEZE
    UNSQUEEZE --> RET_GRADS
```

**Key implementation details:**

1. **Contiguity**: Output gradient `dout` is made contiguous if needed [mamba_ssm/ops/selective_scan_interface.py:66-67]().
2. **CUDA backward kernel**: [mamba_ssm/ops/selective_scan_interface.py:71-74]() invokes the backward pass with all saved tensors.
3. **Dimension restoration**: Gradients for `B` and `C` are squeezed back to original dimensions if they were 3D inputs [mamba_ssm/ops/selective_scan_interface.py:76-77]().

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:58-83]()

### Reference Implementation

The `selective_scan_ref` function [mamba_ssm/ops/selective_scan_interface.py:115-182]() provides a pure PyTorch implementation for validation. It follows Algorithm 2 from the Mamba paper, computing the scan recurrently:

- **State update equation**: `x[i] = deltaA[i] * x[i-1] + deltaB_u[i]` [mamba_ssm/ops/selective_scan_interface.py:163]()
- **Output equation**: `y[i] = C @ x[i] + D * u[i]` [mamba_ssm/ops/selective_scan_interface.py:165-177]()

The reference implementation supports:
- Complex-valued matrices (A, B, C) [mamba_ssm/ops/selective_scan_interface.py:140-144]()
- Variable vs. constant B and C (time-varying parameters) [mamba_ssm/ops/selective_scan_interface.py:138-139]()
- Grouped B and C matrices with shape `(B, G, N, L)` [mamba_ssm/ops/selective_scan_interface.py:157-160]()

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:115-182]()

## MambaInnerFn: Complete Mamba Block Operation

The `mamba_inner_fn` function fuses the entire Mamba block computation including 1D causal convolution, projections, selective scan, and output projection.

### Forward Pass Pipeline

The `MambaInnerFn.forward` method implements a multi-stage pipeline:

```mermaid
graph TB
    subgraph "Stage 1: Input Processing"
        SPLIT["x, z = xz.chunk(2, dim=1)"]
    end
    
    subgraph "Stage 2: Causal Convolution"
        CONV["conv1d_out = causal_conv1d_fwd_function(x, conv1d_weight, conv1d_bias)"]
    end
    
    subgraph "Stage 3: Projection to SSM Parameters"
        X_DBL["x_dbl = F.linear(conv1d_out, x_proj_weight)"]
        DELTA["delta = delta_proj_weight @ x_dbl[:, :delta_rank]"]
        B_VAR["B = x_dbl[:, delta_rank:delta_rank+d_state] + B_proj_bias"]
        C_VAR["C = x_dbl[:, -d_state:] + C_proj_bias"]
    end
    
    subgraph "Stage 4: Optional RMSNorm"
        NORM_B["B = rms_norm_forward(B, b_rms_weight) if b_rms_weight"]
        NORM_C["C = rms_norm_forward(C, c_rms_weight) if c_rms_weight"]
        NORM_DT["delta = rms_norm_forward(delta, dt_rms_weight) if dt_rms_weight"]
    end
    
    subgraph "Stage 5: Selective Scan"
        SCAN["out, scan_intermediates, out_z = selective_scan_cuda.fwd(conv1d_out, delta, A, B, C, D, z, delta_bias)"]
    end
    
    subgraph "Stage 6: Output Projection"
        OUT_PROJ["return F.linear(out_z, out_proj_weight, out_proj_bias)"]
    end
    
    SPLIT --> CONV
    CONV --> X_DBL
    X_DBL --> DELTA
    X_DBL --> B_VAR
    X_DBL --> C_VAR
    DELTA --> NORM_DT
    B_VAR --> NORM_B
    C_VAR --> NORM_C
    NORM_B --> SCAN
    NORM_C --> SCAN
    NORM_DT --> SCAN
    SCAN --> OUT_PROJ
```

**Key implementation details:**

1. **Causal convolution**: [mamba_ssm/ops/selective_scan_interface.py:211-213]() applies depth-wise causal 1D convolution. This requires the `causal-conv1d` package.
2. **Parameter projection**: [mamba_ssm/ops/selective_scan_interface.py:217-246]() computes SSM parameters from the convolution output.
3. **Optional normalization**: [mamba_ssm/ops/selective_scan_interface.py:250-261]() applies RMSNorm to B, C, or delta if corresponding weights provided.
4. **Checkpointing**: When `checkpoint_lvl=1`, intermediate activations (`conv1d_out`, `delta`) are recomputed during backward to save memory [mamba_ssm/ops/selective_scan_interface.py:273-274]().

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:186-278](), [mamba_ssm/ops/selective_scan_interface.py:293-316]()

## Distributed Tensor Parallel Primitives

The interface also integrates with distributed training primitives defined in `mamba_ssm/distributed/tensor_parallel.py`. These allow Mamba models to scale across multiple GPUs.

| Class | Purpose | Implementation Detail |
|-------|---------|-----------------------|
| `ParallelLinearFunc` | Base autograd function for parallel linear layers | Handles `all_gather_raw` and `reduce_scatter_raw` [mamba_ssm/distributed/tensor_parallel.py:23-98]() |
| `ColumnParallelLinear` | Splits weights across output features | Performs `all_gather` on input if `sequence_parallel` is enabled [mamba_ssm/distributed/tensor_parallel.py:111-148]() |
| `RowParallelLinear` | Splits weights across input features | Performs `reduce_scatter` or `all_reduce` on output [mamba_ssm/distributed/tensor_parallel.py:151-182]() |

**Sources:** [mamba_ssm/distributed/tensor_parallel.py:23-182]()

## Dependencies and External Interfaces

### CUDA Extension Interface
Both functions rely on the `selective_scan_cuda` extension compiled from C++/CUDA sources. It provides `fwd()` and `bwd()` kernels [mamba_ssm/ops/selective_scan_interface.py:20]().

### Causal Conv1D Integration
The `causal-conv1d` package is an optional but critical dependency for the `mamba_inner_fn` [mamba_ssm/ops/selective_scan_interface.py:9-16](). It provides the `causal_conv1d_fwd_function` and `causal_conv1d_bwd_function` [mamba_ssm/ops/selective_scan_interface.py:211-213]().

### Triton Kernel Integration
The interface uses Triton kernels for normalization operations. The `rms_norm_forward()` function [mamba_ssm/ops/selective_scan_interface.py:86-103]() uses `_layer_norm_fwd` from the Triton implementation [mamba_ssm/ops/triton/layer_norm.py]().

**Sources:** [mamba_ssm/ops/selective_scan_interface.py:9-20](), [mamba_ssm/ops/selective_scan_interface.py:86-103]()

---

# Page: State Update Operations

# State Update Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/ops/triton/selective_state_update.py](mamba_ssm/ops/triton/selective_state_update.py)
- [mamba_ssm/ops/triton/softplus.py](mamba_ssm/ops/triton/softplus.py)

</details>



This page documents the single-step state update operation in Mamba, which updates the hidden state based on a single input token. The `selective_state_update` function implements the core recurrence relation that processes one timestep at a time, as opposed to the full-sequence `selective_scan_fn` operation (see page 3.1). This operation is critical for autoregressive generation where states must be updated incrementally.

The state update follows the discrete-time state space model equation:
```
state_new = dA * state_old + dB * x
output = C * state_new + D * x
```

Where `dA = exp(A * dt)` and `dB = B * dt` (or $B \cdot dt$ in the discretized form) represent the transition and input matrices.

Sources: [mamba_ssm/ops/triton/selective_state_update.py:135-150](), [mamba_ssm/ops/triton/selective_state_update.py:224-285]()

## Matrix Interactions and Role of Each Parameter

The state update operation involves several matrices and parameters, each with a specific role in controlling information flow:

| Parameter | Shape | Role | Notes |
|-----------|-------|------|-------|
| `state` | `(batch, nheads, dim, dstate)` | Hidden state vector | Updated in-place; carries information across timesteps [mamba_ssm/ops/triton/selective_state_update.py:139]() |
| `x` | `(batch, nheads, dim)` | Input at current timestep | Single token embedding [mamba_ssm/ops/triton/selective_state_update.py:140]() |
| `dt` | `(batch, nheads, dim)` | Step size / time delta | Controls discretization; input-dependent [mamba_ssm/ops/triton/selective_state_update.py:141]() |
| `A` | `(nheads, dim, dstate)` | State transition matrix | Exponentially decays state; typically negative [mamba_ssm/ops/triton/selective_state_update.py:142]() |
| `B` | `(batch, ngroups, dstate)` | Input-to-state projection | Input-dependent; controls what information enters state [mamba_ssm/ops/triton/selective_state_update.py:143]() |
| `C` | `(batch, ngroups, dstate)` | State-to-output projection | Input-dependent; controls what information is read from state [mamba_ssm/ops/triton/selective_state_update.py:144]() |
| `D` | `(nheads, dim)` | Skip connection | Optional direct input-to-output path [mamba_ssm/ops/triton/selective_state_update.py:145]() |
| `z` | `(batch, nheads, dim)` | Gating parameter | Optional SiLU gating applied to output [mamba_ssm/ops/triton/selective_state_update.py:146]() |
| `dt_bias` | `(nheads, dim)` | Bias for time delta | Optional; added to `dt` before processing [mamba_ssm/ops/triton/selective_state_update.py:147]() |

### Selective State Update: Matrix Interaction Flow

The following diagram shows how these matrices interact in the `selective_state_update` function:

Title: Matrix Interaction Flow in selective_state_update
```mermaid
flowchart TB
    subgraph inputs["Inputs"]
        x["x: input token"]
        state_in["state: hidden state"]
        dt_in["dt: time delta"]
        A["A: transition matrix"]
        B_in["B: input projection"]
        C_in["C: output projection"]
        D_in["D: skip connection"]
        z_in["z: gating"]
        dt_bias_in["dt_bias: delta bias"]
    end
    
    subgraph discretize["Discretization"]
        dt_proc["dt_processed = dt + dt_bias"]
        dt_soft["dt = softplus(dt) if dt_softplus"]
        dA_calc["dA = exp(A * dt)"]
        dB_calc["dB = B * dt"]
    end
    
    subgraph update["State Update"]
        state_update["state = state * dA + dB * x"]
    end
    
    subgraph output_calc["Output Calculation"]
        out_proj["out = sum(state * C, axis=-1)"]
        skip["out = out + x * D"]
        gate["out = out * silu(z)"]
    end
    
    dt_in --> dt_proc
    dt_bias_in --> dt_proc
    dt_proc --> dt_soft
    dt_soft --> dA_calc
    dt_soft --> dB_calc
    A --> dA_calc
    B_in --> dB_calc
    
    state_in --> state_update
    x --> state_update
    dA_calc --> state_update
    dB_calc --> state_update
    
    state_update --> out_proj
    C_in --> out_proj
    out_proj --> skip
    x --> skip
    D_in --> skip
    skip --> gate
    z_in --> gate
    
    gate --> final_out["output"]
```

Sources: [mamba_ssm/ops/triton/selective_state_update.py:95-132](), [mamba_ssm/ops/triton/selective_state_update.py:224-285]()

## The State Update Equation

The core recurrence relation is:

**Discretization:**
```
dA = exp(A * dt)
dB = B * dt  
```

**State Update:**
```
state_new = dA ⊙ state_old + dB ⊙ x
```

**Output:**
```
y = sum(state_new ⊙ C) + D ⊙ x
y = y ⊙ (z * sigmoid(z))  [if z is provided]
```

Where `⊙` denotes element-wise multiplication. The key insight is that `dt`, `B`, and `C` are all **input-dependent**, making the model selective about what information to incorporate and read from the state.

### Why These Matrices Matter

1. **`A` (State Transition)**: Typically negative, causing exponential decay. The term `exp(A * dt)` determines how much of the previous state to retain [mamba_ssm/ops/triton/selective_state_update.py:104]().
2. **`dt` (Delta/Step Size)**: Modulates both state decay (`dA`) and input influence (`dB`). Input-dependent `dt` allows the model to selectively "pause" or "fast-forward" through the state evolution [mamba_ssm/ops/triton/selective_state_update.py:122-125]().
3. **`B` (Input Projection)**: Maps the input `x` into the state space. Input-dependent `B` allows selective filtering of which input features affect the state [mamba_ssm/ops/triton/selective_state_update.py:114]().
4. **`C` (Output Projection)**: Reads information from the state. Input-dependent `C` allows selective reading of relevant state dimensions [mamba_ssm/ops/triton/selective_state_update.py:115]().
5. **`D` (Skip Connection)**: Provides a direct path from input to output, bypassing the state. Important for high-frequency information [mamba_ssm/ops/triton/selective_state_update.py:129]().
6. **`z` (Gating)**: Optional multiplicative gating (SiLU/Swish) applied to the output [mamba_ssm/ops/triton/selective_state_update.py:131]().

Sources: [mamba_ssm/ops/triton/selective_state_update.py:95-132]()

## API: `selective_state_update` Function

The main entry point is the `selective_state_update` function defined in [mamba_ssm/ops/triton/selective_state_update.py:135-221]():

```python
def selective_state_update(
    state, x, dt, A, B, C, 
    D=None, z=None, dt_bias=None, 
    dt_softplus=False,
    state_batch_indices=None
)
```

### Parameters

- **state**: Hidden state to update in-place.
- **x**: Current input token.
- **dt**: Time delta for discretization.
- **A**: State transition matrix.
- **B**: Input projection.
- **C**: Output projection.
- **D**: Optional skip connection.
- **z**: Optional gating.
- **dt_bias**: Optional bias added to `dt`.
- **dt_softplus**: Whether to apply softplus to `dt`.
- **state_batch_indices**: Optional indices for batched state updates, allowing skipping of padding tokens [mamba_ssm/ops/triton/selective_state_update.py:58-65]().

### Dimension Flexibility

The function supports both 3D and 4D tensor shapes. When 3D shapes are provided (no heads dimension), they are automatically expanded to 4D internally [mamba_ssm/ops/triton/selective_state_update.py:151-170]():

Title: API Dimension Normalization
```mermaid
flowchart LR
    subgraph api["API Entry Point: selective_state_update()"]
        input3d["3D inputs:<br/>state (B,D,N)<br/>x (B,D)"]
        input4d["4D inputs:<br/>state (B,H,D,N)<br/>x (B,H,D)"]
    end
    
    subgraph normalize["Dimension Normalization"]
        unsqueeze["Add heads dim<br/>if missing"]
        check_shapes["Validate shapes"]
    end
    
    subgraph kernel["_selective_scan_update_kernel"]
        compute["Compute with<br/>4D tensors"]
    end
    
    subgraph output["Output Processing"]
        squeeze["Remove heads dim<br/>if input was 3D"]
        return_val["Return output"]
    end
    
    input3d --> unsqueeze
    input4d --> check_shapes
    unsqueeze --> check_shapes
    check_shapes --> compute
    compute --> squeeze
    squeeze --> return_val
```

Sources: [mamba_ssm/ops/triton/selective_state_update.py:151-170](), [mamba_ssm/ops/triton/selective_state_update.py:219-221]()

## Triton Kernel Implementation

The core computation is performed by `_selective_scan_update_kernel`, a Triton GPU kernel defined in [mamba_ssm/ops/triton/selective_state_update.py:24-133]().

### Kernel Design

The kernel uses a 3D grid where each thread block processes:
- `pid_m`: A block of dimensions (controlled by `BLOCK_SIZE_M`) [mamba_ssm/ops/triton/selective_state_update.py:50]()
- `pid_b`: A specific batch index [mamba_ssm/ops/triton/selective_state_update.py:51]()
- `pid_h`: A specific head index [mamba_ssm/ops/triton/selective_state_update.py:52]()

### Computation Steps in `_selective_scan_update_kernel`

Title: Kernel Execution Logic
```mermaid
flowchart TB
    subgraph grid["Grid Layout (BLOCK_SIZE_M x batch x nheads)"]
        direction LR
        pid_m["pid_m: dimension block"]
        pid_b["pid_b: batch index"]
        pid_h["pid_h: head index"]
    end
    
    subgraph load["Load Phase"]
        load_state["Load state<br/>(offs_m x dstate)"]
        load_x["Load x<br/>(offs_m)"]
        load_dt["Load dt<br/>(offs_m or scalar)"]
        load_ABC["Load A, B, C"]
    end
    
    subgraph compute["Compute Phase"]
        dt_bias_add["dt += dt_bias<br/>(if HAS_DT_BIAS)"]
        dt_softplus_apply["dt = softplus(dt)<br/>(if DT_SOFTPLUS)"]
        calc_dA["dA = exp(A * dt)"]
        calc_dB["dB = B * dt"]
        update_state["state = state * dA<br/>+ dB * x[:, None]"]
    end
    
    subgraph output_phase["Output Phase"]
        proj_C["out = sum(state * C)"]
        add_D["out += x * D<br/>(if HAS_D)"]
        apply_z["out *= z * sigmoid(z)<br/>(if HAS_Z)"]
    end
    
    subgraph store["Store Phase"]
        store_state["Store updated state"]
        store_out["Store output"]
    end
    
    grid --> load
    load --> compute
    compute --> output_phase
    output_phase --> store
```

### Optimization Features

1. **Block Size Tuning**: The kernel automatically selects `BLOCK_SIZE_M` and number of warps based on `dstate` [mamba_ssm/ops/triton/selective_state_update.py:194-218]().
2. **TIE_HDIM Mode**: When `TIE_HDIM` is true (typically if `dim` is 1 or shared), the kernel uses scalar operations for `dt` and `A` instead of matrix operations [mamba_ssm/ops/triton/selective_state_update.py:105-112]().
3. **Conditional Compilation**: Triton heuristics (`@triton.heuristics`) determine at compile time which optional parameters (like `D`, `z`, or `dt_bias`) are present [mamba_ssm/ops/triton/selective_state_update.py:18-22]().
4. **Padding Support**: `state_batch_indices_ptr` allows the kernel to skip state updates for specific batch indices (e.g., padding tokens in a sequence) [mamba_ssm/ops/triton/selective_state_update.py:58-64]().

Sources: [mamba_ssm/ops/triton/selective_state_update.py:18-133](), [mamba_ssm/ops/triton/selective_state_update.py:194-218]()

## Softplus Activation for `dt`

When `dt_softplus=True`, the softplus function is applied to stabilize `dt` values. The implementation is version-dependent for Triton [mamba_ssm/ops/triton/softplus.py:8-15]():

- **Triton >= 3.0**: `tl.math.log(tl.math.exp(dt) + 1)`
- **Triton < 3.0**: `tl.math.log1p(tl.exp(dt))`

The kernel implementation includes a cutoff to avoid numerical issues:
```python
if DT_SOFTPLUS:
    dt = tl.where(dt <= 20.0, softplus(dt), dt)
```
For `dt > 20`, the softplus function approximately equals the identity, so the kernel bypasses the exponential computation to prevent overflow [mamba_ssm/ops/triton/selective_state_update.py:101-102]().

Sources: [mamba_ssm/ops/triton/softplus.py:1-15](), [mamba_ssm/ops/triton/selective_state_update.py:101-110]()

## Reference Implementation: `selective_state_update_ref`

The reference implementation [mamba_ssm/ops/triton/selective_state_update.py:224-285]() provides a readable version using native PyTorch operations:

```python
def selective_state_update_ref(state, x, dt, A, B, C, D=None, z=None, dt_bias=None, dt_softplus=False):
    # Apply dt_bias and softplus
    if dt_bias is not None:
        dt = dt + dt_bias
    dt = F.softplus(dt) if dt_softplus else dt
    
    # Discretize
    dA = torch.exp(rearrange(dt, "b h d -> b h d 1") * A)
    # ... handle group broadcasting for B and C ...
    dB = rearrange(dt, "b h d -> b h d 1") * rearrange(B, "b h n -> b h 1 n")
    
    # Update state (in-place)
    state.copy_(state * dA + dB * rearrange(x, "b h d -> b h d 1"))
    
    # Compute output
    out = torch.einsum("bhdn,bhn->bhd", state.to(C.dtype), C)
    if D is not None:
        out += (x * D).to(out.dtype)
    out = (out if z is None else out * F.silu(z)).to(x.dtype)
    return out
```

| Aspect | Triton Kernel | Reference Implementation |
|--------|---------------|--------------------------|
| Backend | Triton/CUDA | PyTorch operations |
| Performance | Optimized for inference | Baseline/Testing |
| Memory | In-place, low overhead | High overhead (intermediate tensors) |
| Flexibility | Specialized | General purpose |

Sources: [mamba_ssm/ops/triton/selective_state_update.py:224-285]()

---

# Page: Chunk-based State Computation

# Chunk-based State Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/ops/triton/ssd_bmm.py](mamba_ssm/ops/triton/ssd_bmm.py)
- [mamba_ssm/ops/triton/ssd_chunk_scan.py](mamba_ssm/ops/triton/ssd_chunk_scan.py)
- [mamba_ssm/ops/triton/ssd_chunk_state.py](mamba_ssm/ops/triton/ssd_chunk_state.py)
- [mamba_ssm/ops/triton/ssd_state_passing.py](mamba_ssm/ops/triton/ssd_state_passing.py)

</details>



## Purpose and Scope

This page describes the chunk-based strategy for computing SSM states in Mamba models. Chunking divides long sequences into fixed-size segments, enabling efficient parallel computation and memory management while maintaining the recurrent state propagation required by state space models.

This page covers the core state computation within individual chunks, the matrix multiplications involved in chunked scanning, and the passing of states between these chunks.

## Overview of Chunk-based Strategy

The chunk-based approach divides a sequence of length `seqlen` into `nchunks` chunks of size `chunk_size`. Each chunk independently computes its final state, which is then propagated to subsequent chunks. This enables parallelization while preserving the sequential dependencies inherent to recurrent models.

### Data Flow for Chunked Computation

The following diagram illustrates how the system transitions from a continuous sequence to chunked states using Triton kernels.

**Sequence to Chunk State Mapping**
```mermaid
graph TB
    subgraph "Sequence Division"
        SEQ["Input Sequence<br/>(batch, seqlen, nheads, headdim)"]
        C1["Chunk 0<br/>[:chunk_size]"]
        C2["Chunk 1<br/>[chunk_size:2*chunk_size]"]
        CDOTS["..."]
    end
    
    subgraph "Triton Kernels (ssd_chunk_state.py)"
        CUMSUM1["_chunk_cumsum_fwd_kernel<br/>Compute dA cumulative sum"]
        STATE1["_chunk_state_fwd_kernel<br/>Compute chunk state"]
    end
    
    subgraph "State Buffers"
        S0["states<br/>(batch, nchunks, nheads, hdim, dstate)"]
    end
    
    SEQ --> C1
    SEQ --> C2
    SEQ --> CDOTS
    
    C1 --> CUMSUM1
    C2 --> CUMSUM1
    
    CUMSUM1 --> STATE1
    
    STATE1 --> S0
```
Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:40-86](), [mamba_ssm/ops/triton/ssd_chunk_state.py:176-254]()

**Key Components:**
- **Chunk Size**: Configurable parameter (typically 256) that balances parallelism and memory usage.
- **dA Cumulative Sum**: Per-chunk computation of cumulative decay factors.
- **State Accumulation**: Weighted sum of inputs to produce chunk state.

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:674-697](), [mamba_ssm/ops/triton/ssd_chunk_state.py:737-767]()

## Cumulative Sum Operation

The function `_chunk_cumsum_fwd` computes the cumulative sum of `dA` within each chunk, where `dA = dt * A`. This represents the discretized decay of the continuous-time SSM.

### Forward Pass

```mermaid
graph LR
    subgraph "Inputs"
        DT["dt<br/>(batch, seqlen, nheads)"]
        A["A<br/>(nheads,)"]
        BIAS["dt_bias (optional)<br/>(nheads,)"]
    end
    
    subgraph "_chunk_cumsum_fwd_kernel"
        LOAD["Load dt, A, dt_bias"]
        SOFTPLUS["Apply softplus<br/>if DT_SOFTPLUS=True"]
        CLAMP["tl.minimum(tl.maximum(dt, dt_min), dt_max)"]
        MULT["Compute dA = dt * A"]
        CUMSUM["tl.cumsum(dA, axis=1)"]
    end
    
    subgraph "Outputs"
        DA_CS["dA_cumsum_ptr<br/>(batch, nchunks, nheads, chunk_size)"]
        DT_OUT["dt_out_ptr<br/>(batch, nchunks, nheads, chunk_size)"]
    end
    
    DT --> LOAD
    A --> LOAD
    BIAS --> LOAD
    
    LOAD --> SOFTPLUS
    SOFTPLUS --> CLAMP
    CLAMP --> MULT
    MULT --> CUMSUM
    
    CUMSUM --> DA_CS
    CLAMP --> DT_OUT
```

**Key Features:**
- **Autotuning**: The kernel uses `@triton.autotune` to select optimal `BLOCK_SIZE_H` based on chunk size and number of heads [mamba_ssm/ops/triton/ssd_chunk_state.py:27-38]().
- **Softplus Activation**: Optional transformation `dt = softplus(dt)` for numerical stability [mamba_ssm/ops/triton/ssd_chunk_state.py:76-77]().
- **Clamping**: Enforces `dt_min` and `dt_max` to prevent numerical overflow [mamba_ssm/ops/triton/ssd_chunk_state.py:80]().

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:21-81](), [mamba_ssm/ops/triton/ssd_chunk_state.py:674-697]()

### Backward Pass

The backward pass `_chunk_cumsum_bwd_kernel` computes gradients with respect to `dt`, `A`, and optionally `dt_bias`:

| Gradient | Computation | Notes |
|----------|-------------|-------|
| `ddt` | `ddA * A + ddt_out` | Accumulates gradient through multiplication and cumsum [mamba_ssm/ops/triton/ssd_chunk_state.py:144]() |
| `dA` | `sum(ddA * dt)` | Reduces across chunk dimension [mamba_ssm/ops/triton/ssd_chunk_state.py:168]() |
| `ddt_bias` | `tl.sum(ddt, axis=1)` | Optional, only if `HAS_DT_BIAS` is true [mamba_ssm/ops/triton/ssd_chunk_state.py:164]() |

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:102-174](), [mamba_ssm/ops/triton/ssd_chunk_state.py:700-734]()

## State Computation per Chunk

The function `_chunk_state_fwd` computes the final state for each chunk by accumulating weighted inputs over the chunk's time steps.

### Mathematical Formulation

For each chunk, the state is computed as:
`state[chunk] = sum_t (exp(dA_cumsum[last] - dA_cumsum[t]) * dt[t] * B[t] * x[t])`

### Kernel Implementation

| Aspect | Description |
|--------|-------------|
| Kernel | `_chunk_state_fwd_kernel` at [mamba_ssm/ops/triton/ssd_chunk_state.py:176-254]() |
| Autotuning | Multiple configurations tested, varying `BLOCK_SIZE_M`, `BLOCK_SIZE_N`, `BLOCK_SIZE_K` [mamba_ssm/ops/triton/ssd_chunk_state.py:176-189]() |
| Block Dimensions | M: headdim, N: dstate, K: chunk timesteps |
| Numerical Stability | Uses `tl.exp(dA_cs_m_last - dA_cs_m)` where `dA_cs_m_last` is the final cumsum in the chunk [mamba_ssm/ops/triton/ssd_chunk_state.py:236-237]() |

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:176-254](), [mamba_ssm/ops/triton/ssd_chunk_state.py:737-767]()

## State Passing Between Chunks

After individual chunk states are computed, they must be combined to form the global state sequence. This is handled by `ssd_state_passing.py`.

**State Passing Logic**
```mermaid
graph LR
    subgraph "ssd_state_passing.py"
        INIT["Initial State<br/>(batch, nheads, dim)"]
        CHUNK_S["Chunk States<br/>(batch, nchunks, nheads, dim)"]
        PASS["_state_passing_fwd_kernel"]
        OUT["Passed States<br/>(batch, nchunks, nheads, dim)"]
    end
    
    INIT --> PASS
    CHUNK_S --> PASS
    PASS --> OUT
```

In `_state_passing_fwd_kernel`, the state at the end of chunk $c$ is calculated as:
`states = scale * states + new_states`
where `scale = tl.exp(dA_cs)` and `new_states` is the state contribution from the current chunk [mamba_ssm/ops/triton/ssd_state_passing.py:80]().

Sources: [mamba_ssm/ops/triton/ssd_state_passing.py:30-88]()

## Chunked Matrix Multiplication (BMM)

The `ssd_bmm.py` module provides optimized Triton kernels for the batch matrix multiplications required during the chunked scan, specifically for computing the interaction between inputs and states.

- **`_bmm_chunk_fwd_kernel`**: Computes `out = a @ b`. It supports causal masking [mamba_ssm/ops/triton/ssd_bmm.py:59-61]() and sequence indexing [mamba_ssm/ops/triton/ssd_bmm.py:84-88]().
- **`_bmm_chunk_bwd_kernel`**: Computes gradients for the chunked BMM, supporting optional residuals [mamba_ssm/ops/triton/ssd_bmm.py:122]().

Sources: [mamba_ssm/ops/triton/ssd_bmm.py:37-94](), [mamba_ssm/ops/triton/ssd_bmm.py:111-167]()

## Chunked Scan Operation

The `_chunk_scan_fwd_kernel` in `ssd_chunk_scan.py` integrates the cumulative sums and chunk states to produce the final output.

**Chunk Scan Kernel Logic**
```mermaid
graph TB
    subgraph "Inputs"
        PREV_S["prev_states_ptr"]
        X["x_ptr"]
        DA_CS["dA_cumsum_ptr"]
        C["C_ptr"]
    end

    subgraph "Core Scan Loop"
        SCALE["scale_m = tl.exp(dA_cs_m)"]
        DOT_PREV["acc = tl.dot(C, prev_states) * scale_m"]
        LOOP_K["Loop k over chunk_size"]
        DOT_X["acc += tl.dot(cb, x)"]
    end

    subgraph "Output"
        OUT["out_ptr"]
    end

    PREV_S --> DOT_PREV
    C --> DOT_PREV
    DA_CS --> SCALE
    X --> DOT_X
    DOT_PREV --> DOT_X
    DOT_X --> OUT
```

The kernel computes the output by combining the contribution of the previous chunk's state (scaled by the cumulative decay) with the local convolution-like scan within the current chunk [mamba_ssm/ops/triton/ssd_chunk_scan.py:100-136]().

Sources: [mamba_ssm/ops/triton/ssd_chunk_scan.py:49-160]()

## Variable-Length Sequences

The function `chunk_state_varlen` handles sequences with varying lengths in a batch by using `cu_seqlens` (cumulative sequence lengths).

- **`_chunk_state_varlen_kernel`**: Iterates through the packed sequence and computes the state for each sequence based on its start and end indices derived from `cu_seqlens` [mamba_ssm/ops/triton/ssd_chunk_state.py:581-672]().
- **Sequence Masking**: The kernel ensures that states do not bleed across sequence boundaries by checking the `pid_c` (chunk ID) against the sequence limits [mamba_ssm/ops/triton/ssd_chunk_state.py:621-625]().

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:581-672](), [mamba_ssm/ops/triton/ssd_chunk_state.py:893-919]()

## Public API and Integration

### ChunkStateFn Autograd Function

The `ChunkStateFn` class provides a PyTorch-compatible interface with automatic differentiation:

```python
# Forward pass example
states = chunk_state(B, x, dt, dA_cumsum, states_in_fp32=True)
```

**Inputs:**
- `B`: (batch, seqlen, ngroups, dstate)
- `x`: (batch, seqlen, nheads, headdim)
- `dt`: (batch, nheads, nchunks, chunk_size)
- `dA_cumsum`: (batch, nheads, nchunks, chunk_size)

Sources: [mamba_ssm/ops/triton/ssd_chunk_state.py:922-966]()

### Reference Implementation

The function `chunk_state_ref` provides a reference implementation using standard PyTorch operations. It is used primarily for testing the correctness of the Triton kernels [mamba_ssm/ops/triton/ssd_chunk_state.py:969-997]().

---

# Page: Combined SSD Operations

# Combined SSD Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/ops/triton/ssd_combined.py](mamba_ssm/ops/triton/ssd_combined.py)

</details>



## Purpose and Scope

This document describes the integrated combined operations that fuse multiple SSM (State Space Model) computational primitives into single, optimized functions. These operations combine convolution, state computation, scan, and gating steps to minimize memory traffic and maximize throughput.

For information about the individual low-level primitives (cumulative sum, state computation, state passing, chunk scan), see [Chunk-based State Computation](#3.3). For the high-level API that uses these combined operations, see [Selective Scan Interface](#3.1).

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:1-122]()

## Overview of Combined Operations

The module provides two main combined operations:

| Operation | Purpose | Key Features |
|-----------|---------|--------------|
| `mamba_chunk_scan_combined` | Full SSM forward/backward with chunking | Combines cumsum, state computation, state passing, and chunk scan |
| `mamba_split_conv1d_scan_combined` | SSM with 1D convolution and optional normalization | Adds causal conv1d, SwiGLU gating, RMSNorm, and output projection |

Both operations are implemented as `torch.autograd.Function` classes with optimized forward and backward passes.

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:544-594](), [mamba_ssm/ops/triton/ssd_combined.py:767-947]()

## Architecture: Operation Fusion

```mermaid
graph TB
    subgraph "mamba_chunk_scan_combined"
        Input1["Input: x, dt, A, B, C"]
        CumSum1["_chunk_cumsum_fwd<br/>Compute dA_cumsum, dt_out"]
        ChunkState1["_chunk_state_fwd<br/>Compute chunk states"]
        StatePass1["_state_passing_fwd<br/>Pass states between chunks"]
        ChunkScan1["_chunk_scan_fwd<br/>Compute output with CB matrix"]
        Output1["Output: out, final_states"]
        
        Input1 --> CumSum1
        CumSum1 --> ChunkState1
        ChunkState1 --> StatePass1
        StatePass1 --> ChunkScan1
        ChunkScan1 --> Output1
    end
    
    subgraph "mamba_split_conv1d_scan_combined"
        Input2["Input: zxbcdt"]
        Split["torch.split<br/>Split into z, x, BC, dt"]
        Conv1D["causal_conv1d_fwd<br/>Apply 1D convolution"]
        SSM["mamba_chunk_scan_combined<br/>Core SSM operation"]
        Gate["Optional: SwiGLU gating<br/>_swiglu_fwd"]
        Norm["Optional: RMSNorm<br/>_layer_norm_fwd"]
        Proj["Optional: Linear projection<br/>F.linear(outproj_weight)"]
        Output2["Output: out"]
        
        Input2 --> Split
        Split --> Conv1D
        Conv1D --> SSM
        SSM --> Gate
        Gate --> Norm
        Norm --> Proj
        Proj --> Output2
    end
```

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:294-344](), [mamba_ssm/ops/triton/ssd_combined.py:767-845]()

## mamba_chunk_scan_combined

The `mamba_chunk_scan_combined` function performs the complete SSM computation with chunking in a single fused operation.

### Function Signature

```python
mamba_chunk_scan_combined(
    x, dt, A, B, C, chunk_size, 
    D=None, z=None, dt_bias=None, 
    initial_states=None, seq_idx=None, cu_seqlens=None,
    dt_softplus=False, dt_limit=(0.0, float("inf")),
    return_final_states=False, return_varlen_states=False
)
```

### Input Tensors

| Parameter | Shape | Description |
|-----------|-------|-------------|
| `x` | `(batch, seqlen, nheads, headdim)` | Input sequence |
| `dt` | `(batch, seqlen, nheads)` | Time step deltas |
| `A` | `(nheads,)` | State transition parameter |
| `B` | `(batch, seqlen, ngroups, dstate)` | Input projection matrix |
| `C` | `(batch, seqlen, ngroups, dstate)` | Output projection matrix |
| `chunk_size` | `int` | Size of chunks for processing |
| `D` | `(nheads, headdim)` or `(nheads,)` | Optional skip connection weight |
| `z` | `(batch, seqlen, nheads, headdim)` | Optional gating input |
| `dt_bias` | `(nheads,)` | Optional bias for dt |
| `initial_states` | `(batch, nheads, headdim, dstate)` | Optional initial states |
| `seq_idx` | `(batch, seqlen)` | Optional sequence indices for variable-length sequences |

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:575-594]()

### Forward Pass Implementation

The forward pass (`_mamba_chunk_scan_combined_fwd`) executes the following pipeline:

```mermaid
graph LR
    A["1. Chunk Cumsum<br/>_chunk_cumsum_fwd"] --> B["2. Chunk State<br/>_chunk_state_fwd"]
    B --> C["3. State Passing<br/>_state_passing_fwd"]
    C --> D["4. BMM Chunk<br/>_bmm_chunk_fwd"]
    D --> E["5. Chunk Scan<br/>_chunk_scan_fwd"]
```

**Step Details:**

1. **Chunk Cumsum**: Computes cumulative sum of `dA = dt * A` and applies softplus/clamping. [mamba_ssm/ops/triton/ssd_combined.py:325]()
2. **Chunk State**: Computes intermediate states for each chunk using `states = sum(B * x * dt * exp(dA))`. [mamba_ssm/ops/triton/ssd_combined.py:326]()
3. **State Passing**: Propagates states between chunks using exponential decay. [mamba_ssm/ops/triton/ssd_combined.py:330-333]()
4. **BMM Chunk**: Computes `CB = C @ B.transpose()` for each chunk. [mamba_ssm/ops/triton/ssd_combined.py:336]()
5. **Chunk Scan**: Performs final scan with CB matrix to produce output. [mamba_ssm/ops/triton/ssd_combined.py:337]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:294-344]()

### Backward Pass Implementation

The backward pass (`_mamba_chunk_scan_combined_bwd`) reverses the computation:

```mermaid
graph RL
    E["1. Backward dz<br/>_chunk_scan_bwd_dz"] --> D["2. Backward dstates<br/>_chunk_scan_bwd_dstates"]
    D --> C["3. State Passing Bwd<br/>_state_passing_bwd"]
    C --> B["4. Backward dx<br/>_chunk_scan_chunk_state_bwd_dx"]
    B --> A["5. Backward dB, dC<br/>_chunk_state_bwd_db<br/>_chunk_scan_bwd_dC"]
    A --> F["6. Cumsum Backward<br/>_chunk_cumsum_bwd"]
```

**Key Gradient Computations:**

- **dz**: If gating is used, computes gradient through the gate. [mamba_ssm/ops/triton/ssd_combined.py:399]()
- **dstates**: Backpropagates through the chunk scan. [mamba_ssm/ops/triton/ssd_combined.py:404]()
- **State passing gradients**: Computes `ddA_chunk_cumsum` and `dinitial_states`. [mamba_ssm/ops/triton/ssd_combined.py:409-419]()
- **dx, ddt**: Combined computation using `_chunk_scan_chunk_state_bwd_dx_kernel`. [mamba_ssm/ops/triton/ssd_combined.py:427]()
- **dB, dC**: Computed via custom kernels with ddA accumulation. [mamba_ssm/ops/triton/ssd_combined.py:429-437]()
- **dA, ddt_bias**: Final cumsum backward pass. [mamba_ssm/ops/triton/ssd_combined.py:457]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:347-464]()

### Variable-Length Sequence Support

When `cu_seqlens` is provided, the operation supports variable-length sequences packed into a single batch:

- `cu_seqlens`: Cumulative sequence lengths tensor `(num_sequences + 1)`.
- Returns `varlen_states`: Per-sequence final states extracted via `chunk_state_varlen`. [mamba_ssm/ops/triton/ssd_combined.py:338-344]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:338-344]()

## mamba_split_conv1d_scan_combined

The `mamba_split_conv1d_scan_combined` function extends the basic SSM with causal 1D convolution, gating, normalization, and projection layers.

### Input Structure

The input `zxbcdt` is a concatenated tensor that gets split:

```mermaid
graph LR
    Input["zxbcdt<br/>(batch, seqlen, total_dim)"] --> Split["torch.split"]
    Split --> ZX0["zx0: Non-SSM features<br/>(2 * d_nonssm)"]
    Split --> Z["z: Gating signal<br/>(dim)"]
    Split --> XBC["xBC: SSM input + B,C<br/>(dim + 2*ngroups*dstate)"]
    Split --> DT["dt: Time deltas<br/>(nheads)"]
```

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:789]()

### Forward Pass Pipeline

```mermaid
graph TB
    A["Input: zxbcdt"] --> B["Split into zx0, z, xBC, dt"]
    B --> C["causal_conv1d_fwd<br/>Apply 1D convolution to xBC"]
    C --> D["Split xBC_conv into x, B, C"]
    D --> E["_mamba_chunk_scan_combined_fwd<br/>Core SSM computation"]
    
    E --> F{"Has RMSNorm?"}
    F -->|No| G["Optional: SwiGLU on zx0<br/>_swiglu_fwd"]
    F -->|Yes| H["_layer_norm_fwd<br/>Normalize and gate"]
    
    G --> I["Concatenate outputs"]
    H --> I
    
    I --> J{"Has outproj?"}
    J -->|Yes| K["F.linear<br/>Output projection"]
    J -->|No| L["Return output"]
    K --> L
```

**Implementation Details:**

1. **Convolution**: Applies causal 1D convolution with optional activation. [mamba_ssm/ops/triton/ssd_combined.py:791-795]()
2. **SSM Core**: Processes through `_mamba_chunk_scan_combined_fwd`. [mamba_ssm/ops/triton/ssd_combined.py:802]()
3. **Gating/Normalization**:
   - If `rmsnorm_weight` is None: Simple SwiGLU gating. [mamba_ssm/ops/triton/ssd_combined.py:817-819]()
   - If `rmsnorm_weight` is provided: RMSNorm with gating via `_layer_norm_fwd`. [mamba_ssm/ops/triton/ssd_combined.py:805-814]()
4. **Output Projection**: Optional linear layer with autocast support. [mamba_ssm/ops/triton/ssd_combined.py:827-832]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:770-845]()

### Backward Pass Pipeline

The backward pass reconstructs intermediate values and backpropagates:

```mermaid
graph BT
    A["dout from output"] --> B{"Has outproj?"}
    B -->|Yes| C["dout = F.linear backward<br/>Compute doutproj_weight, doutproj_bias"]
    B -->|No| D["Continue with dout"]
    C --> D
    
    D --> E["Split dout into dout0, dout"]
    E --> F{"Has RMSNorm?"}
    
    F -->|No| G["_swiglu_bwd on zx0<br/>Compute dzx0"]
    F -->|Yes| H["_layer_norm_bwd<br/>Compute dx, drmsnorm_weight, dz"]
    
    G --> I["_mamba_chunk_scan_combined_bwd<br/>Core SSM gradients"]
    H --> I
    
    I --> J["causal_conv1d_bwd<br/>Compute dxBC, dweight, dbias"]
    J --> K["Assemble dzxbcdt"]
```

**Key Features:**

- **Recomputation**: Recomputes convolution output to avoid storing it. [mamba_ssm/ops/triton/ssd_combined.py:864-870]()
- **Selective recomputation**: If `outproj_weight` is provided, recomputes outputs for accurate gradients. [mamba_ssm/ops/triton/ssd_combined.py:859-905]()
- **Gradient accumulation**: Computes `doutproj_weight` via einsum. [mamba_ssm/ops/triton/ssd_combined.py:910-912]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:849-925]()

## Optimization Strategies

### Memory Efficiency

The combined operations employ several memory optimization techniques:

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| **Gradient checkpointing** | Recompute forward values in backward | Reduces memory footprint |
| **In-place operations** | `tl.atomic_add` for gradient accumulation | Minimizes allocations |
| **Selective caching** | Store only essential tensors in `ctx.save_for_backward` | Lower memory usage |
| **FP32 accumulation** | Internal accumulation in float32, cast for storage | Numerical stability without memory overhead |

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:554](), [mamba_ssm/ops/triton/ssd_combined.py:836](), [mamba_ssm/ops/triton/ssd_combined.py:859]()

### Kernel Fusion Benefits

```mermaid
graph TB
    subgraph "Unfused (Naive)"
        N1["Load x from HBM"] --> N2["Compute cumsum"]
        N2 --> N3["Store to HBM"]
        N3 --> N4["Load from HBM"]
        N4 --> N5["Compute state"]
        N5 --> N6["Store to HBM"]
        N6 --> N7["Load from HBM"]
        N7 --> N8["Compute scan"]
    end
    
    subgraph "Fused (Combined)"
        F1["Load x from HBM"] --> F2["Compute cumsum<br/>in registers"]
        F2 --> F3["Compute state<br/>in registers"]
        F3 --> F4["Compute scan<br/>in registers"]
        F4 --> F5["Store final output"]
    end
```

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:294-344]()

### Numerical Stability Techniques

The implementation includes several stability improvements:

1. **Clamped exponentials**: Uses `tl.exp(tl.minimum(x, 0.0))` to prevent overflow. [mamba_ssm/ops/triton/ssd_combined.py:134](), [mamba_ssm/ops/triton/ssd_combined.py:186](), [mamba_ssm/ops/triton/ssd_combined.py:233]()
2. **dt limiting**: Clamps dt values to configurable range. [mamba_ssm/ops/triton/ssd_combined.py:74]()
3. **Softplus saturation**: Bypasses softplus for large values (`dt > 20.0`). [mamba_ssm/ops/triton/ssd_combined.py:71]()
4. **FP32 internal computation**: States computed in FP32 for accuracy. [mamba_ssm/ops/triton/ssd_combined.py:326]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:71-74](), [mamba_ssm/ops/triton/ssd_combined.py:134](), [mamba_ssm/ops/triton/ssd_combined.py:186](), [mamba_ssm/ops/triton/ssd_combined.py:233](), [mamba_ssm/ops/triton/ssd_combined.py:326]()

## Reference Implementations

The module provides reference implementations for testing:

| Function | Purpose | Location |
|----------|---------|----------|
| `ssd_chunk_scan_combined_ref` | Pure PyTorch reference | [mamba_ssm/ops/triton/ssd_combined.py:634-672]() |
| `mamba_conv1d_scan_ref` | Reference with conv1d | [mamba_ssm/ops/triton/ssd_combined.py:726-764]() |
| `mamba_split_conv1d_scan_ref` | Full reference with normalization | [mamba_ssm/ops/triton/ssd_combined.py:950-997]() |
| `ssd_selective_scan` | Alternative implementation using `selective_scan_fn` | [mamba_ssm/ops/triton/ssd_combined.py:675-723]() |

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:634-723](), [mamba_ssm/ops/triton/ssd_combined.py:726-764](), [mamba_ssm/ops/triton/ssd_combined.py:950-997]()

## Autograd Function Integration

Both combined operations are wrapped in `torch.autograd.Function` classes:

```mermaid
graph TB
    User["User code calls<br/>mamba_chunk_scan_combined"] --> Apply["MambaChunkScanCombinedFn.apply"]
    Apply --> Fwd["forward method<br/>Calls _mamba_chunk_scan_combined_fwd"]
    Fwd --> Save["ctx.save_for_backward<br/>Stores tensors for backward"]
    Save --> Return["Return output tensors"]
    
    Backward["Autograd backward"] --> BwdMethod["backward method<br/>Retrieves saved tensors"]
    BwdMethod --> BwdFn["Calls _mamba_chunk_scan_combined_bwd"]
    BwdFn --> ReturnGrad["Return gradients"]
```

**Key Implementation Details:**

- **Forward**: Validates inputs, calls forward kernel, saves tensors for backward. [mamba_ssm/ops/triton/ssd_combined.py:547-564]()
- **Backward**: Retrieves saved tensors, calls backward kernel, returns gradients. [mamba_ssm/ops/triton/ssd_combined.py:567-572]()
- **Custom backward hooks**: `init_to_zero` pre-hooks initialize gradient buffers to zero. [mamba_ssm/ops/triton/ssd_combined.py:55-56](), [mamba_ssm/ops/triton/ssd_combined.py:80-88]()

**Sources:** [mamba_ssm/ops/triton/ssd_combined.py:544-573](), [mamba_ssm/ops/triton/ssd_combined.py:767-926]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/selective_scan/selective_scan.cpp](csrc/selective_scan/selective_scan.cpp)
- [csrc/selective_scan/selective_scan.h](csrc/selective_scan/selective_scan.h)
- [csrc/selective_scan/selective_scan_bwd_bf16_complex.cu](csrc/selective_scan/selective_scan_bwd_bf16_complex.cu)
- [mamba_ssm/ops/triton/__init__.py](mamba_ssm/ops/triton/__init__.py)

</details>



This page provides an overview of the GPU acceleration strategies used in the Mamba codebase. Mamba achieves high performance through a multi-backend approach: specialized CUDA C++ extensions for core sequential operations, Triton kernels for flexible auto-tunable blocks, and modern DSLs like TileLang and CuTe for Mamba3's high-throughput requirements.

## GPU Acceleration Architecture

Mamba's GPU acceleration strategy employs complementary approaches: CUDA extensions for maximum performance on critical scan operations, and Triton/TileLang kernels for maintainable implementations of complex fused blocks.

**GPU Acceleration Stack**

```mermaid
flowchart TD
    subgraph "Python API Layer"
        selective_scan_fn["selective_scan_fn()"]
        mamba_inner_fn["mamba_inner_fn()"]
        mamba_split_conv1d_scan_combined["mamba_split_conv1d_scan_combined()"]
    end
    
    subgraph "PyTorch Autograd & Dispatch"
        SelectiveScanFn["SelectiveScanFn"]
        MambaInnerFn["MambaInnerFn"]
        Mamba3Backend["Mamba3 Backend Dispatch"]
    end
    
    subgraph "Kernel Backends"
        CUDA_Ext["CUDA C++ Extension<br/>(selective_scan_cuda)"]
        Triton_Kernels["Triton Kernels<br/>(SSD/Mamba3 SISO)"]
        TileLang_Kernels["TileLang Kernels<br/>(Mamba3 MIMO)"]
        CuTe_Kernels["CuTe Kernels<br/>(Mamba3 Step)"]
    end
    
    selective_scan_fn --> SelectiveScanFn
    mamba_inner_fn --> MambaInnerFn
    SelectiveScanFn --> CUDA_Ext
    MambaInnerFn --> CUDA_Ext
    MambaInnerFn --> Triton_Kernels
    Mamba3Backend --> Triton_Kernels
    Mamba3Backend --> TileLang_Kernels
    Mamba3Backend --> CuTe_Kernels
```

The architecture consists of three layers:
1.  **Python API Layer**: User-facing functions that provide high-level interfaces for model blocks.
2.  **PyTorch Autograd Integration**: Custom autograd functions that manage forward/backward logic and workspace allocation.
3.  **Kernel Backends**: Hardware-optimized kernels spanning multiple technologies to balance development speed and execution performance.

Sources: [csrc/selective_scan/selective_scan.cpp:7-10](), [csrc/selective_scan/selective_scan.h:26-69]()

## CUDA Extensions

CUDA extensions provide maximum performance for the most critical operations, specifically the original selective scan. The primary extension, `selective_scan_cuda`, handles the core recurrence logic that is difficult to parallelize efficiently in higher-level DSLs.

**selective_scan_cuda Implementation**

The extension uses a C++ dispatch layer to route calls to specialized CUDA kernels based on data type (FP32, FP16, BF16) and whether the SSM parameters are real or complex.

```mermaid
flowchart LR
    subgraph "selective_scan.cpp Dispatch"
        itype_check{"Input Type?"}
        wtype_check{"Weight Type?"}
    end
    
    subgraph "Specialized Kernels"
        fwd_bf16["selective_scan_fwd_cuda<br/>(at::BFloat16)"]
        bwd_bf16_complex["selective_scan_bwd_cuda<br/>(BFloat16, complex_t)"]
    end
    
    itype_check -- "BFloat16" --> fwd_bf16
    wtype_check -- "Complex" --> bwd_bf16_complex
```

The extension manages complex state via `SSMParamsBase` and `SSMParamsBwd` structs, which encapsulate device pointers and strides for $u, \Delta, A, B, C, D$, and $z$ tensors.

- For details on the C++ dispatch and multi-precision support, see [CUDA Extension Compilation](#4.3).

Sources: [csrc/selective_scan/selective_scan.cpp:14-51](), [csrc/selective_scan/selective_scan.cpp:59-141](), [csrc/selective_scan/selective_scan_bwd_bf16_complex.cu:9](), [csrc/selective_scan/selective_scan.h:71-101]()

## Triton Kernels

Triton kernels provide flexible, maintainable GPU implementations for operations that benefit from dynamic optimization (autotuning). Mamba uses Triton for normalization layers, activation functions, and the "State Space Dual" (SSD) chunked-scan logic.

**Triton Infrastructure**
- **Activation Functions**: Optimized SwiGLU and Softplus kernels.
- **Normalization**: Fused LayerNorm and RMSNorm that handle gated residual connections.
- **Mamba3 SISO**: Single-Input Single-Output kernels for Mamba3's specialized architecture.

For details on Triton kernel design patterns and autotuning, see [Triton Kernel Architecture](#4.1). For activation details, see [Activation Functions and Utilities](#4.2).

## Mamba3 Specialized Backends

Mamba3 introduces a more complex architecture requiring three distinct backend technologies to optimize different execution modes:

1.  **Triton (SISO/MIMO)**: Used for general training and forward passes where flexibility in head-based parameterization is required.
2.  **TileLang (MIMO)**: High-performance kernels specifically for Multi-Input Multi-Output training modes.
3.  **CuTe (Step)**: Low-latency kernels based on NVIDIA's CuTe library, specifically optimized for the `step()` function used during autoregressive inference.

**Mamba3 Kernel Selection**

```mermaid
flowchart TD
    Mode{"Mamba3 Mode?"}
    Mode -- "SISO Training" --> Triton["Triton SISO Kernels"]
    Mode -- "MIMO Training" --> TileLang["TileLang MIMO Kernels"]
    Mode -- "Inference Step" --> CuTe["CuTe mamba3_step_fn"]
```

- For details on SISO vs MIMO modes and the specific Mamba3 backends, see [Mamba3 Kernel Backends](#4.4).

Sources: [mamba_ssm/ops/triton/__init__.py:1]()

## Implementation Trade-offs

The codebase balances several engineering trade-offs across its GPU backends:

| Feature | CUDA C++ | Triton | TileLang / CuTe |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Core Selective Scan | SSD, Norms, Activations | Mamba3 MIMO & Inference |
| **Development** | High Complexity | Medium (Python-like) | High (Template-heavy) |
| **Performance** | Peak (Sequential) | High (Parallel/Tiled) | Peak (Tiled/Inference) |
| **Flexibility** | Low | High (Autotuning) | Medium |

These backends are orchestrated to ensure that Mamba remains efficient across the entire lifecycle, from large-scale training to high-throughput deployment.

---

# Page: Triton Kernel Architecture

# Triton Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/ops/triton/layer_norm.py](mamba_ssm/ops/triton/layer_norm.py)
- [mamba_ssm/ops/triton/layernorm_gated.py](mamba_ssm/ops/triton/layernorm_gated.py)
- [mamba_ssm/utils/determinism.py](mamba_ssm/utils/determinism.py)

</details>



## Purpose and Scope

This document describes the Triton kernel implementation architecture in the Mamba SSM repository. Triton kernels provide GPU-accelerated implementations of core SSM operations, offering easier development compared to raw CUDA while maintaining high performance through automatic optimization and hardware-specific tuning.

This page covers kernel design patterns, autotuning strategies, memory access patterns, and kernel composition. It specifically details the normalization layers and the determinism utilities that ensure reproducible results across different GPU architectures.

**Sources:** [mamba_ssm/ops/triton/layer_norm.py:1-15](), [mamba_ssm/utils/determinism.py:1-20]()

## Kernel Organization

The Triton infrastructure is organized into functional modules handling state updates, normalization, and sequence-level scans.

```mermaid
graph TB
    subgraph "Normalization & Gating"
        LN["layer_norm.py<br/>_layer_norm_fwd_1pass_kernel<br/>_layer_norm_bwd_kernel"]
        LNG["layernorm_gated.py<br/>_layer_norm_fwd_1pass_kernel<br/>_layer_norm_bwd_kernel"]
    end
    
    subgraph "SSM Core Operations"
        STATE_UPDATE["selective_state_update.py<br/>_selective_scan_update_kernel"]
        COMBINED["ssd_combined.py<br/>MambaChunkScanCombinedFn"]
    end
    
    subgraph "Execution Utilities"
        DET["determinism.py<br/>autotune_configs<br/>alloc_tile_workspace"]
        SOFTPLUS["softplus.py<br/>softplus kernels"]
    end
    
    LN --> DET
    LNG --> DET
    COMBINED --> DET
    STATE_UPDATE --> SOFTPLUS
    
    style LN fill:#f9f9f9
    style LNG fill:#f9f9f9
    style DET fill:#f9f9f9
```

**Module responsibilities:**

| Module | Primary Entities | Purpose |
|--------|------------------|---------|
| `layer_norm.py` | `_layer_norm_fwd_1pass_kernel` | Fused dropout + residual + LayerNorm/RMSNorm with parallel branch support [mamba_ssm/ops/triton/layer_norm.py:181-210]() |
| `layernorm_gated.py` | `_layer_norm_fwd_1pass_kernel` | Norm with SiLU gating (multiplicative branch) used in GatedMLP/Mamba blocks [mamba_ssm/ops/triton/layernorm_gated.py:45-64]() |
| `determinism.py` | `autotune_configs` | Logic to select "cheapest" configs for deterministic execution [mamba_ssm/utils/determinism.py:59-77]() |
| `softplus.py` | `softplus` | Optimized softplus activation used in SSM discretization [mamba_ssm/ops/triton/softplus.py:5-15]() |

**Sources:** [mamba_ssm/ops/triton/layer_norm.py:2-10](), [mamba_ssm/ops/triton/layernorm_gated.py:18-39](), [mamba_ssm/utils/determinism.py:21-33]()

## Autotuning and Determinism

Mamba employs a sophisticated autotuning system that balances performance with numerical determinism.

### Deterministic Configuration Selection
When `MAMBA_DETERMINISTIC=1` is set, the system overrides standard Triton autotuning. Instead of benchmarking every configuration, it selects the configuration with the lowest shared memory cost (calculated as the product of block sizes and stages).

```mermaid
graph LR
    subgraph "determinism.py Logic"
        ENV["Check MAMBA_DETERMINISTIC"]
        FILTER["_filter_configs_by_block_sizes"]
        EST["_estimate_config_cost"]
    end
    
    subgraph "Triton Config"
        C1["Config A<br/>128x128"]
        C2["Config B<br/>64x64"]
    end
    
    ENV -- "True" --> FILTER
    FILTER -- "No Env Match" --> EST
    EST -- "Select Min Cost" --> C2
```

**Sources:** [mamba_ssm/utils/determinism.py:21-27](), [mamba_ssm/utils/determinism.py:35-42](), [mamba_ssm/utils/determinism.py:59-77]()

### Architecture-Aware Pruning
The `config_prune` function in `layer_norm.py` dynamically adjusts available Triton configurations based on the GPU architecture (CUDA vs. ROCm). It calculates the maximum allowed warps based on the device's warp size (32 for Radeon/CUDA, 64 for Instinct) to prevent invalid kernel launches.

**Sources:** [mamba_ssm/ops/triton/layer_norm.py:130-158]()

## Normalization Architectures

The repository contains two distinct normalization implementations optimized for different parts of the Mamba architecture.

### 1. Fused LayerNorm (`layer_norm.py`)
This implementation supports complex fusion patterns common in Transformer-style blocks:
- **Dropout Fusion**: Applies dropout to the input before normalization [mamba_ssm/ops/triton/layer_norm.py:51-60]().
- **Residual Fusion**: Adds a residual connection and optionally stores the result (`RESIDUAL_OUT`) [mamba_ssm/ops/triton/layer_norm.py:63-64]().
- **Parallel Branches**: Supports a second set of weights/biases (`W1`, `B1`) to compute two separate norms from the same input in one pass [mamba_ssm/ops/triton/layer_norm.py:68-74]().

### 2. Gated RMSNorm (`layernorm_gated.py`)
Used specifically for gated architectures, this kernel integrates a SiLU-gated branch (`Z`).
- **NORM_BEFORE_GATE**: If true, applies `out * silu(z)` [mamba_ssm/ops/triton/layernorm_gated.py:37-38]().
- **NORM_AFTER_GATE**: If false, applies `x * silu(z)` before calculating normalization statistics [mamba_ssm/ops/triton/layernorm_gated.py:26-27]().
- **Grouped Norm**: Supports `group_size` to normalize sub-segments of the feature dimension rather than the whole row [mamba_ssm/ops/triton/layernorm_gated.py:31-36]().

**Sources:** [mamba_ssm/ops/triton/layer_norm.py:181-207](), [mamba_ssm/ops/triton/layernorm_gated.py:45-64]()

## Memory Access and Tiling

### Stride-Based Addressing
Triton kernels use explicit stride parameters to navigate multi-dimensional tensors. This is critical for supporting both contiguous and non-contiguous (e.g., sliced) tensors without explicit copies.

```mermaid
graph TB
    subgraph "Pointer Logic in _layer_norm_fwd_1pass_kernel"
        PID["row = tl.program_id(0)"]
        BASE["X += row * stride_x_row"]
        COLS["cols = tl.arange(0, BLOCK_N)"]
        PTRS["X_ptrs = X + cols"]
        LOAD["tl.load(X_ptrs, mask=cols < N)"]
    end
```

**Sources:** [mamba_ssm/ops/triton/layernorm_gated.py:66-80]()

### Register Accumulation for Backward Pass
For the backward pass in normalization kernels, gradients for weights (`DW`) and biases (`DB`) are kept in registers and accumulated across rows. While this is highly performant for standard hidden dimensions (up to 8k), the implementation notes that register spilling occurs beyond this limit.

**Sources:** [mamba_ssm/ops/triton/layer_norm.py:5-7](), [mamba_ssm/ops/triton/layernorm_gated.py:3-5]()

## Kernel Composition and Data Flow

High-level Python functions orchestrate these kernels, handling workspace allocation and autograd integration.

### Example: Gated RMSNorm Flow
The `_layer_norm_fwd` function in `layernorm_gated.py` demonstrates the setup required for a Triton launch:
1. **Dimension Validation**: Checks strides and shapes [mamba_ssm/ops/triton/layernorm_gated.py:109-122]().
2. **Workspace Allocation**: Allocates `mean` and `rstd` tensors for the backward pass [mamba_ssm/ops/triton/layernorm_gated.py:129-130]().
3. **Block Size Heuristics**: Calculates `BLOCK_N` based on a 64KB shared memory limit per feature [mamba_ssm/ops/triton/layernorm_gated.py:132-135]().
4. **Grid Dispatch**: Launches the kernel over a 2D grid of `(M, ngroups)` [mamba_ssm/ops/triton/layernorm_gated.py:138-146]().

**Sources:** [mamba_ssm/ops/triton/layernorm_gated.py:108-147]()

## Implementation Patterns

### Pattern: Heuristics for Optional Tensors
Triton `@triton.heuristics` are used to compile specialized versions of kernels based on whether optional tensors (like bias or residual) are present, avoiding branching overhead inside the JIT-compiled code.

```python
@triton.heuristics({"HAS_BIAS": lambda args: args["B"] is not None})
@triton.heuristics({"HAS_Z": lambda args: args["Z"] is not None})
```

**Sources:** [mamba_ssm/ops/triton/layernorm_gated.py:42-43]()

### Pattern: Deterministic Reductions
For kernels requiring global reductions (like certain SSD operations), `determinism.py` provides `alloc_tile_workspace`. This allocates a buffer where each thread block writes its partial result to a unique tile, followed by a final `sum(dim=-1)` in `finalize_tile_workspace`. This avoids the non-deterministic nature of `atomic_add` on floating-point values.

**Sources:** [mamba_ssm/utils/determinism.py:80-97]()

---

# Page: Activation Functions and Utilities

# Activation Functions and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)
- [mamba_ssm/ops/triton/k_activations.py](mamba_ssm/ops/triton/k_activations.py)
- [mamba_ssm/ops/triton/selective_state_update.py](mamba_ssm/ops/triton/selective_state_update.py)
- [mamba_ssm/ops/triton/softplus.py](mamba_ssm/ops/triton/softplus.py)

</details>



This document describes the GPU-optimized activation functions and utility operations implemented in Triton kernels for the Mamba SSM architecture. These specialized functions are used throughout the selective scan operations to transform intermediate values efficiently on GPU.

**Scope:** This page covers the implementation details of `softplus` and `swiglu` activation functions and their integration into SSM operations. For the broader SSM computational primitives, see [Selective State Space Operations](). For the general Triton kernel architecture patterns, see [Triton Kernel Architecture]().

## Overview

The Mamba architecture uses two primary activation functions in its core operations:

| Activation | Mathematical Form | Primary Usage | Location |
|------------|------------------|---------------|----------|
| **Softplus** | `log(1 + exp(x))` | Delta time transformation | SSM state updates |
| **SwiGLU** | `x * sigmoid(x) * y` | Gated projections | Optional gating in state output |

These functions are implemented as Triton kernels with careful attention to numerical stability, memory efficiency, and gradient computation.

```mermaid
graph TB
    subgraph "SSM Operation Pipeline"
        INPUT["Input Sequence<br/>(batch, seq_len, dim)"]
        DT["Delta Time (dt)<br/>Time discretization"]
        SOFTPLUS["softplus(dt)<br/>Smooth positivity"]
        STATE_UPDATE["State Update<br/>dA = exp(A * dt)<br/>state = state * dA + dB * x"]
        OUTPUT["Output<br/>y = sum(state * C)"]
        Z_GATE["Optional Z-gating<br/>y = y * swiglu(z)"]
    end
    
    INPUT --> DT
    DT --> SOFTPLUS
    SOFTPLUS --> STATE_UPDATE
    STATE_UPDATE --> OUTPUT
    OUTPUT --> Z_GATE
    
    style SOFTPLUS stroke-dasharray: 5 5
    style Z_GATE stroke-dasharray: 5 5
```

**Diagram: Activation Functions in SSM Pipeline** - Shows where softplus and SwiGLU are applied within the selective scan computation flow.

Sources: [mamba_ssm/ops/triton/selective_state_update.py:101-102](), [mamba_ssm/ops/triton/selective_state_update.py:130-131]()

## Softplus Activation

The softplus function provides a smooth, differentiable approximation of the ReLU function, used to ensure positive delta time values in SSM operations.

### Implementation

The `softplus` function has version-specific implementations to accommodate Triton compiler differences, determined by the `TRITON3` boolean [mamba_ssm/ops/triton/softplus.py:5]():

```mermaid
graph LR
    TRITON_VER{"TRITON3 Check"}
    V3["Triton >= 3.0.0<br/>tl.math.log(tl.math.exp(dt) + 1)"]
    V2["Triton < 3.0.0<br/>tl.math.log1p(tl.exp(dt))"]
    
    TRITON_VER -->|"True"| V3
    TRITON_VER -->|"False"| V2
    
    V3 --> RESULT["Numerically stable<br/>softplus output"]
    V2 --> RESULT
```

**Diagram: Softplus Version Selection** - The implementation automatically selects the appropriate mathematical form based on Triton compiler version.

The function is defined in [mamba_ssm/ops/triton/softplus.py:8-15]():

- **Triton 3.x**: Uses `tl.math.log(tl.math.exp(dt) + 1)` with explicit math operations [mamba_ssm/ops/triton/softplus.py:11]().
- **Triton 2.x**: Uses `tl.math.log1p(tl.exp(dt))` which is numerically more stable for the log(1+x) pattern [mamba_ssm/ops/triton/softplus.py:15]().

Sources: [mamba_ssm/ops/triton/softplus.py:1-15]()

### Numerical Stability in SSM Operations

When applied to delta time parameters in `_selective_scan_update_kernel`, softplus is used with a conditional threshold to prevent overflow [mamba_ssm/ops/triton/selective_state_update.py:102]():

| Condition | Action | Rationale |
|-----------|--------|-----------|
| `dt <= 20.0` | Apply `softplus(dt)` | Normal range, safe computation |
| `dt > 20.0` | Use `dt` directly | exp(20) is already large enough; avoid overflow |

This threshold is implemented in [mamba_ssm/ops/triton/selective_state_update.py:102]() and [mamba_ssm/ops/triton/selective_state_update.py:110]():

```python
dt = tl.where(dt <= 20.0, softplus(dt), dt)
```

The threshold of 20.0 is chosen because `exp(20) ≈ 4.85e8`, which provides sufficient dynamic range while avoiding floating-point overflow.

Sources: [mamba_ssm/ops/triton/selective_state_update.py:101-102](), [mamba_ssm/ops/triton/selective_state_update.py:109-110](), [mamba_ssm/ops/triton/softplus.py:8-15]()

## SwiGLU Activation

SwiGLU (Swish-Gated Linear Unit) is a gating mechanism that combines the Swish activation (`x * sigmoid(x)`) with element-wise multiplication of two linear projections. The mathematical form is:

```
SwiGLU(x, y) = x * sigmoid(x) * y
```

where `x` and `y` are typically obtained by splitting an input tensor along the last dimension using `xy.chunk(2, dim=-1)` [mamba_ssm/ops/triton/k_activations.py:51]().

### Architecture

```mermaid
graph TB
    subgraph "Forward Pass: _swiglu_fwd"
        XY_IN["Input xy<br/>(batch, ..., 2*N)"]
        CHUNK["xy.chunk(2, dim=-1)"]
        X["x: (batch, ..., N)"]
        Y["y: (batch, ..., N)"]
        SIGMOID["tl.sigmoid(x)"]
        MULT["x * sigmoid(x) * y"]
        OUT_FWD["Output<br/>(batch, ..., N)"]
    end
    
    subgraph "Backward Pass: _swiglu_bwd"
        DOUT["Gradient dout<br/>(batch, ..., N)"]
        RECOMPUTE{"RECOMPUTE_OUTPUT"}
        GRAD_X["dx = x_sigmoid * (1 + x * (1 - x_sigmoid)) * y * dout"]
        GRAD_Y["dy = x * x_sigmoid * dout"]
        DXY["dxy: (batch, ..., 2*N)"]
    end
    
    XY_IN --> CHUNK
    CHUNK --> X
    CHUNK --> Y
    X --> SIGMOID
    SIGMOID --> MULT
    Y --> MULT
    MULT --> OUT_FWD
    
    DOUT --> GRAD_X
    DOUT --> GRAD_Y
    X --> GRAD_X
    Y --> GRAD_X
    X --> GRAD_Y
    GRAD_X --> DXY
    GRAD_Y --> DXY
    
    RECOMPUTE -->|"True"| MULT
```

**Diagram: SwiGLU Forward and Backward Computation** - Shows the computation graph for the gated activation function including gradient computation paths.

Sources: [mamba_ssm/ops/triton/k_activations.py:46-62](), [mamba_ssm/ops/triton/k_activations.py:78-116](), [mamba_ssm/ops/triton/k_activations.py:119-155]()

### Forward Kernel

The forward pass is implemented in `_swiglu_fwd_kernel` [mamba_ssm/ops/triton/k_activations.py:23-43]():

**Key features:**
- **Autotuning**: Tests block sizes `BLOCK_N` from 32 to 1024 [mamba_ssm/ops/triton/k_activations.py:11-19]().
- **Memory Layout**: Checks `xy.stride(-1) == 1` and makes contiguous if necessary [mamba_ssm/ops/triton/k_activations.py:47-48]().
- **Computation**: `out = x * tl.sigmoid(x) * y` in float32 precision [mamba_ssm/ops/triton/k_activations.py:42]().
- **Grid**: Maps rows to `program_id(0)` and column blocks to `program_id(1)` [mamba_ssm/ops/triton/k_activations.py:34-35]().

Sources: [mamba_ssm/ops/triton/k_activations.py:11-43](), [mamba_ssm/ops/triton/k_activations.py:46-62]()

### Backward Kernel

The backward pass computes gradients for both `x` and `y` components in `_swiglu_bwd_kernel` [mamba_ssm/ops/triton/k_activations.py:78-117]():

**Gradient formulas [mamba_ssm/ops/triton/k_activations.py:109-111]():**

| Variable | Gradient Formula | Derivative Reasoning |
|----------|-----------------|---------------------|
| `dx` | `x_sigmoid * (1 + x * (1 - x_sigmoid)) * y * dout` | Product rule + chain rule through sigmoid |
| `dy` | `x * x_sigmoid * dout` | Direct multiplication gradient |

**Optimization features:**
- **Recompute Output**: Uses `@triton.heuristics` to optionally recompute forward output during backward pass if `OUT` is provided [mamba_ssm/ops/triton/k_activations.py:76]().
- **Precision**: Inputs are cast to `tl.float32` for intermediate accumulation [mamba_ssm/ops/triton/k_activations.py:106-108]().

Sources: [mamba_ssm/ops/triton/k_activations.py:78-117](), [mamba_ssm/ops/triton/k_activations.py:119-155]()

### PyTorch Integration

The `SwiGLU` class [mamba_ssm/ops/triton/k_activations.py:158-171]() provides PyTorch autograd integration:

```mermaid
graph TB
    USER["User Code: swiglu(xy)"]
    AUTOGRAD["SwiGLU.apply"]
    FWD["SwiGLU.forward<br/>ctx.save_for_backward(xy)"]
    FWD_WRAP["_swiglu_fwd(xy)"]
    FWD_KERNEL["_swiglu_fwd_kernel"]
    BWD["SwiGLU.backward<br/>xy, = ctx.saved_tensors"]
    BWD_WRAP["_swiglu_bwd(xy, dout)"]
    BWD_KERNEL["_swiglu_bwd_kernel"]
    
    USER --> AUTOGRAD
    AUTOGRAD --> FWD
    FWD --> FWD_WRAP
    FWD_WRAP --> FWD_KERNEL
    AUTOGRAD -.backward.-> BWD
    BWD --> BWD_WRAP
    BWD_WRAP --> BWD_KERNEL
```

**Diagram: SwiGLU Autograd Integration** - Shows how the Triton kernels integrate with PyTorch's automatic differentiation system.

Sources: [mamba_ssm/ops/triton/k_activations.py:158-171]()

## Usage in SSM Operations

### Softplus in State Updates

The `selective_state_update` function applies softplus conditionally based on the `dt_softplus` parameter [mamba_ssm/ops/triton/selective_state_update.py:135]():

```mermaid
graph TB
    DT_INPUT["dt input"]
    DT_BIAS_CHECK{"HAS_DT_BIAS"}
    ADD_BIAS["dt += dt_bias"]
    SOFTPLUS_FLAG{"DT_SOFTPLUS"}
    APPLY_SOFTPLUS["dt = where(dt <= 20.0,<br/>softplus(dt), dt)"]
    DT_SCALED["Scaled dt"]
    
    DT_INPUT --> DT_BIAS_CHECK
    DT_BIAS_CHECK -->|"True"| ADD_BIAS
    DT_BIAS_CHECK -->|"False"| SOFTPLUS_FLAG
    ADD_BIAS --> SOFTPLUS_FLAG
    SOFTPLUS_FLAG -->|"True"| APPLY_SOFTPLUS
    SOFTPLUS_FLAG -->|"False"| DT_SCALED
    APPLY_SOFTPLUS --> DT_SCALED
```

**Diagram: Delta Time Processing Pipeline** - Shows the conditional application of softplus to the delta time parameter before state update computation.

**Control Flow:**
1. Load delta time: [mamba_ssm/ops/triton/selective_state_update.py:98]() or [mamba_ssm/ops/triton/selective_state_update.py:106]().
2. Apply bias: [mamba_ssm/ops/triton/selective_state_update.py:100]() or [mamba_ssm/ops/triton/selective_state_update.py:108]().
3. Apply softplus if `DT_SOFTPLUS` is True: [mamba_ssm/ops/triton/selective_state_update.py:102]() or [mamba_ssm/ops/triton/selective_state_update.py:110]().
4. Compute discretized transition: `dA = tl.exp(A * dt)` [mamba_ssm/ops/triton/selective_state_update.py:104]() or [mamba_ssm/ops/triton/selective_state_update.py:112]().

Sources: [mamba_ssm/ops/triton/selective_state_update.py:97-113]()

### Optional Z-Gating with Swish Activation

The `_selective_scan_update_kernel` supports optional output gating using the `z` parameter [mamba_ssm/ops/triton/selective_state_update.py:130-131]():

```python
if HAS_Z:
    out *= z * tl.sigmoid(z)
```

This applies the Swish activation (`z * sigmoid(z)`) as a gate to the final SSM output. The `HAS_Z` flag is set via heuristics if `z_ptr` is not None [mamba_ssm/ops/triton/selective_state_update.py:20]().

Sources: [mamba_ssm/ops/triton/selective_state_update.py:18-21](), [mamba_ssm/ops/triton/selective_state_update.py:130-131]()

## Kernel Configuration and Autotuning

### SwiGLU Autotuning Strategy

Both forward and backward SwiGLU kernels use the same autotuning configuration from `autotune_configs` [mamba_ssm/ops/triton/k_activations.py:11-21]():

| Parameter | Tested Values | Selection Criterion |
|-----------|--------------|---------------------|
| `BLOCK_N` | 32, 64, 128, 256, 512, 1024 | Autotuned based on `ncols` |

The autotuner selects the configuration that minimizes kernel execution time for the given number of columns.

Sources: [mamba_ssm/ops/triton/k_activations.py:11-21](), [mamba_ssm/ops/triton/k_activations.py:65-75]()

### Selective State Update Configuration

The `selective_state_update` function uses hand-tuned block sizes based on the `dstate` dimension to optimize register pressure and occupancy [mamba_ssm/ops/triton/selective_state_update.py:192-198]():

| `dstate` Range | `BLOCK_SIZE_M` | `num_warps` |
|----------------|----------------|-------------|
| ≤ 16 | 32 | 4 |
| ≤ 32 | 16 | 4 |
| ≤ 64 | 8 | 4 |
| ≤ 128 | 4 | 4 |
| > 128 | 4 | 8 |

Sources: [mamba_ssm/ops/triton/selective_state_update.py:192-198]()

## Performance Considerations

### Memory Access Patterns

Activation functions are typically memory-bound. Triton optimizations include:
- **Contiguity**: `_swiglu_fwd` and `_swiglu_bwd` enforce `stride(-1) == 1` for coalesced access [mamba_ssm/ops/triton/k_activations.py:47](), [mamba_ssm/ops/triton/k_activations.py:120]().
- **Vectorization**: Triton automatically vectorizes loads/stores based on `BLOCK_N` [mamba_ssm/ops/triton/k_activations.py:40-43]().

### Computational Intensity

| Operation | Arithmetic Ops per Element | Memory Ops |
|-----------|---------------------------|------------|
| Softplus | exp + log + add | In-place (fused) |
| SwiGLU Forward | sigmoid + 2 mults | 2 reads, 1 write |
| SwiGLU Backward | sigmoid + 5 mults/adds | 3 reads, 2 writes |

The backward pass for SwiGLU has higher computational intensity than the forward pass due to the derivative of the Swish function.

Sources: [mamba_ssm/ops/triton/k_activations.py:42](), [mamba_ssm/ops/triton/k_activations.py:109-111](), [mamba_ssm/ops/triton/softplus.py:11-15]()

---

# Page: CUDA Extension Compilation

# CUDA Extension Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/selective_scan/reverse_scan.cuh](csrc/selective_scan/reverse_scan.cuh)
- [csrc/selective_scan/selective_scan.cpp](csrc/selective_scan/selective_scan.cpp)
- [csrc/selective_scan/selective_scan.h](csrc/selective_scan/selective_scan.h)
- [csrc/selective_scan/selective_scan_bwd_bf16_complex.cu](csrc/selective_scan/selective_scan_bwd_bf16_complex.cu)
- [csrc/selective_scan/selective_scan_bwd_kernel.cuh](csrc/selective_scan/selective_scan_bwd_kernel.cuh)
- [csrc/selective_scan/selective_scan_common.h](csrc/selective_scan/selective_scan_common.h)
- [csrc/selective_scan/selective_scan_fwd_kernel.cuh](csrc/selective_scan/selective_scan_fwd_kernel.cuh)
- [csrc/selective_scan/static_switch.h](csrc/selective_scan/static_switch.h)
- [csrc/selective_scan/uninitialized_copy.cuh](csrc/selective_scan/uninitialized_copy.cuh)

</details>



This page describes the C++/CUDA extension architecture of the Mamba repository, focusing on the compilation of `selective_scan_cuda`, multi-precision support, and the internal dispatch layer that bridges PyTorch to high-performance CUDA kernels.

## Overview of the C++ Extension Architecture

Mamba utilizes a custom C++/CUDA extension to implement the core selective scan operation. This extension is required because the sequential nature of the SSM recurrence, while mathematically linear, requires hardware-aware optimizations (like kernel fusion and shared memory caching) to remain performant on GPUs.

```mermaid
flowchart TD
    subgraph "Python Entry Point"
        A["selective_scan_fn (Python)"]
    end

    subgraph "C++ Dispatch Layer (selective_scan.cpp)"
        B["selective_scan_fwd_cuda"]
        C["selective_scan_bwd_cuda"]
        D["set_ssm_params_fwd"]
        E["set_ssm_params_bwd"]
    end

    subgraph "CUDA Kernel Templates"
        F["selective_scan_fwd_kernel.cuh"]
        G["selective_scan_bwd_kernel.cuh"]
        H["reverse_scan.cuh"]
    end

    subgraph "Instantiations (Translation Units)"
        I["selective_scan_fwd_f32.cu"]
        J["selective_scan_fwd_bf16.cu"]
        K["selective_scan_bwd_f32.cu"]
        L["selective_scan_bwd_bf16_complex.cu"]
    end

    A --> B
    A --> C
    B --> D
    C --> E
    D --> I & J
    E --> K & L
    I & J --> F
    K & L --> G
    G --> H
```

Sources: [csrc/selective_scan/selective_scan.cpp:53-57](), [csrc/selective_scan/selective_scan_fwd_kernel.cuh:1-5](), [csrc/selective_scan/selective_scan_bwd_kernel.cuh:1-5]()

## Multi-Precision Dispatch and Type Mapping

The extension supports various input types (`float32`, `float16`, `bfloat16`) and weight types (including `complex64`). This is managed through a set of dispatch macros in the C++ layer that map PyTorch `at::ScalarType` to C++ types.

### Type Dispatch Macros
The `DISPATCH_ITYPE_FLOAT_AND_HALF_AND_BF16` and `DISPATCH_WTYPE_FLOAT_AND_COMPLEX` macros handle the combinatorial explosion of supported types by generating the appropriate template instantiations at call sites.

| Macro | Supported Types | Target Variable |
| :--- | :--- | :--- |
| `DISPATCH_ITYPE_...` | `Half`, `BFloat16`, `Float` | `input_t` |
| `DISPATCH_WTYPE_...` | `Half`, `BFloat16`, `Float` | `weight_t` |
| `DISPATCH_WTYPE_FLOAT_AND_COMPLEX` | `Float`, `ComplexFloat` | `weight_t` |

Sources: [csrc/selective_scan/selective_scan.cpp:14-51]()

### Data Structure Mapping
The C++ layer defines `SSMParamsBase` and `SSMParamsBwd` structs to package all pointers, strides, and metadata into a single object that can be passed to the CUDA kernels.

*   **`SSMParamsBase`**: Contains pointers for $A, B, C, D, u, \Delta$, and the state $x$. It also stores sequence metadata like `batch`, `dim`, `seqlen`, and `dstate`. [csrc/selective_scan/selective_scan.h:26-69]()
*   **`SSMParamsBwd`**: Inherits from `SSMParamsBase` and adds gradient pointers (e.g., `dA_ptr`, `du_ptr`) and their respective strides. [csrc/selective_scan/selective_scan.h:71-101]()

## CUDA Kernel Traits and Compilation

The kernels are heavily templatized using a "Traits" system. This allows the compiler to generate specialized code for different hardware constraints and operation modes (e.g., variable vs. fixed $B/C$ matrices).

### Trait Parameters
The `Selective_Scan_fwd_kernel_traits` and `Selective_Scan_bwd_kernel_traits` structs define constants used for shared memory allocation and CUB algorithm selection.

| Trait Constant | Description |
| :--- | :--- |
| `kNThreads` | Number of threads per CUDA block. |
| `kNItems` | Number of sequence elements processed per thread. |
| `kIsComplex` | Boolean indicating if weights are complex-valued. |
| `kDirectIO` | Optimization for small sequences to bypass shared memory transpose. |
| `kSmemSize` | Calculated total shared memory required for I/O and Scan. |

Sources: [csrc/selective_scan/selective_scan_fwd_kernel.cuh:24-70](), [csrc/selective_scan/selective_scan_bwd_kernel.cuh:31-79]()

### Shared Memory Layout
The kernels use `reinterpret_cast` on a single `extern __shared__ char smem_[]` buffer to overlay different temporary storage structures (Load, Store, Scan, Reduce) to minimize memory footprint.

```mermaid
graph LR
    subgraph "Smem Allocation (Forward)"
        direction LR
        S1["smem_load (BlockLoad)"]
        S2["smem_load_weight (BlockLoadWeight)"]
        S3["smem_scan (BlockScan)"]
        S4["smem_running_prefix (scan_t)"]
    end
    S1 --- S2
    S2 --- S3
    S3 --- S4
```

Sources: [csrc/selective_scan/selective_scan_fwd_kernel.cuh:88-100](), [csrc/selective_scan/selective_scan_bwd_kernel.cuh:96-111]()

## The Selective Scan Dispatch Layer

The file `selective_scan.cpp` acts as the bridge. It implements `set_ssm_params_fwd` and `set_ssm_params_bwd` to extract strides and data pointers from PyTorch tensors.

### Parameter Setup
The `set_ssm_params_fwd` function is responsible for:
1.  Initializing the `SSMParamsBase` struct. [csrc/selective_scan/selective_scan.cpp:85]()
2.  Setting pointers via `tensor.data_ptr()`. [csrc/selective_scan/selective_scan.cpp:101-111]()
3.  Calculating strides for variable $B$ and $C$ tensors, which may have different dimensions depending on if they are shared across heads or unique per channel. [csrc/selective_scan/selective_scan.cpp:115-128]()

### Sequence Length Switching
The dispatch layer chooses the optimal kernel configuration based on the `seqlen`. For example, it switches between different `kNThreads` (32, 64, 128) and `kNItems` (4, 8, 16) to maximize occupancy.

Sources: [csrc/selective_scan/selective_scan_fwd_kernel.cuh:353-374](), [csrc/selective_scan/selective_scan_bwd_kernel.cuh:538-559]()

## Multi-GPU and ROCm Support

The codebase includes abstraction layers to support both NVIDIA (CUDA) and AMD (ROCm) hardware.

*   **CUB vs. hipCUB**: The code uses preprocessor directives to swap between `cub` and `hipcub` namespaces. [csrc/selective_scan/selective_scan_fwd_kernel.cuh:11-18]()
*   **Warp Abstraction**: `reverse_scan.cuh` provides a `WarpReverseScan` struct that abstracts the physical warp size (32 for NVIDIA, 64 for most AMD CDNA architectures). [csrc/selective_scan/reverse_scan.cuh:88-138]()
*   **Atomic Operations**: Uses `ATen/cuda/Atomic.cuh` for cross-platform atomic additions, especially for complex types in the backward pass. [csrc/selective_scan/selective_scan_bwd_kernel.cuh:10]()

Sources: [csrc/selective_scan/selective_scan_common.h:7-11](), [csrc/selective_scan/uninitialized_copy.cuh:30-40]()

---

# Page: Mamba3 Kernel Backends

# Mamba3 Kernel Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py](mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py)
- [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo.py](mamba_ssm/ops/tilelang/mamba3/mamba3_mimo.py)
- [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_bwd.py](mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_bwd.py)
- [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py](mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py)
- [mamba_ssm/ops/triton/angle_cumsum.py](mamba_ssm/ops/triton/angle_cumsum.py)
- [mamba_ssm/ops/triton/mamba3/angle_dt.py](mamba_ssm/ops/triton/mamba3/angle_dt.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_mimo_rotary_step.py](mamba_ssm/ops/triton/mamba3/mamba3_mimo_rotary_step.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_mimo_utils.py](mamba_ssm/ops/triton/mamba3/mamba3_mimo_utils.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_siso_bwd.py](mamba_ssm/ops/triton/mamba3/mamba3_siso_bwd.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_siso_combined.py](mamba_ssm/ops/triton/mamba3/mamba3_siso_combined.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py](mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py)
- [mamba_ssm/ops/triton/mamba3/mamba3_siso_step.py](mamba_ssm/ops/triton/mamba3/mamba3_siso_step.py)
- [mamba_ssm/ops/triton/mamba3/utils.py](mamba_ssm/ops/triton/mamba3/utils.py)

</details>



The Mamba3 architecture utilizes three specialized kernel backends to optimize performance across different operational modes: Triton for standard sequence processing and rotary updates, TileLang for high-performance MIMO training, and CuTe for low-latency autoregressive inference. These backends support the core Mamba3 innovations, including the transition between SISO (Single-Input Single-Output) and MIMO (Multi-Input Multi-Output) modes and the angle-based cumulative sum for rotary embeddings.

## 1. Triton SISO/MIMO Kernels

The Triton backend provides the primary implementation for Mamba3 operations, covering forward passes, backward passes, and specialized utility kernels.

### Angle Cumulative Sum (`angle_dt`)
Mamba3 introduces a unique rotary position embedding mechanism where angles are computed via a cumulative sum of learned angle parameters scaled by the time delta $\Delta t$.
*   **Forward**: The `angle_dt_fwd` function computes `tanh(angle) * dt * PI` and performs a chunked cumulative sum to generate the rotary phases [mamba_ssm/ops/triton/mamba3/angle_dt.py:125-150]().
*   **Normalization**: The kernel applies `mod 2*PI` normalization at each step to ensure numerical stability [mamba_ssm/ops/triton/mamba3/angle_dt.py:108-117]().

### SISO Combined Operations
For standard Single-Input Single-Output blocks, the `mamba3_siso_fwd` and `mamba3_siso_bwd` kernels fuse multiple SSM steps into a single GPU launch.
*   **Forward Fusion**: Fuses Q/K bias addition, rotary embedding application, discretization (trapezoidal), and the SSM scan [mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py:29-136]().
*   **Backward Gradients**: The backward pass is split into specialized kernels:
    *   `compute_dzdo`: Handles gradients for Z-gating and scales output gradients [mamba_ssm/ops/triton/mamba3/mamba3_siso_bwd.py:32-111]().
    *   `compute_dqkv`: Computes gradients for the core SSM projections [mamba_ssm/ops/triton/mamba3/mamba3_siso_combined.py:17-17]().
    *   `bwd_dadt_cumsum_fused_kernel`: A fused kernel for $d\Delta t$ and $dA$ gradients using forward-exclusive and reverse cumsums [mamba_ssm/ops/triton/mamba3/mamba3_mimo_utils.py:37-118]().

### Rotary Step Inference
During inference, the `rotary_qk_inference_kernel` applies rotary embeddings to a single step of Q and K tensors while simultaneously updating the hidden angle state for the next token [mamba_ssm/ops/triton/mamba3/mamba3_mimo_rotary_step.py:16-150]().

**Sources:** [mamba_ssm/ops/triton/mamba3/angle_dt.py](), [mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py](), [mamba_ssm/ops/triton/mamba3/mamba3_siso_bwd.py](), [mamba_ssm/ops/triton/mamba3/mamba3_mimo_utils.py](), [mamba_ssm/ops/triton/mamba3/mamba3_mimo_rotary_step.py]()

---

## 2. TileLang MIMO Training Kernels

TileLang is used to implement the Multi-Input Multi-Output (MIMO) variant of Mamba3, which is particularly computationally intensive due to the higher rank of the state updates.

### MIMO Architecture in Code
The MIMO backend maps the mathematical projections (Psi, Phi, Zeta) to specific code entities within the TileLang kernels.

| Mathematical Symbol | Code Identifier | Description |
| :--- | :--- | :--- |
| $\Psi$ (Psi) | `MIMO_V` | MIMO up-projection for the state input $V$ |
| $\Phi$ (Phi) | `MIMO_O` | MIMO down-projection for the output |
| $\zeta$ (Zeta) | `MIMO_Z` | MIMO projection for the gating branch $Z$ |

### Implementation Detail
*   **Forward Pass**: `mamba_mimo_fwd` uses a chunked approach where each thread block processes a sequence chunk, recomputing local forward intermediates to save memory [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py:38-117]().
*   **Backward Pass**: `mamba_mimo_bwd_fwd` implements a fused backward-forward pass. It recomputes forward states on-the-fly to calculate gradients for the MIMO projection weights `DMIMO_O` and `DMIMO_Z` [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_bwd.py:41-120]().
*   **Autograd Wrapper**: The `_Mamba3Function` class manages the lifecycle of these kernels, ensuring tensors are contiguous and calling `compute_dacs_segsum_triton` to prepare discretization factors before the TileLang kernels execute [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo.py:24-85]().

### Data Flow: MIMO Training
The following diagram illustrates the data flow from the Python API through the TileLang kernel execution.

**Title: Mamba3 MIMO Kernel Data Flow**
```mermaid
graph TD
    subgraph "Python API (mamba3_mimo)"
        A["Q, K, V, Angles"] --> B["_Mamba3Function.forward"]
        C["MIMO_V, MIMO_O, MIMO_Z"] --> B
    end

    subgraph "Triton Pre-processing"
        B --> D["compute_dacs_segsum_triton"]
        D --> E["DA_CS, Segsum"]
    end

    subgraph "TileLang Kernel (mamba_mimo_fwd)"
        E --> F["Chunk Loop"]
        F --> G["Intrachunk QK Dot"]
        G --> H["State Update (Psi * V)"]
        H --> I["Output Projection (Phi * Out)"]
    end

    I --> J["Final Output / States"]
```
**Sources:** [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo.py](), [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py](), [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_bwd.py]()

---

## 3. CuTe-based Inference Backend

The CuTe backend provides the `mamba3_step_fn`, a highly optimized CUDA kernel designed for single-step autoregressive decoding.

### Design Principles
The kernel uses NVIDIA's CuTe library (part of CUTLASS) to manage hierarchical layouts and tiled copies.
*   **Tiled Copy**: Uses `get_gmem_tiled_copy` to create vectorized memory access patterns (128-bit loads) for state and projection matrices [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py:33-45]().
*   **Shared Memory (Smem)**: Layouts like `sState_layout` and `sProj_layout` are defined with specific orders to maximize bank utilization during the SSM update [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py:59-65]().

### Execution Logic
The `Mamba3Step` class encapsulates the kernel logic:
1.  **State Loading**: Loads the current hidden state `mState` and previous `mBstate` [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py:89-90]().
2.  **Computation**: Performs the SSM update $h_t = A h_{t-1} + B x_t$ and computes the output $y_t = C h_t + D x_t$ [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py:101-102]().
3.  **Optional Projections**: Conditionally applies `mXproj`, `mOutproj`, and `mZproj` based on the configuration (`remove_gate`, `remove_outproj`) [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py:99-104]().

### Code Mapping: CuTe Entities
This diagram maps the CuTe kernel parameters to their roles in the Mamba3 state update.

**Title: Mamba3 CuTe Step Function Mapping**
```mermaid
graph LR
    subgraph "Global Memory (GMEM)"
        mState["mState (Hidden State)"]
        mX["mX (Input)"]
        mProj["mXproj / mOutproj"]
    end

    subgraph "CuTe Kernel (Mamba3Step)"
        direction TB
        TC["gmem_tiled_copy_state"]
        SL["sState_layout"]
        CP["CopyAtom (UniversalOp)"]
    end

    subgraph "State Update Logic"
        SU["A * State + B * X"]
        OUT["C * State + D * X"]
    end

    mState --> TC
    mX --> TC
    TC --> SL
    SL --> SU
    mProj --> CP
    CP --> OUT
```
**Sources:** [mamba_ssm/ops/cute/mamba3/mamba3_step_fn.py]()

---

## 4. SISO vs MIMO Modes

Mamba3 kernels dynamically handle two primary operational modes:

| Feature | SISO Mode (Triton) | MIMO Mode (TileLang) |
| :--- | :--- | :--- |
| **Rank** | Rank 1 updates per head | Rank $R$ updates (multi-input) |
| **Projections** | Standard linear projections | Fused $\Psi, \Phi, \zeta$ projections |
| **Complexity** | $O(L \cdot H \cdot D)$ | $O(L \cdot H \cdot D \cdot R)$ |
| **Use Case** | Efficient standard sequence modeling | High-capacity state interaction |

The `mamba3_siso_fwd` kernel handles the SISO case by assuming a single input/output stream per head [mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py:137-153](), whereas the TileLang `mamba_mimo_fwd` kernel iterates over the MIMO rank $R$ during the state accumulation [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py:63-68]().

**Sources:** [mamba_ssm/ops/triton/mamba3/mamba3_siso_fwd.py](), [mamba_ssm/ops/tilelang/mamba3/mamba3_mimo_fwd.py]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmark_generation_mamba_simple.py](benchmarks/benchmark_generation_mamba_simple.py)
- [mamba_ssm/utils/generation.py](mamba_ssm/utils/generation.py)

</details>



This document explains the text generation system in the Mamba framework. It covers the core generation components, process flow, sampling strategies, and performance optimizations used for efficient autoregressive inference.

For information about the core model architecture, see [Core Model Architecture](#2), and for selective state space models, see [Selective State Space Operations](#3).

## Core Generation Components

The text generation system consists of several key components that manage state and execution flow:

```mermaid
flowchart TD
    subgraph "State Management"
        A["InferenceParams"] -- "tracks" --> B["seqlen_offset"]
        A -- "stores" --> C["key_value_memory_dict"]
    end

    subgraph "Execution Logic"
        D["decode() Function"] -- "calls" --> E["Model.forward() / step()"]
        D -- "manages" --> F["Generation Loop"]
    end

    subgraph "Post-Processing"
        G["Sampling Strategies"] -- "filters" --> H["Logits"]
        H -- "via" --> I["top_k / top_p / min_p"]
    end

    subgraph "Acceleration"
        J["CUDA Graph Optimizations"] -- "uses" --> K["DecodingCGCache"]
    end

    F --> E
    E --> G
    G --> D
    K --> D
```

The main components include:

1.  **InferenceParams**: A dataclass used to pass and store context during inference, including `max_seqlen`, `max_batch_size`, and the `key_value_memory_dict` which holds the recurrent states for each layer [mamba_ssm/utils/generation.py:17-27]().
2.  **decode()**: The primary entry point for autoregressive decoding, supporting greedy search and various sampling methods [mamba_ssm/utils/generation.py:120-137]().
3.  **Sampling Strategies**: Functions that modify logits in-place to implement filtering techniques like Top-K, Top-P (Nucleus), and Min-P [mamba_ssm/utils/generation.py:37-81]().
4.  **CUDA Graph Optimizations**: Infrastructure for capturing and replaying CUDA graphs to eliminate CPU launch overhead during token-by-token generation [mamba_ssm/utils/generation.py:271-285]().

Sources: [mamba_ssm/utils/generation.py:17-137](), [mamba_ssm/utils/generation.py:271-285]()

## Generation Process Workflow

Mamba models generate text autoregressively. Unlike Transformers which often require re-computing or caching large KV-tensors, Mamba updates a fixed-size recurrent state.

```mermaid
sequenceDiagram
    participant U as "User / Benchmark"
    participant G as "GenerationMixin.generate()"
    participant D as "decode() function"
    participant M as "MambaLMHeadModel"
    participant S as "sample() / Logit Filters"

    U->>G: input_ids, max_length, sampling_params
    G->>D: forward inputs
    
    rect loop [Autoregressive Loop]
        D->>M: model(input_ids, inference_params)
        M-->>D: logits
        D->>S: apply top_k/top_p/temp
        S-->>D: next_token
        D->>D: append next_token to sequence
        D->>D: increment InferenceParams.seqlen_offset
    end

    D-->>G: final sequences
    G-->>U: GenerateDecoderOnlyOutput
```

The `decode` function handles the transition from the "prefill" phase (processing the prompt) to the "token generation" phase. During the generation phase, the model typically uses a specialized `step()` method or a forward pass with `seqlen=1` to update internal states [mamba_ssm/utils/generation.py:170-210]().

Sources: [mamba_ssm/utils/generation.py:120-244](), [benchmarks/benchmark_generation_mamba_simple.py:55-81]()

## Sampling Strategies

Mamba provides several mechanisms to control the randomness and quality of the output:

| Strategy | Function / Parameter | Logic |
| :--- | :--- | :--- |
| **Greedy** | `top_k=1` | Selects `logits.argmax(dim=-1)` [mamba_ssm/utils/generation.py:88-89](). |
| **Top-K** | `modify_logits_for_top_k_filtering` | Sets logits for non-top-k values to `-inf` [mamba_ssm/utils/generation.py:45-48](). |
| **Top-P** | `modify_logits_for_top_p_filtering` | Cumulative probability thresholding (Nucleus sampling) [mamba_ssm/utils/generation.py:53-66](). |
| **Min-P** | `modify_logits_for_min_p_filtering` | Scales threshold based on the maximum logit value [mamba_ssm/utils/generation.py:37-42](). |
| **Penalty** | `modify_logit_for_repetition_penalty` | Scales logits of previously seen tokens [mamba_ssm/utils/generation.py:69-80](). |

These are orchestrated by the `sample()` function, which applies temperature scaling before multinomial sampling [mamba_ssm/utils/generation.py:83-117]().

Sources: [mamba_ssm/utils/generation.py:37-117]()

## Performance Optimizations

To achieve high throughput and low latency, Mamba employs two primary inference optimizations:

### 1. Recurrent State Updates
During inference, Mamba layers avoid full sequence convolutions. Instead, they use specialized kernels like `selective_state_update` to update the SSM state and `causal_conv1d_update` for the convolutional state. This reduces the complexity per token to $O(1)$ with respect to sequence length.

### 2. CUDA Graph Caching
For small batch sizes, the CPU overhead of launching PyTorch kernels can exceed the actual GPU execution time. Mamba uses `DecodingCGCache` to capture the entire decoding step into a CUDA Graph.
*   **Capture**: Occurs during the first few steps of decoding [mamba_ssm/utils/generation.py:330-360]().
*   **Replay**: Subsequent tokens are generated by replaying the graph with updated inputs, bypassing the Python interpreter [mamba_ssm/utils/generation.py:375-385]().

For details, see [CUDA Graph Optimization](#5.2).

Sources: [mamba_ssm/utils/generation.py:271-390](), [benchmarks/benchmark_generation_mamba_simple.py:59-59]()

## API Usage

The high-level API is provided via the `GenerationMixin` (inherited by `MambaLMHeadModel`).

```python
# Example from benchmark_generation_mamba_simple.py
out = model.generate(
    input_ids=input_ids,
    max_length=max_length,
    cg=True,                 # Enable CUDA Graph
    return_dict_in_generate=True,
    output_scores=True,
    temperature=1.0,
    top_k=1                  # Greedy decoding
)
```

The `GenerationMixin` ensures compatibility with Hugging Face's `TextStreamer` for real-time output visualization [mamba_ssm/utils/generation.py:136-154]().

For details on all parameters and return types, see [Generation API](#5.1).

Sources: [mamba_ssm/utils/generation.py:120-154](), [benchmarks/benchmark_generation_mamba_simple.py:55-68]()

---

# Page: Generation API

# Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmark_generation_mamba_simple.py](benchmarks/benchmark_generation_mamba_simple.py)
- [mamba_ssm/modules/mamba2.py](mamba_ssm/modules/mamba2.py)
- [mamba_ssm/utils/generation.py](mamba_ssm/utils/generation.py)
- [tests/ops/triton/test_ssd.py](tests/ops/triton/test_ssd.py)
- [tests/test_generation.py](tests/test_generation.py)

</details>



The Generation API provides the essential infrastructure for autoregressive decoding with Mamba State Space models. It encapsulates state management via `InferenceParams`, implements various sampling strategies, and provides optimizations such as CUDA graph integration to minimize latency.

## Overview

The generation process in Mamba differs from Transformers primarily in how states are handled. While Transformers cache Key-Value (KV) pairs, Mamba models maintain a recurrent state (SSM state) and a convolutional state. The Generation API abstracts these complexities, providing a high-level `decode` function and a `GenerationMixin` for model integration.

### Data Flow and Entity Mapping

The following diagram maps the logical generation flow to specific code entities and files within the `mamba_ssm` repository.

```mermaid
flowchart TD
    subgraph "Input Handling"
        A["input_ids (Tensor)"] --> B["MambaLMHeadModel.generate"]
        B -- "calls" --> C["decode function"]
    end

    subgraph "State Management"
        C -- "initializes" --> D["InferenceParams"]
        D -- "stores" --> E["key_value_memory_dict"]
        E -- "contains" --> F["conv_state & ssm_state"]
    end

    subgraph "Execution Loop"
        C --> G["Generation Loop"]
        G -- "step 1: model forward" --> H["MambaLMHeadModel.forward"]
        H -- "updates" --> D
        G -- "step 2: logits" --> I["sample function"]
        I -- "applies" --> J["Sampling Modifiers"]
    end

    subgraph "Output"
        J --> K["Next Token"]
        K -- "loop or end" --> L["GenerateDecoderOnlyOutput"]
    end

    style B fill:none,stroke-dasharray: 5 5
    style C fill:none,stroke-dasharray: 5 5
    style D fill:none,stroke-dasharray: 5 5
    style I fill:none,stroke-dasharray: 5 5
```
Sources: [mamba_ssm/utils/generation.py:121-172](), [mamba_ssm/models/mixer_seq_simple.py:173-200](), [mamba_ssm/modules/mamba2.py:170-176]()

## Key Components

### InferenceParams Class
The `InferenceParams` class is the primary container for persistent state during inference. Unlike training, where the entire sequence is processed at once, inference updates these states incrementally.

```mermaid
classDiagram
    class InferenceParams {
        +int max_seqlen
        +int max_batch_size
        +int seqlen_offset
        +dict key_value_memory_dict
        +Tensor lengths_per_sample
        +reset(max_seqlen, max_batch_size)
    }
    note for InferenceParams "Defined in mamba_ssm/utils/generation.py"
```

- **`seqlen_offset`**: Tracks the current position in the sequence to index into the state buffers [mamba_ssm/utils/generation.py:24]().
- **`key_value_memory_dict`**: A dictionary where each layer (indexed by `layer_idx`) stores its specific `conv_state` and `ssm_state` [mamba_ssm/utils/generation.py:26]().
- **`lengths_per_sample`**: Used for variable-length generation to track how many tokens each sequence in the batch has produced [mamba_ssm/utils/generation.py:27]().

Sources: [mamba_ssm/utils/generation.py:17-35]()

### Sampling Strategies
The API provides several functions to modify logits before token selection. These are applied in-place to improve performance.

| Function | Logic | File Reference |
| :--- | :--- | :--- |
| `modify_logits_for_top_k_filtering` | Sets logits below the top-k threshold to `-inf`. | [mamba_ssm/utils/generation.py:45-48]() |
| `modify_logits_for_top_p_filtering` | Implements nucleus sampling by zeroing out logits outside the top-p cumulative probability. | [mamba_ssm/utils/generation.py:53-66]() |
| `modify_logits_for_min_p_filtering` | Filters tokens based on a minimum probability relative to the most likely token. | [mamba_ssm/utils/generation.py:37-42]() |
| `modify_logit_for_repetition_penalty` | Scales logits of previously seen tokens to discourage repetition. | [mamba_ssm/utils/generation.py:69-80]() |

The `sample` function [mamba_ssm/utils/generation.py:83-118]() coordinates these modifiers. If `top_k=1`, it defaults to greedy decoding using `argmax`.

Sources: [mamba_ssm/utils/generation.py:37-118]()

## The Decoding Loop

The `decode` function implements the core autoregressive loop. It supports both standard execution and CUDA Graph-accelerated execution.

### Logic Flow
1. **Initialization**: It checks if CUDA graphs (`cg=True`) are requested. If so, it retrieves or updates the `DecodingCGCache` [mamba_ssm/utils/generation.py:158-168]().
2. **Prefill Phase**: The initial `input_ids` (the prompt) are passed through the model. The states in `InferenceParams` are populated during this forward pass [mamba_ssm/utils/generation.py:186-191]().
3. **Token Generation**:
    - The model produces logits for the last token.
    - Sampling is applied to select the next token.
    - The new token is appended to the sequence and fed back into the model [mamba_ssm/utils/generation.py:214-235]().
4. **Streaming**: If a `transformers.TextStreamer` is provided, tokens are "put" into the streamer as they are generated [mamba_ssm/utils/generation.py:153-154]().

Sources: [mamba_ssm/utils/generation.py:121-244]()

## Integration with Hugging Face

Mamba models utilize `GenerationMixin` to provide a familiar interface for users of the Hugging Face `transformers` library.

### GenerationMixin Interface
The mixin provides the `generate` method which acts as a wrapper around the `decode` function [mamba_ssm/utils/generation.py:255-268](). It also defines `allocate_inference_cache`, which models must implement to pre-allocate the tensors needed for `InferenceParams` [mamba_ssm/utils/generation.py:248-253]().

### Model-Level Implementation
In `MambaLMHeadModel`, the `forward` pass is designed to detect the presence of `InferenceParams`. If present, the model switches from sequence-parallel processing to incremental state updates (e.g., using `selective_state_update` kernels) [mamba_ssm/modules/mamba2.py:170-176]().

```mermaid
sequenceDiagram
    participant U as User Code
    participant M as MambaLMHeadModel
    participant D as decode (generation.py)
    participant K as CUDA Kernels

    U->>M: .generate(input_ids)
    M->>D: decode(input_ids, model, ...)
    loop until max_length or EOS
        D->>M: forward(input_ids, inference_params)
        M->>K: selective_state_update / causal_conv1d_update
        K-->>M: updated state + logits
        M-->>D: logits
        D->>D: sample(logits)
    end
    D-->>M: final sequences
    M-->>U: GenerateDecoderOnlyOutput
```
Sources: [mamba_ssm/utils/generation.py:247-268](), [mamba_ssm/modules/mamba2.py:170-176](), [mamba_ssm/models/mixer_seq_simple.py:173-200]()

## Variable Length Generation

The API supports "varlen" generation where different sequences in a batch have different prompt lengths. This is handled by passing `cu_seqlens` and `seq_idx` to the model during the prefill phase [tests/test_generation.py:98-100](). During the incremental phase, the `seqlen_offset` in `InferenceParams` is incremented manually to maintain synchronization across the batch [tests/test_generation.py:104-111]().

Sources: [tests/test_generation.py:46-114](), [mamba_ssm/modules/mamba2.py:154-176]()

## Performance Benchmarking

A dedicated script `benchmarks/benchmark_generation_mamba_simple.py` is provided to measure the throughput (tokens/sec) and latency of the generation API. It compares Mamba's performance against standard Transformers and allows toggling features like CUDA graphs and different sampling parameters [benchmarks/benchmark_generation_mamba_simple.py:55-81]().

Key CLI arguments for benchmarking:
- `--genlen`: Number of tokens to generate [benchmarks/benchmark_generation_mamba_simple.py:21]().
- `--cg`: Boolean to enable CUDA graph optimization [benchmarks/benchmark_generation_mamba_simple.py:59]().
- `--batch`: Batch size for the test [benchmarks/benchmark_generation_mamba_simple.py:27]().

Sources: [benchmarks/benchmark_generation_mamba_simple.py:17-93]()

---

# Page: CUDA Graph Optimization

# CUDA Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmark_generation_mamba_simple.py](benchmarks/benchmark_generation_mamba_simple.py)
- [mamba_ssm/utils/determinism.py](mamba_ssm/utils/determinism.py)
- [mamba_ssm/utils/generation.py](mamba_ssm/utils/generation.py)

</details>



## Purpose and Scope

This document describes the CUDA graph optimization system used to accelerate text generation in Mamba models. CUDA graphs capture and replay sequences of GPU operations with minimal CPU overhead, providing significant speedups during autoregressive decoding where the same computation pattern repeats for each generated token.

This page focuses specifically on the graph caching, capture, and replay mechanisms implemented in the generation utilities. For information about the high-level generation API and sampling strategies, see [Generation API](5.1).

**Sources:** [mamba_ssm/utils/generation.py:1-390]()

---

## Overview

CUDA graph optimization is available through the `cg` parameter in the `decode` function [mamba_ssm/utils/generation.py:133](). When enabled, the system:

1. Captures the model's forward pass as a CUDA graph during warmup [mamba_ssm/utils/generation.py:342-389]().
2. Caches graphs for different batch sizes and sequence lengths [mamba_ssm/utils/generation.py:270-279]().
3. Replays captured graphs during decoding instead of executing operations individually [mamba_ssm/utils/generation.py:387]().
4. Invalidates and rebuilds the cache when parameters change (batch size, sequence length, device, dtype) [mamba_ssm/utils/generation.py:299-310]().

The optimization is particularly effective for autoregressive generation where each decoding step follows the same computation pattern but with different input values.

**Sources:** [mamba_ssm/utils/generation.py:121-243](), [mamba_ssm/utils/generation.py:342-389]()

---

## Cache Architecture

### DecodingCGCache Dataclass

The `DecodingCGCache` dataclass stores all state required for CUDA graph optimization [mamba_ssm/utils/generation.py:270-279]():

```mermaid
classDiagram
    class DecodingCGCache {
        +int max_batch_size
        +int max_seqlen
        +device device
        +dtype dtype
        +dict callables
        +mempool mempool
        +InferenceParams inference_params
        +Callable run
    }
    
    class InferenceParams {
        +int max_seqlen
        +int max_batch_size
        +int seqlen_offset
        +int batch_size_offset
        +dict key_value_memory_dict
        +Tensor lengths_per_sample
        +reset()
    }
    
    DecodingCGCache --> InferenceParams : "contains"
    DecodingCGCache --> "multiple" CapturedGraph : "stores in callables"
    
    class CapturedGraph {
        <<function>>
        +run(input_ids, position_ids, seqlen)
    }
```

**Field Descriptions:**

| Field | Type | Purpose |
|-------|------|---------|
| `max_batch_size` | int | Maximum batch size the cache can handle [mamba_ssm/utils/generation.py:271]() |
| `max_seqlen` | int | Maximum sequence length the cache can handle [mamba_ssm/utils/generation.py:272]() |
| `device` | torch.device | Device where graphs are captured [mamba_ssm/utils/generation.py:273]() |
| `dtype` | torch.dtype | Data type for model parameters [mamba_ssm/utils/generation.py:274]() |
| `callables` | dict | Maps `(batch_size, decoding_seqlen)` tuples to captured graph functions [mamba_ssm/utils/generation.py:275]() |
| `mempool` | graph_pool_handle | CUDA graph memory pool for efficient allocation [mamba_ssm/utils/generation.py:276]() |
| `inference_params` | InferenceParams | State management for incremental decoding [mamba_ssm/utils/generation.py:277]() |
| `run` | Callable | Dispatch function that selects appropriate graph [mamba_ssm/utils/generation.py:278]() |

**Sources:** [mamba_ssm/utils/generation.py:270-279](), [mamba_ssm/utils/generation.py:18-35]()

---

## Cache Management and Invalidation

### Cache Initialization and Update

The `update_graph_cache` function manages cache lifecycle [mamba_ssm/utils/generation.py:283]():

```mermaid
graph TB
    Start["update_graph_cache called"] --> CheckCache{"Cache exists?"}
    CheckCache -->|No| CreateCache["Create new DecodingCGCache"]
    CheckCache -->|Yes| ValidateCache{"Check validity:<br/>device, dtype,<br/>batch_size, max_seqlen"}
    
    CreateCache --> AllocateInference
    ValidateCache -->|Invalid| Invalidate["Clear callables<br/>Set mempool = None<br/>gc.collect()"]
    ValidateCache -->|Valid| CheckCallables
    
    Invalidate --> AllocateInference["allocate_inference_cache()<br/>Create InferenceParams<br/>Create mempool"]
    
    AllocateInference --> CheckCallables{"Graph for<br/>(batch_size, seqlen)<br/>exists?"}
    
    CheckCallables -->|No| CaptureGraph["capture_graph()<br/>Warmup + Capture"]
    CheckCallables -->|Yes| CreateDispatch
    
    CaptureGraph --> StoreCallable["Store in cache.callables"]
    StoreCallable --> CreateDispatch["Create dispatch function"]
    CreateDispatch --> Return["Return cache"]
```

### Invalidation Conditions

The cache is invalidated when any of the following change [mamba_ssm/utils/generation.py:299-310]():

| Condition | Invalidation Trigger | Consequence |
|-----------|---------------------|-------------|
| Device or dtype mismatch | `(device, dtype) != (cache.device, cache.dtype)` | All graphs discarded |
| Batch size increase | `batch_size > cache.max_batch_size` | All graphs discarded |
| Sequence length increase | `max_seqlen > cache.max_seqlen` | All graphs discarded |
| New (batch, seqlen) combo | `(batch_size, decoding_seqlen) not in cache.callables` | New graph captured |

**Sources:** [mamba_ssm/utils/generation.py:283-339]()

---

## Graph Capture Process

### Capture Workflow

The `capture_graph` function implements the CUDA graph capture [mamba_ssm/utils/generation.py:342]():

```mermaid
sequenceDiagram
    participant Caller
    participant capture_graph
    participant Model
    participant CUDA
    participant Graph as torch.cuda.CUDAGraph
    
    Caller->>capture_graph: capture_graph(model, inference_params, batch_size, max_seqlen)
    
    capture_graph->>capture_graph: Create placeholder input_ids, position_ids
    capture_graph->>capture_graph: Set inference_params.seqlen_offset
    
    Note over capture_graph,CUDA: Warmup Phase
    capture_graph->>CUDA: Create side stream
    loop n_warmups times (default=2)
        capture_graph->>Model: Forward pass (warmup)
        Model-->>capture_graph: logits (discarded)
    end
    capture_graph->>CUDA: Synchronize stream
    
    opt Distributed Training
        capture_graph->>CUDA: torch.distributed.barrier()
    end
    
    Note over capture_graph,Graph: Capture Phase
    capture_graph->>Graph: Create CUDAGraph with mempool
    capture_graph->>Graph: Enter graph context
    capture_graph->>Model: Forward pass (captured)
    Model-->>capture_graph: logits (captured)
    capture_graph->>Graph: Exit graph context
    
    capture_graph->>capture_graph: Create run() closure
    capture_graph-->>Caller: Return run function
```

### Capture Implementation Details

**Pre-capture Setup:**
- Placeholder tensors created for `input_ids` and `position_ids` with fixed shapes [mamba_ssm/utils/generation.py:347-348]().
- `inference_params.seqlen_offset` set to `max_seqlen - decoding_seqlen` [mamba_ssm/utils/generation.py:350]().
- `lengths_per_sample` initialized to current offset [mamba_ssm/utils/generation.py:352-353]().

**Warmup Phase:**
- Executes model forward pass `n_warmups` times (default 2) [mamba_ssm/utils/generation.py:356-363]().
- Runs in separate CUDA stream to isolate operations [mamba_ssm/utils/generation.py:357]().
- Required to ensure CUDA runtime has allocated all necessary memory.
- Distributed barrier synchronization if using multi-GPU [mamba_ssm/utils/generation.py:365-367]().

**Capture Phase:**
- Uses `torch.cuda.graph()` context manager with shared memory pool [mamba_ssm/utils/generation.py:372-373]().
- Records all GPU operations during model forward pass [mamba_ssm/utils/generation.py:375]().
- Memory allocations handled by `mempool` for efficient reuse.

**Runtime Closure:**
The returned `run` function [mamba_ssm/utils/generation.py:379-389]():
1. Copies new input data into placeholder tensors.
2. Updates `inference_params.lengths_per_sample`.
3. Replays the captured graph via `graph.replay()`.
4. Returns cloned output logits.

**Sources:** [mamba_ssm/utils/generation.py:342-389]()

---

## Runtime Dispatching

### Dispatch Mechanism

The cache's `run` function serves as a dispatch layer [mamba_ssm/utils/generation.py:330-337]():

```mermaid
graph LR
    Input["New input_ids<br/>position_ids<br/>seqlen_offset"] --> Dispatch["cache.run()<br/>(dispatch function)"]
    
    Dispatch --> Extract["Extract:<br/>batch_size<br/>decoding_seqlen"]
    
    Extract --> Lookup["cache.callables<br/>[batch_size, decoding_seqlen]"]
    
    Lookup --> RunGraph["Captured graph's<br/>run() function"]
    
    RunGraph --> CopyInputs["Copy inputs to<br/>placeholder tensors"]
    CopyInputs --> Replay["graph.replay()"]
    Replay --> CloneOutput["Clone logits output"]
    CloneOutput --> Return["Return logits"]
```

### Decode Function Integration

The `decode` function integrates CUDA graphs through conditional logic [mamba_ssm/utils/generation.py:158-169]():

```python
# From decode function flow [mamba_ssm/utils/generation.py:158-169]
if cg:
    if not hasattr(model, "_decoding_cache"):
        model._decoding_cache = None
    model._decoding_cache = update_graph_cache(
        model,
        model._decoding_cache,
        batch_size,
        seqlen_og,
        max_length,
    )
    inference_params = model._decoding_cache.inference_params
    inference_params.reset(max_length, batch_size)
```

**Decision Points:**

| Condition | Graph Used? | Reason |
|-----------|-------------|--------|
| `not cg` | No | CUDA graphs disabled [mamba_ssm/utils/generation.py:171]() |
| `cg and not decoding` | No | Prefill phase uses variable sequence lengths [mamba_ssm/utils/generation.py:182]() |
| `cg and decoding` | Yes | Single-token decoding uses fixed shapes [mamba_ssm/utils/generation.py:194]() |

**Sources:** [mamba_ssm/utils/generation.py:158-194]()

---

## Integration with Model Requirements

### Model Interface Contract

Models must implement the `allocate_inference_cache` method to work with CUDA graph optimization [mamba_ssm/utils/generation.py:311]():

```mermaid
classDiagram
    class Model {
        <<interface>>
        +allocate_inference_cache(batch_size, max_seqlen, dtype)
        +forward(input_ids, position_ids, inference_params, num_last_tokens)
    }
    
    class MambaLMHeadModel {
        +allocate_inference_cache(batch_size, max_seqlen, dtype)
        +forward(input_ids, position_ids, inference_params, num_last_tokens)
    }
    
    class update_graph_cache {
        <<function>>
        Requires: model.allocate_inference_cache()
        Creates: inference_params with key_value_memory_dict
    }
    
    Model <|-- MambaLMHeadModel : "implements"
    update_graph_cache ..> Model : "requires interface"
```

**Allocation Requirements:**
- Must return a dictionary to store in `inference_params.key_value_memory_dict` [mamba_ssm/utils/generation.py:311]().
- Dictionary typically contains pre-allocated state tensors for SSM layers.
- Tensors must be sized for `(max_batch_size, max_seqlen)`.
- Must support in-place updates during graph replay.

**Sources:** [mamba_ssm/utils/generation.py:310-311](), [mamba_ssm/utils/generation.py:18-26]()

---

## Performance Characteristics

### Speedup Sources

| Optimization | Benefit | Mechanism |
|--------------|---------|-----------|
| Reduced CPU overhead | 10-30% speedup | Single `graph.replay()` call replaces hundreds of kernel launches. |
| Memory allocation elimination | Faster memory ops | Pre-allocated tensors reused via `mempool`. |
| Kernel fusion opportunities | Better GPU utilization | CUDA runtime can optimize captured sequence. |
| Launch overhead removal | Lower latency | No Python/CUDA runtime interaction per token. |

### Determinism and Autotuning

When using CUDA graphs, Triton kernels used within the model (like `selective_state_update`) may require specific autotuning configurations to remain deterministic or efficient [mamba_ssm/utils/determinism.py:59-77]().

**Sources:** [mamba_ssm/utils/determinism.py:21-77](), [mamba_ssm/utils/generation.py:352-363]()

---

## Usage Examples

### Basic Usage

```python
from mamba_ssm.models.mixer_seq_simple import MambaLMHeadModel
from mamba_ssm.utils.generation import decode

model = MambaLMHeadModel.from_pretrained("state-spaces/mamba-130m")
input_ids = torch.randint(1, 1000, (1, 10), device="cuda")

# With CUDA graphs (recommended for inference)
output = decode(
    input_ids=input_ids,
    model=model,
    max_length=100,
    cg=True,  # Enable CUDA graph optimization
    top_k=1,
    temperature=1.0
)
```

### Benchmark Script Example

The benchmark script `benchmarks/benchmark_generation_mamba_simple.py` demonstrates production usage patterns [benchmarks/benchmark_generation_mamba_simple.py:56-68]():

```python
# From benchmarks/benchmark_generation_mamba_simple.py:56-68
fn = lambda: model.generate(
    input_ids=input_ids,
    max_length=max_length,
    cg=True,  # CUDA graphs enabled
    return_dict_in_generate=True,
    output_scores=True,
    enable_timing=False,
    temperature=args.temperature,
    top_k=args.topk,
    top_p=args.topp,
    min_p=args.minp,
    repetition_penalty=args.repetition_penalty,
)
```

**Sources:** [benchmarks/benchmark_generation_mamba_simple.py:56-68](), [mamba_ssm/utils/generation.py:250-267]()

---

## Cache State Diagram

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "model._decoding_cache = None"
    
    Uninitialized --> Initialized: "First call with cg=True"
    
    state Initialized {
        [*] --> WarmupComplete
        WarmupComplete --> GraphsCaptured: "capture_graph() for (batch, seqlen)"
        GraphsCaptured --> Ready: "All required graphs captured"
    }
    
    Initialized --> Invalidated: "Device/dtype/size change"
    
    state Invalidated {
        [*] --> Clearing
        Clearing --> GarbageCollect: "Clear callables, mempool"
        GarbageCollect --> [*]
    }
    
    Invalidated --> Initialized: "Re-initialize cache"
    
    state Ready {
        [*] --> Dispatching
        Dispatching --> GraphReplay: "Select graph for (batch, seqlen)"
        GraphReplay --> Dispatching: "Return results"
    }
    
    Ready --> Invalidated: "Parameters change"
```

**Sources:** [mamba_ssm/utils/generation.py:158-169](), [mamba_ssm/utils/generation.py:299-310]()

---

## Memory Pool Management

### Memory Pool Purpose

The `mempool` (created via `torch.cuda.graphs.graph_pool_handle()`) provides [mamba_ssm/utils/generation.py:305-306]():

1. **Shared Memory Across Graphs:** Multiple captured graphs can share the same memory pool, reducing total memory footprint.
2. **Efficient Allocation:** Pre-allocated memory blocks avoid costly allocations during replay.
3. **Cache Coherency:** All graphs in the same cache share memory, ensuring consistent memory layout.

### Memory Pool Lifecycle

```mermaid
graph TB
    CreateCache["Cache created/invalidated"] --> CreatePool["mempool = torch.cuda.graphs.graph_pool_handle()"]
    
    CreatePool --> FirstCapture["First graph capture<br/>with pool=mempool"]
    
    FirstCapture --> SubsequentCaptures["Subsequent captures<br/>reuse same mempool"]
    
    SubsequentCaptures --> Invalidation{"Cache invalidated?"}
    
    Invalidation -->|Yes| ReleasePool["mempool = None<br/>gc.collect()"]
    Invalidation -->|No| SubsequentCaptures
    
    ReleasePool --> CreatePool
```

**Sources:** [mamba_ssm/utils/generation.py:305-306](), [mamba_ssm/utils/generation.py:320](), [mamba_ssm/utils/generation.py:373]()

---

## Best Practices and Recommendations

### When to Enable CUDA Graphs

**Recommended:**
- Production inference workloads.
- Batch generation with consistent batch sizes.
- Long sequence generation (>10 tokens) where warmup cost is amortized.
- Single GPU inference.

**Not Recommended:**
- Debugging (masks intermediate values).
- Highly variable batch sizes (causes frequent cache invalidation).
- Very short generations (< 5 tokens) where warmup dominates.

### Deterministic Generation

If determinism is required during graph capture (e.g., for benchmarking), set the environment variable `MAMBA_DETERMINISTIC=1`. This affects how Triton configs are selected [mamba_ssm/utils/determinism.py:21-27]().

**Sources:** [mamba_ssm/utils/determinism.py:21-27](), [mamba_ssm/utils/generation.py:121-243]()

---

# Page: Build System & Packaging

# Build System & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the build infrastructure for the `mamba_ssm` package, covering dependency management, CUDA extension compilation, pre-built wheel distribution, and the integration between local builds and CI/CD systems. 

For detailed information about CI/CD workflows and automated releases, see [CI/CD Pipeline](#7). For specifics on CUDA extension compilation details, see [Extension Building Process](#6.2).

## Overview

The Mamba build system is designed to handle the complexity of distributing GPU-accelerated Python packages across multiple configurations (Python versions, PyTorch versions, CUDA versions, and C++ ABI variants). The system implements a sophisticated caching strategy to avoid rebuilding CUDA extensions when compatible pre-built wheels are available.

**Key Features:**
- Multi-configuration support: 160+ standard build combinations
- Pre-built wheel caching from GitHub Releases
- Dual distribution channels: PyPI (source) and GitHub Releases (binaries)
- Environment variable-based build control
- Support for both CUDA and ROCm (HIP) backends
- C++11 ABI compatibility variants

Sources: [setup.py:1-404](), [pyproject.toml:1-51]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        PYPROJECT["pyproject.toml<br/>Project metadata<br/>Build requirements"]
        SETUP["setup.py<br/>Build orchestration<br/>Extension definitions"]
        ENV_VARS["Environment Variables<br/>MAMBA_FORCE_BUILD<br/>MAMBA_SKIP_CUDA_BUILD<br/>MAMBA_FORCE_CXX11_ABI"]
    end
    
    subgraph "Build Decision Logic"
        FORCE_CHECK{{"FORCE_BUILD<br/>or SKIP_CUDA_BUILD?"}}
        CACHE_CHECK{{"get_wheel_url()<br/>Compatible wheel<br/>exists?"}}
        CACHED_CMD["CachedWheelsCommand<br/>bdist_wheel override"]
    end
    
    subgraph "Build Paths"
        DOWNLOAD["urllib.request.urlretrieve()<br/>Download from BASE_WHEEL_URL"]
        SOURCE_BUILD["BuildExtension<br/>Compile CUDA sources"]
        EXT_MODULE["CUDAExtension<br/>selective_scan_cuda"]
    end
    
    subgraph "Output Artifacts"
        WHEEL["Wheel Package<br/>mamba_ssm-{ver}+{config}.whl"]
        SDIST["Source Distribution<br/>mamba_ssm-{ver}.tar.gz"]
    end
    
    subgraph "Distribution Channels"
        GH_RELEASES["GitHub Releases<br/>Binary wheels<br/>170+ per release"]
        PYPI["PyPI<br/>Source distribution only<br/>pip install mamba-ssm"]
    end
    
    PYPROJECT --> SETUP
    ENV_VARS --> FORCE_CHECK
    SETUP --> CACHED_CMD
    
    CACHED_CMD --> FORCE_CHECK
    FORCE_CHECK -->|"No force flags"| CACHE_CHECK
    FORCE_CHECK -->|"Force or skip"| SOURCE_BUILD
    
    CACHE_CHECK -->|"Found"| DOWNLOAD
    CACHE_CHECK -->|"Not found"| SOURCE_BUILD
    
    SOURCE_BUILD --> EXT_MODULE
    
    DOWNLOAD --> WHEEL
    SOURCE_BUILD --> WHEEL
    SETUP --> SDIST
    
    WHEEL --> GH_RELEASES
    SDIST --> PYPI
    
    style CACHED_CMD stroke-width:2px
    style CACHE_CHECK stroke-width:2px
    style WHEEL stroke-width:2px
```

**Build System Architecture**

The build process is orchestrated by `setup.py`, which implements a custom `bdist_wheel` command (`CachedWheelsCommand`) that intercepts the standard wheel building process. Before compiling from source, the system attempts to download a compatible pre-built wheel from GitHub Releases using `BASE_WHEEL_URL`.

Sources: [setup.py:327-359](), [setup.py:361-403]()

## Package Configuration Files

The package uses two primary configuration files following modern Python packaging standards:

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `pyproject.toml` | PEP 517/518 build configuration | Project metadata, dependency specification, build system requirements |
| `setup.py` | Build orchestration | Extension compilation, wheel caching logic, version detection, platform-specific configuration |

### pyproject.toml Structure

```mermaid
graph LR
    PYPROJECT["pyproject.toml"]
    
    subgraph "Project Metadata"
        META["name: mamba_ssm<br/>description<br/>authors<br/>requires-python >= 3.9"]
    end
    
    subgraph "Dependencies"
        CORE["dependencies:<br/>torch, triton, ninja<br/>einops, transformers<br/>packaging, setuptools"]
        OPT["optional-dependencies:<br/>causal-conv1d<br/>dev (pytest)"]
    end
    
    subgraph "Build System"
        BUILD["build-system:<br/>requires: setuptools, wheel<br/>packaging, ninja<br/>build-backend: setuptools.build_meta"]
    end
    
    PYPROJECT --> META
    PYPROJECT --> CORE
    PYPROJECT --> OPT
    PYPROJECT --> BUILD
```

**pyproject.toml Configuration Structure**

The `[build-system]` section specifies requirements for the build environment. Note that `torch` is intentionally excluded from `requires` to prevent pip from installing a CPU-only version during build isolation [pyproject.toml:40-43](). Users are expected to install a CUDA-enabled PyTorch first and use `--no-build-isolation`.

Sources: [pyproject.toml:1-51]()

### setup.py Responsibilities

The `setup.py` file handles multiple critical functions:

1. **Platform and GPU Backend Detection**: Determines CUDA vs. HIP, version compatibility checks [setup.py:62-100]()
2. **Extension Module Definition**: Creates `CUDAExtension` for `selective_scan_cuda` [setup.py:250-268]()
3. **Wheel URL Construction**: Generates version-stamped wheel URLs [setup.py:282-324]()
4. **Custom Build Command**: Implements `CachedWheelsCommand` [setup.py:327-359]()
5. **Version Management**: Extracts version from `__init__.py` and supports local versions [setup.py:271-279]()

For detailed information about package configuration, see [Package Configuration](#6.1).

Sources: [setup.py:1-404]()

## Dependency Management

### Core Dependencies

The package has a multi-tiered dependency structure:

```mermaid
graph TB
    subgraph "Build-time Dependencies"
        BT_SETUP["setuptools >= 61.0.0"]
        BT_WHEEL["wheel"]
        BT_PKG["packaging"]
        BT_NINJA["ninja"]
    end
    
    subgraph "Runtime Dependencies"
        RT_TORCH["torch<br/>Tensor operations<br/>autograd"]
        RT_TRITON["triton<br/>Custom GPU kernels"]
        RT_NINJA["ninja<br/>Parallel compilation"]
        RT_EINOPS["einops<br/>Tensor rearrangement"]
        RT_TRANS["transformers<br/>Model hub integration"]
        RT_PKG["packaging<br/>Version parsing"]
    end
    
    subgraph "Optional Dependencies"
        OPT_CONV["causal-conv1d >= 1.2.0<br/>Efficient convolutions"]
        OPT_DEV["pytest<br/>Development testing"]
    end
    
    subgraph "Extension Compilation"
        CUDA_EXT["selective_scan_cuda<br/>C++/CUDA extension"]
    end
    
    RT_TORCH --> CUDA_EXT
    BT_NINJA --> CUDA_EXT
    RT_TORCH --> RT_TRITON
    
    style CUDA_EXT stroke-width:2px
```

**Dependency Hierarchy**

### Pinned Versions and Compatibility

**Python Version**: Minimum Python 3.9 required [pyproject.toml:9](), [setup.py:393]()

**PyTorch Version**: Dynamically checked at build time; minimum CUDA 11.6 or ROCm 6.0 required [setup.py:169-173](), [setup.py:149-153]()

**ABI Compatibility**: The system builds separate wheels for `_GLIBCXX_USE_CXX11_ABI=TRUE` and `FALSE` variants to ensure compatibility with different PyTorch distributions [setup.py:207-211]()

Sources: [pyproject.toml:18-26](), [pyproject.toml:40-49](), [setup.py:394-402]()

## Build Process Flow

### Environment Variables

The build process is controlled by several environment variables:

| Variable | Values | Purpose |
|----------|--------|---------|
| `MAMBA_FORCE_BUILD` | `TRUE`/`FALSE` | Skip wheel caching, force source build [setup.py:41]() |
| `MAMBA_SKIP_CUDA_BUILD` | `TRUE`/`FALSE` | Skip CUDA extension compilation (used for sdist) [setup.py:42]() |
| `MAMBA_FORCE_CXX11_ABI` | `TRUE`/`FALSE` | Force C++11 ABI compatibility [setup.py:44]() |
| `MAMBA_LOCAL_VERSION` | string | Appends local version suffix [setup.py:275-279]() |
| `ROCM_PATH` | path | Specifies ROCm installation for HIP builds [setup.py:145]() |

Sources: [setup.py:39-44]()

### Build Decision Tree

```mermaid
graph TD
    START["pip install mamba-ssm"]
    
    SKIP_CHECK{{"MAMBA_SKIP_CUDA_BUILD<br/>== TRUE?"}}
    FORCE_CHECK{{"MAMBA_FORCE_BUILD<br/>== TRUE?"}}
    
    SKIP_BUILD["Create sdist only<br/>No extensions"]
    
    DETECT_ENV["Detect environment:<br/>- Python version<br/>- PyTorch version<br/>- CUDA/HIP version<br/>- CXX11 ABI setting"]
    
    URL_GEN["get_wheel_url()<br/>Construct wheel URL"]
    
    DOWNLOAD{{"urllib.request<br/>.urlretrieve()<br/>Success?"}}
    
    CACHED["Use cached wheel"]
    
    COMPILE["Compile from source:<br/>1. Check CUDA/HIP version<br/>2. Set compiler flags<br/>3. Build CUDAExtension<br/>4. Create wheel"]
    
    INSTALL["Install package"]
    
    START --> SKIP_CHECK
    SKIP_CHECK -->|"Yes"| SKIP_BUILD
    SKIP_CHECK -->|"No"| FORCE_CHECK
    
    FORCE_CHECK -->|"Yes"| COMPILE
    FORCE_CHECK -->|"No"| DETECT_ENV
    
    DETECT_ENV --> URL_GEN
    URL_GEN --> DOWNLOAD
    
    DOWNLOAD -->|"HTTPError"| COMPILE
    DOWNLOAD -->|"Success"| CACHED
    
    SKIP_BUILD --> INSTALL
    CACHED --> INSTALL
    COMPILE --> INSTALL
    
    style DOWNLOAD stroke-width:2px
    style COMPILE stroke-width:2px
```

**Build Decision Flow**

The `CachedWheelsCommand.run()` method implements this decision tree, attempting to download a pre-built wheel before falling back to source compilation [setup.py:335-359]().

Sources: [setup.py:335-359]()

## Distribution Strategy

The Mamba project uses a **dual-channel distribution strategy**:

### PyPI Distribution (Source Only)

**What**: A single source distribution (sdist) containing Python source files without compiled extensions.

**How**: 
- Created with `MAMBA_SKIP_CUDA_BUILD=TRUE` [setup.py:42]().
- Published to PyPI to allow `pip install mamba-ssm`.

### GitHub Releases Distribution (Binary Wheels)

**What**: Pre-compiled wheels for ~160 configurations covering various Python, PyTorch, and CUDA combinations.

**Wheel Naming Convention**:
```
mamba_ssm-{version}+{cuda_or_hip}{gpu_version}torch{torch_version}cxx11abi{abi}-{python_tag}-{python_tag}-{platform}.whl
```

**URL Pattern**:
```python
BASE_WHEEL_URL = "https://github.com/state-spaces/mamba/releases/download/{tag_name}/{wheel_name}"
```

Sources: [setup.py:37](), [setup.py:320-323]()

### Wheel URL Construction Logic

The `get_wheel_url()` function constructs the wheel filename by detecting:

1. **GPU Backend**: CUDA vs HIP [setup.py:286-308]()
2. **GPU Version**: Normalized to major version (e.g., `cu11` for CUDA 11.x) [setup.py:296-306]()
3. **PyTorch Version**: Major.minor extracted from `torch.__version__` [setup.py:284-316]()
4. **Python Version**: Tag format `cp{major}{minor}` [setup.py:310]()
5. **Platform**: Linux, macOS, or Windows [setup.py:47-59]()
6. **ABI**: `TRUE` or `FALSE` from `torch._C._GLIBCXX_USE_CXX11_ABI` [setup.py:317]()

Sources: [setup.py:282-324]()

## Wheel Caching Mechanism

### CachedWheelsCommand Implementation

The `CachedWheelsCommand` class extends `wheel.bdist_wheel.bdist_wheel` to intercept the standard wheel building process [setup.py:327-359]().

**Key Implementation Details**:
- **Registration**: The custom command is registered via `cmdclass` parameter in `setup()` [setup.py:388-392]().
- **Download Logic**: Uses `urllib.request.urlretrieve()` to fetch pre-built wheels [setup.py:342]().
- **Error Handling**: HTTPError during download triggers fallback to source build [setup.py:356-359]().
- **Build Optimization**: When a cached wheel is found, expensive CUDA compilation is skipped, reducing installation time significantly.

Sources: [setup.py:327-359]()

## Extension Module Configuration

The `selective_scan_cuda` extension is defined using PyTorch's `CUDAExtension` [setup.py:250-268]().

**Compiler Configuration**:
- C++ standard: `-std=c++17` [setup.py:216,229]().
- Optimization: `-O3` for both C++ and CUDA [setup.py:216,218,229,232]().
- CUDA threads: `--threads 4` to improve compilation parallelism [setup.py:125-126]().
- Architecture flags: Generated based on CUDA version, supporting compute capabilities from sm_75 up to sm_121 [setup.py:175-204]().

For detailed information about extension building, see [Extension Building Process](#6.2).

Sources: [setup.py:140-268]()

## Version Management

Package versioning follows the pattern: `{major}.{minor}.{patch}[+{local}]`

**Version Detection** [setup.py:271-279]():
1. Extract `__version__` from `mamba_ssm/__init__.py` via regex.
2. Parse as Python literal using `ast.literal_eval()`.
3. Optionally append `MAMBA_LOCAL_VERSION` environment variable.

**Wheel Version Tags**: Wheels include configuration suffix in the version field to distinguish between different builds of the same source version [setup.py:320]().

Sources: [setup.py:271-279](), [setup.py:312-323]()

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| Linux x86_64 | ✅ Full Support | Primary development platform [setup.py:51-52]() |
| CUDA 11.6+ | ✅ Full Support | Minimum version enforced [setup.py:169-173]() |
| ROCm/HIP 6.0+ | ✅ Full Support | Requires patch for ROCm 6.0 [setup.py:154-159]() |
| macOS | ⚠️ CPU Only | No CUDA/HIP support [setup.py:53-55]() |
| Windows | ⚠️ Limited | Supported platform [setup.py:56-57]() |

Sources: [setup.py:47-59](), [setup.py:142-204]()

---

# Page: Package Configuration

# Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the package configuration system for the `mamba_ssm` package, including the declarative metadata in `pyproject.toml` and the build logic in `setup.py`. It covers dependency specifications, build system requirements, environment variables that control compilation behavior, and the dependency chain involving `triton`, `causal_conv1d`, and specialized kernels.

For details about the actual compilation process of CUDA extensions, see [Extension Building Process](6.2). For information about pre-built wheel distribution, see [Wheel Distribution Strategy](6.3).

---

## Configuration File Architecture

The package uses a dual-configuration approach that combines modern PEP 517/518 standards with traditional setuptools build logic to handle complex CUDA/ROCm extensions.

```mermaid
graph TB
    subgraph "Modern Configuration"
        PYPROJECT["pyproject.toml<br/>PEP 517/518 compliant"]
    end
    
    subgraph "Build Implementation"
        SETUP["setup.py<br/>Custom build logic"]
    end
    
    subgraph "Metadata Sources"
        INIT["mamba_ssm/__init__.py<br/>__version__"]
        README["README.md<br/>long_description"]
    end
    
    subgraph "Build Products"
        SDIST["Source Distribution<br/>*.tar.gz"]
        WHEEL["Binary Wheel<br/>*.whl"]
    end
    
    PYPROJECT -->|"declares metadata"| SETUP
    PYPROJECT -->|"specifies build backend"| SETUP
    INIT -->|"version extracted"| SETUP
    README -->|"description read"| SETUP
    
    SETUP -->|"builds"| SDIST
    SETUP -->|"builds"| WHEEL
    
    style PYPROJECT fill:#e1f5ff
    style SETUP fill:#ffe1e1
```

**Configuration Responsibilities**

| File | Purpose | Content Type |
|------|---------|--------------|
| `pyproject.toml` | Declarative package metadata and build-system requirements | Static configuration [pyproject.toml:1-51]() |
| `setup.py` | Build logic, hardware detection, and extension compilation | Dynamic implementation [setup.py:1-403]() |
| `mamba_ssm/__init__.py` | Version source of truth for the package | Runtime constant |

Sources: [pyproject.toml:1-51](), [setup.py:1-403]()

---

## Package Metadata Configuration

### Basic Package Information

The package metadata is defined in `pyproject.toml` using the `[project]` table [pyproject.toml:1-17]():

```mermaid
graph LR
    subgraph "Package Identity"
        NAME["name = 'mamba_ssm'"]
        DESC["description = 'Mamba state-space model'"]
        README_FILE["readme = 'README.md'"]
    end
    
    subgraph "Authors"
        AUTHOR1["Tri Dao<br/>tri@tridao.me"]
        AUTHOR2["Albert Gu<br/>agu@cs.cmu.edu"]
    end
    
    subgraph "Version Management"
        VERSION["dynamic = ['version']"]
        INIT_VER["__version__ in mamba_ssm/__init__.py"]
    end
    
    subgraph "Classification"
        PYTHON_REQ["requires-python >= 3.9"]
        LICENSE["Apache 2.0"]
        KEYWORDS["cuda, pytorch, state-space model"]
    end
    
    NAME --> VERSION
    VERSION -.resolved from.-> INIT_VER
    AUTHOR1 --> NAME
    AUTHOR2 --> NAME
```

**Version Detection Strategy**

The version is marked as `dynamic` in `pyproject.toml` [pyproject.toml:10]() and is extracted at build time from the package source:

| Step | Implementation | Location |
|------|----------------|----------|
| 1. Read source file | `Path(this_dir) / PACKAGE_NAME / "__init__.py"` | [setup.py:272]() |
| 2. Regex match | `r"^__version__\s*=\s*(.*)$"` | [setup.py:273]() |
| 3. Parse literal | `ast.literal_eval(version_match.group(1))` | [setup.py:274]() |
| 4. Append local version | `MAMBA_LOCAL_VERSION` environment variable | [setup.py:275-279]() |

The function `get_package_version()` at [setup.py:271-279]() returns either the public version (e.g., `"2.2.4"`) or augmented with a local version identifier (e.g., `"2.2.4+cu118torch2.5"`) when `MAMBA_LOCAL_VERSION` is set.

Sources: [pyproject.toml:1-17](), [setup.py:271-279]()

---

## Dependency Management

### Runtime Dependencies

The core dependencies are specified to ensure compatibility with the Mamba architecture, which relies heavily on fused kernels.

```mermaid
graph TB
    subgraph "Core Dependencies"
        TORCH["torch<br/>Deep learning framework"]
        TRITON["triton<br/>GPU kernel compiler"]
        NINJA["ninja<br/>Build system"]
        EINOPS["einops<br/>Tensor operations"]
        TRANSFORMERS["transformers<br/>HuggingFace integration"]
        PACKAGING["packaging<br/>Version parsing"]
    end
    
    subgraph "Package: mamba_ssm"
        MAMBA["mamba_ssm"]
    end
    
    subgraph "Optional/External Chain"
        CAUSAL["causal-conv1d>=1.2.0<br/>Efficient convolutions"]
        TILE["tilelang / quack-kernels<br/>Mamba3 backends"]
    end
    
    TORCH --> MAMBA
    TRITON --> MAMBA
    NINJA --> MAMBA
    EINOPS --> MAMBA
    TRANSFORMERS --> MAMBA
    PACKAGING --> MAMBA
    
    CAUSAL -.optional.-> MAMBA
    TILE -.external.-> MAMBA
```

**Dependency Categories**

| Category | Declaration | Purpose |
|----------|-------------|---------|
| Required | `dependencies` in `pyproject.toml` | Runtime requirements for core SSM logic [pyproject.toml:18-26]() |
| Optional | `[project.optional-dependencies]` | Feature flags like `causal-conv1d` [pyproject.toml:30-33]() |
| Build-time | `[build-system] requires` | Tools needed for CUDA/C++ compilation [pyproject.toml:39-49]() |

**Special Dependency Chain**

1. **`triton`**: Essential for the SSD (Mamba2) and Mamba3 kernels.
2. **`causal-conv1d`**: An optional but highly recommended dependency [pyproject.toml:31-33](). It provides optimized CUDA kernels for the convolution step that precedes the SSM scan.
3. **Mamba3 Backends**: While not explicitly in `pyproject.toml`, Mamba3 implementation relies on `tilelang` and `quack-kernels` for its MIMO training kernels.

Sources: [pyproject.toml:18-36](), [setup.py:394-402]()

---

## Build System Configuration

### Build Backend and Isolation

The build system is configured using PEP 517/518 standards. A notable exclusion is `torch` from the `build-system.requires` list [pyproject.toml:39-44]().

**The "No-Build-Isolation" Requirement**

As documented in `pyproject.toml`, `torch` is intentionally excluded from build-time requirements to prevent `pip`'s build isolation from installing `torch-cpu` from PyPI, which would ignore the user's existing CUDA-enabled PyTorch installation [pyproject.toml:40-41](). Users building from source must install `torch` first and use:
`pip install mamba-ssm --no-build-isolation` [pyproject.toml:43]().

**Critical Build Dependencies**

- **`setuptools>=61.0.0`**: Minimum version for modern PEP standards [pyproject.toml:45]().
- **`wheel`**: Required for binary distribution [pyproject.toml:46]().
- **`ninja`**: Enables parallel compilation of C++/CUDA code [pyproject.toml:48]().
- **`packaging`**: Used for version parsing and comparison [pyproject.toml:47]().

Sources: [pyproject.toml:39-51]()

---

## Environment Variable Configuration

The build process is controlled by several environment variables that modify compilation behavior, hardware targeting, and versioning.

### Environment Variable Reference

| Variable | Purpose | Values | Declaration |
|----------|---------|--------|-------------|
| `MAMBA_FORCE_BUILD` | Force local compilation instead of pre-built wheels | `"TRUE"` / `"FALSE"` | [setup.py:41]() |
| `MAMBA_SKIP_CUDA_BUILD` | Skip CUDA extension build (for `sdist`) | `"TRUE"` / `"FALSE"` | [setup.py:42]() |
| `MAMBA_FORCE_CXX11_ABI` | Force C++11 ABI (for NGC containers) | `"TRUE"` / `"FALSE"` | [setup.py:44]() |
| `MAMBA_LOCAL_VERSION` | Append version suffix (e.g., `+cu118`) | Any string | [setup.py:275]() |

**Variable Behaviors**

1. **`MAMBA_FORCE_BUILD=TRUE`**: Bypasses the wheel caching mechanism and forces local compilation from source [setup.py:41]().
2. **`MAMBA_SKIP_CUDA_BUILD=TRUE`**: Intended for CI to run `python setup.py sdist` to copy raw files without triggering heavy CUDA compilation [setup.py:42]().
3. **`MAMBA_FORCE_CXX11_ABI=TRUE`**: Manually sets the C++ ABI, which is critical for compatibility with NVIDIA NGC containers [setup.py:44]().

Sources: [setup.py:39-44](), [setup.py:275-279]()

---

## Platform and Hardware Detection

`setup.py` contains logic to detect the environment and set appropriate compiler flags.

### Platform Detection

The `get_platform()` function at [setup.py:47-59]() returns platform-specific strings used in wheel filenames:
- **Linux**: Returns `linux_{machine}` (e.g., `linux_x86_64`) [setup.py:51-52]().
- **macOS**: Returns `macosx_{version}_x86_64` [setup.py:53-55]().
- **Windows**: Returns `win_amd64` [setup.py:56-57]().

### Hardware and Version Validation

The build system validates that the installed toolkits meet the minimum requirements for Mamba's optimized kernels:

- **CUDA**: Requires version >= 11.6 [setup.py:169-173](). It detects the "bare metal" version using `nvcc -V` [setup.py:62-70]().
- **ROCm**: Requires version >= 6.0 [setup.py:149-153](). It detects the version using `hipcc --version` [setup.py:73-91]().
- **Compute Capabilities**: Automatically generates `-gencode` flags for architectures ranging from `sm_75` to `sm_121` based on the detected CUDA version [setup.py:181-201]().

Sources: [setup.py:47-92](), [setup.py:142-201]()

---

## Package Discovery and Exclusions

The `setup()` call at [setup.py:361-403]() uses `find_packages()` to identify Python modules while explicitly excluding development and build artifacts.

```mermaid
graph TB
    subgraph "Source Tree"
        ROOT["Repository Root"]
        MAMBA_PKG["mamba_ssm/"]
        CSRC["csrc/ (C++/CUDA)"]
        TESTS["tests/"]
        DOCS["docs/"]
        BENCH["benchmarks/"]
    end
    
    subgraph "Package Discovery"
        FIND["find_packages(exclude=...)"]
    end
    
    subgraph "Distribution"
        PACKAGE["mamba_ssm Package"]
    end
    
    ROOT --> FIND
    FIND --> PACKAGE
    
    MAMBA_PKG -->|"included"| PACKAGE
    CSRC -.excluded.-> FIND
    TESTS -.excluded.-> FIND
    DOCS -.excluded.-> FIND
    BENCH -.excluded.-> FIND
```

**Excluded Directories**

The `exclude` parameter at [setup.py:365-374]() ensures that the following are not bundled in the final installation:
- `build`, `dist`, `mamba_ssm.egg-info` (Build artifacts)
- `csrc`, `include` (C++ source, which is compiled into the binary)
- `tests`, `benchmarks`, `docs` (Development and documentation)

Sources: [setup.py:361-403](), [MANIFEST.in:1-4]()

---

# Page: Extension Building Process

# Extension Building Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rocm_patch/rocm6_0.patch](rocm_patch/rocm6_0.patch)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page details the compilation process for CUDA/HIP extensions in the Mamba package, specifically focusing on the `selective_scan_cuda` C++ extension. It covers compiler detection, flag configuration, multi-precision support, compute capability targeting, and ABI compatibility handling. It also documents the specialized ROCm support path and the patch required for ROCm 6.0 compatibility.

For higher-level build configuration (pyproject.toml, dependencies), see [Package Configuration](#6.1). For the wheel caching and distribution mechanism that occurs after building, see [Wheel Distribution Strategy](#6.3). For the CI/CD automation that orchestrates these builds, see [CI/CD Pipeline](#7).

**Sources:** [setup.py:1-403]()

---

## Extension Architecture Overview

The Mamba package compiles a single native extension module called `selective_scan_cuda`, which contains optimized GPU implementations of the selective scan operation in multiple precisions (FP32, FP16, BF16).

### Extension Components

```mermaid
graph TB
    subgraph "Python Package"
        SETUP["setup.py<br/>Build Configuration"]
    end
    
    subgraph "C++ Source Files (csrc/selective_scan/)"
        CPP["selective_scan.cpp<br/>Python Bindings"]
        
        subgraph "Forward Pass Sources"
            FWD_FP32["selective_scan_fwd_fp32.cu"]
            FWD_FP16["selective_scan_fwd_fp16.cu"]
            FWD_BF16["selective_scan_fwd_bf16.cu"]
        end
        
        subgraph "Backward Pass Sources"
            BWD_FP32_R["selective_scan_bwd_fp32_real.cu"]
            BWD_FP32_C["selective_scan_bwd_fp32_complex.cu"]
            BWD_FP16_R["selective_scan_bwd_fp16_real.cu"]
            BWD_FP16_C["selective_scan_bwd_fp16_complex.cu"]
            BWD_BF16_R["selective_scan_bwd_bf16_real.cu"]
            BWD_BF16_C["selective_scan_bwd_bf16_complex.cu"]
        end
    end
    
    subgraph "Compiled Output"
        EXT["selective_scan_cuda.so<br/>or selective_scan_cuda.pyd"]
    end
    
    SETUP --> CPP
    SETUP --> FWD_FP32
    SETUP --> FWD_FP16
    SETUP --> FWD_BF16
    SETUP --> BWD_FP32_R
    SETUP --> BWD_FP32_C
    SETUP --> BWD_FP16_R
    SETUP --> BWD_FP16_C
    SETUP --> BWD_BF16_R
    SETUP --> BWD_BF16_C
    
    CPP --> EXT
    FWD_FP32 --> EXT
    FWD_FP16 --> EXT
    FWD_BF16 --> EXT
    BWD_FP32_R --> EXT
    BWD_FP32_C --> EXT
    BWD_FP16_R --> EXT
    BWD_FP16_C --> EXT
    BWD_BF16_R --> EXT
    BWD_BF16_C --> EXT
```

**Extension Definition**

The extension is defined using PyTorch's `CUDAExtension` class with 10 source files: one C++ file for Python bindings and nine CUDA files covering forward/backward passes in three precisions, with separate implementations for real and complex variants in backward passes.

**Sources:** [setup.py:250-268]()

---

## Compiler Detection and Version Checking

The build system detects and validates compiler versions before attempting compilation. It supports both CUDA (NVIDIA) and HIP (AMD ROCm) backends.

### Backend Detection

```mermaid
graph TB
    START["Build Process Starts"]
    CHECK_HIP{"torch.version.hip<br/>present?"}
    
    subgraph "CUDA Path"
        CHECK_CUDA_HOME["CUDA_HOME<br/>set?"]
        GET_CUDA_VER["get_cuda_bare_metal_version()"]
        VALIDATE_CUDA{"CUDA >= 11.6?"}
        CUDA_OK["Proceed with CUDA build"]
    end
    
    subgraph "HIP Path"
        CHECK_HIP_HOME["HIP_HOME<br/>set?"]
        GET_HIP_VER["get_hip_version()"]
        VALIDATE_HIP{"ROCm >= 6.0?"}
        HIP_OK["Proceed with HIP build"]
    end
    
    ERROR["Raise RuntimeError"]
    WARN["Issue Warning"]
    
    START --> CHECK_HIP
    CHECK_HIP -->|"True"| CHECK_HIP_HOME
    CHECK_HIP -->|"False"| CHECK_CUDA_HOME
    
    CHECK_CUDA_HOME -->|"None"| WARN
    CHECK_CUDA_HOME -->|"Set"| GET_CUDA_VER
    GET_CUDA_VER --> VALIDATE_CUDA
    VALIDATE_CUDA -->|"< 11.6"| ERROR
    VALIDATE_CUDA -->|">= 11.6"| CUDA_OK
    
    CHECK_HIP_HOME -->|"None"| WARN
    CHECK_HIP_HOME -->|"Set"| GET_HIP_VER
    GET_HIP_VER --> VALIDATE_HIP
    VALIDATE_HIP -->|"< 6.0"| ERROR
    VALIDATE_HIP -->|">= 6.0"| HIP_OK
```

### Version Detection Functions

**CUDA Version Detection**

The `get_cuda_bare_metal_version()` function extracts the CUDA toolkit version by running `nvcc -V` and parsing the output. It locates the "release" keyword and parses the version number that follows using `packaging.version.parse`.

**Sources:** [setup.py:62-70]()

**HIP Version Detection**

The `get_hip_version()` function runs `hipcc --version` and searches for the "HIP version" line in the output. It handles local version identifiers by converting dashes to plus signs for proper semantic versioning compatible with the `Version` class.

**Sources:** [setup.py:73-91]()

### Minimum Version Requirements

| Backend | Minimum Version | Reason |
|---------|----------------|---------|
| CUDA | 11.6 | Compute capability and feature support |
| ROCm | 6.0 | Required API compatibility and BFloat16 support |

**Sources:** [setup.py:169-173](), [setup.py:149-153]()

---

## Compute Capability Targeting

The build system generates PTX and SASS code for multiple NVIDIA GPU architectures based on the detected CUDA version.

### Compute Capability Selection Logic

```mermaid
graph TB
    START["Detect CUDA Version"]
    
    BASE_ARCH["Base Architectures:<br/>sm_75, sm_80, sm_87"]
    
    CHECK_118{"CUDA >= 11.8?"}
    ADD_90["Add sm_90<br/>(Hopper)"]
    
    CHECK_128{"CUDA >= 12.8?"}
    ADD_100_120["Add sm_100, sm_120"]
    
    CHECK_130{"CUDA >= 13.0?"}
    ADD_103_110_121["Add sm_103, sm_110, sm_121"]
    
    CHECK_129{"CUDA <= 12.9?"}
    ADD_LEGACY["Add sm_53, sm_62<br/>sm_70, sm_72"]
    
    DONE["Generate gencode flags"]
    
    START --> CHECK_129
    CHECK_129 -->|"Yes"| ADD_LEGACY
    CHECK_129 -->|"No"| BASE_ARCH
    ADD_LEGACY --> BASE_ARCH
    
    BASE_ARCH --> CHECK_118
    CHECK_118 -->|"Yes"| ADD_90
    CHECK_118 -->|"No"| CHECK_128
    ADD_90 --> CHECK_128
    
    CHECK_128 -->|"Yes"| ADD_100_120
    CHECK_128 -->|"No"| CHECK_130
    ADD_100_120 --> CHECK_130
    
    CHECK_130 -->|"Yes"| ADD_103_110_121
    CHECK_130 -->|"No"| DONE
    ADD_103_110_121 --> DONE
```

### Architecture Table

| Compute Capability | Architecture | CUDA Requirement | Example GPUs |
|-------------------|--------------|------------------|--------------|
| sm_53 | Maxwell | ≤ 12.9 | GTX 900 series |
| sm_62 | Pascal | ≤ 12.9 | Jetson TX2 |
| sm_70 | Volta | ≤ 12.9 | V100 |
| sm_72 | Volta | ≤ 12.9 | Xavier |
| sm_75 | Turing | All versions | RTX 20 series, T4 |
| sm_80 | Ampere | All versions | A100, RTX 30 series |
| sm_87 | Ampere | All versions | Jetson Orin |
| sm_90 | Hopper | ≥ 11.8 | H100 |
| sm_100, sm_120 | Blackwell | ≥ 12.8 | Future GPUs |
| sm_103, sm_110, sm_121 | Next-gen | ≥ 13.0 | Future GPUs |

**Sources:** [setup.py:175-204]()

---

## Compiler Flags Configuration

The build system configures different compiler flags for C++ and CUDA/HIP compilation.

### CUDA Compilation Flags

| Category | Flags | Purpose |
|----------|-------|---------|
| Optimization | `-O3`, `--use_fast_math` | Maximum performance optimization |
| C++ Standard | `-std=c++17` | Enable C++17 features |
| Threading | `--threads 4` | Parallel compilation (added by `append_nvcc_threads()`) |
| Half Precision | `-U__CUDA_NO_HALF_OPERATORS__`, etc. | Enable FP16 operations |
| BFloat16 | `-U__CUDA_NO_BFLOAT16_OPERATORS__`, etc. | Enable BF16 operations |
| Extended Syntax | `--expt-relaxed-constexpr`, `--expt-extended-lambda` | Enable modern C++ features in device code |
| Debugging | `--ptxas-options=-v`, `-lineinfo` | PTX assembly verbosity and line info for profiling |

**Sources:** [setup.py:228-248](), [setup.py:125-126]()

### HIP/ROCm Compilation Flags

For AMD ROCm builds, the architecture targeting is controlled by the `HIP_ARCHITECTURES` environment variable, defaulting to `native`.

| Category | Flags | Purpose |
|----------|-------|---------|
| Optimization | `-O3` | Maximum performance |
| Denormals | `-fgpu-flush-denormals-to-zero` | Performance optimization |
| Build Flag | `-DBUILD_PYTHON_PACKAGE` | Compilation mode indicator |

**Sources:** [setup.py:215-226](), [setup.py:161]()

---

## ROCm 6.0 Support and Patching

When building for ROCm 6.0, the package requires a manual patch to the ROCm headers to fix inline definitions of BFloat16 conversion functions.

### ROCm Patch (rocm6_0.patch)

The patch `rocm_patch/rocm6_0.patch` modifies `/opt/rocm/include/hip/amd_detail/amd_hip_bf16.h` to add `static inline` qualifiers to several intrinsic functions:
- `__float2bfloat16`
- `__bfloat1622float2`
- `__double2bfloat16`
- `__float22bfloat162_rn`
- `__high2float`
- `__low2float`

**Sources:** [rocm_patch/rocm6_0.patch:1-57](), [setup.py:154-159]()

---

## ABI Compatibility Handling

The build system manages C++11 ABI compatibility to ensure the compiled extension works with different PyTorch distributions, specifically NVIDIA NGC containers.

### ABI Selection Mechanism

PyTorch's `cpp_extension` module automatically sets the compiler flag `-D_GLIBCXX_USE_CXX11_ABI` to match `torch._C._GLIBCXX_USE_CXX11_ABI`. The `MAMBA_FORCE_CXX11_ABI` environment variable can override this.

**Sources:** [setup.py:44](), [setup.py:207-211]()

### Wheel Naming Convention

The ABI setting and CUDA version are encoded in the wheel filename:
```
mamba_ssm-{version}+cu{CUDA_VER}torch{TORCH_VER}cxx11abi{ABI_VAL}
```
Example: `mamba_ssm-2.2.4+cu118torch2.4cxx11abiTRUE-cp310-cp310-linux_x86_64.whl`

**Sources:** [setup.py:317-323]()

---

## Build Control Environment Variables

| Variable | Values | Purpose |
|----------|--------|---------|
| `MAMBA_FORCE_BUILD` | TRUE/FALSE | Force fresh build, skip wheel cache |
| `MAMBA_SKIP_CUDA_BUILD` | TRUE/FALSE | Skip extension compilation (sdist only) |
| `MAMBA_FORCE_CXX11_ABI` | TRUE/FALSE | Force C++11 ABI regardless of PyTorch |
| `MAX_JOBS` | Integer | Limit parallel compilation jobs (prevents OOM) |
| `HIP_ARCHITECTURES` | GPU arch | Target specific AMD GPU architecture |

**Sources:** [setup.py:41-44](), [setup.py:275-279]()

---

## Multi-Precision Support

The extension compiles separate implementations for three floating-point precisions. The backward passes further distinguish between Real and Complex variants.

| Precision | Forward Source | Backward (Real) | Backward (Complex) |
|-----------|---------------|-----------------|-------------------|
| FP32 | `selective_scan_fwd_fp32.cu` | `..._bwd_fp32_real.cu` | `..._bwd_fp32_complex.cu` |
| FP16 | `selective_scan_fwd_fp16.cu` | `..._bwd_fp16_real.cu` | `..._bwd_fp16_complex.cu` |
| BF16 | `selective_scan_fwd_bf16.cu` | `..._bwd_bf16_real.cu` | `..._bwd_bf16_complex.cu` |

**Sources:** [setup.py:253-264]()

---

# Page: Wheel Distribution Strategy

# Wheel Distribution Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build.sh](.github/scripts/build.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the pre-built wheel caching and distribution mechanism implemented in the Mamba SSM package. The system optimizes installation time by attempting to download compatible pre-compiled wheels from GitHub Releases before falling back to source compilation. This strategy is critical because compiling CUDA extensions is time-consuming and resource-intensive, often exceeding 20 minutes on standard runners.

For information about the build matrix that generates these wheels, see [Build Matrix Strategy](#7.2). For details on the publication process, see [Release and Publication](#7.4). For extension compilation details, see [Extension Building Process](#6.2).

---

## Distribution Architecture Overview

The Mamba SSM package uses a dual-channel distribution strategy to balance storage constraints with installation performance:

### Distribution Flow Diagram
Title: Mamba Wheel Resolution and Fallback Logic
```mermaid
graph TB
    USER["User: pip install mamba-ssm"]
    PIP["pip/setuptools"]
    
    PYPI["PyPI<br/>Source distribution only<br/>mamba_ssm-*.tar.gz"]
    
    SETUP["setup.py<br/>CachedWheelsCommand"]
    
    CHECK["get_wheel_url()<br/>Construct wheel filename"]
    
    CACHE_TRY["Try download from<br/>BASE_WHEEL_URL"]
    
    GH_RELEASES["GitHub Releases<br/>v{version}<br/>~170 pre-built wheels"]
    
    BUILD["Compile from source<br/>CUDAExtension build<br/>5-30 minutes"]
    
    INSTALL["Install wheel<br/>mamba_ssm package"]
    
    USER --> PIP
    PIP --> PYPI
    PYPI --> SETUP
    
    SETUP --> CHECK
    CHECK --> CACHE_TRY
    
    CACHE_TRY -->|"HTTP 200"| GH_RELEASES
    GH_RELEASES --> INSTALL
    
    CACHE_TRY -->|"HTTP 404"| BUILD
    BUILD --> INSTALL
    
    INSTALL --> USER
```

**Distribution Flow**: When a user runs `pip install mamba-ssm`, pip downloads the source distribution from PyPI. During wheel building, the custom `CachedWheelsCommand` [setup.py:327-333]() class intercepts the build process and attempts to download a pre-built wheel from GitHub Releases. If found, the download is used directly; otherwise, compilation proceeds from source.

Sources: [setup.py:1-403](), [setup.py:327-360]()

---

## Wheel Naming Convention

Pre-built wheels use a version-stamped naming scheme that encodes all compatibility parameters to ensure precise matching between the user's environment and the binary artifact.

### Naming Pattern
[setup.py:320]() and [.github/scripts/build.sh:23-25]() define the structure:
```
{package}-{version}+{compute}{gpu_version}torch{torch_version}cxx11abi{abi}-{python}-{python}-{platform}.whl
```

### Component Breakdown

| Component | Description | Example Values | Source |
|-----------|-------------|----------------|--------|
| `package` | Package name | `mamba_ssm` | [setup.py:35]() |
| `version` | Package version | `2.2.6.post3` | [setup.py:271-279]() |
| `compute` | GPU platform | `cu` (CUDA), `hip` (AMD ROCm) | [setup.py:291](), [setup.py:307]() |
| `gpu_version` | CUDA/HIP major version | `11`, `12`, `13` (CUDA) or `60` (ROCm 6.0) | [setup.py:294-304]() |
| `torch_version` | PyTorch version | `2.4`, `2.5`, `2.10.0` | [setup.py:311-318]() |
| `cxx11abi` | C++11 ABI flag | `TRUE`, `FALSE` | [setup.py:319]() |
| `python` | Python version tag | `cp310`, `cp311`, `cp312` | [setup.py:286-288]() |
| `platform` | OS/architecture | `linux_x86_64`, `win_amd64` | [setup.py:47-59]() |

### Example Wheel Names
- `mamba_ssm-2.2.6.post3+cu11torch2.5cxx11abiFALSE-cp310-cp310-linux_x86_64.whl`
- `mamba_ssm-2.2.6.post3+cu12torch2.10cxx11abiTRUE-cp312-cp312-linux_x86_64.whl`

Sources: [setup.py:282-324](), [.github/scripts/build.sh:23-25]()

---

## Wheel URL Construction

The `get_wheel_url()` function dynamically constructs the download URL based on the current environment:

### Environment Mapping Logic
Title: get_wheel_url Environment Extraction
```mermaid
graph TB
    START["get_wheel_url()"]
    
    DETECT_GPU["Detect GPU platform<br/>HIP_BUILD = bool(torch.version.hip)"]
    
    GPU_VER_CUDA["CUDA Version Detection<br/>torch.version.cuda<br/>Map to 11.8, 12.3, or 13.0"]
    
    GPU_VER_HIP["HIP Version Detection<br/>get_torch_hip_version()<br/>Extract major+minor"]
    
    PYTHON_VER["Python Version<br/>sys.version_info<br/>Format: cp{major}{minor}"]
    
    TORCH_VER["PyTorch Version<br/>torch.__version__<br/>or NVIDIA_PYTORCH_VERSION"]
    
    PLATFORM["Platform Detection<br/>get_platform()<br/>linux_x86_64, etc."]
    
    ABI["C++11 ABI<br/>torch._C._GLIBCXX_USE_CXX11_ABI"]
    
    PKG_VER["Package Version<br/>get_package_version()<br/>From __init__.py"]
    
    CONSTRUCT["Construct filename<br/>{pkg}-{ver}+{gpu}{torch}..."]
    
    URL["Format URL<br/>BASE_WHEEL_URL<br/>+ tag + filename"]
    
    RETURN["Return wheel_url,<br/>wheel_filename"]
    
    START --> DETECT_GPU
    DETECT_GPU -->|"HIP"| GPU_VER_HIP
    DETECT_GPU -->|"CUDA"| GPU_VER_CUDA
    
    GPU_VER_CUDA --> PYTHON_VER
    GPU_VER_HIP --> PYTHON_VER
    
    PYTHON_VER --> TORCH_VER
    TORCH_VER --> PLATFORM
    PLATFORM --> ABI
    ABI --> PKG_VER
    PKG_VER --> CONSTRUCT
    CONSTRUCT --> URL
    URL --> RETURN
```

### Key Implementation Details

#### CUDA Version Normalization
To simplify the build matrix, minor CUDA versions are normalized [setup.py:294-304]():
- CUDA 11.x -> `11.8`
- CUDA 12.x -> `12.3`
- CUDA 13.x -> `13.0`

#### NGC Container Detection
If the environment is an NVIDIA NGC container, the system uses the `NVIDIA_PYTORCH_VERSION` environment variable instead of the parsed PyTorch version [setup.py:313-316]().

#### Base URL Pattern
The base URL is hardcoded to the project's GitHub releases [setup.py:37]():
`BASE_WHEEL_URL = "https://github.com/state-spaces/mamba/releases/download/{tag_name}/{wheel_name}"`

Sources: [setup.py:282-324](), [setup.py:37](), [setup.py:133]()

---

## CachedWheelsCommand Implementation

The `CachedWheelsCommand` class extends setuptools' `bdist_wheel` to implement the download-before-build optimization:

### Command Lifecycle
Title: CachedWheelsCommand Execution Flow
```mermaid
graph TB
    PIP_WHEEL["pip install mamba-ssm<br/>or pip wheel ."]
    
    BDIST["setuptools invokes<br/>bdist_wheel command"]
    
    CACHED["CachedWheelsCommand.run()"]
    
    FORCE_CHECK{"FORCE_BUILD<br/>environment variable?"}
    
    GET_URL["get_wheel_url()<br/>Construct download URL"]
    
    DOWNLOAD["urllib.request.urlretrieve()<br/>Download wheel file"]
    
    HTTP_CHECK{"HTTP Response?"}
    
    MKDIR["Create dist_dir<br/>if not exists"]
    
    GET_TAG["self.get_tag()<br/>impl, abi, platform tags"]
    
    MOVE["shutil.move()<br/>wheel to dist_dir"]
    
    BUILD["super().run()<br/>Standard wheel build<br/>Compile CUDA extensions"]
    
    DONE["Wheel available<br/>in dist/ directory"]
    
    PIP_WHEEL --> BDIST
    BDIST --> CACHED
    
    CACHED --> FORCE_CHECK
    FORCE_CHECK -->|"TRUE"| BUILD
    FORCE_CHECK -->|"FALSE"| GET_URL
    
    GET_URL --> DOWNLOAD
    DOWNLOAD --> HTTP_CHECK
    
    HTTP_CHECK -->|"200 OK"| MKDIR
    MKDIR --> GET_TAG
    GET_TAG --> MOVE
    MOVE --> DONE
    
    HTTP_CHECK -->|"404 Not Found"| BUILD
    BUILD --> DONE
```

**Force Build Bypass**: The `MAMBA_FORCE_BUILD` environment variable [setup.py:41]() allows users to skip the cache check and force compilation from source [setup.py:335-337](). This is used in the CI build script [.github/scripts/build.sh:15]() to ensure the actual build occurs.

Sources: [setup.py:327-360](), [setup.py:41](), [.github/scripts/build.sh:15]()

---

## Environment Variables

The wheel distribution system respects several environment variables for controlling behavior:

| Variable | Values | Purpose | Source |
|----------|--------|---------|--------|
| `MAMBA_FORCE_BUILD` | `"TRUE"` / `"FALSE"` | Skip cache check, always build from source | [setup.py:41]() |
| `MAMBA_SKIP_CUDA_BUILD` | `"TRUE"` / `"FALSE"` | Skip CUDA compilation entirely (for sdist) | [setup.py:42]() |
| `MAMBA_FORCE_CXX11_ABI` | `"TRUE"` / `"FALSE"` | Force C++11 ABI regardless of PyTorch setting | [setup.py:44]() |
| `MAMBA_LOCAL_VERSION` | String | Append local version suffix to package version | [setup.py:275-279]() |
| `MAX_JOBS` | Integer | Limit parallel compiler processes (default 2 in CI) | [.github/scripts/build.sh:14]() |

Sources: [setup.py:39-45](), [setup.py:271-279](), [.github/scripts/build.sh:14-16]()

---

## Release Distribution Channels

The package uses two distribution channels with distinct purposes:

### Channel Architecture
Title: Binary vs Source Distribution Channels
```mermaid
graph TB
    subgraph "Build Process"
        BUILD_MATRIX["Build Matrix<br/>~160 standard configs<br/>+ ~7 NGC configs"]
        
        COMPILE["Compile wheels<br/>CUDAExtension build<br/>for each config"]
    end
    
    subgraph "GitHub Releases"
        GH_RELEASE["GitHub Release<br/>Tag: v{version}"]
        
        BIN_WHEELS["Binary Wheels<br/>~170 .whl files<br/>All Python/CUDA/PyTorch<br/>combinations"]
        
        WHEEL_INSTALL["pip install downloads<br/>from GitHub during<br/>CachedWheelsCommand"]
    end
    
    subgraph "PyPI"
        SDIST["Source Distribution<br/>mamba_ssm-{ver}.tar.gz<br/>CUDA build skipped"]
        
        SDIST_INSTALL["pip install triggers<br/>source build if no<br/>cached wheel found"]
    end
    
    BUILD_MATRIX --> COMPILE
    COMPILE --> BIN_WHEELS
    BIN_WHEELS --> GH_RELEASE
    
    COMPILE --> SDIST
    SDIST --> GH_RELEASE
    
    GH_RELEASE --> WHEEL_INSTALL
    SDIST --> SDIST_INSTALL
    
    WHEEL_INSTALL --> USER["User Installation"]
    SDIST_INSTALL --> USER
```

**PyPI (Source Distribution)**: The source distribution (`.tar.gz`) is published to PyPI with `MAMBA_SKIP_CUDA_BUILD: "TRUE"` set during the build process to avoid including massive binary artifacts in the sdist.

Sources: [setup.py:42](), [.github/workflows/build.yml:1-48]()

---

## NGC Container Support

The system includes special handling for NVIDIA NGC PyTorch containers, which use specific PyTorch versions and C++11 ABI settings.

### NGC Logic Implementation
- **Detection**: The build script [.github/scripts/build.sh:16]() sets `MAMBA_FORCE_CXX11_ABI` based on the environment.
- **Naming**: The wheel name is modified to include the CUDA version and PyTorch version as a local version string (e.g., `+cu124torch2.10cxx11abiTRUE`) [.github/scripts/build.sh:23-25]().
- **Matrix**: The build matrix in [.github/workflows/build.yml:43-45]() specifically targets versions common in NGC containers (e.g., CUDA 12.9.1, PyTorch 2.10.0).

Sources: [.github/scripts/build.sh:23-25](), [.github/workflows/build.yml:43-45](), [setup.py:313-316]()

---

## Summary

The Mamba SSM wheel distribution strategy optimizes installation performance through:

1. **Pre-built Wheel Caching**: The `CachedWheelsCommand` class intercepts wheel builds and downloads compatible pre-built wheels from GitHub Releases [setup.py:327-360]().
2. **Version-Stamped Naming**: Wheels encode all compatibility parameters in their filenames to prevent ABI mismatches [setup.py:320]().
3. **Dynamic URL Construction**: The `get_wheel_url()` function inspects the environment to find the best binary match [setup.py:282-324]().
4. **Graceful Fallback**: If no cached wheel exists or `MAMBA_FORCE_BUILD` is set, compilation proceeds automatically from source [setup.py:335-360]().

Sources: [setup.py:1-403](), [.github/scripts/build.sh:1-29](), [.github/workflows/build.yml:1-48]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_for_ngc_images.sh](.github/scripts/check_for_ngc_images.sh)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



This page provides a comprehensive overview of the automated build, test, and release infrastructure for the Mamba SSM package. The CI/CD system builds binary wheels for 160+ configuration combinations and supports both standard GitHub Actions runners and NVIDIA NGC container environments.

## Overview

The CI/CD system is triggered automatically when a Git tag matching pattern `v*` is pushed to the repository [.github/workflows/publish.yaml:10-13](). The pipeline consists of five main jobs defined in [.github/workflows/publish.yaml:15-152]():

| Job | Purpose | Outputs |
|-----|---------|---------|
| `setup_release` | Creates a new GitHub release with generated notes | `release-version` [.github/workflows/publish.yaml:16-31]() |
| `build_wheels` | Builds standard configuration wheels via `_build.yml` | Binary wheel artifacts [.github/workflows/publish.yaml:33-90]() |
| `check_for_ngc_images` | Discovers recent NVIDIA NGC container images | `images` (JSON array) [.github/workflows/publish.yaml:91-104]() |
| `build_ngc_wheels` | Builds wheels in NGC containers via `_build_in_container.yml` | Container-optimized wheels [.github/workflows/publish.yaml:105-119]() |
| `publish_package` | Builds and publishes source distribution (sdist) to PyPI | sdist on PyPI [.github/workflows/publish.yaml:120-152]() |

The system uses a reusable workflow pattern where `_build.yml` and `_build_in_container.yml` templates are called by `publish.yaml` with different matrix configurations.

### CI/CD Pipeline Flow

```mermaid
flowchart TD
    TagCreated["Git Tag Created (v*)"] -->|"on: push tags"| PublishWorkflow["publish.yaml"]
    
    PublishWorkflow --> SetupRelease["setup_release<br>(gh release create)"]
    PublishWorkflow --> CheckNGC["check_for_ngc_images<br>(check_for_ngc_images.sh)"]
    
    SetupRelease --> BuildWheels["build_wheels<br>(calls _build.yml)"]
    SetupRelease --> BuildNGCWheels["build_ngc_wheels<br>(calls _build_in_container.yml)"]
    CheckNGC --> BuildNGCWheels
    
    BuildWheels -->|"Matrix: 160+ configs"| StandardBuild["Standard Build<br>(ubuntu-22.04)"]
    BuildNGCWheels -->|"Matrix: ~7 NGC images"| ContainerBuild["NGC Container Build<br>(nvcr.io/nvidia/pytorch)"]
    
    StandardBuild -->|"build.sh"| WheelArtifacts["Binary Wheels"]
    ContainerBuild -->|"build.sh in container"| WheelArtifacts
    
    WheelArtifacts -->|"upload-release-asset@v1"| GitHubRelease["GitHub Releases"]
    
    BuildWheels --> PublishPackage["publish_package"]
    PublishPackage -->|"setup.py sdist"| SourceDist["Source Distribution"]
    SourceDist -->|"twine upload"| PyPI["PyPI Repository"]
```

Sources:
- [.github/workflows/publish.yaml:10-152]()

## Build Matrix Strategy

The `build_wheels` job uses a matrix strategy defined in [.github/workflows/publish.yaml:37-80]() to cover a vast array of environment combinations:

| Dimension | Values |
|-----------|--------|
| `os` | `ubuntu-22.04`, `ubuntu-22.04-arm` [.github/workflows/publish.yaml:42]() |
| `python-version` | `3.10`, `3.11`, `3.12`, `3.13` [.github/workflows/publish.yaml:43]() |
| `torch-version` | `2.6.0`, `2.7.1`, `2.8.0`, `2.9.1`, `2.10.0` [.github/workflows/publish.yaml:44]() |
| `cuda-version` | `11.8.0`, `12.9.1`, `13.0.1` [.github/workflows/publish.yaml:45]() |
| `cxx11_abi` | `FALSE`, `TRUE` [.github/workflows/publish.yaml:50]() |

The matrix includes complex exclusion logic to handle version incompatibilities (e.g., CUDA 11.8 not supported by PyTorch 2.8+) [.github/workflows/publish.yaml:51-80](). For more details, see [Build Matrix Strategy](#7.2).

## Reusable Workflow Architecture

The CI/CD system utilizes reusable workflow templates to maintain consistency across different build environments.

### _build.yml: Standard Builds
This template [.github/workflows/_build.yml:1-170]() handles the environment setup on standard GitHub runners. It dynamically determines the correct PyTorch wheel URL based on the requested CUDA version [.github/workflows/_build.yml:104-114]() and manages system resources like swap space [.github/workflows/_build.yml:77-82](). For more details, see [Build Workflow Architecture](#7.1).

### _build_in_container.yml: NGC Container Builds
This template manages builds within NVIDIA's PyTorch containers. It is triggered by the `build_ngc_wheels` job [.github/workflows/publish.yaml:113]().

### Workflow Association Diagram

```mermaid
flowchart LR
    subgraph "publish.yaml (Main Orchestrator)"
        Job1["build_wheels"]
        Job2["build_ngc_wheels"]
    end

    subgraph "Reusable Templates"
        Template1["_build.yml<br>(Standard Runner)"]
        Template2["_build_in_container.yml<br>(Docker Container)"]
    end

    Job1 -->|"uses"| Template1
    Job2 -->|"uses"| Template2

    Template1 --> Script["build.sh"]
    Template2 --> Script
```

Sources:
- [.github/workflows/publish.yaml:81]()
- [.github/workflows/publish.yaml:113]()
- [.github/workflows/_build.yml:1-170]()

## NGC Container Builds

The CI/CD pipeline includes specialized builds for NVIDIA NGC PyTorch container images. This ensures compatibility with NVIDIA's optimized ecosystem, which often uses the C++11 ABI.

### Dynamic NGC Image Discovery
The script `.github/scripts/check_for_ngc_images.sh` [.github/scripts/check_for_ngc_images.sh:1-65]() iterates through the last 7 months to find valid `nvcr.io/nvidia/pytorch` tags using `docker manifest inspect` [.github/scripts/check_for_ngc_images.sh:30](). These are passed as a JSON array to the build matrix [.github/workflows/publish.yaml:103](). For more details, see [NGC Container Builds](#7.3).

## Release and Publication

The final stage of the pipeline handles the distribution of artifacts.

- **GitHub Releases**: Binary wheels are uploaded as release assets using `actions/upload-release-asset@v1` [.github/workflows/_build.yml:162-169]().
- **PyPI Publication**: The `publish_package` job builds a source distribution (`sdist`) [.github/workflows/publish.yaml:144]() and uploads it to PyPI using `twine` [.github/workflows/publish.yaml:151](). To avoid compilation during sdist generation, `MAMBA_SKIP_CUDA_BUILD` is set to `TRUE` [.github/workflows/publish.yaml:142]().

For more details, see [Release and Publication](#7.4).

## Build Scripts and Optimization

The actual build execution is encapsulated in shell scripts to ensure reproducibility across local and CI environments.

- **build.sh**: The primary entry point for wheel generation, invoked by workflows [.github/workflows/_build.yml:140]().
- **Resource Management**: Workflows include steps to free up disk space by removing unnecessary tools like `.NET` and `CodeQL` [.github/workflows/_build.yml:73-75]() and setting up 10GB of swap space [.github/workflows/_build.yml:81]().
- **Version Pinning**: The build environment explicitly pins `setuptools==68.0.0` and `typing-extensions==4.12.2` to avoid compatibility issues with newer Python versions like 3.12 and 3.13 [.github/workflows/_build.yml:99-102]().

For more details, see [Build Scripts and Optimization](#7.5).

Sources:
- [.github/workflows/publish.yaml:140-152]()
- [.github/workflows/_build.yml:68-102]()
- [.github/scripts/check_for_ngc_images.sh:1-65]()

---

# Page: Build Workflow Architecture

# Build Workflow Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test.sh](.github/scripts/test.sh)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/_build_in_container.yml](.github/workflows/_build_in_container.yml)
- [.github/workflows/build_in_container.yml](.github/workflows/build_in_container.yml)

</details>



## Purpose and Scope

This document describes the GitHub Actions workflow architecture for building `mamba_ssm` wheels. It covers the reusable workflow pattern, the distinction between standard builds and container-based builds, workflow triggers, and how workflows orchestrate the build process. For details on the build matrix configurations, see [Build Matrix Strategy](7.2). For NGC container specifics, see [NGC Container Builds](7.3). For release automation, see [Release and Publication](7.4). For build script implementation, see [Build Scripts and Optimization](7.5).

## Workflow Design Pattern

The build system uses GitHub Actions' **reusable workflow** pattern to avoid code duplication across the extensive wheel configuration matrix. The architecture separates:

- **Template workflows** (prefixed with `_`): Define the actual build steps but are designed to be called by other workflows via `workflow_call`.
- **Public workflows**: Accept user inputs or respond to triggers, then invoke templates with specific parameters.

This pattern enables a single build definition to be reused across standard builds (Python/PyTorch/CUDA/ABI combinations) and NGC container builds (NVIDIA-provided containers).

```mermaid
graph TB
    subgraph "Triggers"
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        PUSH["push<br/>Tags/Branches"]
    end
    
    subgraph "Public Entry Points"
        BUILD_PUB["build_in_container.yml<br/>Container Build Entry"]
    end
    
    subgraph "Reusable Templates"
        BUILD_TMPL["_build.yml<br/>Standard execution template"]
        CONTAINER_TMPL["_build_in_container.yml<br/>Container execution template"]
    end
    
    subgraph "Build Execution Space"
        BUILD_SH["build-scripts/.github/scripts/build.sh"]
        TEST_SH["build-scripts/.github/scripts/test.sh"]
    end
    
    MANUAL --> BUILD_PUB
    PUSH --> BUILD_PUB
    
    BUILD_PUB -->|"workflow_call"| CONTAINER_TMPL
    
    BUILD_TMPL --> BUILD_SH
    CONTAINER_TMPL --> BUILD_SH
    CONTAINER_TMPL --> TEST_SH
```

**Diagram: Reusable Workflow Invocation Pattern**

Sources: [.github/workflows/_build.yml:1-5](), [.github/workflows/_build_in_container.yml:1-5](), [.github/workflows/build_in_container.yml:1-5]()

## Reusable Workflow Templates

### Standard Build Template: `_build.yml`

The standard build template [.github/workflows/_build.yml]() performs builds directly on GitHub-hosted runners with custom CUDA/PyTorch installations. It accepts several required inputs to define the build environment.

| Input | Type | Description |
|-------|------|-------------|
| `runs-on` | string | GitHub runner specification (e.g., `ubuntu-22.04`) |
| `python-version` | string | Python version (e.g., `3.10`, `3.13`) |
| `cuda-version` | string | CUDA version (e.g., `12.1.0`) |
| `torch-version` | string | PyTorch version (e.g., `2.5.1`) |
| `cxx11_abi` | string | C++11 ABI flag (`TRUE` or `FALSE`) |

**Key Steps:**

1. **Source Checkout** [.github/workflows/_build.yml:45-54](): Checks out the main repository and the build scripts repository.
2. **Environment Variable Setup** [.github/workflows/_build.yml:61-66](): Normalizes version strings into matrix variables used by the build script (e.g., `MATRIX_CUDA_VERSION`, `WHEEL_CUDA_VERSION`).
3. **Resource Management** [.github/workflows/_build.yml:68-81](): Frees disk space on Linux runners and sets up a 10GB swap file to handle heavy compilation.
4. **CUDA Installation** [.github/workflows/_build.yml:83-93](): Installs the specific CUDA toolkit version using the `Jimver/cuda-toolkit` action.
5. **PyTorch Installation** [.github/workflows/_build.yml:95-130](): Installs PyTorch with logic to select the highest compatible CUDA wheel (e.g., choosing `cu124` for a `12.6` system). It also handles specialized dependencies like `typing-extensions` and `setuptools` pinning [.github/workflows/_build.yml:99-102]().
6. **Build Execution** [.github/workflows/_build.yml:132-145](): Invokes the `build.sh` script and captures the exit code.

Sources: [.github/workflows/_build.yml:41-145]()

### Container Build Template: `_build_in_container.yml`

The container build template [.github/workflows/_build_in_container.yml]() builds wheels inside NVIDIA NGC containers, which come pre-configured with optimized CUDA and PyTorch stacks.

**Key Steps:**

1. **Maximize Build Space** [.github/workflows/_build_in_container.yml:33-60](): Moves Docker/Containerd directories to the workspace to utilize expanded disk space provided by `easimon/maximize-build-space`.
2. **Container Pull** [.github/workflows/_build_in_container.yml:77-78](): Downloads the specified `container-image`.
3. **Environment Detection** [.github/workflows/_build_in_container.yml:80-103](): Runs a discovery script inside the container to extract `CUDA_VERSION`, `NVIDIA_PYTORCH_VERSION`, and `CXX11_ABI` settings directly from the container's environment.
4. **Build Execution** [.github/workflows/_build_in_container.yml:105-125](): Runs `build.sh` inside the container using `docker run`. It passes host environment variables (like `WHEEL_CUDA_VERSION`) into the container.
5. **Wheel Testing** [.github/workflows/_build_in_container.yml:127-136](): Executes `test.sh` inside the container to verify the built wheel.

Sources: [.github/workflows/_build_in_container.yml:29-136]()

## Public-Facing Workflows

### Container Build Workflow: `build_in_container.yml`

This is the primary entry point for containerized builds [.github/workflows/build_in_container.yml](). It orchestrates the discovery of images and triggers the template.

**Workflow Logic:**
1. **Version Resolution** [.github/workflows/build_in_container.yml:30-46](): Determines the target version from either manual input or the latest git tag.
2. **NGC Image Discovery** [.github/workflows/build_in_container.yml:48-61](): Runs `check_for_ngc_images.sh` to find available NVIDIA PyTorch images.
3. **Template Invocation** [.github/workflows/build_in_container.yml:62-74](): Calls `_build_in_container.yml` using a strategy matrix derived from the discovered images.

```mermaid
graph LR
    subgraph "build_in_container.yml (Entry)"
        GET_VER["get_version job"]
        CHECK_NGC["check_for_ngc_images job"]
        BUILD_WHEELS["build-wheels job"]
    end
    
    subgraph "Execution"
        TEMPLATE["_build_in_container.yml"]
    end
    
    GET_VER --> BUILD_WHEELS
    CHECK_NGC -->|"JSON Image List"| BUILD_WHEELS
    BUILD_WHEELS -->|"strategy: matrix"| TEMPLATE
```

**Diagram: Container Build Orchestration**

Sources: [.github/workflows/build_in_container.yml:30-74]()

## Shell Configuration and Reliability

Both templates enforce strict shell settings to ensure build reliability [.github/workflows/_build.yml:36-38](), [.github/workflows/_build_in_container.yml:24-26]():

```yaml
defaults:
  run:
    shell: bash -x -e -u -o pipefail {0}
```

- `-x`: Prints every command (trace) for debugging.
- `-e`: Exits immediately if a command fails.
- `-u`: Errors if an undefined variable is referenced.
- `pipefail`: Ensures that if any command in a pipeline fails, the whole pipeline fails.

## Wheel Testing and Release

### Verification
The `test.sh` script is the standard verification gate [.github/scripts/test.sh](). It performs a clean installation of the newly built wheel and verifies the package can be imported:
```bash
pip install dist/*.whl
python -c "import mamba_ssm; print(mamba_ssm.__version__)"
```

### Release Publication
If `upload-to-release` is enabled, the workflows use `actions/upload-release-asset@v1` to attach the resulting wheel to a GitHub Release [.github/workflows/_build.yml:159-170](), [.github/workflows/_build_in_container.yml:150-161](). This requires a valid `release-version` tag to locate the correct upload URL.

Sources: [.github/scripts/test.sh](), [.github/workflows/_build.yml:147-170](), [.github/workflows/_build_in_container.yml:138-161]()

---

# Page: Build Matrix Strategy

# Build Matrix Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_for_ngc_images.sh](.github/scripts/check_for_ngc_images.sh)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



## Purpose and Scope

This document details the build matrix strategy used to generate pre-compiled binary wheels for the Mamba package across a wide array of environment configurations. The strategy manages over 160 potential combinations of Python, PyTorch, CUDA, and CPU architectures (x86_64 and aarch64), including specific ABI compatibility variants.

The matrix logic is primarily defined in the `publish.yaml` workflow, which acts as the orchestrator, while the execution logic resides in the reusable `_build.yml` and `_build_in_container.yml` templates.

## Matrix Dimensions

The build matrix spans five primary dimensions to ensure broad compatibility across the deep learning ecosystem:

| Dimension | Values | Count | Purpose |
|-----------|--------|-------|---------|
| **OS/Arch** | `ubuntu-22.04`, `ubuntu-22.04-arm` | 2 | Support for standard x86 and ARM64 (Grace/Hopper) |
| **Python** | `3.10`, `3.11`, `3.12`, `3.13` | 4 | Support for modern Python releases |
| **PyTorch** | `2.6.0`, `2.7.1`, `2.8.0`, `2.9.1`, `2.10.0` | 5 | Match user PyTorch installations |
| **CUDA** | `11.8.0`, `12.9.1`, `13.0.1` | 3 | Support for legacy (11.x) and cutting-edge (13.x) |
| **C++11 ABI**| `FALSE`, `TRUE` | 2 | Compatibility with standard wheels vs. NGC containers |

**Theoretical Total**: 2 × 4 × 5 × 3 × 2 = 240 combinations (before exclusion logic).

**Sources**: [.github/workflows/publish.yaml:39-50]()

## Matrix Definition and Data Flow

The `publish.yaml` workflow defines the matrix and forwards parameters to the specialized build templates.

```mermaid
graph TD
    subgraph "publish.yaml [Orchestrator]"
        M_DEF["Matrix Definition<br/>(os, python, torch, cuda, abi)"]
        M_EXC["Exclusion Logic<br/>(Filter unsupported combos)"]
    end

    subgraph "Reusable Workflows"
        W_STD["_build.yml<br/>(Standard Host Build)"]
        W_NGC["_build_in_container.yml<br/>(NGC Container Build)"]
    end

    M_DEF --> M_EXC
    M_EXC -- "matrix.os == ubuntu-22.04*" --> W_STD
    
    subgraph "check_for_ngc_images.sh"
        SH_NGC["Scan nvcr.io/nvidia/pytorch"]
    end
    
    SH_NGC --> W_NGC

    W_STD --> B_SCRIPT["build.sh"]
    W_NGC --> B_SCRIPT
```
**Build Strategy Data Flow**

**Sources**: [.github/workflows/publish.yaml:37-81](), [.github/workflows/publish.yaml:105-113]()

### Parameter Forwarding
The matrix values are mapped to workflow inputs for `_build.yml`:
* `runs-on`: `${{ matrix.os }}` [line 83]()
* `python-version`: `${{ matrix.python-version }}` [line 84]()
* `cuda-version`: `${{ matrix.cuda-version }}` [line 85]()
* `torch-version`: `${{ matrix.torch-version }}` [line 86]()
* `cxx11_abi`: `${{ matrix.cxx11_abi }}` [line 87]()

## Exclusion Logic

To maintain a valid build set, `publish.yaml` defines strict exclusion rules based on upstream compatibility between PyTorch and CUDA versions.

### CUDA Compatibility Rules
* **Legacy CUDA**: CUDA 11.8 is not supported by PyTorch 2.8.0 and above [.github/workflows/publish.yaml:52-58]().
* **Next-Gen CUDA**: CUDA 13.0 is only supported by PyTorch 2.9.0 and above [.github/workflows/publish.yaml:59-65]().

### Architecture & ABI Rules
* **ARM64 (aarch64)**:
    * PyTorch 2.6.0 does not provide aarch64 wheels in this CI context [.github/workflows/publish.yaml:67-68]().
    * PyTorch 2.7.1 combined with CUDA 11.8 is excluded for ARM64 [.github/workflows/publish.yaml:69-71]().
* **C++11 ABI**: PyTorch 2.7+ pip wheels use `CXX11_ABI=1` by default. Consequently, the `cxx11_abi: "FALSE"` variant is excluded for all versions from 2.7.1 to 2.10.0 to reduce redundant builds [.github/workflows/publish.yaml:72-80]().

## Dynamic NGC Container Discovery

While the standard matrix covers pip-installed PyTorch, Mamba also builds for NVIDIA NGC containers which use different versioning and internal ABI settings.

The script `.github/scripts/check_for_ngc_images.sh` performs the following:
1. Iterates through the last 7 months of NGC tags (e.g., `24.12-py3`) [.github/scripts/check_for_ngc_images.sh:15-21]().
2. Uses `docker manifest inspect` to verify the image exists on `nvcr.io` [.github/scripts/check_for_ngc_images.sh:30]().
3. Outputs a JSON array used as a dynamic matrix for the `build_ngc_wheels` job [.github/workflows/publish.yaml:100-103]().

**Sources**: [.github/scripts/check_for_ngc_images.sh:1-65](), [.github/workflows/publish.yaml:91-118]()

## Implementation in `_build.yml`

The `_build.yml` template transforms matrix inputs into a concrete build environment.

### Version Normalization
The workflow uses `awk` to normalize versions for environment variables used by the build scripts:
* `MATRIX_CUDA_VERSION`: e.g., "121" from "12.1.0" [.github/workflows/_build.yml:63]().
* `MATRIX_TORCH_VERSION`: e.g., "2.6" from "2.6.0" [.github/workflows/_build.yml:64]().

### PyTorch Wheel Selection Logic
Because PyTorch wheels are hosted on different sub-indices based on CUDA version, `_build.yml` includes a Python-based selector to find the highest available PyTorch wheel that does not exceed the system CUDA version:

```python
available = {
  '2.6': [118, 124, 126],
  '2.7': [118, 126, 128],
  '2.8': [126, 128, 129],
  '2.9': [126, 128, 130],
  '2.10': [126, 128, 130],
}[env['MATRIX_TORCH_VERSION']]
```
**Sources**: [.github/workflows/_build.yml:104-114]()

## ABI Strategy

The `cxx11_abi` dimension is critical for preventing `ImportError` due to undefined symbols (e.g., `_ZN3c105Error...`). 

```mermaid
graph LR
    subgraph "ABI Compatibility"
        A["matrix: cxx11_abi"] --> B["_build.yml input"]
        B --> C["Env: CXX11_ABI"]
        C --> D["setup.py / build.sh"]
        D --> E["Compiler Flag: -D_GLIBCXX_USE_CXX11_ABI"]
    end
```

* **Standard Wheels**: Typically built with `CXX11_ABI=FALSE` to match standard PyTorch pip wheels (pre-2.7).
* **NGC/Modern Wheels**: Built with `CXX11_ABI=TRUE` to match NVIDIA containers and newer PyTorch releases.

**Sources**: [.github/workflows/publish.yaml:46-50](), [.github/workflows/_build.yml:135]()

## Build Environment Optimization

To handle the resource-intensive CUDA compilation within GitHub Actions runners:
1. **Disk Space**: Unnecessary software (Dotnet, GHC, CodeQL) is removed to maximize space [.github/workflows/_build.yml:72-75]().
2. **Swap**: 10GB of swap space is configured to prevent OOM during parallel compilation [.github/workflows/_build.yml:81]().
3. **Fail-Fast**: Set to `false` in `publish.yaml` [.github/workflows/publish.yaml:38]() to ensure that a failure in one matrix cell (e.g., Python 3.10/CUDA 11.8) does not cancel the remaining 150+ builds.

**Sources**: [.github/workflows/_build.yml:68-81](), [.github/workflows/publish.yaml:38]()

---

# Page: NGC Container Builds

# NGC Container Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_for_ngc_images.sh](.github/scripts/check_for_ngc_images.sh)
- [.github/workflows/_build_in_container.yml](.github/workflows/_build_in_container.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



## Purpose and Scope

This document describes the specialized build process for creating Mamba wheels compatible with NVIDIA NGC (NVIDIA GPU Cloud) PyTorch containers. NGC containers come pre-configured with specific PyTorch, CUDA, and Python versions, and importantly, are compiled with C++11 ABI enabled. The NGC build system dynamically discovers available container images and builds wheels within those containers to ensure perfect compatibility across different hardware architectures (x86_64 and aarch64).

For information about the standard build matrix covering various Python/PyTorch/CUDA combinations, see [Build Matrix Strategy](7.2). For details about the overall workflow architecture, see [Build Workflow Architecture](7.1).

**Sources:** [.github/workflows/_build_in_container.yml:1-161](), [.github/workflows/publish.yaml:91-118]()

---

## NGC Container Ecosystem

NVIDIA NGC provides pre-built container images for deep learning frameworks. The `nvcr.io/nvidia/pytorch` images include:
- PyTorch compiled with CUDA support
- CUDA toolkit and cuDNN
- Python runtime
- C++11 ABI enabled (`torch._C._GLIBCXX_USE_CXX11_ABI == True`)

The Mamba build system targets these containers because:
1. **ABI Compatibility**: NGC containers use C++11 ABI, while standard PyTorch wheels often do not. Mixing ABIs leads to undefined symbol errors (e.g., `_ZN3c105ErrorC2ENS_14SourceLocationESs`). [[.github/workflows/publish.yaml:46-49]()]
2. **Pre-configured Environment**: All dependencies are already installed and compatible.
3. **Multi-Architecture Support**: Builds are performed on both `ubuntu-22.04` (x86) and `ubuntu-22.04-arm` (aarch64). [[.github/workflows/publish.yaml:111]()]

### NGC Image Naming Convention

NGC PyTorch images follow the pattern:
```
nvcr.io/nvidia/pytorch:YY.MM-py3
```
For example: `nvcr.io/nvidia/pytorch:24.12-py3` (December 2024 release).

**Sources:** [.github/scripts/check_for_ngc_images.sh:4-6]()

---

## Dynamic Image Discovery

### Discovery Process

The build system dynamically discovers available NGC images rather than hardcoding versions. The script `check_for_ngc_images.sh` queries the Docker registry for the last 7 months of NGC releases.

```mermaid
graph TB
    START["check_for_ngc_images.sh"]
    LOOP["Loop: Last 7 months"]
    CALC["Calculate YY.MM tag<br/>date -d 'YYYY-MM-01 -i months'"]
    CONSTRUCT["Construct image name<br/>nvcr.io/nvidia/pytorch:YY.MM-py3"]
    INSPECT["docker manifest inspect"]
    CHECK{"Image exists?"}
    ADD["Add to EXISTING_TAGS array"]
    JSON["Convert array to JSON<br/>jq -R -s 'split(\\n) | .[:-1]'"]
    OUTPUT["Write ngc_images.json"]
    
    START --> LOOP
    LOOP --> CALC
    CALC --> CONSTRUCT
    CONSTRUCT --> INSPECT
    INSPECT --> CHECK
    CHECK -->|Yes| ADD
    CHECK -->|No| LOOP
    ADD --> LOOP
    LOOP -->|Complete| JSON
    JSON --> OUTPUT
```

**Dynamic Image Discovery Workflow**

**Sources:** [.github/scripts/check_for_ngc_images.sh:1-65]()

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `BASE_IMAGE` | `nvcr.io/nvidia/pytorch` | Base NGC image repository [[.github/scripts/check_for_ngc_images.sh:4]()] |
| `TAG_SUFFIX` | `-py3` | Python 3 variant suffix [[.github/scripts/check_for_ngc_images.sh:5]()] |
| `MONTHS_TO_CHECK` | `7` | Check current + 6 prior months [[.github/scripts/check_for_ngc_images.sh:6]()] |

### Example Output

The script generates `ngc_images.json`, which is then read by the `check_for_ngc_images` job in `publish.yaml` to set the `IMAGES` output. [[.github/workflows/publish.yaml:103]()]

---

## Container Build Workflow Architecture

### Workflow Integration

```mermaid
graph TB
    PUBLISH["publish.yaml<br/>on: push tags v*"]
    SETUP["setup_release job<br/>Extract tag version"]
    CHECK["check_for_ngc_images job"]
    SCRIPT["check_for_ngc_images.sh"]
    JSON["ngc_images.json"]
    BUILD_NGC["build_ngc_wheels job"]
    TEMPLATE["_build_in_container.yml"]
    
    PUBLISH --> SETUP
    PUBLISH --> CHECK
    CHECK --> SCRIPT
    SCRIPT --> JSON
    JSON --> BUILD_NGC
    SETUP --> BUILD_NGC
    BUILD_NGC --> TEMPLATE
    
    BUILD_NGC -.matrix.-> TEMPLATE
```

**NGC Build Workflow Integration**

**Sources:** [.github/workflows/publish.yaml:10-118]()

### Job Dependencies

The `build_ngc_wheels` job depends on:
1. `setup_release`: Provides the `release-version` output. [[.github/workflows/publish.yaml:107]()]
2. `check_for_ngc_images`: Provides the `images` output (JSON array). [[.github/workflows/publish.yaml:107]()]

### Matrix Configuration

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-22.04, ubuntu-22.04-arm]
    container-image: ${{ fromJson(needs.check_for_ngc_images.outputs.images) }}
```
The `fromJson()` function converts the discovered image list into matrix values, triggering parallel builds for both x86 and ARM architectures. [[.github/workflows/publish.yaml:111-112]()]

---

## Container-Based Build Process

### Build Workflow Template

The `_build_in_container.yml` reusable workflow executes the build inside the specified NGC containers.

```mermaid
graph TB
    INPUT["Inputs:<br/>runs-on<br/>container-image<br/>release-version"]
    
    SPACE["Maximize build space<br/>easimon/maximize-build-space"]
    DOCKER_MNG["Move /var/lib/docker/ to<br/>GITHUB_WORKSPACE"]
    CHECKOUT["Checkout source<br/>actions/checkout@v4"]
    PULL["Pull container<br/>docker pull"]
    
    DETECT["Version detection script.sh<br/>Extract from container:<br/>- CUDA_VERSION<br/>- NVIDIA_PYTORCH_VERSION<br/>- Python version<br/>- CXX11_ABI"]
    
    BUILD["Build wheel in container<br/>docker run build.sh"]
    TEST["Test wheel in container<br/>docker run test.sh"]
    UPLOAD["Upload Release Asset<br/>actions/upload-release-asset@v1"]
    
    INPUT --> DOCKER_MNG
    DOCKER_MNG --> SPACE
    SPACE --> CHECKOUT
    CHECKOUT --> PULL
    PULL --> DETECT
    DETECT --> BUILD
    BUILD --> TEST
    TEST --> UPLOAD
```

**Container Build Process Flow**

**Sources:** [.github/workflows/_build_in_container.yml:29-161]()

### Disk Space Management

NGC containers are exceptionally large (~10-15 GB). To prevent runner disk exhaustion, the workflow performs several critical steps:
1. **Relocation**: Moves `/var/lib/containerd/` and `/var/lib/docker/` to the workspace to manage space before expansion. [[.github/workflows/_build_in_container.yml:33-41]()]
2. **Expansion**: Uses `easimon/maximize-build-space` to remove Dotnet, Android, Haskell, and CodeQL tools. [[.github/workflows/_build_in_container.yml:43-53]()]
3. **Restoration**: Moves the Docker/Containerd directories back to `/var/lib/` after space is freed. [[.github/workflows/_build_in_container.yml:55-59]()]

---

## Version Detection and Environment Setup

### Detection Script

Before building, a `script.sh` is generated and executed inside the target container to detect the environment:

```bash
echo "MATRIX_CUDA_VERSION=$(echo $CUDA_VERSION | awk -F \. {'print $1 $2'})" >> $GITHUB_ENV
echo "MATRIX_TORCH_VERSION=$NVIDIA_PYTORCH_VERSION" >> $GITHUB_ENV
echo "WHEEL_CUDA_VERSION=$(echo $CUDA_VERSION | awk -F \. {'print $1'})" >> $GITHUB_ENV
echo "MATRIX_PYTHON_VERSION=$(python -c \"import sys; print('{}.{}'.format(sys.version_info[0], sys.version_info[1]))\" | awk -F \. {'print $1 $2'})" >> $GITHUB_ENV
echo "CXX11_ABI=$(python -c 'import torch; print(str(torch._C._GLIBCXX_USE_CXX11_ABI).upper())')" >> $GITHUB_ENV
```

**Sources:** [.github/workflows/_build_in_container.yml:82-94]()

### Extracted Variables

| Variable | Source | Purpose |
|----------|--------|---------|
| `MATRIX_CUDA_VERSION` | `$CUDA_VERSION` | CUDA major.minor (e.g., `121`) |
| `MATRIX_TORCH_VERSION` | `$NVIDIA_PYTORCH_VERSION` | Container's PyTorch version |
| `WHEEL_CUDA_VERSION` | `$CUDA_VERSION` | Major version for wheel naming (e.g., `12`) |
| `MATRIX_PYTHON_VERSION` | `sys.version_info` | Python version (e.g., `310`) |
| `CXX11_ABI` | `torch._C._GLIBCXX_USE_CXX11_ABI` | ABI flag (`TRUE`/`FALSE`) |

These variables are injected into the subsequent `docker run` commands as environment variables to ensure `build.sh` produces correctly tagged wheels. [[.github/workflows/_build_in_container.yml:107-125]()

---

## Build and Test Execution

### Build Command

The build is executed by mounting the repository and the GitHub environment file into the container:

```bash
docker run \
  --rm \
  --shm-size=64g \
  --workdir /workspace \
  --volume $(pwd):/workspace \
  --volume $GITHUB_ENV:$GITHUB_ENV \
  -e PIP_CONSTRAINT= \
  -e GITHUB_ENV=$GITHUB_ENV \
  -e CXX11_ABI=$CXX11_ABI \
  -e MATRIX_TORCH_VERSION=$MATRIX_TORCH_VERSION \
  -e WHEEL_CUDA_VERSION=$WHEEL_CUDA_VERSION \
  -e MATRIX_PYTHON_VERSION=$MATRIX_PYTHON_VERSION \
  ${{ inputs.container-image }} bash /workspace/build-scripts/.github/scripts/build.sh
```
The `--shm-size=64g` flag is critical for CUDA kernels that require significant shared memory during compilation. [[.github/workflows/_build_in_container.yml:113-125]()]

### Test Verification

Following the build, `test.sh` is executed within the same container environment to verify that the generated wheel can be successfully installed and that the C++ extensions load correctly. [[.github/workflows/_build_in_container.yml:127-136]()]

---

## Code Entity Reference

### Key Workflow Files

| File | Role |
|------|------|
| `.github/workflows/publish.yaml` | Orchestrates the release; triggers `build_ngc_wheels` job. [[.github/workflows/publish.yaml:105]()] |
| `.github/workflows/_build_in_container.yml` | The reusable template for containerized builds. [[.github/workflows/_build_in_container.yml:1]()] |
| `.github/scripts/check_for_ngc_images.sh` | Logic for scanning the NGC registry. [[.github/scripts/check_for_ngc_images.sh:1]()] |

### Release Assets

Wheels generated in this process are uploaded to the GitHub release associated with the tag. The `wheel_name` environment variable (set during `build.sh`) determines the asset path. [[.github/workflows/_build_in_container.yml:150-160]()]

**Sources:** [.github/workflows/_build_in_container.yml:1-161](), [.github/workflows/publish.yaml:91-118]()

---

# Page: Release and Publication

# Release and Publication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_for_ngc_images.sh](.github/scripts/check_for_ngc_images.sh)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



This document describes the automated release workflow that publishes Mamba SSM packages to GitHub Releases and PyPI. The workflow is triggered by version tags and coordinates building ~170 pre-compiled wheels for different platform configurations, uploading them as release artifacts, and publishing a source distribution to PyPI.

For information about the build matrix configurations, see [Build Matrix Strategy](7.2). For details on NGC container builds, see [NGC Container Builds](7.3). For the wheel distribution and caching strategy, see [Wheel Distribution Strategy](6.3).

## Release Workflow Overview

The release process is defined in `.github/workflows/publish.yaml` and consists of five coordinated jobs that execute when a version tag is created.

### Release Execution Flow
The following diagram maps the high-level release phases to the specific jobs and scripts defined in the workflow.

```mermaid
graph TB
    TAG["Git Tag Creation<br/>(v*)"]
    
    SETUP["setup_release job<br/>gh release create<br/>extract_branch step"]
    
    CHECK_NGC["check_for_ngc_images job<br/>check_for_ngc_images.sh"]
    
    BUILD_STANDARD["build_wheels job<br/>160+ configurations<br/>calls _build.yml"]
    
    BUILD_NGC["build_ngc_wheels job<br/>~14 configurations<br/>calls _build_in_container.yml"]
    
    PUBLISH["publish_package job<br/>setup.py sdist<br/>twine upload"]
    
    GH_RELEASE["GitHub Release<br/>Binary wheels attached<br/>~170 artifacts"]
    
    PYPI["PyPI Repository<br/>Source distribution only<br/>mamba-ssm sdist"]
    
    TAG --> SETUP
    TAG --> CHECK_NGC
    
    SETUP --> BUILD_STANDARD
    SETUP --> BUILD_NGC
    CHECK_NGC --> BUILD_NGC
    
    BUILD_STANDARD --> PUBLISH
    
    BUILD_STANDARD --> GH_RELEASE
    BUILD_NGC --> GH_RELEASE
    
    PUBLISH --> PYPI
```

**Sources:** [.github/workflows/publish.yaml:1-128]()

## Release Trigger and Initialization

The workflow activates on push events for tags matching the pattern `v*` [ .github/workflows/publish.yaml:10-13]().

### The setup_release Job
The `setup_release` job [ .github/workflows/publish.yaml:16-31]() performs two critical initialization tasks:
1.  **Version Extraction**: The `extract_branch` step uses shell parameter expansion `${GITHUB_REF#refs/tags/}` to isolate the version string (e.g., `v2.2.4`) and sets it as a job output `release-version` [ .github/workflows/publish.yaml:22-24]().
2.  **Release Creation**: It uses the GitHub CLI (`gh release create`) to initialize the release entry on GitHub, generating release notes automatically and setting the title to the tag name [ .github/workflows/publish.yaml:27-31]().

**Sources:** [.github/workflows/publish.yaml:10-31]()

## Standard Wheel Building

The `build_wheels` job orchestrates the compilation of binary wheels across a massive matrix of environments. It utilizes the reusable workflow `_build.yml` [ .github/workflows/publish.yaml:81]().

### Matrix Strategy
The matrix covers 160+ combinations of hardware, Python versions, and deep learning frameworks:
*   **OS/Architecture**: `ubuntu-22.04` (x86_64) and `ubuntu-22.04-arm` (aarch64) [ .github/workflows/publish.yaml:42]().
*   **Python Versions**: `3.10`, `3.11`, `3.12`, `3.13` [ .github/workflows/publish.yaml:43]().
*   **PyTorch Versions**: `2.6.0` through `2.10.0` [ .github/workflows/publish.yaml:44]().
*   **CUDA Versions**: `11.8.0`, `12.9.1`, `13.0.1` [ .github/workflows/publish.yaml:45]().
*   **C++11 ABI**: Both `TRUE` and `FALSE` to ensure compatibility with different PyTorch distribution formats [ .github/workflows/publish.yaml:50]().

### Exclusions and Compatibility
The workflow includes logic to exclude unsupported combinations, such as CUDA 11.8 with PyTorch 2.8+ [ .github/workflows/publish.yaml:52-58]() or specific ARM wheel absences [ .github/workflows/publish.yaml:66-71]().

**Sources:** [.github/workflows/publish.yaml:33-90]()

## NGC Container Integration

Mamba provides specialized support for NVIDIA NGC PyTorch containers, which often use specific ABI settings and pre-installed dependencies.

### Image Discovery
The `check_for_ngc_images` job [ .github/workflows/publish.yaml:91-104]() runs the `check_for_ngc_images.sh` script. This script:
1.  Iterates through the last 7 months of potential tags for `nvcr.io/nvidia/pytorch` [ .github/scripts/check_for_ngc_images.sh:4-15]().
2.  Calculates target dates using `date -d` [ .github/scripts/check_for_ngc_images.sh:21]().
3.  Verifies existence using `docker manifest inspect` to avoid expensive image pulls [ .github/scripts/check_for_ngc_images.sh:30]().
4.  Generates a JSON array of valid images using `jq` [ .github/scripts/check_for_ngc_images.sh:50]().

### Containerized Build
The `build_ngc_wheels` job [ .github/workflows/publish.yaml:105-118]() takes the discovered images and triggers `_build_in_container.yml`. This ensures that the resulting wheels are perfectly compatible with the specific environment provided by NVIDIA's official containers.

**Sources:** [.github/workflows/publish.yaml:91-118](), [.github/scripts/check_for_ngc_images.sh:1-65]()

## PyPI Publication Process

The final stage is the `publish_package` job [ .github/workflows/publish.yaml:120-152](), which handles the official Python Package Index distribution.

### Source Distribution (sdist) Generation
Unlike the GitHub release which contains binary wheels, the PyPI release primarily serves the source distribution.
1.  **Environment Setup**: It installs `ninja`, `packaging`, `setuptools`, `wheel`, and `twine` [ .github/workflows/publish.yaml:136]().
2.  **CPU-only Torch**: To keep the build environment lightweight, it installs the CPU version of PyTorch [ .github/workflows/publish.yaml:138]().
3.  **Skip CUDA**: The environment variable `MAMBA_SKIP_CUDA_BUILD="TRUE"` is set [ .github/workflows/publish.yaml:142](). This prevents `setup.py` from attempting to compile CUDA kernels during the `sdist` command [ .github/workflows/publish.yaml:144]().

### Publication Data Flow
The following diagram illustrates how the code is packaged and moved to PyPI.

```mermaid
graph LR
    CODE["mamba_ssm source<br/>(checked out)"]
    
    SDIST_CMD["python setup.py sdist<br/>MAMBA_SKIP_CUDA_BUILD=TRUE"]
    
    DIST_FOLDER["dist/ directory<br/>mamba_ssm-*.tar.gz"]
    
    TWINE["twine upload dist/*<br/>auth: PYPI_API_TOKEN"]
    
    PYPI_REPO["PyPI Registry<br/>'pip install mamba-ssm'"]
    
    CODE --> SDIST_CMD
    SDIST_CMD --> DIST_FOLDER
    DIST_FOLDER --> TWINE
    TWINE --> PYPI_REPO
```

**Sources:** [.github/workflows/publish.yaml:120-152]()

## Artifact and Version Management

### Release Asset Upload
The reusable `_build.yml` workflow handles the actual upload of wheels to the GitHub Release. It uses `joutvhu/get-release@v1` to locate the release by tag [ .github/workflows/_build.yml:152-157]() and `actions/upload-release-asset@v1` to attach the `.whl` file from the `dist/` directory [ .github/workflows/_build.yml:162-169]().

### Build Dependencies
The build environment within the CI requires specific versions of core tools to ensure stability:
*   `setuptools==68.0.0` [ .github/workflows/_build.yml:99]()
*   `typing-extensions==4.12.2` [ .github/workflows/_build.yml:102]()
*   Dynamic selection of the highest available PyTorch wheel CUDA version that does not exceed the system CUDA [ .github/workflows/_build.yml:104-114]().

**Sources:** [.github/workflows/_build.yml:95-170]()

---

# Page: Build Scripts and Optimization

# Build Scripts and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build.sh](.github/scripts/build.sh)
- [.github/scripts/test.sh](.github/scripts/test.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_in_container.yml](.github/workflows/build_in_container.yml)

</details>



**Purpose and Scope**: This page details the implementation of the build scripts used in the CI/CD pipeline, focusing on resource optimization strategies, environment configuration, and the wheel building execution model. It covers the core logic in `build.sh`, resource constraints like `MAX_JOBS` and timeouts, and the `test.sh` verification process.

## Overview

The build system consists of two tightly integrated components that execute on GitHub Actions runners:

1.  **Workflow Template** (`.github/workflows/_build.yml` or `.github/workflows/_build_in_container.yml`) - Orchestrates environment setup and build execution.
2.  **Build Script** (`.github/scripts/build.sh`) - Performs the actual wheel compilation with resource controls and naming logic.

This separation allows the workflow to handle platform-specific setup (CUDA installation, PyTorch installation) while the build script focuses on compilation and artifact creation.

## Build Script Architecture

### Execution Flow

```mermaid
graph TB
    Workflow["_build.yml / _build_in_container.yml"]
    Checkout["Checkout code<br/>and build scripts"]
    PythonSetup["Setup Python / Container Env"]
    EnvVars["Set environment variables<br/>MATRIX_TORCH_VERSION<br/>WHEEL_CUDA_VERSION<br/>CXX11_ABI"]
    BuildScript["Execute build.sh"]
    Setuptools["Install setuptools==68.0.0<br/>ninja, packaging, wheel"]
    Compile["timeout 5h python setup.py bdist_wheel"]
    WheelRename["Rename wheel with<br/>cu/torch/abi metadata"]
    TestScript["Execute test.sh"]
    Verify["pip install *.whl<br/>python -c import mamba_ssm"]
    
    Workflow --> Checkout
    Checkout --> PythonSetup
    PythonSetup --> EnvVars
    EnvVars --> BuildScript
    BuildScript --> Setuptools
    Setuptools --> Compile
    Compile --> WheelRename
    WheelRename --> TestScript
    TestScript --> Verify
```

**Build and Verification Flow**

Sources: [.github/workflows/_build.yml:44-166](), [.github/scripts/build.sh:1-29](), [.github/scripts/test.sh:1-6]()

### Workflow-to-Script Integration

The workflow invokes the build script and captures its exit code. The script uses `set -eoxu pipefail` to ensure any failure in the pipeline is caught immediately [.github/scripts/build.sh:3]().

The build script runs the compilation under a `timeout` command [.github/scripts/build.sh:20](). It then outputs its exit code as the last line of stdout [.github/scripts/build.sh:29](), which the workflow captures to determine success or failure.

Sources: [.github/workflows/_build.yml:128-141](), [.github/scripts/build.sh:3-29]()

## Resource Optimization Strategies

### Compilation Job Limiting

The `MAX_JOBS=2` setting [.github/scripts/build.sh:14]() limits the number of parallel compilation jobs. This is critical because:

*   GitHub Actions runners have limited memory (~7GB).
*   CUDA compilation is memory-intensive; each job can consume significant RAM.
*   Without this limit, parallel compilation frequently triggers Out-of-Memory (OOM) errors.

Sources: [.github/scripts/build.sh:13-14]()

### Build Timeout Protection

A 5-hour timeout is enforced on the build process [.github/scripts/build.sh:18-20]():

```bash
timeout 5h python setup.py bdist_wheel --dist-dir=dist || EXIT_CODE=$?
```

This provides a buffer against the 6-hour maximum allowed by GitHub Actions, preventing jobs from hanging indefinitely and ensuring resources are released if a build stalls.

Sources: [.github/scripts/build.sh:18-20]()

### Environment and Path Configuration

The script explicitly configures the `PATH` and `LD_LIBRARY_PATH` to include CUDA and NVIDIA library locations [.github/scripts/build.sh:10-11]():

```bash
export PATH=/usr/local/cuda/bin:/usr/local/nvidia/bin:/usr/local/nvidia/lib64:$PATH
export LD_LIBRARY_PATH=/usr/local/nvidia/lib64:/usr/local/cuda/lib64:$LD_LIBRARY_PATH
```

This ensures that the `nvcc` compiler and required shared libraries are discoverable regardless of the specific runner environment or container image.

Sources: [.github/scripts/build.sh:10-11]()

## Dependency Management and Flags

### Setuptools and Build Tools

The script pins `setuptools==68.0.0` [.github/scripts/build.sh:8](). This specific version is required to resolve compilation issues that occur when the system CUDA version (e.g., 11.7) differs from the PyTorch CUDA version (e.g., 11.6) [.github/scripts/build.sh:5-7]().

It also installs `ninja`, `packaging`, and `wheel` to support the PEP 517 build process [.github/scripts/build.sh:9]().

Sources: [.github/scripts/build.sh:5-9]()

### Build Control Flags

The script exports two critical flags to the environment:

*   `MAMBA_FORCE_BUILD="TRUE"`: Forces the `setup.py` script to compile the CUDA extensions from source rather than attempting to find a pre-built binary [.github/scripts/build.sh:15]().
*   `MAMBA_FORCE_CXX11_ABI=$CXX11_ABI`: Passes the C++11 ABI requirement (TRUE/FALSE) from the workflow matrix to the build system [.github/scripts/build.sh:16]().

Sources: [.github/scripts/build.sh:15-16]()

## Wheel Naming and Verification

### Metadata-Rich Naming Convention

To support the distribution of multiple wheel variants (for different CUDA/PyTorch/ABI combinations), the script renames the generated wheel [.github/scripts/build.sh:22-26]():

1.  It constructs a metadata string: `cu${WHEEL_CUDA_VERSION}torch${MATRIX_TORCH_VERSION}cxx11abi$CXX11_ABI` [.github/scripts/build.sh:23]().
2.  It uses `sed` to inject this string into the wheel filename after the version number [.github/scripts/build.sh:24]().
3.  It exports the new `wheel_name` to `$GITHUB_ENV` for use in later workflow steps [.github/scripts/build.sh:26]().

Sources: [.github/scripts/build.sh:22-26]()

### Verification with test.sh

The `test.sh` script provides a post-build verification step [.github/scripts/test.sh:1-6]():

```bash
pip install dist/*.whl
python -c "import mamba_ssm; print(mamba_ssm.__version__)"
```

This ensures that:
1.  The generated wheel is valid and can be installed via `pip` [.github/scripts/test.sh:5]().
2.  The `mamba_ssm` package can be imported without library linkage errors [.github/scripts/test.sh:6]().
3.  The package version is correctly embedded [.github/scripts/test.sh:6]().

Sources: [.github/scripts/test.sh:1-6]()

## Container-Based Builds

The `build_in_container.yml` workflow allows building wheels within specific NVIDIA NGC PyTorch containers [.github/workflows/build_in_container.yml:1-74]().

### Image Discovery

The workflow uses `check_for_ngc_images.sh` to dynamically discover available container images [.github/workflows/build_in_container.yml:58-60](). This allows the build matrix to scale automatically as new NVIDIA containers are released.

Sources: [.github/workflows/build_in_container.yml:48-61]()

### Version Resolution

The workflow determines the release version by checking the `release-version` input or by describing the latest git tag [.github/workflows/build_in_container.yml:37-46](). This ensures the built wheels are tagged with the correct semantic version.

Sources: [.github/workflows/build_in_container.yml:30-47]()

---

# Page: Development Guide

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

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [mamba_ssm/utils/determinism.py](mamba_ssm/utils/determinism.py)
- [rocm_patch/rocm6_0.patch](rocm_patch/rocm6_0.patch)
- [setup.py](setup.py)

</details>



This document guides developers through setting up a local development environment for the Mamba SSM codebase. It covers installation methods, environment variable configuration, build system behavior, and runtime control variables for Triton kernels and determinism.

## Prerequisites

Before setting up the development environment, ensure the following requirements are met:

| Requirement | Version/Details |
|------------|----------------|
| Operating System | Linux (Ubuntu/Debian recommended) |
| GPU | NVIDIA GPU (CUDA 11.6+) or AMD GPU (ROCm 6.0+) |
| Python | >= 3.9 |
| PyTorch | 1.12+ (must be pre-installed) |
| CUDA Toolkit | 11.6+ (for NVIDIA) or ROCm 6.0+ (for AMD) |

The build system requires PyTorch to be installed before building from source, as it uses PyTorch's CUDA extension framework [setup.py:19-25]().

**AMD GPU Users**: If using ROCm 6.0, apply the patch in `rocm_patch/rocm6_0.patch` to `/opt/rocm/include/hip/amd_detail/amd_hip_bf16.h` before proceeding [setup.py:154-159](). This is not required for ROCm 6.1 onwards.

Sources: [setup.py:19-36](), [setup.py:149-173](), [rocm_patch/rocm6_0.patch:1-57]()

## Development Installation Methods

### Editable Install (Recommended)

The recommended approach for development is an editable install using pip:

```bash
pip install -e .
```

This installs the package in development mode, allowing code changes to be immediately reflected without reinstalling. The command triggers the build system defined in [setup.py]() and [pyproject.toml]().

### Installing with Optional Dependencies

The package supports optional dependency groups defined in [pyproject.toml:30-36]():

```bash
# Install with causal-conv1d (optional optimized convolution)
pip install -e .[causal-conv1d]

# Install with development dependencies (pytest, etc.)
pip install -e .[dev]
```

### Bypassing Build Isolation

If encountering dependency resolution issues (e.g., PyTorch version conflicts), disable build isolation:

```bash
pip install --no-build-isolation -e .
```

Sources: [pyproject.toml:30-36](), [setup.py:361-403]()

## Build Control Environment Variables

### Development Build Decision Flow

```mermaid
graph TB
    subgraph "Environment Variables"
        FORCE_BUILD["MAMBA_FORCE_BUILD<br/>Default: FALSE"]
        SKIP_CUDA["MAMBA_SKIP_CUDA_BUILD<br/>Default: FALSE"]
        FORCE_CXX11["MAMBA_FORCE_CXX11_ABI<br/>Default: FALSE"]
    end
    
    subgraph "Build Decision Logic"
        CHECK_FORCE{"FORCE_BUILD<br/>== TRUE?"}
        CHECK_SKIP{"SKIP_CUDA_BUILD<br/>== TRUE?"}
        CHECK_CACHE{"Pre-built wheel<br/>available?"}
    end
    
    subgraph "Build Actions"
        DOWNLOAD["Download pre-built wheel<br/>from BASE_WHEEL_URL"]
        COMPILE["Compile CUDA extensions<br/>CUDAExtension"]
        SKIP_COMPILE["Skip CUDA compilation<br/>Python-only install"]
    end
    
    subgraph "Extension Compilation"
        SET_ABI["Set torch._C._GLIBCXX_USE_CXX11_ABI"]
        BUILD_EXT["BuildExtension<br/>selective_scan_cuda"]
    end
    
    FORCE_BUILD --> CHECK_FORCE
    CHECK_FORCE -->|Yes| COMPILE
    CHECK_FORCE -->|No| CHECK_CACHE
    
    CHECK_CACHE -->|Found| DOWNLOAD
    CHECK_CACHE -->|Not found| COMPILE
    DOWNLOAD -->|Failed| COMPILE
    
    SKIP_CUDA --> CHECK_SKIP
    CHECK_SKIP -->|Yes| SKIP_COMPILE
    CHECK_SKIP -->|No| COMPILE
    
    FORCE_CXX11 --> SET_ABI
    SET_ABI --> BUILD_EXT
    COMPILE --> BUILD_EXT
```

**Diagram: Development Build Decision Flow**

Sources: [setup.py:39-44](), [setup.py:327-360]()

### Key Variables

*   **`MAMBA_FORCE_BUILD`**: When set to `TRUE`, the `CachedWheelsCommand` skips the wheel download attempt from `BASE_WHEEL_URL` and forces local compilation [setup.py:41](), [setup.py:327-360]().
*   **`MAMBA_SKIP_CUDA_BUILD`**: When `TRUE`, the `ext_modules` list remains empty, creating a Python-only package [setup.py:42](), [setup.py:135]().
*   **`MAMBA_FORCE_CXX11_ABI`**: Forces `torch._C._GLIBCXX_USE_CXX11_ABI = True` before compilation, overriding PyTorch's default [setup.py:44](), [setup.py:207-211]().
*   **`MAMBA_LOCAL_VERSION`**: Appends a local version identifier (e.g., `+dev1`) to the package version [setup.py:271-279]().

## Runtime Determinism and Autotuning

Mamba provides fine-grained control over kernel execution and determinism via environment variables processed in `mamba_ssm/utils/determinism.py`.

### Determinism Logic Flow

```mermaid
graph TD
    subgraph "Determinism Source"
        ENV_DET["MAMBA_DETERMINISTIC"]
        PYTORCH_DET["torch.are_deterministic_algorithms_enabled()"]
        OVERRIDE["set_deterministic_mode()"]
    end

    subgraph "Logic: use_deterministic_mode()"
        DET_CHECK{"Is override set?"}
        DET_VAL["Return value"]
    end

    subgraph "Kernel Configuration"
        AUTOTUNE["autotune_configs()"]
        FILTER["_filter_configs_by_block_sizes()"]
        COST["_estimate_config_cost()"]
    end

    ENV_DET --> DET_CHECK
    PYTORCH_DET --> DET_CHECK
    OVERRIDE --> DET_CHECK
    DET_CHECK --> DET_VAL

    DET_VAL -->|TRUE| AUTOTUNE
    AUTOTUNE --> FILTER
    FILTER -->|No Match| COST
    COST -->|Result| MIN_COST["Select cheapest config<br/>(block_product * stages)"]
```

**Diagram: Runtime Determinism and Autotuning Logic**

Sources: [mamba_ssm/utils/determinism.py:21-28](), [mamba_ssm/utils/determinism.py:59-78]()

### Deterministic Mode Variables

*   **`MAMBA_DETERMINISTIC`**: If set to `1`, forces kernels into deterministic mode [mamba_ssm/utils/determinism.py:24-26](). This affects Triton autotuning and workspace allocation [mamba_ssm/utils/determinism.py:80-88]().
*   **`TRITON_CACHE_AUTOTUNING`**: If set to `1` and Triton >= 3.4.0, Mamba uses Triton's native cached autotuning [mamba_ssm/utils/determinism.py:67-68]().
*   **`TRITON_AUTOTUNE_BLOCK_SIZE_*`**: Allows manual override of Triton block sizes. Supported suffixes are `M`, `N`, `K`, and `DSTATE` [mamba_ssm/utils/determinism.py:47-50](). If these variables are set, the `_filter_configs_by_block_sizes` function will only select configurations matching these exact sizes [mamba_ssm/utils/determinism.py:44-56]().

### Configuration Cost Estimation
In deterministic mode, if no specific block sizes are requested via environment variables and cached autotuning is unavailable, Mamba selects the "cheapest" configuration. The cost is calculated as:
`block_product * num_stages`, where `block_product` is the product of all parameters starting with `BLOCK_SIZE_` [mamba_ssm/utils/determinism.py:35-41]().

Sources: [mamba_ssm/utils/determinism.py:21-28](), [mamba_ssm/utils/determinism.py:35-56](), [mamba_ssm/utils/determinism.py:59-78]()

## Build System Architecture

### CUDA Extension Compilation
The `selective_scan_cuda` extension is defined in [setup.py:250-268](). It compiles multiple precision variants:
*   **Forward Pass**: `selective_scan_fwd_fp32.cu`, `selective_scan_fwd_fp16.cu`, `selective_scan_fwd_bf16.cu` [setup.py:253-255]().
*   **Backward Pass**: `selective_scan_bwd_fp32.cu`, `selective_scan_bwd_fp16.cu`, `selective_scan_bwd_bf16.cu` [setup.py:256-258]().

The build system dynamically generates `-gencode` flags based on the detected `nvcc` version to target architectures from `sm_75` up to `sm_121` [setup.py:181-201]().

### ROCm Support
For HIP/ROCm builds, the system checks for ROCm >= 6.0 [setup.py:149-153](). It defines the `BUILD_PYTHON_PACKAGE` macro and uses `hipcc` for compilation [setup.py:142-161]().

Sources: [setup.py:142-161](), [setup.py:181-201](), [setup.py:250-268]()

---

# Page: Testing and Verification

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mamba_ssm/modules/mamba2.py](mamba_ssm/modules/mamba2.py)
- [tests/benchmark_determinism_kernels.py](tests/benchmark_determinism_kernels.py)
- [tests/ops/cute/test_mamba3_mimo_step.py](tests/ops/cute/test_mamba3_mimo_step.py)
- [tests/ops/test_selective_scan.py](tests/ops/test_selective_scan.py)
- [tests/ops/tilelang/test_mamba3_mimo.py](tests/ops/tilelang/test_mamba3_mimo.py)
- [tests/ops/triton/test_layernorm_gated.py](tests/ops/triton/test_layernorm_gated.py)
- [tests/ops/triton/test_mamba3_siso.py](tests/ops/triton/test_mamba3_siso.py)
- [tests/ops/triton/test_selective_state_update.py](tests/ops/triton/test_selective_state_update.py)
- [tests/ops/triton/test_ssd.py](tests/ops/triton/test_ssd.py)
- [tests/test_determinism.py](tests/test_determinism.py)
- [tests/test_generation.py](tests/test_generation.py)

</details>



This document describes the testing and verification strategies used in the Mamba SSM repository. The codebase employs a dual-implementation approach where optimized GPU kernels (Triton, CUDA, TileLang, CuTe) are validated against reference implementations, along with extensive unit tests and determinism benchmarking.

## Overview

Mamba SSM utilizes four primary testing mechanisms:

1.  **Reference Implementations**: Pure PyTorch implementations of all core operations used as the ground truth for correctness.
2.  **Kernel Unit Tests**: Pytest-based suites that compare optimized kernels against reference implementations across various data types and configurations.
3.  **Generation & Integration Tests**: End-to-end tests for text generation, including variable-length sequences and CUDA graph optimizations.
4.  **Determinism & Benchmarking**: Scripts to verify that kernels produce bit-identical results when requested and to measure the performance overhead of deterministic modes.

## Reference Implementation Strategy

### Purpose and Architecture

Every performance-critical operation has a corresponding reference version. These are designed for mathematical clarity and numerical stability, typically using `float32` for intermediate accumulations.

```mermaid
graph TB
    subgraph "Testing Workflow"
        DEV["Developer implements<br/>optimized kernel (Triton/TileLang)"]
        REF["Reference implementation<br/>(Pure PyTorch)"]
        TEST["pytest comparison:<br/>torch.allclose()"]
        PASS["Test passes:<br/>Ready for CI"]
        FAIL["Test fails:<br/>Debug kernel logic"]
    end
    
    subgraph "Production Use"
        USER["User calls<br/>Mamba2 / Mamba3 / MambaLMHeadModel"]
        OPT["Optimized kernel backend<br/>selected automatically"]
    end
    
    DEV --> TEST
    REF --> TEST
    TEST --> PASS
    TEST --> FAIL
    FAIL --> DEV
    PASS --> OPT
    USER --> OPT
    
    REF -.validates.-> OPT
```

**Diagram: Reference Implementation Validation Workflow**

Sources: [tests/ops/triton/test_selective_state_update.py:11-12](), [tests/ops/triton/test_mamba3_siso.py:33-46]()

### Key Reference Mappings

| Optimized Operation | Reference Implementation | File |
| :--- | :--- | :--- |
| `selective_state_update` | `selective_state_update_ref` | [mamba_ssm/ops/triton/selective_state_update.py:22]() |
| `mamba3_siso_combined` | `mamba3_siso_fwd_ref` | [tests/ops/triton/test_mamba3_siso.py:148-164]() |
| `mamba3_mimo_step` | `mamba3_siso_step_ref` | [tests/ops/triton/test_mamba3_siso.py:33-46]() |
| `chunk_state` | `chunk_state_ref` | [tests/ops/triton/test_ssd.py:10]() |
| `rms_norm` (Gated) | `rms_norm_ref` | [tests/ops/triton/test_layernorm_gated.py:10]() |

## Core Test Suites

### Selective State Update
The `test_selective_state_update.py` script validates the Triton kernels used during autoregressive inference. It tests various configurations including:
*   Standard SSM state updates [tests/ops/triton/test_selective_state_update.py:22-52]().
*   Multi-head and grouped-query (GQA/MQA) state updates [tests/ops/triton/test_selective_state_update.py:66-102]().
*   Batch indexing for KV-cache management in variable-length generation [tests/ops/triton/test_selective_state_update.py:112-146]().

### Mamba3 (SISO & MIMO)
Mamba3 introduces specialized kernels for Single-Input Single-Output (SISO) and Multi-Input Multi-Output (MIMO) modes.
*   **SISO**: Validated via `test_mamba3_siso.py`, comparing the fused `mamba3_siso_combined` Triton kernel against a sequential PyTorch loop [tests/ops/triton/test_mamba3_siso.py:16-17]().
*   **MIMO Training**: Validated via `test_mamba3_mimo.py`, which tests the **TileLang** backend for forward and backward passes [tests/ops/tilelang/test_mamba3_mimo.py:64-66]().
*   **MIMO Inference**: Validated via `test_mamba3_mimo_step.py`, ensuring that the `Mamba3.step()` function (often using **CuTe**) matches the forward pass results [tests/ops/cute/test_mamba3_mimo_step.py:183-191]().

### Generation and Varlen Verification
The `test_generation.py` suite ensures the high-level `generate()` API works correctly across different model configurations.
*   **Standard Generation**: Compares `model.generate()` outputs against a full teacher-forced forward pass [tests/test_generation.py:13-43]().
*   **Variable Length (Varlen)**: Verifies that generating from a packed sequence (using `cu_seqlens` and `seq_idx`) produces the same results as processing sequences individually [tests/test_generation.py:46-113]().
*   **CUDA Graphs**: Tests generation with `cg=True` to verify the `DecodingCGCache` logic [tests/test_generation.py:34-36]().

## Determinism and Benchmarking

Mamba provides utilities to ensure deterministic behavior, which is critical for debugging and reproducibility in large-scale training.

### Determinism Verification
The `test_determinism.py` script verifies that kernels produce bit-identical results when `torch.use_deterministic_algorithms(True)` is set [tests/test_determinism.py:9-13]().
*   It checks reproducibility by running the same kernel multiple times with identical seeds [tests/test_determinism.py:161-171]().
*   It ensures deterministic kernels remain close to the default (non-deterministic) implementations within numerical tolerances [tests/test_determinism.py:173-180]().

### Performance Overhead
The `benchmark_determinism_kernels.py` script measures the execution time and memory overhead of enabling deterministic mode for Triton backward kernels [tests/benchmark_determinism_kernels.py:94-101]().

```mermaid
graph LR
    subgraph "Determinism Testing Flow"
        INPUT["make_tensors()"]
        MODE_A["set_deterministic_mode(False)"]
        MODE_B["set_deterministic_mode(True)"]
        BENCH["do_bench(kernel_fn)"]
        STATS["Calculate ms_% and MB_%"]
    end
    
    INPUT --> MODE_A
    MODE_A --> BENCH
    BENCH --> MODE_B
    MODE_B --> BENCH
    BENCH --> STATS
```

**Diagram: Determinism Benchmarking Logic**

Sources: [tests/benchmark_determinism_kernels.py:35-54](), [tests/benchmark_determinism_kernels.py:84-88](), [tests/benchmark_determinism_kernels.py:124-130]()

## Implementation Mapping for Verification

This diagram associates system components with the specific test entities used to verify them.

```mermaid
graph TB
    subgraph "System Component"
        M2["Mamba2 Module"]
        M3["Mamba3 Module"]
        GEN["Generation Engine"]
        NORM["RMSNormGated"]
    end

    subgraph "Test Entity"
        T_SSD["test_ssd.py"]
        T_M3_SISO["test_mamba3_siso.py"]
        T_M3_MIMO["test_mamba3_mimo_step.py"]
        T_GEN["test_generation.py"]
        T_LN["test_layernorm_gated.py"]
    end

    subgraph "Code Symbols Verified"
        S_SSD["mamba_chunk_scan_combined"]
        S_M3_SISO["mamba3_siso_combined"]
        S_M3_MIMO["mamba3_mimo_step"]
        S_GEN["MambaLMHeadModel.generate"]
        S_LN["layernorm_fn"]
    end

    M2 --> T_SSD
    M3 --> T_M3_SISO
    M3 --> T_M3_MIMO
    GEN --> T_GEN
    NORM --> T_LN

    T_SSD --> S_SSD
    T_M3_SISO --> S_M3_SISO
    T_M3_MIMO --> S_M3_MIMO
    T_GEN --> S_GEN
    T_LN --> S_LN
```

**Diagram: System Components to Test Entity Mapping**

Sources: [mamba_ssm/modules/mamba2.py:31-32](), [tests/ops/triton/test_ssd.py:16](), [tests/ops/triton/test_mamba3_siso.py:16-17](), [tests/ops/cute/test_mamba3_mimo_step.py:186-188](), [tests/test_generation.py:34](), [tests/ops/triton/test_layernorm_gated.py:10]()

## CI Integration

While local development relies on the full `pytest` suite, the CI system performs automated verification of built wheels:

1.  **test.sh**: A shell script that installs the built wheel and performs a basic import and version check to ensure packaging integrity [7.5]().
2.  **Build Matrix**: Every PR is tested against a matrix of Python (3.9-3.13) and PyTorch versions to ensure broad compatibility [7.2]().

Sources: [tests/ops/triton/test_selective_state_update.py:1-160](), [tests/test_generation.py:1-115](), [tests/test_determinism.py:1-180](), [tests/benchmark_determinism_kernels.py:1-140](), [tests/ops/triton/test_mamba3_siso.py:1-173]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmark_generation_mamba_simple.py](benchmarks/benchmark_generation_mamba_simple.py)
- [evals/lm_harness_eval.py](evals/lm_harness_eval.py)
- [mamba_ssm/utils/generation.py](mamba_ssm/utils/generation.py)

</details>



This section documents the infrastructure for evaluating Mamba models on standard Natural Language Processing (NLP) benchmarks and measuring their generation performance. The codebase provides integration with the `lm-evaluation-harness` for zero-shot task evaluation and specialized scripts for benchmarking autoregressive throughput.

## LM Evaluation Harness Integration

Mamba integrates with the [EleutherAI LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) through a specialized wrapper. This allows Mamba models to be evaluated on tasks such as HellaSwag, PIQA, and ARC using the standard `lm-eval` CLI.

### MambaEvalWrapper

The `MambaEvalWrapper` class adapts the `MambaLMHeadModel` to the interface expected by the evaluation harness. It inherits from `HFLM` (Hugging Face LM) to leverage existing tokenization and task-handling logic while overriding the model loading and forward pass mechanisms.

- **Model Registration**: The wrapper is registered under the name `"mamba"` using the `@register_model` decorator [evals/lm_harness_eval.py:14-15]().
- **Initialization**: It initializes a `MambaLMHeadModel` from a pretrained checkpoint and sets up the `gpt-neox-20b` tokenizer, which is the standard tokenizer for Mamba models [evals/lm_harness_eval.py:19-25]().
- **Execution**: The script provides a entry point that calls `cli_evaluate()`, allowing users to run the evaluation harness directly via `python evals/lm_harness_eval.py --model mamba --model_args pretrained=state-spaces/mamba-130m --tasks hellaswag` [evals/lm_harness_eval.py:38-39]().

### Data Flow: LM Evaluation

The following diagram illustrates how the evaluation harness interacts with the Mamba architecture.

**Diagram: Evaluation Harness to Mamba Interface**
```mermaid
graph TD
    subgraph "lm-evaluation-harness"
        CLI["cli_evaluate()"]
        Task["Task (e.g., HellaSwag)"]
    end

    subgraph "evals/lm_harness_eval.py"
        Wrapper["MambaEvalWrapper (HFLM)"]
        Reg["@register_model('mamba')"]
    end

    subgraph "mamba_ssm/models"
        LM["MambaLMHeadModel"]
        Config["MambaConfig"]
    end

    CLI --> Reg
    Reg --> Wrapper
    Wrapper --> Task
    Wrapper -- "from_pretrained" --> LM
    LM -- "initializes" --> Config
```
Sources: [evals/lm_harness_eval.py:14-25](), [evals/lm_harness_eval.py:38-39]()

---

## Generation Benchmarking

The script `benchmarks/benchmark_generation_mamba_simple.py` is used to measure the end-to-end latency and throughput of Mamba models compared to standard Transformers.

### Benchmark Configuration
The script supports several parameters to simulate realistic inference scenarios:
- **Model Selection**: Supports both Mamba models (`state-spaces/mamba-*`) and standard Transformer models via `AutoModelForCausalLM` [benchmarks/benchmark_generation_mamba_simple.py:35-41]().
- **Sampling Parameters**: Configurable `top_k`, `top_p`, `min_p`, `temperature`, and `repetition_penalty` [benchmarks/benchmark_generation_mamba_simple.py:22-26]().
- **Performance Toggles**: For Mamba models, the script enables CUDA Graph (`cg=True`) by default to minimize CPU overhead during autoregressive steps [benchmarks/benchmark_generation_mamba_simple.py:59]().

### Execution Logic
1. **Model Loading**: Loads the model and tokenizer (defaulting to `gpt-neox-20b` for Mamba) [benchmarks/benchmark_generation_mamba_simple.py:37-38]().
2. **Warmup**: Executes a single generation run to initialize caches and CUDA graphs [benchmarks/benchmark_generation_mamba_simple.py:82]().
3. **Timing**: Performs multiple repeated runs (`repeats=3`) and calculates the average time for prompt processing plus token decoding [benchmarks/benchmark_generation_mamba_simple.py:86-92]().

**Diagram: Generation Benchmark Execution Flow**
```mermaid
graph LR
    subgraph "benchmarks/benchmark_generation_mamba_simple.py"
        Init["Load MambaLMHeadModel"]
        Input["Generate Input (Random or Prompt)"]
        Loop["Timing Loop (repeats=3)"]
    end

    subgraph "mamba_ssm/utils/generation.py"
        Gen["MambaLMHeadModel.generate()"]
        Dec["decode() function"]
        Graph["update_graph_cache()"]
    end

    Init --> Input
    Input --> Loop
    Loop -- "calls" --> Gen
    Gen -- "calls" --> Dec
    Dec -- "if cg=True" --> Graph
```
Sources: [benchmarks/benchmark_generation_mamba_simple.py:55-68](), [benchmarks/benchmark_generation_mamba_simple.py:86-92](), [mamba_ssm/utils/generation.py:158-167]()

---

## Sampling and Logit Processing

The evaluation and benchmarking scripts rely on the sampling utilities defined in `mamba_ssm/utils/generation.py`. These utilities ensure that Mamba models can be compared fairly with Transformer models by using identical sampling logic.

### Key Sampling Functions
| Function | Description | Implementation Detail |
| :--- | :--- | :--- |
| `sample` | Main entry point for token selection. | Handles greedy vs. multinomial sampling [mamba_ssm/utils/generation.py:83-118](). |
| `modify_logits_for_top_k_filtering` | Filters logits to the top K values. | Uses `torch.topk` [mamba_ssm/utils/generation.py:45-48](). |
| `modify_logits_for_top_p_filtering` | Filters logits based on cumulative probability (nucleus sampling). | Sorts logits and calculates `cumsum` [mamba_ssm/utils/generation.py:53-66](). |
| `modify_logits_for_min_p_filtering` | Filters logits based on a minimum probability relative to the max probability. | Masked fill for values below threshold [mamba_ssm/utils/generation.py:37-42](). |
| `modify_logit_for_repetition_penalty` | Penalizes tokens that have already appeared in the sequence. | Adjusts score based on presence in `prev_output_tokens` [mamba_ssm/utils/generation.py:69-80](). |

### Inference Parameters
The `InferenceParams` dataclass is critical for both benchmarking and evaluation as it tracks the state across autoregressive steps:
- `max_seqlen` and `max_batch_size`: Pre-allocate memory for states [mamba_ssm/utils/generation.py:22-23]().
- `key_value_memory_dict`: Stores the recurrent states (SSM states) for each layer, indexed by layer ID [mamba_ssm/utils/generation.py:26]().
- `seqlen_offset`: Tracks the current position in the sequence during decoding [mamba_ssm/utils/generation.py:24]().

Sources: [mamba_ssm/utils/generation.py:18-27](), [mamba_ssm/utils/generation.py:83-118](), [mamba_ssm/utils/generation.py:37-80]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mamba_ssm/__init__.py](mamba_ssm/__init__.py)
- [mamba_ssm/distributed/tensor_parallel.py](mamba_ssm/distributed/tensor_parallel.py)
- [mamba_ssm/modules/mamba3.py](mamba_ssm/modules/mamba3.py)
- [mamba_ssm/ops/selective_scan_interface.py](mamba_ssm/ops/selective_scan_interface.py)
- [mamba_ssm/ops/triton/ssd_combined.py](mamba_ssm/ops/triton/ssd_combined.py)
- [mamba_ssm/utils/torch.py](mamba_ssm/utils/torch.py)
- [setup.py](setup.py)

</details>



This glossary provides definitions for codebase-specific terms, mathematical abbreviations, and architectural concepts used within the Mamba repository. It serves as a technical reference for onboarding engineers to navigate the intersection of State Space Model (SSM) theory and high-performance GPU implementation.

## Core SSM Terminology

The following terms refer to the underlying mathematical framework of Structured State Space Models as implemented in the `mamba_ssm` package.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **$A$** | The state transition matrix (often diagonal). It governs how the previous hidden state $h_{t-1}$ evolves to $h_t$. | [mamba_ssm/ops/selective_scan_interface.py:115-120]() |
| **$B$** | The input-to-state projection matrix. In Mamba, this is "selective" (input-dependent). | [mamba_ssm/ops/selective_scan_interface.py:138-142]() |
| **$C$** | The state-to-output projection matrix. Also selective in Mamba. | [mamba_ssm/ops/selective_scan_interface.py:143-144]() |
| **$\Delta$ (Delta)** | The discretization step size. It transforms continuous-time SSM parameters into discrete-time parameters. | [mamba_ssm/ops/selective_scan_interface.py:132-136]() |
| **Selective Scan** | A parallelizable prefix sum operation that computes the hidden states of an SSM across a sequence. | [mamba_ssm/ops/selective_scan_interface.py:23-56]() |
| **Discretization** | The process of converting $(A, B)$ into $(\overline{A}, \overline{B})$ using $\Delta$. Mamba typically uses Zero-Order Hold (ZOH). | [mamba_ssm/ops/selective_scan_interface.py:150-158]() |

## Mamba-Specific Concepts

### Model Generations
*   **Mamba (v1):** The original selective SSM architecture using a specialized CUDA scan kernel. Defined in `Mamba` class [mamba_ssm/modules/mamba_simple.py:4]().
*   **Mamba-2 (SSD):** Introduces **State Space Duality**, connecting SSMs to structured attention. Uses chunk-based Triton kernels for higher throughput. Defined in `Mamba2` class [mamba_ssm/modules/mamba2.py:5]().
*   **Mamba-3:** An "inference-first" design incorporating **RoPE** (Rotary Position Embeddings) directly into the state transitions via complex angle states. Defined in `Mamba3` class [mamba_ssm/modules/mamba3.py:20]().

### Architectural Components
*   **SISO vs. MIMO:** 
    *   **SISO (Single-Input Single-Output):** The standard mode where each head processes its own state independently.
    *   **MIMO (Multi-Input Multi-Output):** Introduced in Mamba-3, allowing cross-talk between dimensions within a head via a `mimo_rank` projection [mamba_ssm/modules/mamba3.py:58-62]().
*   **SSD (State Space Dual):** A reformulation of the SSM that allows it to be computed using block-matrix multiplications, significantly improving training speed on GPUs.
*   **Angle States:** In Mamba-3, these represent the rotation applied to the hidden state to implement RoPE-like behavior within the recurrence [mamba_ssm/modules/mamba3.py:77-80]().

## Kernel and Backend Jargon

The codebase relies on several high-performance backends to execute SSM operations efficiently.

### Mapping Concepts to Code Entities
The following diagram illustrates how high-level SSM operations are dispatched to specific code implementations.

**SSM Operation Dispatch Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SCAN["Selective Scan (v1)"]
        CHUNK["Chunked SSD (v2)"]
        M3_STEP["Mamba-3 Inference Step"]
    end

    subgraph "Code Entity Space"
        SS_CUDA["selective_scan_cuda.fwd"]
        COMBINED["mamba_chunk_scan_combined"]
        CUTE_STEP["mamba3_step_fn (CuTe)"]
    end

    SCAN -->|Calls| SS_CUDA
    CHUNK -->|Calls| COMBINED
    M3_STEP -->|Calls| CUTE_STEP

    style SS_CUDA stroke-dasharray: 5 5
    style COMBINED stroke-dasharray: 5 5
    style CUTE_STEP stroke-dasharray: 5 5
```
Sources: [mamba_ssm/ops/selective_scan_interface.py:46](), [mamba_ssm/ops/triton/ssd_combined.py:1](), [mamba_ssm/modules/mamba3.py:18]()

### Glossary of Backend Terms
*   **CuTe:** A C++ library (part of CUTLASS) used for defining hierarchical layouts and tiling. Used in Mamba-3 for optimized inference steps [mamba_ssm/modules/mamba3.py:18]().
*   **Triton:** A language and compiler for writing custom GPU kernels in Python. Most Mamba-2 and Mamba-3 training kernels are written in Triton [mamba_ssm/ops/triton/ssd_combined.py:16-17]().
*   **TileLang:** A DSL for tiling-based kernels, used for Mamba-3 MIMO training kernels [mamba_ssm/modules/mamba3.py:12]().
*   **Autotuning:** The process where Triton evaluates multiple `BLOCK_SIZE` configurations to find the fastest one for the current GPU hardware [mamba_ssm/ops/triton/ssd_combined.py:78-91]().

## CI/CD and Build Vocabulary

*   **MAMBA_FORCE_BUILD:** Environment variable to bypass pre-built wheel checks and compile CUDA extensions locally [setup.py:41]().
*   **MAMBA_SKIP_CUDA_BUILD:** Used in CI to generate source distributions (`sdist`) without requiring a GPU/NVCC [setup.py:42]().
*   **Sequence Parallelism:** A distributed training technique where the sequence dimension is split across multiple GPUs using `all_gather` and `reduce_scatter` [mamba_ssm/distributed/tensor_parallel.py:26-40]().
*   **Tensor Parallelism (TP):** Splitting weight matrices across GPUs. Mamba supports `ColumnParallelLinear` and `RowParallelLinear` [mamba_ssm/distributed/tensor_parallel.py:111-151]().

## Data Flow: From Input to State

The following diagram traces the transformation of data through a Mamba-3 block, highlighting the interaction between projection layers and the core SSM state.

**Mamba-3 Data Flow and Parameterization**
```mermaid
graph LR
    U["Input (u)"] --> IN_PROJ["in_proj (Linear)"]
    
    subgraph "Parameter Split"
        IN_PROJ --> Z["Gate (z)"]
        IN_PROJ --> X["Input (x)"]
        IN_PROJ --> BC["B & C (Selective)"]
        IN_PROJ --> DT_A["Delta & A"]
        IN_PROJ --> ANG["Angles (RoPE)"]
    end

    X --> SSM["SSM Core (mamba3_siso/mimo)"]
    BC --> SSM
    DT_A --> SSM
    ANG --> SSM
    
    SSM --> NORM["B/C Norm (RMSNormGated)"]
    NORM --> OUT["Output Projection"]
    Z -->|Gating| OUT
```
Sources: [mamba_ssm/modules/mamba3.py:148-158](), [mamba_ssm/modules/mamba3.py:97-98](), [mamba_ssm/modules/mamba3.py:179]()