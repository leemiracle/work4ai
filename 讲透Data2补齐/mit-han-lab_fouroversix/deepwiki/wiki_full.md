# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)

</details>



This document introduces the `fouroversix` repository and its core purpose: providing efficient implementations of NVFP4 (4-bit floating point) quantization with the **Four Over Six (4/6)** method for improving quantization accuracy through adaptive block scaling. This page covers the fundamental concepts, system architecture, and key components of the codebase.

**Sources:** [README.md:1-10](), [pyproject.toml:11-17]()

## What is Four Over Six (4/6)?

The Four Over Six method is a technique for improving NVFP4 quantization accuracy by using **adaptive block scaling**. The name "4/6" refers to the block scaling strategy: instead of using uniform 6-element blocks (the native NVFP4 block size), the method dynamically selects between 4-element and 6-element blocks based on which minimizes mean squared error (MSE) during quantization.

This adaptive selection is controlled by the `ScaleRule` enumeration in [src/fouroversix/utils.py]():

| Selection Rule | Behavior | Use Case |
|----------------|----------|----------|
| `static_6` | Force 6-element blocks | NVFP4 standard |
| `mse` | MSE-based adaptive 4/6 selection | Four Over Six method |

The 4/6 method is activated by setting `scale_rule=ScaleRule.mse` when calling `quantize()` or by using the default configuration in `quantize_model()`.

```mermaid
graph LR
    Input["Input Tensor<br/>(BF16/FP16)"]
    BlockAnalysis["Block MSE Analysis"]
    Decision{"MSE(4-blocks)<br/>< MSE(6-blocks)?"}
    Use4["Use 4-element blocks"]
    Use6["Use 6-element blocks"]
    Output["Quantized NVFP4<br/>(e2m1, sf, normconst)"]
    
    Input --> BlockAnalysis
    BlockAnalysis --> Decision
    Decision -->|"Yes"| Use4
    Decision -->|"No"| Use6
    Use4 --> Output
    Use6 --> Output
```

**Sources:** [README.md:1-5, 103-117](), [src/fouroversix/model/config.py:90-95](), [src/fouroversix/utils.py]()

## NVFP4 Quantization Format

NVFP4 is a 4-bit floating point format introduced with NVIDIA Blackwell GPUs. The format uses an E2M1 encoding (2 exponent bits, 1 mantissa bit) with shared exponent scaling across blocks of values. This repository implements NVFP4 quantization and produces a three-component representation via the `QuantizedTensor` class:

1. **`e2m1`**: Packed 4-bit quantized values stored as `torch.uint8` tensors.
2. **`sf`** (scale factor): Format scale factors for each block.
3. **`normconst`**: Per-tensor normalization constant.

The quantization process transforms a high-precision tensor into this compact representation, which can then be used directly in native FP4 matrix multiplication operations or dequantized for compatibility.

```mermaid
graph TD
    HighPrecTensor["High-Precision Tensor<br/>(torch.bfloat16)"]
    QuantFunc["quantize()"]
    
    subgraph "Quantized Representation (QuantizedTensor)"
        E2M1["e2m1: torch.uint8<br/>Packed 4-bit values"]
        SF["sf: torch.Tensor<br/>Block scale factors"]
        NC["normconst: scalar<br/>Tensor normalization"]
    end
    
    MatMul["quantized_matmul()"]
    Result["High-Precision Result<br/>(torch.bfloat16)"]
    
    HighPrecTensor --> QuantFunc
    QuantFunc --> E2M1
    QuantFunc --> SF
    QuantFunc --> NC
    
    E2M1 --> MatMul
    SF --> MatMul
    NC --> MatMul
    MatMul --> Result
```

**Sources:** [README.md:123-133](), [src/fouroversix/__init__.py:11-12](), [src/fouroversix/model/config.py:73-95]()

## System Architecture

The `fouroversix` system is organized into four primary layers: a user-facing API, a model integration layer, backend implementations, and evaluation infrastructure.

```mermaid
graph TB
    subgraph "User API Layer [src/fouroversix/__init__.py]"
        QuantizeModel["quantize_model()<br/>Model quantization"]
        QuantizeTensor["quantize()<br/>Tensor quantization"]
        QuantizedMatMul["quantized_matmul()<br/>Matrix multiplication"]
    end
    
    subgraph "Model Integration [src/fouroversix/model/]"
        QuantizedModule["QuantizedModule registry"]
        FOSLinear["FourOverSixLinear"]
        ModConfig["ModelQuantizationConfig"]
    end
    
    subgraph "Backend Implementations"
        CUDABackend["CUDA Backend<br/>src/fouroversix/csrc"]
        TritonBackend["Triton Backend<br/>src/fouroversix/kernels/triton"]
        PyTorchBackend["PyTorch Backend<br/>quantize/pytorch/reference.py"]
        CUTLASSBackend["CUTLASS Backend<br/>src/fouroversix/matmul/cutlass"]
    end
    
    subgraph "Evaluation [scripts/ptq]"
        PTQScripts["scripts.ptq / scripts.ptq_hf<br/>Evaluation CLIs"]
        ModalDep["Modal Deployment"]
    end
    
    QuantizeModel --> ModConfig
    QuantizeModel --> QuantizedModule
    QuantizedModule --> FOSLinear
    FOSLinear --> QuantizedMatMul
    
    QuantizeTensor --> CUDABackend
    QuantizeTensor --> TritonBackend
    QuantizeTensor --> PyTorchBackend
    
    QuantizedMatMul --> CUTLASSBackend
    
    PTQScripts --> QuantizeModel
```

**Sources:** [src/fouroversix/__init__.py:1-13](), [src/fouroversix/model/quantize.py:13-105](), [README.md:187-195]()

## Three-Tier API Structure

The system exposes three levels of abstraction for quantization operations:

### Model-Level: `quantize_model()`

Located in [src/fouroversix/model/quantize.py:101-128](), `quantize_model()` replaces standard `nn.Module` components with quantized equivalents registered in the `QuantizedModule` system.

```python
from fouroversix import quantize_model
quantize_model(model) # Uses default ScaleRule.mse (4/6)
```

### Tensor-Level: `quantize()`

Located in [src/fouroversix/__init__.py:37](), `quantize()` quantizes individual tensors and returns a `QuantizedTensor` containing the `e2m1` and `sf` components.

```python
from fouroversix import quantize, QuantizationConfig
config = QuantizationConfig(scale_rule="mse")
x_quant = quantize(x, config)
```

### Operation-Level: `quantized_matmul()`

Located in [src/fouroversix/__init__.py:39](), `quantized_matmul()` performs matrix multiplication. It can accept high-precision tensors (quantizing them internally) or pre-quantized `QuantizedTensor` objects.

```python
from fouroversix import quantized_matmul
out = quantized_matmul(a, b)
```

**Sources:** [src/fouroversix/model/quantize.py:101-128](), [README.md:103-183]()

## Backend Architecture

The backend system abstracts implementation details behind two enumeration types: `QuantizeBackend` and `MatmulBackend`, defined in [src/fouroversix/utils.py]().

### Backend Enumeration Types

- **`QuantizeBackend`**: `cuda`, `triton`, `pytorch`.
- **`MatmulBackend`**: `cutlass`, `pytorch`.

### Backend Selection Logic

The system automatically selects the backend based on:
1. **Hardware Capability**: Blackwell GPUs (SM 100/120) are required for native CUDA/CUTLASS kernels.
2. **Feature Requirements**: Triton is used for advanced features like stochastic rounding or 2D block scaling.
3. **Availability**: Falls back to the PyTorch reference implementation if CUDA extensions are not built.

**Sources:** [README.md:38-41, 187-195](), [src/fouroversix/model/config.py:44-53]()

## Backend Feature Matrix

| Feature | CUDA Backend | Triton Backend | PyTorch Backend |
|---------|--------------|----------------|-----------------|
| **Requirement** | Blackwell GPU | Blackwell GPU | Any GPU |
| **Stochastic Rounding** | Limited | ✓ | ✓ |
| **2D Block Scaling** | ✗ | ✓ | ✓ |
| **Training Support** | Limited | ✓ | ✓ |
| **Performance** | Fastest | Fast | Reference Only |

**Sources:** [README.md:187-195](), [src/fouroversix/model/config.py:16-95]()

## Post-Training Quantization (PTQ) Evaluation

The repository includes a comprehensive PTQ evaluation framework. This system supports multiple methods including RTN, AWQ, and SpinQuant, with the ability to offload execution to **Modal** for cloud-based evaluation on B200 GPUs.

- **`scripts.ptq`**: New vLLM-based PTQ setup.
- **`scripts.ptq_hf`**: Older Hugging Face-based evaluation suite.
- **`PTQEvaluator`**: Base class for implementing quantization evaluation logic.

**Sources:** [README.md:42-98](), [scripts/ptq_hf/evaluators/rtn.py:32-114](), [scripts/ptq_hf/evaluators/spinquant.py:150-161]()

## Hardware Requirements

- **Optimal**: NVIDIA Blackwell GPU (B200, RTX 5090, etc.) for high-performance kernels.
- **Minimum**: Any CUDA-capable GPU for the PyTorch reference implementation (set `SKIP_CUDA_BUILD=1` during install).
- **Software**: Python 3.10+, CUDA Toolkit 12.8+, PyTorch 2.8+.

**Sources:** [README.md:12-19, 38-41](), [pyproject.toml:1-7]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [setup.py](setup.py)

</details>



This page provides an overview of how to begin using the `fouroversix` library for FP4 quantization. It covers hardware requirements, installation steps, core concepts, and basic usage patterns. For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Quick Start Guide](#2.2).

## Purpose and Scope

The `fouroversix` library provides efficient block-scaled quantization and matrix multiplication operations with optional adaptive block scaling (the "4/6" method). This page introduces:

- Hardware and software requirements
- Installation process and compilation options
- Core API entry points and their relationships
- Backend selection mechanism
- Basic usage workflow

For detailed API documentation, see [API Reference](#3). For information about PTQ evaluation workflows, see [PTQ Evaluation System](#5).

## Hardware and Software Requirements

### GPU Requirements

The library supports multiple execution backends with different hardware requirements:

| Backend | GPU Requirement | Use Case |
|---------|----------------|----------|
| CUDA | NVIDIA Blackwell GPU | High-performance inference |
| CUTLASS | NVIDIA Blackwell GPU | High-performance matrix multiplication |
| Triton | NVIDIA Blackwell GPU | Training and full feature support |
| PyTorch | Any CUDA-capable GPU | Reference implementation, testing |

**Sources:** [README.md:187-192]()

### Software Dependencies

The core dependencies are:

- **Python**: Version 3.10 or newer ([README.md:16]())
- **PyTorch**: Version 2.8 or newer ([README.md:18]())
- **CUDA Toolkit**: Version 12.8 or newer for compiling Blackwell kernels ([README.md:17]())
- **Build System**: `ninja`, `packaging`, `psutil`, and `setuptools>=77.0.3` ([pyproject.toml:1-7]())

**Sources:** [README.md:14-24](), [pyproject.toml:1-7]()

## Installation Overview

### Standard Installation

The standard installation installs the package directly from PyPI or via source with CUDA kernel compilation. To ensure the build environment is correctly handled, use `--no-build-isolation`.

```bash
# Install from PyPI
pip install fouroversix --no-build-isolation

# Or install from source
pip install --no-build-isolation -e .
```

To speed up build times, you can specify `CUDA_ARCHS`. For example, use `CUDA_ARCHS=100` for Blackwell B-series GPUs or `CUDA_ARCHS=120` for RTX 50/60 series GPUs ([README.md:38]()).

**Sources:** [README.md:26-38](), [setup.py:28-29]()

### Installation Without CUDA Kernels

For systems without a Blackwell GPU, or for development on other hardware, set the `SKIP_CUDA_BUILD` environment variable to skip native kernel compilation and rely on the PyTorch reference backend:

```bash
export SKIP_CUDA_BUILD=1
pip install --no-build-isolation -e .
```

**Sources:** [README.md:40-41](), [setup.py:24]()

For detailed installation procedures including troubleshooting, see [Installation](#2.1).

## Core API Structure

### API Hierarchy and Components

The `fouroversix` library provides multiple levels of abstraction for quantization operations.

```mermaid
graph TD
    User["User Code"]
    
    subgraph "High-Level API"
        quantize_model["quantize_model()"]
    end
    
    subgraph "Mid-Level API"
        quantize["quantize()"]
    end
    
    subgraph "Low-Level API"
        quantized_matmul["quantized_matmul()"]
    end
    
    subgraph "Data Entities"
        QuantizedTensor["QuantizedTensor object"]
        LinearModule["FourOverSixLinear"]
    end
    
    User --> quantize_model
    User --> quantize
    User --> quantized_matmul
    
    quantize_model --> LinearModule
    quantize --> QuantizedTensor
    
    QuantizedTensor --> quantized_matmul
    LinearModule -.->|"Uses"| quantized_matmul
```

**API Entry Points:**

1. **`quantize_model()`**: Automatically replaces standard layers with quantized versions like `FourOverSixLinear` ([README.md:111]()).
2. **`quantize()`**: Quantizes a high-precision `torch.Tensor` into a block-scaled representation ([README.md:128]()).
3. **`quantized_matmul()`**: Performs matrix multiplication using either high-precision tensors (which are quantized on-the-fly) or pre-quantized `QuantizedTensor` objects ([README.md:182]()).

For comprehensive API documentation, see [API Reference](#3).

**Sources:** [README.md:103-183]()

## Backend Selection System

### Automatic Backend Selection

The library automatically selects the optimal implementation for quantization and matrix multiplication based on hardware and requested features.

```mermaid
graph TD
    Op["Quantization Operation"]
    
    CheckBlackwell{"Blackwell GPU<br/>Available?"}
    CheckFeatures{"Advanced Features?<br/>(SR, RHT, 2D)"}
    CheckCompiled{"CUDA Kernels<br/>Compiled?"}
    
    TritonBackend["Triton Backend<br/>(Full feature support)"]
    CUDABackend["CUDA Backend<br/>(Optimized inference)"]
    PyTorchBackend["PyTorch Backend<br/>(Reference implementation)"]
    
    Op --> CheckBlackwell
    CheckBlackwell -->|"No"| PyTorchBackend
    CheckBlackwell -->|"Yes"| CheckFeatures
    
    CheckFeatures -->|"Yes"| TritonBackend
    CheckFeatures -->|"No"| CheckCompiled
    
    CheckCompiled -->|"Yes"| CUDABackend
    CheckCompiled -->|"No"| PyTorchBackend
```

**Backend Characteristics:**

- **CUDA Backend**: Supports optimized inference on Blackwell GPUs ([README.md:189]()).
- **Triton Backend**: Supports advanced features like stochastic rounding (SR), Random Hadamard Transform (RHT), and 2D block scaling ([README.md:190]()).
- **PyTorch Backend**: Reference implementation that runs on any GPU for testing ([README.md:191]()).

**Sources:** [README.md:187-194]()

## Basic Usage Workflow

### Typical Workflow

```mermaid
graph LR
    subgraph "Preparation"
        Load["Load Model<br/>(Transformers/Diffusers)"]
    end
    
    subgraph "Quantization"
        Config["Define<br/>ModelQuantizationConfig"]
        Apply["quantize_model()"]
    end
    
    subgraph "Execution"
        Infer["Model Inference"]
    end
    
    Load --> Config
    Config --> Apply
    Apply --> Infer
```

**Sources:** [README.md:105-117]()

### Minimal Working Example

Quantizing a standard Llama model using the 4/6 method with MSE block selection:

```python
from fouroversix import quantize_model
from transformers import AutoModelForCausalLM

# Load model in high precision
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")

# Quantize model in-place to NVFP4 using 4/6 with MSE block selection
quantize_model(model)

# Model is now ready for inference with quantized weights
```

**Sources:** [README.md:105-111]()

## Next Steps

1. **Detailed Installation**: See [Installation](#2.1) for hardware requirements and build flags like `CUDA_ARCHS`.
2. **Usage Examples**: See [Quick Start Guide](#2.2) for tensor-level quantization and matrix multiplication.
3. **PTQ Evaluation**: See [PTQ Evaluation System](#5) to run benchmarks on models like Llama or Qwen.
4. **Integration**: See [Model Integration and Extensions](#7) for details on using `fouroversix` with `vLLM` or `diffusers`.

**Sources:** [README.md:42-101]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing the `fouroversix` package, including hardware requirements, dependency installation, and kernel compilation options. The installation process varies depending on your GPU hardware and whether you need high-performance CUDA kernels or can use the portable PyTorch reference implementation.

For information about the different backend implementations and their capabilities, see [Backend System Overview](). For initial usage after installation, see [Quick Start Guide]().

## Hardware Requirements

The `fouroversix` package supports multiple execution modes depending on available hardware:

| Hardware Configuration | Supported Backends | Performance | Use Cases |
|------------------------|-------------------|-------------|-----------|
| **NVIDIA Blackwell GPU** (SM 100/103) | CUDA, CUTLASS, Triton, PyTorch | High-performance native FP4 operations | Production inference, training experiments |
| **NVIDIA Thor GPU** (SM 110/101) | CUDA, CUTLASS, Triton, PyTorch | High-performance native FP4 operations | Next-gen hardware support |
| **NVIDIA Rubin GPU** (SM 120) | CUDA, CUTLASS, Triton, PyTorch | High-performance native FP4 operations | Next-gen hardware support |
| **Non-Blackwell NVIDIA GPU** | PyTorch only | Reference implementation (slower) | Testing, development, compatibility verification |
| **CPU** | PyTorch only (limited) | Not recommended | Educational purposes only |

The CUDA and CUTLASS backends require a Blackwell architecture GPU or newer (compute capability 10.0a+) to execute native FP4 operations. The PyTorch backend provides a portable fallback that runs on any CUDA-capable GPU but with significantly reduced performance.

**Sources:** [setup.py:28-29](), [setup.py:67-91]()

## Installation Decision Flow

The following diagram illustrates how installation mode is determined based on hardware availability and configuration during the build process:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckGPU{"NVCC<br/>Available?"}
    
    CheckGPU -->|No| SetDisable["Set<br/>SKIP_CUDA_BUILD=1"]
    CheckGPU -->|Yes| CheckWheel{"Pre-built Wheel<br/>on GitHub?"}
    
    CheckWheel -->|Yes| DownloadWheel["Download & Install Wheel<br/>CachedWheelsCommand.run"]
    CheckWheel -->|No| CheckEnv{"SKIP_CUDA_BUILD<br/>env var set?"}
    
    CheckEnv -->|Yes| PyTorchOnly["Python-Only Installation<br/>PyTorch backend only<br/>No kernel compilation"]
    CheckEnv -->|No| CheckNinja{"Ninja & Psutil<br/>Available?"}
    
    CheckNinja -->|Yes| FullWithNinja["NinjaBuildExtension<br/>Parallel compilation<br/>(MAX_JOBS calculation)"]
    CheckNinja -->|No| FullWithoutNinja["Standard BuildExtension<br/>Serial compilation"]
    
    SetDisable --> PyTorchOnly
    
    FullWithNinja --> Result["Installed Backends:<br/>CUDA, CUTLASS, Triton, PyTorch"]
    FullWithoutNinja --> Result
    PyTorchOnly --> RefResult["Installed Backends:<br/>PyTorch (reference)"]
    DownloadWheel --> Result
    
    style Start fill:#ffffff
    style Result fill:#ffffff
    style RefResult fill:#ffffff
```

**Sources:** [setup.py:15-24](), [setup.py:127-169](), [setup.py:170-205]()

## Basic Installation

### Clone the Repository

The repository includes the CUTLASS library as a Git submodule, which is required for building the CUTLASS GEMM backend:

```bash
git clone --recursive https://github.com/mit-han-lab/fouroversix.git
cd fouroversix
```

**Sources:** [pyproject.toml:57](), [.github/workflows/publish.yml:84-86]()

### Standard Installation

The package can be installed via pip. By default, it will attempt to find a pre-compiled wheel on GitHub Releases that matches your environment (Python version, PyTorch version, and CUDA version).

```bash
pip install .
```

The `CachedWheelsCommand` in `setup.py` performs this check to save compilation time.

**Sources:** [setup.py:127-169]()

### Build from Source

To force a local compilation of the CUDA kernels:

```bash
export FORCE_BUILD=1
pip install .
```

This will trigger the `NinjaBuildExtension` (if `ninja` and `psutil` are installed) to compile the C++/CUDA source files.

**Sources:** [setup.py:22](), [setup.py:143-145]()

### Python-Only Installation (No Kernel Compilation)

For systems without a Blackwell GPU or when kernel compilation is not desired:

```bash
export SKIP_CUDA_BUILD=1
pip install .
```

This installs only the Python package without compiling CUDA extensions. The system will automatically use the PyTorch reference backend.

**Sources:** [setup.py:24](), [.github/workflows/publish.yml:96-99]()

## Dependency Details

### Core Dependencies

The following dependencies are required for the base package:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | >= 2.7.0 | Primary tensor framework |
| `ninja` | (Build-time) | Parallel compilation |
| `packaging` | (Build-time) | Version management |
| `psutil` | (Build-time) | Resource-aware build job scaling |
| `setuptools` | >= 77.0.3 | Build system |

**Sources:** [pyproject.toml:1-7](), [pyproject.toml:22-24]()

### Optional Dependencies

| Extra | Packages | Purpose |
|-------|----------|---------|
| `diffusers` | `accelerate`, `diffusers` | Stable Diffusion and Flux model support |
| `evals` | `lm-eval`, `inspect-ai`, `modal`, `pytest`, `ruff`, `SQLAlchemy` | Full PTQ evaluation suite and testing |
| `docs` | `mkdocs`, `mkdocs-material`, `mkdocstrings` | Documentation generation |

**Sources:** [pyproject.toml:26-49]()

## Build System Architecture

The following diagram bridges the high-level build logic to the specific code entities in `setup.py` and `pyproject.toml`:

```mermaid
flowchart LR
    subgraph Python_Space ["Build Entry Points"]
        PYP["pyproject.toml"] -- "defines" --> BBE["build-backend: setuptools"]
        SPY["setup.py"] -- "contains" --> CWC["class CachedWheelsCommand"]
        SPY -- "contains" --> NBE["class NinjaBuildExtension"]
    end

    subgraph Logic_Space ["Compilation Logic"]
        CWC -- "calls" --> GWU["get_wheel_url()"]
        NBE -- "overrides" --> BE["BuildExtension.build_extension"]
        BE -- "executes" --> NVCC["nvcc -gencode"]
    end

    subgraph Config_Space ["Target Architectures"]
        GGC["get_cuda_gencodes()"] -- "targets" --> SM100["sm_100a (Blackwell)"]
        GGC -- "targets" --> SM110["sm_110 (Thor)"]
        GGC -- "targets" --> SM120["sm_120 (Rubin)"]
    end

    PYP --> SPY
    SPY --> GGC
    GWU -- "checks" --> GITHUB["GitHub Releases"]
```

**Sources:** [setup.py:52-91](), [setup.py:107-124](), [setup.py:127-138](), [pyproject.toml:1-8]()

### Resource-Aware Compilation

The `NinjaBuildExtension` optimizes the build process by preventing out-of-memory (OOM) errors during heavy template instantiation in CUDA:

1. **Job Calculation**: It calculates `max_num_jobs_memory` by dividing available RAM by 9GB (the estimated peak memory cost per job).
2. **Core Calculation**: It calculates `max_num_jobs_cores` as half of the available CPU threads.
3. **Selection**: It sets `MAX_JOBS` to the minimum of these two values.

**Sources:** [setup.py:170-205]()

### CUDA Kernel Specialization

The build system targets specific hardware capabilities based on the detected `nvcc` version:

- **CUDA >= 12.8**: Enables Blackwell support (`sm_100a`, `sm_103a`).
- **CUDA >= 12.9**: Enables Thor support via `sm_101f`.
- **CUDA >= 13.0**: Enables Thor support via `sm_110f`.

**Sources:** [setup.py:52-91]()

## Verifying Installation

After installation, you can verify the setup by checking the available backends:

```python
import torch
import fouroversix

# Check if C++ extension is loaded
try:
    from fouroversix import _C
    print("C++ Extension: LOADED")
except ImportError:
    print("C++ Extension: NOT FOUND (Falling back to PyTorch/Triton)")

# Verify device compatibility
if torch.cuda.is_available():
    props = torch.cuda.get_device_properties(0)
    print(f"Device: {props.name} (SM {props.major}.{props.minor})")
```

**Sources:** [setup.py:112](), [src/fouroversix/matmul/cutlass/ops.py:118-120]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)

</details>



## Purpose and Scope

This page provides practical examples for using `fouroversix` to quantize models and tensors to NVFP4 format and perform matrix multiplication. The guide covers the core high-level APIs: `quantize_model`, `quantize`, and `quantized_matmul`.

The library provides multiple backends (CUDA, Triton, and PyTorch) and automatically selects the most efficient one based on hardware (e.g., Blackwell GPUs) and requested features like stochastic rounding or 2D block scaling.

**Sources**: [README.md:101-184](), [src/fouroversix/__init__.py:3-12]()

---

## Core API Functions Overview

The `fouroversix` package exposes three primary functions for working with FP4 quantization:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `quantize_model` | Quantize entire model | PyTorch model, `ModelQuantizationConfig` | In-place quantized model |
| `quantize` | Quantize single tensor | High-precision tensor, `QuantizationConfig` | `QuantizedTensor` |
| `quantized_matmul` | Matrix multiplication | Two tensors (FP4 or high-precision) | High-precision result tensor |

**Diagram: API Function Mapping to Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ModelQuant["Quantize Model"]
        TensorQuant["Quantize Tensor"]
        MatMul["Matrix Multiply"]
    end
    
    subgraph "fouroversix API (src/fouroversix/)"
        QuantizeModel["quantize_model()<br/>model/quantize.py"]
        QuantFunc["quantize()<br/>quantize/frontend.py"]
        QMatMul["quantized_matmul()<br/>matmul.py"]
    end
    
    subgraph "Configuration Entities"
        ModelConfig["ModelQuantizationConfig<br/>model/config.py"]
        QuantConfig["QuantizationConfig<br/>quantize/config.py"]
    end
    
    ModelQuant --> QuantizeModel
    TensorQuant --> QuantFunc
    MatMul --> QMatMul
    
    ModelConfig --> QuantizeModel
    QuantConfig --> QuantFunc
```

**Sources**: [src/fouroversix/__init__.py:3-12](), [src/fouroversix/model/quantize.py:101-105](), [src/fouroversix/model/config.py:16-95]()

---

## Model Quantization with quantize_model

The `quantize_model` function iterates through a model's modules and replaces supported high-precision layers (like `nn.Linear`) with quantized versions such as `FourOverSixLinear`.

### Standard Round-to-Nearest (RTN) Quantization

```python
from fouroversix import quantize_model, ModelQuantizationConfig
from transformers import AutoModelForCausalLM

# Load model from Hugging Face
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")

# Standard NVFP4 round-to-nearest quantization
config = ModelQuantizationConfig(scale_rule="static_6")
quantize_model(model, config)
```

### Four Over Six (4/6) Method with MSE Block Selection

By default, `ModelQuantizationConfig` uses the MSE scaling rule, which implements the 4/6 adaptive block scaling method.

```python
from fouroversix import quantize_model
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")

# NVFP4 using 4/6 with MSE block selection (default behavior)
quantize_model(model)
```

**Diagram: quantize_model Execution Flow**

```mermaid
flowchart TD
    Model["nn.Module<br/>(High Precision)"]
    QuantizeModel["quantize_model(model, config)"]
    
    subgraph "Registry Logic (src/fouroversix/model/quantize.py)"
        IterLayers["named_modules() loop"]
        GetCls["QuantizedModule.get_cls(type(module))"]
        CheckReplace["QuantizedModule.should_replace...()"]
    end
    
    subgraph "Module Replacement"
        NewMod["quantized_module = module_cls(...)"]
        SetSub["model.set_submodule(...)"]
    end
    
    QuantModel["Quantized Model<br/>(e.g., contains FourOverSixLinear)"]
    
    Model --> QuantizeModel
    QuantizeModel --> IterLayers
    IterLayers --> GetCls
    GetCls --> CheckReplace
    CheckReplace -->|Yes| NewMod
    NewMod --> SetSub
    SetSub --> QuantModel
```

**Sources**: [README.md:105-117](), [src/fouroversix/model/quantize.py:101-127](), [src/fouroversix/model/config.py:16-95]()

---

## Tensor Quantization with quantize

The `quantize` function converts a high-precision tensor into a `QuantizedTensor` object, which encapsulates the 4-bit data and its associated scales.

### Basic Tensor Quantization

```python
import torch
from fouroversix import quantize, QuantizationConfig

x = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# Default quantization (MSE / 4/6)
x_quantized = quantize(x)

# Access components
# x_quantized.data: Packed 4-bit values
# x_quantized.scale: Block scales
```

### Quantization with Specific Rules

```python
from fouroversix import quantize, QuantizationConfig, ScaleRule

x = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# Force standard static scaling
config = QuantizationConfig(scale_rule=ScaleRule.static_6)
x_quantized = quantize(x, config)
```

**Diagram: QuantizedTensor Structure**

```mermaid
flowchart LR
    Input["Input Tensor<br/>(M, N)<br/>dtype: BF16"]
    
    QuantFunc["quantize(x, config)"]
    
    subgraph "QuantizedTensor (src/fouroversix/quantize/frontend.py)"
        Data["data<br/>Packed NVFP4<br/>dtype: uint8"]
        Scale["scale<br/>Block Scale Factors<br/>dtype: e4m3 / float8"]
    end
    
    Input --> QuantFunc
    QuantFunc --> Data
    QuantFunc --> Scale
```

**Sources**: [README.md:123-133](), [src/fouroversix/quantize/__init__.py:11](), [src/fouroversix/model/config.py:153-154]()

---

## Matrix Multiplication with quantized_matmul

The `quantized_matmul` function is the primary interface for performing GEMM operations. It can accept either high-precision tensors (which it will quantize on-the-fly) or pre-quantized `QuantizedTensor` objects.

### Usage with Mixed or Pre-Quantized Inputs

```python
import torch
from fouroversix import quantize, quantized_matmul

a = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")
b = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# Option 1: Automatic on-the-fly quantization
out1 = quantized_matmul(a, b)

# Option 2: Use pre-quantized tensors for efficiency
a_q = quantize(a)
b_q = quantize(b)
out2 = quantized_matmul(a_q, b_q)
```

**Sources**: [README.md:176-183](), [src/fouroversix/matmul/__init__.py:3]()

---

## Backend Support and Limitations

`fouroversix` implements three different backends for quantization and matrix multiplication. The system automatically selects the backend based on the operation and hardware.

| Backend | Requirements | Best For | Implementation Path |
|---------|--------------|----------|---------------------|
| **CUDA** | Blackwell GPU | High-performance inference | `src/fouroversix/csrc` |
| **Triton** | Blackwell GPU | Training, SR, RHT, 2D Scaling | `src/fouroversix/quantize/triton_kernel.py` |
| **PyTorch** | Any GPU | Reference, Debugging | `src/fouroversix/quantize/reference.py` |

### Manual Backend Override

You can specify backends within the configuration objects if the automatic selection is not desired.

```python
from fouroversix import ModelQuantizationConfig, MatmulBackend, QuantizeBackend

config = ModelQuantizationConfig(
    matmul_backend=MatmulBackend.cutlass,
    quantize_backend=QuantizeBackend.triton
)
```

**Sources**: [README.md:187-195](), [src/fouroversix/model/config.py:44-53]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)

</details>



## Purpose and Scope

This document provides comprehensive reference documentation for the `fouroversix` Python API. It covers the primary user-facing functions for FP4 quantization and computation, along with configuration classes and backend selection options.

The API is organized into three levels of abstraction:
1.  **Model-level**: `quantize_model` for quantizing entire PyTorch models.
2.  **Tensor-level**: `quantize` for quantizing individual tensors into `QuantizedTensor` objects.
3.  **Computation**: `quantized_matmul` for performing matrix multiplication with FP4 data.

For detailed backend implementation information, see [Backend Architecture](#4). For PTQ evaluation workflows, see [PTQ Evaluation System](#5). For installation and setup instructions, see [Getting Started](#2).

**Sources**: [src/fouroversix/__init__.py:1-40](), [README.md:101-184]()

---

## API Overview

The `fouroversix` package provides a layered API that allows users to work at different levels of abstraction. All functions automatically select optimal backends based on available hardware and requested features.

### Main API Functions

| Function | Purpose | Input | Output | Typical Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `quantize_model` | Quantize entire model | PyTorch model + `ModelQuantizationConfig` | Modified model (in-place) | Post-training quantization of LLMs |
| `quantize` | Quantize tensor to FP4 | High-precision tensor + `QuantizationConfig` | `QuantizedTensor` | Custom quantization workflows |
| `quantized_matmul` | Matrix multiplication | Two tensors or `QuantizedTensor`s | High-precision result | Inference/Training with quantized weights |

### Configuration Types

| Type | Purpose | Module |
| :--- | :--- | :--- |
| `ModelQuantizationConfig` | Global configuration for model quantization | `fouroversix.model.config` |
| `QuantizationConfig` | Parameters for individual tensor quantization | `fouroversix.quantize.config` |
| `ScaleRule` | Controls 4/6 adaptive scaling (MSE, static, etc.) | `fouroversix.utils` |
| `RoundStyle` | Controls rounding (Nearest vs. Stochastic) | `fouroversix.utils` |
| `DataType` | Specifies quantization format (NVFP4, BF16, etc.) | `fouroversix.utils` |
| `QuantizeBackend` | Selection of quantization implementation | `fouroversix.utils` |
| `MatmulBackend` | Selection of matrix multiplication implementation | `fouroversix.utils` |

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/config.py:17-95](), [src/fouroversix/quantize/config.py:8-43]()

---

## API Architecture

### Function Relationships and Data Flow

```mermaid
graph TB
    subgraph "Model Level API"
        quantize_model_func["quantize_model()<br/>Model Quantization"]
    end
    
    subgraph "Tensor Level API"
        quantize_func["quantize()<br/>Tensor Quantization"]
    end
    
    subgraph "Computation API"
        quantized_matmul_func["quantized_matmul()<br/>Matrix Multiplication"]
    end
    
    subgraph "Input Data"
        PyTorchModel["PyTorch Model<br/>(nn.Module)"]
        TensorBF16["High-Precision Tensor<br/>(BF16/FP16)"]
        TwoTensors["Two Tensors<br/>(M×K, N×K)"]
    end
    
    subgraph "Quantized Representation"
        QT["QuantizedTensor<br/>(values, scale_factors, amax)"]
    end
    
    subgraph "Output"
        QuantModel["Quantized Model<br/>(FourOverSixLinear)"]
        MatMulResult["Matrix Product<br/>(BF16/FP16)"]
    end
    
    PyTorchModel --> quantize_model_func
    TensorBF16 --> quantize_func
    TwoTensors --> quantized_matmul_func
    
    quantize_model_func --> quantize_func
    quantize_model_func --> QuantModel
    
    quantize_func --> QT
    
    QT --> quantized_matmul_func
    quantized_matmul_func --> MatMulResult
```

**Diagram**: API function relationships showing how `quantize_model` internally uses `quantize`, and how `QuantizedTensor` objects feed into `quantized_matmul`.

**Sources**: [src/fouroversix/model/quantize.py:101-128](), [src/fouroversix/quantize/cuda/backend.py:55-93](), [README.md:174-184]()

---

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Python API - model/quantize.py"
        quantize_model_func["quantize_model()"]
        QuantizedModule_class["QuantizedModule"]
    end
    
    subgraph "Python API - quantize/__init__.py"
        quantize_func["quantize()"]
    end
    
    subgraph "Configuration - utils.py"
        ScaleRule_enum["ScaleRule<br/>.mse / .static_6 / .none"]
        RoundStyle_enum["RoundStyle<br/>.nearest / .stochastic"]
        DataType_enum["DataType<br/>.nvfp4 / .bfloat16"]
        Backend_enums["QuantizeBackend / MatmulBackend"]
    end
    
    subgraph "Exported from __init__.py"
        PublicAPI["fouroversix package exports"]
    end
    
    quantize_model_func --> PublicAPI
    quantize_func --> PublicAPI
    ScaleRule_enum --> PublicAPI
    RoundStyle_enum --> PublicAPI
    DataType_enum --> PublicAPI
    Backend_enums --> PublicAPI
    
    quantize_model_func -.->|"replaces modules with"| QuantizedModule_class
```

**Diagram**: Mapping of API functions and types to their source modules, showing the relationship between user-facing exports and implementation modules.

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/quantize.py:13-98]()

---

## Quantized Representation

All quantization operations in `fouroversix` produce a `QuantizedTensor` object which encapsulates the components required for the Four Over Six (4/6) method:

### QuantizedTensor Components

| Component | Data Type | Purpose |
| :--- | :--- | :--- |
| `values` | `torch.Tensor` (uint8) | Packed 4-bit mantissa values (E2M1 format). |
| `scale_factors` | `torch.Tensor` | Per-block scale factors (e4m3 format). |
| `amax` | `torch.Tensor` | The absolute maximum value of the original tensor. |

### Block Scale Selection

The behavior of `scale_factors` is determined by the `ScaleRule`:

-   **`ScaleRule.none`**: Single scale per tensor.
-   **`ScaleRule.mse`**: Adaptive 4-bit or 6-bit blocks via MSE optimization (the 4/6 method).
-   **`ScaleRule.static_6`**: Force 6-bit scaling for all blocks (standard NVFP4).

When using the 4/6 method (`mse` rule), the system automatically selects between 4-bit and 6-bit block scaling on a per-block basis to minimize quantization error.

**Sources**: [src/fouroversix/quantize/cuda/backend.py:74-93](), [src/fouroversix/model/config.py:58-59](), [README.md:1-9]()

---

## Backend Selection

The `fouroversix` API automatically selects optimal backends based on available hardware (e.g., Blackwell GPU detection) and requested features.

### Backend Priority Order

**Quantization backends**:
1.  `QuantizeBackend.cuda`: Fastest, supports basic inference options. Requires Blackwell. [src/fouroversix/quantize/cuda/backend.py:10-15]()
2.  `QuantizeBackend.triton`: Full feature support (stochastic rounding, RHT, 2D blocks). Requires Blackwell. [README.md:190-191]()
3.  `QuantizeBackend.pytorch`: Reference implementation for any GPU. [README.md:192-193]()

**Matrix multiplication backends**:
1.  `MatmulBackend.cutlass`: Native FP4 operations on Blackwell.
2.  `MatmulBackend.pytorch`: Reference implementation (dequantize + BF16 matmul).

For detailed backend capabilities, see [Backend Architecture](#4).

**Sources**: [src/fouroversix/model/config.py:44-53](), [README.md:187-195]()

---

## Quick Reference Table

### Function Signatures

| Function | Key Parameters | Returns | See Section |
| :--- | :--- | :--- | :--- |
| `quantize_model(model, config, ...)` | `model`, `ModelQuantizationConfig` | `None` (modifies in-place) | [apply_ptq - Model Quantization](#3.1) |
| `quantize(x, config, ...)` | `x`, `QuantizationConfig` | `QuantizedTensor` | [quantize_to_fp4 - Tensor Quantization](#3.2) |
| `quantized_matmul(a, b)` | `a`, `b` (Tensors or `QuantizedTensor`s) | `torch.Tensor` | [fp4_matmul - Matrix Multiplication](#3.3) |

### Configuration Enums

For detailed information about configuration options, see [Configuration and Parameters](#3.4).

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/quantize.py:101-105]()

---

## Usage Patterns

### Pattern 1: Model Quantization

```python
from fouroversix import quantize_model, ModelQuantizationConfig
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-1B")

# Standard NVFP4 round-to-nearest quantization
config = ModelQuantizationConfig(scale_rule="static_6")
quantize_model(model, config)
```

### Pattern 2: Tensor Quantization

```python
from fouroversix import quantize, QuantizationConfig
import torch

x = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# 4/6 adaptive block scaling (default)
x_quantized = quantize(x)
```

### Pattern 3: Matrix Multiplication

```python
from fouroversix import quantized_matmul

# a and b can be BF16 tensors (quantized internally) or QuantizedTensors
out = quantized_matmul(a, b)
```

**Sources**: [README.md:103-184]()

---

## Detailed API Documentation

For comprehensive documentation of each API function and configuration option, see the following subsections:

- [apply_ptq - Model Quantization](#3.1) — Document the `apply_ptq` (aliased as `quantize_model`) function for quantizing entire models.
- [quantize_to_fp4 - Tensor Quantization](#3.2) — Document the `quantize` function for tensor-level quantization.
- [fp4_matmul - Matrix Multiplication](#3.3) — Document the `quantized_matmul` function.
- [Configuration and Parameters](#3.4) — Explain `ScaleRule`, `DataType`, `RoundStyle`, and `ModuleQuantizationConfig`.

**Sources**: [src/fouroversix/__init__.py:1-40](), [src/fouroversix/model/config.py:17-95]()

---

# Page: apply_ptq - Model Quantization

# apply_ptq - Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/modules/gpt_oss.py](src/fouroversix/model/modules/gpt_oss.py)
- [src/fouroversix/model/modules/linear.py](src/fouroversix/model/modules/linear.py)
- [src/fouroversix/model/modules/qwen.py](src/fouroversix/model/modules/qwen.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)

</details>



## Purpose and Scope

This page documents the `quantize_model` function (often referred to as the `apply_ptq` entry point in high-level documentation), which provides model-level quantization for post-training quantization (PTQ) and training workflows. The function quantizes entire PyTorch models (typically transformers) to NVFP4 format by replacing standard modules with specialized `QuantizedModule` implementations like `FourOverSixLinear`.

For tensor-level quantization operations, see [quantize_to_fp4 - Tensor Quantization](#3.2). For matrix multiplication with already-quantized tensors, see [fp4_matmul - Matrix Multiplication](#3.3). For configuration details, see [Configuration and Parameters](#3.4).

**Sources**: [src/fouroversix/__init__.py:1-12](), [src/fouroversix/model/quantize.py:101-105]()

---

## Function Overview

The `quantize_model` function traverses a PyTorch model and replaces supported modules with their quantized counterparts. It uses a registry system to map high-precision modules (e.g., `nn.Linear`) to Four Over Six optimized modules.

```mermaid
graph LR
    Input["Input Model<br/>(nn.Module)"]
    Config["ModelQuantizationConfig"]
    QuantizeModel["quantize_model()<br/>Function"]
    Registry["QuantizedModule<br/>Registry"]
    Replacement["Module Replacement<br/>(set_submodule)"]
    QuantizedModel["Quantized Model<br/>(In-place modified)"]
    
    Input --> QuantizeModel
    Config --> QuantizeModel
    QuantizeModel --> Registry
    Registry --> Replacement
    Replacement --> QuantizedModel
    
    subgraph "Internal Replacements"
        Linear["nn.Linear"] --> FOSLinear["FourOverSixLinear"]
        GptMLP["GptOssMLP"] --> FOSGptMLP["FourOverSixGptOssMLP"]
        QwenExp["Qwen3_5MoeExperts"] --> FOSQwenExp["FourOverSixQwenExperts"]
    end
```

**Diagram**: High-level flow of the model quantization process using the module registry.

**Sources**: [src/fouroversix/model/quantize.py:101-128](), [src/fouroversix/model/modules/linear.py:1-14](), [src/fouroversix/model/modules/gpt_oss.py:20-22]()

---

## Function Signature and Parameters

```python
def quantize_model(
    model: nn.Module,
    config: ModelQuantizationConfig,
    **kwargs: dict[str, Any],
) -> None
```

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `nn.Module` | Required | PyTorch model to quantize (modified in-place). |
| `config` | `ModelQuantizationConfig` | Required | Comprehensive configuration object for model-wide and per-module settings. |
| `**kwargs` | `dict[str, Any]` | - | Additional arguments passed to the constructors of the quantized modules. |

### Configuration Object: `ModuleQuantizationConfig`

The behavior of each quantized module is governed by `ModuleQuantizationConfig`. Key attributes include:

| Attribute | Type | Description |
|-----------|------|-------------|
| `dtype` | `DataType` | Default quantization type (e.g., `nvfp4`). |
| `scale_rule` | `ScaleRule` | Default scaling strategy (e.g., `mse` for 4/6 method). |
| `pseudo_quantize` | `bool` | If True, uses high-precision math with simulated quantization. |
| `matmul_backend` | `MatmulBackend` | Specifies the compute engine (Triton, CUDA, etc.). |
| `quartet_ii_dtype` | `DataType` | Enables **Quartet II** training algorithm if set. |

**Sources**: [src/fouroversix/model/config.py:17-95](), [src/fouroversix/model/quantize.py:101-105]()

---

## Quantization Process

The quantization process implements an in-place replacement of the model's submodule tree:

```mermaid
graph TB
    Start["quantize_model(model, config)"]
    Iter["Iterate named_modules()"]
    CheckExclude{"In modules_to_not_convert?"}
    GetCls["QuantizedModule.get_cls(type(module))"]
    CheckReplace{"Should replace?"}
    Instantiate["Create QuantizedModule instance"]
    SetSub["model.set_submodule(name, new_mod)"]

    Start --> Iter
    Iter --> CheckExclude
    CheckExclude -- "No" --> GetCls
    CheckExclude -- "Yes" --> Iter
    GetCls --> CheckReplace
    CheckReplace -- "Yes" --> Instantiate
    Instantiate --> SetSub
    SetSub --> Iter
    CheckReplace -- "No" --> Iter
```

**Diagram**: The internal loop of `quantize_model` showing how it filters and replaces submodules.

### Module Replacement
1. **Registry Lookup**: For every module in the model, the system checks `QuantizedModule._registry` to see if a quantized version exists for that class type [src/fouroversix/model/quantize.py:114-117]().
2. **Configuration Mapping**: The `ModelQuantizationConfig` provides a `get_module_config(module_name)` method to resolve specific settings for that layer [src/fouroversix/model/quantize.py:124-125]().
3. **In-place Update**: The original module is replaced using `model.set_submodule`, ensuring the parent's reference is updated [src/fouroversix/model/quantize.py:127]().

**Sources**: [src/fouroversix/model/quantize.py:101-128](), [src/fouroversix/model/config.py:153-154]()

---

## Quantized Module Implementations

### FourOverSixLinear
This is the primary module for standard linear layers. It utilizes `FourOverSixLinearFunction` (a `torch.autograd.Function`) to handle quantization during both forward and backward passes.

*   **Forward Pass**: Quantizes activations and weights (if not pre-quantized) and calls `quantized_matmul` [src/fouroversix/model/modules/linear.py:44-94]().
*   **Backward Pass (Quartet II)**: If `quartet_ii_dtype` is configured, it applies the **Quartet II** algorithm using Random Hadamard Transforms (RHT) and specialized Triton kernels for gradient quantization [src/fouroversix/model/modules/linear.py:107-202]().

### Mixture-of-Experts (MoE) Support
The library provides specialized quantized modules for MoE architectures:
*   **FourOverSixGptOssMLP**: Replacement for `GptOssMLP`, handling expert routing and quantized expert execution [src/fouroversix/model/modules/gpt_oss.py:21-67]().
*   **FourOverSixQwenExperts**: Optimized for Qwen 3.5 MoE, utilizing `_grouped_linear` for efficient expert computation [src/fouroversix/model/modules/qwen.py:24-110]().

**Sources**: [src/fouroversix/model/modules/linear.py:40-202](), [src/fouroversix/model/modules/gpt_oss.py:20-67](), [src/fouroversix/model/modules/qwen.py:23-110]()

---

## Usage Examples

### Standard PTQ (Inference)
To quantize a model for inference using the 4/6 method (MSE scaling):

```python
from fouroversix import quantize_model, ModelQuantizationConfig, DataType, ScaleRule

# Define configuration
config = ModelQuantizationConfig(
    dtype=DataType.nvfp4,
    scale_rule=ScaleRule.mse  # Enables 4/6 adaptive scaling
)

# Quantize in-place
quantize_model(model, config)
```

### Training with Quartet II
To enable FP4 training with the Quartet II algorithm:

```python
from fouroversix import quantize_model, ModelQuantizationConfig, DataType

config = ModelQuantizationConfig(
    dtype=DataType.nvfp4,
    quartet_ii_dtype=DataType.nvfp4, # Enables Quartet II backward pass
    gradient_round_style="stochastic"
)

quantize_model(model, config)
```

**Sources**: [src/fouroversix/model/config.py:17-71](), [src/fouroversix/model/modules/linear.py:107-112]()

---

## Relationship to Tensor-Level API

The model-level API serves as an orchestration layer for the tensor-level functions.

| Model Entity | calls | Tensor Entity |
|--------------|-------|---------------|
| `FourOverSixLinear.forward` | -> | `fouroversix.quantize.quantize` |
| `FourOverSixLinear.forward` | -> | `fouroversix.matmul.quantized_matmul` |
| `FourOverSixLinear.backward`| -> | `fouroversix.kernels.triton.quartet_ii` |
| `FourOverSixQwenExperts`    | -> | `fouroversix.quantize.dequantize` |

**Sources**: [src/fouroversix/model/modules/linear.py:6-14](), [src/fouroversix/model/modules/qwen.py:169-174](), [src/fouroversix/model/modules/gpt_oss.py:4-10]()

---

# Page: quantize_to_fp4 - Tensor Quantization

# quantize_to_fp4 - Tensor Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/quantize/backend.py](src/fouroversix/quantize/backend.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)
- [src/fouroversix/quantize/frontend.py](src/fouroversix/quantize/frontend.py)
- [src/fouroversix/quantize/quantized_tensor.py](src/fouroversix/quantize/quantized_tensor.py)

</details>



## Purpose and Scope

This page documents the `quantize` (referred to as `quantize_to_fp4` in the user-facing documentation) function, which provides tensor-level quantization to FP4 formats (NVFP4 or MXFP4). This function is the core quantization primitive used throughout the `fouroversix` library.

For model-level quantization (which applies tensor quantization to all layers), see [apply_ptq](3.1). For performing matrix multiplication with quantized tensors, see [fp4_matmul](3.3).

## Function Overview

The `quantize` function converts a high-precision tensor (BF16 or FP16) into a `QuantizedTensor` object [src/fouroversix/quantize/quantized_tensor.py:11-140](). This object encapsulates packed 4-bit values, scale factors, and metadata required for dequantization and hardware-accelerated matrix multiplication. The function automatically selects the optimal backend implementation based on available hardware and requested features [src/fouroversix/quantize/frontend.py:103-116]().

**Location**: [src/fouroversix/quantize/frontend.py:19-125]()

## Function Signature

```python
def quantize(
    x: torch.Tensor,
    config: QuantizationConfig | None = None,
) -> QuantizedTensor | torch.Tensor:
```

**Sources**: [src/fouroversix/quantize/frontend.py:19-22]()

## Parameters

### Configuration Object: `QuantizationConfig`

The quantization behavior is controlled by the `QuantizationConfig` dataclass [src/fouroversix/quantize/config.py:8-43]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `backend` | `QuantizeBackend \| None` | `None` | Backend implementation to use. If `None`, automatically selects the fastest supported backend. |
| `scale_rule` | `ScaleRule` | `ScaleRule.mse` | Controls block scale selection. Use `ScaleRule.mse` to enable the Four Over Six (4/6) method with MSE-based adaptive scaling. |
| `block_scale_2d` | `bool` | `False` | Whether to use 2D block scaling (16x16 chunks) instead of 1D (1x16). |
| `dtype` | `DataType` | `DataType.nvfp4` | The data type to quantize to (e.g., `nvfp4`, `mxfp4`, `if4`). |
| `round_style` | `RoundStyle` | `RoundStyle.nearest` | Rounding style: `nearest` or `stochastic`. |
| `rht` | `bool` | `False` | If `True`, applies the random Hadamard transform prior to quantization. |
| `transpose` | `bool` | `False` | If `True`, the output will be a quantized version of the transposed input. |
| `pseudo_quantize` | `bool` | `False` | If `True`, returns a high-precision tensor (simulated quantization) instead of a `QuantizedTensor`. |

**Sources**: [src/fouroversix/quantize/config.py:8-43](), [src/fouroversix/quantize/frontend.py:87-92]()

## Return Value: `QuantizedTensor`

The function typically returns a `QuantizedTensor` [src/fouroversix/quantize/quantized_tensor.py:11-12]() which contains:

| Component | Type | Description |
|-----------|------|-------------|
| `values` | `torch.Tensor` | Packed 4-bit values (e.g., E2M1 for FP4). Shape is padded for Blackwell hardware requirements [src/fouroversix/quantize/quantized_tensor.py:88-97](). |
| `scale_factors` | `torch.Tensor` | Scale factors, often stored in a specialized "blocked" layout for Blackwell hardware [src/fouroversix/quantize/quantized_tensor.py:102-121](). |
| `amax` | `torch.Tensor` | Per-tensor absolute maximum value used for NVFP4 normalization [src/fouroversix/quantize/quantized_tensor.py:139](). |

**Sources**: [src/fouroversix/quantize/quantized_tensor.py:11-30](), [src/fouroversix/quantize/quantized_tensor.py:137-139]()

## Backend Selection Process

### Automatic Backend Selection

When `config.backend=None` (default), the function automatically selects the fastest backend that supports the requested features [src/fouroversix/quantize/frontend.py:103-116]().

```mermaid
flowchart TD
    Start["quantize(x, config)"] --> CheckSpecified{"config.backend<br/>specified?"}
    
    CheckSpecified -->|"Yes"| Validate["Validate backend<br/>via can_quantize()"]
    CheckSpecified -->|"No"| LoopBackends["Iterate Backends:<br/>CUDA -> Triton -> PyTorch"]
    
    LoopBackends --> CheckCUDA["CUDAQuantizeBackend.can_quantize()"]
    CheckCUDA -->|"Supported"| UseCUDA["Use CUDA Backend"]
    
    CheckCUDA -->|"Not supported"| CheckTriton["TritonQuantizeBackend.can_quantize()"]
    CheckTriton -->|"Supported"| UseTriton["Use Triton Backend"]
    
    CheckTriton -->|"Not supported"| CheckPyTorch["PyTorchQuantizeBackend.can_quantize()"]
    CheckPyTorch -->|"Supported"| UsePyTorch["Use PyTorch Backend"]
    
    Validate -->|"Valid"| Execute["Execute Backend.quantize()"]
    Validate -->|"Invalid"| Error["Raise ValueError"]
    
    UseCUDA --> Execute
    UseTriton --> Execute
    UsePyTorch --> Execute
    
    Execute --> Return["Return QuantizedTensor"]
```

**Diagram: Backend Selection Logic**
Sources: [src/fouroversix/quantize/frontend.py:101-125]()

### Backend Support Matrix

| Feature | CUDA Backend | Triton Backend | PyTorch Backend |
|---------|--------------|----------------|-----------------|
| **Hardware** | Blackwell (SM 100/120) | Blackwell (SM 100/120) | Any GPU |
| **DType** | `nvfp4` only | All | All |
| **Rounding** | `nearest` only | All (Stochastic on SM100) | All |
| **4/6 MSE** | ✓ | ✓ | ✓ |
| **RHT** | ✗ | ✓ | ✓ |
| **2D Scaling** | ✗ | ✓ | ✓ |
| **Performance**| Fastest | Fast | Reference |

**Sources**: [src/fouroversix/quantize/cuda/backend.py:45-52](), [src/fouroversix/quantize/frontend.py:61-83]()

## Quantization Data Flow

The diagram below maps the Python frontend to the underlying implementation entities.

```mermaid
graph TD
    subgraph "Python Frontend Space"
        UserCall["quantize(x, config)"]
        Frontend["src/fouroversix/quantize/frontend.py"]
        Config["QuantizationConfig"]
    end

    subgraph "Implementation Entity Space"
        CUDA_B["CUDAQuantizeBackend"]
        TRITON_B["TritonQuantizeBackend"]
        PYTORCH_B["PyTorchQuantizeBackend"]
        
        C_OPS["fouroversix._C.quantize"]
        TRITON_K["triton_kernel"]
    end

    UserCall --> Frontend
    Frontend --> Config
    Frontend -- "dispatches to" --> CUDA_B
    Frontend -- "dispatches to" --> TRITON_B
    Frontend -- "dispatches to" --> PYTORCH_B

    CUDA_B -- "calls" --> C_OPS
    TRITON_B -- "calls" --> TRITON_K
    
    C_OPS -- "returns" --> QT["QuantizedTensor"]
    TRITON_K -- "returns" --> QT
```

**Diagram: Frontend to Implementation Mapping**
Sources: [src/fouroversix/quantize/frontend.py:11-16](), [src/fouroversix/quantize/cuda/backend.py:72-83](), [src/fouroversix/quantize/frontend.py:125]()

## Common Usage Patterns

### Basic 4/6 MSE Quantization

```python
import torch
from fouroversix.quantize import quantize, QuantizationConfig

x = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")
# Default uses NVFP4 and MSE scale selection (4/6)
x_quant = quantize(x) 
```
**Sources**: [src/fouroversix/quantize/frontend.py:30-33](), [src/fouroversix/quantize/config.py:35-43]()

### Stochastic Rounding for Training

```python
config = QuantizationConfig(round_style="stochastic")
x_quant = quantize(x, config)
```
**Sources**: [src/fouroversix/quantize/frontend.py:45-49]()

### Using Random Hadamard Transform (RHT)

```python
config = QuantizationConfig(rht=True)
x_quant = quantize(x, config)
```
**Sources**: [src/fouroversix/quantize/frontend.py:53-59]()

## Implementation Details

### CUDA Backend Implementation
The `CUDAQuantizeBackend` [src/fouroversix/quantize/cuda/backend.py:10]() interacts directly with the C++ extension. It requires the input to be on a Blackwell device [src/fouroversix/quantize/cuda/backend.py:24]() and uses `nearest` rounding [src/fouroversix/quantize/cuda/backend.py:48]().

### Data Padding and Layout
The `QuantizedTensor` constructor automatically handles Blackwell-specific padding [src/fouroversix/quantize/quantized_tensor.py:65-79]().
- **Rows**: Padded to multiples of 128.
- **Columns**: Padded to `4 * block_size` (e.g., 64 for FP4).
- **Scale Factors**: If the backend provides raw scales, they are converted to the "blocked" layout required by Blackwell hardware [src/fouroversix/quantize/quantized_tensor.py:120-121]().

**Sources**: [src/fouroversix/quantize/quantized_tensor.py:65-121]()

### Dequantization
Dequantization is handled by the backend's `dequantize` method [src/fouroversix/quantize/backend.py:89-160](). It performs:
1. Unpacking of 4-bit values [src/fouroversix/quantize/backend.py:175-188]().
2. Scale factor expansion [src/fouroversix/quantize/backend.py:136-139]().
3. Normalization constant application for NV formats [src/fouroversix/quantize/backend.py:141-155]().

**Sources**: [src/fouroversix/quantize/backend.py:89-189]()

---

# Page: fp4_matmul - Matrix Multiplication

# fp4_matmul - Matrix Multiplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/__init__.py](src/fouroversix/matmul/__init__.py)
- [src/fouroversix/matmul/frontend.py](src/fouroversix/matmul/frontend.py)
- [src/fouroversix/matmul/pytorch.py](src/fouroversix/matmul/pytorch.py)
- [src/fouroversix/quantize/pytorch/backend.py](src/fouroversix/quantize/pytorch/backend.py)

</details>



## Purpose and Scope

The `quantized_matmul` function (referred to in earlier versions and documentation as `fp4_matmul`) performs matrix multiplication operations using FP4-quantized tensors. This function serves as the primary interface for computing matrix products with 4-bit floating-point operands, supporting both direct high-precision input and pre-quantized `QuantizedTensor` input patterns.

**Sources**: [src/fouroversix/matmul/frontend.py:18-27](), [src/fouroversix/matmul/__init__.py:1-4]()

## Function Signature and Usage Patterns

The `quantized_matmul` function supports two distinct calling patterns depending on whether tensors are already quantized or need to be quantized during the operation.

```mermaid
graph TB
    subgraph "Pattern 1: Direct High-Precision Input"
        DirectInput["Input: a (M×K), b (N×K)<br/>type: torch.Tensor"]
        DirectCall["quantized_matmul(a, b)"]
        DirectQuant["quantize(tensor, config)<br/>Automatic Quantization"]
        DirectGEMM["Backend.quantized_matmul(...)"]
        DirectOutput["Output: torch.Tensor<br/>dtype: out_dtype"]
    end
    
    subgraph "Pattern 2: Pre-Quantized Input"
        PreQuantInput["Input: a, b<br/>type: QuantizedTensor"]
        PreQuantCall["quantized_matmul(a, b)"]
        PreQuantGEMM["Backend.quantized_matmul(...)"]
        PreQuantOutput["Output: torch.Tensor<br/>dtype: out_dtype"]
    end
    
    DirectInput --> DirectCall
    DirectCall --> DirectQuant
    DirectQuant --> DirectGEMM
    DirectGEMM --> DirectOutput
    
    PreQuantInput --> PreQuantCall
    PreQuantCall --> PreQuantGEMM
    PreQuantGEMM --> PreQuantOutput
```

**Diagram**: Two calling patterns for quantized_matmul - direct input with automatic quantization versus pre-quantized `QuantizedTensor` input.

**Sources**: [src/fouroversix/matmul/frontend.py:31-57](), [src/fouroversix/matmul/frontend.py:92-102]()

### Pattern 1: Direct High-Precision Input

In this pattern, users pass high-precision `torch.Tensor` objects. The function automatically invokes `quantize` for both inputs before performing the matrix multiplication.

```python
import torch
from fouroversix.matmul import quantized_matmul

a = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")
b = torch.randn(1024, 1024, dtype=torch.bfloat16, device="cuda")

# Automatic quantization and multiplication
out = quantized_matmul(a, b)
```

**Sources**: [src/fouroversix/matmul/frontend.py:39-45](), [src/fouroversix/matmul/frontend.py:95-96]()

### Pattern 2: Pre-Quantized Input

In this pattern, users provide `QuantizedTensor` objects. This is more efficient when the same quantized weights are used across multiple inference passes.

```python
from fouroversix.quantize import quantize
from fouroversix.matmul import quantized_matmul

a_quantized = quantize(a)
b_quantized = quantize(b)

# Multiply using pre-quantized objects
out = quantized_matmul(a_quantized, b_quantized)
```

**Sources**: [src/fouroversix/matmul/frontend.py:47-57]()

## Parameters

The function `quantized_matmul` accepts the following arguments:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `input` | `torch.Tensor \| QuantizedTensor` | Yes | The first tensor (activation) to be multiplied. |
| `other` | `torch.Tensor \| QuantizedTensor` | Yes | The second tensor (weight) to be multiplied. |
| `backend` | `MatmulBackend \| None` | No | Backend selection. If `None`, it is auto-selected based on hardware support. |
| `input_config` | `QuantizationConfig \| None` | No | Config for `input` if it is high-precision. |
| `other_config` | `QuantizationConfig \| None` | No | Config for `other` if it is high-precision. |
| `out_dtype` | `DataType` | No | Output data type. Defaults to `DataType.bfloat16`. |
| `**kwargs` | `dict[str, Any]` | No | Additional keyword arguments passed to the backend implementation. |

**Sources**: [src/fouroversix/matmul/frontend.py:70-85]()

## Backend Selection

The function uses the `MatmulBackend` enum to select between different implementation strategies. When `backend=None` (default), automatic selection iterates through available backends and calls `is_supported` to find the first compatible one.

```mermaid
graph TD
    [quantized_matmul] --> CheckInType{"input/other type?"}
    CheckInType -->|"torch.Tensor"| CallQuant["quantize(tensor, config)"]
    CheckInType -->|"QuantizedTensor"| CheckBackend{"backend == None?"}
    CallQuant --> CheckBackend
    
    CheckBackend -->|"Yes"| LoopBackends["Iterate AVAILABLE_BACKENDS"]
    CheckBackend -->|"No"| ValidateBackend["AVAILABLE_BACKENDS[backend].is_supported(...)"]
    
    LoopBackends --> CheckSupport["Backend.is_supported(...)"]
    CheckSupport -->|"True"| SetBackend["Selected Backend"]
    
    ValidateBackend -->|"True"| ExecBackend["Backend.quantized_matmul(...)"]
    SetBackend --> ExecBackend
    
    ExecBackend --> Return["Return torch.Tensor"]
```

**Diagram**: Backend selection and execution flow within the `quantized_matmul` frontend.

**Sources**: [src/fouroversix/matmul/frontend.py:104-132]()

### Backend Priority Order

The automatic backend selection follows this priority order:

1. **CUTLASS**: Fast native FP4 kernels. Requires a Blackwell GPU.
2. **Triton**: Triton-based implementation.
3. **PyTorch**: Reference implementation that dequantizes and performs high-precision multiplication.

**Sources**: [src/fouroversix/matmul/frontend.py:105-114](), [src/fouroversix/matmul/frontend.py:59-67]()

## Backend Implementations

### PyTorch Matmul Backend

The `PyTorchMatmulBackend` provides a portable fallback. It dequantizes both inputs to `float32` and performs a standard matrix multiplication to simulate the accumulation behavior of hardware FP4 units.

```mermaid
graph LR
    subgraph "PyTorchMatmulBackend.quantized_matmul"
        InputA["input: QuantizedTensor"]
        InputB["other: QuantizedTensor"]
        
        DequantA["dequantize(input, float32)"]
        DequantB["dequantize(other, float32)"]
        
        Dot["torch.matmul(A, B.T)"]
        
        Slice["Slice to original_shape"]
        Cast["Cast to out_dtype"]
        
        Output["Result: torch.Tensor"]
    end
    
    InputA --> DequantA
    InputB --> DequantB
    DequantA --> Dot
    DequantB --> Dot
    Dot --> Slice
    Slice --> Cast
    Cast --> Output
```

**Diagram**: Logic flow of the PyTorch reference matmul backend.

**Sources**: [src/fouroversix/matmul/pytorch.py:8-52]()

#### Implementation Details
- **Dequantization**: Both operands are dequantized to `torch.float32` using the `dequantize` utility [src/fouroversix/matmul/pytorch.py:45-46]().
- **Multiplication**: The operation performed is `input @ other.T` [src/fouroversix/matmul/pytorch.py:44-47]().
- **Padding Handling**: If the input tensors were padded during quantization (e.g., to meet block size requirements), the result is sliced back to the `original_shape` stored in the `QuantizedTensor` [src/fouroversix/matmul/pytorch.py:42-50]().

### Other Backends

- **CUTLASS Backend**: Utilizes native hardware acceleration on Blackwell GPUs. It is the preferred backend for performance [src/fouroversix/matmul/frontend.py:63-64]().
- **Triton Backend**: Implements the matrix multiplication using Triton kernels, providing a balance between portability and performance [src/fouroversix/matmul/frontend.py:13]().

**Sources**: [src/fouroversix/matmul/frontend.py:11-15]()

---

# Page: Configuration and Parameters

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ptq/utils.py](scripts/ptq/utils.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)
- [src/fouroversix/utils.py](src/fouroversix/utils.py)

</details>



This page documents the configuration enumerations and parameters used throughout the `fouroversix` library. These configuration options control quantization behavior, rounding modes, data formats, and backend selection.

## Configuration Parameter Overview

The `fouroversix` library uses several enumerations and parameters to configure quantization and matrix multiplication operations. These parameters control the accuracy-performance trade-off, enable advanced features, and allow users to select specific backend implementations.

```mermaid
graph TB
    subgraph "API Entry Points"
        apply_ptq["apply_ptq()"]
        quantize["quantize()"]
        quantized_matmul["quantized_matmul()"]
    end
    
    subgraph "Quantization Configuration"
        ScaleRule["ScaleRule"]
        DataType["DataType"]
        RoundStyle["RoundStyle"]
        block_scale_2d["block_scale_2d: bool"]
        rht["rht: bool"]
        transpose["transpose: bool"]
    end
    
    subgraph "Model Configuration"
        ModuleQuantizationConfig["ModuleQuantizationConfig"]
        ModelQuantizationConfig["ModelQuantizationConfig"]
    end
    
    subgraph "Backend Selection"
        QuantizeBackend["QuantizeBackend"]
        MatmulBackend["MatmulBackend"]
    end
    
    apply_ptq --> ModelQuantizationConfig
    ModelQuantizationConfig --> ModuleQuantizationConfig
    ModuleQuantizationConfig --> ScaleRule
    
    quantize --> ScaleRule
    quantize --> DataType
    quantize --> RoundStyle
    quantize --> QuantizeBackend
    
    quantized_matmul --> MatmulBackend
```

**Sources:** [src/fouroversix/model/config.py:16-95](), [src/fouroversix/quantize/config.py:7-43](), [src/fouroversix/__init__.py:22-40]()

## ScaleRule (formerly BlockScaleSelectionRule)

The `ScaleRule` enumeration (imported as `ScaleRule` in the codebase) controls how block scale factors are selected during quantization. This is the primary configuration parameter for enabling the Four Over Six (4/6) method.

### Enumeration Values

| Value | Description | Use Case |
|-------|-------------|----------|
| `static_6` | Fixed scale factor of 6 for all blocks | Standard NVFP4 quantization, default for some formats |
| `mse` | MSE-based adaptive selection between scale 4 and 6 | Four Over Six method for improved accuracy |
| `max` | Uses the maximum value in the block for scaling | Standard min-max quantization logic |

The `mse` rule enables the Four Over Six method, which adaptively selects between scale factors of 4 and 6 for each quantization block based on mean squared error [src/fouroversix/model/config.py:90]().

### Usage Examples

```python
from fouroversix import ScaleRule, quantize

# Four Over Six method with MSE selection
quantized_tensor = quantize(
    x,
    scale_rule=ScaleRule.mse
)
```

**Sources:** [src/fouroversix/utils.py:137-176](), [src/fouroversix/model/config.py:58-59](), [src/fouroversix/quantize/config.py:42]()

## DataType

The `DataType` enumeration specifies the data format for quantization and model outputs. It covers a wide range of formats including standard floating point and block-scaled formats like NVFP4 and MXFP4.

### Format Categories

| Category | Formats | Characteristics |
|-------|-------------|-----------------|
| **High Precision** | `bfloat16`, `float16`, `float32` | Standard PyTorch dtypes [src/fouroversix/utils.py:185-189]() |
| **NVIDIA FP4** | `nvfp4`, `nvfp4_bs8` | Uses E2M1 encoding with block sizes of 16 or 8 [src/fouroversix/utils.py:56-57]() |
| **OCP MXFP4** | `mxfp4`, `mxfp4_bs8` | Microscaling format with block sizes of 32 or 8 [src/fouroversix/utils.py:50-51]() |
| **Integer** | `nvint4`, `nvint8`, `if4` | 4-bit integer formats with block scaling [src/fouroversix/utils.py:33-38]() |

### Format Specifications

The `DataType` class provides properties to inspect format-specific details:
- `block_size`: Returns the hardware-specific block size (e.g., 16 for `nvfp4`, 32 for `mxfp4`) [src/fouroversix/utils.py:44-71]().
- `quantized_value_type`: Returns the underlying value encoding (e.g., `fp4`, `int4`) [src/fouroversix/utils.py:74-104]().
- `scale_type`: Identifies the scaling standard used (e.g., `mx` for OCP, `nv` for NVIDIA) [src/fouroversix/utils.py:107-134]().

**Sources:** [src/fouroversix/utils.py:13-190]()

## RoundStyle

The `RoundStyle` enumeration controls the rounding behavior during quantization.

| Value | Description | Backend Support |
|-------|-------------|-----------------|
| `nearest` | Round-to-nearest, deterministic quantization | All backends (default for inference) |
| `stochastic` | Stochastic rounding for unbiased training | Triton, PyTorch (not CUDA) |

### Usage in Model Config

In `ModuleQuantizationConfig`, different rounding styles can be set for activations, weights, and gradients:
- `activation_round_style`: Defaults to `RoundStyle.nearest` [src/fouroversix/model/config.py:74]().
- `weight_round_style`: Defaults to `RoundStyle.nearest` [src/fouroversix/model/config.py:92]().
- `gradient_round_style`: Defaults to `RoundStyle.stochastic` [src/fouroversix/model/config.py:81]().

**Sources:** [src/fouroversix/model/config.py:73-95](), [src/fouroversix/quantize/cuda/backend.py:48]()

## Advanced Quantization Parameters

These parameters are part of the `QuantizationConfig` used by the `quantize` function.

### block_scale_2d

If `True`, scale factors are computed across 16x16 chunks of the input rather than 1x16 chunks [src/fouroversix/quantize/config.py:16-19](). This is useful for weight matrices during training to ensure symmetry between $W$ and $W^T$.

### rht (Random Hadamard Transform)

If `True`, a random Hadamard transform is applied to the input prior to quantization to decorrelate activations [src/fouroversix/quantize/config.py:24-25]().

### transpose

If `True`, the output is a quantized version of the transposed input [src/fouroversix/quantize/config.py:28-31](). This is helpful for training since `quantized_matmul` requires row-major format for both operands.

**Sources:** [src/fouroversix/quantize/config.py:7-43](), [src/fouroversix/quantize/cuda/backend.py:49-52]()

## Backend Selection Enumerations

### QuantizeBackend

Controls the implementation used for the `quantize` operation [src/fouroversix/utils.py:206-215]().

| Value | Requirements | Capabilities |
|-------|--------------|--------------|
| `cuda` | Blackwell GPU | Fast, but no stochastic rounding or RHT [src/fouroversix/quantize/cuda/backend.py:11-15]() |
| `triton` | Blackwell GPU | Full feature support (RHT, stochastic rounding) |
| `pytorch` | Any GPU | Reference implementation, slow |

### MatmulBackend

Controls the implementation for `quantized_matmul` [src/fouroversix/utils.py:192-203]().

| Value | Implementation | Requirements |
|-------|----------------|--------------|
| `cutlass` | Native FP4 GEMM | Blackwell GPU (SM 100+) |
| `triton` | Triton-based GEMM | Blackwell GPU |
| `pytorch` | Dequantize + FP32 Matmul | Any GPU |

**Sources:** [src/fouroversix/utils.py:192-215](), [src/fouroversix/quantize/cuda/backend.py:10-52]()

## Model Quantization Configuration

The `ModuleQuantizationConfig` class aggregates these parameters for model-level application.

```mermaid
classDiagram
    class ModuleQuantizationConfig {
        +DataType dtype
        +DataType output_dtype
        +ScaleRule scale_rule
        +RoundStyle activation_round_style
        +RoundStyle gradient_round_style
        +bool weight_scale_2d
        +bool pseudo_quantize
        +MatmulBackend matmul_backend
        +QuantizeBackend quantize_backend
        +get_activation_config()
        +get_weight_config()
    }
```

### Key Logic: `__post_init__`
The config class handles default propagation. If specific activation or weight dtypes are not provided, they fall back to the general `dtype` [src/fouroversix/model/config.py:145-147](). Similarly, scaling rules fall back to the general `scale_rule` [src/fouroversix/model/config.py:149-151]().

**Sources:** [src/fouroversix/model/config.py:16-152]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/backend.py](src/fouroversix/matmul/backend.py)
- [src/fouroversix/matmul/cutlass/backend.py](src/fouroversix/matmul/cutlass/backend.py)
- [src/fouroversix/matmul/frontend.py](src/fouroversix/matmul/frontend.py)
- [src/fouroversix/matmul/pytorch.py](src/fouroversix/matmul/pytorch.py)
- [src/fouroversix/quantize/backend.py](src/fouroversix/quantize/backend.py)
- [src/fouroversix/quantize/frontend.py](src/fouroversix/quantize/frontend.py)
- [src/fouroversix/quantize/pytorch/backend.py](src/fouroversix/quantize/pytorch/backend.py)
- [src/fouroversix/quantize/transformer_engine.py](src/fouroversix/quantize/transformer_engine.py)

</details>



This document describes the backend abstraction layer that enables `fouroversix` to support multiple implementation strategies for FP4 quantization and matrix multiplication operations. The backend system provides automatic selection of optimal implementations based on hardware capabilities and feature requirements.

For information about using the quantization APIs, see [API Reference](#3). For details about specific backend implementations (CUDA kernels, Triton kernels, etc.), see [Implementation Details](#6).

---

## Backend Abstraction Overview

The `fouroversix` backend system consists of two primary abstractions implemented through base classes and enumeration-driven dispatch:

- **`MatmulBackendBase`**: Base class for FP4 matrix multiplication implementations [src/fouroversix/matmul/backend.py:8-57]().
- **`QuantizeBackendBase`**: Base class for tensor quantization to FP4 formats [src/fouroversix/quantize/backend.py:16-231]().

The system evaluates GPU capabilities (specifically targeting Blackwell architecture), feature requirements (like stochastic rounding or RHT), and compiled extension availability to choose the fastest compatible implementation.

```mermaid
graph TB
    subgraph "User API Layer"
        quantize["quantize()"]
        quantized_matmul["quantized_matmul()"]
    end
    
    subgraph "Backend Dispatch"
        Q_Dispatch["quantize logic"]
        M_Dispatch["quantized_matmul logic"]
        auto_select_q["Automatic Selection"]
        auto_select_m["Automatic Selection"]
    end
    
    subgraph "Quantization Backends"
        cuda_q["CUDAQuantizeBackend"]
        triton_q["TritonQuantizeBackend"]
        pytorch_q["PyTorchQuantizeBackend"]
        te_q["TransformerEngineQuantizeBackend"]
    end
    
    subgraph "Matmul Backends"
        cutlass_m["CUTLASSMatmulBackend"]
        triton_m["TritonMatmulBackend"]
        pytorch_m["PyTorchMatmulBackend"]
    end
    
    quantize --> Q_Dispatch
    Q_Dispatch --> auto_select_q
    auto_select_q --> cuda_q
    auto_select_q --> triton_q
    auto_select_q --> pytorch_q
    
    quantized_matmul --> M_Dispatch
    M_Dispatch --> auto_select_m
    auto_select_m --> cutlass_m
    auto_select_m --> triton_m
    auto_select_m --> pytorch_m
```

**Sources**: [src/fouroversix/matmul/frontend.py:11-132](), [src/fouroversix/quantize/frontend.py:11-126](), [src/fouroversix/matmul/backend.py:8-57](), [src/fouroversix/quantize/backend.py:16-231]()

---

## Matmul Backend System

The `MatmulBackend` enum (referenced in [src/fouroversix/utils]()) defines implementations for performing matrix multiplication (`a @ b.T`) with FP4-quantized tensors.

### Backend Options

| Backend | Description | Hardware Requirement | Performance |
|---------|-------------|---------------------|-------------|
| `cutlass` | CUTLASS library GEMM kernels with native FP4 operations [src/fouroversix/matmul/cutlass/backend.py:9-13]() | Blackwell GPU (SM 10.0+) [src/fouroversix/matmul/cutlass/backend.py:20-24]() | High |
| `triton` | Triton-based matrix multiplication | Blackwell GPU (SM 10.0+) | High |
| `pytorch` | Dequantization followed by high-precision matrix multiplication [src/fouroversix/matmul/pytorch.py:8-13]() | Any CUDA GPU [src/fouroversix/matmul/pytorch.py:15-18]() | Reference |

### Auto-Selection Logic

The `quantized_matmul` function in [src/fouroversix/matmul/frontend.py:104-114]() evaluates backends in priority order:

1. **CUTLASS**: Checked first for hardware-native performance on Blackwell.
2. **Triton**: Checked second for optimized kernel support.
3. **PyTorch**: Used as a universal fallback.

**Sources**: [src/fouroversix/matmul/frontend.py:104-114](), [src/fouroversix/matmul/cutlass/backend.py:15-31](), [src/fouroversix/matmul/pytorch.py:15-18]()

---

## Quantize Backend System

The `QuantizeBackend` enum manages implementations for quantizing tensors to FP4 formats. It supports multiple backends with varying feature support and hardware requirements.

### Backend Options

| Backend | Hardware Requirement | Feature Support | Use Case |
|---------|---------------------|-----------------|----------|
| `cuda` | Blackwell GPU (SM 10.0+) | Basic quantization (no 2D, no RHT) | Fast inference PTQ |
| `triton` | Blackwell GPU (SM 10.0+) | Full feature support (RHT, Stochastic) | Training & Advanced PTQ |
| `pytorch` | Any CUDA GPU | Full feature support | Reference & non-Blackwell |
| `transformer_engine` | Blackwell GPU | Limited (NVFP4, Static 6) | Debugging/Comparison |

### Auto-Selection Logic

The `quantize` function in [src/fouroversix/quantize/frontend.py:103-113]() evaluates backends in the following order:

```mermaid
flowchart TD
    start["quantize() called"] --> check_backend{"Backend<br/>specified?"}
    
    check_backend -->|No| auto_select["Priority: CUDA > Triton > PyTorch"]
    check_backend -->|Yes| validate["backend.can_quantize()"]
    
    auto_select --> try_cuda["Check CUDA capability"]
    try_cuda --> cuda_ok{Supported?}
    cuda_ok -->|Yes| use_cuda["Use CUDAQuantizeBackend"]
    cuda_ok -->|No| try_triton["Check Triton capability"]
    
    try_triton --> triton_ok{Supported?}
    triton_ok -->|Yes| use_triton["Use TritonQuantizeBackend"]
    triton_ok -->|No| use_pytorch["Use PyTorchQuantizeBackend"]
    
    validate --> is_valid{Supported?}
    is_valid -->|No| error["raise ValueError"]
    is_valid -->|Yes| execute
    
    use_cuda --> execute
    use_triton --> execute
    use_pytorch --> execute
    
    execute --> result["Return QuantizedTensor"]
```

**Sources**: [src/fouroversix/quantize/frontend.py:101-125](), [src/fouroversix/quantize/pytorch/backend.py:12-37](), [src/fouroversix/quantize/transformer_engine.py:12-68]()

---

## Implementation Details and Dispatch

### Quantization and Dequantization

The system handles both full quantization and "pseudo-quantization" (quantize-dequantize round trip without allocating low-precision storage).

- **Quantization**: Dispatched via `backend.quantize(x, config)` [src/fouroversix/quantize/frontend.py:125]().
- **Dequantization**: Dispatched via `backend.dequantize(tensor)` [src/fouroversix/quantize/frontend.py:153-157](). The `PyTorchQuantizeBackend` provides a comprehensive reference implementation for dequantizing various formats including `if4`, `nvint4`, and standard `fp4` [src/fouroversix/quantize/backend.py:89-160]().

### Matrix Multiplication Kernels

The `CUTLASSMatmulBackend` selects specific GEMM functions based on hardware (SM100 vs SM120), data format (MXFP4 vs NVFP4), and output precision [src/fouroversix/matmul/cutlass/backend.py:100-131]().

For detailed information on specific backends, see the child pages:
- [Backend System Overview](#4.1)
- [CUDA Backend](#4.2)
- [Triton Backend](#4.3)
- [PyTorch Backend](#4.4)
- [CUTLASS Backend](#4.5)

**Sources**: [src/fouroversix/matmul/cutlass/backend.py:56-155](), [src/fouroversix/quantize/backend.py:89-160](), [src/fouroversix/quantize/frontend.py:128-158]()

---

# Page: Backend System Overview

# Backend System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/frontend.py](src/fouroversix/matmul/frontend.py)
- [src/fouroversix/matmul/pytorch.py](src/fouroversix/matmul/pytorch.py)
- [src/fouroversix/quantize/backend.py](src/fouroversix/quantize/backend.py)
- [src/fouroversix/quantize/frontend.py](src/fouroversix/quantize/frontend.py)
- [src/fouroversix/quantize/pytorch/backend.py](src/fouroversix/quantize/pytorch/backend.py)

</details>



## Purpose and Scope

This document describes the backend abstraction layer that enables `fouroversix` to support multiple implementations of FP4 quantization and matrix multiplication operations. The backend system consists of two enumeration types (`MatmulBackend` and `QuantizeBackend`), automatic backend selection logic, and validation mechanisms that ensure operations are executed on compatible hardware with appropriate feature support.

For details on individual backend implementations, see:
- CUDA Backend: [4.2]()
- Triton Backend: [4.3]()
- PyTorch Backend: [4.4]()
- CUTLASS Backend: [4.5]()

**Sources**: [src/fouroversix/matmul/frontend.py:60-76](), [src/fouroversix/quantize/frontend.py:61-83]()

---

## Backend Enumeration Types

The backend system defines separate enumeration types for matrix multiplication and quantization, allowing for specialized hardware support and feature sets.

### MatmulBackend Enum

The `MatmulBackend` enum defines backends for FP4 matrix multiplication. These are managed via the `AVAILABLE_BACKENDS` mapping in the matmul frontend [src/fouroversix/matmul/frontend.py:11-15]().

| Backend | Class | Description | Requirements |
|---------|-------|-------------|--------------|
| `cutlass` | `CUTLASSMatmulBackend` | Native FP4 support using CUTLASS | Blackwell GPU (SM 10.0) |
| `triton` | `TritonMatmulBackend` | Triton-based FP4 matmul | Blackwell GPU |
| `pytorch` | `PyTorchMatmulBackend` | Dequantize-then-multiply fallback | Any GPU |

```mermaid
graph TB
    MatmulBackend["MatmulBackend Enum"]
    cutlass["cutlass<br/>MatmulBackend.cutlass"]
    triton["triton<br/>MatmulBackend.triton"]
    pytorch["pytorch<br/>MatmulBackend.pytorch"]
    
    MatmulBackend --> cutlass
    MatmulBackend --> triton
    MatmulBackend --> pytorch
    
    cutlass --> CUTLASSImpl["CUTLASSMatmulBackend<br/>matmul/cutlass.py"]
    triton --> TritonImpl["TritonMatmulBackend<br/>matmul/triton.py"]
    pytorch --> PyTorchImpl["PyTorchMatmulBackend<br/>matmul/pytorch.py"]
    
    Requirements1["Requirements:<br/>• Blackwell GPU"]
    Requirements2["Requirements:<br/>• Any GPU"]
    
    cutlass -.-> Requirements1
    triton -.-> Requirements1
    pytorch -.-> Requirements2
```

**Sources**: [src/fouroversix/matmul/frontend.py:11-15](), [src/fouroversix/matmul/pytorch.py:8-13](), [src/fouroversix/matmul/frontend.py:60-66]()

### QuantizeBackend Enum

The `QuantizeBackend` enum defines backends for tensor quantization. The mapping is maintained in the quantization frontend [src/fouroversix/quantize/frontend.py:11-16]().

| Backend | Class | Description | Requirements | Features |
|---------|-------|-------------|--------------|----------|
| `cuda` | `CUDAQuantizeBackend` | Optimized CUDA C++ kernels | Blackwell GPU | Inference only, no SR/RHT/2D |
| `triton` | `TritonQuantizeBackend` | Triton implementation | Blackwell GPU | All features including training |
| `pytorch` | `PyTorchQuantizeBackend` | PyTorch reference | Any GPU | Full features, slow performance |

```mermaid
graph TB
    QuantizeBackend["QuantizeBackend Enum"]
    cuda["cuda<br/>QuantizeBackend.cuda"]
    triton["triton<br/>QuantizeBackend.triton"]
    pytorch_quant["pytorch<br/>QuantizeBackend.pytorch"]
    
    QuantizeBackend --> cuda
    QuantizeBackend --> triton
    QuantizeBackend --> pytorch_quant
    
    cuda --> CUDAImpl["CUDAQuantizeBackend<br/>quantize/cuda/backend.py"]
    triton --> TritonImpl["TritonQuantizeBackend<br/>quantize/triton/backend.py"]
    pytorch_quant --> RefImpl["PyTorchQuantizeBackend<br/>quantize/pytorch/backend.py"]
    
    CUDAFeatures["Features:<br/>• Blackwell only<br/>• Fast inference<br/>• No SR/RHT/2D"]
    TritonFeatures["Features:<br/>• Training support<br/>• All features"]
    PyTorchFeatures["Features:<br/>• Reference implementation<br/>• Any GPU support"]
    
    cuda -.-> CUDAFeatures
    triton -.-> TritonFeatures
    pytorch_quant -.-> PyTorchFeatures
```

**Sources**: [src/fouroversix/quantize/frontend.py:11-16](), [src/fouroversix/quantize/frontend.py:63-72](), [src/fouroversix/quantize/pytorch/backend.py:12-16]()

---

## Backend Selection System

The system provides automatic selection of the optimal implementation based on hardware capabilities and requested features.

### Auto-Selection Logic

If a backend is not explicitly provided, the system iterates through available candidates in priority order [src/fouroversix/matmul/frontend.py:104-114](), [src/fouroversix/quantize/frontend.py:103-113]().

**Quantization Priority**: `cuda` → `triton` → `pytorch`
1. If no Blackwell GPU is available, fallback to `pytorch` [src/fouroversix/quantize/frontend.py:77-78]().
2. If advanced features (SR, RHT, 2D) are used, select `triton` [src/fouroversix/quantize/frontend.py:79]().
3. On SM120 (RTX 5090) with stochastic rounding, fallback to `pytorch` as hardware support is absent [src/fouroversix/quantize/frontend.py:80-82]().

**Matmul Priority**: `cutlass` → `triton` → `pytorch`
1. Select `cutlass` if Blackwell GPU is present [src/fouroversix/matmul/frontend.py:74-76]().
2. Fallback to `pytorch` (dequantize-then-multiply) otherwise [src/fouroversix/matmul/frontend.py:76]().

```mermaid
flowchart TD
    Start["User calls quantize()<br/>or quantized_matmul()"]
    CheckBackend{"backend parameter<br/>specified?"}
    
    Start --> CheckBackend
    
    CheckBackend -->|Yes| ValidateBackend["Call backend.can_quantize()<br/>or is_supported()"]
    CheckBackend -->|No| AutoSelect["Iterate AVAILABLE_BACKENDS<br/>in priority order"]
    
    AutoSelect --> CheckSupport{"backend.can_quantize()<br/>returns True?"}
    CheckSupport -->|Yes| SelectBackend["Use this backend"]
    CheckSupport -->|No| NextBackend["Try next candidate"]
    NextBackend --> AutoSelect
    
    ValidateBackend --> IsValid{"Validation<br/>passes?"}
    IsValid -->|Yes| UseSpecified["Use specified backend"]
    IsValid -->|No| RaiseError["Raise ValueError"]
    
    SelectBackend --> Execute["Execute backend.quantize()<br/>or backend.quantized_matmul()"]
    UseSpecified --> Execute
```

**Sources**: [src/fouroversix/matmul/frontend.py:104-132](), [src/fouroversix/quantize/frontend.py:103-125]()

---

## Backend Validation

Each backend implements validation methods (`can_quantize`, `is_supported`, `can_dequantize`) to ensure compatibility.

### MatmulBackend Validation

The `is_supported` method [src/fouroversix/matmul/pytorch.py:21-30]() is used to check if a matmul backend can handle the specific input tensors and output data type.

### QuantizeBackend Validation

The `can_quantize` method [src/fouroversix/quantize/backend.py:67-86]() checks:
- Dimensionality (currently only 2D tensors supported) [src/fouroversix/quantize/backend.py:76]().
- Scale rule compatibility with the chosen data type [src/fouroversix/quantize/backend.py:79]().
- Hardware availability [src/fouroversix/quantize/backend.py:73]().

The `can_dequantize` and `can_dequantize_values` methods [src/fouroversix/quantize/backend.py:28-64]() ensure the backend can handle the specific `DataType` (e.g., excluding unsupported experimental formats like `mxfp3`).

**Sources**: [src/fouroversix/quantize/backend.py:28-86](), [src/fouroversix/quantize/pytorch/backend.py:24-37]()

---

## Backend Execution Interface

### Quantization Execution

The `quantize` frontend [src/fouroversix/quantize/frontend.py:19-125]() routes the call to the selected backend's `quantize` or `pseudo_quantize` method.

The `PyTorchQuantizeBackend.quantize` implementation [src/fouroversix/quantize/pytorch/backend.py:40-121]() performs the following:
1. Calculates padding requirements based on block size [src/fouroversix/quantize/pytorch/backend.py:59-79]().
2. Handles "meta" device tensors by returning zeroed buffers [src/fouroversix/quantize/pytorch/backend.py:81-97]().
3. Invokes the reference quantization logic [src/fouroversix/quantize/pytorch/backend.py:99-109]().
4. Returns a `QuantizedTensor` object [src/fouroversix/quantize/pytorch/backend.py:111-121]().

### Matrix Multiplication Execution

The `quantized_matmul` frontend [src/fouroversix/matmul/frontend.py:18-132]() handles automatic quantization of high-precision inputs before dispatching to the backend.

The `PyTorchMatmulBackend.quantized_matmul` implementation [src/fouroversix/matmul/pytorch.py:33-52]():
1. Dequantizes both inputs to FP32 [src/fouroversix/matmul/pytorch.py:45-46]().
2. Performs a standard `torch.matmul` [src/fouroversix/matmul/pytorch.py:44-47]().
3. Casts the result to the requested `out_dtype` [src/fouroversix/matmul/pytorch.py:47]().
4. Trims any padding introduced during quantization [src/fouroversix/matmul/pytorch.py:49-50]().

**Sources**: [src/fouroversix/matmul/frontend.py:18-132](), [src/fouroversix/matmul/pytorch.py:33-52](), [src/fouroversix/quantize/pytorch/backend.py:40-121]()

---

## Dequantization Logic

Dequantization is primarily handled through `QuantizeBackendBase.dequantize` [src/fouroversix/quantize/backend.py:89-161]().

1. **Raw Value Extraction**: `dequantize_values` is called to unpack the 4-bit values into a higher precision (e.g., BF16) [src/fouroversix/quantize/backend.py:98]().
2. **Scale Application**: Scale factors are unpacked and applied. If `scale_factors_are_in_blackwell_layout` is true, the `from_blocked` utility is used [src/fouroversix/quantize/backend.py:100-107]().
3. **Normalization**: For `nv` scale types, the result is adjusted using the `amax` and the theoretical maximum values of the format [src/fouroversix/quantize/backend.py:141-155]().

**Sources**: [src/fouroversix/quantize/backend.py:89-161](), [src/fouroversix/quantize/backend.py:164-189]()

---

# Page: CUDA Backend

# CUDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/cutlass/ops.py](src/fouroversix/matmul/cutlass/ops.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/__init__.py](src/fouroversix/quantize/cuda/__init__.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)
- [src/fouroversix/quantize/cuda/ops.py](src/fouroversix/quantize/cuda/ops.py)

</details>



## Purpose and Scope

The CUDA Backend is a high-performance C++/CUDA implementation of NVFP4 quantization and matrix multiplication operations optimized for NVIDIA Blackwell GPUs. This backend provides the fastest execution path for forward-pass inference workloads but is limited to post-training quantization (PTQ) use cases with basic feature support.

This page documents the CUDA backend implementation, requirements, supported features, and integration with the Python API. For information about other backend options, see [Backend System Overview](#4.1). For details about the Triton backend with full training support, see [Triton Backend](#4.3). For the portable reference implementation, see [PyTorch Backend](#4.4).

**Sources:** [src/fouroversix/quantize/cuda/backend.py:10-15](), [src/fouroversix/quantize/cuda/backend.py:36-52]()

---

## Requirements and Prerequisites

The CUDA backend has strict hardware and software requirements:

| Requirement | Specification |
|------------|---------------|
| **GPU Architecture** | NVIDIA Blackwell (Compute Capability 10.0+) |
| **CUDA Availability** | `torch.cuda.is_available()` must return `True` |
| **Compiled Extension** | `fouroversix._C` module must be successfully compiled |
| **Operating Mode** | Forward pass only (inference/PTQ) |

The backend will be unavailable if:
- A Blackwell GPU is not detected (verified via `BLACKWELL_SM_IDS`) [src/fouroversix/quantize/cuda/backend.py:24-25]()
- The `fouroversix._C` module was not built or is missing [src/fouroversix/quantize/cuda/backend.py:28-31]()

**Sources:** [src/fouroversix/quantize/cuda/backend.py:19-33](), [src/fouroversix/utils.py:1-50]()

---

## Backend Architecture

The CUDA backend consists of three primary components: the quantization kernel, GEMM (General Matrix Multiply) kernels, and Python bindings.

```mermaid
graph TD
    subgraph "Python Layer"
        CUDAQuantizeBackend["CUDAQuantizeBackend<br/>(backend.py:10)"]
        QuantizationConfig["QuantizationConfig<br/>(config.py:8)"]
    end
    
    subgraph "Python Bindings Layer (ops.py)"
        QuantizeOp["quantize function<br/>(ops.py:6)"]
        GemmMxOp["gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt<br/>(ops.py:6)"]
        GemmNvBf16Op["gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt<br/>(ops.py:66)"]
        GemmNvFp16Op["gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt<br/>(ops.py:126)"]
    end
    
    subgraph "C++/CUDA Implementation (_C)"
        TorchOps["torch.ops.fouroversix.*"]
        QuantKernel["Quantization Kernel<br/>(quantize.default)"]
        CutlassGemm["CUTLASS GEMM Kernels"]
    end
    
    CUDAQuantizeBackend -->|Calls| QuantizeOp
    QuantizeOp -->|Dispatches| TorchOps
    TorchOps --> QuantKernel
    
    GemmMxOp --> TorchOps
    GemmNvBf16Op --> TorchOps
    GemmNvFp16Op --> TorchOps
    TorchOps --> CutlassGemm
```

**Diagram: CUDA Backend Component Architecture**

The architecture follows a layered design:
1. **Python Layer**: `CUDAQuantizeBackend` implements the `QuantizeBackendBase` interface [src/fouroversix/quantize/cuda/backend.py:10]().
2. **Bindings Layer**: Python wrappers in `ops.py` call into the compiled C++ extension via `torch.ops.fouroversix` [src/fouroversix/quantize/cuda/ops.py:16]().
3. **Implementation Layer**: C++/CUDA kernels implementing quantization and CUTLASS-based GEMM operations.

**Sources:** [src/fouroversix/quantize/cuda/backend.py:72-83](), [src/fouroversix/quantize/cuda/ops.py:1-25](), [src/fouroversix/matmul/cutlass/ops.py:6-140]()

---

## Feature Support and Limitations

The CUDA backend provides optimized performance for a subset of features:

### Supported Features

| Feature | Support | Notes |
|---------|---------|-------|
| **FP4 Format** | NVFP4 only | `config.dtype == DataType.nvfp4` [src/fouroversix/quantize/cuda/backend.py:49]() |
| **Rounding Mode** | Nearest | `config.round_style == RoundStyle.nearest` [src/fouroversix/quantize/cuda/backend.py:48]() |
| **Input Dtype** | FP16/BF16 | Only half-precision inputs [src/fouroversix/quantize/cuda/backend.py:47]() |
| **Hadamard (RHT)** | Not supported | `config.rht` must be false for compatibility [src/fouroversix/quantize/cuda/backend.py:12-14]() |
| **2D Block Scaling** | Not supported | `config.block_scale_2d` must be false [src/fouroversix/quantize/cuda/backend.py:12-14]() |
| **Transposed Output** | Not supported | `config.transpose` must be false [src/fouroversix/quantize/cuda/backend.py:50]() |

### Feature Detection

The `can_quantize` method validates configuration compatibility:

```mermaid
flowchart TD
    Start["CUDAQuantizeBackend.can_quantize(x, config)"]
    CheckDevice{"x.device == 'cuda'?"}
    CheckDtype{"x.dtype in {fp16, bf16}?"}
    CheckRound{"round_style == nearest?"}
    CheckFormat{"dtype == nvfp4?"}
    CheckTranspose{"transpose == False?"}
    CheckPseudo{"pseudo_quantize == False?"}
    
    Supported["Return True"]
    Unsupported["Return False"]
    
    Start --> CheckDevice
    CheckDevice -->|No| Unsupported
    CheckDevice -->|Yes| CheckDtype
    CheckDtype -->|No| Unsupported
    CheckDtype -->|Yes| CheckRound
    CheckRound -->|No| Unsupported
    CheckRound -->|Yes| CheckFormat
    CheckFormat -->|No| Unsupported
    CheckFormat -->|Yes| CheckTranspose
    CheckTranspose -->|No| Unsupported
    CheckTranspose -->|Yes| CheckPseudo
    CheckPseudo -->|No| Unsupported
    CheckPseudo -->|Yes| Supported
```

**Diagram: CUDA Backend Feature Validation Flow**

**Sources:** [src/fouroversix/quantize/cuda/backend.py:36-52]()

---

## Quantization Implementation

The CUDA backend's quantization function is exposed through the `quantize` function in `ops.py`.

### Python Binding

The Python-side invocation converts `QuantizationConfig` attributes into kernel parameters:

| Python Parameter | C++ Operator Argument | Source |
|-----------------|-----------------------|--------|
| `config.dtype` | `is_nvfp4` | [src/fouroversix/quantize/cuda/backend.py:76]() |
| `config.round_style` | `is_rtn` | [src/fouroversix/quantize/cuda/backend.py:77]() |
| `config.scale_rule` | `selection_rule` | [src/fouroversix/quantize/cuda/backend.py:81]() |
| `config.kwargs['rbits']` | `rbits` | [src/fouroversix/quantize/cuda/backend.py:82]() |

### Operator Signature

The internal operator `fouroversix::quantize` returns a tuple containing the packed values, scale factors, and the amax value [src/fouroversix/quantize/cuda/ops.py:15-16]().

**Return Values:**
1. **Values**: `torch.uint8` tensor containing packed 4-bit values [src/fouroversix/quantize/cuda/ops.py:40]().
2. **Scale Factors**: `float8_e4m3fn` (for NVFP4) or `float8_e8m0fnu` scale factors [src/fouroversix/quantize/cuda/ops.py:42-44]().
3. **Amax**: Per-tensor `float32` normalization constant [src/fouroversix/quantize/cuda/ops.py:46]().

**Sources:** [src/fouroversix/quantize/cuda/backend.py:72-93](), [src/fouroversix/quantize/cuda/ops.py:6-47]()

---

## Matrix Multiplication (GEMM) Implementation

The CUDA backend leverages CUTLASS for high-performance FP4 GEMM operations. Specialized kernels are provided for different hardware versions and output precisions.

### GEMM Operator Variants

The following operations are registered in the `fouroversix` namespace:

*   `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt`: Standard MXFP4 GEMM [src/fouroversix/matmul/cutlass/ops.py:6]().
*   `gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt`: NVFP4 GEMM with BF16 output [src/fouroversix/matmul/cutlass/ops.py:66]().
*   `gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt`: NVFP4 GEMM with FP16 output [src/fouroversix/matmul/cutlass/ops.py:126]().
*   `*_sm120` variants: Optimized versions specifically for SM120 (Blackwell) hardware [src/fouroversix/matmul/cutlass/ops.py:35, 95, 155]().

### Operator Parameters

Each GEMM operator accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `a` | `Tensor` | Left-hand side packed FP4 tensor |
| `b` | `Tensor` | Right-hand side packed FP4 tensor |
| `a_sf` | `Tensor` | Scale factors for tensor `a` |
| `b_sf` | `Tensor` | Scale factors for tensor `b` |
| `alpha` | `Tensor` | Scalar multiplier (e.g., product of amax values) |

**Sources:** [src/fouroversix/matmul/cutlass/ops.py:6-184]()

---

## Performance Characteristics

The CUDA backend is optimized for inference throughput on Blackwell GPUs.

### Performance Benefits

- **Native FP4 Support**: Direct utilization of Blackwell hardware FP4 instructions.
- **Low Latency**: C++ implementation avoids Python overhead during the inner loops of quantization.
- **Memory Efficiency**: Scale factors are stored in FP8 formats (`e4m3fn` or `e8m0fnu`) to minimize memory footprint [src/fouroversix/quantize/cuda/ops.py:43]().

### Limitations

- **Inference Only**: Lack of stochastic rounding and Hadamard transform support makes it unsuitable for training [src/fouroversix/quantize/cuda/backend.py:12-15]().
- **Strict Layout**: Does not support transposed inputs or 2D block scaling [src/fouroversix/quantize/cuda/backend.py:50]().

**Sources:** [src/fouroversix/quantize/cuda/backend.py:10-15](), [src/fouroversix/quantize/cuda/backend.py:36-52]()

---

# Page: Triton Backend

# Triton Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/integrations/vllm_quantization.py](src/fouroversix/integrations/vllm_quantization.py)
- [src/fouroversix/kernels/triton/dequantize.py](src/fouroversix/kernels/triton/dequantize.py)
- [src/fouroversix/kernels/triton/quantize.py](src/fouroversix/kernels/triton/quantize.py)

</details>



## Purpose and Scope

This document describes the Triton backend implementation for quantization in the `fouroversix` system. The Triton backend provides full-featured quantization support including training operations, stochastic rounding, random Hadamard transforms (RHT), 2D block scaling, and specialized kernels for various data types (FP3, FP4, FP6, INT3, INT4, INT6). For information about other quantization backends, see [Backend System Overview](#4.1), [CUDA Backend](#4.2), and [PyTorch Backend](#4.4).

**Sources:** [src/fouroversix/backend.py:159-172](), [src/fouroversix/kernels/triton/quantize.py:1-55]()

---

## Overview

The Triton backend is a GPU kernel implementation written in the Triton language that provides comprehensive support for NVFP4 and MXFP4 quantization operations. Unlike the CUDA backend which only supports forward passes for post-training quantization, the Triton backend implements all operations necessary for efficient training workflows, including dequantization and pseudo-quantization.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Implementation Language** | Triton (Python-based GPU kernel language) |
| **Hardware Requirement** | Blackwell GPU (CUDA compute capability 10.0) |
| **Primary Use Case** | Training, experimentation, and vLLM pseudo-quantization |
| **Performance** | Slower than CUDA backend but faster than PyTorch reference |
| **Feature Completeness** | Full support for all quantization features and diverse dtypes |
| **Training Support** | Yes (forward and backward passes) |

**Sources:** [src/fouroversix/backend.py:232-236](), [src/fouroversix/integrations/vllm_quantization.py:26-54]()

---

## Implementation Details

The Triton backend consists of specialized kernels for computing scale factors, performing quantization, and dequantizing values.

### Dequantization Pipeline

The Triton backend supports dequantizing various formats back to high precision (FP16/FP32).

```mermaid
graph TD
    InputValues["values (Packed Tensor)"]
    InputScales["scale_factors (E4M3)"]
    
    DequantKernel["dequantize_to_fp16_kernel"]
    
    InputValues --> DequantKernel
    InputScales --> DequantKernel
    
    DequantKernel --> FP4["convert_if4_to_fp32"]
    DequantKernel --> FP6["convert_e2m3x2_to_fp16"]
    DequantKernel --> INT4["convert_int4_to_fp32"]
    DequantKernel --> FP3["convert_e2m0_to_fp16"]
    
    FP4 --> Output["Dequantized Tensor (OUT_DTYPE)"]
    FP6 --> Output
    INT4 --> Output
    FP3 --> Output
```

**Diagram: Triton Dequantization Flow**

The `dequantize_to_fp16_kernel` acts as a dispatcher, calling specific conversion functions like `convert_if4_to_fp32` based on the `QUANTIZED_VALUE_TYPE` [src/fouroversix/kernels/triton/dequantize.py:28-107]().

**Sources:** [src/fouroversix/kernels/triton/dequantize.py:28-107](), [src/fouroversix/kernels/triton/dequantize.py:111-154]()

---

## Feature Support Matrix

The Triton backend supports all quantization features, making it the most flexible option for research and development.

| Feature | Triton Support | Notes |
|---------|---------------|-------|
| **FP4 Formats** | | |
| NVFP4 | ✓ | E2M1 format with 6-bit scale factors |
| MXFP4 | ✓ | Microscaling FP4 format |
| **Block Scale Selection Rules** | | |
| `always_6` | ✓ | Standard 6-bit scale factors |
| `mse` | ✓ | MSE-based adaptive block scaling (4/6 method) |
| `mae` | ✓ | Mean Absolute Error based selection |
| `abs_max` | ✓ | Absolute Maximum based selection |
| **Advanced Features** | | |
| Stochastic Rounding | ✓ | `ROUND_STYLE_STOCHASTIC_UNBIASED` |
| Round-to-Nearest | ✓ | Default RTN support |
| Random Hadamard Transform | ✓ | Integrated via `get_rht_matrix` |
| 2D Block Scaling | ✓ | Supported in `compute_scale_factors_kernel` |
| **Dtypes** | | |
| FP3/4/6 | ✓ | Full support for low-bit floats |
| INT3/4/6 | ✓ | Full support for low-bit integers |

**Sources:** [src/fouroversix/kernels/triton/quantize.py:6-39](), [src/fouroversix/kernels/triton/quantize.py:58-196](), [src/fouroversix/kernels/triton/quantize.py:200-222]()

---

## vLLM Integration and Pseudo-Quantization

The Triton backend is utilized in the vLLM integration to perform "pseudo-quantization," where weights and activations are quantized and then immediately dequantized to high precision before performing standard operations.

```mermaid
graph LR
    subgraph "vLLM Integration Space"
        LinearMethod["FourOverSixLinearMethod"]
        MoEMethod["FourOverSixMoEMethod"]
        Impl["_quantize_dequantize_impl"]
    end
    
    subgraph "Triton Backend Space"
        Quantize["quantize()"]
        RHT["get_rht_matrix()"]
    end
    
    LinearMethod --> Impl
    MoEMethod --> Impl
    Impl --> RHT
    Impl --> Quantize
```

**Diagram: vLLM to Triton Backend Mapping**

In `vllm_quantization.py`, the `_quantize_dequantize_impl` function handles padding, RHT application, and quantization [src/fouroversix/integrations/vllm_quantization.py:26-54](). This allows vLLM to simulate FP4 accuracy using high-precision kernels.

**Sources:** [src/fouroversix/integrations/vllm_quantization.py:26-54](), [src/fouroversix/integrations/vllm_quantization.py:77-124](), [src/fouroversix/integrations/vllm_quantization.py:127-190]()

---

## Adaptive Block Scaling (4-over-6)

The Triton backend implements the core logic for the "Four Over Six" method via the `compute_error_and_select_kernel`.

1.  **Candidate Generation**: The system generates candidate quantized tensors using different scaling factors (e.g., 4-bit vs 6-bit scales).
2.  **Error Computation**: It calculates the error between the original values and dequantized candidates using rules like `SCALE_RULE_MSE` or `SCALE_RULE_MAE` [src/fouroversix/kernels/triton/quantize.py:213-221]().
3.  **Selection**: The kernel selects the scaling factor that minimizes the quantization error [src/fouroversix/kernels/triton/quantize.py:200-222]().

**Sources:** [src/fouroversix/kernels/triton/quantize.py:200-222]()

---

## Hardware Requirements

The Triton backend enforces strict hardware requirements to ensure access to FP4 instructions and Triton compatibility.

```mermaid
flowchart TD
    Input["Backend Selection"]
    
    Input --> CheckTriton["Check QuantizeBackend.triton.is_supported()"]
    
    CheckTriton --> CUDAAvailable{"torch.cuda<br/>.is_available()"}
    
    CUDAAvailable -->|"False"| TritonNotSupported["Return False"]
    CUDAAvailable -->|"True"| CheckCapability["torch.cuda.get_device_capability()"]
    
    CheckCapability --> SM10Check{"capability[0]<br/>== 10?"}
    
    SM10Check -->|"False"| TritonNotSupported
    SM10Check -->|"True"| TritonSupported["Return True<br/>Use Triton backend"]
```

**Diagram: Triton Support Validation**

The `is_supported()` method verifies that the device has compute capability 10.0 (Blackwell architecture) [src/fouroversix/backend.py:232-236]().

**Sources:** [src/fouroversix/backend.py:232-236]()

---

## Use Cases

### 1. Training with Stochastic Rounding
The Triton backend supports `ROUND_STYLE_STOCHASTIC_UNBIASED`, which is critical for maintaining gradient flow and convergence in low-bit training [src/fouroversix/kernels/triton/quantize.py:72-76]().

### 2. vLLM Pseudo-Quantization
The `FourOverSixQuantizationConfig` in `vllm_quantization.py` allows serving models in vLLM with simulated FP4 precision by leveraging the Triton backend's pseudo-quantization capabilities [src/fouroversix/integrations/vllm_quantization.py:193-239]().

### 3. Advanced Quantization Research
Researchers can use the Triton backend to experiment with 2D block scaling and various scaling rules (`MSE`, `MAE`, `ABS_MAX`) that are not supported by the static CUDA kernels [src/fouroversix/kernels/triton/quantize.py:213-221]().

**Sources:** [src/fouroversix/kernels/triton/quantize.py:200-222](), [src/fouroversix/integrations/vllm_quantization.py:26-54]()

---

# Page: PyTorch Backend

# PyTorch Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/frontend.py](src/fouroversix/matmul/frontend.py)
- [src/fouroversix/matmul/pytorch.py](src/fouroversix/matmul/pytorch.py)
- [src/fouroversix/quantize/pytorch/__init__.py](src/fouroversix/quantize/pytorch/__init__.py)
- [src/fouroversix/quantize/pytorch/backend.py](src/fouroversix/quantize/pytorch/backend.py)
- [src/fouroversix/quantize/pytorch/reference.py](src/fouroversix/quantize/pytorch/reference.py)

</details>



## Purpose and Scope

The PyTorch backend provides a portable, reference implementation of FP4 quantization and matrix multiplication operations written entirely in PyTorch. This backend serves as a fallback when specialized hardware (Blackwell GPUs) or optimized kernels (Triton/CUTLASS) are unavailable and can run on any CUDA-capable GPU, as well as on CPU or meta devices for shape inference. 

While significantly slower than the CUDA and CUTLASS backends, it provides maximum compatibility and serves as a "golden reference" for verifying the correctness of hardware-accelerated kernels. It is the only backend that supports all quantization formats (IF4, NVFP4, MXFP4) and advanced rounding styles without hardware-specific constraints.

For information about other backend implementations, see [CUDA Backend](#4.2), [Triton Backend](#4.3), and [CUTLASS Backend](#4.5). For the overall backend selection system, see [Backend System Overview](#4.1).

**Sources:** [src/fouroversix/quantize/pytorch/backend.py:13-16](), [src/fouroversix/matmul/pytorch.py:9-13]()

## Backend Architecture Overview

The PyTorch backend is implemented through two primary classes that inherit from the system's base abstraction layers: `PyTorchQuantizeBackend` for quantization and `PyTorchMatmulBackend` for matrix multiplication.

```mermaid
graph TB
    subgraph "Backend Registration"
        MatmulRegistry["frontend.AVAILABLE_BACKENDS"]
        QuantRegistry["quantize.backend.BACKENDS"]
    end
    
    subgraph "PyTorch Implementation Classes"
        PytorchQuant["PyTorchQuantizeBackend"]
        PytorchMatmul["PyTorchMatmulBackend"]
    end
    
    subgraph "Core Logic Modules"
        RefModule["quantize.pytorch.reference"]
        QuantFunc["reference.quantize()"]
        FP6Module["quantize.pytorch.fp6"]
        UtilityModule["quantize.utils"]
    end
    
    QuantRegistry -- "MatmulBackend.pytorch" --> PytorchQuant
    MatmulRegistry -- "MatmulBackend.pytorch" --> PytorchMatmul
    
    PytorchQuant -.->|"delegates to"| QuantFunc
    PytorchMatmul -.->|"calls"| Dequant["quantize.dequantize()"]
    
    QuantFunc --> FP6Module
    QuantFunc --> UtilityModule
    Dequant --> RefModule
```

**Sources:** [src/fouroversix/matmul/frontend.py:8-15](), [src/fouroversix/quantize/pytorch/backend.py:12-16](), [src/fouroversix/matmul/pytorch.py:8-13]()

## Backend Selection Logic

The PyTorch backend is considered the "universal" backend. It is selected through the auto-selection mechanism when higher-performance backends are either unavailable (e.g., non-Blackwell hardware) or do not support the specific quantization parameters requested.

### Selection Priority

In the `quantized_matmul` frontend, the system iterates through backends in order of performance:

```mermaid
flowchart TD
    Start["quantized_matmul()"]
    
    AutoSelect{{"backend is None?"}}
    ManualSelect{{"Validate manual backend"}}
    
    Start --> AutoSelect
    AutoSelect -->|"Yes"| TryCUTLASS["Try MatmulBackend.cutlass"]
    AutoSelect -->|"No"| ManualSelect
    
    TryCUTLASS --> CUTLASSSupported{{"is_supported?"}}
    CUTLASSSupported -->|"Yes"| UseCUTLASS["Use CUTLASS"]
    CUTLASSSupported -->|"No"| TryTriton["Try MatmulBackend.triton"]
    
    TryTriton --> TritonSupported{{"is_supported?"}}
    TritonSupported -->|"Yes"| UseTriton["Use Triton"]
    TritonSupported -->|"No"| TryPyTorch["Try MatmulBackend.pytorch"]
    
    TryPyTorch --> PyTorchSupported{{"is_supported?"}}
    PyTorchSupported -->|"Yes"| UsePyTorch["Use PyTorch"]
    PyTorchSupported -->|"No"| Error["ValueError: No backend found"]
    
    ManualSelect -->|"Valid"| UseManual["Use specified backend"]
    ManualSelect -->|"Invalid"| Error
```

**Sources:** [src/fouroversix/matmul/frontend.py:104-117](), [src/fouroversix/quantize/pytorch/backend.py:19-21]()

### Support Conditions

The PyTorch backend has the broadest support profile in the library:

| Operation | Condition | Support Status |
|-----------|-----------|----------------|
| **Quantization** | `is_available()` | Always `True` [src/fouroversix/quantize/pytorch/backend.py:19-21]() |
| **Quantization** | `pseudo_quantize` | Returns `False` (handled by other logic) [src/fouroversix/quantize/pytorch/backend.py:34-35]() |
| **Matmul** | `is_available()` | Always `True` [src/fouroversix/matmul/pytorch.py:16-18]() |
| **Matmul** | `is_supported()` | Unconditional `True` (via `MatmulBackendBase`) [src/fouroversix/matmul/pytorch.py:30]() |

## Quantization Implementation

The `PyTorchQuantizeBackend.quantize` method handles padding, meta-device support, and delegates the numerical heavy lifting to the reference implementation.

### Implementation Flow

1.  **Padding:** Tensors are padded to ensure dimensions are multiples of 128 (rows) and `4 * block_size` (columns) to maintain compatibility with Blackwell layout requirements [src/fouroversix/quantize/pytorch/backend.py:59-79]().
2.  **Meta Device Support:** If the input is on a `meta` device, it returns zeroed-out `QuantizedTensor` components without performing computation [src/fouroversix/quantize/pytorch/backend.py:81-97]().
3.  **Numerical Execution:** For standard devices, it calls the `quantize` function in `reference.py`, passing parameters for Hadamard transforms, scaling rules, and layouts [src/fouroversix/quantize/pytorch/backend.py:99-109]().

### Reference Numerical Logic

The reference implementation in `src/fouroversix/quantize/pytorch/reference.py` provides high-level Python logic for various FP4/FP6 formats:

*   **Fake Quantization:** `fake_quantize_to_e2m1`, `fake_quantize_to_int4`, and `fake_quantize_to_int6` implement the mathematical rounding logic, including support for `RoundStyle.stochastic` [src/fouroversix/quantize/pytorch/reference.py:30-76]().
*   **Packing:** `pack_unpacked_fp4` handles the bit-shifting required to pack two 4-bit values into a single `uint8` byte [src/fouroversix/quantize/pytorch/reference.py:111-132]().
*   **Format Support:** Specialized logic for `mxfp4` (using `e8m0` scales) [src/fouroversix/quantize/pytorch/reference.py:149-181]() and `nvint4` [src/fouroversix/quantize/pytorch/reference.py:135-146]().

**Sources:** [src/fouroversix/quantize/pytorch/backend.py:40-121](), [src/fouroversix/quantize/pytorch/reference.py:1-181]()

## Matrix Multiplication Implementation

The `PyTorchMatmulBackend` simulates low-precision arithmetic by performing dequantization followed by high-precision accumulation.

```mermaid
graph LR
    subgraph "Inputs"
        QA["input: QuantizedTensor"]
        QB["other: QuantizedTensor"]
    end
    
    subgraph "PyTorchMatmulBackend.quantized_matmul"
        DequantA["dequantize(input, dtype=float32)"]
        DequantB["dequantize(other, dtype=float32)"]
        Matmul["torch.matmul(A, B.T)"]
        Cast["to(out_dtype)"]
        Crop["Slice to original_shape"]
    end
    
    QA --> DequantA
    QB --> DequantB
    DequantA --> Matmul
    DequantB --> Matmul
    Matmul --> Cast
    Cast --> Crop
    Crop --> Output["torch.Tensor"]
```

**Implementation Details:**
The backend dequantizes both inputs to `torch.float32` to simulate the FP32 accumulation behavior of NVFP4 hardware [src/fouroversix/matmul/pytorch.py:10-13](). Because the quantization process may have introduced padding, the resulting matrix is sliced back to the `original_shape` stored in the `QuantizedTensor` [src/fouroversix/matmul/pytorch.py:49-50]().

**Sources:** [src/fouroversix/matmul/pytorch.py:33-52]()

## Feature Support Matrix

The PyTorch backend is the most feature-complete implementation in terms of algorithmic support, even if it lacks performance.

| Feature | PyTorch Backend Support | Implementation Detail |
|---------|------------------------|-----------------------|
| **Hardware** | Any (CPU/CUDA/Meta) | Pure PyTorch operations |
| **Dtypes** | IF4, NVFP4, MXFP4, NVINT4 | Supported in `reference.py` |
| **Rounding** | Nearest, Stochastic | Supported via `RoundStyle` [src/fouroversix/quantize/pytorch/reference.py:39-44]() |
| **Scaling** | 1D and 2D Block Scaling | Supported [src/fouroversix/quantize/pytorch/backend.py:105]() |
| **Transforms** | Random Hadamard (RHT) | Supported via `get_rht_matrix` [src/fouroversix/quantize/pytorch/backend.py:101]() |
| **Layouts** | Blackwell & Standard | Toggleable via `use_blackwell_scale_layout` [src/fouroversix/quantize/pytorch/backend.py:107-108]() |

**Sources:** [src/fouroversix/quantize/pytorch/backend.py:12-16](), [src/fouroversix/quantize/pytorch/reference.py:30-76]()

## Performance Trade-offs

While the PyTorch backend is highly portable, it has significant performance overhead compared to the CUDA or Triton backends:

1.  **Dequantization Overhead:** Matrix multiplication requires fully expanding the quantized tensors back to `float32` in memory before the operation begins [src/fouroversix/matmul/pytorch.py:44-47]().
2.  **Memory Consumption:** The intermediate `float32` tensors consume significantly more VRAM than the packed FP4 representations.
3.  **Python Interpretation:** The quantization logic in `reference.py` involves many individual PyTorch kernel launches (for bit-shifting, masking, and scaling) rather than a single fused CUDA kernel [src/fouroversix/quantize/pytorch/reference.py:82-108]().

**Sources:** [src/fouroversix/matmul/pytorch.py:9-13](), [src/fouroversix/quantize/pytorch/backend.py:13-16]()

---

# Page: CUTLASS Backend

# CUTLASS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/matmul/backend.py](src/fouroversix/matmul/backend.py)
- [src/fouroversix/matmul/cutlass/__init__.py](src/fouroversix/matmul/cutlass/__init__.py)
- [src/fouroversix/matmul/cutlass/backend.py](src/fouroversix/matmul/cutlass/backend.py)
- [src/fouroversix/quantize/transformer_engine.py](src/fouroversix/quantize/transformer_engine.py)

</details>



## Purpose and Scope

This document describes the CUTLASS backend for FP4 matrix multiplication in the `fouroversix` library. The CUTLASS backend provides high-performance native FP4 GEMM (General Matrix Multiply) operations using NVIDIA's CUTLASS template library. This backend is specifically designed for matrix multiplication operations and requires Blackwell architecture GPUs (SM 10.0 or SM 12.0).

For information about quantization operations, see the CUDA Backend ([4.2]()), Triton Backend ([4.3]()), or PyTorch Backend ([4.4]()). For general backend selection logic, see Backend System Overview ([4.1]()).

---

## Backend Selection and Support

The CUTLASS backend is implemented via the `CUTLASSMatmulBackend` class, which inherits from `MatmulBackendBase`. It provides the highest performance for FP4 matrix multiplication by leveraging native Blackwell hardware instructions.

### MatmulBackend Selection

```mermaid
graph TB
    subgraph "CUTLASSMatmulBackend Selection"
        Entry["quantized_matmul()"]
        IsAvail["is_available()"]
        IsSupp["is_supported()"]
        CheckDtype{"input.dtype == other.dtype?"}
        CheckFormat{"MXFP4 or NVFP4?"}
        CheckDevice{"Device == CUDA?"}
        Execute["quantized_matmul() execution"]
    end
    
    subgraph "Availability Check"
        IsCUDA{"torch.cuda<br/>available?"}
        IsBW{"SM 100 or 120<br/>(Blackwell)?"}
        HasC["fouroversix._C<br/>exists?"]
    end
    
    Entry --> IsAvail
    IsAvail --> IsCUDA
    IsCUDA -->|Yes| IsBW
    IsBW -->|Yes| HasC
    HasC -->|Yes| IsSupp
    
    IsSupp --> CheckDtype
    CheckDtype -->|Yes| CheckFormat
    CheckFormat -->|Yes| CheckDevice
    CheckDevice -->|Yes| Execute
```

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:15-53](), [src/fouroversix/matmul/backend.py:8-40]()

### Hardware Requirements

The CUTLASS backend requires:

| Requirement | Details |
|------------|---------|
| **GPU Architecture** | NVIDIA Blackwell (SM 100 or 120) |
| **CUDA Support** | `torch.cuda.is_available()` must return `True` |
| **Compute Capability** | `torch.cuda.get_device_capability()[0]` in `BLACKWELL_SM_IDS` |
| **Compiled Extension** | `fouroversix._C` module must be successfully imported |

The `is_available()` method performs these checks at runtime:

```python
# From matmul/cutlass/backend.py:17-31
@classmethod
@functools.lru_cache
def is_available(cls) -> bool:
    if (
        not torch.cuda.is_available()
        or torch.cuda.get_device_capability()[0] not in BLACKWELL_SM_IDS
    ):
        return False
    try:
        import fouroversix._C
    except ModuleNotFoundError:
        return False
    return True
```

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:17-31](), [src/fouroversix/utils.py:11-12]()

### Supported Configurations

The CUTLASS backend supports the following FP4 formats and output types across different Blackwell SM versions:

| SM Version | Input Format | Output Type | Internal Accumulation |
|------------|--------------|-------------|-----------------------|
| **SM 100/120** | `DataType.mxfp4` | BF16 | FP32 |
| **SM 100/120** | `DataType.nvfp4` | BF16 | FP32 |
| **SM 100/120** | `DataType.nvfp4` | FP16 | FP32 |

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:68-131]()

---

## CUTLASS GEMM Implementation

The CUTLASS backend implements matrix multiplication through specialized ops registered in `fouroversix._C`. The backend handles the mapping from high-level `QuantizedTensor` objects to specific kernel calls.

### Execution Flow

```mermaid
graph TB
    subgraph "Python Backend"
        QuantMatmul["CUTLASSMatmulBackend.quantized_matmul()"]
        CalcAlpha["Calculate Alpha Scale Factor"]
        SelectFn["Select gemm_fn by (SM, Dtype, OutDtype)"]
    end
    
    subgraph "C++ Registered Ops"
        MX_BF16["gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt"]
        NV_BF16["gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt"]
        NV_FP16["gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt"]
        SM120_Var["SM120 Specialized Variants"]
    end
    
    subgraph "CUTLASS Core"
        GemmKernel["cutlass::gemm::kernel::GemmUniversal"]
        TensorOps["Native FP4 Tensor Core Ops"]
    end
    
    QuantMatmul --> CalcAlpha
    CalcAlpha --> SelectFn
    SelectFn --> MX_BF16
    SelectFn --> NV_BF16
    SelectFn --> NV_FP16
    
    MX_BF16 --> GemmKernel
    NV_BF16 --> GemmKernel
    NV_FP16 --> GemmKernel
    GemmKernel --> TensorOps
```

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:56-155]()

### Alpha Scale Factor Calculation

The backend calculates a scalar `alpha` multiplier to handle normalization constants and quantization range adjustments:

- **MXFP4**: Uses `alpha = 1.0`.
- **NVFP4**: Calculates alpha based on `amax` values and the maximum representable values for the specific quantization format and scaling rule.

```python
# From matmul/cutlass/backend.py:85-98
elif input.dtype == DataType.nvfp4:
    alpha = (
        (input.amax * other.amax)
        / (
            input.dtype.quantized_value_type.get_maximum_value(input.scale_rule)
            * input.dtype.scale_type.get_maximum_value(input.scale_rule)
            * other.dtype.quantized_value_type.get_maximum_value(other.scale_rule)
            * other.dtype.scale_type.get_maximum_value(other.scale_rule)
            * input.round_style.adjustment_factor
            * other.round_style.adjustment_factor
        )
    ).to(torch.float32)
```

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:79-98]()

---

## Kernel Specialization

The backend maintains a mapping of device capabilities and data types to specific C++ kernel implementations.

### Gemm Function Mapping

The backend selects the appropriate kernel using a dictionary lookup based on `(ComputeCapability, InputDtype, OutputDtype)`:

| Device SM | Input Dtype | Output Dtype | Kernel Function |
|-----------|-------------|--------------|-----------------|
| 100 | MXFP4 | BF16 | `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt` |
| 120 | MXFP4 | BF16 | `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120` |
| 100 | NVFP4 | BF16 | `gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt` |
| 120 | NVFP4 | BF16 | `gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt_sm120` |
| 100 | NVFP4 | FP16 | `gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt` |
| 120 | NVFP4 | FP16 | `gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt_sm120` |

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:100-131]()

### Output Shape Handling

Because FP4 operations often require padding to satisfy alignment requirements (e.g., block sizes of 16 or 32), the backend ensures the final result matches the expected logical shape:

```python
# From matmul/cutlass/backend.py:152-153
if out_shape is not None and out.shape != out_shape:
    out = out[: out_shape[0], : out_shape[1]]
```

**Sources:** [src/fouroversix/matmul/cutlass/backend.py:77-153]()

---

## Debugging and Validation

The library includes a `TransformerEngineQuantizeBackend` which is used to debug and validate the FP4 implementation against NVIDIA's reference `transformer_engine`.

### Validation Backend Capabilities

The `TransformerEngineQuantizeBackend` provides a reference for:
- 2D Quantization (`block_scale_2d`)
- Random Hadamard Transform (`rht`)
- NVFP4 quantization logic

```python
# From quantize/transformer_engine.py:88-98
from transformer_engine.pytorch.tensor.nvfp4_tensor import NVFP4Quantizer

q = NVFP4Quantizer(
    with_2d_quantization=config.block_scale_2d,
    with_rht=config.rht,
    with_post_rht_amax=config.rht,
    stochastic_rounding=config.round_style == RoundStyle.stochastic,
)
out = q.quantize(x)
```

**Sources:** [src/fouroversix/quantize/transformer_engine.py:12-98]()

---

# Page: PTQ Evaluation System

# PTQ Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ptq.md](docs/ptq.md)
- [scripts/ptq/__main__.py](scripts/ptq/__main__.py)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [scripts/resources.py](scripts/resources.py)

</details>



## Purpose and Scope

The PTQ Evaluation System provides a comprehensive framework for benchmarking post-training quantization (PTQ) methods on language models. This system enables systematic comparison of quantization techniques, including standard round-to-nearest (RTN) quantization, the Four Over Six (4/6) adaptive block scaling method, and advanced methods like AWQ, GPTQ, and SpinQuant.

The framework supports two primary evaluation pathways:
1.  **Hugging Face-based (Old):** Supports a wide variety of PTQ methods (AWQ, GPTQ, SpinQuant, SmoothQuant) and standard datasets like WikiText [README.md:65-96]().
2.  **vLLM-based (New):** Optimized for Adaptive Block-Scaled Data Types (4/6 and IF4) using vLLM for high-performance inference on Blackwell GPUs [README.md:42-63]().

This page provides an architectural overview. For details on specific methods, see [Evaluation Methods](#5.1). For usage instructions, see [Running Evaluations](#5.2). For cloud deployment, see [Modal Deployment](#5.3).

**Sources**: [README.md:42-96](), [scripts/ptq/__main__.py:1-132]()

---

## System Architecture

The evaluation system bridges user CLI commands to model execution through an orchestration layer that handles different backends (Hugging Face or vLLM) and environments (Local or Modal).

### Architecture Mapping: CLI to Code Entities

The following diagram maps high-level evaluation components to their specific code implementations.

```mermaid
graph TB
    subgraph "CLI Entrypoints"
        ptq_vllm["scripts.ptq<br/>(vLLM-based)"]
        ptq_hf["scripts.ptq_hf<br/>(HF-based)"]
    end
    
    subgraph "Evaluation Coordinators"
        local_coord["LocalEvaluationCoordinator<br/>scripts/ptq_hf/coordinators.py"]
        modal_coord["ModalEvaluationCoordinator<br/>scripts/ptq_hf/coordinators.py"]
    end
    
    subgraph "Evaluator Implementations"
        base_eval["PTQEvaluator<br/>scripts/ptq_hf/evaluators/evaluator.py"]
        rtn_eval["RTNEvaluator<br/>scripts/ptq_hf/evaluators/rtn.py"]
        spin_eval["SpinQuantEvaluator<br/>scripts/ptq_hf/evaluators/spinquant.py"]
    end
    
    subgraph "Inference Backends"
        vllm_serve["vllm serve<br/>scripts/ptq/__main__.py"]
        hf_model["AutoModelForCausalLM<br/>transformers"]
    end

    ptq_vllm --> vllm_serve
    ptq_hf --> local_coord
    ptq_hf --> modal_coord
    
    local_coord --> base_eval
    modal_coord --> base_eval
    
    base_eval -.-> rtn_eval
    base_eval -.-> spin_eval
    
    rtn_eval --> hf_model
```

**Diagram: PTQ Evaluation Architecture and Code Entity Mapping**

**Sources**: [scripts/ptq/__main__.py:146-157](), [scripts/ptq_hf/__main__.py:102-115](), [scripts/ptq_hf/evaluators/evaluator.py:1-30](), [scripts/ptq_hf/evaluators/rtn.py:32-112]()

---

## Evaluation Workflows

The system manages the lifecycle of a PTQ experiment: environment setup, quantization, inference, and metric collection.

### vLLM-based Workflow (New)
This workflow is used for benchmarking 4/6 and IF4 schemes. It launches a vLLM server with specialized quantization configs and queries it for task completion [scripts/ptq/__main__.py:146-157]().

1.  **Server Initialization:** Spawns a `vllm serve` process with specific flags like `--quantization if4` or `--quantization mxfp4_46` [scripts/ptq/__main__.py:146-157]().
2.  **Resource Management:** Automatically configures tensor parallelism and expert parallelism for MoE models (e.g., Qwen 3.5 A3B) [scripts/ptq/__main__.py:174-186]().
3.  **Persistence:** Results are stored in a local or remote SQLite database (`results.db`) using SQLAlchemy [scripts/ptq/__main__.py:47-56]().

### Hugging Face-based Workflow (Old)
This workflow supports complex PTQ methods that require calibration or optimization phases.

1.  **Method Dispatch:** The `LocalEvaluationCoordinator` selects an evaluator based on the `--ptq-method` flag (e.g., `rtn`, `awq`, `gptq`, `spinquant`) [scripts/ptq_hf/__main__.py:48-115]().
2.  **Quantization/Optimization:** Methods like SpinQuant invoke an optimizer (e.g., `SpinQuantOptimizer`) to learn rotation matrices before evaluation [scripts/ptq_hf/evaluators/spinquant.py:70-80]().
3.  **Benchmarking:** Uses the `lm_eval` framework to compute accuracy or perplexity [scripts/ptq_hf/__main__.py:21-24]().

**Sources**: [scripts/ptq/__main__.py:47-56](), [scripts/ptq/__main__.py:146-186](), [scripts/ptq_hf/evaluators/spinquant.py:70-131](), [README.md:42-96]()

---

## Execution Environments

The system is designed to be hardware-agnostic where possible but leverages specialized hardware for performance.

### Logic and Resource Flow

```mermaid
flowchart TD
    subgraph "Execution Choice"
        cli_call["python -m scripts.ptq"]
        modal_flag{"--modal?"}
    end

    subgraph "Local Environment"
        local_exec["Local Machine<br/>(Requires Blackwell for CUDA/Triton)"]
        sqlite_local["results.db<br/>(Local Filesystem)"]
    end

    subgraph "Modal Cloud Environment"
        modal_app["modal.App('fouroversix')"]
        gpu_b200["GPU='B200:8'<br/>scripts/ptq/__main__.py:74"]
        vol["modal.Volume<br/>'/fouroversix'"]
    end

    cli_call --> modal_flag
    modal_flag -->|No| local_exec
    modal_flag -->|Yes| modal_app
    
    local_exec --> sqlite_local
    modal_app --> gpu_b200
    gpu_b200 --> vol
    vol --> sqlite_remote["results.db<br/>(Remote Volume)"]
```

**Diagram: Execution Environment and Data Persistence Flow**

| Feature | Local Execution | Modal Execution |
| :--- | :--- | :--- |
| **Hardware** | User-provided (B200/RTX 5090 for speed) | Remote B200 GPUs [scripts/ptq/__main__.py:74]() |
| **Setup** | Manual dependency install [README.md:12-30]() | Automated via `get_image()` [scripts/resources.py:192-204]() |
| **Persistence** | Local SQLite file [scripts/ptq/__main__.py:50-51]() | Modal Volume (`/fouroversix`) [scripts/ptq/__main__.py:52-53]() |
| **Parallelism** | Multi-GPU local server [scripts/ptq/__main__.py:174-186]() | Distributed remote workers [scripts/ptq_hf/coordinators.py]() |

**Sources**: [scripts/ptq/__main__.py:47-56](), [scripts/ptq/__main__.py:72-79](), [scripts/resources.py:17-25](), [scripts/resources.py:192-204]()

---

## Key CLI Components

The evaluation system is controlled via two primary CLI modules:

*   **`scripts.ptq`**: The modern interface for vLLM-based evaluations. It supports schemes like `if4`, `mxfp4`, and `mxfp4_46` (4/6) [scripts/ptq/utils.py]().
*   **`scripts.ptq_hf`**: The legacy interface for method-heavy PTQ experiments. It supports options for `activation_scale_rule`, `weight_scale_rule`, and `weight_scale_2d` [scripts/ptq_hf/__main__.py:13-65]().

For details on configuration parameters and task selection, see [Running Evaluations](#5.2).

**Sources**: [scripts/ptq/__main__.py:80-94](), [scripts/ptq_hf/__main__.py:13-65]()

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/coordinators/base.py](scripts/ptq_hf/coordinators/base.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/smoothquant.py](scripts/ptq_hf/evaluators/smoothquant.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)

</details>



This page documents the post-training quantization (PTQ) evaluation methods available in the fouroversix repository. These methods enable benchmarking of different quantization strategies against language model tasks using evaluation frameworks like `lm-eval` and `vllm`.

For information about running these evaluations via the CLI, see [Running Evaluations](#5.2). For details about deploying evaluations on Modal cloud infrastructure, see [Modal Deployment](#5.3).

## Purpose and Scope

The PTQ evaluation system provides a range of methods from simple round-to-nearest baselines to advanced weight-rotation and activation-smoothing techniques. The system is designed to compare standard NVFP4 quantization against the **4/6 (Adaptive Block Scaling)** approach and the **IF4** data type.

The framework supports multiple evaluation methods:
1. **High Precision**: Baseline evaluation with no quantization.
2. **RTN (Round-to-Nearest)**: Standard NVFP4 quantization, optionally with 4/6 adaptive scaling.
3. **AWQ (Activation-aware Weight Quantization)**: Scales weights based on activation magnitudes.
4. **SmoothQuant**: Migrates quantization difficulty from activations to weights.
5. **SpinQuant**: Uses random Hadamard transforms and optimized rotation matrices to outlier-suppress activations.
6. **GPTQ**: Layer-wise second-order weight optimization (often combined with SpinQuant in this codebase).

**Sources**: [README.md:42-47](), [README.md:82-96](), [scripts/ptq_hf/utils.py:10-10]()

## PTQ Method Enumeration

The `PTQMethod` enum defines the available evaluation methods in the Hugging Face-based evaluation suite.

| Method | Enum Value | Description |
|--------|-----------|-------------|
| High Precision | `high_precision` | No quantization baseline. |
| RTN | `rtn` | Round-to-nearest quantization. |
| AWQ | `awq` | Activation-aware Weight Quantization. |
| SmoothQuant | `smoothquant` | Activation smoothing via channel scaling. |
| SpinQuant | `spinquant` | Rotation-based outlier suppression. |

**Sources**: [scripts/ptq_hf/utils.py:10-10](), [scripts/ptq_hf/__main__.py:48-48]()

## Evaluator Class Hierarchy

The system uses an object-oriented approach where each PTQ method is encapsulated in an evaluator class.

```mermaid
classDiagram
    class PTQEvaluator {
        <<abstract>>
        +quantize_model(model_name, ...) AutoModelForCausalLM
    }
    
    class RTNEvaluatorImpl {
        +quantize_model(model_name, ...) AutoModelForCausalLM
    }
    
    class SmoothQuantEvaluator {
        +get_calibration_tasks()
        +quantize_model(model_name, ...) AutoModelForCausalLM
    }
    
    class SpinQuantEvaluator {
        +quantize_model(model_name, ...) AutoModelForCausalLM
    }
    
    PTQEvaluator <|-- RTNEvaluatorImpl
    RTNEvaluatorImpl <|-- RTNEvaluator
    RTNEvaluatorImpl <|-- SmoothQuantEvaluator
    PTQEvaluator <|-- SpinQuantEvaluator
    
    note for RTNEvaluatorImpl "Standard RTN or 4/6 logic<br/>via HFFourOverSixConfig"
    note for SmoothQuantEvaluator "Implements channel scaling<br/>and alpha calibration"
    note for SpinQuantEvaluator "Handles weight rotation<br/>and GPTQ optimization"
```

**Diagram: PTQ Evaluator Class Hierarchy**

All evaluators implement `quantize_model`, which returns a `transformers` model ready for inference. For methods requiring calibration (SmoothQuant, SpinQuant), the framework handles multi-stage execution (calibration followed by evaluation).

**Sources**: [scripts/ptq_hf/evaluators/rtn.py:32-32](), [scripts/ptq_hf/evaluators/smoothquant.py:96-96](), [scripts/ptq_hf/evaluators/spinquant.py:150-150]()

## PTQ Method Details

### 1. Round-to-Nearest (RTN) and 4/6

The `RTNEvaluator` applies standard quantization. It can be configured for standard NVFP4 (static 6-bit scaling) or the improved 4/6 method (MSE-based adaptive scaling).

*   **Implementation**: It uses `HFFourOverSixConfig` to pass quantization parameters to the `transformers` loading pipeline [scripts/ptq_hf/evaluators/rtn.py:53-63]().
*   **4/6 Configuration**: Triggered by setting `--scale-rule mse` in the CLI [README.md:85-86]().
*   **Standard NVFP4**: Triggered by setting `--a-scale-rule static_6 --w-scale-rule static_6` [README.md:88-90]().

### 2. SmoothQuant

The `SmoothQuantEvaluator` implements the SmoothQuant algorithm, which smooths activation outliers by scaling channels and migrating the inverse scale to the weights.

*   **Calibration**: It performs a grid search over `ALPHA_CANDIDATES` (0.0 to 1.0) using `wikitext_train` to find the optimal smoothing factor [scripts/ptq_hf/evaluators/smoothquant.py:30-31]().
*   **Custom Modules**: It replaces standard `nn.Linear` with `FourOverSixLinearWithSmoothing`, which applies the smoothing scale `s` during the forward pass [scripts/ptq_hf/evaluators/smoothquant.py:34-86]().

### 3. SpinQuant

`SpinQuantEvaluator` handles rotation-based quantization. It suppresses outliers by rotating the hidden states into a space where values are more uniformly distributed.

*   **Optimization**: Uses `SpinQuantOptimizer` to run `optimize_rotation.py` from the `third_party/spinquant` submodule [scripts/ptq_hf/evaluators/spinquant.py:70-93]().
*   **Rotation**: Applies a Fast Hadamard Transform (FHT) or optimized rotation matrix `R` to the model weights [scripts/ptq_hf/evaluators/spinquant.py:204-206]().
*   **GPTQ**: After rotation, it optionally applies GPTQ optimization to the rotated weights [scripts/ptq_hf/evaluators/spinquant.py:192-223]().

### 4. High Precision Baseline

Loads the model in its native `bfloat16` or `float16` format to provide a ceiling for accuracy comparisons. It is invoked via `--ptq-method high_precision` [README.md:94-96]().

## Evaluation Data Flow

The following diagram illustrates how the `BaseEvaluationCoordinator` manages the lifecycle of an evaluation, from calibration to database storage.

```mermaid
graph TD
    CLI["CLI (__main__.py)"] --> Coord["Local/Modal Coordinator<br/>(BaseEvaluationCoordinator)"]
    Coord --> CalibCheck{"Calibration<br/>Required?"}
    
    subgraph CalibrationPhase ["Calibration Phase"]
        CalibCheck -- Yes --> SmoothCalib["SmoothQuantEvaluator<br/>get_calibration_tasks()"]
        CalibCheck -- Yes --> SpinOpt["SpinQuantOptimizer<br/>optimize()"]
    end
    
    Coord --> Quant["Evaluator<br/>quantize_model()"]
    Quant --> LM_Eval["LM Evaluation Harness / vLLM"]
    LM_Eval --> Results["Metric Results<br/>(Acc, PPL)"]
    
    Results --> DB["SQLite Database<br/>(Experiment Table)"]
    
    subgraph DataStorage ["Data Storage"]
        DB -- "save_results()" --> Session["SQLAlchemy Session"]
    end
```

**Diagram: Evaluation Data Flow and Orchestration**

**Sources**: [scripts/ptq_hf/coordinators/base.py:17-21](), [scripts/ptq_hf/coordinators/base.py:69-108](), [scripts/ptq_hf/evaluators/smoothquant.py:100-138]()

## Calibration and State Management

Methods like SmoothQuant and SpinQuant require a calibration step before the final evaluation can occur.

*   **Calibration Tasks**: Evaluators define `get_calibration_tasks` to specify datasets (e.g., `wikitext_train`) needed for parameter tuning [scripts/ptq_hf/evaluators/smoothquant.py:100-108]().
*   **Persistence**: Results are stored in a SQLite database via the `Experiment` model [scripts/ptq_hf/coordinators/base.py:81-99](). This allows the coordinator to skip already-evaluated tasks or retrieve calibrated parameters (like `smoothquant_alpha`) for subsequent runs [scripts/ptq_hf/evaluators/smoothquant.py:152-166]().

## Method Comparison Matrix

| Feature | RTN | 4/6 | AWQ | SmoothQuant | SpinQuant |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Data Type** | NVFP4 | NVFP4 / IF4 | NVFP4 | NVFP4 | NVFP4 |
| **Scaling** | Per-block (6-bit) | Adaptive (4/6-bit) | Per-channel | Per-channel | Per-channel |
| **Calibration** | No | No | Yes | Yes | Yes |
| **Complexity** | Low | Low | Medium | Medium | High |
| **Hardware** | Blackwell | Blackwell | Blackwell | Blackwell | Blackwell |

**Sources**: [README.md:42-47](), [README.md:82-96](), [scripts/ptq_hf/evaluators/smoothquant.py:30-31](), [scripts/ptq_hf/evaluators/spinquant.py:44-44]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ptq.md](docs/ptq.md)
- [scripts/ptq/__main__.py](scripts/ptq/__main__.py)
- [scripts/ptq/experiment.py](scripts/ptq/experiment.py)
- [scripts/ptq_hf/coordinators/local.py](scripts/ptq_hf/coordinators/local.py)

</details>



## Purpose and Scope

This document explains how to run post-training quantization evaluations using the `scripts.ptq` and `scripts.ptq_hf` CLI tools. It covers the command-line interface, local execution with multiprocessing, task configuration, and result interpretation using the SQLite experiment database.

**Sources:** [scripts/ptq/__main__.py:1-94](), [scripts/ptq_hf/coordinators/local.py:15-41]()

---

## CLI Interface (`scripts.ptq`)

The primary PTQ evaluation system for vLLM-integrated models is accessed through `scripts.ptq`. It supports running evaluations on local hardware or Modal cloud infrastructure.

### Execution Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `str` | Hugging Face model ID (e.g., `meta-llama/Llama-3.1-8B`). |
| `ptq_method` | `PTQMethod` | The quantization method (e.g., `rtn`, `high_precision`). |
| `quantization_scheme` | `QuantizationScheme` | Specific scheme like `fp8` or `fouroversix`. |
| `tasks` | `list[str]` | List of evaluation tasks (e.g., `wikitext`, `gsm8k`). |
| `rht` | `bool` | Whether to enable Random Hadamard Transform. |

### vLLM Server Configuration
When running evaluations, the script spawns a vLLM server process. The CLI automatically configures vLLM arguments based on the model architecture:
- **Expert Parallelism**: Enabled for MoE models (e.g., Qwen A17B) using `--enable-expert-parallel` [scripts/ptq/__main__.py:175-182]().
- **Reasoning Parsers**: Specific parsers are attached for models like `Qwen3.5` or `MiniMax-M2.5` [scripts/ptq/__main__.py:159-167](), [scripts/ptq/__main__.py:225-234]().
- **Quantization Flags**: Appends `--quantization` flags corresponding to the selected scheme and RHT status [scripts/ptq/__main__.py:151-157]().

**Sources:** [scripts/ptq/__main__.py:146-240]()

---

## Local Execution Architecture (`scripts.ptq_hf`)

For Hugging Face-based evaluations, the `LocalEvaluationCoordinator` manages the lifecycle of an experiment, including calibration and parallel task execution across GPUs.

### Coordination Logic
The coordinator uses `multiprocessing` with the `spawn` start method to ensure CUDA context isolation [scripts/ptq_hf/coordinators/local.py:97-112]().

```mermaid
flowchart TD
    subgraph LocalCoordinator ["LocalEvaluationCoordinator::start"]
        Init["Set start method: 'spawn'"]
        CheckSingle{"Single Task?"}
        SpawnWorkers["Spawn N Workers<br/>(One per GPU group)"]
        RunCalib["run_calibration_tasks()"]
        RunEval["Evaluate Tasks"]
    end

    subgraph WorkerProc ["Worker Process"]
        TaskQueue["task_queue.get()"]
        GetEval["get_evaluator(ptq_method)"]
        ExecEval["evaluator.evaluate()"]
        ResQueue["result_queue.put()"]
    end

    Init --> CheckSingle
    CheckSingle -- No --> SpawnWorkers
    SpawnWorkers --> RunCalib
    RunCalib --> TaskQueue
    TaskQueue --> GetEval
    GetEval --> ExecEval
    ExecEval --> ResQueue
    ResQueue --> Save["save_results() to results.db"]
```

**Sources:** [scripts/ptq_hf/coordinators/local.py:84-149](), [scripts/ptq_hf/coordinators/local.py:217-231]()

---

## Experiment Database (SQLite)

Evaluation results and metadata are persisted in a SQLite database (`results.db`). This allows the system to skip redundant experiments and provides a centralized location for analysis.

### Schema: `Experiment` Class
The `Experiment` class defines the table structure using SQLAlchemy [scripts/ptq/experiment.py:7-25]().

| Column | Type | Description |
|--------|------|-------------|
| `model` | `String` | Model identifier. |
| `task` | `String` | Evaluation task name. |
| `ptq_method` | `String` | Method used (e.g., `rtn`). |
| `quantization_scheme` | `String` | Format/Scheme (e.g., `fouroversix`). |
| `metric_value` | `Float` | The primary result (e.g., perplexity or accuracy). |
| `rht` | `Boolean` | RHT status. |
| `results` | `JSON` | Full raw output from the evaluator. |

### Task Skipping Logic
Before starting a run, the system queries the database to filter out tasks that have already been completed for the specific configuration [scripts/ptq/__main__.py:111-137]().

**Sources:** [scripts/ptq/experiment.py:10-25](), [scripts/ptq/__main__.py:47-56]()

---

## Dependency Requirements

Different PTQ methods require specific third-party submodules. These must be installed manually or via the `evals` extra.

| Method | Dependency | Installation Command |
|--------|------------|----------------------|
| **AWQ** | `llm-awq` | `pip install --no-deps third_party/llm-awq` |
| **GPTQ** | `qutlass`, `fp-quant` | `pip install third_party/qutlass` |
| **SpinQuant** | `fast-hadamard-transform` | `pip install third_party/fast-hadamard-transform` |

**Sources:** [docs/ptq.md:19-68]()

---

## Implementation Details: Worker and Evaluator

The `worker` function acts as the execution loop for parallel evaluations. It retrieves tasks (tuples of model, method, and kwargs) from a `multiprocessing.Queue`.

### Data Flow: CLI to Result
```mermaid
sequenceDiagram
    participant CLI as scripts.ptq CLI
    participant DB as results.db (SQLite)
    participant Q as task_queue
    participant W as Worker Process
    participant EV as Evaluator (HF/vLLM)

    CLI->>DB: Query existing experiments
    DB-->>CLI: Return skip_list
    CLI->>Q: Put (model, method, task_kwargs)
    W->>Q: Get task
    W->>EV: evaluator.evaluate(**task_kwargs)
    EV-->>W: Return results dict
    W->>DB: session.add(Experiment(...))
    W->>DB: session.commit()
```

**Sources:** [scripts/ptq_hf/coordinators/local.py:59-83](), [scripts/ptq_hf/coordinators/local.py:217-231](), [scripts/ptq/__main__.py:106-137]()

---

# Page: Modal Deployment

# Modal Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ptq.md](docs/ptq.md)
- [scripts/ptq/__main__.py](scripts/ptq/__main__.py)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [scripts/resources.py](scripts/resources.py)

</details>



This page documents how to run PTQ evaluations on [Modal](https://modal.com/) cloud infrastructure, including resource configuration, image building, and distributed execution on B200 GPUs. Modal deployment provides managed GPU resources and eliminates the need for local Blackwell GPU setup.

## Overview

Modal deployment enables cloud-based execution of PTQ evaluations through a managed infrastructure that handles GPU provisioning, dependency installation, and distributed task execution. The system uses the `--modal` flag in the PTQ CLI to switch from local multiprocessing to Modal's distributed execution model.

The Modal integration is implemented primarily in [scripts/resources.py]() and [scripts/ptq/__main__.py](), providing:
- Automated image building with all dependencies.
- Volume-based caching for models and evaluation results in a SQLite database.
- Secret management for HuggingFace and W&B credentials.
- Distributed task spawning and result gathering.
- Support for vLLM-based evaluations on 8x B200 GPU nodes.

**Sources**: [README.md:98-100](), [scripts/ptq/__main__.py:72-79](), [scripts/resources.py:21-25]()

## Modal Resource Architecture

```mermaid
graph TB
    subgraph "Modal Application: modal.App('fouroversix')"
        AppDef["app = modal.App('fouroversix')"]
    end
    
    subgraph "Persistent Resources"
        CacheVol["cache_volume<br/>modal.Volume.from_name('fouroversix')"]
        HFSecret["hf_secret<br/>modal.Secret.from_name('huggingface-secret')"]
        WandbSecret["wandb_secret<br/>modal.Secret.from_name('wandb-secret')"]
    end
    
    subgraph "Image Building: get_image()"
        BaseImage["Base: NVIDIA CUDA-DL images<br/>cuda_version_to_image_tag"]
        Dependencies["Dependency Enum:<br/>fouroversix, quartet_ii, qutlass,<br/>flash_attention, spinquant"]
        BuildProcess["Image construction:<br/>- Clone submodules<br/>- Install PyTorch<br/>- Compile kernels<br/>- Add source files"]
        FinalImage["modal.Image<br/>with all dependencies"]
    end
    
    subgraph "Function Definition"
        RunPTQFunc["@app.function(image=ptq_img, gpu='B200:8')<br/>run_ptq()"]
        RTNEval["@app.cls(image=rtn_img, gpu='B200')<br/>RTNEvaluator"]
    end
    
    subgraph "Execution Environment"
        Workers["Modal Workers<br/>with B200 GPUs"]
        Paths["FOUROVERSIX_CACHE_PATH=/fouroversix<br/>FOUROVERSIX_INSTALL_PATH=/root/fouroversix"]
    end
    
    AppDef --> RunPTQFunc
    AppDef --> RTNEval
    
    CacheVol -.->|"mounted for model/db caching"| Workers
    HFSecret -.->|"injected as env vars"| Workers
    WandbSecret -.->|"injected as env vars"| Workers
    
    BaseImage --> Dependencies
    Dependencies --> BuildProcess
    BuildProcess --> FinalImage
    FinalImage --> RunPTQFunc
    FinalImage --> RTNEval
    
    RunPTQFunc --> Workers
    RTNEval --> Workers
    
    Paths -.->|"set in environment"| Workers
```

**Modal Resource Configuration**

The Modal application and its resources are defined in [scripts/resources.py:17-25]():

| Resource | Code Entity | Purpose |
|----------|-----------|---------|
| `app` | `modal.App("fouroversix")` | Top-level Modal application container. |
| `cache_volume` | `modal.Volume.from_name("fouroversix")` | Persistent storage for HF models and `results.db`. |
| `hf_secret` | `modal.Secret.from_name("huggingface-secret")` | Credentials for model downloads. |
| `wandb_secret` | `modal.Secret.from_name("wandb-secret")` | Credentials for logging metrics. |

**Sources**: [scripts/resources.py:17-25](), [scripts/ptq/__main__.py:47-56]()

## Image Building Process

The repository uses a sophisticated image building system in `get_image()` that handles complex CUDA dependencies and submodule management.

```mermaid
flowchart TD
    Start["get_image() called"]
    
    BaseSelect{"Select base image<br/>cuda_version parameter"}
    BaseSelect -->|"12.8"| Base128["nvcr.io/nvidia/cuda-dl-base:25.03-cuda12.8-devel-ubuntu24.04"]
    BaseSelect -->|"12.9"| Base129["nvcr.io/nvidia/cuda-dl-base:25.06-cuda12.9-devel-ubuntu24.04"]
    
    Base128 --> SetupBase["Setup:<br/>- Add Python<br/>- apt install clang, git<br/>- uv_pip_install build system"]
    Base129 --> SetupBase
    
    SetupBase --> InstallTorch["Install PyTorch<br/>from CUDA-specific index"]
    
    InstallTorch --> SubmoduleLoop{"For each Submodule"}
    
    SubmoduleLoop --> CheckChanges{"has_untracked_or_unstaged_changes()?"}
    CheckChanges -->|"Yes"| AddLocal["img.add_local_dir()<br/>(Copy local files)"]
    CheckChanges -->|"No"| GitClone["img.run_commands()<br/>(git clone from remote)"]
    
    AddLocal --> DepLoop
    GitClone --> DepLoop
    
    DepLoop{"For each Dependency"}
    DepLoop -->|"flash_attention"| FA["install_flash_attn()"]
    DepLoop -->|"fouroversix"| F46["install_fouroversix() or<br/>install_fouroversix_non_editable()"]
    DepLoop -->|"qutlass"| QUT["install_qutlass()"]
    
    FA --> DepLoop
    F46 --> DepLoop
    QUT --> DepLoop
    
    DepLoop -->|"Done"| FinalImage["Return modal.Image"]
```

**Dependency Management**

The `Dependency` enum [scripts/resources.py:27-39]() and `Submodule` enum [scripts/resources.py:42-51]() manage the build environment. The system intelligently decides whether to copy local files or clone from remote URLs based on local git status [scripts/resources.py:53-70]().

**Specialized Images**:
- `ptq_img`: Configured for vLLM-based evaluations, installing `vllm==0.18.0` and `llmcompressor` [scripts/ptq/__main__.py:24-30]().
- `rtn_img`: Configured for Hugging Face-based Round-to-Nearest evaluations [scripts/ptq_hf/evaluators/rtn.py:17-21]().
- `spinquant_img`: Includes `fast_hadamard_transform` and `spinquant` submodules [scripts/ptq_hf/evaluators/spinquant.py:25-31]().

**Sources**: [scripts/resources.py:27-131](), [scripts/ptq/__main__.py:24-30](), [scripts/ptq_hf/evaluators/rtn.py:17-21]()

## Execution Flow: vLLM PTQ

For modern PTQ experiments (e.g., IF4, 4/6 with vLLM), the execution flow leverages high-performance B200 GPUs on Modal.

```mermaid
sequenceDiagram
    participant CLI as scripts.ptq CLI
    participant Coordinator as Modal Coordinator
    participant Server as vLLM Server (B200:8)
    participant Client as Evaluation Client
    participant DB as SQLite (results.db)

    CLI->>Coordinator: run_ptq.remote(model, quantization_scheme, ...)
    Coordinator->>DB: get_db_session()
    Coordinator->>DB: Check for existing results
    
    alt Task Not Done
        Coordinator->>Server: subprocess.Popen(["vllm", "serve", ...])
        Note over Server: Initializing 8x B200 GPUs
        Coordinator->>Coordinator: wait_for_server()
        
        loop For each task
            Coordinator->>Client: run_evaluation(task, model_url)
            Client-->>Coordinator: Evaluation metrics
            Coordinator->>DB: session.add(Experiment)
            Coordinator->>DB: cache_volume.commit()
        end
        
        Coordinator->>Server: cleanup() (SIGTERM)
    else Task Done
        Coordinator-->>CLI: Skip task
    end
```

**vLLM Server Configuration**

The `run_ptq` function [scripts/ptq/__main__.py:80-94]() configures the vLLM server with specific flags for the 4/6 and IF4 data types:
- `--quantization`: Set to `quantization_scheme.vllm_quantization_name` [scripts/ptq/__main__.py:151-157]().
- `--tensor-parallel-size`: Automatically set to `torch.cuda.device_count()` (usually 8 on Modal B200 nodes) [scripts/ptq/__main__.py:178-179]().
- `--enable-expert-parallel`: Enabled for MoE models like Qwen or Mixtral [scripts/ptq/__main__.py:180]().

**Sources**: [scripts/ptq/__main__.py:80-241](), [scripts/ptq/__main__.py:47-56]()

## Implementation Details

### Result Persistence
Modal workers use a SQLite database stored on the persistent volume to track experiment progress. The `get_db_session` function [scripts/ptq/__main__.py:47-56]() creates the engine at `/fouroversix/results.db`. After each task completion, `cache_volume.commit()` is called to ensure results are persisted across worker restarts [scripts/ptq_hf/evaluators/rtn.py:88-89]().

### Distributed Coordination
For the Hugging Face-based evaluation suite (`scripts.ptq_hf`), the `ModalEvaluationCoordinator` manages task distribution [scripts/ptq_hf/__main__.py:102-112](). It uses `app.run(detach=detach)` to allow users to disconnect while evaluations continue in the cloud [scripts/ptq_hf/__main__.py:101]().

### SpinQuant Optimization
SpinQuant requires a specialized two-step process on Modal:
1. **Optimization**: `SpinQuantOptimizer.optimize_on_modal` runs a training-like loop to find rotation matrices [scripts/ptq_hf/evaluators/spinquant.py:70-141]().
2. **Evaluation**: `SpinQuantEvaluator` applies the saved rotation matrices and performs quantization before evaluation [scripts/ptq_hf/evaluators/spinquant.py:150-241]().

**Sources**: [scripts/ptq/__main__.py:47-56](), [scripts/ptq_hf/evaluators/rtn.py:88-89](), [scripts/ptq_hf/evaluators/spinquant.py:70-241]()

---

# Page: Implementation Details

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [scripts/hadamard_code_gen.py](scripts/hadamard_code_gen.py)
- [setup.py](setup.py)
- [src/fouroversix/csrc/include/fp4_quant.h](src/fouroversix/csrc/include/fp4_quant.h)
- [src/fouroversix/csrc/include/fp4_quant_kernel.h](src/fouroversix/csrc/include/fp4_quant_kernel.h)
- [src/fouroversix/csrc/include/kernel_traits.h](src/fouroversix/csrc/include/kernel_traits.h)
- [src/fouroversix/csrc/include/utils.h](src/fouroversix/csrc/include/utils.h)
- [src/fouroversix/csrc/quantize/fp4_quant.cu](src/fouroversix/csrc/quantize/fp4_quant.cu)

</details>



## Purpose and Scope

This page provides a technical overview of fouroversix's internal implementation architecture, covering the build system, kernel generation, compilation pipeline, and runtime execution flow. This document focuses on the mechanics of how the system is built and executed, bridging from high-level backend abstractions to low-level kernel implementations.

For information about using the APIs, see [API Reference](#3). For backend selection logic and feature support, see [Backend Architecture](#4). For detailed information about specific implementation aspects, see the child pages: [Build System](#6.1), [Kernel Generation](#6.2), [CUDA Kernel Implementation](#6.3), [Python Bindings](#6.4), and [CUTLASS Integration](#6.5).

## Implementation Architecture Overview

The fouroversix implementation consists of four primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Python API Layer"
        API["Python Package<br/>src/fouroversix/*.py"]
        ApplyPTQ["apply_ptq()"]
        QuantizeFunc["quantize_to_fp4()"]
        MatmulFunc["fp4_matmul()"]
    end
    
    subgraph "Layer 2: Backend Abstraction"
        BackendPy["backend.py"]
        MatmulEnum["MatmulBackend enum"]
        QuantizeEnum["QuantizeBackend enum"]
        AutoSelect["Auto-selection logic"]
    end
    
    subgraph "Layer 3: Kernel Implementations"
        CUDAKernels["CUDA Kernels<br/>csrc/quantize/*.cu<br/>csrc/include/*.h"]
        TritonKernels["Triton Kernels<br/>src/fouroversix/triton/*.py"]
        PyTorchImpl["PyTorch Reference<br/>src/fouroversix/pytorch_backend.py"]
        CUTLASSKernels["CUTLASS GEMM<br/>csrc/gemm/*.cu"]
    end
    
    subgraph "Layer 4: Build Infrastructure"
        SetupPy["setup.py<br/>NinjaBuildExtension"]
        GenScript["scripts/generate_kernels.py"]
        CUTLASSLib["third_party/cutlass"]
        CompiledExt["fouroversix._C<br/>Compiled Extension Module"]
    end
    
    API --> ApplyPTQ
    API --> QuantizeFunc
    API --> MatmulFunc
    
    ApplyPTQ --> BackendPy
    QuantizeFunc --> BackendPy
    MatmulFunc --> BackendPy
    
    BackendPy --> MatmulEnum
    BackendPy --> QuantizeEnum
    BackendPy --> AutoSelect
    
    AutoSelect --> CUDAKernels
    AutoSelect --> TritonKernels
    AutoSelect --> PyTorchImpl
    AutoSelect --> CUTLASSKernels
    
    GenScript --> CUDAKernels
    SetupPy --> CompiledExt
    CUTLASSLib --> CUTLASSKernels
    CUDAKernels --> CompiledExt
    CUTLASSKernels --> CompiledExt
```

**Sources:** [setup.py:15-16](), [src/fouroversix/csrc/quantize/fp4_quant.cu:1-15]()

### Layer Responsibilities

| Layer | Components | Purpose | Key Files |
|-------|------------|---------|-----------|
| **Python API** | User-facing functions | Provides simple interface for quantization and matrix operations | `src/fouroversix/__init__.py`, `src/fouroversix/ptq.py` |
| **Backend Abstraction** | Enum types, selection logic | Routes operations to optimal backend based on hardware and features | `src/fouroversix/backend.py` |
| **Kernel Implementations** | CUDA, Triton, PyTorch, CUTLASS | Executes actual quantization and matmul operations | `src/fouroversix/csrc/**/*.cu`, `src/fouroversix/triton/*.py` |
| **Build Infrastructure** | Compilation, code generation | Builds optimized kernels for target architecture | `setup.py`, `scripts/generate_kernels.py` |

**Sources:** [setup.py:127-175](), [src/fouroversix/csrc/quantize/fp4_quant.cu:20-98]()

## Compilation and Execution Pipeline

The following diagram illustrates the complete flow from source code to runtime execution, including the specialized handling for Blackwell (SM100) and Thor (SM110) architectures.

```mermaid
graph TB
    subgraph "Build Time"
        SetupScript["setup.py"]
        GetGencodes["get_cuda_gencodes()"]
        NinjaExt["NinjaBuildExtension<br/>Parallel compilation"]
        NVCC["NVCC compilation<br/>-gencode arch=compute_100a<br/>-std=c++17 -O3"]
        
        SetupScript --> GetGencodes
        GetGencodes --> NinjaExt
        NinjaExt --> NVCC
    end
    
    subgraph "Runtime"
        UserCode["User Code<br/>quantize_to_fp4(tensor)"]
        QuantizeFunc["fouroversix.quantize()"]
        CheckGPU["get_compute_capability()"]
        CUDABackend["run_fp4_quant()"]
        
        UserCode --> QuantizeFunc
        QuantizeFunc --> CheckGPU
        CheckGPU -->|CC >= 10.0| CUDABackend
    end
```

**Sources:** [setup.py:52-91](), [src/fouroversix/csrc/quantize/fp4_quant.cu:127-132]()

## Kernel Generation System

The system uses specialized kernels to handle the 4-over-6 adaptive block scaling logic. The implementation switches between different configurations using template parameters and static switches.

### Kernel Traits and Configuration

The `FP4_quant_kernel_traits` struct defines the hardware-specific constants and layouts for the kernels, such as block sizes and shared memory layouts.

| Field | Purpose | Values |
|-------|---------|--------|
| `kBlockM` | Block size in M dimension | e.g., 128 [src/fouroversix/csrc/include/kernel_traits.h:68]() |
| `kGroupN` | Elements per quantization group | 16 (NVFP4) or 32 (MXFP4) [src/fouroversix/csrc/include/kernel_traits.h:67]() |
| `ScaleFactor` | Data type for scale factors | `float_e4m3_t` or `uint8_t` [src/fouroversix/csrc/include/kernel_traits.h:27]() |

**Sources:** [src/fouroversix/csrc/include/kernel_traits.h:44-139]()

### Adaptive Block Scaling (4-over-6)

The `AdaptiveBlockScalingRuleType` enum defines the selection rules for the 4-over-6 algorithm, which are processed inside the CUDA kernels to determine the optimal scaling factors.

| Rule | Description | Enum Value |
|------|-------------|------------|
| `MAE_4o6` | Mean Absolute Error selection | 2 [src/fouroversix/csrc/include/fp4_quant.h:15]() |
| `MSE_4o6` | Mean Squared Error selection | 3 [src/fouroversix/csrc/include/fp4_quant.h:16]() |
| `ABS_MAX_4o6` | Absolute Max selection | 4 [src/fouroversix/csrc/include/fp4_quant.h:17]() |

**Sources:** [src/fouroversix/csrc/include/fp4_quant.h:11-18](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:49-52]()

## Build System Architecture

The build system in `setup.py` orchestrates compilation of C++ and CUDA source files into the `fouroversix._C` extension module, with specific logic for managing hardware-specific flags.

### NinjaBuildExtension and Resource Management

The `NinjaBuildExtension` class manages parallel jobs based on available system memory to prevent OOM during heavy template instantiation.

```mermaid
graph TB
    CalcCores["max_num_jobs_cores =<br/>cpu_count() // 2"]
    CalcMemory["max_num_jobs_memory =<br/>free_memory_gb / 9"]
    SetMaxJobs["MAX_JOBS = min(cores, memory)"]
    
    CalcCores --> SetMaxJobs
    CalcMemory --> SetMaxJobs
```

**Sources:** [setup.py:170-205]()

### CUDA Gencode Mapping

The `get_cuda_gencodes()` function maps target architectures to specific `nvcc` flags based on the CUDA toolkit version.

| Target | CUDA Version | Flag |
|--------|--------------|------|
| Blackwell (100) | >= 12.8 | `-gencode arch=compute_100a,code=sm_100a` [setup.py:70]() |
| Thor (110) | >= 13.0 | `-gencode arch=compute_110f,code=sm_110` [setup.py:78]() |
| Thor (110) | 12.9 | `-gencode arch=compute_101f,code=sm_101` [setup.py:81]() |

**Sources:** [setup.py:52-91]()

## Backend Implementation Overview

### CUDA Quantization Entrypoint

The `run_fp4_quant` function acts as the main dispatcher, using static switches to select the correct template instantiation based on runtime parameters like `is_nvfp4` and `is_rht`.

```cpp
void run_fp4_quant(FP4_quant_params &params, cudaStream_t stream)
{
    FP16_SWITCH(!params.is_bf16, [&]
                { BOOL_SWITCH(params.is_nvfp4, Is_nvfp4, [&]
                              { BOOL_SWITCH(params.is_rht, Is_rht, [&]
                                            { BOOL_SWITCH(params.is_transpose, Is_transpose, [&]
                                                          { run_fp4_quant_<fp16_type, Is_nvfp4, Is_rht, Is_transpose>(params, stream); }); }); }); });
}
```

**Sources:** [src/fouroversix/csrc/quantize/fp4_quant.cu:90-97]()

### Random Hadamard Transform (RHT)

RHT is implemented as a device-side transformation using pre-generated Hadamard matrices. The `hadamard_code_gen.py` script generates optimized unrolled code for these transforms.

**Sources:** [scripts/hadamard_code_gen.py:58-70](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:144-156]()

## Child Pages

For detailed information about specific implementation aspects:

- **[Build System](#6.1)** - Detailed build configuration, wheel distribution, and `setup.py` logic.
- **[Kernel Generation](#6.2)** - Documentation on how kernels are specialized for different data types and architectures.
- **[CUDA Kernel Implementation](#6.3)** - Deep dive into `fp4_quant_kernel.h` and the adaptive block scaling implementation.
- **[Python Bindings](#6.4)** - Details on the `fouroversix.quantize` entrypoint and PyTorch integration.
- **[CUTLASS Integration](#6.5)** - Integration of CUTLASS for FP4 GEMM operations on Blackwell GPUs.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the build system for the `fouroversix` package, which orchestrates the compilation of Python source code, C++/CUDA extensions, and integration with third-party libraries. The build system supports automated wheel selection from GitHub Releases, custom parallel compilation via Ninja, and specialized CUDA kernel compilation targeting Blackwell GPU architectures.

For information about the generated kernels themselves, see [Kernel Generation](#6.2). For details on the CUDA kernel implementations, see [CUDA Kernel Implementation](#6.3). For the CUTLASS library integration specifics, see [CUTLASS Integration](#6.5).

## Build System Architecture

The build system consists of three main components: package configuration, build orchestration (including a pre-built wheel caching mechanism), and conditional compilation logic.

```mermaid
graph TB
    subgraph "Configuration Files"
        pyproject["pyproject.toml<br/>Package metadata<br/>Dependencies<br/>Build requirements"]
        gitmodules[".gitmodules<br/>CUTLASS submodule reference"]
        manifest["MANIFEST.in<br/>Source inclusion patterns"]
    end
    
    subgraph "Build Orchestration"
        setup["setup.py<br/>Main build script"]
        ninja["NinjaBuildExtension<br/>Custom build extension<br/>Job parallelization"]
        cached["CachedWheelsCommand<br/>Remote wheel lookup"]
    end
    
    subgraph "Compilation Decision"
        skip_check{"SKIP_CUDA_BUILD<br/>environment variable"}
        force_check{"FORCE_BUILD<br/>environment variable"}
        sources["Source Collection<br/>*.cu, *.cpp files<br/>from csrc/"]
    end
    
    subgraph "CUDA Extension Build"
        cuda_ext["CUDAExtension<br/>fouroversix._C module"]
        compile_flags["Compilation Flags<br/>NVCC: -O3, sm_100a, sm_120<br/>CXX: -O3, -std=c++17"]
        include_dirs["Include Directories<br/>CUTLASS headers<br/>csrc/include headers"]
    end
    
    subgraph "Build Outputs"
        py_only["Python-only Installation<br/>No compiled kernels"]
        full_pkg["Full Package<br/>Python + CUDA kernels"]
    end
    
    pyproject --> setup
    gitmodules --> include_dirs
    manifest --> sources
    
    setup --> cached
    setup --> ninja
    setup --> skip_check
    
    cached -->|"Wheel found"| full_pkg
    cached -->|"Not found / FORCE_BUILD"| force_check
    
    skip_check -->|"Set to '1'"| py_only
    skip_check -->|"Not set or '0'"| sources
    
    sources --> cuda_ext
    compile_flags --> cuda_ext
    include_dirs --> cuda_ext
    
    cuda_ext --> ninja
    ninja --> full_pkg
```

**Sources:** [setup.py:17-25](), [MANIFEST.in:1-12](), [.gitmodules:1-3]()

## Pre-built Wheel Selection

The `setup.py` script implements a `CachedWheelsCommand` that attempts to download pre-compiled binaries from GitHub Releases before falling back to a local build. This significantly reduces installation time for users on supported platforms.

### Wheel URL Construction
The function `get_wheel_url()` [setup.py:107-124]() constructs a download URL based on:
- **Package Version**: Hardcoded as `1.1.0` [setup.py:19]().
- **PyTorch Version**: Detected via `torch.__version__` [setup.py:108]().
- **CUDA Version**: Defaults to `12.8` for compatibility [setup.py:116]().
- **Python Version**: e.g., `cp310` [setup.py:109]().
- **ABI Compatibility**: Checks `_GLIBCXX_USE_CXX11_ABI` [setup.py:112]().

### CachedWheelsCommand Logic
The `CachedWheelsCommand` ([setup.py:127-169]()) overrides the standard `bdist_wheel` command:
1. **Force Check**: If `FORCE_BUILD` is set, it skips caching [setup.py:143-144]().
2. **Download Attempt**: Uses `urllib.request.urlretrieve` to fetch the wheel [setup.py:150]().
3. **Fallback**: If an `HTTPError` or `URLError` occurs, it calls `super().run()` to initiate a local source build [setup.py:164-167]().

**Sources:** [setup.py:107-169]()

## Build Orchestration

The `setup.py` script orchestrates the local compilation process using `NinjaBuildExtension`.

### NinjaBuildExtension
The `NinjaBuildExtension` class ([setup.py:170-205]()) optimizes parallel compilation by calculating the maximum number of concurrent jobs based on available system resources to prevent Out-of-Memory (OOM) errors during heavy template instantiation.

| Metric | Calculation Logic | Source |
|-------|------------------|--------|
| **CPU Limit** | `max(1, os.cpu_count() // 2)` | [setup.py:184]() |
| **Memory Limit** | `int(free_memory_gb / 9)` (9GB per job) | [setup.py:190-192]() |
| **Final MAX_JOBS** | `min(max_num_jobs_cores, max_num_jobs_memory)` | [setup.py:195]() |

**Sources:** [setup.py:170-205]()

## CUDA Compilation Configuration

When local compilation is required, the system configures a `CUDAExtension` with flags targeting specific NVIDIA architectures, particularly the Blackwell (SM 100) family.

### Architecture-Specific Gencodes
The `get_cuda_gencodes()` function ([setup.py:52-91]()) dynamically generates `-gencode` flags based on the `nvcc` version:
- **Blackwell Support**: Requires CUDA >= 12.8. Adds `sm_100a` and `sm_103a` [setup.py:68-74]().
- **Thor Support**: Maps architecture `110` to `sm_101` for CUDA 12.9, or `sm_110` for CUDA 13.0+ [setup.py:76-82]().
- **Forward Compatibility**: Supports `sm_120` on CUDA 12.8/12.9 toolkits [setup.py:84-89]().

### Compilation Flags
The build system applies optimization flags for both C++ and NVCC compilers ([setup.py:236-252]()):

| Compiler | Flags | Purpose |
|----------|-------|---------|
| **CXX** | `-O3`, `-std=c++17` | Standard optimizations [setup.py:237]() |
| **NVCC** | `-O3`, `-std=c++17`, `--use_fast_math` | CUDA performance optimizations [setup.py:238-245]() |
| **NVCC** | `-U__CUDA_NO_HALF_OPERATORS__` | Enable half-precision operators [setup.py:241]() |
| **NVCC** | `-DNDEBUG` | Disable debug assertions [setup.py:246]() |

**Sources:** [setup.py:52-91](), [setup.py:236-252]()

## Include Directories and Submodules

The build system integrates the CUTLASS library and internal headers.

```mermaid
graph LR
    subgraph "Include Paths"
        cutlass_inc["third_party/cutlass/include"]
        cutlass_util["third_party/cutlass/tools/util/include"]
        internal_inc["src/fouroversix/csrc/include"]
    end
    
    subgraph "Source Files"
        cu_files["src/fouroversix/csrc/**/*.cu"]
        cpp_files["src/fouroversix/csrc/**/*.cpp"]
    end
    
    cu_files --> ext["CUDAExtension: fouroversix._C"]
    cpp_files --> ext
    cutlass_inc --> ext
    cutlass_util --> ext
    internal_inc --> ext
```

The `MANIFEST.in` file ensures that all required C++, CUDA, and CUTLASS header/source files are included in the source distribution ([MANIFEST.in:1-12]()).

**Sources:** [setup.py:253-258](), [MANIFEST.in:1-12]()

## CI/CD Pipeline: GitHub Actions

The repository uses GitHub Actions to automate the build and distribution of wheels across a matrix of environments.

### Workflow: `publish.yml`
The `publish.yml` workflow ([.github/workflows/publish.yml:8-102]()) triggers on new tags (`v*`):
1. **Setup Release**: Creates a GitHub Release [.github/workflows/publish.yml:16-34]().
2. **Build Matrix**: Generates wheels for a matrix of OS (Ubuntu x86/ARM), Python (3.10-3.14), PyTorch (2.8-2.10), and CUDA (12.9, 13.0) [.github/workflows/publish.yml:38-51]().
3. **ABI Variants**: Builds separate wheels for `cxx11_abi` `TRUE` and `FALSE` to ensure compatibility with different PyTorch distributions (e.g., standard wheels vs. NVCR images) [.github/workflows/publish.yml:47-51]().

### Build Template: `_build.yml`
The reusable `_build.yml` template ([.github/workflows/_build.yml:1-170]()) handles the environment setup:
- **Disk Space**: Frees space by removing unused tools like Android/Dotnet [.github/workflows/_build.yml:63-72]().
- **Swap**: Sets up 10GB of swap space to handle memory-intensive compilation [.github/workflows/_build.yml:74-79]().
- **CUDA Toolkit**: Installs specific versions using `Jimver/cuda-toolkit` [.github/workflows/_build.yml:80-92]().
- **Build Execution**: Sets `MAX_JOBS` based on the CUDA version (e.g., 1 job for CUDA 12.9 to avoid OOM) [.github/workflows/_build.yml:158]().

**Sources:** [.github/workflows/publish.yml:1-102](), [.github/workflows/_build.yml:1-170]()

---

# Page: Kernel Generation

# Kernel Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_kernels.py](scripts/generate_kernels.py)
- [scripts/hadamard_code_gen.py](scripts/hadamard_code_gen.py)
- [src/fouroversix/csrc/include/fp4_quant.h](src/fouroversix/csrc/include/fp4_quant.h)
- [src/fouroversix/csrc/include/kernel_traits.h](src/fouroversix/csrc/include/kernel_traits.h)
- [src/fouroversix/csrc/quantize/fp4_quant.cu](src/fouroversix/csrc/quantize/fp4_quant.cu)

</details>



## Purpose and Scope

This page documents the kernel generation system used in `fouroversix` to create specialized CUDA kernel instantiations for FP4 quantization operations. The `generate_kernels.py` script automatically generates multiple variants of quantization kernels, each optimized for specific configurations of data types, FP4 formats, and computational modes. This pre-generation approach enables compile-time specialization while avoiding excessive code duplication in the source tree.

For information about the build system that compiles these generated kernels, see [Build System](6.1). For details on the actual CUDA kernel implementations, see [CUDA Kernel Implementation](6.3).

## System Overview

The kernel generation system creates specialized template instantiations for FP4 quantization kernels. Rather than writing separate implementations for each combination of configuration parameters, the system uses a single template-based implementation and generates explicit instantiations for all supported configurations.

**Kernel Generation Pipeline**

```mermaid
graph LR
    Script["generate_kernels.py"] --> Config["Kernel Configuration Space"]
    Config --> Generator["Kernel Generator"]
    Generator --> Templates["Template Instantiation"]
    Templates --> Output["Generated .cu Files"]
    Output --> BuildSystem["setup.py Build System"]
    
    subgraph "Configuration Parameters"
        SM["SM Version: 100"]
        SrcDtype["Source Dtype: fp16, bf16"]
        IsNVFP4["FP4 Format: nvfp4, mxfp4"]
        IsRHT["RHT: true, false"]
        IsTranspose["Transpose: true, false"]
    end
    
    SM --> Config
    SrcDtype --> Config
    IsNVFP4 --> Config
    IsRHT --> Config
    IsTranspose --> Config
```

**Sources:** [scripts/generate_kernels.py:1-137]()

## Kernel Configuration Space

The kernel generator produces variants across multiple configuration dimensions. Each dimension represents a compile-time parameter that affects kernel behavior and performance characteristics.

### Configuration Parameters

| Parameter | Values | Purpose | Code Reference |
|-----------|--------|---------|----------------|
| `SM` | `[100]` | Target GPU architecture (Blackwell) | [scripts/generate_kernels.py:14]() |
| `src_dtype` | `fp16`, `bf16` | Input tensor data type | [scripts/generate_kernels.py:8-11]() |
| `is_nvfp4` | `true`, `false` | FP4 format (NVFP4 vs MXFP4) | [scripts/generate_kernels.py:15]() |
| `is_rht` | `true`, `false` | Random Hadamard Transform | [scripts/generate_kernels.py:17]() |
| `is_transpose` | `true`, `false` | Transposed input layout | [scripts/generate_kernels.py:16]() |

The total number of kernel variants is the Cartesian product of these parameters: `2 (dtypes) × 2 (formats) × 2 (rht) × 2 (transpose) × 1 (sm) = 16 kernels`.

**Configuration Space Enumeration**

```mermaid
graph TD
    Root["Kernel Variants"] --> Op["fp4_quant Operation"]
    
    Op --> DT1["fp16"]
    Op --> DT2["bf16"]
    
    DT1 --> NV1["nvfp4"]
    DT1 --> MX1["mxfp4"]
    
    NV1 --> RHT1["RHT: true"]
    NV1 --> RHT2["RHT: false"]
    
    RHT1 --> TR1["Trans: true"]
    RHT1 --> TR2["Trans: false"]
    
    TR1 --> SM1["SM 100"]
```

**Sources:** [scripts/generate_kernels.py:14-17](), [scripts/generate_kernels.py:86-102]()

## Kernel Representation

The `Kernel` dataclass encapsulates all information needed to generate a single kernel variant, including its configuration parameters, template content, and output filename.

### Kernel Dataclass Structure

```mermaid
classDiagram
    class Kernel {
        +int sm
        +str src_dtype
        +str is_nvfp4
        +str is_rht
        +str is_transpose
        +str op
        +template() str
        +filename() str
    }
    
    class TemplateGeneration {
        get_fp4_quant_template()
    }
    
    Kernel --> TemplateGeneration : generates via
```

**Sources:** [scripts/generate_kernels.py:48-84]()

### Filename Convention

Generated kernel filenames follow a systematic naming convention that encodes all configuration parameters:

**Pattern:** `{op}_{src_dtype}_{fp4_format}_{rht_}_{trans_}sm{sm}.cu`

**Examples:**
- `fp4_quant_fp16_nvfp4_sm100.cu` - FP16 input, NVFP4 format, no RHT, no transpose [scripts/generate_kernels.py:78-83]()
- `fp4_quant_bf16_mxfp4_rht_trans_sm100.cu` - BF16 input, MXFP4 format, with RHT, transposed [scripts/generate_kernels.py:78-83]()

**Sources:** [scripts/generate_kernels.py:74-83]()

## Template System

The template system generates C++ code that instantiates the appropriate kernel function based on configuration parameters. Each generated file contains a template specialization that calls the correct kernel launcher function.

### Template Structure

```mermaid
graph TB
    TemplateFunc["get_fp4_quant_template()"] --> FormatCheck{"is_nvfp4?"}
    
    FormatCheck -->|"true"| NVFunc["run_nvfp4_quant"]
    FormatCheck -->|"false"| MXFunc["run_mxfp4_quant"]
    
    NVFunc --> RHTCheck1{"is_rht?"}
    
    RHTCheck1 -->|"true"| NVRHTFunc["run_nvfp4_quant_rht"]
    RHTCheck1 -->|"false"| NVFunc
    
    NVRHTFunc --> Output["Template Instantiation Code"]
```

**Sources:** [scripts/generate_kernels.py:20-45]()

### Generated Template Code

The template function `get_fp4_quant_template()` [scripts/generate_kernels.py:20-45]() generates C++ code with the following structure:

1. **Include directive:** References the template header file `fp4_quant_launch_template.h` [scripts/generate_kernels.py:37]()
2. **Namespace:** All code is wrapped in the `fouroversix` namespace [scripts/generate_kernels.py:38]()
3. **Template specialization:** Explicit instantiation of `run_fp4_quant_<>` with specific template parameters [scripts/generate_kernels.py:40-41]()
4. **Function call:** Invokes the appropriate launcher function (`run_nvfp4_quant`, `run_mxfp4_quant`, or their RHT variants) with the transpose parameter [scripts/generate_kernels.py:42]()

**Sources:** [scripts/generate_kernels.py:37-45]()

## Generation Process

The kernel generation process follows a straightforward pipeline: enumerate all configurations, generate template code for each, and write to output files.

### Generation Pipeline

```mermaid
flowchart TD
    Start["main() Entry Point"] --> SetOutput["Determine Output Directory"]
    SetOutput --> GetKernels["get_all_kernels()"]
    
    GetKernels --> Product["itertools.product() over all config dimensions"]
    Product --> CreateKernel["Create Kernel instance for each combination"]
    CreateKernel --> Loop{"More kernels?"}
    
    Loop -->|"Yes"| WriteKernel["write_kernel()"]
    WriteKernel --> GenTemplate["Generate template content via kernel.template"]
    GenTemplate --> WriteFile["Write .cu file to output directory"]
    WriteFile --> Loop
```

**Sources:** [scripts/generate_kernels.py:86-120]()

## Auxiliary Generation: Hadamard Transform

In addition to the main quantization kernels, the system includes a specific generator for Hadamard transform code used in RHT (Random Hadamard Transform).

### Hadamard Code Generation

The `scripts/hadamard_code_gen.py` script generates the `hadamard_mult_thread_16` function [scripts/hadamard_code_gen.py:61](). This function performs a fixed-size Hadamard transform on a thread-local array of floats.

- **Matrix Source:** Uses a 16x16 Hadamard matrix defined in `had_16` [scripts/hadamard_code_gen.py:25-42]().
- **Output:** Generates `src/fouroversix/csrc/include/hadamard_transform_te.h` [scripts/hadamard_code_gen.py:105-107]().
- **Implementation:** Unrolls the matrix multiplication into explicit additions and subtractions for maximum performance [scripts/hadamard_code_gen.py:84-95]().

**Sources:** [scripts/hadamard_code_gen.py:1-112]()

## Usage and Workflow

### Command Line Interface

```bash
# Generate kernels to default location (src/fouroversix/csrc/quantize)
python scripts/generate_kernels.py

# Generate kernels to custom location
python scripts/generate_kernels.py --output_dir /path/to/output
```

**Sources:** [scripts/generate_kernels.py:122-136]()

### When to Regenerate

- **Architecture Updates:** If adding support for new GPU architectures, the `SM` list must be updated [scripts/generate_kernels.py:14]().
- **Format Changes:** If adding new quantization formats or modifying existing ones (NVFP4/MXFP4) [scripts/generate_kernels.py:15]().
- **Feature Flags:** If introducing new compile-time flags like `is_rht` or `is_transpose` [scripts/generate_kernels.py:16-17]().

**Sources:** [scripts/generate_kernels.py:14-17]()

---

# Page: CUDA Kernel Implementation

# CUDA Kernel Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/hadamard_code_gen.py](scripts/hadamard_code_gen.py)
- [src/fouroversix/csrc/fp4_gemm.cu](src/fouroversix/csrc/fp4_gemm.cu)
- [src/fouroversix/csrc/include/fp4_quant.h](src/fouroversix/csrc/include/fp4_quant.h)
- [src/fouroversix/csrc/include/fp4_quant_kernel.h](src/fouroversix/csrc/include/fp4_quant_kernel.h)
- [src/fouroversix/csrc/include/fp4_quant_launch_template.h](src/fouroversix/csrc/include/fp4_quant_launch_template.h)
- [src/fouroversix/csrc/include/hadamard_transform.h](src/fouroversix/csrc/include/hadamard_transform.h)
- [src/fouroversix/csrc/include/kernel_traits.h](src/fouroversix/csrc/include/kernel_traits.h)
- [src/fouroversix/csrc/include/utils.h](src/fouroversix/csrc/include/utils.h)
- [src/fouroversix/csrc/quantize/fp4_quant.cu](src/fouroversix/csrc/quantize/fp4_quant.cu)

</details>



This document describes the internal CUDA kernel architecture for FP4 quantization and GEMM operations in the `fouroversix` library. It covers kernel traits, memory layouts, the two-phase kernel execution model, and the integration of specialized hardware features for Blackwell GPUs.

## Overview

The CUDA kernel implementation provides high-performance FP4 quantization and matrix multiplication for Blackwell GPUs (SM 10.0+). The implementation is structured around specialized kernels for quantization and utilizes CUTLASS for high-performance GEMM operations. The quantization process uses a **two-phase kernel execution model**: a prologue kernel that computes scale factors and normalization constants, followed by a main kernel that performs the actual quantization.

The kernel architecture leverages CUTLASS and CuTe libraries for type-safe tensor operations and optimized memory layouts. All kernels are templated on data type, FP4 format (NVFP4/MXFP4), and quantization features to generate specialized code paths.

**Sources:** [src/fouroversix/csrc/include/fp4_quant_kernel.h:1-502](), [src/fouroversix/csrc/include/fp4_quant.h:1-53](), [src/fouroversix/csrc/fp4_gemm.cu:39-143]()

## Kernel Architecture

### Two-Phase Execution Model

The quantization system splits work into two distinct kernels to handle global reductions and block-level dependencies efficiently.

```mermaid
flowchart TD
    Input["Input Tensor<br/>(BF16/FP16)"]
    Prologue["compute_fp4_quant_prologue_block<br/>Phase 1: Scale Factor Computation"]
    Main["compute_fp4_quant_block<br/>Phase 2: Quantization"]
    Output1["Scale Factors (SFT)<br/>Temporary Global Memory"]
    Output2["amax_ptr<br/>Atomic Max Reduction"]
    Output3["Quantized Data (x_e2m1)<br/>Packed 4-bit values"]
    Output4["Final Scale Factors (x_sf)<br/>e4m3 format"]
    
    Input --> Prologue
    Prologue --> Output1
    Prologue --> Output2
    Output1 --> Main
    Output2 --> Main
    Input --> Main
    Main --> Output3
    Main --> Output4
    
    subgraph "Prologue Kernel"
        Prologue
    end
    
    subgraph "Main Kernel"
        Main
    end
```

**Prologue Kernel Responsibilities:**
- Load input data into shared memory (`sX`) [src/fouroversix/csrc/include/fp4_quant_kernel.h:92-127]().
- Compute per-group maximum absolute values [src/fouroversix/csrc/include/fp4_quant_kernel.h:133-162]().
- Perform block-wide reduction for normalization constants using `Allreduce` [src/fouroversix/csrc/include/fp4_quant_kernel.h:165-174]().
- Write temporary scale factors (`x_sft_ptr`) to global memory [src/fouroversix/csrc/include/fp4_quant_kernel.h:177-191]().

**Main Kernel Responsibilities:**
- Reload input data and temporary scale factors from global memory [src/fouroversix/csrc/include/fp4_quant_kernel.h:287-331]().
- Apply Adaptive Block Scaling (4-over-6) algorithm if enabled [src/fouroversix/csrc/include/fp4_quant_kernel.h:351-368]().
- Perform FP4 quantization and pack values into 4-bit representation [src/fouroversix/csrc/include/fp4_quant_kernel.h:337-421]().
- Write final scale factors with specialized memory layouts for hardware compatibility [src/fouroversix/csrc/include/fp4_quant_kernel.h:433-487]().

**Sources:** [src/fouroversix/csrc/include/fp4_quant_kernel.h:29-202](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:204-501]()

### Kernel Function Hierarchy

The C++ entry points utilize template specialization and dynamic dispatch to select the correct kernel configuration.

```mermaid
graph TB
    run_nvfp4_quant["run_nvfp4_quant&lt;T, Is_transpose&gt;<br/>Template function"]
    run_mxfp4_quant["run_mxfp4_quant&lt;T, Is_transpose&gt;<br/>Template function"]
    
    launch_prologue["launch_fp4_quant_prologue<br/>&lt;Kernel_traits, Is_nvfp4, Is_rht, Is_transpose&gt;"]
    launch_main["launch_fp4_quant<br/>&lt;Kernel_traits, Is_nvfp4, Is_rht, Is_transpose&gt;"]
    
    kernel_prologue["fp4_quant_prologue_kernel<br/>&lt;Kernel_traits, Is_nvfp4, Is_rht,<br/>Is_transpose, Is_rtn, kSelectionRule&gt;<br/>__global__ kernel"]
    kernel_main["fp4_quant_kernel<br/>&lt;Kernel_traits, Is_nvfp4, Is_rht,<br/>Is_transpose, Is_rtn, kSelectionRule&gt;<br/>__global__ kernel"]
    
    compute_prologue["compute_fp4_quant_prologue_block<br/>__device__ function"]
    compute_main["compute_fp4_quant_block<br/>__device__ function"]
    
    run_nvfp4_quant --> launch_prologue
    run_nvfp4_quant --> launch_main
    run_mxfp4_quant --> launch_prologue
    run_mxfp4_quant --> launch_main
    
    launch_prologue --> kernel_prologue
    launch_main --> kernel_main
    
    kernel_prologue --> compute_prologue
    kernel_main --> compute_main
```

**Sources:** [src/fouroversix/csrc/include/fp4_quant_launch_template.h:107-143](), [src/fouroversix/csrc/include/fp4_quant_launch_template.h:54-102]()

## Kernel Traits and Configuration

### Kernel Traits Structure

The `FP4_quant_kernel_traits` template defines compile-time kernel configuration parameters. It specializes behavior based on the target format (NVFP4 vs MXFP4) and block dimensions.

```mermaid
classDiagram
    class Base_kernel_traits {
        +float E2M1_MAX_VALUE = 6.0
        +float E4M3_MAX_VALUE = 448.0
        +Element (half_t or bfloat16_t)
        +ScaleFactor (float_e4m3_t or uint8_t)
        +MMA_Atom_Arch
        +SmemCopyAtom
    }
    
    class FP4_quant_kernel_traits {
        +int kBlockM (128)
        +int kBlockN (64 or 128)
        +int kGroupN (16 for NVFP4, 32 for MXFP4)
        +int kNWarps (4)
        +int kNThreads (128)
        +SmemLayoutX
        +SmemLayoutSFT
        +SmemLayoutSF
        +GmemTiledCopyX
        +size_t kSmemSize
    }
    
    Base_kernel_traits <|-- FP4_quant_kernel_traits
```

**Key Parameters:**

| Parameter | NVFP4 Value | MXFP4 Value | Description |
|-----------|-------------|-------------|-------------|
| `kBlockM` | 128 | 128 | Block dimension in M (rows) [src/fouroversix/csrc/include/kernel_traits.h:65]() |
| `kBlockN` | 64 | 128 | Block dimension in N (columns) [src/fouroversix/csrc/include/kernel_traits.h:66]() |
| `kGroupN` | 16 | 32 | Quantization group size [src/fouroversix/csrc/include/kernel_traits.h:67]() |
| `ScaleFactor` | `float_e4m3_t` | `uint8_t` | Scale factor data type [src/fouroversix/csrc/include/kernel_traits.h:27]() |

**Sources:** [src/fouroversix/csrc/include/kernel_traits.h:17-42](), [src/fouroversix/csrc/include/kernel_traits.h:46-143]()

### Memory Layout Configuration

The kernel traits define specialized memory layouts for shared memory tensors to ensure coalesced access:

- **SmemLayoutX**: Input data in shared memory, shaped `(kBlockM, kBlockN)` [src/fouroversix/csrc/include/kernel_traits.h:99]().
- **SmemLayoutSFT**: Temporary scale factors, shaped `(kBlockM, kBlockN/kGroupN)` [src/fouroversix/csrc/include/kernel_traits.h:104]().
- **SmemLayoutSF**: Final scale factors with a layout optimized for hardware block scaling (`kBlockMSF` x 16) [src/fouroversix/csrc/include/kernel_traits.h:109]().

**Sources:** [src/fouroversix/csrc/include/kernel_traits.h:99-111]()

## Adaptive Block Scaling (4-over-6)

The 4-over-6 algorithm is implemented within the quantization kernels via the `AdaptiveBlockScalingRuleType` enumeration.

### Selection Rules
The kernel supports several strategies for selecting between 4-bit and 6-bit scaling ranges:
- `STATIC_6` (0): Fixed 6-bit range.
- `STATIC_4` (1): Fixed 4-bit range.
- `MAE_4o6` (2): Adaptive selection based on Mean Absolute Error.
- `MSE_4o6` (3): Adaptive selection based on Mean Squared Error.
- `ABS_MAX_4o6` (4): Adaptive selection based on absolute maximum values.

**Sources:** [src/fouroversix/csrc/include/fp4_quant.h:11-18](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:49-52]()

### Random Hadamard Transform (RHT)
If `Is_rht` is true, the kernel applies a Hadamard transform to the input group before quantization to reduce outliers. The transform is implemented in `hadamard_transform.h` using auto-generated code for group sizes 16 and 32.

**Sources:** [src/fouroversix/csrc/include/hadamard_transform.h:16-52](), [src/fouroversix/csrc/include/fp4_quant_kernel.h:144-156]()

## GEMM Implementation

The matrix multiplication kernels utilize CUTLASS 3.x and the `Sm100` (Blackwell) architecture tags.

```mermaid
flowchart LR
    A["Tensor A (FP4)"]
    B["Tensor B (FP4)"]
    Asf["A Scale Factors"]
    Bsf["B Scale Factors"]
    
    subgraph "CUTLASS Sm100 Pipeline"
        CollectiveMain["CollectiveMainloop<br/>OpClassBlockScaledTensorOp"]
        CollectiveEpi["CollectiveEpilogue<br/>LinearCombination"]
        GemmAdapter["GemmUniversalAdapter"]
    end
    
    A & B & Asf & Bsf --> CollectiveMain
    CollectiveMain --> GemmAdapter
    GemmAdapter --> D["Output D (BF16/FP16)"]
```

**Implementation Details:**
- **Operator Class**: Uses `cutlass::arch::OpClassBlockScaledTensorOp` for native hardware support of block-scaled FP4 [src/fouroversix/csrc/fp4_gemm.cu:65]().
- **Alignment**: Requires 32-element alignment for FP4 operands (A and B) [src/fouroversix/csrc/fp4_gemm.cu:44-47]().
- **Scale Factors**: Uses interleaved layouts for scale factors (`LayoutSFA`, `LayoutSFB`) as required by the Sm100 architecture [src/fouroversix/csrc/fp4_gemm.cu:100-101]().

**Sources:** [src/fouroversix/csrc/fp4_gemm.cu:39-143]()

## Utility Functions

### Warp Reductions
The library provides a generic `Allreduce` struct for warp-level reductions (max, sum, etc.) using `__shfl_xor_sync`.

**Sources:** [src/fouroversix/csrc/include/utils.h:120-144]()

### Numeric Conversions
Specialized inline functions handle conversions and activations (like ReLU) using inline PTX for maximum performance on SM80+ architectures.

**Sources:** [src/fouroversix/csrc/include/utils.h:34-93]()

## Architecture Requirements

The kernels require Blackwell (SM 10.0) architecture for native FP4 GEMM support. Quantization kernels are protected by macros to ensure they are only compiled for supported hardware.

```cpp
#if defined(__CUDA_ARCH__) && __CUDA_ARCH__ >= 1000
#define ARCH_SUPPORTS_FLASH
#endif
```

**Sources:** [src/fouroversix/csrc/include/fp4_quant_launch_template.h:19-27](), [src/fouroversix/csrc/quantize/fp4_quant.cu:128-131]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/csrc/bindings.cpp](src/fouroversix/csrc/bindings.cpp)
- [src/fouroversix/csrc/fp4_gemm_sm120.cu](src/fouroversix/csrc/fp4_gemm_sm120.cu)
- [src/fouroversix/matmul/cutlass/ops.py](src/fouroversix/matmul/cutlass/ops.py)
- [src/fouroversix/quantize/cuda/__init__.py](src/fouroversix/quantize/cuda/__init__.py)
- [src/fouroversix/quantize/cuda/ops.py](src/fouroversix/quantize/cuda/ops.py)

</details>



## Purpose and Scope

This document explains how C++ and CUDA kernel implementations are exposed to Python through PyTorch's custom operator mechanism. The bindings layer bridges high-performance CUDA/C++ backend implementations with the Python user-facing API. This page focuses on technical details of the binding registration, module initialization, and operator signatures using the `torch.library` system.

---

## Extension Module Architecture

The Python bindings are implemented as a C extension module named `fouroversix._C` that is compiled during package installation. This module serves as the interface between Python code and the compiled CUDA/C++ kernels.

**Diagram: Extension Module Architecture**

```mermaid
graph TB
    subgraph "Python Layer"
        UserAPI["User API<br/>apply_ptq, quantize_to_fp4, fp4_matmul"]
        OpsPy["quantize/cuda/ops.py<br/>matmul/cutlass/ops.py"]
        TorchOps["torch.ops.fouroversix"]
    end
    
    subgraph "C Extension Module"
        ModuleInit["PyInit__C()<br/>src/fouroversix/csrc/bindings.cpp"]
        TorchLibrary["TORCH_LIBRARY(fouroversix)<br/>Operator registration"]
    end
    
    subgraph "Registered Operators"
        QuantOp["quantize<br/>Tensor -> (Tensor, Tensor, Tensor)"]
        GemmSM120["gemm_*_sm120<br/>Blackwell specific GEMMs"]
        GemmBase["gemm_*_tnt<br/>General GEMM operators"]
    end
    
    subgraph "CUDA/C++ Implementations"
        SM120Impl["gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120<br/>src/fouroversix/csrc/fp4_gemm_sm120.cu"]
        Helper["helper.h<br/>Validation helpers"]
    end
    
    UserAPI --> OpsPy
    OpsPy --> TorchOps
    TorchOps --> TorchLibrary
    
    ModuleInit --> TorchLibrary
    
    TorchLibrary --> QuantOp
    TorchLibrary --> GemmSM120
    TorchLibrary --> GemmBase
    
    GemmSM120 --> SM120Impl
    SM120Impl --> Helper
```

**Sources:** [src/fouroversix/csrc/bindings.cpp:1-36](), [src/fouroversix/quantize/cuda/ops.py:1-25](), [src/fouroversix/matmul/cutlass/ops.py:1-19]()

---

## Module Initialization

The extension module is initialized using the standard Python C API through the `PyInit__C` function. This function creates a module object with the name `_C` that serves as the container for all registered operations.

**Key Implementation Details:**

| Component | Purpose |
|-----------|---------|
| `PyInit__C()` | C extension module entry point [src/fouroversix/csrc/bindings.cpp:6-21]() |
| `PyModuleDef` | Module definition structure specifying module name `_C` [src/fouroversix/csrc/bindings.cpp:8-19]() |
| `fouroversix._C` | The module is imported in Python to load the shared library [src/fouroversix/quantize/cuda/ops.py:3]() |

The module uses global state (`-1` size) and does not directly expose methods through `PyModuleDef.m_methods`. Instead, it relies on the PyTorch dispatcher.

**Sources:** [src/fouroversix/csrc/bindings.cpp:4-22]()

---

## PyTorch Custom Operator Registration

The `TORCH_LIBRARY` macro is used to register custom operators in the `fouroversix` namespace. This allows the operators to be called via `torch.ops.fouroversix`.

### Operator Signatures

The following operators are defined in the C++ bindings:

| Operator Name | Signature |
|---------------|-----------|
| `quantize` | `(Tensor x, bool is_nvfp4, bool is_rtn, bool is_rht, bool is_2d, bool is_transpose, int selection_rule, int rbits) -> (Tensor, Tensor, Tensor)` [src/fouroversix/csrc/bindings.cpp:28]() |
| `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt` | `(Tensor A, Tensor B, Tensor A_sf, Tensor B_sf, Tensor alpha) -> Tensor` [src/fouroversix/csrc/bindings.cpp:29]() |
| `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120` | `(Tensor A, Tensor B, Tensor A_sf, Tensor B_sf, Tensor alpha) -> Tensor` [src/fouroversix/csrc/bindings.cpp:30]() |
| `gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt_sm120` | `(Tensor A, Tensor B, Tensor A_sf, Tensor B_sf, Tensor alpha) -> Tensor` [src/fouroversix/csrc/bindings.cpp:34]() |

**Sources:** [src/fouroversix/csrc/bindings.cpp:26-35]()

---

## Python Wrappers and Fake Kernels

To support PyTorch features like `torch.compile` and Meta-tensor (Fake Tensor) propagation, the codebase provides Python wrappers and registers fake implementations.

### Quantization Wrapper
The `quantize` function in `src/fouroversix/quantize/cuda/ops.py` calls the dispatcher [src/fouroversix/quantize/cuda/ops.py:16-25](). It also defines a fake kernel for shape and dtype inference:

- **Output 1 (Quantized):** Shape `[rows, cols // 2]`, dtype `uint8` [src/fouroversix/quantize/cuda/ops.py:40]().
- **Output 2 (Scale Factors):** Dtype `float8_e4m3fn` if `is_nvfp4`, else `float8_e8m0fnu` [src/fouroversix/quantize/cuda/ops.py:41-45]().
- **Output 3 (Norm Constant):** Dtype `float32` [src/fouroversix/quantize/cuda/ops.py:46]().

### GEMM Wrappers
The CUTLASS-based GEMM operations are wrapped in `src/fouroversix/matmul/cutlass/ops.py`. Each wrapper (e.g., `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt`) calls its respective `torch.ops.fouroversix` entry [src/fouroversix/matmul/cutlass/ops.py:13-19](). 

Fake kernels are registered for these GEMMs to return tensors of shape `[M, N]` with the appropriate output dtype (e.g., `bfloat16` or `float16`) [src/fouroversix/matmul/cutlass/ops.py:30-32](), [src/fouroversix/matmul/cutlass/ops.py:150-152]().

**Sources:** [src/fouroversix/quantize/cuda/ops.py:28-47](), [src/fouroversix/matmul/cutlass/ops.py:22-183]()

---

## Data Flow: Python to C++ Implementation

When a user calls a quantization or matmul operation, the data flows from high-level Python through the dispatcher into specialized CUDA implementations.

**Diagram: Matmul Data Flow (SM120 Example)**

```mermaid
sequenceDiagram
    participant Py as Python (matmul/cutlass/ops.py)
    participant Dispatch as torch.ops.fouroversix
    participant Cpp as C++ (fp4_gemm_sm120.cu)
    participant Guard as at::cuda::CUDAGuard
    participant Validation as helper.h

    Py->>Dispatch: gemm_mxfp4mxfp4_..._sm120(A, B, A_sf, B_sf, alpha)
    Dispatch->>Cpp: gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120(...)
    Cpp->>Guard: device_guard(A.device())
    Cpp->>Validation: torch::checkAllContiguous(...)
    Cpp->>Validation: check_and_get_fp4_matmul_dims(...)
    Cpp->>Cpp: gemm.initialize(args)
    Cpp->>Cpp: gemm.run()
    Cpp-->>Py: return D (torch::Tensor)
```

**Implementation Details in `fp4_gemm_sm120.cu`:**
- **Device Management:** Uses `at::cuda::CUDAGuard` to ensure the correct GPU context [src/fouroversix/csrc/fp4_gemm_sm120.cu:45]().
- **Input Validation:** Calls `torch::checkAllContiguous` and `torch::checkDeviceType` to verify input integrity [src/fouroversix/csrc/fp4_gemm_sm120.cu:110-112]().
- **Type Safety:** Uses `check_block_scale_factor_type` to ensure scale factors match expected MX/NV formats [src/fouroversix/csrc/fp4_gemm_sm120.cu:114-115]().
- **CUTLASS Integration:** Configures `GemmUniversalAdapter` with `Sm120` architecture tags and `OpClassBlockScaledTensorOp` [src/fouroversix/csrc/fp4_gemm_sm120.cu:68-69]().

**Sources:** [src/fouroversix/csrc/fp4_gemm_sm120.cu:43-132](), [src/fouroversix/matmul/cutlass/ops.py:35-48]()

---

## Summary of Key Bindings

| Python Entry Point | C++ Implementation Function | Primary Use Case |
|-------------------|----------------------------|------------------|
| `ops.quantize` | `quantize` | Hardware-accelerated 4/6 quantization [src/fouroversix/quantize/cuda/ops.py:16]() |
| `ops.gemm_mxfp4..._sm120` | `gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120` | Blackwell-optimized MXFP4 Matmul [src/fouroversix/csrc/fp4_gemm_sm120.cu:43]() |
| `ops.gemm_nvfp4..._sm120` | `gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt_sm120` | Blackwell-optimized NVFP4 Matmul [src/fouroversix/csrc/bindings.cpp:32]() |

**Sources:** [src/fouroversix/csrc/bindings.cpp:26-35](), [src/fouroversix/matmul/cutlass/ops.py:1-184]()

---

# Page: CUTLASS Integration

# CUTLASS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/csrc/bindings.cpp](src/fouroversix/csrc/bindings.cpp)
- [src/fouroversix/csrc/fp4_gemm_sm120.cu](src/fouroversix/csrc/fp4_gemm_sm120.cu)
- [src/fouroversix/csrc/include/element_traits.hpp](src/fouroversix/csrc/include/element_traits.hpp)

</details>



## Purpose and Scope

This document describes how the NVIDIA CUTLASS library is integrated into fouroversix to provide high-performance native FP4 GEMM operations on Blackwell GPUs. The integration enables efficient matrix multiplication with 4-bit floating-point data without requiring dequantization to higher precision formats.

This page covers the C++ implementation details of CUTLASS-based kernels. For user-facing API and backend selection, see [CUTLASS Backend](#4.5). For build system configuration, see [Build System](#6.1). For Python bindings, see [Python Bindings](#6.4).

**Sources**: [src/fouroversix/csrc/fp4_gemm_sm120.cu:1-41](), [src/fouroversix/csrc/bindings.cpp:24-35]()

---

## CUTLASS Submodule Integration

The fouroversix project includes CUTLASS as a Git submodule. This submodule provides the template-based GEMM infrastructure required for block-scaled FP4 operations.

```mermaid
graph TB
    subgraph "Repository Structure"
        Repo["fouroversix Repository"]
        ThirdParty["third_party/"]
        CutlassDir["cutlass/"]
    end
    
    subgraph "CUTLASS Source"
        GitHubCutlass["github.com/NVIDIA/cutlass.git"]
    end
    
    subgraph "Integration Points"
        FP4GEMM_SM120["fp4_gemm_sm120.cu"]
        ElementTraits["element_traits.hpp"]
        Bindings["bindings.cpp"]
    end
    
    Repo --> ThirdParty
    ThirdParty --> CutlassDir
    GitHubCutlass -.->|"Git Submodule"| CutlassDir
    
    CutlassDir --> FP4GEMM_SM120
    CutlassDir --> ElementTraits
    CutlassDir --> Bindings
```

**Submodule Configuration**

The build system includes CUTLASS headers during compilation of CUDA extensions. CUTLASS provides header-only template libraries, so no separate CUTLASS library compilation is required.

**Sources**: [src/fouroversix/csrc/fp4_gemm_sm120.cu:1-12]()

---

## Element Traits System

The `element_traits` template structure in `element_traits.hpp` maps CUTLASS element types to PyTorch tensor properties and quantization parameters. This abstraction enables type-safe interoperation between CUTLASS kernels and PyTorch tensors.

```mermaid
graph LR
    subgraph "CUTLASS Types"
        MXFP4["cutlass::mx_float4_t<br/>cutlass::float_e2m1_t"]
        NVFP4["cutlass::nv_float4_t<br/>cutlass::float_e2m1_t"]
        BF16["cutlass::bfloat16_t"]
        FP16["cutlass::half_t"]
    end
    
    subgraph "Element Traits"
        TraitsStruct["element_traits<T>"]
    end
    
    subgraph "PyTorch Properties"
        ScalarType["at::ScalarType<br/>kByte / kBFloat16 / kHalf"]
        BlockScaleFactor["block_scale_factor_type<br/>e8m0fnu / e4m3fn"]
        BlockSize["block_size<br/>16 / 32"]
        PackingFactor["packing_factor<br/>2 / 4"]
    end
    
    MXFP4 --> TraitsStruct
    NVFP4 --> TraitsStruct
    BF16 --> TraitsStruct
    FP16 --> TraitsStruct
    
    TraitsStruct --> ScalarType
    TraitsStruct --> BlockScaleFactor
    TraitsStruct --> BlockSize
    TraitsStruct --> PackingFactor
```

### Element Traits Specializations

The system defines specializations for each supported element type:

**MXFP4 Format** (`cutlass::mx_float4_t<cutlass::float_e2m1_t>`):
- Block size: 32 elements [src/fouroversix/csrc/include/element_traits.hpp:16-16]()
- Packing factor: 2 (two 4-bit values per byte) [src/fouroversix/csrc/include/element_traits.hpp:17-17]()
- Block scale factor type: `at::kFloat8_e8m0fnu` [src/fouroversix/csrc/include/element_traits.hpp:19-19]()
- Scalar type: `at::kByte` [src/fouroversix/csrc/include/element_traits.hpp:20-20]()

**NVFP4 Format** (`cutlass::nv_float4_t<cutlass::float_e2m1_t>`):
- Block size: 16 elements [src/fouroversix/csrc/include/element_traits.hpp:46-46]()
- Packing factor: 2 [src/fouroversix/csrc/include/element_traits.hpp:47-47]()
- Block scale factor type: `at::kFloat8_e4m3fn` [src/fouroversix/csrc/include/element_traits.hpp:49-49]()
- Scalar type: `at::kByte` [src/fouroversix/csrc/include/element_traits.hpp:50-50]()

### Helper Functions

**`check_block_scale_factor_type<Element>`** - Validates that a scale factor tensor has the correct PyTorch scalar type for the given CUTLASS element type. [src/fouroversix/csrc/include/element_traits.hpp:71-77]()

**`check_and_get_fp4_matmul_dims`** - Validates tensor dimensions and unpacks logical matrix dimensions from packed 4-bit tensors. Accounts for packing factors and verifies scale factor tensor sizes match the logical data dimensions. [src/fouroversix/csrc/include/element_traits.hpp:122-170]()

**Sources**: [src/fouroversix/csrc/include/element_traits.hpp:8-171]()

---

## FP4 GEMM Kernel Architecture

The CUTLASS integration implements FP4 GEMM operations specifically optimized for Blackwell GPUs (SM120). Due to compiler issues with templated functions in SM120, these are implemented as non-templated functions. [src/fouroversix/csrc/fp4_gemm_sm120.cu:35-37]()

```mermaid
graph TD
    subgraph "Input Tensors"
        TensorA["A: Packed FP4 Tensor<br/>Shape: [M, K/2]<br/>Type: uint8"]
        TensorB["B: Packed FP4 Tensor<br/>Shape: [N, K/2]<br/>Type: uint8"]
        ScaleA["A_sf: Scale Factors<br/>e4m3fn or e8m0fnu"]
        ScaleB["B_sf: Scale Factors<br/>e4m3fn or e8m0fnu"]
        Alpha["alpha: Per-tensor scalar"]
    end
    
    subgraph "CUTLASS Kernel Components"
        CollectiveMainloop["CollectiveMainloop<br/>Block-scaled TensorOp<br/>FP4 × FP4 → FP32 accumulation"]
        CollectiveEpilogue["CollectiveEpilogue<br/>FP32 → BF16/FP16 conversion"]
        GemmKernel["GemmUniversal<br/>Kernel Dispatcher"]
    end
    
    subgraph "Configuration (SM120)"
        MmaTileShape["MmaTileShape<br/>_128 × _128 × _128"]
        ClusterShape["ClusterShape<br/>_1 × _1 × _1"]
        ArchTag["Sm120 Architecture"]
        OpClass["OpClassBlockScaledTensorOp"]
    end
    
    subgraph "Output"
        TensorD["D: Result Tensor<br/>Shape: [M, N]<br/>Type: BF16/FP16"]
    end
    
    TensorA --> CollectiveMainloop
    TensorB --> CollectiveMainloop
    ScaleA --> CollectiveMainloop
    ScaleB --> CollectiveMainloop
    Alpha --> CollectiveEpilogue
    
    MmaTileShape --> GemmKernel
    ClusterShape --> GemmKernel
    ArchTag --> GemmKernel
    OpClass --> GemmKernel
    
    CollectiveMainloop --> GemmKernel
    CollectiveEpilogue --> GemmKernel
    
    GemmKernel --> TensorD
```

### Kernel Components (SM120)

**CollectiveMainloop** - Implements the block-scaled tensor operation that performs FP4 × FP4 multiplication with FP32 accumulation. [src/fouroversix/csrc/fp4_gemm_sm120.cu:82-89]()
- **Operator Class**: `cutlass::arch::OpClassBlockScaledTensorOp` [src/fouroversix/csrc/fp4_gemm_sm120.cu:69-69]()
- **Policy**: `cutlass::gemm::KernelTmaWarpSpecializedCooperative` [src/fouroversix/csrc/fp4_gemm_sm120.cu:70-70]()

**CollectiveEpilogue** - Performs post-processing operations including:
- Type conversion from FP32 accumulator to output type (BF16 or FP16) [src/fouroversix/csrc/fp4_gemm_sm120.cu:72-80]()
- **Alignment**: Configured for 128-bit memory access for D matrix. [src/fouroversix/csrc/fp4_gemm_sm120.cu:64-64]()

**GemmKernel** - The `cutlass::gemm::kernel::GemmUniversal` instantiation that combines mainloop and epilogue. Dispatched through `cutlass::gemm::device::GemmUniversalAdapter`. [src/fouroversix/csrc/fp4_gemm_sm120.cu:91-97]()

**Sources**: [src/fouroversix/csrc/fp4_gemm_sm120.cu:43-97]()

---

## CUTLASS Configuration and Templates

The GEMM kernel is configured through template parameters that control tile sizes, cluster configuration, and scheduling policies for the SM120 architecture.

### SM120 Configuration Table

| Parameter | Configuration Value |
|-----------|---------------------|
| `MmaTileShape` | `Shape<_128, _128, _128>` [src/fouroversix/csrc/fp4_gemm_sm120.cu:51-51]() |
| `ClusterShape` | `Shape<_1, _1, _1>` [src/fouroversix/csrc/fp4_gemm_sm120.cu:52-52]() |
| `AlignmentA/B` | 32 [src/fouroversix/csrc/fp4_gemm_sm120.cu:61-62]() |
| `LayoutATag` | `cutlass::layout::RowMajor` [src/fouroversix/csrc/fp4_gemm_sm120.cu:56-56]() |
| `LayoutBTag` | `cutlass::layout::ColumnMajor` [src/fouroversix/csrc/fp4_gemm_sm120.cu:57-57]() |

### Kernel Arguments Construction

The GEMM kernel requires specific argument structures that map PyTorch tensors to CUTLASS types:

```mermaid
graph LR
    subgraph "PyTorch Tensors"
        A["A<br/>torch::Tensor"]
        B["B<br/>torch::Tensor"]
        A_sf["A_sf<br/>torch::Tensor"]
        B_sf["B_sf<br/>torch::Tensor"]
    end
    
    subgraph "Stride/Layout Computation"
        make_stride["cutlass::make_cute_packed_stride"]
        tile_atom["Sm1xxBlkScaledConfig::<br/>tile_atom_to_shape_SFA/SFB"]
    end
    
    subgraph "Gemm::Arguments"
        mode["GemmUniversalMode::kGemm"]
        problem_shape["Problem Shape<br/>[M, N, K, 1]"]
        mainloop_args["Mainloop Arguments"]
    end
    
    A --> make_stride
    B --> make_stride
    A_sf --> tile_atom
    B_sf --> tile_atom
    
    make_stride --> mainloop_args
    tile_atom --> mainloop_args
    
    mode --> problem_shape
    mainloop_args --> problem_shape
```

**Stride Computation** - Uses `cutlass::make_cute_packed_stride` to compute appropriate strides for packed FP4 data, accounting for the packing of two 4-bit values per byte. [src/fouroversix/csrc/fp4_gemm_sm120.cu:124-127]()

**Scale Factor Layout** - Scale factors use interleaved layout computed by `Sm1xxBlkScaledConfig::tile_atom_to_shape_SFA/SFB`. [src/fouroversix/csrc/fp4_gemm_sm120.cu:130-131]()

**Sources**: [src/fouroversix/csrc/fp4_gemm_sm120.cu:120-141]()

---

## PyTorch Binding Registration

The CUTLASS GEMM kernels are exposed to PyTorch through the `TORCH_LIBRARY` macro in `bindings.cpp`.

### Registered Operations

The library registers multiple GEMM operation variants specifically for SM120:

- **`gemm_mxfp4mxfp4_accum_fp32_out_bf16_tnt_sm120`**: MXFP4 × MXFP4 with BF16 output. [src/fouroversix/csrc/bindings.cpp:30-30]()
- **`gemm_nvfp4nvfp4_accum_fp32_out_bf16_tnt_sm120`**: NVFP4 × NVFP4 with BF16 output. [src/fouroversix/csrc/bindings.cpp:32-32]()
- **`gemm_nvfp4nvfp4_accum_fp32_out_fp16_tnt_sm120`**: NVFP4 × NVFP4 with FP16 output. [src/fouroversix/csrc/bindings.cpp:34-34]()

These operations are invoked from the Python backend layer through PyTorch's custom operator dispatch mechanism. See [Python Bindings](#6.4) for dispatch implementation details.

**Sources**: [src/fouroversix/csrc/bindings.cpp:24-35]()

---

# Page: Model Integration and Extensions

# Model Integration and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/diffusers/test_diffusers.py](scripts/diffusers/test_diffusers.py)
- [src/fouroversix/diffusers/__init__.py](src/fouroversix/diffusers/__init__.py)
- [src/fouroversix/diffusers/config.py](src/fouroversix/diffusers/config.py)
- [src/fouroversix/diffusers/utils.py](src/fouroversix/diffusers/utils.py)
- [src/fouroversix/model/modules/__init__.py](src/fouroversix/model/modules/__init__.py)
- [src/fouroversix/model/modules/gpt_oss.py](src/fouroversix/model/modules/gpt_oss.py)
- [src/fouroversix/model/modules/linear.py](src/fouroversix/model/modules/linear.py)
- [src/fouroversix/model/modules/qwen.py](src/fouroversix/model/modules/qwen.py)
- [src/fouroversix/weight_conversions/__init__.py](src/fouroversix/weight_conversions/__init__.py)
- [src/fouroversix/weight_conversions/conversions.py](src/fouroversix/weight_conversions/conversions.py)
- [src/fouroversix/weight_conversions/gpt_oss.py](src/fouroversix/weight_conversions/gpt_oss.py)

</details>



The `fouroversix` library provides a robust infrastructure for integrating FP4 quantization into complex model architectures and third-party ecosystems. This page serves as a high-level overview of the specialized quantized modules, weight conversion utilities, and integrations with frameworks like Hugging Face Diffusers and vLLM.

## Quantized Model Modules

The core of the model integration layer is a set of drop-in replacement modules that implement the **Four Over Six** quantization logic. These modules are registered via the `QuantizedModule` system and handle both forward and backward passes (using the **Quartet II** method).

*   **FourOverSixLinear**: A differentiable FP4 linear layer that supports standard matrix multiplication as well as specialized backward passes using Randomized Hadamard Transforms (RHT) [src/fouroversix/model/modules/linear.py:40-41]().
*   **MoE Support**: Specialized implementations for Mixture-of-Experts (MoE) architectures, including `FourOverSixGptOssMLP` [src/fouroversix/model/modules/gpt_oss.py:21-22]() and `FourOverSixQwenExperts` [src/fouroversix/model/modules/qwen.py:24-28](). These modules optimize expert execution through grouped operations.
*   **Quartet II Backward**: Implements the training-capable backward pass where gradients are quantized to FP4 using RHT to maintain accuracy [src/fouroversix/model/modules/linear.py:107-111]().

For details on implementation and the registry system, see [Quantized Model Modules](#7.1).

### Model Entity Mapping
The following diagram illustrates how high-level model components map to specific `fouroversix` classes.

Model Architecture to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        LinearLayer["Standard Linear Layer"]
        MoEMLP["Mixture of Experts MLP"]
        QwenExpert["Qwen MoE Experts"]
    end

    subgraph "Code Entity Space (fouroversix.model.modules)"
        FourOverSixLinear["FourOverSixLinear"]
        FourOverSixGptOssMLP["FourOverSixGptOssMLP"]
        FourOverSixQwenExperts["FourOverSixQwenExperts"]
    end

    LinearLayer --> FourOverSixLinear
    MoEMLP --> FourOverSixGptOssMLP
    QwenExpert --> FourOverSixQwenExperts

    FourOverSixLinear -.-> |"implements"| LinearFunc["FourOverSixLinearFunction"]
    FourOverSixGptOssMLP -.-> |"uses"| GptExperts["FourOverSixGptOssExperts"]
```
**Sources:** [src/fouroversix/model/modules/linear.py:40-43](), [src/fouroversix/model/modules/gpt_oss.py:21-22](), [src/fouroversix/model/modules/qwen.py:24-28]().

---

## Weight Conversions

To support loading pre-quantized models from the Hugging Face Hub, `fouroversix` includes a `WeightConversions` registry [src/fouroversix/weight_conversions/conversions.py:7-10](). This system allows for the deserialization of packed FP4 weights into a format compatible with the library's internal `QuantizedTensor`.

*   **Deserialization Pipeline**: Uses `ConversionOps` to transform raw tensors (blocks and scales) back into high-precision weights or structured quantized objects [src/fouroversix/weight_conversions/gpt_oss.py:9-10]().
*   **Registry**: Maps Hugging Face model configurations (e.g., `GptOssConfig`) to specific `WeightConverter` implementations [src/fouroversix/weight_conversions/gpt_oss.py:73-74]().

For details on the conversion logic and adding new model types, see [Weight Conversions](#7.2).

---

## Diffusers Integration

The library provides native support for Hugging Face **Diffusers**, allowing NVFP4 quantization to be applied to generative models like Flux or PixArt-Sigma with minimal code changes.

*   **FourOverSixConfig**: A `QuantizationConfigMixin` that allows users to specify `dtype`, `scale_rule`, and `matmul_backend` directly in the `from_pretrained` call [src/fouroversix/diffusers/config.py:32-35]().
*   **Auto-Quantizer**: Registration with `AUTO_QUANTIZER_MAPPING` enables the library to automatically handle model transformation when a `fouroversix` config is detected [src/fouroversix/diffusers/__init__.py:19-25]().

For details on using `fouroversix` with diffusion models, see [Diffusers Integration](#7.3).

---

## vLLM Integration

For high-throughput inference, `fouroversix` integrates with **vLLM**. This integration focuses on serving quantized models efficiently.

*   **Quantization Config**: Implements `FourOverSixQuantizationConfig` to define how vLLM should interpret and load FP4-quantized weights.
*   **Pseudo-Quantization**: Supports inference modes where weights are stored in FP4 but computed in higher precision if hardware-native FP4 is unavailable.

For details on serving models with vLLM, see [vLLM Integration](#7.4).

---

## Integration Workflow

The diagram below shows how different components interact to transform a standard model into a quantized inference or training engine.

Integration and Conversion Pipeline
```mermaid
graph LR
    HF_Model["Hugging Face Model"] --> |"WeightConversions"| QuantizedWeights["QuantizedTensor Weights"]
    QuantizedWeights --> |"QuantizedModule Registry"| replacement["Module Replacement"]
    
    subgraph "Replacement Logic"
        replacement --> F6Linear["FourOverSixLinear"]
        replacement --> F6MoE["FourOverSixGptOssMLP"]
    end

    F6Linear --> |"Inference"| quantized_matmul["quantized_matmul()"]
    F6Linear --> |"Training"| QuartetII["Quartet II Backward"]
```
**Sources:** [src/fouroversix/model/modules/linear.py:83-89](), [src/fouroversix/weight_conversions/conversions.py:7-10](), [src/fouroversix/diffusers/utils.py:17-22]().

### Summary Table: Extension Points

| Feature | Code Entry Point | Purpose |
| :--- | :--- | :--- |
| **Linear Quantization** | `FourOverSixLinear` | Primary module for standard MLP/Attention layers. |
| **MoE Quantization** | `FourOverSixGptOssMLP` | Specialized handling for expert routing and grouped GEMM. |
| **Weight Loading** | `WeightConversions` | Deserializing pre-quantized HF checkpoints. |
| **Diffusers** | `FourOverSixConfig` | Integration for generative image/video models. |
| **Training** | `FourOverSixLinearFunction` | Autograd support with Quartet II quantization. |

**Sources:** [src/fouroversix/model/modules/linear.py:40-41](), [src/fouroversix/model/modules/gpt_oss.py:21-22](), [src/fouroversix/weight_conversions/conversions.py:7-10](), [src/fouroversix/diffusers/config.py:32-35]().

---

# Page: Quantized Model Modules

# Quantized Model Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/model/modules/__init__.py](src/fouroversix/model/modules/__init__.py)
- [src/fouroversix/model/modules/gpt_oss.py](src/fouroversix/model/modules/gpt_oss.py)
- [src/fouroversix/model/modules/linear.py](src/fouroversix/model/modules/linear.py)
- [src/fouroversix/model/modules/qwen.py](src/fouroversix/model/modules/qwen.py)
- [src/fouroversix/weight_conversions/__init__.py](src/fouroversix/weight_conversions/__init__.py)
- [src/fouroversix/weight_conversions/conversions.py](src/fouroversix/weight_conversions/conversions.py)
- [src/fouroversix/weight_conversions/gpt_oss.py](src/fouroversix/weight_conversions/gpt_oss.py)

</details>



The `fouroversix` library provides a suite of specialized PyTorch modules designed to replace standard high-precision layers with versions that support FP4/MXFP4 quantization. These modules handle the complexities of weight management, hardware-accelerated matrix multiplication, and the **Quartet II** backward pass for training.

## The QuantizedModule Registry

The system uses a registration mechanism to map standard `torch.nn.Module` types to their quantized counterparts. This allows the `apply_ptq` and model conversion pipelines to automatically swap layers based on the model architecture.

### Registry Mechanism
The `QuantizedModule` class (defined in `src/fouroversix/model/quantize.py`) provides a `@register` decorator. This decorator maps a target module class (e.g., `nn.Linear`) to a replacement class (e.g., `FourOverSixLinear`).

| Replacement Class | Target Module | Description |
| :--- | :--- | :--- |
| `FourOverSixLinear` | `nn.Linear` | Standard linear layer with FP4 forward/backward support. |
| `FourOverSixGptOssMLP` | `GptOssMLP` | Specialized MLP for GPT-OSS architectures. |
| `FourOverSixGptOssExperts`| `GptOssExperts` | Expert layers for MoE (Mixture of Experts) models. |
| `FourOverSixQwenExperts` | `Qwen3_5MoeExperts`| Specialized experts for Qwen 3.5 MoE models. |

**Sources:** [src/fouroversix/model/modules/linear.py:234-235](), [src/fouroversix/model/modules/gpt_oss.py:20-21](), [src/fouroversix/model/modules/gpt_oss.py:88-89](), [src/fouroversix/model/modules/qwen.py:23-24]()

---

## FourOverSixLinear

`FourOverSixLinear` is the primary building block for quantized dense models. It wraps `FourOverSixLinearFunction`, a `torch.autograd.Function` that implements the logic for quantized forward passes and the Quartet II backward pass.

### Forward Pass Logic
The forward pass supports several modes based on the `ModuleQuantizationConfig`:
1.  **Standard Quantized Matmul**: Quantizes activations and weights to FP4 using `quantize` and executes via `quantized_matmul` [src/fouroversix/model/modules/linear.py:83-89]().
2.  **Pseudo-Quantization**: Simulates quantization error by quantizing and then immediately dequantizing tensors, followed by a standard high-precision `torch.matmul` [src/fouroversix/model/modules/linear.py:73-81]().
3.  **Disable Fprop**: Skips quantization for the forward pass if `disable_fprop_quantization` is set [src/fouroversix/model/modules/linear.py:61-63]().

### Quartet II Backward Pass
For training, `FourOverSixLinear` implements the **Quartet II** method. This method uses Random Hadamard Transforms (RHT) to rotate gradients and weights into a space where they are more amenable to 4-bit quantization.

**Entity Mapping: Backward Pass Data Flow**
```mermaid
graph TD
    subgraph "High Precision Space"
        G_OUT["grad_output (High Prec)"]
        W_HP["weight (High Prec)"]
        I_HP["input (High Prec)"]
    end

    subgraph "Quartet II Processing"
        RHT["get_rht_matrix()"]
        ROT_G["RHT Rotation (grad_output)"]
        ROT_W["RHT Rotation (weight)"]
        
        EDEN["eden_1x16s_fp4_kernel_wrapper"]
        
        Q_G["Quantized grad (FP4)"]
        Q_W["Quantized weight (FP4)"]
    end

    G_OUT --> ROT_G
    RHT --> ROT_G
    ROT_G --> EDEN
    EDEN --> Q_G
    
    W_HP --> ROT_W
    RHT --> ROT_W
    ROT_W --> EDEN
    EDEN --> Q_W

    Q_G --> LIN_BWD["F.linear (Matmul)"]
    Q_W --> LIN_BWD
    LIN_BWD --> GRAD_IN["grad_input"]

    style EDEN stroke-width:2px,stroke-dasharray: 5 5
```
**Sources:** [src/fouroversix/model/modules/linear.py:107-149](), [src/fouroversix/model/modules/linear.py:113-121]()

Key components of the backward pass:
*   **`get_rht_matrix()`**: Retrieves the Hadamard matrix used for rotation [src/fouroversix/model/modules/linear.py:113]().
*   **`eden_1x16s_fp4_kernel_wrapper`**: A specialized Triton kernel that performs rotation and FP4 quantization in a single fused step [src/fouroversix/model/modules/linear.py:121-128]().
*   **Scale Override**: Uses a specific constant `QUARTET_II_BACKWARD_SCALE_OVERRIDE` (approx 0.988) to optimize the dynamic range during backward passes [src/fouroversix/model/modules/linear.py:22]().

---

## MoE and Expert Quantization

The library provides specialized modules for Mixture of Experts (MoE) architectures, specifically for GPT-OSS and Qwen models. These modules handle the challenge of quantizing expert weights that are often stored in large, 3D tensors.

### FourOverSixGptOssExperts
This module replaces `GptOssExperts`. It manages the quantization of `gate_up_proj` and `down_proj` weights. 

*   **Weight Management**: If `keep_master_weights` is false, it registers buffers for `quantized_values`, `scale_factors`, `amax`, and `metadata` for every expert [src/fouroversix/model/modules/gpt_oss.py:113-197]().
*   **Forward Pass**: It routes tokens to experts and performs the projection. It uses the `alpha` (1.702) and `limit` (7.0) parameters typically associated with the GELU activation function used in these models [src/fouroversix/model/modules/gpt_oss.py:199-200]().

### FourOverSixQwenExperts
Designed for Qwen 3.5 MoE, this module utilizes `_grouped_linear` from the transformers library to handle multiple active experts efficiently.

*   **Pseudo-quantization**: Currently, `FourOverSixQwenExperts` primarily uses pseudo-quantization by storing weights in `down_proj_pseudoquant` and `gate_up_proj_pseudoquant` [src/fouroversix/model/modules/qwen.py:62-69]().
*   **Grouped Execution**: The `forward` method uses `torch.histc` to calculate expert offsets without breaking CUDA graph capture [src/fouroversix/model/modules/qwen.py:158-167]().

**Entity Mapping: Expert Quantization Logic**
```mermaid
graph LR
    subgraph "Registry System"
        QM["QuantizedModule"]
    end

    subgraph "GPT-OSS Experts"
        GOE["FourOverSixGptOssExperts"]
        GOP["quantized_gate_up_proj_values"]
        GOS["quantized_gate_up_proj_scale_factors"]
    end

    subgraph "Qwen Experts"
        QE["FourOverSixQwenExperts"]
        QPP["gate_up_proj_pseudoquant"]
    end

    QM -- "Registers" --> GOE
    QM -- "Registers" --> QE
    
    GOE -- "Stores" --> GOP
    GOE -- "Stores" --> GOS
    QE -- "Stores" --> QPP
```
**Sources:** [src/fouroversix/model/modules/gpt_oss.py:88-89](), [src/fouroversix/model/modules/qwen.py:23-24](), [src/fouroversix/model/modules/gpt_oss.py:128-140](), [src/fouroversix/model/modules/qwen.py:66-69]()

---

## Weight Conversion and Deserialization

For models stored in pre-quantized formats (like MXFP4 on Hugging Face), the `WeightConversions` registry handles the transformation back into a format usable by `fouroversix` modules.

### GptOssWeightConverter
The `GptOssWeightConverter` (defined in `src/fouroversix/weight_conversions/gpt_oss.py`) defines how to map Hugging Face checkpoint patterns (e.g., `.down_proj_blocks`) to the internal module parameters [src/fouroversix/weight_conversions/gpt_oss.py:74-101]().

*   **`FourOverSixGptOssDeserialize`**: Implements the `convert` logic. It takes quantized blocks and scales, reconstructs a `QuantizedTensor` with `ScaleRule.static_6`, and dequantizes it for use in the model [src/fouroversix/weight_conversions/gpt_oss.py:9-70]().

**Sources:** [src/fouroversix/weight_conversions/gpt_oss.py:44-66](), [src/fouroversix/weight_conversions/conversions.py:7-10]()

---

# Page: Weight Conversions

# Weight Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fouroversix/model/modules/__init__.py](src/fouroversix/model/modules/__init__.py)
- [src/fouroversix/weight_conversions/__init__.py](src/fouroversix/weight_conversions/__init__.py)
- [src/fouroversix/weight_conversions/conversions.py](src/fouroversix/weight_conversions/conversions.py)
- [src/fouroversix/weight_conversions/gpt_oss.py](src/fouroversix/weight_conversions/gpt_oss.py)

</details>



The `fouroversix` library provides a dedicated weight conversion system to handle the deserialization of pre-quantized weights, specifically those stored in `mxfp4` formats on platforms like Hugging Face. This system bridges the gap between specialized storage formats (where weights and scales are often stored as separate packed `uint8` tensors) and the high-precision tensors required for model initialization or evaluation.

## The WeightConversions Registry

The conversion system is built around the `WeightConversions` class, which acts as a central registry for mapping specific model configurations to their corresponding conversion logic.

### Implementation Details
The registry uses a dictionary to map model configuration type strings (derived from `transformers` config classes) to lists of `WeightConverter` objects [src/fouroversix/weight_conversions/conversions.py:7-10]().

*   **Registration**: Developers use the `@WeightConversions.register` decorator to add support for new model types [src/fouroversix/weight_conversions/conversions.py:13-30]().
*   **Retrieval**: The system provides a `get_weight_conversions` method to fetch the appropriate conversion rules based on a model's configuration type [src/fouroversix/weight_conversions/conversions.py:33-45]().

### Registry Structure Diagram
The following diagram illustrates how the registry associates configuration types with specific converter implementations.

**Weight Conversion Registry Mapping**
```mermaid
graph TD
    subgraph "Registry Space"
        REG["WeightConversions._registry"]
    end

    subgraph "Code Entities"
        GPT_CFG["GptOssConfig (String)"]
        GOWC["GptOssWeightConverter"]
        WC_LIST["list[WeightConverter]"]
        DESER["FourOverSixGptOssDeserialize"]
    end

    REG -- "Key" --> GPT_CFG
    REG -- "Value" --> WC_LIST
    GOWC -- "provides" --> WC_LIST
    WC_LIST -- "contains" --> DESER
```
Sources: [src/fouroversix/weight_conversions/conversions.py:7-10](), [src/fouroversix/weight_conversions/gpt_oss.py:73-74]()

---

## GptOssWeightConverter and Deserialization

The `GptOssWeightConverter` is a concrete implementation designed for the GPT-OSS model architecture. It defines how to transform packed quantized parameters into high-precision weights.

### Conversion Operations
The converter defines two primary conversion patterns for the MLP layers [src/fouroversix/weight_conversions/gpt_oss.py:81-101]():
1.  **Gate/Up Projection**: Maps `.gate_up_proj_blocks` and `.gate_up_proj_scales` to `.gate_up_proj`.
2.  **Down Projection**: Maps `.down_proj_blocks` and `.down_proj_scales` to `.down_proj`.

Both operations utilize the `FourOverSixGptOssDeserialize` class, which is configured with `DataType.mxfp4` and `ScaleRule.static_6` [src/fouroversix/weight_conversions/gpt_oss.py:86-87]().

### The Deserialization Pipeline
The `FourOverSixGptOssDeserialize.convert` method implements the core logic for reconstructing weights from packed tensors [src/fouroversix/weight_conversions/gpt_oss.py:20-70]():

1.  **Input Identification**: Detects whether the input dictionary contains "down" or "gate_up" projection blocks [src/fouroversix/weight_conversions/gpt_oss.py:31-38]().
2.  **Reshaping**: Expert weights are reshaped from a flattened structure into `(num_experts, hidden_size, packed_width)` [src/fouroversix/weight_conversions/gpt_oss.py:40-42]().
3.  **QuantizedTensor Construction**: For each expert, a `QuantizedTensor` is created. This involves:
    *   Casting weights to `uint8` [src/fouroversix/weight_conversions/gpt_oss.py:46]().
    *   Interpreting scales as the appropriate scale type for the `mxfp4` format [src/fouroversix/weight_conversions/gpt_oss.py:49-51]().
    *   Setting the `original_shape` to account for the 2-to-1 packing of FP4 values into bytes [src/fouroversix/weight_conversions/gpt_oss.py:58-61]().
4.  **Dequantization**: The `dequantize` function is called to produce the high-precision `torch.Tensor` [src/fouroversix/weight_conversions/gpt_oss.py:65]().

### Data Flow Diagram
This diagram shows the transformation from raw quantized bytes to dequantized weights.

**GPT-OSS Weight Deserialization Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        RAW["Packed Weights & Scales"]
        RECON["High Precision Weights"]
    end

    subgraph "Code Entity Space"
        INPUT["input_dict"]
        QT["QuantizedTensor"]
        DEQ_FN["fouroversix.dequantize"]
        CONV["FourOverSixGptOssDeserialize.convert"]
    end

    RAW --> INPUT
    INPUT --> CONV
    CONV --> QT
    QT --> DEQ_FN
    DEQ_FN --> RECON
```
Sources: [src/fouroversix/weight_conversions/gpt_oss.py:20-70](), [src/fouroversix/weight_conversions/gpt_oss.py:47-63]()

---

## Integration with Transformers

The weight conversion system is designed to work with the `transformers` library (version 5.0 or higher). If the library is missing, the system gracefully degrades with a warning [src/fouroversix/weight_conversions/__init__.py:3-11]().

| Component | Role | Source |
| :--- | :--- | :--- |
| `ConversionOps` | Base class for deserialization operations. | [src/fouroversix/weight_conversions/gpt_oss.py:9]() |
| `WeightConverter` | Defines source patterns and target patterns for Hugging Face checkpoints. | [src/fouroversix/weight_conversions/gpt_oss.py:81]() |
| `GptOssConfig` | The trigger configuration type for GPT-OSS models. | [src/fouroversix/weight_conversions/gpt_oss.py:73]() |

### Supported Configurations
Currently, the system is specialized for the `mxfp4` format using `ScaleRule.static_6`, which is a common configuration for high-performance FP4 inference [src/fouroversix/weight_conversions/gpt_oss.py:86-87]().

Sources: [src/fouroversix/weight_conversions/__init__.py:1-14](), [src/fouroversix/weight_conversions/gpt_oss.py:1-101](), [src/fouroversix/weight_conversions/conversions.py:1-46]()

---

# Page: Diffusers Integration

# Diffusers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/diffusers/bench_flux_klein.py](scripts/diffusers/bench_flux_klein.py)
- [scripts/diffusers/generate_flux_klein.py](scripts/diffusers/generate_flux_klein.py)
- [scripts/diffusers/test_diffusers.py](scripts/diffusers/test_diffusers.py)
- [src/fouroversix/diffusers/__init__.py](src/fouroversix/diffusers/__init__.py)
- [src/fouroversix/diffusers/config.py](src/fouroversix/diffusers/config.py)
- [src/fouroversix/diffusers/quantizer.py](src/fouroversix/diffusers/quantizer.py)
- [src/fouroversix/diffusers/utils.py](src/fouroversix/diffusers/utils.py)

</details>



The `fouroversix` library provides native integration with the Hugging Face **Diffusers** ecosystem. This integration allows users to load large diffusion models, such as FLUX.2-klein-4B, and automatically quantize their linear layers to NVFP4 or MXFP4 formats during the loading process. This significantly reduces VRAM consumption and improves generation speed on compatible hardware.

### Sources:
- [src/fouroversix/diffusers/__init__.py:1-47]()
- [scripts/diffusers/generate_flux_klein.py:1-61]()

---

## Configuration: FourOverSixConfig

The `FourOverSixConfig` class is the primary interface for configuring quantization within the Diffusers framework. It inherits from `QuantizationConfigMixin` and allows for fine-grained control over quantization behaviors, backends, and target modules.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `dtype` | `str` | `"nvfp4"` | The target quantization format (e.g., `"nvfp4"`, `"mxfp4"`). |
| `scale_rule` | `str` | `"mse"` | The algorithm used for block scale selection. |
| `weight_scale_2d` | `bool` | `False` | Enables 2D block scaling for weights, required for training. |
| `quantize_backend` | `str` | `None` | Backend for quantization (e.g., `"cuda"`, `"triton"`). |
| `matmul_backend` | `str` | `None` | Backend for matrix multiplication (e.g., `"cutlass"`). |
| `output_dtype` | `str` | `"bfloat16"` | The precision of the output activations. |
| `modules_to_not_convert` | `list[str]` | `None` | List of module names to exclude from quantization. |

### Configuration Mapping
The config class provides methods to convert its state into internal `fouroversix` configuration objects:
- `to_model_quantization_config()`: Returns a `ModelQuantizationConfig` [src/fouroversix/diffusers/config.py:87-104]().
- `to_module_quantization_config()`: Returns a `ModuleQuantizationConfig` [src/fouroversix/diffusers/config.py:106-122]().

### Sources:
- [src/fouroversix/diffusers/config.py:32-143]()
- [src/fouroversix/diffusers/__init__.py:19-40]()

---

## Implementation: FourOverSixQuantizer

The `FourOverSixQuantizer` manages the lifecycle of quantized models within the Diffusers pipeline. It handles environment validation, module replacement, and weight processing.

### Data Flow and Lifecycle
The quantizer operates in two distinct modes based on the `pre_quantized` flag:
1.  **Quantize on Load**: Loads high-precision weights (BF16), replaces modules, and then performs quantization.
2.  **Pre-quantized**: Directly populates `FourOverSixLinear` buffers from a checkpoint containing packed `uint8` data.

**Model Transformation Flow**
```mermaid
graph TD
    subgraph "Diffusers Loading Pipeline"
        A["ModelMixin.from_pretrained"] --> B["_process_model_before_weight_loading"]
        B --> C["Weight Loading (State Dict)"]
        C --> D["_process_model_after_weight_loading"]
    end

    subgraph "FourOverSixQuantizer Actions"
        B1["replace_with_fouroversix_linear"]
        D1["get_quantized_parameters"]
        D2["Set Module Buffers"]
        D3["Delete original .weight"]
    end

    B -- "Triggers" --> B1
    D -- "If not pre_quantized" --> D1
    D1 --> D2
    D2 --> D3
```

### Key Functions
- **`_process_model_before_weight_loading`**: Uses `replace_with_fouroversix_linear` to swap standard `nn.Linear` layers with `FourOverSixLinear` before any weights are assigned [src/fouroversix/diffusers/quantizer.py:94-110]().
- **`_process_model_after_weight_loading`**: If the model is not pre-quantized, it iterates through the modules, calculates the FP4 parameters, and populates the quantized buffers [src/fouroversix/diffusers/quantizer.py:111-140]().
- **`check_if_quantized_param`**: Identifies buffers ending in suffixes like `quantized_weight_values` or `quantized_weight_metadata` [src/fouroversix/diffusers/quantizer.py:141-151]().

### Sources:
- [src/fouroversix/diffusers/quantizer.py:30-213]()
- [src/fouroversix/diffusers/utils.py:17-49]()

---

## Usage Example: FLUX.2-klein-4B

To use `fouroversix` with a Diffusers model, register the quantizer and pass the configuration to the `from_pretrained` method.

**Natural Language to Code Entity Space**
```mermaid
graph LR
    subgraph "User Code Space"
        UC["FourOverSixConfig()"]
        UP["Flux2KleinPipeline"]
        UT["Flux2Transformer2DModel"]
    end

    subgraph "Integration Space"
        RC["register()"]
        RQ["FourOverSixQuantizer"]
        RL["replace_with_fouroversix_linear"]
    end

    subgraph "Core Entity Space"
        CL["FourOverSixLinear"]
        CQ["quantize_to_fp4"]
    end

    UC --> RC
    RC -- "Populates" --> RQ
    UT -- "quantization_config" --> RQ
    RQ -- "Calls" --> RL
    RL -- "Instantiates" --> CL
    CL -- "Internal" --> CQ
```

### Loading and Benchmarking
The following pattern demonstrates loading a quantized transformer for the FLUX pipeline:

1.  **Initialize Config**: Create a `FourOverSixConfig` [scripts/diffusers/generate_flux_klein.py:20-21]().
2.  **Load Transformer**: Pass the config to `Flux2Transformer2DModel.from_pretrained` [scripts/diffusers/generate_flux_klein.py:25-30]().
3.  **Assemble Pipeline**: Pass the quantized transformer to the `Flux2KleinPipeline` [scripts/diffusers/generate_flux_klein.py:35-39]().

### Sources:
- [scripts/diffusers/generate_flux_klein.py:20-41]()
- [scripts/diffusers/bench_flux_klein.py:96-108]()
- [src/fouroversix/diffusers/__init__.py:19-43]()

---

## Performance Characteristics

Benchmarking on the FLUX.2-klein-4B model reveals significant improvements in both memory footprint and execution latency compared to the BF16 baseline.

| Metric | BF16 Baseline | NVFP4 (fouroversix) |
| :--- | :--- | :--- |
| **Avg Generation Time** | ~100% | ~60-70% of BF16 |
| **Peak VRAM Allocated** | High | Significant Reduction |
| **Load Time** | Standard | Slightly higher (due to on-the-fly quantization) |

### Sources:
- [scripts/diffusers/bench_flux_klein.py:120-148]()
- [scripts/diffusers/test_diffusers.py:95-114]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/fouroversix/integrations/vllm_quantization.py](src/fouroversix/integrations/vllm_quantization.py)
- [src/fouroversix/kernels/triton/dequantize.py](src/fouroversix/kernels/triton/dequantize.py)

</details>



The `fouroversix` library integrates with the vLLM inference engine to enable serving models using Four Over Six (4/6) quantization. This integration is primarily designed for **pseudo-quantization**, allowing users to evaluate the accuracy impact of 4/6 quantization formats within a high-performance serving environment without requiring specialized hardware kernels for every operation.

## Plugin Registration

The integration is registered as a vLLM general plugin using the `vllm.general_plugins` entry point defined in `pyproject.toml` [pyproject.toml:135-136](). This allows vLLM to automatically discover and load the `FourOverSixQuantizationConfig` when the library is installed.

The registration is handled by the `register` function (referenced in the entry point) within the `vllm_quantization.py` module [src/fouroversix/integrations/vllm_quantization.py:15]().

## FourOverSixQuantizationConfig

The `FourOverSixQuantizationConfig` class inherits from vLLM's `QuantizationConfig` [src/fouroversix/integrations/vllm_quantization.py:193-197](). It serves as the bridge between vLLM's model loading pipeline and the `fouroversix` quantization logic.

### Key Characteristics:
- **Supported Act Dtypes**: Supports `torch.float16` and `torch.bfloat16` [src/fouroversix/integrations/vllm_quantization.py:199-200]().
- **Min Capability**: Returns `-1`, indicating it can run on any GPU that supports the base vLLM requirements, as it relies on pseudo-quantization [src/fouroversix/integrations/vllm_quantization.py:202-204]().
- **Method Dispatch**: The `get_quant_method` function determines which quantization method to apply based on the layer type [src/fouroversix/integrations/vllm_quantization.py:217-221]().

| Target Layer | Quantization Method |
| :--- | :--- |
| `LinearBase` | `FourOverSixLinearMethod` |
| `FusedMoE` | `FourOverSixMoEMethod` |

Sources: [src/fouroversix/integrations/vllm_quantization.py:193-241]()

## Pseudo-Quantization Implementation

The core mechanism for vLLM integration is "pseudo-quantization" via the `_quantize_dequantize_impl` function [src/fouroversix/integrations/vllm_quantization.py:26-31](). This process simulates the precision loss of 4/6 quantization while maintaining the tensors in high-precision (FP16/BF16) for computation.

### The Pseudo-Quantization Pipeline
1. **Padding**: Ensures the last dimension is divisible by 16 to support block scaling [src/fouroversix/integrations/vllm_quantization.py:32-37]().
2. **RHT (Optional)**: If Random Hadamard Transform is enabled, it applies the RHT matrix to the input [src/fouroversix/integrations/vllm_quantization.py:39-40]().
3. **Quantize/Dequantize**: Calls the main `quantize` function with `pseudo_quantize=True` [src/fouroversix/integrations/vllm_quantization.py:42-49]().
4. **Unpadding**: Removes any padding added in step 1 to return to the original shape [src/fouroversix/integrations/vllm_quantization.py:51-54]().

### Custom Operation
To integrate with PyTorch's graph capture and vLLM's execution, the logic is wrapped in a custom operation `fouroversix::quantize_dequantize` [src/fouroversix/integrations/vllm_quantization.py:57-64]().

### Data Flow Diagram: Pseudo-Quantization
"This diagram shows how a standard PyTorch tensor is transformed into a pseudo-quantized state within the vLLM execution flow."

```mermaid
graph TD
    subgraph "vLLM Layer Execution"
        INPUT["torch.Tensor (FP16/BF16)"] --> Q_OP["torch.ops.fouroversix.quantize_dequantize"]
        Q_OP --> IMPL["_quantize_dequantize_impl"]
    end

    subgraph "fouroversix Implementation"
        IMPL --> PAD["F.pad (divisible by 16)"]
        PAD --> RHT_CHECK{"rht == True?"}
        RHT_CHECK -- Yes --> RHT_MAT["get_rht_matrix"]
        RHT_CHECK -- No --> Q_CALL["quantize(pseudo_quantize=True)"]
        RHT_MAT --> Q_CALL
        Q_CALL --> UNPAD["Unpad to Original Shape"]
    end

    UNPAD --> OUTPUT["Pseudo-Quantized Tensor"]
```

Sources: [src/fouroversix/integrations/vllm_quantization.py:26-74]()

## Serving Quantized Models

The integration provides specialized methods for standard linear layers and Mixture of Experts (MoE) layers.

### Linear Layers
The `FourOverSixLinearMethod` replaces weights after loading with their pseudo-quantized versions [src/fouroversix/integrations/vllm_quantization.py:100-110](). During the forward pass (`apply`), it pseudo-quantizes the activations before calling the standard unquantized linear operation [src/fouroversix/integrations/vllm_quantization.py:112-124]().

### Mixture of Experts (MoE)
The `FourOverSixMoEMethod` handles the complexity of fused MoE weights. It pseudo-quantizes both `w13_weight` and `w2_weight` [src/fouroversix/integrations/vllm_quantization.py:151-174](). Similar to the linear method, activations are pseudo-quantized during the `apply` call before being passed to the `FusedMoE` kernel [src/fouroversix/integrations/vllm_quantization.py:176-190]().

### System Entity Mapping
"This diagram bridges the vLLM abstract classes to the specific fouroversix implementations."

```mermaid
classDiagram
    class QuantizationConfig {
        <<vLLM>>
    }
    class UnquantizedLinearMethod {
        <<vLLM>>
    }
    class UnquantizedFusedMoEMethod {
        <<vLLM>>
    }

    class FourOverSixQuantizationConfig {
        +get_quant_method()
    }
    class FourOverSixLinearMethod {
        +process_weights_after_loading()
        +apply(layer, x)
    }
    class FourOverSixMoEMethod {
        +process_weights_after_loading()
        +apply(layer, x)
    }

    QuantizationConfig <|-- FourOverSixQuantizationConfig
    UnquantizedLinearMethod <|-- FourOverSixLinearMethod
    UnquantizedFusedMoEMethod <|-- FourOverSixMoEMethod

    FourOverSixQuantizationConfig ..> FourOverSixLinearMethod : creates
    FourOverSixQuantizationConfig ..> FourOverSixMoEMethod : creates
    FourOverSixLinearMethod ..> _quantize_dequantize_impl : calls
    FourOverSixMoEMethod ..> _quantize_dequantize_impl : calls
```

Sources: [src/fouroversix/integrations/vllm_quantization.py:77-191]()

---

# Page: Development Guide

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the fouroversix repository organization, including the directory layout, Python package structure, C++/CUDA source organization, and how code entities map to system functionality. This guide is intended for developers who need to navigate the codebase, understand module relationships, or extend the system.

For information about setting up a development environment, see [Development Setup](#8.2). For details about the build process and compilation pipeline, see [Build System](#6.1).

## Repository Organization

The fouroversix repository follows a standard Python project layout with integrated C++/CUDA extensions. The codebase is organized into distinct layers: the main Python package (`src/fouroversix/`), evaluation scripts (`scripts/`), tests (`tests/`), and third-party dependencies (`third_party/`).

### Top-Level Directory Structure

```mermaid
graph TB
    Root["fouroversix/ (repository root)"]
    
    Root --> SrcDir["src/"]
    Root --> Scripts["scripts/"]
    Root --> Tests["tests/"]
    Root --> ThirdParty["third_party/"]
    Root --> Config["Configuration Files"]
    
    SrcDir --> Package["fouroversix/ (main package)"]
    
    Scripts --> PTQScripts["ptq/ (PTQ evaluation)"]
    Scripts --> GenKernels["generate_kernels.py"]
    
    ThirdParty --> Cutlass["cutlass/ (submodule)"]
    ThirdParty --> FPQuant["fp-quant/ (submodule)"]
    ThirdParty --> LLMAWQ["llm-awq/ (submodule)"]
    ThirdParty --> SpinQuant["spinquant/ (submodule)"]
    
    Config --> PyProject["pyproject.toml"]
    Config --> Gitmodules[".gitmodules"]
    Config --> Gitignore[".gitignore"]
    
    Package --> PythonModules["Python Modules"]
    Package --> Integrations["integrations/ (vLLM, diffusers)"]
    Package --> Matmul["matmul/ (CUTLASS ops)"]
    Package --> Quantize["quantize/ (CUDA/Triton/PyTorch)"]
```

**Sources:** [pyproject.toml:1-53](), [.gitmodules:1-21](), [.gitignore:1-17]()

### Directory Responsibilities

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `src/fouroversix/` | Main Python package with public API and backend implementations | Core modules, quantization implementations, integrations |
| `scripts/` | Command-line tools and utilities | PTQ evaluation scripts, kernel generation |
| `tests/` | Test suite | Unit tests, integration tests [pyproject.toml:52-52]() |
| `third_party/` | External dependencies as git submodules | `cutlass`, `fp-quant`, `llm-awq`, `spinquant`, `flame` [.gitmodules:1-21]() |
| Configuration root | Build and project configuration | `pyproject.toml`, `.gitignore`, `.gitmodules` |

**Sources:** [pyproject.toml:1-136](), [.gitmodules:1-21](), [.gitignore:1-17]()

## Python Package Structure

The main Python package is located at `src/fouroversix/` and follows a modular design that separates user-facing APIs from backend implementations and third-party integrations.

### Core Module Organization

```mermaid
graph LR
    subgraph "Public API"
        apply_ptq["apply_ptq"]
        quantize_to_fp4["quantize_to_fp4"]
        fp4_matmul["fp4_matmul"]
    end
    
    subgraph "Integrations"
        vLLM["integrations/vllm_quantization.py"]
        Diffusers["integrations/diffusers/"]
    end
    
    subgraph "Backends"
        Triton["kernels/triton/ (FP3/4/6)"]
        CUTLASS["matmul/cutlass/ops.py"]
        CUDA["quantize/cuda/ops.py"]
        Reference["quantize/pytorch/reference.py"]
    end
    
    subgraph "Model Components"
        Modules["models/modules.py (FourOverSixLinear)"]
        WeightConv["models/weight_conversions.py"]
    end

    apply_ptq --> Modules
    vLLM --> Modules
    Modules --> CUTLASS
    Modules --> CUDA
    Triton --> Reference
```

**Sources:** [pyproject.toml:99-126](), [pyproject.toml:135-136]()

### Module Responsibilities

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `integrations/vllm_quantization.py` | vLLM plugin for 4/6 quantization | `register` entry point [pyproject.toml:135-136]() |
| `matmul/cutlass/ops.py` | CUTLASS-based matrix multiplication | Matmul kernels for Blackwell [pyproject.toml:118-120]() |
| `quantize/cuda/ops.py` | CUDA-based quantization kernels | FP4 quantization operators [pyproject.toml:121-123]() |
| `quantize/pytorch/reference.py` | PyTorch reference implementation | Reference quantization logic [pyproject.toml:124-126]() |
| `kernels/triton/` | Triton-based conversion kernels | Specialized FP3, FP4, FP6 kernels [pyproject.toml:103-117]() |

**Sources:** [pyproject.toml:99-136]()

## Third-Party Submodules

The project relies on several external repositories integrated via git submodules to provide PTQ algorithms and hardware-optimized kernels.

| Submodule | Path | Purpose |
|-----------|------|---------|
| `cutlass` | `third_party/cutlass` | High-performance GEMM kernels from NVIDIA [.gitmodules:1-3]() |
| `fp-quant` | `third_party/fp-quant` | Floating point quantization utilities [.gitmodules:4-6]() |
| `llm-awq` | `third_party/llm-awq` | Activation-aware Weight Quantization implementation [.gitmodules:7-9]() |
| `spinquant` | `third_party/spinquant` | Rotation-based quantization method [.gitmodules:16-18]() |
| `flame` | `third_party/flame` | Training framework integration [.gitmodules:19-21]() |
| `qutlass` | `third_party/qutlass` | Quantized CUTLASS extensions [.gitmodules:10-12]() |
| `fast-hadamard-transform` | `third_party/fast-hadamard-transform` | Optimized Hadamard transforms for SpinQuant [.gitmodules:13-15]() |

**Sources:** [.gitmodules:1-21]()

## Code Entity to Functionality Mapping

This diagram illustrates how the codebase entities map to the system's functional capabilities.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_PTQ["Post-Training Quantization"]
        NL_vLLM["vLLM Serving"]
        NL_Kernels["GPU Kernels"]
    end
    
    subgraph "Code Entity Space"
        CE_PTQ["scripts/ptq/"]
        CE_vLLM["fouroversix.integrations.vllm_quantization"]
        CE_Triton["src/fouroversix/kernels/triton/"]
        CE_Cutlass["src/fouroversix/matmul/cutlass/ops.py"]
        CE_Cuda["src/fouroversix/quantize/cuda/ops.py"]
    end
    
    NL_PTQ -.-> CE_PTQ
    NL_vLLM -.-> CE_vLLM
    NL_Kernels -.-> CE_Triton
    NL_Kernels -.-> CE_Cutlass
    NL_Kernels -.-> CE_Cuda
```

**Sources:** [pyproject.toml:99-136](), [scripts/**/*.py:95-98]()

## Configuration and Tooling

The repository root contains configuration files that control the build process, development tools, and project metadata.

### Dependency Groups

The `pyproject.toml` defines several optional dependency sets:

- **diffusers**: For Flux and other diffusion model support (`accelerate`, `diffusers`) [pyproject.toml:27-30]().
- **docs**: For generating documentation (`mkdocs-material`, `mkdocstrings`) [pyproject.toml:31-35]().
- **evals**: For comprehensive PTQ evaluation (`lm-eval`, `inspect-ai`, `modal`, `SQLAlchemy`) [pyproject.toml:36-49]().

### Linting and Code Style

The project uses **Ruff** for linting with a comprehensive rule set (`ALL`) and specific overrides for different modules [pyproject.toml:54-90]():

- **Triton Kernels**: Relaxed type annotation (`ANN001`) and naming conventions (`N803`, `N806`) to accommodate Triton's DSL [pyproject.toml:103-108]().
- **FP Conversion**: Allows "magic numbers" in specialized bit-manipulation kernels for FP3/4/6 [pyproject.toml:109-117]().
- **Custom Ops**: Allows unsorted imports in `ops.py` files because `torch` must be initialized before loading the `fouroversix._C` extension [pyproject.toml:118-123]().

**Sources:** [pyproject.toml:1-136]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/resources.py](scripts/resources.py)
- [setup.py](setup.py)

</details>



This page provides instructions for setting up a development environment for the `fouroversix` project. It covers installing dependencies, building the project from source with various options, running tests, and using code quality tools.

## Development Workflow Overview

The typical development workflow involves installing dependencies, building the project (optionally with accelerated build tools), running tests, and applying linting/formatting checks before committing changes.

```mermaid
graph LR
    Clone["Clone Repository"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> Build["Build Project"]
    Build --> Test["Run Tests"]
    Test --> Lint["Run Linting"]
    Lint --> Commit["Commit Changes"]
    
    InstallDeps -->|"Optional"| FastBuild["Install Build Helpers<br/>ninja, psutil, packaging"]
    FastBuild --> Build
    
    InstallDeps -->|"Optional"| TestDeps["Install Test Dependencies<br/>pytest, ruff, modal, lm-eval"]
    TestDeps --> Test
    
    Build -->|"Optional"| SkipCUDA["Skip CUDA Build<br/>SKIP_CUDA_BUILD=1"]
    Build -->|"Optional"| DevMode["Kernel Dev Mode<br/>KERNEL_DEV_MODE=1"]
```

**Development Workflow**: The core workflow starts with cloning the repository and installing base dependencies. Developers can optionally install fast-build tools for parallel compilation and test dependencies for running the test suite. After building, tests can be run to verify functionality, followed by linting to ensure code quality standards are met.

**Sources**: [pyproject.toml:1-49](), [setup.py:21-25]()

## Dependency Installation

### Base Dependencies

The minimum required dependency for using `fouroversix` is PyTorch:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | `>=2.7.0` | Core PyTorch framework for tensor operations and C++ extensions |

Install base dependencies:
```bash
pip install "torch>=2.7.0"
```

### Build and Optional Dependencies

The project defines several sets of optional dependencies in `pyproject.toml` [pyproject.toml:26-49]():

| Group | Dependencies | Purpose |
|-------|--------------|---------|
| **Build** | `ninja`, `packaging`, `psutil`, `setuptools` | Required for compiling C++/CUDA extensions |
| **Evals** | `pytest`, `ruff`, `modal`, `lm-eval`, `SQLAlchemy` | Running the PTQ evaluation suite and linting |
| **Diffusers** | `accelerate`, `diffusers` | Support for Diffusion model quantization |
| **Docs** | `mkdocs`, `mkdocs-material` | Generating documentation |

The `NinjaBuildExtension` class in [setup.py:170-205]() uses `psutil` to automatically calculate optimal parallel job counts based on available CPU cores and memory. It allocates approximately 9GB of memory per compilation job.

**Sources**: [pyproject.toml:1-49](), [setup.py:170-205]()

## Building from Source

### Standard Build

To build and install the project in editable mode:
```bash
pip install -e .
```

This invokes the build process defined in `setup.py`. The system will attempt to find a pre-compiled wheel on GitHub Releases first to save time [setup.py:127-168](). If no wheel is found, it falls back to a local build.

### Build Process Architecture

```mermaid
graph TB
    SetupPy["setup.py"] --> CheckEnv{"SKIP_CUDA_BUILD=1?"}
    
    CheckEnv -->|"No"| GetArchs["get_cuda_archs()"]
    CheckEnv -->|"Yes"| PythonOnly["Install Python-Only"]
    
    GetArchs --> GetGencodes["get_cuda_gencodes()"]
    GetGencodes --> CreateExt["Create CUDAExtension<br/>fouroversix._C"]
    
    CreateExt --> NinjaBuild["NinjaBuildExtension"]
    
    NinjaBuild --> CheckPsutil{"psutil<br/>available?"}
    
    CheckPsutil -->|"Yes"| CalcJobs["Calculate MAX_JOBS<br/>Based on cores & memory"]
    CheckPsutil -->|"No"| DefaultJobs["Use Default Jobs"]
    
    CalcJobs --> Compile["Compile with nvcc"]
    Compile --> ExtModule["fouroversix._C.so"]
    PythonOnly --> Install["Install Package"]
    ExtModule --> Install
```

**Build System Flow**: The `setup.py` script checks the `SKIP_CUDA_BUILD` environment variable [setup.py:24](). If set to `"1"`, it skips CUDA compilation. Otherwise, it detects the CUDA version [setup.py:32-50]() and generates appropriate architecture flags [setup.py:52-91](). The `NinjaBuildExtension` optimizes parallel compilation by calculating `MAX_JOBS` based on system resources [setup.py:170-205]().

**Sources**: [setup.py:24-91](), [setup.py:170-205]()

### Fast Build and Development Options

| Flag | Effect | Source |
|------|--------|--------|
| `FORCE_BUILD=1` | Bypasses pre-compiled wheel checks and forces a local build. | [setup.py:22]() |
| `SKIP_CUDA_BUILD=1` | Installs only the Python package, skipping `_C` extension compilation. | [setup.py:24]() |
| `KERNEL_DEV_MODE=1` | Enables development mode for Modal/remote execution. | [scripts/resources.py:19]() |
| `MAX_JOBS` | Manually overrides the number of parallel Ninja jobs. | [setup.py:179]() |

### CUDA Architecture Support

The build system targets the following architectures by default: `100;103;110;120` [setup.py:29](). It includes specific logic for Blackwell (SM 100/103) and Thor (SM 110/101) depending on the CUDA toolkit version [setup.py:68-91]().

**Sources**: [setup.py:28-30](), [setup.py:68-91]()

## Testing

### Running Tests

The project uses `pytest` for testing. Test configuration is defined in `pyproject.toml` [pyproject.toml:51-52]():

```bash
# Run all tests
pytest

# Run tests with Modal (remote GPU execution)
python -m scripts.run_tests_modal
```

### Remote Execution with Modal

For developers without local Blackwell GPUs, the `scripts/resources.py` module facilitates running code on Modal [scripts/resources.py:192-235](). It handles:
- Building a Docker image with the correct CUDA version (12.8 - 13.1) [scripts/resources.py:107-112]().
- Installing submodules like `cutlass`, `flame`, and `spinquant` [scripts/resources.py:42-79]().
- Syncing local changes to the remote environment if `KERNEL_DEV_MODE` is enabled [scripts/resources.py:19]().

**Sources**: [pyproject.toml:51-52](), [scripts/resources.py:107-235]()

## Code Quality Tools

### Linting and Formatting with Ruff

The project uses `ruff` for both linting and formatting. Configuration is located in `pyproject.toml` [pyproject.toml:54-133]().

#### Ruff Configuration

```mermaid
graph TB
    RuffConfig["pyproject.toml<br/>[tool.ruff]"]
    
    RuffConfig --> General["General Settings<br/>line-length: 88<br/>indent: 4"]
    RuffConfig --> Exclude["Exclude Directories<br/>third_party, build, dist"]
    RuffConfig --> Lint["Lint Settings"]
    
    Lint --> Select["Select: ALL"]
    Lint --> Ignore["Ignored Rules"]
    Lint --> PerFile["Per-File Ignores"]
    
    Ignore --> DocRules["Docstring Rules<br/>D100-D212"]
    Ignore --> ToolRules["Tool Rules<br/>FIX002, TD003"]
    
    PerFile --> Triton["Triton Kernels<br/>Allow missing ANN,<br/>Uppercase vars"]
    PerFile --> Ops["ops.py<br/>Allow unsorted imports"]
    PerFile --> Tests["tests/<br/>Allow asserts"]
```

#### Key Per-File Overrides

Special rules apply to specific file patterns [pyproject.toml:91-131]():
- **`src/fouroversix/**/ops.py`**: Allows unsorted imports (`I001`) because `torch` must be imported before the `_C` extension.
- **`src/fouroversix/kernels/triton/*`**: Relaxes annotation requirements (`ANN001`) and allows uppercase variable names (`N803`, `N806`) common in kernel code.
- **`tests/`**: Allows the use of `assert` statements (`S101`).
- **`scripts/`**: Allows `print` statements (`T201`) for CLI feedback.

**Sources**: [pyproject.toml:54-133]()

## CI/CD and Publishing

The repository includes GitHub Actions for automated building and publishing:
- **`build.yml`**: Manual trigger for building wheels for specific Python/CUDA/PyTorch combinations [build.yml:1-48]().
- **`publish.yml`**: Triggered on tags (`v*`). It creates a GitHub release, builds a matrix of wheels (Linux x86/ARM, multiple Python and PyTorch versions), and publishes the source distribution to PyPI [publish.yml:1-102]().

**Sources**: [build.yml:1-48](), [publish.yml:1-102]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/speedtest/__init__.py](scripts/speedtest/__init__.py)
- [scripts/speedtest/matmul.py](scripts/speedtest/matmul.py)
- [scripts/speedtest/quantize.py](scripts/speedtest/quantize.py)
- [scripts/test_on_modal.py](scripts/test_on_modal.py)
- [tests/__init__.py](tests/__init__.py)

</details>



The `fouroversix` test suite is designed to ensure the correctness of quantization kernels and matrix multiplication backends across different hardware configurations and numerical formats. It focuses on backend consistency, verifying that optimized CUDA, Triton, and CUTLASS implementations match the high-precision PyTorch reference results.

## Test Suite Structure

The test infrastructure is organized into functional units that validate the core components of the library: quantization, matrix multiplication, and cross-backend parity.

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Quantization Tests** | Validates FP4 conversion, scale selection (MSE/Max), and RHT. | `tests/quantize/` |
| **Matmul Tests** | Validates GEMM kernels for NVFP4/IF4 formats across backends. | `tests/matmul/` |
| **Performance Tests** | Benchmarks execution speed on Modal infrastructure. | `scripts/speedtest/` |
| **Modal Integration** | Provides a bridge to run `pytest` on remote B200 GPUs. | `scripts/test_on_modal.py` |

Sources: [scripts/test_on_modal.py:1-31](), [scripts/speedtest/quantize.py:25-56]()

## Backend Consistency Testing

A primary goal of the test suite is ensuring that all backends produce equivalent results. This is achieved by comparing the output of optimized kernels (e.g., `QuantizeBackend.cuda` or `MatmulBackend.cutlass`) against the `pytorch` reference backend.

### Quantization Speed and Consistency
The speedtest scripts iterate through available backends to check for availability and support before execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quantization Request"]
        B["Reference Comparison"]
    end

    subgraph "Code Entity Space"
        A --> C["QuantizationConfig"]
        C --> D["AVAILABLE_BACKENDS"]
        D --> E["QuantizeBackend.cuda"]
        D --> F["QuantizeBackend.triton"]
        D --> G["QuantizeBackend.pytorch"]
        E --> H["run_speedtest"]
        F --> H
        G --> H
    end
```
Sources: [scripts/speedtest/quantize.py:51-68](), [scripts/speedtest/quantize.py:22-22]()

### Matrix Multiplication Consistency
For matmuls, the system validates that the `quantized_matmul` function returns consistent results across different hardware-accelerated backends.

```mermaid
graph LR
    subgraph "Natural Language Space"
        M1["Matrix A (BF16)"]
        M2["Matrix B (BF16)"]
        Res["Result Check"]
    end

    subgraph "Code Entity Space"
        M1 --> Q["quantize()"]
        M2 --> Q
        Q --> QM["quantized_matmul()"]
        QM --> B1["MatmulBackend.cutlass"]
        QM --> B2["MatmulBackend.triton"]
        QM --> B3["MatmulBackend.pytorch"]
        B1 & B2 & B3 --> Res
    end
```
Sources: [scripts/speedtest/matmul.py:39-49](), [scripts/speedtest/matmul.py:65-70]()

## Running Tests on Modal

Since many kernels require Blackwell (B200) hardware, the repository includes a Modal-based execution wrapper. This allows developers to run the full `pytest` suite or specific benchmarks on cloud GPUs.

### Executing PyTest on Modal
The `scripts/test_on_modal.py` script packages the local test directory and executes it within a remote container.

1.  **Image Construction**: Uses `get_image` with `include_tests=True` to bundle the `tests/` directory [scripts/test_on_modal.py:7-10]().
2.  **Function Definition**: The `run_tests` function is decorated with `@app.function` specifying `gpu="B200"` [scripts/test_on_modal.py:16-16]().
3.  **Path Resolution**: It maps the local test paths to the `FOUROVERSIX_INSTALL_PATH` inside the container [scripts/test_on_modal.py:21-28]().

### Speed Benchmarking
Speed tests can be triggered locally or on Modal using the `--modal` flag in the CLI scripts.

**Quantization Benchmark:**
```bash
python -m scripts.speedtest.quantize --modal --dtype nvfp4 --input-shape "2048,2048"
```
This script benchmarks `QuantizeBackend.cuda`, `transformer_engine`, `triton`, and `pytorch` [scripts/speedtest/quantize.py:51-56]().

**Matmul Benchmark:**
```bash
python -m scripts.speedtest.matmul --modal --m 2048 --n 2048 --k 2048
```
This script benchmarks `MatmulBackend.cutlass`, `triton`, and `pytorch` [scripts/speedtest/matmul.py:49-49]().

Sources: [scripts/test_on_modal.py:16-31](), [scripts/speedtest/quantize.py:100-116](), [scripts/speedtest/matmul.py:87-101]()

## Key Testing Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `run_tests` | `scripts/test_on_modal.py` | Entry point for running `pytest` on Modal B200 GPUs. |
| `run_speedtest` | `scripts/speedtest/quantize.py` | Measures latency of different quantization backends. |
| `run_speedtest` | `scripts/speedtest/matmul.py` | Measures latency of different matmul backends. |
| `cli` | `scripts/speedtest/quantize.py` | Command-line interface for quantization benchmarking. |

Sources: [scripts/test_on_modal.py:17-30](), [scripts/speedtest/quantize.py:25-35](), [scripts/speedtest/matmul.py:28-36]()

---

# Page: Training with FP4

# Training with FP4

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train/__init__.py](scripts/train/__init__.py)
- [scripts/train/__main__.py](scripts/train/__main__.py)
- [scripts/train/configs/transformer_340M_bf16.json](scripts/train/configs/transformer_340M_bf16.json)
- [scripts/train/prepare_dataset.py](scripts/train/prepare_dataset.py)

</details>



This page documents the infrastructure and methodologies for performing Quantization-Aware Training (QAT) using FP4 precision within the `fouroversix` library. The system leverages the **Quartet II** method for backward passes and integrates with the **Flame** training framework to enable large-scale model training on hardware like NVIDIA Blackwell GPUs.

## Training Infrastructure Overview

The training system is designed to be highly scalable, supporting both local execution and cloud-based training via **Modal**. It utilizes a specialized image configuration that bundles high-performance dependencies required for FP4 operations.

### Key Components
*   **Flame Integration**: The training script acts as a wrapper around the `flame` library, which handles the core training loops and distributed execution [scripts/train/__main__.py:170-171]().
*   **Modal Orchestration**: Supports seamless deployment to remote clusters with `B200:8` (Blackwell) GPU configurations [scripts/train/__main__.py:155-163]().
*   **Quantized Transformer**: Models are defined using the `quantized_transformer` model type, which allows for per-layer precision configurations [scripts/train/configs/transformer_340M_bf16.json:12-20]().

### System Data Flow
The following diagram illustrates the flow from CLI invocation to the execution of the training loop within the Flame framework.

**Training Invocation and Configuration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        CLI["CLI Command"]
        JSON_CFG["Model JSON Config"]
    end

    subgraph "Code Entity Space (Implementation)"
        TRAIN_CLI["scripts.train.__main__:cli"]
        MODAL_TRAINER["scripts.train.__main__:ModalTrainer"]
        TRAIN_FUNC["scripts.train.__main__:train"]
        FLAME_WRAPPER["third_party/flame/train.sh"]
        
        TRAIN_CLI -->|"--modal"| MODAL_TRAINER
        TRAIN_CLI -->|Local| TRAIN_FUNC
        MODAL_TRAINER --> TRAIN_FUNC
        TRAIN_FUNC -->|subprocess.run| FLAME_WRAPPER
    end

    JSON_CFG -.->|"--model-config"| TRAIN_CLI
```
**Sources:** [scripts/train/__main__.py:174-228](), [scripts/train/__main__.py:80-152]()

## Dataset Preparation

Training requires pre-loading datasets into a shared cache. The `prepare_dataset` script facilitates this by using the Hugging Face `datasets` library and storing the result in the `FOUROVERSIX_CACHE_PATH` [scripts/train/prepare_dataset.py:1-16]().

*   **Function**: `prepare_dataset(path, name)` [scripts/train/prepare_dataset.py:14-15]().
*   **Environment**: Runs within a Modal function with a persistent volume to ensure datasets are available across multiple training runs [scripts/train/prepare_dataset.py:9-12]().

**Sources:** [scripts/train/prepare_dataset.py:1-16]()

## Configuring FP4 Training

The training configuration is defined via JSON files that specify the model architecture and the precision settings for different layers.

### Model Configuration
A typical configuration (e.g., `transformer_340M_bf16.json`) specifies:
*   **Model Type**: Set to `quantized_transformer` to enable the use of quantized modules [scripts/train/configs/transformer_340M_bf16.json:12]().
*   **Layer Precision**: The `layer_precision_configs` array allows for granular control over which layers use FP4 vs. high-precision (BF16) [scripts/train/configs/transformer_340M_bf16.json:20-24]().
*   **Fusing Options**: Optimizations like `fuse_cross_entropy` and `fuse_norm` are enabled to improve throughput [scripts/train/configs/transformer_340M_bf16.json:5-6]().

### Training Execution
The `train` function in `scripts/train/__main__.py` translates high-level CLI arguments into the specific environment variables and flags required by the backend [scripts/train/__main__.py:28-152]().

| Parameter | Role | Code Reference |
| :--- | :--- | :--- |
| `CACHE_ACTIVATIONS` | Enables activation caching for Quartet II | [scripts/train/__main__.py:54]() |
| `CACHE_GRADIENTS` | Enables gradient caching | [scripts/train/__main__.py:55]() |
| `DUMP_FOLDER` | Destination for checkpoints and logs | [scripts/train/__main__.py:56]() |
| `--training.compile` | Enables `torch.compile` for the training loop | [scripts/train/__main__.py:141]() |

**Sources:** [scripts/train/__main__.py:51-152](), [scripts/train/configs/transformer_340M_bf16.json:1-25]()

## Quartet II and Flame Integration

The integration between `fouroversix` and `flame` ensures that the 4-over-6 quantization method is applied correctly during the forward and backward passes.

**Component Interaction Diagram**
```mermaid
graph LR
    subgraph "fouroversix"
        Q_TRANS["quantized_transformer"]
        Q_MODULES["FourOverSixLinear / Quartet II"]
    end

    subgraph "flame (External)"
        F_TRAIN["flame/train.sh"]
        F_OPT["AdamW Optimizer"]
    end

    F_TRAIN -->|Loads| Q_TRANS
    Q_TRANS -->|Uses| Q_MODULES
    F_OPT -->|Updates| Q_MODULES
    
    style Q_MODULES stroke-dasharray: 5 5
```

### Execution Details
1.  **Environment Setup**: The script sets `NGPU` based on `torch.cuda.device_count()` to inform Flame of the available hardware [scripts/train/__main__.py:62]().
2.  **Step Calculation**: If training steps are not provided, they are automatically calculated based on the dataset size (e.g., `sample-100BT`) and the effective batch size (context length * batch size * GPU count) [scripts/train/__main__.py:64-78]().
3.  **Subprocess Launch**: The training is launched via `bash train.sh`, passing all relevant hyperparameters like learning rate, warmup steps, and dataset splits [scripts/train/__main__.py:81-152]().

**Sources:** [scripts/train/__main__.py:61-152]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the `fouroversix` repository. It covers the GitHub Actions workflows, the multi-platform build matrix for publishing binary wheels, and the automated linting configuration. 

The pipeline is designed to handle the complex requirements of compiling CUDA kernels for multiple architectures (including NVIDIA Blackwell), managing various PyTorch and Python version combinations, and ensuring code quality through static analysis.

---

## Workflow Architecture

The repository utilizes three primary GitHub Actions workflows to manage the lifecycle of the code:

1.  **Linting (`pre-commit.yml`)**: Triggered on every push to `main` to ensure code style consistency.
2.  **Wheel Building (`build.yml`)**: A manually triggered (`workflow_dispatch`) workflow for building specific wheel configurations.
3.  **Release and Deployment (`publish.yml`)**: Triggered by version tags (e.g., `v1.1.0`) to build the full matrix of wheels and publish to PyPI and GitHub Releases.

### CI/CD Data Flow

```mermaid
graph TD
    Tag["Git Tag (v*)"] --> Publish["publish.yml"]
    Manual["Manual Trigger"] --> Build["build.yml"]
    Push["Push to main"] --> Lint["pre-commit.yml"]

    subgraph "Build Orchestration"
        Publish --> SetupRel["setup_release"]
        SetupRel --> BuildMatrix["build_wheels (Matrix)"]
        BuildMatrix --> BuildTemplate["_build.yml (Reusable)"]
        Build --> BuildTemplate
    end

    subgraph "Execution Environment"
        BuildTemplate --> CUDA["Install CUDA Toolkit"]
        BuildTemplate --> PyTorch["Install PyTorch (cuXX)"]
        BuildTemplate --> Compile["python setup.py bdist_wheel"]
    end

    Compile --> Release["GitHub Release Assets"]
    Publish --> PyPI["PyPI (Source Dist)"]
```

**Sources:** [.github/workflows/publish.yml:10-15](), [.github/workflows/build.yml:3-5](), [.github/workflows/pre-commit.yml:3-6]()

---

## Build Matrix and Compatibility

The project maintains an extensive build matrix to support various deployment environments. This is primarily managed in `publish.yml` and delegated to the reusable `_build.yml` template.

### Matrix Dimensions
The build pipeline iterates across the following dimensions:
*   **Operating Systems**: `ubuntu-22.04` (x86_64) and `ubuntu-22.04-arm` (AArch64) [[.github/workflows/publish.yml:43]]().
*   **Python Versions**: 3.10 through 3.14 [[.github/workflows/publish.yml:44]]().
*   **PyTorch Versions**: 2.8.0, 2.9.1, 2.10.0 [[.github/workflows/publish.yml:45]]().
*   **CUDA Versions**: 12.9.1, 13.0.2 [[.github/workflows/publish.yml:46]]().
*   **C++11 ABI**: Both `TRUE` and `FALSE` to support standard wheels and NVCR container environments [[.github/workflows/publish.yml:47-51]]().

### CUDA Architecture Support
The build system targets a specific set of NVIDIA architectures, including Blackwell:
*   **Architectures**: `100` (Blackwell), `103`, `110` (Thor), `120` [[setup.py:29]]().
*   **Logic**: The `get_cuda_gencodes` function in `setup.py` maps these architectures to specific `nvcc` flags based on the CUDA toolkit version (e.g., using `sm_100a` for CUDA >= 12.8) [[setup.py:52-91]]().

**Sources:** [.github/workflows/publish.yml:38-66](), [setup.py:28-30](), [setup.py:52-91]()

---

## Reusable Build Template (`_build.yml`)

The core logic for building a single wheel is encapsulated in `.github/workflows/_build.yml`. This template performs environment setup, dependency installation, and the actual compilation.

### Build Steps and Resource Management

| Step | Implementation | Purpose |
| :--- | :--- | :--- |
| **Environment** | `Jimver/cuda-toolkit@v0.2.29` | Installs specific CUDA versions and sub-packages (`nvcc`, `libcublas-dev`) [[.github/workflows/_build.yml:80-91]](). |
| **Disk Space** | `rm -rf /usr/share/dotnet` | Frees up space on GitHub runners for heavy C++ compilation [[.github/workflows/_build.yml:63-72]](). |
| **Memory** | `pierotofy/set_swap-space@v1.0` | Adds 10GB swap to prevent OOM during parallel kernel builds [[.github/workflows/_build.yml:74-79]](). |
| **Concurrency** | `MAX_JOBS` & `NVCC_THREADS` | Limits parallel jobs to 1 or 2 depending on the CUDA version to manage memory pressure [[.github/workflows/_build.yml:158-159]](). |

### Caching Strategy
The build uses `actions/cache` to store and restore the `build.tar` artifact [[.github/workflows/_build.yml:125-148]](). This accelerates subsequent attempts or related builds by preserving intermediate object files.

**Sources:** [.github/workflows/_build.yml:63-165]()

---

## Wheel Distribution and Installation

### GitHub Releases
Binary wheels generated by the matrix are uploaded directly to the corresponding GitHub Release [[.github/workflows/publish.yml:75]]().

### Smart Installation Logic (`setup.py`)
To improve user experience, `setup.py` includes a `CachedWheelsCommand` that attempts to download a pre-compiled wheel from GitHub before falling back to a local source build.

```mermaid
sequenceDiagram
    participant User as pip install
    participant Setup as setup.py
    participant GH as GitHub Releases

    User->>Setup: Run bdist_wheel
    Setup->>Setup: Generate Wheel URL (Platform/Torch/CUDA)
    Setup->>GH: Check if wheel exists
    alt Wheel Found
        GH-->>Setup: Download .whl
        Setup->>User: Provide Pre-built Wheel
    else Not Found
        Setup->>Setup: Compile CUDA Kernels (Ninja)
        Setup->>User: Build from Source
    end
```

**Sources:** [setup.py:107-125](), [setup.py:127-169]()

---

## Linting and Code Quality

Automated linting is performed using **Ruff** on every push to the `main` branch.

### Workflow Configuration
The `pre-commit.yml` workflow runs on `ubuntu-latest` using Python 3.13 and the `astral-sh/ruff-action@v3` [[.github/workflows/pre-commit.yml:9-17]]().

### Configuration Details
Ruff is configured via `pyproject.toml` with the following key settings:
*   **Line Length**: 88 characters [[pyproject.toml:29]]().
*   **Exclusions**: `build`, `dist`, `third_party`, etc [[pyproject.toml:31]]().
*   **Rules**: Enables `ALL` rules by default, with specific ignores for docstrings (`D100`, `D103`) and pragmatic development choices (e.g., allowing `TODO` comments via `FIX002`) [[pyproject.toml:37-55]]().
*   **Overrides**: Per-file ignores are used for specialized files. For example, `src/fouroversix/ops.py` ignores import order (`I001`) because PyTorch must be initialized before the C++ extension [[pyproject.toml:57-58]]().

**Sources:** [.github/workflows/pre-commit.yml:1-17](), [pyproject.toml:28-74]()

---

## Publishing to PyPI

The `publish_package` job in `publish.yml` handles the distribution of the core Python package to PyPI.
*   **Source Distribution**: It builds a source distribution (`sdist`) with the `SKIP_CUDA_BUILD=1` flag to ensure the PyPI package remains lightweight and architecture-independent [[.github/workflows/publish.yml:96-99]]().
*   **Deployment**: Uses `pypa/gh-action-pypi-publish@release/v1` with OpenID Connect (OIDC) permissions [[.github/workflows/publish.yml:81-101]]().

**Sources:** [.github/workflows/publish.yml:77-102]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [assets/four-over-six.png](assets/four-over-six.png)
- [scripts/__init__.py](scripts/__init__.py)
- [scripts/ptq/__init__.py](scripts/ptq/__init__.py)

</details>



## Purpose and Scope

This page provides information about the **fouroversix** project's licensing terms and guidelines for contributing to the codebase. It covers the MIT license under which the software is released, copyright information, and the procedures for submitting code contributions. For information about setting up a development environment, see **8.2 Development Setup**. For details about the CI/CD pipeline that runs on submitted changes, see **8.5 CI/CD Pipeline**.

---

## License

The **fouroversix** repository is released under the **MIT License**, a permissive open-source license that allows users to freely use, modify, distribute, and sell the software with minimal restrictions.

### License Terms

The complete license text is available in [LICENSE.md:1-22](). The key provisions are:

| **Permission** | **Description** |
|----------------|-----------------|
| **Use** | Software may be used for any purpose, commercial or non-commercial |
| **Modification** | Source code may be modified and adapted |
| **Distribution** | Software and modifications may be distributed to others |
| **Sublicensing** | Modified versions may be released under different terms |
| **Private Use** | Software may be used and modified privately without disclosure |

**Conditions:**
- The copyright notice and permission notice must be included in all copies or substantial portions of the Software [LICENSE.md:10-13]().

**Limitations:**
- The software is provided "AS IS" without warranty of any kind [LICENSE.md:15-17]().
- Authors are not liable for any claims or damages arising from use of the software [LICENSE.md:17-21]().

### Copyright Information

```
Copyright (c) 2025 Jack Cook
```

The copyright holder is specified in [LICENSE.md:3](). All contributors to the repository implicitly agree to license their contributions under the same MIT license terms.

**Sources:** [LICENSE.md:1-22]()

---

## Contributing to the Project

The **fouroversix** project welcomes external contributions, but requires coordination before substantial changes are made. This ensures that proposed modifications align with the project's goals and architecture.

### Contribution Workflow

```mermaid
flowchart TD
    Idea["Contributor Idea"]
    Contact["Contact Maintainers<br/>(GitHub Issues)"]
    Discussion["Discuss Proposal"]
    Approved{"Approved?"}
    Develop["Develop Changes<br/>(Local Environment)"]
    Lint["Run Linting<br/>'ruff check'"]
    LintPass{"Passes?"}
    Submit["Submit Pull Request"]
    Review["Code Review"]
    Merge["Merge to main"]
    Rejected["Revise or Close"]
    
    Idea --> Contact
    Contact --> Discussion
    Discussion --> Approved
    
    Approved -->|"Yes"| Develop
    Approved -->|"No"| Rejected
    
    Develop --> Lint
    Lint --> LintPass
    
    LintPass -->|"Yes"| Submit
    LintPass -->|"No"| Develop
    
    Submit --> Review
    Review --> Merge
```

**Figure 1: Contribution Process Flow**

---

### When to Contact Maintainers

Contributors should reach out to the project maintainers **before making any substantial changes**.

**Examples of substantial changes that require discussion:**
- New quantization backends or algorithms (e.g., adding to `MatmulBackend` in `src/fouroversix/backend.py`).
- Changes to the public API surface (`apply_ptq`, `quantize_to_fp4`, `fp4_matmul`).
- Modifications to kernel implementations in `src/fouroversix/csrc/`.
- Architectural changes to the backend selection system.
- New dependencies or build system modifications in `setup.py`.

**Examples of minor changes that may not require pre-discussion:**
- Bug fixes with clear reproduction cases.
- Documentation improvements in the `docs/` or `README.md`.
- Adding unit tests for existing functionality in `tests/`.
- Fixing typos or formatting issues.

**How to get in touch:**
- Submit an issue on the GitHub repository describing the proposed change.
- Include use case justification and implementation approach if applicable.

---

### Code Quality Requirements

All code contributions must comply with the project's linting standards. The project uses **Ruff**, a fast Python linter and code formatter, to enforce code quality and consistency.

### Linting with Ruff

Before submitting any code changes, contributors must run the linting check and ensure it passes:

```bash
ruff check
```

This command should be executed from the repository root directory to cover all Python files, including the core library in `src/fouroversix/` and utility scripts in `scripts/`.

#### Code Space to Tooling Mapping

```mermaid
flowchart LR
    subgraph CodeSpace ["Code Entity Space"]
        Core["src/fouroversix/*.py"]
        Scripts["scripts/**/*.py"]
        Tests["tests/*.py"]
    end

    subgraph Tooling ["Linting & Formatting"]
        Ruff["'ruff check'"]
        RuffRules["Ruff Ruleset"]
    end

    Core --> Ruff
    Scripts --> Ruff
    Tests --> Ruff
    RuffRules -.-> Ruff
    Ruff --> Result{"Success?"}
    Result -->|"Yes"| PR["Ready for PR"]
    Result -->|"No"| Fix["Fix Violations"]
```

**Figure 2: Mapping Code Entities to Linting Workflow**

---

### Ruff Configuration

The Ruff linter checks for various quality metrics. While the specific `.toml` configuration is implicit, the workflow generally enforces:

| **Check Category** | **Purpose** |
|-------------------|-------------|
| **Style Consistency** | Enforces consistent formatting and naming conventions. |
| **Import Organization** | Ensures imports are properly organized and unused imports are removed. |
| **Code Complexity** | Identifies overly complex functions that should be refactored. |
| **Security Patterns** | Detects potential security issues or unsafe patterns. |
| **Type Hints** | Validates type annotations where present. |

### Installation for Development

Ruff is typically included in development dependencies. To set up the environment for contributing:

```bash
pip install ruff
```

Alternatively, installing the package in editable mode with development extras (if defined in `setup.py`) ensures all tools are available.

---

## Contribution Guidelines Summary

```mermaid
graph TB
    subgraph "Phase 1: Proposal"
        SubstantialChange{"Substantial<br/>Change?"}
        ContactTeam["Contact maintainers<br/>via GitHub issue"]
        MinorFix["Proceed with fix"]
    end
    
    subgraph "Phase 2: Development"
        WriteCode["Write code changes"]
        LocalTest["Test locally<br/>(pytest)"]
        RunLint["'ruff check'"]
    end
    
    subgraph "Phase 3: Submission"
        CreatePR["Create Pull Request"]
        Include["Include Description<br/>& Test results"]
    end
    
    subgraph "Phase 4: Review"
        MaintainerReview["Maintainer review"]
        Merge["Merge to main"]
    end
    
    SubstantialChange -->|"Yes"| ContactTeam
    SubstantialChange -->|"No"| MinorFix
    ContactTeam --> WriteCode
    MinorFix --> WriteCode
    
    WriteCode --> LocalTest
    LocalTest --> RunLint
    RunLint --> CreatePR
    
    CreatePR --> Include
    Include --> MaintainerReview
    MaintainerReview --> Merge
```

**Figure 3: Complete Contribution Workflow**

This diagram maps the complete contribution process from initial idea through code review and merge. The workflow emphasizes early communication for substantial changes and mandatory linting compliance before submission.

---

## File References for Contributors

When contributing to the project, developers should be aware of these key files:

| **File** | **Purpose** | **Modification Frequency** |
|----------|-------------|---------------------------|
| [LICENSE.md]() | MIT license text | Rarely changed |
| `setup.py` | Build configuration and metadata | Modified for dependency changes |
| `src/fouroversix/` | Core Python implementation | Frequent changes |
| `src/fouroversix/csrc/` | CUDA/C++ kernels and CUTLASS integration | Moderate changes |
| `scripts/` | Utility scripts and PTQ evaluation | Moderate changes |
| `tests/` | Unit and integration tests | Moderate changes |

---

## Summary Table

| **Topic** | **Key Information** | **Location** |
|-----------|---------------------|--------------|
| **License Type** | MIT License (permissive) | [LICENSE.md]() |
| **Copyright Holder** | Jack Cook (2025) | [LICENSE.md:3]() |
| **Contributing Process** | Contact before substantial changes | This Wiki Page |
| **Code Quality Tool** | Ruff linter | This Wiki Page |
| **Linting Command** | `ruff check` | This Wiki Page |
| **License Compatibility** | All contributions under MIT | [LICENSE.md:1-22]() |

**Sources:** [LICENSE.md:1-22](), [scripts/ptq/__init__.py:1](), [scripts/__init__.py:1]()

---

# Page: IF4 MAC RTL

# IF4 MAC RTL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [if4_mac/README.md](if4_mac/README.md)
- [if4_mac/rtl/if4_mac/if4_mac.sv](if4_mac/rtl/if4_mac/if4_mac.sv)
- [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv](if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv)

</details>



This section documents the hardware Register Transfer Level (RTL) implementation for the **IF4** and **NVFP4** multiply-accumulate (MAC) units. These units are designed to handle 4-bit quantization formats with associated scale factors, providing high-throughput arithmetic for machine learning workloads.

The RTL implementation includes the core MAC logic, sub-modules for handling scale factors and element-wise products, and a verification environment consisting of SystemVerilog testbenches and Python-based golden reference generation [if4_mac/README.md:1-11]().

### Hardware Overview

The RTL is organized into two primary architectures, both utilizing a three-stage pipeline (Multiplication, Accumulation, and Final Reduction) to process blocks of data [if4_mac/rtl/if4_mac/if4_mac.sv:133-207]().

#### RTL Architecture Relationship
The following diagram illustrates how the top-level MAC modules interface with their internal components and external IP.

**MAC RTL Entity Map**
```mermaid
graph TD
    subgraph "Top Level Modules"
        IF4["if4_mac.sv"]
        NVFP4["nvfp4_mac.sv"]
    end

    subgraph "Internal Logic"
        SFM["scale_factors_multiplier"]
        WAM["w_a_multiplier"]
        WSM["wa_sf_multiplier"]
    end

    subgraph "External IP (Chipware)"
        FPA["CW_fp_add"]
        FPM["CW_fp_mult"]
    end

    IF4 --> SFM
    IF4 --> WAM
    IF4 --> WSM
    NVFP4 --> SFM
    NVFP4 --> WAM
    NVFP4 --> WSM

    WSM --> FPM
    IF4 --> FPA
    NVFP4 --> FPA
```
Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:61-125](), [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:58-119](), [if4_mac/README.md:13-27]()

---

### IF4 MAC Architecture

The `if4_mac` module implements a MAC unit for the IF4 format. It processes inputs in blocks (default `BLOCK_SIZE = 16`) [if4_mac/rtl/if4_mac/if4_mac.sv:1-2](). 

Key features include:
*   **Scale Factor Handling**: A shared scale-factor product is broadcast to every lane via the `scale_factors_multiplier` [if4_mac/rtl/if4_mac/if4_mac.sv:63-72]().
*   **Lane-wise Accumulation**: Each lane maintains its own FP32 running accumulation [if4_mac/rtl/if4_mac/if4_mac.sv:92-107]().
*   **Tree Reduction**: A final reduction stage reuses a tree of FP32 adders to produce a single 32-bit result [if4_mac/rtl/if4_mac/if4_mac.sv:109-125]().

For details, see [IF4 MAC Architecture](#9.1).

Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:1-125]()

---

### NVFP4 MAC Architecture

The `nvfp4_mac` module provides the implementation for the NVFP4 format. While it shares the same high-level pipeline structure as the IF4 MAC (Multiplication, Accumulation, and Reduction), it utilizes specialized sub-modules for the NVFP4 bit-level representation [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:72-84]().

Key differences from IF4:
*   **Input Mapping**: Uses `w_a_multiplier` specifically tuned for `w_nvfp4` and `a_nvfp4` inputs [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:74-77]().
*   **Format Specifics**: The internal combinational logic handles the specific exponent and mantissa layout of the NVFP4 format before converting to FP16/FP32 for accumulation.

For details, see [NVFP4 MAC Architecture](#9.2).

Sources: [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:1-119]()

---

### Testbenches and Verification

Verification is performed by comparing RTL simulation results against a golden reference. The environment requires external floating-point IP simulation models (`CW_fp_add.v` and `CW_fp_mult.v`) [if4_mac/README.md:13-27]().

**Verification Workflow**
```mermaid
graph LR
    GRG["gen_golden_ref.py"] -- "Generates" --> GV["Golden Vectors"]
    GV -- "Input to" --> TB["SystemVerilog TB"]
    RTL["MAC RTL"] -- "Instantiated in" --> TB
    TB -- "Compares" --> Result{"Pass/Fail"}
```
Sources: [if4_mac/README.md:5-11](), [if4_mac/README.md:28-39]()

The verification process involves:
1.  **Golden Reference Generation**: Using `scripts/gen_golden_ref.py` to create deterministic test vectors [if4_mac/README.md:10]().
2.  **Simulation**: Running the testbenches via `scripts/run_testbench.sh` using the Xcelium simulator [if4_mac/README.md:11]().
3.  **Flushing**: The testbench includes a final flush transaction because the final accumulated output is produced when the next segment begins [if4_mac/README.md:41-45]().

For details, see [Testbenches and Golden Reference](#9.3).

Sources: [if4_mac/README.md:1-45]()

---

# Page: IF4 MAC Architecture

# IF4 MAC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [if4_mac/rtl/if4_mac/if4_mac.sv](if4_mac/rtl/if4_mac/if4_mac.sv)
- [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv](if4_mac/rtl/if4_mac/scale_factors_multiplier.sv)
- [if4_mac/rtl/if4_mac/w_a_multiplier.sv](if4_mac/rtl/if4_mac/w_a_multiplier.sv)
- [if4_mac/rtl/if4_mac/wa_sf_multiplier.sv](if4_mac/rtl/if4_mac/wa_sf_multiplier.sv)

</details>



The IF4 MAC (Multiply-Accumulate) unit is a hardware RTL implementation designed to perform high-efficiency dot products on 4-bit IF4/NVFP4 data formats with associated 8-bit scale factors. It supports a block-based processing model where a single pair of scale factors (weight and activation) scales an entire block of 4-bit products.

## RTL Block Structure

The architecture is organized into a three-stage pipeline: multiplication, accumulation, and final reduction. The top-level module `if4_mac` coordinates the data flow between specialized sub-modules to compute the final 32-bit floating-point result.

### System Overview Diagram
The following diagram illustrates the relationship between the RTL modules and the data flow from 4-bit inputs to the final 32-bit accumulator.

**IF4 MAC Module Hierarchy and Data Flow**
```mermaid
graph TD
    subgraph "IF4 MAC Block"
        A_IN["a_in[BLOCK_SIZE] (logic[3:0])"] --> WAM["w_a_multiplier (x BLOCK_SIZE)"]
        W_IN["w_in[BLOCK_SIZE] (logic[3:0])"] --> WAM
        
        A_SF["a_sf (logic[7:0])"] --> SFM["scale_factors_multiplier"]
        W_SF["w_sf (logic[7:0])"] --> SFM
        
        SFM -- "sf_fp32 (logic[31:0])" --> WASFM["wa_sf_multiplier (x BLOCK_SIZE)"]
        WAM -- "wa_fp16[BLOCK_SIZE] (logic[15:0])" --> WASFM
        
        WASFM -- "mul_comb[BLOCK_SIZE]" --> ACC_STAGE["Accumulation Stage (FP32 Adders)"]
        ACC_STAGE -- "snapshot_vals" --> RED_STAGE["Reduction Tree (FP32 Adders)"]
        RED_STAGE --> ACC_OUT["acc (logic[31:0])"]
    end

    style IF4 MAC Block fill:none,stroke-dasharray: 5 5
```
Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:1-16](), [if4_mac/rtl/if4_mac/if4_mac.sv:66-90]()

## Sub-module Implementation

### 1. Scale Factors Multiplier (`scale_factors_multiplier`)
This module decodes two FP8 scale factors (E4M3 style) and computes their product in FP32. It also handles the range-alignment scaling required when one or both operands are in INT4 mode.

*   **Decoding**: Decodes `sf_w_fp8` and `sf_a_fp8` by identifying subnormal vs. normal values and clamping max finite values [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:52-72]().
*   **Alignment Scaling**: If `is_int4_w` or `is_int4_a` is high, it applies specific constants to the FP32 product:
    *   Both INT4: `THIRTY_SIX_FORTY_NINTHS_FP32` (36/49) [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:13-13]().
    *   One INT4: `SIX_SEVENTHS_FP32` (6/7) [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:12-12]().
*   **Output**: Produces `sf_fp32`, which is broadcast to all lanes in the MAC block [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:169-169]().

Sources: [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:1-8](), [if4_mac/rtl/if4_mac/scale_factors_multiplier.sv:143-147]()

### 2. Weight-Activation Multiplier (`w_a_multiplier`)
The `w_a_multiplier` performs the core 4-bit multiplication. It is instantiated once per lane (defined by `BLOCK_SIZE`).

*   **Input Handling**: Supports both NVFP4 and INT4 formats via the `is_int4` control signals [if4_mac/rtl/if4_mac/w_a_multiplier.sv:23-51]().
*   **Magnitude Multiplication**: Operands are converted to unsigned Q4.1 magnitudes and multiplied to form a Q8.2 product [if4_mac/rtl/if4_mac/w_a_multiplier.sv:84-87]().
*   **FP16 Conversion**: The resulting product is normalized and expressed as an FP16 value (`wa_fp16`) to maintain precision before scaling [if4_mac/rtl/if4_mac/w_a_multiplier.sv:107-135]().

Sources: [if4_mac/rtl/if4_mac/w_a_multiplier.sv:1-9](), [if4_mac/rtl/if4_mac/w_a_multiplier.sv:75-78]()

### 3. WA-SF Multiplier (`wa_sf_multiplier`)
This module bridges the 4-bit product and the 8-bit scale factors.

*   **FP16 to FP32**: Converts the `wa_fp16` product from the previous stage into FP32 by re-biasing the exponent and extending the mantissa [if4_mac/rtl/if4_mac/wa_sf_multiplier.sv:27-29]().
*   **Final Scaling**: Uses a `CW_fp_mult` instance to multiply the `wa_fp32` value by the shared `sf_fp32` scale factor [if4_mac/rtl/if4_mac/wa_sf_multiplier.sv:44-56]().

Sources: [if4_mac/rtl/if4_mac/wa_sf_multiplier.sv:1-6](), [if4_mac/rtl/if4_mac/wa_sf_multiplier.sv:20-30]()

## Data Pipeline and Control

The `if4_mac` module manages the temporal flow of data across multiple cycles.

| Stage | Logic | Description |
| :--- | :--- | :--- |
| **Stage 1** | Combinational Multipliers | Lanes compute `mul_comb` by combining `w_a_multiplier` and `wa_sf_multiplier` outputs [if4_mac/rtl/if4_mac/if4_mac.sv:85-90](). |
| **Stage 2** | Accumulation | Each lane maintains a running sum in `acc_lane` using `CW_fp_add` [if4_mac/rtl/if4_mac/if4_mac.sv:93-107](). |
| **Stage 3+** | Reduction | When a batch is complete (`first` signal), `acc_lane` values are snapshotted and reduced via a tree of FP32 adders [if4_mac/rtl/if4_mac/if4_mac.sv:205-230](). |

### Control Signals
*   `en`: Enables the multiplication and accumulation pipeline [if4_mac/rtl/if4_mac/if4_mac.sv:145-145]().
*   `first`: Indicates the start of a new accumulation block. When high, it triggers a snapshot of the current accumulators and resets the lanes for a new batch [if4_mac/rtl/if4_mac/if4_mac.sv:178-192]().
*   `done`: Pulsed when the reduction tree has completed processing a snapshotted block [if4_mac/rtl/if4_mac/if4_mac.sv:238-238]().

**Entity Association Diagram**
```mermaid
classDiagram
    class if4_mac {
        +BLOCK_SIZE: int
        +a_in: logic[3:0]
        +w_in: logic[3:0]
        +acc: logic[31:0]
        +done: logic
    }
    class scale_factors_multiplier {
        +sf_w_fp8: logic[7:0]
        +sf_a_fp8: logic[7:0]
        +sf_fp32: logic[31:0]
    }
    class w_a_multiplier {
        +w_if4: logic[3:0]
        +a_if4: logic[3:0]
        +wa_fp16: logic[15:0]
    }
    class wa_sf_multiplier {
        +wa_fp16: logic[15:0]
        +sf_fp32: logic[31:0]
        +mul_fp32: logic[31:0]
    }

    if4_mac *-- scale_factors_multiplier : scale_factors_multiplier_inst
    if4_mac *-- w_a_multiplier : g_mul[i].w_a_multiplier_inst
    if4_mac *-- wa_sf_multiplier : g_mul[i].wa_sf_multiplier_inst
    if4_mac *-- CW_fp_add : g_acc_lane[i].acc_lane_add_inst
```
Sources: [if4_mac/rtl/if4_mac/if4_mac.sv:1-16](), [if4_mac/rtl/if4_mac/if4_mac.sv:66-107]()

---

# Page: NVFP4 MAC Architecture

# NVFP4 MAC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv](if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv)
- [if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv](if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv)
- [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv](if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv)
- [if4_mac/rtl/nvfp4_mac/wa_sf_multiplier.sv](if4_mac/rtl/nvfp4_mac/wa_sf_multiplier.sv)

</details>



This page describes the hardware Register Transfer Level (RTL) implementation of the **NVFP4 Multiply-Accumulate (MAC)** unit. The NVFP4 MAC is designed to process tensors quantized using the NVIDIA FP4 format, specifically optimized for the 4-over-6 quantization method. It provides a high-throughput, pipelined architecture for performing dot products on 4-bit floating-point data with 8-bit scale factors.

## Overview

The `nvfp4_mac` module implements a dot-product operation over a fixed `BLOCK_SIZE` (default 16). It consumes two vectors of 4-bit inputs (activations and weights) and their corresponding 8-bit scale factors. The architecture is structured to minimize precision loss by performing intermediate multiplications in higher precision (FP16/FP32) before final accumulation in FP32.

### Key Differences from IF4 MAC
While both IF4 and NVFP4 utilize 4-bit representations, the NVFP4 implementation differs in the following ways:
*   **Decoding Logic**: NVFP4 uses a specific value mapping for its 3-bit magnitude (e.g., mapping `3'd7` to `6.0`), whereas IF4 typically follows a standard E2M1 or similar power-of-two convention [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:19-38]().
*   **Precision Path**: The NVFP4 MAC explicitly decodes 4-bit values into an internal Q3.1 format before converting to FP16 for the first stage of multiplication [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:57-60]().

## Module Structure and Data Flow

The architecture is divided into three primary pipeline stages: Multiplication, Accumulation, and Final Reduction.

### Block Diagram: NVFP4 MAC Pipeline

```mermaid
graph TD
    subgraph "Input Stage"
        A_IN["a_in [BLOCK_SIZE] (4-bit)"]
        W_IN["w_in [BLOCK_SIZE] (4-bit)"]
        A_SF["a_sf (8-bit FP8)"]
        W_SF["w_sf (8-bit FP8)"]
    end

    subgraph "Stage 1: Multiplication"
        SFM["scale_factors_multiplier"]
        WAM["w_a_multiplier (x BLOCK_SIZE)"]
        WASFM["wa_sf_multiplier (x BLOCK_SIZE)"]
        
        A_SF & W_SF --> SFM
        A_IN & W_IN --> WAM
        WAM -- "wa_fp16" --> WASFM
        SFM -- "sf_fp32 (broadcast)" --> WASFM
    end

    subgraph "Stage 2: Accumulation"
        LANE_ACC["acc_lane [BLOCK_SIZE] (FP32)"]
        LANE_ADD["CW_fp_add (x BLOCK_SIZE)"]
        
        WASFM -- "mul_fp32" --> LANE_ADD
        LANE_ADD --> LANE_ACC
        LANE_ACC --> LANE_ADD
    end

    subgraph "Stage 3: Reduction"
        SNAPSHOT["snapshot_vals [BLOCK_SIZE]"]
        RED_TREE["Reduction Tree (CW_fp_add)"]
        
        LANE_ACC -- "on first signal" --> SNAPSHOT
        SNAPSHOT --> RED_TREE
    end

    RED_TREE --> ACC_OUT["acc (32-bit FP32)"]
```
**Sources:** [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:61-118](), [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:127-152]()

## Sub-Module Implementation

### 1. Scale Factor Multiplier (`scale_factors_multiplier`)
This module takes the weight scale factor (`sf_w_fp8`) and activation scale factor (`sf_a_fp8`) and produces a combined FP32 scale factor.
*   **Decoding**: It treats the FP8 inputs as UE4M3 (Unsigned Exponent 4-bit, Mantissa 3-bit) [if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv:27-30]().
*   **Math**: It calculates the product of the mantissas (Q1.3 * Q1.3 -> Q2.6) and adds the exponents, adjusting for the FP8 bias [if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv:71-77]().
*   **Output**: The result is normalized into a standard IEEE 754 FP32 format [if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv:116-121]().

**Sources:** [if4_mac/rtl/nvfp4_mac/scale_factors_multiplier.sv:1-126]()

### 2. Weight-Activation Multiplier (`w_a_multiplier`)
Performs the core 4-bit multiplication for each lane in the block.
*   **NVFP4 Decoding**: Maps the 3-bit magnitude to a Q3.1 value. For example, `3'd5` maps to `3.0` (`4'b0110` in Q3.1) [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:26-36]().
*   **Magnitude Multiplication**: Multiplies two Q3.1 values to produce a Q6.2 product [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:68]().
*   **FP16 Conversion**: Converts the Q6.2 product into FP16 to maintain precision for the next stage [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:102-114]().

**Sources:** [if4_mac/rtl/nvfp4_mac/w_a_multiplier.sv:1-118]()

### 3. WA-SF Multiplier (`wa_sf_multiplier`)
Combines the weight-activation product with the global scale factor.
*   **Promotion**: Promotes the `wa_fp16` result to FP32 by re-biasing the exponent and padding the mantissa [if4_mac/rtl/nvfp4_mac/wa_sf_multiplier.sv:27-29]().
*   **FP32 Multiply**: Uses a DesignWare `CW_fp_mult` IP to multiply the promoted WA product by the broadcasted `sf_fp32` [if4_mac/rtl/nvfp4_mac/wa_sf_multiplier.sv:44-56]().

**Sources:** [if4_mac/rtl/nvfp4_mac/wa_sf_multiplier.sv:1-59]()

## Pipeline Control Logic

The MAC uses a state machine and control signals to manage the flow of data through the accumulation lanes and the final reduction tree.

| Signal | Description |
| :--- | :--- |
| `en` | Enables the multiplication and lane accumulation stages [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:139](). |
| `first` | Indicates the start of a new accumulation batch. It triggers a snapshot of the current lane accumulators into the reduction registers [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:172-176](). |
| `done` | Asserted when the reduction tree has finished processing a batch and the final `acc` is valid [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:238](). |

### Code Entity Mapping: Control Flow

```mermaid
graph LR
    subgraph "nvfp4_mac.sv"
        ST1["Stage 1 FF (mul_stage1)"]
        ST2["Stage 2 FF (acc_lane)"]
        SNAP["Snapshot FF (snapshot_vals)"]
        RED_STATE["Reduction FSM (reduce_state)"]
    end

    EN["input en"] --> ST1
    FIRST["input first"] --> ST2
    ST1 -- "stage1_valid" --> ST2
    ST2 -- "snapshot_valid" --> SNAP
    SNAP --> RED_STATE
    RED_STATE -- "REDUCE_IDLE" --> DONE["output done"]
```
**Sources:** [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:131-152](), [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:159-196](), [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:202-230]()

## Implementation Details

### Lane Accumulation
To maximize throughput, each of the `BLOCK_SIZE` lanes maintains its own FP32 accumulator using `CW_fp_add` [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:87-101](). This allows the module to accept new inputs every clock cycle while a batch is active.

### Reduction Tree
Once a batch is complete (signaled by `first`), the `acc_lane` values are moved to `snapshot_vals`. A shared tree of `NUM_FP_ADD` (BLOCK_SIZE / 2) FP32 adders then iteratively reduces these values over multiple clock cycles [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:104-118](). The `reduce_count` logic manages the tree depth, handling odd counts by carrying over the last element [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:121-124]().

**Sources:** [if4_mac/rtl/nvfp4_mac/nvfp4_mac.sv:210-230]()

---

# Page: Testbenches and Golden Reference

# Testbenches and Golden Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [if4_mac/scripts/__init__.py](if4_mac/scripts/__init__.py)
- [if4_mac/scripts/gen_golden_ref.py](if4_mac/scripts/gen_golden_ref.py)
- [if4_mac/scripts/run_testbench.sh](if4_mac/scripts/run_testbench.sh)
- [if4_mac/tb/if4_mac_golden_ref.svh](if4_mac/tb/if4_mac_golden_ref.svh)
- [if4_mac/tb/nvfp4_mac_golden_ref.svh](if4_mac/tb/nvfp4_mac_golden_ref.svh)
- [if4_mac/tb/tb_if4_mac.sv](if4_mac/tb/tb_if4_mac.sv)
- [if4_mac/tb/tb_nvfp4_mac.sv](if4_mac/tb/tb_nvfp4_mac.sv)

</details>



This page describes the verification infrastructure for the IF4 and NVFP4 Multiply-Accumulate (MAC) RTL implementations. The verification environment relies on a Python-based golden reference generator to produce bit-accurate stimulus and expected results, which are then consumed by SystemVerilog testbenches using the Xcelium (xrun) simulator.

## Verification Flow Overview

The verification process follows a traditional "Golden Model" approach. A Python script simulates the hardware's expected numerical behavior—including specific rounding behaviors and precision constraints—and emits SystemVerilog include files containing test vectors.

### Testbench Data Flow
The following diagram illustrates how the Python reference model and the SystemVerilog testbench interact:

**Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quantization Rules"]
        B["MAC Arithmetic"]
    end

    subgraph "Python Entity Space (Reference)"
        C["gen_golden_ref.py"]
        D["decode_if4()"]
        E["decode_nvfp4()"]
        F["pairwise_tree_sum()"]
    end

    subgraph "RTL Entity Space (DUT)"
        G["tb_if4_mac.sv"]
        H["if4_mac.sv"]
        I["nvfp4_mac.sv"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    C -- "Emits .svh files" --> G
    G -- "Drives Stimulus" --> H
    G -- "Drives Stimulus" --> I
    H -- "Actual Acc" --> G
    I -- "Actual Acc" --> G
    G -- "Compare vs Golden" --> J["Result: PASS/FAIL"]
```
Sources: [if4_mac/scripts/gen_golden_ref.py:212-229](), [if4_mac/tb/tb_if4_mac.sv:71-72]()

## Golden Reference Generation

The script `if4_mac/scripts/gen_golden_ref.py` is responsible for generating the stimulus vectors. It models the specific arithmetic pipeline of the MAC units, including FP16 intermediate products and FP32 accumulations [if4_mac/scripts/gen_golden_ref.py:180-185]().

### Numerical Implementation Details
- **Data Decoding**: The script implements `decode_nvfp4` to map 4-bit indices to their floating-point values (e.g., `0x7` to `6.0`) [if4_mac/scripts/gen_golden_ref.py:34-50](). For IF4, it handles the mode-switching logic between INT4 and NVFP4 based on the scale factor MSB [if4_mac/scripts/gen_golden_ref.py:64-65]().
- **Precision Modeling**: The script uses `struct.pack` and `struct.unpack` with `'f'` (float32) and `'e'` (float16) to ensure the Python model matches IEEE 754 hardware behavior [if4_mac/scripts/gen_golden_ref.py:21-26]().
- **Reduction Modeling**: Hardware summation is modeled using `pairwise_tree_sum`, which mimics the adder tree structure by summing pairs of FP32 values in stages [if4_mac/scripts/gen_golden_ref.py:82-93]().
- **Scale Factors**: For IF4, the script applies the `6/7` or `36/49` correction factors when INT4 modes are detected [if4_mac/scripts/gen_golden_ref.py:175-179]().

### Generated Files
The script generates two primary header files:
- `if4_mac/tb/if4_mac_golden_ref.svh` [if4_mac/tb/if4_mac_golden_ref.svh:1-290]()
- `if4_mac/tb/nvfp4_mac_golden_ref.svh` [if4_mac/tb/nvfp4_mac_golden_ref.svh:1-290]()

These files contain procedural SystemVerilog code that populates arrays such as `a_vec`, `w_vec`, `a_sf_vec`, and `expected_acc` [if4_mac/scripts/gen_golden_ref.py:217-227]().

Sources: [if4_mac/scripts/gen_golden_ref.py:1-230]()

## SystemVerilog Testbenches

The testbenches (`tb_if4_mac.sv` and `tb_nvfp4_mac.sv`) instantiate the Design Under Test (DUT) and drive it with the pre-computed stimulus.

### Testbench Architecture
The testbench operates in three phases:
1. **Initialization**: Resets the DUT and includes the golden reference header [if4_mac/tb/tb_if4_mac.sv:47-72]().
2. **Stimulus Drive**: On each negative edge of the clock, it drives one "beat" of input data (16 lanes of A/W and their scale factors) into the DUT [if4_mac/tb/tb_if4_mac.sv:78-88]().
3. **Result Verification**: Monitors the `done` signal from the DUT. When `done` asserts, it compares the hardware `acc` output against the corresponding entry in `expected_acc` [if4_mac/tb/tb_if4_mac.sv:105-122]().

**MAC Testbench Components**
```mermaid
graph LR
    subgraph "Testbench (tb_if4_mac.sv)"
        INIT["initial block"]
        CHECK["always @(posedge clk)"]
        VEC_A["a_vec[NUM_INPUTS]"]
        VEC_W["w_vec[NUM_INPUTS]"]
        GOLDEN["expected_acc[NUM_EXPECTED]"]
    end

    subgraph "DUT (if4_mac.sv)"
        MUL["Multiplier Stages"]
        TREE["Adder Tree"]
        REG["Accumulator Reg"]
    end

    INIT -- "Drive a_in, w_in" --> MUL
    MUL --> TREE
    TREE --> REG
    REG -- "acc" --> CHECK
    GOLDEN -- "reference" --> CHECK
    CHECK -- "Fatal if mismatch" --> FAIL["Simulation Error"]
```
Sources: [if4_mac/tb/tb_if4_mac.sv:30-43](), [if4_mac/tb/tb_if4_mac.sv:111-119]()

## Execution Guide

### Prerequisites
Simulation requires the Cadence Xcelium (`xrun`) tool and the Synopsys DesignWare (DW) floating-point simulation models (`CW_fp_add.v`, `CW_fp_mult.v`). The environment variable `CW_SIM_DIR` must point to these files [if4_mac/scripts/run_testbench.sh:14]().

### Running Simulations
The `run_testbench.sh` script automates the simulation process for both architectures.

```bash
# To run the IF4 MAC testbench
./if4_mac/scripts/run_testbench.sh if4

# To run the NVFP4 MAC testbench
./if4_mac/scripts/run_testbench.sh nvfp4
```

The script performs the following actions:
1. Selects the appropriate top-level module (`tb_if4_mac` or `tb_nvfp4_mac`) [if4_mac/scripts/run_testbench.sh:16-31]().
2. Compiles the DesignWare components [if4_mac/scripts/run_testbench.sh:39-40]().
3. Compiles the RTL sub-modules: `w_a_multiplier.sv`, `scale_factors_multiplier.sv`, and `wa_sf_multiplier.sv` [if4_mac/scripts/run_testbench.sh:41-43]().
4. Executes the simulation and reports `PASS` if all expected results match the golden reference [if4_mac/tb/tb_if4_mac.sv:101]().

### Interpreting Results
- **Success**: The simulation prints `PASS: result[N] = <hex_value>` for each accumulation and finishes with `PASS: tb_<name>_mac` [if4_mac/tb/tb_if4_mac.sv:120]().
- **Mismatch**: The simulation triggers a `$fatal` error, displaying the index of the failed result, the received value, and the expected value [if4_mac/tb/tb_if4_mac.sv:112-118]().
- **Timing/Protocol Error**: If the number of `done` pulses does not match `NUM_EXPECTED`, the testbench fails [if4_mac/tb/tb_if4_mac.sv:97-99]().

Sources: [if4_mac/scripts/run_testbench.sh:1-46](), [if4_mac/tb/tb_if4_mac.sv:97-122]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/ptq/utils.py](scripts/ptq/utils.py)
- [scripts/ptq_hf/__main__.py](scripts/ptq_hf/__main__.py)
- [scripts/ptq_hf/evaluators/rtn.py](scripts/ptq_hf/evaluators/rtn.py)
- [scripts/ptq_hf/evaluators/spinquant.py](scripts/ptq_hf/evaluators/spinquant.py)
- [src/fouroversix/__init__.py](src/fouroversix/__init__.py)
- [src/fouroversix/csrc/include/fp4_quant_kernel.h](src/fouroversix/csrc/include/fp4_quant_kernel.h)
- [src/fouroversix/csrc/include/utils.h](src/fouroversix/csrc/include/utils.h)
- [src/fouroversix/model/__init__.py](src/fouroversix/model/__init__.py)
- [src/fouroversix/model/config.py](src/fouroversix/model/config.py)
- [src/fouroversix/model/quantize.py](src/fouroversix/model/quantize.py)
- [src/fouroversix/quantize/config.py](src/fouroversix/quantize/config.py)
- [src/fouroversix/quantize/cuda/backend.py](src/fouroversix/quantize/cuda/backend.py)
- [src/fouroversix/utils.py](src/fouroversix/utils.py)

</details>



This glossary defines technical terms, hardware-specific jargon, and domain concepts used throughout the `fouroversix` codebase. It serves as a reference for understanding the implementation of Adaptive Block Scaling (4/6) and the various low-precision formats supported.

## Core Concepts

### 4/6 (Four Over Six)
The primary algorithm of this repository, also referred to as **Adaptive Block Scaling**. It improves the accuracy of block-scaled quantization (like NVFP4) by adaptively selecting scale factors. Specifically, it uses 6 bits to represent scale factors for 4-bit values, optimizing the selection rule (e.g., MSE) to minimize quantization error [README.md:1-9]().

### Block-Scaled Quantization
A quantization method where a group of elements (a "block") shares a single scale factor. This reduces the storage overhead of scales compared to per-channel quantization.
- **Block Size**: The number of elements sharing a scale. In this codebase, block sizes are typically 16 or 32 depending on the format [src/fouroversix/utils.py:44-71]().
- **2D Block Scaling**: A technique where scale factors are computed across 2D chunks (e.g., 16x16) rather than 1D rows. This is particularly useful for training to ensure that a weight matrix and its transpose are equivalent after quantization [src/fouroversix/quantize/config.py:16-19]().

### Quartet II
A specialized method used during the backward pass of training. It involves specific data types and potentially rerotating Hadamard matrices to maintain gradient accuracy [src/fouroversix/model/config.py:54-57]().

---

## Data Formats

The codebase supports several hardware-native and custom data formats defined in the `DataType` enum [src/fouroversix/utils.py:13-42]().

| Format | Description | Block Size | Scale Type |
| :--- | :--- | :--- | :--- |
| `nvfp4` | NVIDIA Blackwell native 4-bit Floating Point. | 16 | `nv` |
| `mxfp4` | Microscaling 4-bit Floating Point (OCP standard). | 32 | `mx` |
| `if4` | Integer-based 4-bit format used in "Adaptive Block-Scaled Data Types". | 16 | `nv_if` |
| `nvfp6_e2m3` | 6-bit FP with 2 exponent bits and 3 mantissa bits. | 16 | `nv` |
| `mxfp6_e3m2` | 6-bit FP with 3 exponent bits and 2 mantissa bits. | 32 | `mx` |

**Sources:** [src/fouroversix/utils.py:44-134]()

---

## System Components and Code Entities

The following diagram maps high-level system concepts to their specific implementation classes and files.

### Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quantization Config"]
        B["Quantized Tensor"]
        C["Model Quantizer"]
        D["Linear Layer"]
    end

    subgraph "Code Entity Space"
        A1["QuantizationConfig"]
        B1["QuantizedTensor"]
        C1["quantize_model()"]
        D1["FourOverSixLinear"]
        
        style A1 stroke-dasharray: 5 5
        style B1 stroke-dasharray: 5 5
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.->|Defined in| File1["src/fouroversix/quantize/config.py"]
    B1 -.->|Defined in| File2["src/fouroversix/quantize/quantized_tensor.py"]
    C1 -.->|Defined in| File3["src/fouroversix/model/quantize.py"]
    D1 -.->|Defined in| File4["src/fouroversix/model/linear.py"]
```
**Sources:** [src/fouroversix/quantize/config.py:8-9](), [src/fouroversix/model/quantize.py:101-102](), [src/fouroversix/__init__.py:3-13]()

---

## Hardware and Backends

### Blackwell
Refers to the NVIDIA GPU architecture (SM 100, 110, 120). These GPUs provide native hardware support for FP4 and are required for the `cuda`, `triton`, and `cutlass` backends [src/fouroversix/utils.py:5-10]().

### Backend Types
The system abstracts operations across different implementation strategies:

1.  **CUDA Backend**: C++ and CUDA kernels for high-performance quantization. Primarily supports the forward pass for PTQ [src/fouroversix/quantize/cuda/backend.py:10-15]().
2.  **Triton Backend**: Python-based GPU kernels that support advanced features like stochastic rounding and 2D block scaling, making them suitable for training [README.md:190-191]().
3.  **PyTorch Backend**: A reference implementation that dequantizes to FP32 for computation. Slow, but works on any GPU [src/fouroversix/utils.py:197-198]().
4.  **CUTLASS Backend**: Utilizes the NVIDIA CUTLASS library for optimized matrix multiplication (GEMM) on Blackwell hardware [src/fouroversix/utils.py:196-196]().

### Backend Selection Flow
```mermaid
graph TD
    Start["User calls quantize()"] --> Config["Check QuantizationConfig"]
    Config --> Capability["Check GPU Capability (SM_100+)"]
    Capability -- "Is Blackwell?" --> CUDA["CUDA/Triton Backends"]
    Capability -- "Not Blackwell" --> PT["PyTorch Reference"]
    
    subgraph "Implementation Entities"
        CUDA_Op["src/fouroversix/quantize/cuda/ops.py"]
        TRITON_Op["src/fouroversix/kernels/triton/"]
        REF_Op["src/fouroversix/quantize/pytorch/reference.py"]
    end

    CUDA --> CUDA_Op
    CUDA --> TRITON_Op
    PT --> REF_Op
```
**Sources:** [src/fouroversix/quantize/cuda/backend.py:17-33](), [src/fouroversix/utils.py:192-215](), [README.md:186-192]()

---

## Algorithmic Terms

### Scale Rules (`ScaleRule`)
The logic used to determine the scale factor for a block:
- **MSE**: Minimizes the Mean Squared Error between the original and quantized values [src/fouroversix/model/config.py:90]().
- **Static 6**: Uses a fixed 6-bit scale factor representation, standard for NVFP4 [scripts/ptq/utils.py:53-61]().
- **MAE**: Minimizes Mean Absolute Error.

### Rounding Styles (`RoundStyle`)
- **Nearest**: Standard rounding to the closest representable value [src/fouroversix/model/config.py:25]().
- **Stochastic**: Random rounding based on the distance to the nearest values, used to prevent bias during training [src/fouroversix/model/config.py:38-39]().

### RHT (Random Hadamard Transform)
A technique applied to the input tensor prior to quantization to spread out outliers, which helps in maintaining accuracy at extremely low bit-widths [src/fouroversix/quantize/config.py:24-25]().

**Sources:** [src/fouroversix/model/config.py:16-70](), [src/fouroversix/quantize/config.py:7-33](), [scripts/ptq/utils.py:53-61]()