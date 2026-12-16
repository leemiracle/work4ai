<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fouroversix · page 2 Getting Started · fetched 2026-11-22 -->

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

