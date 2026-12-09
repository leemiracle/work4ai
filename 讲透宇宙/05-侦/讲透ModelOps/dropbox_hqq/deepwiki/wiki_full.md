# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/__init__.py](hqq/__init__.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the HQQ (Half-Quadratic Quantization) library, explaining its purpose, architecture, and core components. It covers what HQQ is, why it exists, and how its major systems fit together. For detailed information on specific topics, refer to:

- Installation and first steps: [Getting Started](#2)
- Core quantization algorithms: [Core Quantization System](#3)
- Framework-specific integration: [Framework Integration](#4)
- Performance optimization: [Inference Optimization](#6)
- Fine-tuning quantized models: [PEFT and Fine-Tuning](#7)

**Sources:** [Readme.md:1-37]()

## What is Half-Quadratic Quantization?

HQQ is a model quantization library that reduces the memory footprint and computational requirements of neural networks by converting high-precision weights (typically float16/bfloat16) into low-bit integer representations. The key distinguishing characteristic of HQQ is that it requires **no calibration data** to perform quantization, unlike many other quantization methods that need representative datasets to determine optimal quantization parameters.

The quantization process is formulated as an optimization problem using half-quadratic splitting, which allows for fast and accurate weight compression without iterative fine-tuning or calibration passes through data.

**Sources:** [Readme.md:1-7]()

## Key Features and Capabilities

| Feature | Description |
|---------|-------------|
| **Bit-width Support** | Supports 8, 4, 3, 2, and 1-bit quantization |
| **Calibration-Free** | No calibration data required for quantization |
| **Speed** | Fast quantization process (minutes for large models) |
| **Model Coverage** | Works with LLMs, vision models, and other architectures |
| **Backend Compatibility** | Multiple execution backends (PyTorch, ATEN/CUDA, TorchAO, BitBlas, GemLite) |
| **Framework Integration** | Native support for HuggingFace Transformers, vLLM, and Timm |
| **PEFT Support** | Compatible with LoRA and other parameter-efficient fine-tuning methods |
| **Compilation** | Designed for `torch.compile` compatibility |
| **Memory Reduction** | 25-50% of original model size depending on bit-width |

**Sources:** [Readme.md:6-35]()

## System Architecture

HQQ is organized into six distinct architectural layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph Layer1["Public API Layer"]
        HF["HqqConfig<br/>AutoModelForCausalLM"]
        VLLM["set_vllm_onthefly_hqq_quant<br/>HQQOnTheFlyConfig"]
        HQQ_API["AutoHQQHFModel<br/>quantize_model/save/load"]
        PEFT["PeftUtils<br/>add_lora/merge_lora"]
    end
    
    subgraph Layer2["Engine Layer"]
        ENGINE_BASE["HQQWrapper"]
        ENGINE_HF["HQQModelForCausalLM"]
        ENGINE_TIMM["HQQtimm"]
    end
    
    subgraph Layer3["Model Management"]
        BASE_MODEL["BaseHQQModel"]
        BASE_PATCH["BasePatch"]
        PATCHING["prepare_for_inference"]
        GENERATOR["HFGenerator"]
    end
    
    subgraph Layer4["Core Quantization"]
        QUANTIZER["Quantizer"]
        HQQLINEAR["HQQLinear"]
        HQQLINEAR_LORA["HQQLinearLoRA"]
        QUANT_CONFIG["BaseQuantizeConfig"]
    end
    
    subgraph Layer5["Backend Implementations"]
        PYTORCH["PyTorch Backend"]
        ATEN["ATEN/CUDA Backend"]
        TORCHAO["TorchAO int4"]
        BITBLAS["BitBlas"]
        GEMLITE["GemLite"]
    end
    
    subgraph Layer6["Low-Level Infrastructure"]
        CUDA["hqq_aten_cuda_kernel.cu"]
        SETUP["setup.py/setup_cuda.py"]
    end
    
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
    Layer4 --> Layer5
    Layer5 --> Layer6
```

**Architecture Diagram: Six-Layer System Organization**

The architecture follows a clear separation of concerns:

1. **Public API Layer**: Multiple entry points for different use cases (direct library usage, HuggingFace integration, vLLM integration, PEFT operations)
2. **Engine Layer**: Framework-specific model loading and management
3. **Model Management Layer**: Orchestrates quantization, device placement, and optimization
4. **Core Quantization Layer**: Implements the fundamental quantization algorithms
5. **Backend Implementations**: Hardware-optimized execution paths
6. **Low-Level Infrastructure**: CUDA kernels and build system

**Sources:** [Readme.md:1-273](), [setup.py:1-72]()

## Core Components

The following diagram maps HQQ's high-level concepts to their concrete implementations in the codebase:

```mermaid
graph LR
    subgraph Concepts["Conceptual Components"]
        C_QUANT["Quantization<br/>Algorithm"]
        C_LAYER["Quantized<br/>Linear Layer"]
        C_CONFIG["Quantization<br/>Settings"]
        C_MODEL["Model<br/>Management"]
        C_BACKEND["Execution<br/>Backend"]
    end
    
    subgraph Code["Code Entities"]
        subgraph CoreQuant["hqq/core/quantize.py"]
            Quantizer["Quantizer<br/>quantize/dequantize"]
            HQQLinear["HQQLinear<br/>forward/backward"]
            BaseQuantizeConfig["BaseQuantizeConfig<br/>nbits/group_size/axis"]
        end
        
        subgraph Models["hqq/models/"]
            BaseHQQModel["BaseHQQModel<br/>quantize_model/save/load"]
            AutoHQQHFModel["AutoHQQHFModel<br/>from_quantized"]
        end
        
        subgraph Backend["hqq/backends/"]
            HQQBackend["HQQBackend enum<br/>PYTORCH/ATEN/COMPILE"]
        end
        
        subgraph Patching["hqq/utils/patching.py"]
            PrepareInfer["prepare_for_inference<br/>backend selection"]
        end
    end
    
    C_QUANT --> Quantizer
    C_LAYER --> HQQLinear
    C_CONFIG --> BaseQuantizeConfig
    C_MODEL --> BaseHQQModel
    C_MODEL --> AutoHQQHFModel
    C_BACKEND --> HQQBackend
    C_BACKEND --> PrepareInfer
```

**Component Mapping: Concepts to Code**

### Core Classes and Their Roles

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `Quantizer` | `hqq/core/quantize.py` | Low-level quantization operations: scale/zero calculation, bit packing |
| `HQQLinear` | `hqq/core/quantize.py` | Quantized linear layer that replaces `torch.nn.Linear` |
| `BaseQuantizeConfig` | `hqq/core/quantize.py` | Quantization parameter container (nbits, group_size, axis) |
| `BaseHQQModel` | `hqq/models/base.py` | Model lifecycle management (quantization, serialization, device placement) |
| `AutoHQQHFModel` | `hqq/models/hf/base.py` | HuggingFace model integration with save/load utilities |
| `HQQBackend` | `hqq/backends/` | Enum for selecting execution backend |
| `prepare_for_inference` | `hqq/utils/patching.py` | Backend patching for optimized inference |

**Sources:** [Readme.md:55-74](), [Readme.md:102-125]()

## Quantization Process Overview

The quantization pipeline transforms a full-precision model into a low-bit representation through a series of well-defined stages:

```mermaid
flowchart TD
    START["Full Precision Model<br/>torch.nn.Linear layers<br/>float16/bfloat16 weights"]
    
    CONFIG["BaseQuantizeConfig<br/>nbits: 1-8<br/>group_size: 32-128<br/>axis: 0 or 1"]
    
    IDENTIFY["Identify Linear Layers<br/>linear_tags pattern matching"]
    
    QUANTIZE["Quantizer.quantize<br/>• Calculate scale/zero<br/>• Bit packing<br/>• Store metadata"]
    
    REPLACE["Replace Layers<br/>nn.Linear → HQQLinear<br/>W_q, meta stored"]
    
    BACKEND["prepare_for_inference<br/>Select optimal backend<br/>patch layers if needed"]
    
    READY["Quantized Model<br/>Ready for inference<br/>25-50% memory usage"]
    
    START --> CONFIG
    CONFIG --> IDENTIFY
    IDENTIFY --> QUANTIZE
    QUANTIZE --> REPLACE
    REPLACE --> BACKEND
    BACKEND --> READY
```

**Quantization Pipeline: From Full Precision to Quantized Model**

### Key Parameters

The `BaseQuantizeConfig` class configures the quantization behavior:

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `nbits` | int | Bits per weight | 1, 2, 3, 4, 8 |
| `group_size` | int | Number of weights sharing scale/zero | 32, 64, 128, None |
| `axis` | int | Quantization axis (0 or 1) | 0: better quality, 1: faster inference |
| `view_as_float` | bool | Store quantized weights as float view | False (default) |

**Sources:** [Readme.md:55-80](), [Readme.md:108-112]()

## Backend System

HQQ provides seven different execution backends, divided into two categories:

```mermaid
graph TB
    subgraph Native["Native Backends - Always Available"]
        PYTORCH["HQQBackend.PYTORCH<br/>Pure torch operations<br/>Any configuration"]
        COMPILE["HQQBackend.PYTORCH_COMPILE<br/>torch.compile enabled<br/>Any configuration"]
        ATEN["HQQBackend.ATEN<br/>Custom CUDA kernels<br/>axis=0 ONLY"]
    end
    
    subgraph Optimized["Optimized Backends - Conditional"]
        TORCHAO["torchao_int4<br/>nbits=4, axis=1<br/>bfloat16, Ada GPUs"]
        BITBLAS["bitblas<br/>nbits=4/2/1, axis=1<br/>float16, 3090/4090"]
        GEMLITE["gemlite<br/>nbits=1-8, axis=1<br/>float16, Triton kernels"]
        MARLIN["marlin<br/>Pre-quantized format<br/>Ampere+ GPUs"]
    end
    
    HQQLinear["HQQLinear.set_backend<br/>prepare_for_inference"]
    
    HQQLinear --> Native
    HQQLinear --> Optimized
```

**Backend Selection Architecture**

### Backend Configuration

```mermaid
graph LR
    A["HQQLinear.set_backend"] --> B["For native backends:<br/>PYTORCH/PYTORCH_COMPILE/ATEN"]
    C["prepare_for_inference"] --> D["For optimized backends:<br/>torchao_int4/bitblas/gemlite"]
```

**Backend Configuration Methods**

Native backends are set using `HQQLinear.set_backend()` and work with any quantization configuration. Optimized backends are enabled via `prepare_for_inference()` and require specific configurations. If an optimized backend's constraints are not met, the system automatically falls back to native backends.

**Sources:** [Readme.md:129-156]()

## Framework Integration

HQQ integrates with multiple frameworks through dedicated interfaces:

```mermaid
graph TB
    subgraph Sources["Model Sources"]
        HUB["HuggingFace Hub<br/>meta-llama/Llama-3"]
        LOCAL["Local Checkpoints"]
    end
    
    subgraph Integration["Integration Pathways"]
        HF["Path 1: HuggingFace Native<br/>from transformers import HqqConfig<br/>quantization_config parameter"]
        
        LIB["Path 2: HQQ Library<br/>from hqq.models.hf.base import AutoHQQHFModel<br/>quantize_model method"]
        
        VLLM["Path 3: vLLM<br/>from hqq.utils.vllm import set_vllm_onthefly_hqq_quant<br/>On-the-fly quantization"]
        
        TIMM["Path 4: Timm Vision<br/>from hqq.models.timm import HQQtimm<br/>create_model method"]
    end
    
    HUB --> HF
    HUB --> LIB
    HUB --> VLLM
    LOCAL --> LIB
    
    HF --> OUT["Quantized Model"]
    LIB --> OUT
    VLLM --> OUT
    TIMM --> OUT
```

**Framework Integration Pathways**

Each integration path serves different use cases:

| Pathway | Entry Point | Use Case | Flexibility |
|---------|-------------|----------|-------------|
| HuggingFace Native | `HqqConfig` with `from_pretrained` | Simplest integration, standard HF workflow | Low |
| HQQ Library | `AutoHQQHFModel.quantize_model` | Maximum control over quantization and backends | High |
| vLLM | `set_vllm_onthefly_hqq_quant` | High-throughput production inference | Medium |
| Timm | `HQQtimm.create_model` | Vision model quantization | Medium |

For detailed usage of each integration method, see [Framework Integration](#4) and its subsections.

**Sources:** [Readme.md:83-99](), [Readme.md:102-125](), [Readme.md:193-219]()

## Common Use Cases

### Quantizing and Running Inference

The most basic workflow involves loading a model, quantizing it, and performing inference:

1. Load a full-precision model
2. Apply quantization with `BaseQuantizeConfig`
3. Optionally optimize with `prepare_for_inference`
4. Run inference

This process is covered in detail in [Quick Start Guide](#2.2) and [Quantizing Models](#5.1).

### Training with LoRA

HQQ supports parameter-efficient fine-tuning of quantized models:

1. Quantize a model
2. Add LoRA adapters using `PeftUtils.add_lora`
3. Train only the LoRA weights (0.1-1% of parameters)
4. Merge LoRA back or save separately

This workflow is documented in [PEFT and Fine-Tuning](#7) and demonstrated in the `examples/hqq_plus.py` file.

### Production Deployment

For production inference, the typical workflow is:

1. Quantize model with `axis=1` for backend compatibility
2. Select optimal backend via `prepare_for_inference`
3. Enable compilation and CUDA graphs for maximum throughput
4. Deploy with vLLM or HuggingFace TGI

Performance optimization techniques are covered in [Inference Optimization](#6).

**Sources:** [Readme.md:221-260]()

## Version and Package Information

The current version of HQQ is **0.2.8.post1**. The package is distributed through PyPI and GitHub:

- PyPI package name: `hqq`
- Repository: `https://github.com/dropbox/hqq`
- CUDA kernel compilation is handled during installation via `setup.py` unless `DISABLE_CUDA=1` is set

The build system automatically compiles custom CUDA kernels for the ATEN backend during installation. This compilation can be skipped by setting the `DISABLE_CUDA` environment variable.

**Sources:** [setup.py:1-72](), [hqq/__init__.py:1-4]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/__init__.py](hqq/__init__.py)
- [setup.py](setup.py)

</details>



This page guides you through installing HQQ, understanding the basic concepts, and running your first model quantization. By the end of this guide, you will be able to quantize a neural network model and perform inference with it.

For detailed information on specific topics, see:
- Installation details and troubleshooting: [Installation](#2.1)
- Complete working examples: [Quick Start Guide](#2.2)
- Understanding quantization parameters: [Quantization Configuration](#3.2)
- Framework-specific integrations: [Framework Integration](#4)

---

## Prerequisites

HQQ requires the following environment:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | 3.8+ | - |
| PyTorch | 2.0+ | Must match your CUDA version |
| CUDA | 11.0+ | Optional, but recommended for GPU acceleration |
| GPU | NVIDIA GPU | Optional, CPU-only mode available |

**Sources:** [Readme.md:39]()

---

## Installation Methods

### Standard Installation

The simplest installation method uses pip:

```bash
# Latest stable release
pip install hqq

# Latest development version (recommended)
pip install git+https://github.com/dropbox/hqq.git
```

This installation automatically compiles CUDA kernels for the ATEN backend during setup, providing optimized performance for `axis=0` quantization.

**Sources:** [Readme.md:41-51](), [setup.py:1-71]()

### Installation Without CUDA Kernels

If you do not have a CUDA-capable environment or do not need the ATEN backend, disable CUDA kernel compilation:

```bash
DISABLE_CUDA=1 pip install hqq
```

This environment variable prevents the build system from attempting to compile `hqq_aten_cuda_kernel.cu` and related C++ extensions.

**Sources:** [Readme.md:49-50](), [setup.py:17-19]()

### Installation from Source

For development or customization:

```bash
git clone https://github.com/dropbox/hqq.git
cd hqq
pip install .
```

**Sources:** [Readme.md:53]()

### Dependency Overview

The installation automatically includes these required packages:

```mermaid
graph LR
    HQQ["hqq package"]
    
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.24.4"]
        TQDM["tqdm>=4.64.1"]
        EINOPS["einops"]
    end
    
    subgraph "Framework Integration"
        ACCEL["accelerate"]
        TRANS["transformers>=4.36.1"]
        HF["huggingface_hub"]
    end
    
    subgraph "Utilities"
        TERM["termcolor"]
    end
    
    HQQ --> NUMPY
    HQQ --> TQDM
    HQQ --> EINOPS
    HQQ --> ACCEL
    HQQ --> TRANS
    HQQ --> HF
    HQQ --> TERM
```

**Sources:** [setup.py:62-70]()

---

## CUDA Kernel Compilation Process

During installation, the setup process automatically compiles CUDA kernels for the ATEN backend:

```mermaid
flowchart TB
    START["pip install hqq"]
    
    CHECK{"DISABLE_CUDA<br/>environment<br/>variable set?"}
    
    SKIP["Skip CUDA compilation"]
    
    COMPILE["Execute setup_cuda.py<br/>in hqq/kernels/"]
    
    BUILD["Compile CUDA kernels:<br/>• hqq_aten_cuda_kernel.cu<br/>• C++ bindings"]
    
    INSTALL["Install compiled<br/>extensions"]
    
    COMPLETE["HQQBackend.ATEN<br/>available"]
    
    LIMITED["HQQBackend.ATEN<br/>unavailable"]
    
    START --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| COMPILE
    COMPILE --> BUILD
    BUILD --> INSTALL
    INSTALL --> COMPLETE
    SKIP --> LIMITED
```

The compilation process is controlled by the `InstallCommand`, `DevelopCommand`, and `EgginfoCommand` classes in `setup.py`, which execute `run_setup_cuda()` during package installation.

**Sources:** [setup.py:10-41]()

---

## Verification

After installation, verify the package is working:

```python
import hqq
print(hqq.__version__)  # Should print version like "0.2.8.post1"

# Check CUDA kernel availability
from hqq.core.quantize import HQQLinear, HQQBackend
try:
    HQQLinear.set_backend(HQQBackend.ATEN)
    print("ATEN backend available")
except:
    print("ATEN backend not available (CUDA kernels not compiled)")
```

**Sources:** [hqq/__init__.py:1-3]()

---

## Basic Quantization Workflow

### Conceptual Overview

The HQQ quantization process follows this flow:

```mermaid
flowchart LR
    FP_MODEL["Full Precision Model<br/>torch.nn.Linear layers"]
    
    CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
    
    QUANTIZE["HQQLinear<br/>replaces nn.Linear"]
    
    QUANT_MODEL["Quantized Model<br/>reduced memory"]
    
    INFERENCE["Inference<br/>forward pass"]
    
    FP_MODEL --> QUANTIZE
    CONFIG --> QUANTIZE
    QUANTIZE --> QUANT_MODEL
    QUANT_MODEL --> INFERENCE
```

**Sources:** [Readme.md:56-74]()

### Code Entity Mapping

The following diagram maps high-level concepts to concrete code entities:

```mermaid
graph TB
    subgraph "User Code"
        USER_LINEAR["torch.nn.Linear<br/>your_linear_layer"]
        USER_CONFIG["quant_config<br/>BaseQuantizeConfig instance"]
    end
    
    subgraph "HQQ Core Classes"
        HQQLINEAR["HQQLinear<br/>hqq.core.quantize.HQQLinear"]
        BASECONFIG["BaseQuantizeConfig<br/>hqq.core.quantize.BaseQuantizeConfig"]
        QUANTIZER["Quantizer<br/>hqq.core.quantize.Quantizer"]
    end
    
    subgraph "Operations"
        DEQUANT["dequantize()<br/>HQQLinear method"]
        UNPACK["unpack()<br/>HQQLinear method"]
        FORWARD["forward()<br/>HQQLinear.__call__"]
    end
    
    USER_LINEAR -->|"replaced by"| HQQLINEAR
    USER_CONFIG -->|"instance of"| BASECONFIG
    HQQLINEAR -->|"uses"| QUANTIZER
    HQQLINEAR --> DEQUANT
    HQQLINEAR --> UNPACK
    HQQLINEAR --> FORWARD
```

**Sources:** [Readme.md:56-74]()

---

## Your First Quantization: Single Layer

The simplest quantization example replaces a single `torch.nn.Linear` layer:

```python
from hqq.core.quantize import HQQLinear, BaseQuantizeConfig
import torch

# Define quantization settings
quant_config = BaseQuantizeConfig(
    nbits=4,        # 4-bit quantization
    group_size=64   # Group weights in blocks of 64
)

# Create or load your linear layer
your_linear_layer = torch.nn.Linear(4096, 4096)

# Replace with quantized version
hqq_layer = HQQLinear(
    your_linear_layer,           # Original layer or None
    quant_config=quant_config,   # Quantization configuration
    compute_dtype=torch.float16, # Computation precision
    device='cuda',               # Device placement
    initialize=True,             # Quantize immediately
    del_orig=True                # Delete original layer to save memory
)

# Use the quantized layer
x = torch.randn(1, 4096, device='cuda', dtype=torch.float16)
output = hqq_layer(x)  # Forward pass performs dequantization internally
```

The `HQQLinear` class provides these key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `dequantize()` | Convert quantized weights to full precision | `torch.Tensor` |
| `unpack(dtype)` | Unpack bit-packed weights | `torch.Tensor` |
| `forward(x)` | Perform quantized linear operation | `torch.Tensor` |

**Sources:** [Readme.md:56-74]()

---

## Your First Quantization: Full Model

### Using HuggingFace Transformers Integration

The simplest approach for HuggingFace models uses `HqqConfig`:

```python
from transformers import AutoModelForCausalLM, HqqConfig
import torch

model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'

# Configure quantization
quant_config = HqqConfig(nbits=4, group_size=64)

# Load and quantize in one step
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cuda",
    quantization_config=quant_config
)

# Model is ready for inference
# All torch.nn.Linear layers are now HQQLinear
```

This approach automatically identifies and quantizes all linear layers during model loading.

**Sources:** [Readme.md:84-98]()

### Using HQQ Library Directly

For more control, use `AutoHQQHFModel`:

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
import torch

model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'
device = 'cuda:0'
compute_dtype = torch.float16

# Load model in full precision
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype
)

# Quantize the model
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)

# Model is now quantized and on GPU
```

The `AutoHQQHFModel.quantize_model` method traverses the model, identifies linear layers using pattern matching, and replaces them with `HQQLinear` instances.

**Sources:** [Readme.md:102-112](), [examples/hqq_lib_demo.py:12-23]()

---

## Optimizing for Inference

After quantization, optimize the model for faster inference using `prepare_for_inference`:

```python
from hqq.utils.patching import prepare_for_inference

# Default: make compatible with torch.compile
prepare_for_inference(model)

# Or use optimized backend (requires specific configurations)
prepare_for_inference(model, backend="torchao_int4")  # 4-bit, axis=1, bfloat16
# prepare_for_inference(model, backend="gemlite")     # 1-8 bit, axis=1
# prepare_for_inference(model, backend="bitblas")     # 4/2-bit, axis=1
```

The backend selection process:

```mermaid
flowchart TB
    QUANTIZED["Quantized Model<br/>HQQLinear layers"]
    
    PREPARE["prepare_for_inference()<br/>hqq.utils.patching"]
    
    CHECK{"Backend specified<br/>and compatible?"}
    
    TORCHAO["patch_hqq_to_aoint4<br/>Use TorchAO kernels"]
    BITBLAS["patch_hqq_to_bitblas<br/>Use BitBlas kernels"]
    GEMLITE["patch_hqq_to_gemlite<br/>Use GemLite kernels"]
    DEFAULT["Keep native HQQLinear<br/>PyTorch/ATEN backend"]
    
    OPTIMIZED["Optimized Model<br/>Ready for inference"]
    
    QUANTIZED --> PREPARE
    PREPARE --> CHECK
    
    CHECK -->|"torchao_int4"| TORCHAO
    CHECK -->|"bitblas"| BITBLAS
    CHECK -->|"gemlite"| GEMLITE
    CHECK -->|"None or incompatible"| DEFAULT
    
    TORCHAO --> OPTIMIZED
    BITBLAS --> OPTIMIZED
    GEMLITE --> OPTIMIZED
    DEFAULT --> OPTIMIZED
```

**Sources:** [Readme.md:140-155](), [examples/hqq_lib_demo.py:29-31]()

---

## Running Inference

### Basic Inference with model.generate()

For standard HuggingFace generation:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained(model_id)

prompt = "Write an essay about large language models."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(**inputs, max_new_tokens=512)
print(tokenizer.decode(outputs[0]))
```

**Sources:** [examples/hqq_lib_demo.py:55-58]()

### Optimized Inference with HFGenerator

For maximum performance with compilation and CUDA graphs:

```python
from hqq.utils.generation_hf import HFGenerator

gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",  # Compile decode function only
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()  # Use CUDA graphs for decode loop

# Generate text
output = gen.generate(
    "Write an essay about large language models.",
    print_tokens=False
)
```

The `HFGenerator` class provides:
- Compiled decode loops for faster token generation
- CUDA graph support to reduce kernel launch overhead
- Real-time token streaming
- Static KV cache for memory efficiency

Expected performance: ~158 tokens/second for Llama-8B 4-bit on RTX 4090.

**Sources:** [Readme.md:153](), [examples/hqq_lib_demo.py:34-47]()

---

## Complete Working Example

The following end-to-end example demonstrates the entire workflow:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference
from hqq.utils.generation_hf import HFGenerator

# Configuration
device = 'cuda:0'
compute_dtype = torch.bfloat16
model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'

# 1. Load model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype, 
    attn_implementation="sdpa"
)

# 2. Quantize
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)

# 3. Optimize for inference
prepare_for_inference(model, backend="torchao_int4", verbose=True)

# 4. Setup optimized generator
gen = HFGenerator(
    model, 
    tokenizer, 
    max_new_tokens=512, 
    do_sample=True, 
    compile="partial"
).enable_cuda_graph()

# 5. Generate
output = gen.generate("Explain quantum computing.", print_tokens=True)
```

This example demonstrates:
1. Loading a model from HuggingFace Hub
2. Quantizing with 4-bit precision and 64-element groups
3. Applying backend optimizations (TorchAO int4)
4. Using compiled generation with CUDA graphs
5. Generating text with real-time token streaming

**Sources:** [examples/hqq_lib_demo.py:1-62]()

---

## Key Parameters Reference

### BaseQuantizeConfig Parameters

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `nbits` | `int` | 1, 2, 3, 4, 8 | Bit precision for quantization |
| `group_size` | `int` | 32, 64, 128, etc. | Elements per quantization group |
| `axis` | `int` | 0 or 1 | Quantization axis (0=better quality, 1=faster inference) |
| `view_as_float` | `bool` | True/False | View quantized data as float vs int |

### HQQLinear Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `layer` | `torch.nn.Linear` or `None` | Original layer to quantize |
| `quant_config` | `BaseQuantizeConfig` | Quantization settings |
| `compute_dtype` | `torch.dtype` | Precision for computation (float16/bfloat16) |
| `device` | `str` | Device placement ('cuda', 'cpu') |
| `initialize` | `bool` | Quantize immediately (True) or later (False) |
| `del_orig` | `bool` | Delete original layer to save memory |

**Sources:** [Readme.md:76-80]()

---

## Next Steps

Now that you have completed your first quantization, explore:

- [Quantization Configuration](#3.2) - Understand all quantization parameters and their trade-offs
- [Backend Selection](#6.1) - Choose optimal backends for your hardware
- [HuggingFace Integration](#4.1) - Deep dive into HF transformers integration
- [PEFT and Fine-Tuning](#7) - Fine-tune quantized models with LoRA

For detailed examples, see the [Examples and Tutorials](#10) section.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/__init__.py](hqq/__init__.py)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing the HQQ library, including prerequisites, installation methods, CUDA kernel compilation, and dependency management. The installation process is designed to be straightforward for most users while offering advanced options for those who need custom builds or want to disable specific features.

For information about setting up your first quantization workflow after installation, see [Quick Start Guide](#2.2). For framework-specific integration details, see [Framework Integration](#4).

---

## Overview

The HQQ library can be installed through multiple methods depending on your needs:
- **Standard installation** via pip from PyPI (stable releases)
- **Latest development version** from GitHub (recommended for newest features)
- **Source installation** for development or custom modifications
- **CUDA-free installation** for systems without CUDA support or when using only PyTorch backends

Each method automatically handles Python dependencies, and optionally compiles custom CUDA kernels for improved performance.

---

## Prerequisites

### PyTorch 2.0+

HQQ requires PyTorch 2.0 or later. You must install a PyTorch version that matches your CUDA version before installing HQQ.

**Installation:** Visit https://pytorch.org/ and select the appropriate PyTorch build for your system. For example:

```bash
# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# For CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# For CPU-only
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### CUDA Toolkit (Optional)

Custom CUDA kernels for the ATEN backend require:
- CUDA Toolkit matching your PyTorch CUDA version
- C++ compiler (gcc/g++ on Linux, MSVC on Windows)
- NVIDIA GPU with compute capability 6.0 or higher

The ATEN backend provides optimized dequantization for `axis=0` quantization configurations. If you don't need this backend or don't have CUDA available, you can skip CUDA kernel compilation (see [Disabling CUDA Compilation](#disabling-cuda-compilation)).

**Sources:** [Readme.md:38-51]()

---

## Installation Methods

### Standard Installation (Stable)

Install the latest stable release from PyPI:

```bash
pip install hqq
```

This method installs the most recent stable version (`0.2.8.post1` as indicated in [hqq/__init__.py:1]()) and is recommended for production environments.

### Development Installation (Recommended)

Install the latest version directly from GitHub to access the newest features and bug fixes:

```bash
pip install git+https://github.com/dropbox/hqq.git
```

This method is recommended in the official documentation as it provides access to updates that may not yet be in a stable release.

### Source Installation

For development or custom modifications, clone the repository and install from source:

```bash
git clone https://github.com/dropbox/hqq.git
cd hqq
pip install .
```

Use `pip install -e .` for an editable installation that reflects code changes without reinstalling.

**Sources:** [Readme.md:41-53]()

---

## CUDA Kernel Compilation

```mermaid
flowchart TB
    subgraph "Installation Trigger"
        PIP["pip install hqq"]
    end
    
    subgraph "Setup Process"
        SETUP["setup.py"]
        CHECK{"DISABLE_CUDA<br/>environment variable"}
    end
    
    subgraph "CUDA Build Path"
        SETUP_CUDA["hqq/kernels/setup_cuda.py"]
        COMPILE["Compile .cu files<br/>hqq_aten_cuda_kernel.cu"]
        LINK["Link CUDA kernels<br/>to Python module"]
    end
    
    subgraph "Skip CUDA Path"
        SKIP["Skip CUDA compilation<br/>Only PyTorch backends available"]
    end
    
    subgraph "Result"
        SUCCESS["HQQ installed<br/>with ATEN backend support"]
        PARTIAL["HQQ installed<br/>PyTorch backends only"]
    end
    
    PIP --> SETUP
    SETUP --> CHECK
    
    CHECK -->|"DISABLE_CUDA != 1"| SETUP_CUDA
    CHECK -->|"DISABLE_CUDA == 1"| SKIP
    
    SETUP_CUDA --> COMPILE
    COMPILE --> LINK
    LINK --> SUCCESS
    
    SKIP --> PARTIAL
    
    style SETUP fill:#e1f5ff
    style COMPILE fill:#fff3e0
    style SUCCESS fill:#e8f5e9
```

**Diagram: CUDA Kernel Compilation Flow**

### Automatic Compilation

During installation, the setup process automatically attempts to compile custom CUDA kernels for the ATEN backend. This is controlled by the setup script's custom commands:

- [setup.py:27-35]() defines `InstallCommand` and `DevelopCommand` classes
- [setup.py:16-25]() implements `run_setup_cuda()` which checks the `DISABLE_CUDA` environment variable
- [setup.py:10-14]() constructs the command to run `setup_cuda.py` in the kernels directory

The build process executes:
```bash
cd hqq/kernels
python setup_cuda.py install
cd ../..
```

### Disabling CUDA Compilation

To install HQQ without compiling CUDA kernels, set the `DISABLE_CUDA` environment variable:

```bash
DISABLE_CUDA=1 pip install hqq
```

This is useful when:
- CUDA toolkit is not available
- You only need PyTorch-based backends (PYTORCH, PYTORCH_COMPILE)
- Building in CPU-only environments
- CUDA compilation fails due to incompatible compiler versions

The check occurs at [setup.py:18-19](): if `DISABLE_CUDA` is set to `'1'`, the function returns early and skips CUDA kernel compilation.

### Troubleshooting CUDA Compilation

If CUDA compilation fails during installation:

1. **Verify CUDA toolkit installation:**
   ```bash
   nvcc --version
   ```

2. **Check PyTorch CUDA compatibility:**
   ```python
   import torch
   print(torch.version.cuda)  # Should match nvcc version
   ```

3. **Install with CUDA disabled, then debug separately:**
   ```bash
   DISABLE_CUDA=1 pip install hqq
   cd hqq/kernels
   python setup_cuda.py install
   ```

4. **Common issues:**
   - Mismatched CUDA versions between PyTorch and toolkit
   - Missing C++ compiler (gcc/g++ on Linux)
   - Insufficient GPU compute capability

**Sources:** [setup.py:16-41](), [Readme.md:49-51]()

---

## Package Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.24.4<br/>Array operations"]
        TORCH["torch>=2.0<br/>Deep learning framework<br/>(user-installed)"]
    end
    
    subgraph "HuggingFace Ecosystem"
        TRANSFORMERS["transformers>=4.36.1<br/>Model loading"]
        ACCELERATE["accelerate<br/>Device management"]
        HF_HUB["huggingface_hub<br/>Model hub integration"]
    end
    
    subgraph "Utility Dependencies"
        TQDM["tqdm>=4.64.1<br/>Progress bars"]
        EINOPS["einops<br/>Tensor operations"]
        TERMCOLOR["termcolor<br/>Colored output"]
    end
    
    subgraph "Optional Runtime"
        TORCHAO["torchao<br/>TorchAO int4 backend"]
        BITBLAS["bitblas<br/>BitBlas backend"]
        GEMLITE["gemlite<br/>GemLite backend"]
    end
    
    NUMPY --> TORCH
    TRANSFORMERS --> TORCH
    TRANSFORMERS --> ACCELERATE
    TRANSFORMERS --> HF_HUB
    
    style TORCH fill:#e1f5ff
    style TRANSFORMERS fill:#e8f5e9
```

**Diagram: HQQ Dependency Structure**

### Required Dependencies

The following dependencies are automatically installed by pip and defined in [setup.py:62-70]():

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | ≥1.24.4 | Array operations and numerical computations |
| `tqdm` | ≥4.64.1 | Progress bars during quantization |
| `einops` | (latest) | Tensor reshaping operations |
| `accelerate` | (latest) | Multi-GPU and device management |
| `transformers` | ≥4.36.1 | HuggingFace model integration |
| `huggingface_hub` | (latest) | Model repository access |
| `termcolor` | (latest) | Colored terminal output |

### Optional Dependencies

These packages enable specific backends and are not automatically installed:

- **torchao**: Required for TorchAO int4 backend (`HQQBackend.TORCHAO_INT4`)
- **bitblas**: Required for BitBlas backend for 4/2-bit quantization
- **gemlite**: Required for GemLite backend supporting 1-8 bit quantization

Install optional backends as needed:
```bash
pip install torchao  # For TorchAO backend
pip install bitblas  # For BitBlas backend  
pip install gemlite  # For GemLite backend
```

For backend details and selection criteria, see [Backend Selection with prepare_for_inference](#6.1).

**Sources:** [setup.py:62-70]()

---

## Package Structure

```mermaid
graph TB
    subgraph "Package Root"
        SETUP["setup.py<br/>Installation configuration"]
        INIT["hqq/__init__.py<br/>Version: 0.2.8.post1"]
    end
    
    subgraph "Core Modules"
        QUANTIZE["hqq/core/quantize.py<br/>Quantizer, HQQLinear"]
        PEFT["hqq/core/peft.py<br/>PeftUtils, LoRA"]
        UTILS["hqq/core/utils.py<br/>Helper functions"]
    end
    
    subgraph "Framework Integration"
        HF["hqq/models/hf/<br/>HuggingFace integration"]
        TIMM["hqq/models/timm/<br/>Timm integration"]
        VLLM["hqq/utils/vllm.py<br/>vLLM integration"]
    end
    
    subgraph "CUDA Kernels"
        KERNELS_SETUP["hqq/kernels/setup_cuda.py"]
        KERNELS_CU["hqq/kernels/*.cu<br/>CUDA implementations"]
        KERNELS_CPP["hqq/kernels/*.cpp<br/>C++ bindings"]
    end
    
    subgraph "Utilities"
        PATCHING["hqq/utils/patching.py<br/>Backend patching"]
        OPTIMIZER["hqq/utils/optimizer.py<br/>Compilation utils"]
    end
    
    SETUP --> INIT
    SETUP --> KERNELS_SETUP
    
    INIT --> QUANTIZE
    INIT --> PEFT
    
    QUANTIZE --> HF
    QUANTIZE --> TIMM
    QUANTIZE --> VLLM
    
    KERNELS_SETUP --> KERNELS_CU
    KERNELS_SETUP --> KERNELS_CPP
    
    style SETUP fill:#e1f5ff
    style QUANTIZE fill:#fff3e0
    style KERNELS_SETUP fill:#ffe1e1
```

**Diagram: HQQ Package Organization**

The package is organized into several key directories as specified in [setup.py:52]():

- **hqq/core/**: Core quantization functionality (`Quantizer`, `HQQLinear`, `BaseQuantizeConfig`)
- **hqq/models/**: Framework-specific model wrappers (HuggingFace, Timm)
- **hqq/utils/**: Utility functions for patching, optimization, and integration
- **hqq/kernels/**: CUDA kernel source files (`.cu`, `.cpp`) and build scripts

Package data files (`.cpp` and `.cu` files) are included via [setup.py:53-56]() to ensure CUDA sources are distributed with the package.

**Sources:** [setup.py:44-71](), [hqq/__init__.py:1-3]()

---

## Verifying Installation

After installation, verify HQQ is correctly installed:

```python
import hqq
print(f"HQQ version: {hqq.__version__}")
print(f"Author: {hqq.__author__}")
```

Expected output:
```
HQQ version: 0.2.8.post1
Author: Dr. Hicham Badri
```

### Testing CUDA Kernels

If CUDA kernels were compiled, verify ATEN backend availability:

```python
from hqq.core.quantize import HQQLinear, HQQBackend
import torch

# Check if ATEN backend is available
try:
    HQQLinear.set_backend(HQQBackend.ATEN)
    print("ATEN backend available")
except Exception as e:
    print(f"ATEN backend not available: {e}")
```

### Testing Basic Quantization

Minimal test of core functionality:

```python
from hqq.core.quantize import HQQLinear, BaseQuantizeConfig
import torch

# Create a simple linear layer
layer = torch.nn.Linear(64, 32).cuda()

# Quantize with 4-bit configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
hqq_layer = HQQLinear(
    layer,
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda'
)

# Test forward pass
x = torch.randn(1, 64, dtype=torch.float16, device='cuda')
output = hqq_layer(x)
print(f"Quantization successful! Output shape: {output.shape}")
```

**Sources:** [hqq/__init__.py:1-3](), [Readme.md:56-74]()

---

## Installation Summary

### Quick Reference Table

| Method | Command | Use Case |
|--------|---------|----------|
| Stable Release | `pip install hqq` | Production deployments |
| Latest Version | `pip install git+https://github.com/dropbox/hqq.git` | Access newest features |
| Source | `pip install .` from repo | Development work |
| No CUDA | `DISABLE_CUDA=1 pip install hqq` | CPU-only or PyTorch backends |

### Post-Installation

After successful installation:
1. Verify installation with version check
2. Test basic quantization functionality
3. Install optional backends as needed (torchao, bitblas, gemlite)
4. Proceed to [Quick Start Guide](#2.2) for first quantization example
5. Review [Backend Selection with prepare_for_inference](#6.1) for optimization options

**Sources:** [Readme.md:38-53](), [setup.py:1-71](), [hqq/__init__.py:1-3]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This guide walks through minimal working examples to quantize and run inference on models using HQQ. It covers single layer quantization, full model quantization, and basic inference patterns. For detailed installation instructions, see [Installation](#2.1). For comprehensive framework integration options, see [HuggingFace Transformers](#4.1), [vLLM Integration](#4.2), and [Timm Vision Models](#4.3).

---

## Prerequisites

Before starting, ensure you have:
- PyTorch 2.x installed matching your CUDA version
- HQQ installed (`pip install hqq` or `pip install git+https://github.com/dropbox/hqq.git`)
- CUDA-capable GPU (optional but recommended for performance)
- HuggingFace `transformers` library for model examples

---

## Quick Start: Single Layer Quantization

The simplest use case is quantizing individual `torch.nn.Linear` layers. This is useful for understanding the core quantization process.

### Basic Layer Example

```python
from hqq.core.quantize import HQQLinear, BaseQuantizeConfig
import torch

# Create or load a linear layer
linear_layer = torch.nn.Linear(4096, 4096, bias=True)

# Define quantization configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)

# Quantize the layer
hqq_layer = HQQLinear(
    linear_layer,           # Original torch.nn.Linear layer
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda',
    initialize=True,        # Quantize immediately
    del_orig=True          # Delete original weights to save memory
)

# Use the quantized layer
x = torch.randn(1, 128, 4096, device='cuda', dtype=torch.float16)
output = hqq_layer(x)
```

### Quantization Workflow

```mermaid
flowchart LR
    subgraph "Input"
        LINEAR["torch.nn.Linear<br/>weight: float16/bfloat16<br/>bias: optional"]
        CONFIG["BaseQuantizeConfig<br/>nbits: 4<br/>group_size: 64<br/>axis: 1"]
    end
    
    subgraph "Quantization Process"
        HQQLINEAR["HQQLinear.__init__()<br/>hqq/core/quantize.py:391"]
        INITIALIZE["HQQLinear.initialize()<br/>hqq/core/quantize.py:431"]
        QUANTIZE["HQQLinear.quantize()<br/>hqq/core/quantize.py:789"]
        QUANTIZER["Quantizer.quantize()<br/>hqq/core/quantize.py:76"]
    end
    
    subgraph "Output"
        WQ["W_q: uint8/int32<br/>packed quantized weights"]
        META["meta: dict<br/>scale, zero, shape<br/>nbits, group_size, axis"]
        READY["HQQLinear ready<br/>forward() enabled"]
    end
    
    LINEAR --> HQQLINEAR
    CONFIG --> HQQLINEAR
    HQQLINEAR --> INITIALIZE
    INITIALIZE --> QUANTIZE
    QUANTIZE --> QUANTIZER
    QUANTIZER --> WQ
    QUANTIZER --> META
    WQ --> READY
    META --> READY
```

**Sources:** [hqq/core/quantize.py:391-427](), [hqq/core/quantize.py:76-180](), [Readme.md:55-74]()

### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nbits` | int | 4 | Quantization bits: 8, 4, 3, 2, 1 |
| `group_size` | int | 64 | Number of elements per quantization group |
| `axis` | int | 1 | Quantization axis: 0 (better quality) or 1 (faster inference) |
| `compute_dtype` | torch.dtype | float16 | Computation dtype during inference |
| `device` | str | 'cuda' | Device for quantized parameters |

**Sources:** [hqq/core/quantize.py:1076-1151](), [Readme.md:76-81]()

---

## Quick Start: Full Model (HuggingFace Native)

The native HuggingFace integration provides the simplest API for quantizing transformers models.

### Using HqqConfig

```python
from transformers import AutoModelForCausalLM, HqqConfig
import torch

model_id = "meta-llama/Meta-Llama-3-8B-Instruct"

# Define quantization config
quant_config = HqqConfig(nbits=4, group_size=64)

# Load and quantize in one step
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="cuda",
    quantization_config=quant_config
)

# Save quantized model
model.save_pretrained("./quantized_model")

# Load quantized model
model = AutoModelForCausalLM.from_pretrained("./quantized_model")
```

### Per-Layer Configuration

```python
from transformers import HqqConfig

# Different quantization for different layer types
q4_config = {'nbits': 4, 'group_size': 64}
q3_config = {'nbits': 3, 'group_size': 32}

quant_config = HqqConfig(dynamic_config={
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
})
```

**Sources:** [Readme.md:83-99](), [Readme.md:157-175]()

---

## Quick Start: Full Model (HQQ Library)

The HQQ library provides more control over the quantization process, including the ability to quantize models after loading.

### Basic Model Quantization

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
import torch

model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
device = 'cuda:0'
compute_dtype = torch.float16

# Load model on CPU first
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype
)

# Quantize the model
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)

# Save quantized model
AutoHQQHFModel.save_quantized(model, "./quantized_model")

# Load quantized model
model = AutoHQQHFModel.from_quantized("./quantized_model")
```

### Model Quantization Pipeline

```mermaid
flowchart TB
    subgraph "Loading"
        LOAD["AutoModelForCausalLM<br/>.from_pretrained()"]
        FP_MODEL["Full Precision Model<br/>torch.nn.Linear layers"]
    end
    
    subgraph "Quantization"
        QUANTIZE_MODEL["AutoHQQHFModel<br/>.quantize_model()<br/>hqq/models/hf/base.py"]
        IDENTIFY["BasePatch<br/>.patch_model()<br/>Find Linear layers"]
        REPLACE["Replace each<br/>nn.Linear → HQQLinear"]
    end
    
    subgraph "Result"
        QUANT_MODEL["Quantized Model<br/>HQQLinear layers<br/>~4x memory reduction"]
    end
    
    subgraph "Persistence"
        SAVE["AutoHQQHFModel<br/>.save_quantized()"]
        LOAD_Q["AutoHQQHFModel<br/>.from_quantized()"]
        SAFETENSORS["AutoHQQHFModel<br/>.save_to_safetensors()"]
    end
    
    LOAD --> FP_MODEL
    FP_MODEL --> QUANTIZE_MODEL
    QUANTIZE_MODEL --> IDENTIFY
    IDENTIFY --> REPLACE
    REPLACE --> QUANT_MODEL
    QUANT_MODEL --> SAVE
    QUANT_MODEL --> SAFETENSORS
    SAVE --> LOAD_Q
```

**Sources:** [examples/hqq_lib_demo.py:11-23](), [Readme.md:101-125]()

---

## Running Inference

Once a model is quantized, you can run inference using several approaches.

### Basic Inference with model.generate()

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained(model_id)

# Prepare input
prompt = "Write an essay about large language models."
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# Generate
outputs = model.generate(**inputs, max_new_tokens=512)
print(tokenizer.decode(outputs[0]))
```

### Optimized Inference with HFGenerator

For faster inference with compilation and CUDA graphs:

```python
from hqq.utils.generation_hf import HFGenerator

# Create optimized generator
gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",  # Compile decode step
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()  # Enable CUDA graphs for decode

# Generate with real-time token printing
output = gen.generate(
    "Write an essay about large language models.",
    print_tokens=True
)
```

### Inference Data Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        TEXT["Text Prompt"]
        TOKENIZER["tokenizer.encode()"]
        INPUT_IDS["input_ids: [B, L]"]
    end
    
    subgraph "Model Forward Pass"
        EMBEDDING["Embedding Layer"]
        LAYERS["Transformer Layers"]
        HQQLINEAR_FWD["HQQLinear.forward()<br/>hqq/core/quantize.py:888-902"]
        DEQUANTIZE["HQQLinear.dequantize()<br/>hqq/core/quantize.py:844-878"]
        MATMUL["torch.matmul(x, W_r.t())<br/>W_r = dequantized weights"]
    end
    
    subgraph "Output Generation"
        LOGITS["Logits [B, L, V]"]
        SAMPLE["Sampling/Greedy"]
        OUTPUT_IDS["Generated IDs"]
        DECODE["tokenizer.decode()"]
        OUTPUT_TEXT["Output Text"]
    end
    
    TEXT --> TOKENIZER
    TOKENIZER --> INPUT_IDS
    INPUT_IDS --> EMBEDDING
    EMBEDDING --> LAYERS
    LAYERS --> HQQLINEAR_FWD
    HQQLINEAR_FWD --> DEQUANTIZE
    DEQUANTIZE --> MATMUL
    MATMUL --> LOGITS
    LOGITS --> SAMPLE
    SAMPLE --> OUTPUT_IDS
    OUTPUT_IDS --> DECODE
    DECODE --> OUTPUT_TEXT
```

**Sources:** [examples/hqq_lib_demo.py:35-47](), [hqq/core/quantize.py:888-902](), [Readme.md:50-59]()

---

## Backend Selection for Optimized Inference

HQQ supports multiple backends for optimized inference. After quantizing a model, you can patch it to use faster kernels.

### Using prepare_for_inference

```python
from hqq.utils.patching import prepare_for_inference

# Default: PyTorch backend (works with any configuration)
# No patching needed - quantized model works as-is

# GemLite backend: 1-8 bit, axis=1, float16
prepare_for_inference(model, backend="gemlite")

# TorchAO backend: 4-bit only, axis=1, bfloat16
# prepare_for_inference(model, backend="torchao_int4")

# BitBlas backend: 4/2 bit, axis=1, float16
# prepare_for_inference(model, backend="bitblas")
```

### Backend Compatibility Matrix

| Backend | Supported Bits | Axis | Compute Dtype | Hardware | Performance |
|---------|---------------|------|---------------|----------|-------------|
| PyTorch | 1-8 | 0, 1 | Any | Any | Baseline |
| PyTorch Compile | 1-8 | 0, 1 | Any | Any | 1.5-2x |
| ATEN/CUDA | 1-8 | 0 only | Any | CUDA | 2-3x |
| TorchAO | 4 only | 1 only | bfloat16 | Ada GPUs | 3-4x |
| BitBlas | 4, 2, 1 | 1 only | float16 | 3090/4090 | 3-5x |
| GemLite | 1-8 | 1 only | float16 | Modern GPUs | 4-6x |

### Setting Native Backends

```python
from hqq.core.quantize import HQQLinear, HQQBackend

# Set before model forward pass
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With torch.compile
HQQLinear.set_backend(HQQBackend.ATEN)             # ATEN/CUDA (axis=0 only)
```

**Sources:** [Readme.md:129-156](), [examples/hqq_lib_demo.py:29-31](), [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512]()

---

## Complete Working Example

Here's a complete end-to-end example combining all concepts:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference
from hqq.utils.generation_hf import HFGenerator

# Configuration
model_id = "meta-llama/Meta-Llama-3-8B-Instruct"
device = "cuda:0"
compute_dtype = torch.float16

# 1. Load model and tokenizer
print("Loading model...")
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=compute_dtype,
    attn_implementation="sdpa"
)

# 2. Quantize
print("Quantizing model...")
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    compute_dtype=compute_dtype,
    device=device
)

# 3. Optimize with backend
print("Preparing for inference...")
prepare_for_inference(model, backend="gemlite", verbose=True)

# 4. Create generator
print("Creating generator...")
gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial"
).enable_cuda_graph()

# 5. Generate
print("Generating...")
output = gen.generate(
    "Write a short essay about large language models.",
    print_tokens=True
)
```

**Sources:** [examples/hqq_lib_demo.py:1-61]()

---

## Performance Expectations

With the configuration above (4-bit, group_size=64, axis=1, GemLite backend):

| Model | GPU | Memory | Speed | Quality |
|-------|-----|--------|-------|---------|
| Llama-3-8B | RTX 4090 | ~5 GB | ~158 tok/s | ~99% of FP16 |
| Llama-3-70B | RTX 4090 | ~38 GB | ~40 tok/s | ~99% of FP16 |
| Mistral-7B | RTX 3090 | ~4.5 GB | ~140 tok/s | ~99% of FP16 |

**Note:** Actual performance varies based on sequence length, batch size, and specific hardware.

**Sources:** [Readme.md:24-28](), [Readme.md:153]()

---

## Next Steps

- **Model Management:** For saving/loading options and multi-GPU setup, see [Saving and Loading](#5.2) and [Device Management](#5.3)
- **Inference Optimization:** For advanced compilation techniques, see [Compilation and CUDA Graphs](#6.2)
- **Fine-Tuning:** To add LoRA adapters to quantized models, see [LoRA Integration](#7.1)
- **Framework Integration:** For vLLM or Timm usage, see [vLLM Integration](#4.2) and [Timm Vision Models](#4.3)
- **Backend Details:** For comprehensive backend documentation, see [Backend Reference](#8)

---

# Page: Core Quantization System

# Core Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

The Core Quantization System implements the fundamental quantization algorithms and data structures in HQQ. This system is responsible for converting full-precision weights to low-bit representations and managing the dequantization process during inference.

This page covers the architecture and workflow of the core quantization components. For detailed documentation on specific components:
- For `Quantizer` class and `HQQLinear` module APIs, see [Quantizer and HQQLinear](#3.1)
- For configuration parameters (`nbits`, `group_size`, `axis`, etc.), see [Quantization Configuration](#3.2)
- For bit-packing internals and metadata structures, see [Bit-Packing and Metadata](#3.3)
- For high-level model quantization workflows, see [Quantizing Models](#5.1)
- For backend selection and optimization, see [Backend Selection with prepare_for_inference](#6.1)

## System Overview

The core quantization system consists of three primary components:

1. **`Quantizer`** - Low-level class providing static methods for quantization and dequantization operations
2. **`HQQLinear`** - Neural network module that wraps `torch.nn.Linear` with quantized weights
3. **`BaseQuantizeConfig`** - Configuration dictionary specifying quantization parameters

The system supports 1-8 bit quantization with configurable group sizes and axes, and includes optimization algorithms to minimize quantization error.

Sources: [hqq/core/quantize.py:36-181](), [Readme.md:56-74]()

## Core Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        BaseQuantizeConfig["BaseQuantizeConfig<br/>(hqq_base_quant_config)<br/>nbits, group_size, axis"]
    end
    
    subgraph "Quantizer - Low-Level Operations"
        QuantizeMethod["Quantizer.quantize()<br/>• Calculate scale/zero<br/>• Apply optimization<br/>• Pack bits"]
        DequantizeMethod["Quantizer.dequantize()<br/>• Unpack bits<br/>• Apply scale/zero<br/>• Reshape"]
        UnpackMethod["Quantizer.unpack()<br/>• BitPack operations<br/>• Return raw values"]
        OptimizeWeights["optimize_weights_proximal<br/>• Proximal solver<br/>• Minimize error"]
    end
    
    subgraph "HQQLinear - Neural Network Module"
        HQQLinearClass["HQQLinear(nn.Module)<br/>• W_q: quantized weights<br/>• meta: scale/zero/shape<br/>• bias: optional"]
        QuantizeLayer["HQQLinear.quantize()<br/>Quantize linear layer"]
        DequantizeLayer["HQQLinear.dequantize()<br/>Reconstruct weights"]
        ForwardMethods["Forward Methods<br/>• forward_pytorch<br/>• forward_pytorch_compile<br/>• forward_aten"]
        StateDict["State Management<br/>• state_dict()<br/>• load_state_dict()<br/>• Safetensors compatible"]
    end
    
    subgraph "Backend System"
        BackendEnum["HQQBackend(Enum)<br/>• PYTORCH<br/>• PYTORCH_COMPILE<br/>• ATEN"]
        SetBackend["HQQLinear.set_backend()<br/>Select execution path"]
    end
    
    subgraph "BitPack Module"
        BitPackClass["BitPack<br/>• pack_4bit_u8<br/>• unpack_4bit_u8<br/>• pack_3bit_32<br/>• etc."]
    end
    
    BaseQuantizeConfig --> QuantizeMethod
    QuantizeMethod --> OptimizeWeights
    OptimizeWeights --> QuantizeMethod
    QuantizeMethod --> BitPackClass
    QuantizeMethod -.->|"returns W_q, meta"| HQQLinearClass
    
    HQQLinearClass --> QuantizeLayer
    QuantizeLayer --> QuantizeMethod
    HQQLinearClass --> DequantizeLayer
    DequantizeLayer --> DequantizeMethod
    DequantizeMethod --> UnpackMethod
    UnpackMethod --> BitPackClass
    
    HQQLinearClass --> ForwardMethods
    ForwardMethods --> DequantizeLayer
    HQQLinearClass --> StateDict
    
    BackendEnum --> SetBackend
    SetBackend -.->|"selects"| ForwardMethods
```

**Core Quantization Architecture**

The architecture separates concerns into distinct layers. The `Quantizer` provides stateless operations for converting tensors, while `HQQLinear` manages the quantized state as a neural network module. Configuration flows from `BaseQuantizeConfig` through the quantization process, and the backend system allows runtime selection of execution paths.

Sources: [hqq/core/quantize.py:36-387](), [hqq/core/quantize.py:1076-1155]()

## Quantization Process

The Half-Quadratic Quantization algorithm follows this mathematical process:

```mermaid
flowchart TB
    InputTensor["Input Tensor W<br/>torch.float16/bfloat16<br/>Shape: [out_features, in_features]"]
    
    Reshape["Reshape for Grouping<br/>axis=0: [group_size, -1]<br/>axis=1: [-1, group_size]"]
    
    MinMax["Calculate Min/Max<br/>_min = W.min(axis, keepdim=True)<br/>_max = W.max(axis, keepdim=True)"]
    
    ScaleZero["Compute Scale & Zero<br/>scale = (2^nbits - 1) / (_max - _min)<br/>zero = -_min * scale"]
    
    RoundZero{"round_zero?"}
    RoundZeroOp["zero = round(zero)"]
    
    OptimizeCheck{"optimize?"}
    
    ProximalOpt["optimize_weights_proximal<br/>• Iterative refinement<br/>• Minimize ||W - dequant(quant(W))||<br/>• Update scale/zero"]
    
    Quantize["Quantize<br/>W_q = round(W * scale + zero)<br/>Clamp to [0, 2^nbits - 1]"]
    
    InvertScale["Invert Scale<br/>scale = 1.0 / scale<br/>(for dequantization)"]
    
    PackBits["Pack Bits<br/>BitPack.pack_Xbit_u8(W_q)<br/>Reduce memory footprint"]
    
    ViewAsFloat{"view_as_float?"}
    ViewFloat["W_q = W_q.view(compute_dtype)<br/>Store as float32/float16"]
    
    OutputMeta["Output<br/>W_q: Packed quantized weights<br/>meta: {scale, zero, shape,<br/>nbits, group_size, axis,<br/>packing, view_as_float}"]
    
    InputTensor --> Reshape
    Reshape --> MinMax
    MinMax --> ScaleZero
    ScaleZero --> RoundZero
    RoundZero -->|Yes| RoundZeroOp
    RoundZero -->|No| OptimizeCheck
    RoundZeroOp --> OptimizeCheck
    OptimizeCheck -->|Yes| ProximalOpt
    OptimizeCheck -->|No| Quantize
    ProximalOpt --> Quantize
    Quantize --> InvertScale
    InvertScale --> PackBits
    PackBits --> ViewAsFloat
    ViewAsFloat -->|Yes| ViewFloat
    ViewAsFloat -->|No| OutputMeta
    ViewFloat --> OutputMeta
```

**Quantization Algorithm Flow**

The quantization process converts floating-point weights to low-bit integers using affine quantization: `W_q = round(W * scale + zero)`. The scale and zero parameters are computed per-group to minimize quantization error. Optional optimization via `optimize_weights_proximal` iteratively refines these parameters using a proximal gradient method.

Sources: [hqq/core/quantize.py:76-181](), [hqq/core/optimize.py:199-259]()

## Key Components

### Quantizer Class

The `Quantizer` class is a static utility class that provides low-level quantization operations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `Quantizer.quantize()` | Quantize tensor to low-bit representation | `(W_q: Tensor, meta: dict)` |
| `Quantizer.dequantize()` | Reconstruct tensor from quantized form | `W_r: Tensor` |
| `Quantizer.unpack()` | Unpack bits without dequantization | `W_unpacked: Tensor` |
| `Quantizer.cuda()` | Move quantized data to GPU | `(W_q: Tensor, meta: dict)` |
| `Quantizer.cpu()` | Move quantized data to CPU | `(W_q: Tensor, meta: dict)` |

**Supported Bit-widths**: The `Quantizer.SUPPORTED_BITS` list defines available quantization levels: `[8, 6, 5, 4, 3, 2, 1.58, 1]`. Each bit-width maps to a specific packing scheme defined in `Quantizer.bit_to_packing`.

Sources: [hqq/core/quantize.py:36-249]()

### HQQLinear Module

`HQQLinear` is a `torch.nn.Module` that replaces `torch.nn.Linear` with quantized weights:

```mermaid
graph LR
    subgraph "Initialization"
        LinearLayer["torch.nn.Linear<br/>weight: [out, in]<br/>bias: optional"]
        QuantConfig["quant_config dict<br/>weight_quant_params<br/>scale/zero_quant_params"]
        Init["HQQLinear.__init__()"]
        LinearLayer --> Init
        QuantConfig --> Init
    end
    
    subgraph "Internal State"
        Wq["W_q: nn.Parameter<br/>Packed quantized weights"]
        Meta["meta: dict<br/>scale, zero, shape<br/>nbits, group_size, axis"]
        Bias["bias: Tensor<br/>Optional bias term"]
    end
    
    subgraph "Operations"
        Forward["forward(x)<br/>Backend-specific"]
        Dequant["dequantize()<br/>Returns full-precision"]
        Matmul["matmul(x)<br/>Direct multiplication"]
        Unpack["unpack()<br/>Returns raw values"]
    end
    
    Init --> Wq
    Init --> Meta
    Init --> Bias
    
    Wq --> Forward
    Meta --> Forward
    Bias --> Forward
    
    Wq --> Dequant
    Meta --> Dequant
    
    Dequant --> Matmul
    Wq --> Unpack
```

**HQQLinear Component Structure**

The module stores quantized weights (`W_q`) as `nn.Parameter` and metadata in a dictionary. The `forward()` method dynamically dispatches to backend-specific implementations based on `HQQLinear.backend`.

Sources: [hqq/core/quantize.py:387-610]()

### BaseQuantizeConfig

The `BaseQuantizeConfig` function (aliased as `hqq_base_quant_config`) returns a configuration dictionary:

```python
{
    "weight_quant_params": {
        "nbits": int,           # 1-8 bits
        "channel_wise": bool,   # Always True
        "group_size": int,      # None or divisible by 8
        "optimize": bool,       # Enable proximal optimization
        "round_zero": bool,     # Round zero-point (recommended for 4-bit)
        "axis": int,            # 0 or 1
        "view_as_float": bool   # Store packed as float dtype
    },
    "scale_quant_params": dict or None,  # Deprecated
    "zero_quant_params": dict or None,   # Deprecated
    "offload_meta": bool                  # Deprecated
}
```

**Key Parameters**:
- `nbits`: Determines bit-width (4 recommended for balance)
- `group_size`: Number of elements sharing scale/zero (64 typical)
- `axis`: 0 gives better quality, 1 enables optimized backends
- `optimize`: Uses proximal solver to reduce error (~20 iterations)

Sources: [hqq/core/quantize.py:1076-1155](), [Readme.md:76-80]()

## Dequantization Process

```mermaid
flowchart LR
    subgraph "Input"
        Wq["W_q: Packed weights<br/>uint8/int32/float view"]
        Meta["meta: dict<br/>scale, zero, shape<br/>packing, nbits, axis"]
    end
    
    subgraph "Unpack Stage"
        ViewCheck{"view_as_float?"}
        ViewConvert["W_q = W_q.view(unpack_view_dtype)"]
        UnpackOp["BitPack.unpack_Xbit()<br/>W_r: [flattened, compute_dtype]"]
        Trim3bit["Trim for 3-bit<br/>(padding removal)"]
    end
    
    subgraph "Dequantize Stage"
        ApplyScale["(W_r - zero) * scale"]
        ReshapeOp["Reshape to original shape"]
    end
    
    subgraph "Output"
        Wr["W_r: Dequantized tensor<br/>compute_dtype<br/>Original shape"]
    end
    
    Wq --> ViewCheck
    ViewCheck -->|Yes| ViewConvert
    ViewCheck -->|No| UnpackOp
    ViewConvert --> UnpackOp
    UnpackOp --> Trim3bit
    Trim3bit --> ApplyScale
    Meta --> ApplyScale
    ApplyScale --> ReshapeOp
    ReshapeOp --> Wr
```

**Dequantization Pipeline**

Dequantization reverses the quantization process: unpacking bits, applying the affine transformation `(W_q - zero) * scale`, and reshaping to the original dimensions. The `view_as_float` mode allows packed data to be stored in floating-point format for compatibility with certain operations.

Sources: [hqq/core/quantize.py:183-199]()

## Backend System

`HQQLinear` supports multiple execution backends through the `HQQBackend` enum:

| Backend | Forward Method | Requirements | Use Case |
|---------|---------------|--------------|----------|
| `PYTORCH` | `forward_pytorch` | None | Default, any config |
| `PYTORCH_COMPILE` | `forward_pytorch_compile` | PyTorch 2.0+ | Compiled execution |
| `ATEN` | `forward_aten` | CUDA build, axis=0 | Fast custom kernels |

**Backend Selection**:
```python
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With torch.compile
HQQLinear.set_backend(HQQBackend.ATEN)             # Custom CUDA kernels
```

The backend is set as a class-level attribute and affects all `HQQLinear` instances. Each backend implements the same forward pass but with different execution strategies.

**ATEN Backend**: The ATEN backend uses custom CUDA kernels defined in `hqq_aten` for faster dequantization. It calls `hqq_aten_dequantize()` which is registered as a custom PyTorch operator. This backend only supports `axis=0` quantization.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512](), [hqq/core/quantize.py:904-1073]()

## Forward Pass Variants

```mermaid
graph TB
    subgraph "Training Mode - Backpropagation"
        TrainFwd["forward_pytorch_backprop<br/>HQQMatmulNoCacheMul.apply"]
        TrainFwdCompile["forward_pytorch_backprop_compile<br/>Compiled version"]
        TrainCache["forward_aten_backprop<br/>HQQMatmulNoCacheDeq.apply"]
    end
    
    subgraph "Inference Mode - No Gradients"
        InfPytorch["forward_pytorch<br/>torch.matmul(x, W.t())"]
        InfPytorchCompile["forward_pytorch_compile<br/>@torch.compile()"]
        InfAten["forward_aten<br/>dequantize_aten()"]
    end
    
    subgraph "Custom Autograd Functions"
        NoCache["HQQMatmulNoCacheMul<br/>• forward: matmul(x, matmul)<br/>• backward: grad via matmul"]
        NoCacheDeq["HQQMatmulNoCacheDeq<br/>• forward: matmul(x, dequantize())<br/>• backward: grad via dequantize"]
    end
    
    TrainFwd --> NoCache
    TrainFwdCompile --> NoCache
    TrainCache --> NoCacheDeq
```

**Forward Pass Architecture**

HQQ provides separate forward methods for training (with backpropagation) and inference. The training methods use custom `torch.autograd.Function` classes to avoid storing quantized weights in the computation graph. For inference, simpler implementations directly compute `matmul(x, dequantize().t())`.

Sources: [hqq/core/quantize.py:288-382](), [hqq/core/quantize.py:888-1073]()

## State Dictionary and Serialization

`HQQLinear` implements PyTorch's state dict protocol for serialization:

**State Dict Contents**:
- `W_q`: Quantized weights (as `nn.Parameter`)
- `bias`: Optional bias term
- `nbits`, `group_size`, `shape`, `axis`: Quantization metadata
- `scale`, `zero`: Dequantization parameters
- `packing`, `unpack_view_dtype`, `view_as_float`: Packing information
- `channel_wise`, `optimize`, `round_zero`: Quantization config flags
- `compute_dtype`: Target dtype for operations
- `encoded_state_dict`: Flag for safetensors compatibility

**Encoding for Safetensors**: When `encoded_state_dict=True`, the state dict encodes non-tensor types (e.g., `torch.dtype`, `int`, `bool`) as strings or tensors using `encode_safetensor_type()`. This ensures compatibility with the safetensors format which only supports tensor values.

Sources: [hqq/core/quantize.py:617-681](), [hqq/core/quantize.py:708-787]()

## Quantization Metadata Structure

The `meta` dictionary returned by `Quantizer.quantize()` contains:

| Key | Type | Description |
|-----|------|-------------|
| `scale` | `Tensor` | Dequantization scale (inverted) |
| `zero` | `Tensor` | Zero-point offset |
| `shape` | `torch.Size` | Original tensor shape |
| `nbits` | `int` | Number of bits (1-8) |
| `group_size` | `int` | Elements per quantization group |
| `axis` | `int` | Grouping axis (0 or 1) |
| `packing` | `str` | Packing scheme (e.g., "4bit_u8") |
| `unpack_view_dtype` | `torch.dtype` | Dtype for unpacking (uint8/int32) |
| `view_as_float` | `bool` | Whether packed as float |
| `compute_dtype` | `torch.dtype` | Target compute dtype |
| `quant_zero` | `bool` | Whether zero is quantized (deprecated) |
| `quant_scale` | `bool` | Whether scale is quantized (deprecated) |

The metadata is sufficient to fully reconstruct the original tensor shape and perform dequantization.

Sources: [hqq/core/quantize.py:15-32](), [hqq/core/quantize.py:153-164]()

## Integration with Model Management

The core quantization system integrates with higher-level model management through:

1. **Layer Replacement**: The `BasePatch` system identifies and replaces `torch.nn.Linear` layers with `HQQLinear` instances
2. **State Management**: `HQQLinear.state_dict()` and `load_state_dict()` enable model serialization
3. **Device Management**: `HQQLinear.cuda()` handles GPU transfers with proper metadata handling
4. **Backend Optimization**: `prepare_for_inference()` patches models to use optimized backends

For complete model quantization workflows, see [Quantizing Models](#5.1). For backend optimization, see [Backend Selection with prepare_for_inference](#6.1).

Sources: [hqq/core/quantize.py:387-610](), [hqq/core/quantize.py:515-583]()

---

# Page: Quantizer and HQQLinear

# Quantizer and HQQLinear

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This document covers the two fundamental classes that implement the core quantization mechanics in HQQ: the `Quantizer` class and the `HQQLinear` module. The `Quantizer` class provides low-level quantization and dequantization operations that convert between full-precision and bit-packed representations. The `HQQLinear` module wraps PyTorch `nn.Linear` layers to store and compute with quantized weights during inference.

For information about quantization configuration parameters (`nbits`, `group_size`, `axis`, etc.), see [Quantization Configuration](#3.2). For details on how quantized weights are bit-packed and stored, see [Bit-Packing and Metadata](#3.3). For backend selection and optimization, see [Backend Selection with prepare_for_inference](#6.1).

**Sources:** [hqq/core/quantize.py:1-1156]()

---

## System Architecture Overview

The quantization system consists of two main components working together:

```mermaid
graph TB
    subgraph "Low-Level Quantization"
        Quantizer["Quantizer<br/>(Static methods)"]
        BitPack["BitPack<br/>(Bit packing utilities)"]
        Optimize["optimize_weights_proximal<br/>(Weight optimization)"]
    end
    
    subgraph "Quantized Linear Layer"
        HQQLinear["HQQLinear<br/>(nn.Module)"]
        W_q["W_q: Tensor<br/>(Packed quantized weights)"]
        Meta["meta: dict<br/>(scale, zero, shape, etc.)"]
        Bias["bias: Tensor<br/>(Optional)"]
    end
    
    subgraph "Backend Execution"
        HQQBackend["HQQBackend enum<br/>(PYTORCH, ATEN, etc.)"]
        Forward["forward_*() methods<br/>(Multiple implementations)"]
    end
    
    subgraph "Input"
        LinearLayer["nn.Linear<br/>(Full precision)"]
        QuantConfig["quant_config: dict<br/>(nbits, group_size, etc.)"]
    end
    
    LinearLayer --> HQQLinear
    QuantConfig --> HQQLinear
    
    HQQLinear --> Quantizer
    Quantizer --> BitPack
    Quantizer --> Optimize
    
    Quantizer -->|"quantize()"| W_q
    Quantizer -->|"returns"| Meta
    
    W_q --> HQQLinear
    Meta --> HQQLinear
    Bias --> HQQLinear
    
    HQQLinear --> HQQBackend
    HQQBackend --> Forward
    
    Forward -->|"dequantize"| Quantizer
```

**Sources:** [hqq/core/quantize.py:36-249](), [hqq/core/quantize.py:387-1074]()

---

## Quantizer Class

### Overview

The `Quantizer` class is a collection of static methods that perform low-level quantization operations. It does not maintain state and operates purely as a functional API. The class handles the mathematical operations for converting floating-point tensors to low-bit integer representations and back.

**Key Responsibilities:**
- Quantize full-precision tensors to integer representations
- Dequantize integer tensors back to floating-point
- Pack/unpack bits for efficient storage
- Manage quantization metadata (scale, zero-point, etc.)

**Sources:** [hqq/core/quantize.py:36-249]()

### Supported Bit Widths and Packing Schemes

The `Quantizer` supports multiple bit widths with corresponding packing strategies:

| Bit Width | Packing Scheme | Storage Dtype | Use Case |
|-----------|----------------|---------------|----------|
| 8-bit | `8bit_u8` | `uint8` | High precision, minimal compression |
| 6-bit | `8bit_u8` | `uint8` | Not yet optimized (TODO) |
| 5-bit | `8bit_u8` | `uint8` | Not yet optimized (TODO) |
| 4-bit | `4bit_u8` | `uint8` | Most common, balanced trade-off |
| 3-bit | `3bit_32` | `int32` | Aggressive compression |
| 2-bit | `2bit_u8` | `uint8` | Very aggressive compression |
| 1.58-bit | `2bit_u8` | `uint8` | Special case (TODO optimization) |
| 1-bit | `1bit_u8` | `uint8` | Binary weights |

**Sources:** [hqq/core/quantize.py:37-73]()

### Quantization Method

The `Quantizer.quantize()` method converts a full-precision tensor to a quantized representation:

```mermaid
flowchart TB
    Input["Input Tensor W<br/>(float16/float32)"]
    
    Reshape["Reshape for Grouping<br/>Based on group_size, axis"]
    
    MinMax["Compute Min/Max<br/>Per channel or group"]
    
    Scale["Calculate Scale & Zero<br/>scale = (2^nbits - 1) / (max - min)<br/>zero = -min * scale"]
    
    RoundZero{"round_zero<br/>enabled?"}
    
    Optimize{"optimize<br/>enabled?"}
    
    OptWeights["optimize_weights_proximal()<br/>Iterative refinement"]
    
    DirectQuant["Direct Quantization<br/>W_q = round(W * scale + zero)"]
    
    InvertScale["Invert Scale<br/>scale = 1.0 / scale"]
    
    BitPack{"bitpack<br/>enabled?"}
    
    Pack["Pack Bits<br/>BitPack.pack_*()"]
    
    ViewFloat{"view_as_float<br/>enabled?"}
    
    ViewConvert["View as compute_dtype<br/>W_q.view(compute_dtype)"]
    
    Output["Return W_q, meta<br/>meta contains scale, zero, shape, etc."]
    
    Input --> Reshape
    Reshape --> MinMax
    MinMax --> Scale
    Scale --> RoundZero
    
    RoundZero -->|Yes| OptimizeCheck["zero = round(zero)"]
    RoundZero -->|No| OptimizeCheck
    OptimizeCheck --> Optimize
    
    Optimize -->|Yes| OptWeights
    Optimize -->|No| DirectQuant
    
    OptWeights --> InvertScale
    DirectQuant --> InvertScale
    
    InvertScale --> BitPack
    
    BitPack -->|Yes| Pack
    BitPack -->|No| NoPack["Keep as tensor dtype"]
    
    Pack --> ViewFloat
    NoPack --> Output
    
    ViewFloat -->|Yes| ViewConvert
    ViewFloat -->|No| Output
    
    ViewConvert --> Output
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tensor` | `Tensor` | Input weight tensor to quantize |
| `nbits` | `float` | Number of bits (1, 2, 3, 4, 5, 6, 8, 1.58) |
| `channel_wise` | `bool` | Per-channel quantization (default: True) |
| `group_size` | `int` | Group size for grouped quantization (default: 64) |
| `optimize` | `bool` | Use iterative optimization (default: True) |
| `round_zero` | `bool` | Round zero-point to integer (default: False) |
| `axis` | `int` | Quantization axis: 0 or 1 (default: 0) |
| `bitpack` | `bool` | Pack bits for storage efficiency (default: True) |
| `compute_dtype` | `dtype` | Dtype for computation (default: None) |
| `view_as_float` | `bool` | Store packed weights as float view (default: False) |

**Quantization Formula:**

The quantization follows this mathematical process:
1. Calculate scale: `scale = (2^nbits - 1) / (max - min)`
2. Calculate zero-point: `zero = -min * scale`
3. Quantize: `W_q = round(W * scale + zero).clamp(0, 2^nbits - 1)`
4. For dequantization: Store `scale = 1.0 / scale` (inverted)

**Sources:** [hqq/core/quantize.py:76-180]()

### Dequantization Method

The `Quantizer.dequantize()` method reconstructs the full-precision tensor:

```mermaid
flowchart LR
    Input["W_q (packed)<br/>meta dict"]
    
    CheckPacking{"meta['packing']<br/>exists?"}
    
    CheckFloat{"meta['view_as_float']<br/>= True?"}
    
    ViewConvert["W_q.view(unpack_view_dtype)"]
    
    Unpack["BitPack.unpack_*()<br/>Returns unpacked integer tensor"]
    
    Trim3bit{"nbits == 3?"}
    
    TrimTensor["Trim to correct size"]
    
    Dequant["Dequantize<br/>W_r = (W_q - zero) * scale"]
    
    Reshape["Reshape to original shape"]
    
    Output["Return W_r<br/>(compute_dtype)"]
    
    Input --> CheckPacking
    
    CheckPacking -->|Yes| CheckFloat
    CheckPacking -->|No| DirectConvert["W_q.to(compute_dtype)"]
    
    CheckFloat -->|Yes| ViewConvert
    CheckFloat -->|No| Unpack
    
    ViewConvert --> Unpack
    
    Unpack --> Trim3bit
    
    Trim3bit -->|Yes| TrimTensor
    Trim3bit -->|No| Dequant
    
    TrimTensor --> Dequant
    DirectConvert --> Dequant
    
    Dequant --> Reshape
    Reshape --> Output
```

**Dequantization Formula:**

`W_reconstructed = (W_q - zero) * scale`

Note that `scale` stored in metadata is already inverted during quantization (line 154 in quantize method).

**Sources:** [hqq/core/quantize.py:183-199]()

### Weight Optimization

When `optimize=True`, the quantizer uses the `optimize_weights_proximal()` function to iteratively refine the scale and zero-point parameters to minimize reconstruction error. This uses a proximal solver that minimizes `||W - dequantize(quantize(W))||_p^p` where `p < 1` (typically `p = 0.7`).

The optimization process:
1. Start with initial scale/zero from min/max calculation
2. Iteratively update zero-point using a shrinking operator
3. Early stopping when error stops decreasing
4. Typical iterations: 20 (can be configured for slower but better quality)

**Sources:** [hqq/core/quantize.py:136-148](), [hqq/core/optimize.py:199-259]()

---

## HQQLinear Module

### Overview

`HQQLinear` is a PyTorch `nn.Module` that replaces `nn.Linear` layers with quantized equivalents. It stores weights in quantized form and dequantizes them on-the-fly during forward passes. This reduces memory usage while maintaining the PyTorch module interface.

**Key Components:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `W_q` | `Parameter` | Packed quantized weights |
| `meta` | `dict` | Quantization metadata (scale, zero, shape, etc.) |
| `bias` | `Tensor` | Original bias (unquantized) |
| `in_features` | `int` | Input dimension |
| `out_features` | `int` | Output dimension |
| `compute_dtype` | `dtype` | Dtype for computation (float16/bfloat16/float32) |
| `device` | `str` | Device placement ("cuda" or "cpu") |
| `quant_config` | `dict` | Quantization configuration used |

**Sources:** [hqq/core/quantize.py:387-426]()

### Initialization and Quantization

```mermaid
flowchart TB
    Input["nn.Linear layer<br/>quant_config dict"]
    
    Init["HQQLinear.__init__()<br/>Store config, set backend"]
    
    InitCheck{"initialize<br/>= True?"}
    
    Initialize["HQQLinear.initialize()"]
    
    ConfigCheck["Check/adjust group_size<br/>Handle None case"]
    
    Quantize["HQQLinear.quantize()<br/>Calls Quantizer.quantize()"]
    
    StoreBias["Store bias<br/>Convert to compute_dtype"]
    
    CleanUp["Delete original layer<br/>if del_orig=True"]
    
    ToCuda["HQQLinear.cuda()<br/>Move to GPU"]
    
    SetReady["Set ready=True"]
    
    Output["Initialized HQQLinear<br/>Ready for inference"]
    
    Input --> Init
    Init --> InitCheck
    
    InitCheck -->|Yes| Initialize
    InitCheck -->|No| Output
    
    Initialize --> ConfigCheck
    ConfigCheck --> Quantize
    Quantize --> StoreBias
    StoreBias --> CleanUp
    CleanUp --> ToCuda
    ToCuda --> SetReady
    SetReady --> Output
```

**Initialization Example:**

```python
# From code
linear_layer = nn.Linear(4096, 4096, bias=True)
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
hqq_layer = HQQLinear(
    linear_layer, 
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device="cuda",
    del_orig=True  # Delete original to save memory
)
```

**Sources:** [hqq/core/quantize.py:391-463](), [hqq/core/quantize.py:789-833]()

### Backend System

`HQQLinear` supports multiple backend implementations for the forward pass, controlled by the `HQQBackend` enum:

```mermaid
graph TB
    subgraph "Backend Enum"
        HQQBackend["HQQBackend"]
        
        PYTORCH["PYTORCH<br/>forward_pytorch_backprop"]
        PYTORCH_COMPILE["PYTORCH_COMPILE<br/>forward_pytorch_backprop_compile"]
        ATEN["ATEN<br/>forward_aten_backprop"]
        
        PYTORCH_FORWARD["PYTORCH_FORWARD<br/>forward_pytorch"]
        PYTORCH_FORWARD_COMPILE["PYTORCH_FORWARD_COMPILE<br/>forward_pytorch_compile"]
        ATEN_FORWARD["ATEN_FORWARD<br/>forward_aten"]
    end
    
    subgraph "Forward Methods"
        FwdPyTorch["forward_pytorch()<br/>Pure PyTorch<br/>Any config"]
        
        FwdPyTorchCompile["forward_pytorch_compile()<br/>torch.compile enabled<br/>Any config"]
        
        FwdAten["forward_aten()<br/>Custom CUDA kernel<br/>axis=0 only"]
        
        FwdBackprop["forward_*_backprop()<br/>With gradient support<br/>HQQMatmul* autograd"]
    end
    
    subgraph "Requirements"
        ReqPyTorch["✓ Always available<br/>✓ CPU/GPU<br/>✓ All axes"]
        
        ReqCompile["✓ PyTorch 2.0+<br/>✓ CPU/GPU<br/>✓ All axes"]
        
        ReqAten["✓ hqq_aten library<br/>✓ GPU only<br/>✓ axis=0 only"]
    end
    
    PYTORCH --> FwdPyTorch
    PYTORCH_COMPILE --> FwdPyTorchCompile
    ATEN --> FwdAten
    
    PYTORCH_FORWARD --> FwdPyTorch
    PYTORCH_FORWARD_COMPILE --> FwdPyTorchCompile
    ATEN_FORWARD --> FwdAten
    
    FwdPyTorch --> ReqPyTorch
    FwdPyTorchCompile --> ReqCompile
    FwdAten --> ReqAten
```

**Backend Selection:**

```python
# Set backend globally
HQQLinear.set_backend(HQQBackend.PYTORCH)  # Default
HQQLinear.set_backend(HQQBackend.ATEN)     # Custom CUDA kernel
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With compilation
```

**Available Backends:**

| Backend | Method Name | Requirements | Supports Backprop | Axis Support |
|---------|-------------|--------------|-------------------|--------------|
| `PYTORCH` | `forward_pytorch_backprop` | None | Yes (via autograd) | 0, 1 |
| `PYTORCH_COMPILE` | `forward_pytorch_backprop_compile` | PyTorch 2.0+ | Yes (via autograd) | 0, 1 |
| `ATEN` | `forward_aten_backprop` | hqq_aten library | Yes (via autograd) | 0 only |
| `PYTORCH_FORWARD` | `forward_pytorch` | None | No | 0, 1 |
| `PYTORCH_FORWARD_COMPILE` | `forward_pytorch_compile` | PyTorch 2.0+ | No | 0, 1 |
| `ATEN_FORWARD` | `forward_aten` | hqq_aten library | No | 0 only |

**Sources:** [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512]()

### Forward Pass Implementations

#### PyTorch Backend

The pure PyTorch implementation works with any configuration:

```mermaid
flowchart LR
    Input["x: Tensor<br/>(batch, seq, in_features)"]
    
    Dequant["self.dequantize()<br/>Convert W_q to float"]
    
    Transpose["Transpose<br/>W.t()"]
    
    Matmul["torch.matmul(x, W.t())"]
    
    AddBias{"bias<br/>exists?"}
    
    BiasAdd["out += bias"]
    
    Output["out: Tensor<br/>(batch, seq, out_features)"]
    
    Input --> Dequant
    Dequant --> Transpose
    Transpose --> Matmul
    Matmul --> AddBias
    
    AddBias -->|Yes| BiasAdd
    AddBias -->|No| Output
    
    BiasAdd --> Output
```

**Implementation:**

```python
def forward_pytorch(self, x: Tensor) -> Tensor:
    out = torch.matmul(x, self.dequantize().t())
    if self.bias is not None:
        out += self.bias
    return out
```

**Sources:** [hqq/core/quantize.py:894-898]()

#### ATEN Backend

The ATEN backend uses custom CUDA kernels for faster dequantization (axis=0 only):

```mermaid
flowchart LR
    Input["x: Tensor"]
    
    CheckAxis{"meta['axis']<br/>== 0?"}
    
    LoadMeta["Load zero_scale<br/>to GPU if offloaded"]
    
    DequantZeroScale{"Dequantize<br/>zero_q/scale_q?"}
    
    DequantParams["Dequantize using<br/>hqq_aten.dequantize()"]
    
    DequantMain["hqq_aten_dequantize(W_q)<br/>Custom CUDA kernel"]
    
    Matmul["torch.matmul(x, W.t())"]
    
    AddBias{"bias<br/>exists?"}
    
    BiasAdd["out += bias"]
    
    Output["out: Tensor"]
    
    Error["Raise Error<br/>axis=0 required"]
    
    Input --> CheckAxis
    
    CheckAxis -->|Yes| LoadMeta
    CheckAxis -->|No| Error
    
    LoadMeta --> DequantZeroScale
    
    DequantZeroScale -->|Yes| DequantParams
    DequantZeroScale -->|No| DequantMain
    
    DequantParams --> DequantMain
    
    DequantMain --> Matmul
    Matmul --> AddBias
    
    AddBias -->|Yes| BiasAdd
    AddBias -->|No| Output
    
    BiasAdd --> Output
```

**Custom CUDA Operation:**

The ATEN backend registers a custom operation:

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(
    W_q: Tensor, 
    scale: Tensor, 
    zero: Tensor, 
    N: int, K: int, 
    group_size: int, 
    nbits: int, 
    axis: int, 
    packing: str
) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, nbits, axis, packing)
```

**Sources:** [hqq/core/quantize.py:252-267](), [hqq/core/quantize.py:908-976](), [hqq/core/quantize.py:1043-1049]()

#### Autograd Support

For training/fine-tuning, backpropagation-enabled forwards use custom autograd functions:

| Autograd Class | Caching | Use Case |
|----------------|---------|----------|
| `HQQMatmulNoCacheDeq` | No | Less memory, slower |
| `HQQMatmulNoCacheMul` | No | Less memory, slower |
| `HQQMatmulCachedDeq` | Yes | More memory, faster |

These classes implement `forward()` and `backward()` methods to compute gradients for inputs while keeping quantized weights frozen.

**Sources:** [hqq/core/quantize.py:289-382]()

### State Dictionary and Serialization

`HQQLinear` provides custom state dict handling for serialization:

```mermaid
flowchart TB
    subgraph "State Dict Keys"
        Core["Core Data:<br/>W_q, scale, zero, bias"]
        Config["Quant Config:<br/>nbits, group_size, axis, etc."]
        Meta["Metadata Flags:<br/>encoded_state_dict, offload_meta"]
    end
    
    subgraph "Serialization Path"
        StateDict["state_dict()"]
        
        EncodingCheck{"encoded_state_dict<br/>= True?"}
        
        Encode["encode_safetensor_type()<br/>Convert types for safetensors"]
        
        NoEncode["Keep raw types"]
        
        Save["Save to file:<br/>- safetensors<br/>- torch save"]
    end
    
    subgraph "Deserialization Path"
        Load["Load from file"]
        
        DecodeCheck{"encoded_state_dict<br/>in state?"}
        
        Decode["decode_safetensor_type()<br/>Convert back to tensor types"]
        
        NoDecode["Use raw types"]
        
        LoadStateDict["load_state_dict()"]
        
        Restore["Restore W_q, meta, bias"]
    end
    
    Core --> StateDict
    Config --> StateDict
    Meta --> StateDict
    
    StateDict --> EncodingCheck
    
    EncodingCheck -->|Yes| Encode
    EncodingCheck -->|No| NoEncode
    
    Encode --> Save
    NoEncode --> Save
    
    Save --> Load
    
    Load --> DecodeCheck
    
    DecodeCheck -->|Yes| Decode
    DecodeCheck -->|No| NoDecode
    
    Decode --> LoadStateDict
    NoDecode --> LoadStateDict
    
    LoadStateDict --> Restore
```

**State Dict Contents:**

The state dict includes:
- `W_q`: Quantized weights (packed)
- `scale`, `zero`: Quantization parameters
- `shape`: Original tensor shape
- `nbits`, `group_size`, `axis`: Quantization config
- `packing`, `unpack_view_dtype`, `view_as_float`: Packing info
- `bias`: Optional bias tensor
- `compute_dtype`: Computation dtype
- `encoded_state_dict`: Flag indicating encoding used
- `stores_quant_config`: Flag indicating config is stored

**Encoding for Safetensors:**

When `encoded_state_dict=True` (default), types are encoded for safetensors compatibility:
- `torch.dtype` → string representation
- `bool` → string "True"/"False"
- `int` → string representation
- Allows saving to safetensors format

**Sources:** [hqq/core/quantize.py:617-680](), [hqq/core/quantize.py:683-788]()

---

## Metadata Structure

The `meta` dictionary contains all information needed for dequantization:

| Key | Type | Description |
|-----|------|-------------|
| `scale` | `Tensor` | Scaling factors (inverted for dequant) |
| `zero` | `Tensor` | Zero-point values |
| `shape` | `torch.Size` | Original weight shape (out_features, in_features) |
| `nbits` | `int` | Number of bits used |
| `group_size` | `int` | Grouping size for quantization |
| `axis` | `int` | Quantization axis (0 or 1) |
| `packing` | `str` | Packing scheme name (e.g., "4bit_u8") |
| `unpack_view_dtype` | `dtype` | Dtype for unpacking view |
| `view_as_float` | `bool` | Whether W_q stored as float view |
| `compute_dtype` | `dtype` | Dtype for computation |
| `quant_scale` | `bool` | Whether scale is quantized |
| `quant_zero` | `bool` | Whether zero is quantized |
| `channel_wise` | `bool` | Whether quantization is per-channel |
| `optimize` | `bool` | Whether optimization was used |
| `round_zero` | `bool` | Whether zero was rounded |

When `quant_scale=True` or `quant_zero=True`, additional entries exist:
- `scale_q`, `meta_scale`: Quantized scale and its metadata
- `zero_q`, `meta_zero`: Quantized zero and its metadata

When `offload_meta=True`:
- `zero_scale`: Packed tensor of zero and scale for CPU storage

**Sources:** [hqq/core/quantize.py:15-32](), [hqq/core/quantize.py:155-164]()

---

## Complete Workflow Example

```mermaid
sequenceDiagram
    participant User
    participant HQQLinear
    participant Quantizer
    participant BitPack
    
    User->>HQQLinear: __init__(nn.Linear, quant_config)
    HQQLinear->>HQQLinear: initialize()
    HQQLinear->>Quantizer: quantize(weight, **config)
    
    Quantizer->>Quantizer: Compute scale, zero
    Quantizer->>Quantizer: optimize_weights_proximal()
    Quantizer->>Quantizer: Invert scale
    
    Quantizer->>BitPack: pack_4bit_u8(W_q)
    BitPack-->>Quantizer: Packed tensor
    
    Quantizer-->>HQQLinear: W_q, meta
    HQQLinear->>HQQLinear: Store W_q, meta, bias
    HQQLinear->>HQQLinear: cuda(device)
    HQQLinear-->>User: Initialized layer
    
    Note over User,HQQLinear: Inference Phase
    
    User->>HQQLinear: forward(x)
    HQQLinear->>HQQLinear: dequantize()
    
    alt ATEN Backend
        HQQLinear->>Quantizer: hqq_aten_dequantize(W_q, meta)
    else PyTorch Backend
        HQQLinear->>BitPack: unpack_4bit_u8(W_q)
        BitPack-->>HQQLinear: Unpacked W_q
        HQQLinear->>Quantizer: (W_q - zero) * scale
    end
    
    Quantizer-->>HQQLinear: W_reconstructed
    HQQLinear->>HQQLinear: matmul(x, W.t())
    HQQLinear->>HQQLinear: Add bias
    HQQLinear-->>User: Output
```

**Sources:** [hqq/core/quantize.py:391-463](), [hqq/core/quantize.py:789-833](), [hqq/core/quantize.py:844-878]()

---

## Device Management

`HQQLinear` provides custom device management:

**Moving to GPU:**

```python
# HQQLinear.cuda(device)
hqq_layer.cuda("cuda:0")
```

This method:
1. Moves `W_q` to GPU
2. Moves `scale`, `zero` to GPU (or keeps on CPU if `offload_meta=True`)
3. Moves `bias` to GPU
4. Converts `W_q` to `nn.Parameter` for PyTorch compatibility
5. Sets `in_gpu=True` flag

**Metadata Offloading:**

When `offload_meta=True`, the `zero` and `scale` tensors are:
1. Packed together into `zero_scale` tensor
2. Kept on CPU with pinned memory
3. Transferred to GPU on-demand during forward pass
4. Reduces GPU memory at the cost of PCIe transfer time

**Sources:** [hqq/core/quantize.py:515-583]()

---

## Utility Methods

### from_weights()

Create an `HQQLinear` directly from weight and bias tensors:

```python
hqq_layer = HQQLinear.from_weights(
    weight=weight_tensor,
    bias=bias_tensor,
    quant_config=config,
    compute_dtype=torch.float16,
    device="cuda"
)
```

**Sources:** [hqq/core/quantize.py:465-487]()

### unpack()

Unpack quantized weights without dequantizing:

```python
# Get unpacked integer tensor
W_unpacked = hqq_layer.unpack(reshape=False, dtype=torch.float16)

# Get reshaped to original shape
W_reshaped = hqq_layer.unpack(reshape=True, dtype=torch.float16)
```

**Sources:** [hqq/core/quantize.py:835-842]()

### matmul()

Direct matrix multiplication with dequantized weights:

```python
# Custom matmul
output = hqq_layer.matmul(x, transpose=True)

# Compiled version
output = hqq_layer.matmul_compile(x, transpose=True)
```

**Sources:** [hqq/core/quantize.py:880-886]()

---

## Testing and Validation

The test suite validates quantization correctness across different configurations:

**Test Coverage:**

| Test | Purpose |
|------|---------|
| `test_quantizer` | Verify quantize/dequantize roundtrip |
| `test_quantizer_cuda` | CUDA device handling |
| `test_floatview_bitpacking` | Float view storage correctness |
| `test_hqq_linear` | HQQLinear with various configs |
| `test_hqq_linear_forward` | Forward pass correctness |
| `test_save_and_load_model` | Serialization |
| `test_create_and_load_custom_model_with_hqqlinear_from_state_dict` | State dict loading |

**Example Test Pattern:**

```python
# Quantize with different settings
W_q1, meta1 = Quantizer.quantize(w, nbits=4, view_as_float=False)
W_q2, meta2 = Quantizer.quantize(w, nbits=4, view_as_float=True)

# Dequantize
w_dq1 = Quantizer.dequantize(W_q1, meta1)
w_dq2 = Quantizer.dequantize(W_q2, meta2)

# Verify identical results
assert torch.equal(
    torch.norm(w - w_dq1, p=0.7),
    torch.norm(w - w_dq2, p=0.7)
)
```

**Sources:** [tests/test_quantize.py:1-221]()

---

## Performance Considerations

### Memory Efficiency

Quantization reduces memory footprint:
- 8-bit: ~50% reduction (1 byte per weight)
- 4-bit: ~75% reduction (0.5 bytes per weight)
- 2-bit: ~87.5% reduction (0.25 bytes per weight)

Additional metadata overhead:
- `scale`: One float per group (typically 64 elements)
- `zero`: One float per group
- Example: 4096×4096 matrix, 64 group_size = ~256KB metadata

### Compute Overhead

The dequantization overhead depends on backend:
- **PyTorch**: Moderate overhead, works everywhere
- **ATEN**: Minimal overhead with custom CUDA kernel (axis=0 only)
- **TorchAO/BitBlas/GemLite**: Near-zero overhead with fused kernels (see [Backend Selection](#6.1))

For inference-only scenarios, use non-backprop forward methods (`PYTORCH_FORWARD`, `ATEN_FORWARD`) to avoid autograd overhead.

### Optimization Impact

The `optimize=True` flag:
- Adds ~50-100ms per layer during quantization
- Reduces reconstruction error by ~10-30%
- Recommended for final deployment models
- Can be disabled for faster experimentation

**Sources:** [hqq/core/quantize.py:136-148](), [hqq/core/optimize.py:199-259]()

---

# Page: Quantization Configuration

# Quantization Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This page documents the quantization configuration system in HQQ, specifically the `BaseQuantizeConfig` function and its parameters. It covers all configuration options for controlling how weights are quantized, including bit precision, grouping strategies, optimization settings, and backend compatibility constraints.

For information about the low-level quantization algorithms that use these configurations, see [Quantizer and HQQLinear](#3.1). For details on how to apply configurations when quantizing models, see [Quantizing Models](#5.1). For framework-specific configuration interfaces (like `HqqConfig` in HuggingFace), see [HuggingFace Transformers](#4.1).

---

## Configuration System Overview

The quantization configuration system in HQQ is built around the `BaseQuantizeConfig` function, which creates a dictionary containing all parameters needed to quantize a layer. This configuration is passed to `HQQLinear` during initialization or to model quantization functions.

```mermaid
graph TB
    subgraph "Configuration Creation"
        USER["User Code"]
        BASE_FUNC["BaseQuantizeConfig()<br/>hqq_base_quant_config()"]
        CONFIG_DICT["Configuration Dictionary"]
    end
    
    subgraph "Configuration Structure"
        WEIGHT_PARAMS["weight_quant_params<br/>nbits, group_size, axis<br/>channel_wise, optimize<br/>round_zero, view_as_float"]
        SCALE_PARAMS["scale_quant_params<br/>(deprecated)"]
        ZERO_PARAMS["zero_quant_params<br/>(deprecated)"]
        OFFLOAD["offload_meta<br/>(deprecated)"]
    end
    
    subgraph "Consumption"
        HQQLINEAR["HQQLinear.__init__()"]
        QUANTIZER["Quantizer.quantize()"]
        AUTO_HQQ["AutoHQQHFModel.quantize_model()"]
    end
    
    USER --> BASE_FUNC
    BASE_FUNC --> CONFIG_DICT
    
    CONFIG_DICT --> WEIGHT_PARAMS
    CONFIG_DICT --> SCALE_PARAMS
    CONFIG_DICT --> ZERO_PARAMS
    CONFIG_DICT --> OFFLOAD
    
    CONFIG_DICT --> HQQLINEAR
    CONFIG_DICT --> AUTO_HQQ
    HQQLINEAR --> QUANTIZER
    AUTO_HQQ --> HQQLINEAR
    
    WEIGHT_PARAMS -.->|"**kwargs"| QUANTIZER
```

**Sources:** [hqq/core/quantize.py:1076-1156](), [hqq/core/quantize.py:391-427]()

---

## BaseQuantizeConfig Function

The `BaseQuantizeConfig` function (alias for `hqq_base_quant_config`) is the primary interface for creating quantization configurations.

```python
# Located at hqq/core/quantize.py:1155
BaseQuantizeConfig = hqq_base_quant_config
```

### Function Signature

```python
def hqq_base_quant_config(
    nbits: int = 4,
    group_size: int = 64,
    quant_zero: bool = False,      # Deprecated
    quant_scale: bool = False,     # Deprecated
    offload_meta: bool = False,    # Deprecated
    view_as_float: bool = False,
    axis: int = 1,
) -> dict
```

### Return Structure

The function returns a dictionary with the following structure:

```mermaid
graph LR
    CONFIG["Configuration Dict"]
    
    WEIGHT["weight_quant_params"]
    W_NBITS["nbits: int"]
    W_CHAN["channel_wise: bool"]
    W_GROUP["group_size: int"]
    W_OPT["optimize: bool"]
    W_ROUND["round_zero: bool"]
    W_AXIS["axis: int"]
    W_VIEW["view_as_float: bool"]
    
    SCALE["scale_quant_params"]
    ZERO["zero_quant_params"]
    OFFLOAD["offload_meta"]
    
    CONFIG --> WEIGHT
    CONFIG --> SCALE
    CONFIG --> ZERO
    CONFIG --> OFFLOAD
    
    WEIGHT --> W_NBITS
    WEIGHT --> W_CHAN
    WEIGHT --> W_GROUP
    WEIGHT --> W_OPT
    WEIGHT --> W_ROUND
    WEIGHT --> W_AXIS
    WEIGHT --> W_VIEW
```

**Sources:** [hqq/core/quantize.py:1076-1151]()

---

## Core Weight Quantization Parameters

### nbits: Bit Precision

Controls the number of bits used to represent quantized weights.

| Parameter | Type | Default | Supported Values |
|-----------|------|---------|------------------|
| `nbits` | `int` or `float` | `4` | `8, 6, 5, 4, 3, 2, 1.58, 1` |

**Behavior:**
- Lower bits = smaller model size, potentially lower quality
- Higher bits = larger model size, better quality
- `nbits=4` with `group_size=64` and `axis=1` is the recommended default for balanced quality/speed

**Code Validation:**
```python
# Supported bits defined in Quantizer class
SUPPORTED_BITS = [8, 6, 5, 4, 3, 2, 1.58, 1]  # Line 37
```

**Backend Constraints:**
- TorchAO: Requires `nbits=4`
- BitBlas: Supports `nbits=4, 2, 1`
- GemLite: Supports `nbits=1, 2, 4, 8`
- Native backends: Support all bit widths

**Sources:** [hqq/core/quantize.py:37](), [hqq/core/quantize.py:1076-1100](), [Readme.md:78]()

---

### group_size: Quantization Grouping

Controls the granularity of scale/zero-point calculation by grouping weights together.

| Parameter | Type | Default | Constraints |
|-----------|------|---------|-------------|
| `group_size` | `int` or `None` | `64` | Must divide `tensor.numel()` evenly; Must be multiple of 8 |

**Behavior:**
- Smaller groups = more fine-grained quantization, better quality, more memory for metadata
- Larger groups = coarser quantization, less memory overhead
- `None` = Use entire tensor dimension as one group (channel-wise only)

**Automatic Handling:**
When `group_size=None`, HQQLinear automatically sets it to the appropriate dimension:
```python
# hqq/core/quantize.py:442-447
if self.quant_config["weight_quant_params"]["group_size"] == None:
    self.quant_config["weight_quant_params"]["group_size"] = (
        self.linear_layer.in_features
        if (self.quant_config["weight_quant_params"]["axis"] == 1)
        else self.linear_layer.out_features
    )
```

**Backend Constraints:**
- TorchAO: Supports `None, 32, 64, 128, 256`
- BitBlas: Supports `128` or `None`
- GemLite: Flexible support

**Sources:** [hqq/core/quantize.py:79](), [hqq/core/quantize.py:94-100](), [hqq/core/quantize.py:442-447](), [hqq/core/quantize.py:1088-1091]()

---

### axis: Quantization Axis

Specifies the axis along which quantization grouping is performed.

| Parameter | Type | Default | Values |
|-----------|------|---------|--------|
| `axis` | `int` | `1` | `0` or `1` |

**Behavior:**

```mermaid
graph TB
    WEIGHT["Weight Tensor<br/>Shape: [out_features, in_features]"]
    
    AXIS0["axis=0<br/>Group along output dimension"]
    AXIS1["axis=1<br/>Group along input dimension"]
    
    A0_QUALITY["Better Quality<br/>Especially at lower bits"]
    A0_BACKEND["Only Native Backends<br/>PYTORCH, PYTORCH_COMPILE, ATEN"]
    
    A1_QUALITY["Slightly Lower Quality"]
    A1_BACKEND["Enables Optimized Backends<br/>TorchAO, BitBlas, GemLite"]
    
    WEIGHT --> AXIS0
    WEIGHT --> AXIS1
    
    AXIS0 --> A0_QUALITY
    AXIS0 --> A0_BACKEND
    
    AXIS1 --> A1_QUALITY
    AXIS1 --> A1_BACKEND
```

**Recommendation from README:**
- Start with `axis=1` for optimized inference
- Switch to `axis=0` with ATEN backend for better quality if speed is not critical

**Weight Reshaping:**
```python
# hqq/core/quantize.py:106-111
if (group_size is not None) and channel_wise:
    W = (
        W.reshape([-1, group_size])
        if (axis == 1)
        else W.reshape([group_size, -1])
    )
```

**Sources:** [hqq/core/quantize.py:84](), [hqq/core/quantize.py:106-111](), [Readme.md:30-31](), [Readme.md:28]()

---

### channel_wise: Channel-wise Quantization

Controls whether to use separate scale/zero-point per channel or global values.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `channel_wise` | `bool` | `True` | Use per-channel quantization parameters |

**Behavior:**
- `True`: Calculate separate scale/zero for each channel (recommended)
- `False`: Use global scale/zero for entire tensor (disables optimization)

```python
# hqq/core/quantize.py:114-119
if not channel_wise:
    _min, _max = W.min(), W.max()
    optimize = False
else:
    _min = W.min(axis=axis, keepdim=True)[0]
    _max = W.max(axis=axis, keepdim=True)[0]
```

**Sources:** [hqq/core/quantize.py:80](), [hqq/core/quantize.py:114-119](), [hqq/core/quantize.py:1094]()

---

### optimize: Weight Optimization

Enables proximal optimization to improve quantization quality.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `optimize` | `bool` | `True` | Apply half-quadratic proximal optimization |

**Behavior:**
- `True`: Iteratively optimize scale and zero-point to minimize reconstruction error
- `False`: Use simple min/max-based quantization

**Optimization Algorithm:**
The optimization uses a half-quadratic proximal solver:
```python
# hqq/core/quantize.py:137-145
if optimize:
    W_q, scale, zero = Quantizer.optimize_weights(
        tensor=W,
        scale=scale,
        zero=zero,
        min_max=min_max,
        axis=axis,
        device=device,
    )
```

The solver is implemented in `optimize_weights_proximal` which minimizes:
||W - dequantize(quantize(W))||_p^p

**Sources:** [hqq/core/quantize.py:82](), [hqq/core/quantize.py:137-148](), [hqq/core/quantize.py:1096](), [hqq/core/optimize.py:199-259]()

---

### round_zero: Zero-Point Rounding

Controls whether to round zero-point values to nearest integer.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `round_zero` | `bool` | `True` if `nbits==4` else `False` | Round zero-point after calculation |

**Behavior:**
- `True`: Round zero-point to integer (compatible with AutoAWQ approach)
- `False`: Keep floating-point zero-point

```python
# hqq/core/quantize.py:132-134
if round_zero:
    zero = torch.round(zero)
```

**Sources:** [hqq/core/quantize.py:83](), [hqq/core/quantize.py:132-134](), [hqq/core/quantize.py:1097]()

---

### view_as_float: Float View Storage

Controls how quantized weights are stored in memory.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `view_as_float` | `bool` | `False` | Store packed bits as float dtype |

**Behavior:**
- `True`: Store quantized tensor with `compute_dtype` (float16/bfloat16/float32)
- `False`: Store as integer type (uint8 or int32 depending on bit-packing)

**Storage Transformation:**
```python
# hqq/core/quantize.py:167-176
meta["view_as_float"] = view_as_float
if bitpack:
    W_q = Quantizer.pack[meta["packing"]](W_q)
    if view_as_float:
        W_q = W_q.view(
            torch.float32 if compute_dtype is None else compute_dtype
        )  # store quantized weights as compute_dtype
else:
    W_q = W_q.to(tensor.dtype)
    meta["packing"] = None
```

**Compatibility Note:** Both storage formats produce identical results but may have different serialization compatibility.

**Sources:** [hqq/core/quantize.py:87](), [hqq/core/quantize.py:167-176](), [tests/test_quantize.py:42-48]()

---

## Configuration Constraints Table

Different backends impose specific constraints on configuration parameters. The following table summarizes these requirements:

| Backend | nbits | axis | group_size | compute_dtype | Notes |
|---------|-------|------|------------|---------------|-------|
| **PYTORCH** | 1-8 | 0, 1 | Any | Any | Default, always available |
| **PYTORCH_COMPILE** | 1-8 | 0, 1 | Any | Any | Compiled version of PYTORCH |
| **ATEN** | 1-8 | **0 only** | Any | Any | CUDA kernels, axis=0 required |
| **TorchAO** | **4 only** | **1 only** | None, 32, 64, 128, 256 | **bfloat16** | Optimized int4 kernels |
| **BitBlas** | 4, 2, 1 | **1 only** | 128 or None | **float16** | Optimized for specific GPUs |
| **GemLite** | 1, 2, 4, 8 | **1 only** | Flexible | **float16** | Triton-based kernels |

**Fallback Behavior:** When a configuration doesn't meet backend requirements, HQQ automatically falls back to native backends with a warning.

**Sources:** [Readme.md:133-153]()

---

## Deprecated Parameters

### quant_zero and quant_scale

These parameters enabled quantization of the scale and zero-point metadata themselves, but are now deprecated.

| Parameter | Type | Default | Status |
|-----------|------|---------|--------|
| `quant_zero` | `bool` | `False` | **Deprecated** |
| `quant_scale` | `bool` | `False` | **Deprecated** |

**Deprecation Handling:**
```python
# hqq/core/quantize.py:434-439
if(self.quant_config['scale_quant_params'] is not None or 
   self.quant_config['zero_quant_params'] is not None):
    if(PRINT_ZERO_SCALE_DEPRECATED):
        print(colored('Warning: Quantizing zeros/scales is deprecated. '
                     'This setting will be ignored.', 'yellow'))
        PRINT_ZERO_SCALE_DEPRECATED = False
```

**Sources:** [hqq/core/quantize.py:1079-1080](), [hqq/core/quantize.py:1102-1108](), [hqq/core/quantize.py:434-439]()

---

### offload_meta

This parameter enabled offloading quantization metadata to CPU to reduce GPU memory, but is now deprecated.

| Parameter | Type | Default | Status |
|-----------|------|---------|--------|
| `offload_meta` | `bool` | `False` | **Deprecated** |

**Deprecation Warning:**
```python
# hqq/core/quantize.py:1110-1116
if offload_meta:
    print(
        colored(
            "Warning: Meta-data offloading is deprecated and will be removed. "
            "It is not supported for quantized model serialization.",
            "yellow",
        )
    )
```

**Sources:** [hqq/core/quantize.py:1081](), [hqq/core/quantize.py:1110-1116]()

---

## Per-Layer Configuration (dynamic_config)

HQQ supports applying different quantization configurations to different layers using the `dynamic_config` parameter in HuggingFace integration or direct dictionary mapping.

### HuggingFace Integration

```python
from transformers import HqqConfig

q4_config = {'nbits':4, 'group_size':64}
q3_config = {'nbits':3, 'group_size':32}

quant_config = HqqConfig(dynamic_config={
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
})
```

### HQQ Library Direct Usage

```python
from hqq.core.quantize import BaseQuantizeConfig

q4_config = BaseQuantizeConfig(nbits=4, group_size=64) 
q3_config = BaseQuantizeConfig(nbits=3, group_size=32)

quant_config = {
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
}
```

### Layer Matching

```mermaid
graph TB
    MODEL["Model with Linear Layers"]
    MATCHER["Layer Tag Matching<br/>linear_tags extraction"]
    
    LAYER1["model.layers.0.self_attn.q_proj"]
    LAYER2["model.layers.0.self_attn.k_proj"]
    LAYER3["model.layers.0.mlp.gate_proj"]
    
    TAG1["self_attn.q_proj"]
    TAG2["self_attn.k_proj"]
    TAG3["mlp.gate_proj"]
    
    CONFIG["dynamic_config Dict"]
    
    Q4["4-bit config"]
    Q3["3-bit config"]
    
    APPLY["Apply matched config<br/>to HQQLinear"]
    
    MODEL --> MATCHER
    
    MATCHER --> LAYER1
    MATCHER --> LAYER2
    MATCHER --> LAYER3
    
    LAYER1 --> TAG1
    LAYER2 --> TAG2
    LAYER3 --> TAG3
    
    TAG1 --> CONFIG
    TAG2 --> CONFIG
    TAG3 --> CONFIG
    
    CONFIG --> Q4
    CONFIG --> Q3
    
    TAG1 -.->|"match"| Q4
    TAG2 -.->|"match"| Q4
    TAG3 -.->|"match"| Q3
    
    Q4 --> APPLY
    Q3 --> APPLY
```

**Matching Logic:** The system extracts layer tags by matching the end of the layer's full name against keys in `dynamic_config`. For example, `model.layers.0.self_attn.q_proj` matches the key `self_attn.q_proj`.

**Sources:** [Readme.md:157-191]()

---

## Configuration Usage Examples

### Example 1: Basic 4-bit Quantization

```python
from hqq.core.quantize import BaseQuantizeConfig

# Recommended default: balanced quality and speed
config = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    axis=1
)
```

### Example 2: Higher Quality Configuration

```python
# Better quality, slower inference
config = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    axis=0,  # Better quality but requires ATEN backend
    optimize=True
)

# Use with ATEN backend
from hqq.core.quantize import HQQLinear, HQQBackend
HQQLinear.set_backend(HQQBackend.ATEN)
```

### Example 3: Aggressive Quantization

```python
# Extreme compression
config = BaseQuantizeConfig(
    nbits=2,
    group_size=128,
    axis=1,
    optimize=True
)
```

### Example 4: Backend-Specific Configurations

```python
# TorchAO-compatible configuration
config_torchao = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    axis=1,
    view_as_float=False
)
# Use with: prepare_for_inference(model, backend="torchao_int4")

# BitBlas-compatible configuration  
config_bitblas = BaseQuantizeConfig(
    nbits=4,
    group_size=128,
    axis=1
)
# Use with: prepare_for_inference(model, backend="bitblas")

# GemLite-compatible configuration
config_gemlite = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    axis=1
)
# Use with: prepare_for_inference(model, backend="gemlite")
```

**Sources:** [Readme.md:56-74](), [Readme.md:139-153]()

---

## Configuration Validation Flow

```mermaid
flowchart TD
    START["BaseQuantizeConfig()"]
    
    CHECK_NBITS{"nbits in<br/>SUPPORTED_BITS?"}
    CHECK_GROUP{"group_size<br/>divisible by 8?"}
    CHECK_AXIS{"axis in [0, 1]?"}
    
    CREATE_WEIGHT["Create<br/>weight_quant_params"]
    CREATE_SCALE["Create<br/>scale_quant_params"]
    CREATE_ZERO["Create<br/>zero_quant_params"]
    
    VALIDATE["Validation in<br/>Quantizer.quantize()"]
    
    CHECK_DIV{"tensor.numel()<br/>divisible by<br/>group_size?"}
    
    RETURN["Return config dict"]
    ERROR["Raise AssertionError"]
    
    START --> CHECK_NBITS
    CHECK_NBITS -->|Yes| CHECK_GROUP
    CHECK_NBITS -->|No| ERROR
    
    CHECK_GROUP -->|Yes| CHECK_AXIS
    CHECK_GROUP -->|No| ERROR
    
    CHECK_AXIS -->|Yes| CREATE_WEIGHT
    CHECK_AXIS -->|No| ERROR
    
    CREATE_WEIGHT --> CREATE_SCALE
    CREATE_SCALE --> CREATE_ZERO
    CREATE_ZERO --> RETURN
    
    RETURN --> VALIDATE
    VALIDATE --> CHECK_DIV
    CHECK_DIV -->|Yes| RETURN
    CHECK_DIV -->|No| ERROR
```

**Validation Assertions:**

1. **Bit support:** `assert nbits in Quantizer.SUPPORTED_BITS`
2. **Axis validity:** `assert axis in [0, 1]`
3. **Group size:** `assert is_divisible(group_size, 8)` (in BaseQuantizeConfig)
4. **Tensor divisibility:** `assert is_divisible(tensor.numel(), group_size)` (in Quantizer.quantize)

**Sources:** [hqq/core/quantize.py:1085-1100](), [hqq/core/quantize.py:90-100]()

---

## Configuration Metadata Storage

When a layer is quantized, the configuration parameters are stored in the `meta` dictionary alongside the quantized weights:

```mermaid
graph LR
    CONFIG["BaseQuantizeConfig"]
    
    META["meta dict"]
    
    STORED["Stored Parameters"]
    NBITS["nbits"]
    GROUP["group_size"]
    SHAPE["shape"]
    SCALE["scale tensor"]
    ZERO["zero tensor"]
    AXIS["axis"]
    PACKING["packing"]
    VIEW_DTYPE["unpack_view_dtype"]
    VIEW_FLOAT["view_as_float"]
    CHAN["channel_wise"]
    OPT["optimize"]
    ROUND["round_zero"]
    
    CONFIG -->|"Quantizer.quantize()"| META
    
    META --> STORED
    STORED --> NBITS
    STORED --> GROUP
    STORED --> SHAPE
    STORED --> SCALE
    STORED --> ZERO
    STORED --> AXIS
    STORED --> PACKING
    STORED --> VIEW_DTYPE
    STORED --> VIEW_FLOAT
    STORED --> CHAN
    STORED --> OPT
    STORED --> ROUND
```

**Metadata Type Definitions:**
```python
# hqq/core/quantize.py:15-32
_META_TYPE = {
    "scale": torch.Tensor,
    "zero": torch.Tensor,
    "zero_scale": torch.Tensor,
    "compute_dtype": torch.dtype,
    "quant_zero": bool,
    "quant_scale": bool,
    "view_as_float": bool,
    "unpack_view_dtype": torch.dtype,
    "packing": str,
    "axis": int,
    "group_size": int,
    "nbits": int,
    "shape": torch.Size,
    "channel_wise": bool,
    "optimize": bool,
    "round_zero": bool,
}
```

**State Dict Keys:**
When serialized, HQQLinear stores both the configuration and metadata:
```python
# hqq/core/quantize.py:617-641
def state_dict_keys(self):
    return set([
        "W_q",              # Quantized weights
        "nbits",            # From config
        "group_size",       # From config
        "shape",            # From meta
        "scale",            # From meta
        "zero",             # From meta
        "axis",             # From config
        "packing",          # From meta
        "unpack_view_dtype", # From meta
        "view_as_float",    # From config
        "quant_scale",      # From config
        "quant_zero",       # From config
        "compute_dtype",    # Runtime param
        "bias",             # Layer bias
        "offload_meta",     # From config
        "encoded_state_dict", # Serialization flag
        "stores_quant_config", # Flag
        "channel_wise",     # From config
        "optimize",         # From config
        "round_zero",       # From config
    ])
```

**Sources:** [hqq/core/quantize.py:15-32](), [hqq/core/quantize.py:153-163](), [hqq/core/quantize.py:617-641]()

---

# Page: Bit-Packing and Metadata

# Bit-Packing and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [hqq/kernels/hqq_aten_cuda.cpp](hqq/kernels/hqq_aten_cuda.cpp)
- [hqq/kernels/hqq_aten_cuda_kernel.cu](hqq/kernels/hqq_aten_cuda_kernel.cu)
- [hqq/kernels/hqq_aten_torch.cpp](hqq/kernels/hqq_aten_torch.cpp)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This page documents HQQ's bit-packing system and metadata structure, which enable efficient storage of quantized weights. When weights are quantized to sub-byte precision (1-4 bits), multiple quantized values can be packed into single bytes or integers to reduce memory footprint. The metadata structure stores all information necessary to correctly dequantize these packed weights during inference.

For information about the quantization algorithm that produces these packed weights, see [Quantizer and HQQLinear](#3.1). For configuration parameters that control quantization, see [Quantization Configuration](#3.2).

---

## Bit-Packing System Overview

HQQ quantizes weights to 1-8 bits per value. For sub-8-bit quantization, multiple quantized values are packed into single storage units (uint8 or int32) to minimize memory usage. The packing strategy depends on the target bit-width and is designed to maximize memory efficiency while enabling fast unpacking during inference.

**Packing Strategies by Bit-Width**

```mermaid
graph TD
    subgraph "Bit-Width to Packing Mapping"
        B8["8-bit<br/>nbits=8"]
        B6["6-bit<br/>nbits=6"]
        B5["5-bit<br/>nbits=5"]
        B4["4-bit<br/>nbits=4"]
        B3["3-bit<br/>nbits=3"]
        B2["2-bit<br/>nbits=2"]
        B1_58["1.58-bit<br/>nbits=1.58"]
        B1["1-bit<br/>nbits=1"]
    end
    
    subgraph "Packing Formats"
        P8["8bit_u8<br/>1 value per uint8<br/>No packing"]
        P4["4bit_u8<br/>2 values per uint8<br/>Packed in nibbles"]
        P3["3bit_32<br/>10 values per int32<br/>Special alignment"]
        P2["2bit_u8<br/>4 values per uint8<br/>Packed in 2-bit chunks"]
        P1["1bit_u8<br/>8 values per uint8<br/>Packed as bits"]
    end
    
    subgraph "Unpacking Data Types"
        U8["uint8"]
        I32["int32"]
    end
    
    B8 --> P8
    B6 --> P8
    B5 --> P8
    B4 --> P4
    B3 --> P3
    B2 --> P2
    B1_58 --> P2
    B1 --> P1
    
    P8 --> U8
    P4 --> U8
    P3 --> I32
    P2 --> U8
    P1 --> U8
```

Sources: [hqq/core/quantize.py:40-73]()

The `Quantizer` class maintains mappings between bit-widths, packing formats, and unpacking data types:

| Bit-Width | Packing Format | Storage Type | Values per Unit | Memory Reduction |
|-----------|---------------|--------------|-----------------|------------------|
| 8-bit | `8bit_u8` | uint8 | 1 | None (baseline) |
| 6-bit | `8bit_u8` | uint8 | 1 | None (TODO: optimize) |
| 5-bit | `8bit_u8` | uint8 | 1 | None (TODO: optimize) |
| 4-bit | `4bit_u8` | uint8 | 2 | 2x |
| 3-bit | `3bit_32` | int32 | 10 | ~3.3x |
| 2-bit | `2bit_u8` | uint8 | 4 | 4x |
| 1.58-bit | `2bit_u8` | uint8 | 4 | 4x |
| 1-bit | `1bit_u8` | uint8 | 8 | 8x |

Sources: [hqq/core/quantize.py:40-73]()

---

## Packing Implementation Details

### 4-bit Packing (4bit_u8)

Two 4-bit values are packed into each uint8 byte using nibbles (4-bit chunks):

```
Byte structure: [First 4 bits | Second 4 bits]
                [Value 1       | Value 2      ]
Bit masks:      0xF0 (>>4)     0x0F
```

**Unpacking logic:**
```
First chunk:  (packed_byte & 0xF0) >> 4
Second chunk: (packed_byte & 0x0F)
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:81-88](), [hqq/kernels/hqq_aten_torch.cpp:13-16]()

### 2-bit Packing (2bit_u8)

Four 2-bit values are packed into each uint8 byte:

```
Byte structure: [2 bits | 2 bits | 2 bits | 2 bits]
                [Val 1  | Val 2  | Val 3  | Val 4 ]
Bit masks:      0xC0>>6  0x30>>4  0x0C>>2  0x03
```

**Unpacking logic:**
```
Chunk 1: (packed_byte & 0xC0) >> 6
Chunk 2: (packed_byte & 0x30) >> 4
Chunk 3: (packed_byte & 0x0C) >> 2
Chunk 4: (packed_byte & 0x03)
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:159-169](), [hqq/kernels/hqq_aten_torch.cpp:34-37]()

### 1-bit Packing (1bit_u8)

Eight 1-bit values are packed into each uint8 byte, one per bit position:

```
Byte structure: [b7|b6|b5|b4|b3|b2|b1|b0]
Bit masks:      0x80>>7, 0x40>>6, ..., 0x01
```

**Unpacking logic:**
```
Chunk i: (packed_byte & (0x80 >> i)) >> (7 - i)
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:244-258](), [hqq/kernels/hqq_aten_torch.cpp:39-51]()

### 3-bit Packing (3bit_32)

Ten 3-bit values are packed into each int32 (30 bits used, 2 bits unused):

```
int32 structure: [3bits|3bits|3bits|3bits|3bits|3bits|3bits|3bits|3bits|3bits|2unused]
Bit masks:       0x38000000>>27, 0x07000000>>24, ..., 0x00000007
```

**Special handling:** Due to packing alignment, dequantization must slice to `group_size` to discard padding values.

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:337-353](), [hqq/core/quantize.py:190-195]()

---

## Metadata Structure

The metadata dictionary contains all parameters required to correctly dequantize packed weights. Each field has a specific type enforced by `_META_TYPE`.

**Metadata Fields and Types**

```mermaid
graph LR
    subgraph "Core Quantization Metadata"
        W_q["W_q<br/>Packed weights<br/>Tensor"]
        scale["scale<br/>Dequant scale<br/>Tensor"]
        zero["zero<br/>Zero-point<br/>Tensor"]
        nbits["nbits<br/>Bits per value<br/>int"]
        group_size["group_size<br/>Quantization groups<br/>int"]
        axis["axis<br/>Quantization axis<br/>int (0 or 1)"]
    end
    
    subgraph "Packing Information"
        packing["packing<br/>Packing format<br/>str"]
        unpack_view_dtype["unpack_view_dtype<br/>Unpacking dtype<br/>torch.dtype"]
        view_as_float["view_as_float<br/>Float view flag<br/>bool"]
    end
    
    subgraph "Data Type and Shape"
        compute_dtype["compute_dtype<br/>Computation dtype<br/>torch.dtype"]
        shape["shape<br/>Original shape<br/>torch.Size"]
    end
    
    subgraph "Advanced Features"
        quant_zero["quant_zero<br/>Zero quantized?<br/>bool"]
        quant_scale["quant_scale<br/>Scale quantized?<br/>bool"]
        zero_scale["zero_scale<br/>Packed zero/scale<br/>Tensor"]
        channel_wise["channel_wise<br/>Channel-wise?<br/>bool"]
        optimize["optimize<br/>Used optimization?<br/>bool"]
        round_zero["round_zero<br/>Rounded zero?<br/>bool"]
    end
    
    W_q -.->|"stored with"| scale
    W_q -.->|"stored with"| zero
    packing -.->|"determines"| unpack_view_dtype
```

Sources: [hqq/core/quantize.py:15-32]()

**Complete Metadata Type Specification:**

| Field | Type | Purpose |
|-------|------|---------|
| `scale` | `torch.Tensor` | Dequantization scale factor |
| `zero` | `torch.Tensor` | Zero-point offset |
| `zero_scale` | `torch.Tensor` | Packed zero and scale (for offloading) |
| `compute_dtype` | `torch.dtype` | Target dtype for computation |
| `quant_zero` | `bool` | Whether zero-point is quantized |
| `quant_scale` | `bool` | Whether scale is quantized |
| `view_as_float` | `bool` | Whether W_q is stored as float view |
| `unpack_view_dtype` | `torch.dtype` | Dtype for unpacking (uint8/int32) |
| `packing` | `str` | Packing strategy name |
| `axis` | `int` | Quantization axis (0 or 1) |
| `group_size` | `int` | Group size for quantization |
| `nbits` | `int` or `float` | Bits per quantized value |
| `shape` | `torch.Size` | Original weight tensor shape |
| `channel_wise` | `bool` | Channel-wise quantization flag |
| `optimize` | `bool` | Whether optimization was applied |
| `round_zero` | `bool` | Whether zero-point was rounded |

Sources: [hqq/core/quantize.py:15-32](), [hqq/core/quantize.py:155-165]()

---

## Quantization and Packing Flow

**From Full Precision to Packed Storage**

```mermaid
flowchart TB
    FP["Full Precision Weights<br/>W: torch.Tensor<br/>dtype: float16/bfloat16"]
    
    QUANT["Quantizer.quantize()<br/>Compute scale/zero<br/>Apply optimization<br/>Quantize: W_q = round(W*scale + zero)"]
    
    PACK_CHOICE{"bitpack=True?"}
    
    PACK["Bit Packing<br/>Quantizer.pack[packing](W_q)<br/>Pack multiple values per byte"]
    
    VIEW_CHOICE{"view_as_float=True?"}
    
    VIEW["View as Float<br/>W_q.view(compute_dtype)<br/>Store packed data as float"]
    
    STORE_INT["Store as Integer<br/>W_q: uint8/int32<br/>meta: dict with packing info"]
    
    STORE_FLOAT["Store as Float View<br/>W_q: float16/bfloat16<br/>meta: dict with view_as_float=True"]
    
    META["Create Metadata<br/>meta['packing'] = packing_format<br/>meta['unpack_view_dtype'] = dtype<br/>meta['view_as_float'] = flag<br/>meta['scale'], meta['zero'], etc."]
    
    RESULT["Quantized HQQLinear<br/>self.W_q = packed weights<br/>self.meta = metadata dict"]
    
    FP --> QUANT
    QUANT --> PACK_CHOICE
    PACK_CHOICE -->|"Yes"| PACK
    PACK_CHOICE -->|"No"| STORE_INT
    PACK --> VIEW_CHOICE
    VIEW_CHOICE -->|"Yes"| VIEW
    VIEW_CHOICE -->|"No"| STORE_INT
    VIEW --> STORE_FLOAT
    STORE_INT --> META
    STORE_FLOAT --> META
    META --> RESULT
```

Sources: [hqq/core/quantize.py:76-180]()

**Code flow in `Quantizer.quantize()`:**

1. **Quantize weights** [hqq/core/quantize.py:102-148](): Compute scale/zero, apply optimization, quantize values
2. **Store metadata** [hqq/core/quantize.py:155-165](): Create meta dict with nbits, group_size, shape, scale, zero, axis, packing
3. **Pack bits** [hqq/core/quantize.py:166-177](): If `bitpack=True`, apply packing function
4. **View as float** [hqq/core/quantize.py:167-173](): If `view_as_float=True`, view packed uint8/int32 as compute_dtype

---

## View as Float Feature

The `view_as_float` parameter enables storing packed integer weights as floating-point tensors without changing their bit representation. This provides several benefits:

**Benefits:**
- **Safetensors compatibility**: Safetensors format requires all tensors to be float types
- **Backend compatibility**: Some inference backends expect float tensors
- **Unified interface**: All tensors appear as compute_dtype regardless of packing

**Implementation:**

```mermaid
flowchart LR
    subgraph "Standard Integer Storage"
        INT_PACK["Packed W_q<br/>dtype: uint8/int32<br/>Value: [15, 240, 3, ...]"]
        INT_LOAD["Load as Integer<br/>Unpack bits directly"]
    end
    
    subgraph "View as Float Storage"
        FLOAT_VIEW["Packed W_q<br/>dtype: float16/bfloat16<br/>Same bits, different type"]
        FLOAT_LOAD["Load as Float<br/>View back to uint8/int32<br/>Then unpack bits"]
    end
    
    subgraph "Conversion"
        PACK["pack_4bit_u8(W)<br/>Returns uint8"]
        VIEW["tensor.view(float16)<br/>Reinterpret bits"]
    end
    
    PACK --> INT_PACK
    PACK --> VIEW
    VIEW --> FLOAT_VIEW
    
    INT_PACK --> INT_LOAD
    FLOAT_VIEW --> FLOAT_LOAD
```

Sources: [hqq/core/quantize.py:167-173](), [hqq/core/quantize.py:186-188]()

**Code example from quantization:**
```python
# Standard packing [hqq/core/quantize.py:169]
W_q = Quantizer.pack[meta["packing"]](W_q)  # Returns uint8/int32

# View as float [hqq/core/quantize.py:170-173]
if view_as_float:
    W_q = W_q.view(compute_dtype)  # Reinterpret bits as float
```

**Code example from dequantization:**
```python
# Convert back from float view [hqq/core/quantize.py:186-188]
if meta["view_as_float"]:
    W_q = W_q.view(meta["unpack_view_dtype"])  # uint8/int32
W_r = Quantizer.unpack[meta["packing"]](W_q, dtype=compute_dtype)
```

**Test verification** [tests/test_quantize.py:62-73](): Tests confirm that integer and float views produce identical results after unpacking.

Sources: [hqq/core/quantize.py:167-173](), [hqq/core/quantize.py:186-188](), [tests/test_quantize.py:62-73]()

---

## Dequantization and Unpacking

Dequantization reverses the packing process to reconstruct approximate full-precision weights.

**Dequantization Pipeline**

```mermaid
flowchart TB
    START["Packed W_q + Metadata"]
    
    VIEW_CHECK{"meta['view_as_float']?"}
    
    VIEW_BACK["W_q.view(meta['unpack_view_dtype'])<br/>Convert float view to uint8/int32"]
    
    UNPACK["Quantizer.unpack[meta['packing']](W_q)<br/>Unpack bits to individual values<br/>dtype: compute_dtype"]
    
    TRIM_CHECK{"nbits == 3?"}
    
    TRIM["Slice to group_size<br/>W_r = W_r[:group_size]<br/>Remove 3-bit padding"]
    
    DEQUANT["Dequantize<br/>W_r = (W_r - zero) * scale<br/>Linear transformation"]
    
    RESHAPE["Reshape<br/>W_r.reshape(meta['shape'])<br/>Restore original dimensions"]
    
    RESULT["Dequantized Weights<br/>W_r: torch.Tensor<br/>dtype: compute_dtype"]
    
    START --> VIEW_CHECK
    VIEW_CHECK -->|"Yes"| VIEW_BACK
    VIEW_CHECK -->|"No"| UNPACK
    VIEW_BACK --> UNPACK
    UNPACK --> TRIM_CHECK
    TRIM_CHECK -->|"Yes"| TRIM
    TRIM_CHECK -->|"No"| DEQUANT
    TRIM --> DEQUANT
    DEQUANT --> RESHAPE
    RESHAPE --> RESULT
```

Sources: [hqq/core/quantize.py:183-199]()

**Implementation in `Quantizer.dequantize()`:**

```python
# [hqq/core/quantize.py:184-199]
def dequantize(cls, W_q: Tensor, meta: dict) -> Tensor:
    compute_dtype = meta["compute_dtype"] if ("compute_dtype" in meta) else float16
    
    if meta["packing"]:
        # Convert from float view if needed
        if meta["view_as_float"]:
            W_q = W_q.view(meta["unpack_view_dtype"])
        
        # Unpack bits
        W_r = Quantizer.unpack[meta["packing"]](W_q, dtype=compute_dtype)
        
        # Handle 3-bit padding
        if meta["nbits"] == 3:
            W_r = W_r[:meta["group_size"] if meta["axis"]==0 else ...]
    else:
        W_r = W_q.to(compute_dtype)
    
    # Linear dequantization and reshape
    W_r = ((W_r - meta["zero"]) * meta["scale"]).reshape(meta["shape"])
    return W_r
```

Sources: [hqq/core/quantize.py:183-199]()

---

## Serialization and State Dict

HQQLinear layers serialize packed weights and metadata for saving and loading quantized models.

**State Dict Structure**

```mermaid
graph TB
    subgraph "HQQLinear.state_dict()"
        STATE["state_dict: Dict"]
    end
    
    subgraph "Core Data"
        WQ["W_q: Tensor<br/>Packed quantized weights"]
        BIAS["bias: Tensor | None<br/>Layer bias"]
    end
    
    subgraph "Metadata Fields (Flattened)"
        NBITS["nbits: int<br/>Encoded for safetensors"]
        GS["group_size: int<br/>Encoded for safetensors"]
        SHAPE["shape: torch.Size<br/>Encoded as tensor"]
        SCALE["scale: Tensor"]
        ZERO["zero: Tensor"]
        AXIS["axis: int"]
        PACK["packing: str"]
        VIEW_DTYPE["unpack_view_dtype: torch.dtype"]
        VIEW_FLOAT["view_as_float: bool"]
        COMP_DTYPE["compute_dtype: torch.dtype"]
        OFFLOAD["offload_meta: bool"]
    end
    
    subgraph "Quant Config (Optional)"
        STORES["stores_quant_config: bool"]
        CHANNEL["channel_wise: bool"]
        OPT["optimize: bool"]
        ROUND["round_zero: bool"]
    end
    
    subgraph "Encoding Flag"
        ENCODED["encoded_state_dict: bool<br/>True = safetensors compatible"]
    end
    
    STATE --> WQ
    STATE --> BIAS
    STATE --> NBITS
    STATE --> GS
    STATE --> SHAPE
    STATE --> SCALE
    STATE --> ZERO
    STATE --> AXIS
    STATE --> PACK
    STATE --> VIEW_DTYPE
    STATE --> VIEW_FLOAT
    STATE --> COMP_DTYPE
    STATE --> OFFLOAD
    STATE --> STORES
    STATE --> CHANNEL
    STATE --> OPT
    STATE --> ROUND
    STATE --> ENCODED
```

Sources: [hqq/core/quantize.py:643-680]()

**Safetensors Encoding:**

When `self.encoded_state_dict = True` (default), non-tensor values are encoded to be compatible with safetensors format using `encode_safetensor_type()` [hqq/core/quantize.py:656-658](). During loading, they are decoded using `decode_safetensor_type()` [hqq/core/quantize.py:715-717]().

**Metadata Offloading:**

When `offload_meta = True`, scale and zero tensors are packed together into a single `zero_scale` tensor and moved to CPU pinned memory to reduce GPU memory usage [hqq/core/quantize.py:552-567]():

```python
# Pack zero and scale together
if self.meta["quant_scale"] and self.meta["quant_zero"]:
    self.meta["zero_scale"] = torch.stack((self.meta["zero_q"], self.meta["scale_q"]))
else:
    self.meta["zero_scale"] = torch.stack((self.meta["zero"], self.meta["scale"]))

# Move to CPU pinned memory
self.meta["zero_scale"] = self.meta["zero_scale"].contiguous().cpu().pin_memory()
```

During dequantization, these tensors are transferred back to GPU asynchronously for minimal latency [hqq/core/quantize.py:851-859]().

Sources: [hqq/core/quantize.py:643-680](), [hqq/core/quantize.py:708-788](), [hqq/core/quantize.py:552-567]()

---

## CUDA Kernel Implementation

HQQ provides optimized CUDA kernels for unpacking and dequantization when the ATEN backend is available.

**CUDA Unpacking Kernels:**

| Kernel | Input Type | Output Type | Operation |
|--------|-----------|-------------|-----------|
| `unpack_4bit_u8_kernel` | uint8 | uint8 | Extract two 4-bit values |
| `unpack_3bit_32_kernel` | int32 | uint8 | Extract ten 3-bit values |
| `unpack_2bit_u8_kernel` | uint8 | uint8 | Extract four 2-bit values |
| `unpack_1bit_u8_kernel` | uint8 | uint8 | Extract eight 1-bit values |

**CUDA Dequantization Kernels:**

These kernels combine unpacking and dequantization (scale/zero application) in a single pass:

| Kernel | Operation |
|--------|-----------|
| `dequantize_8bit_u8_kernel` | `W_r[i] = (W_q[i] - zero[j]) * scale[j]` |
| `dequantize_4bit_u8_kernel` | Unpack + dequantize 4-bit |
| `dequantize_3bit_32_kernel` | Unpack + dequantize 3-bit |
| `dequantize_2bit_u8_kernel` | Unpack + dequantize 2-bit |
| `dequantize_1bit_u8_kernel` | Unpack + dequantize 1-bit |

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:35-428](), [hqq/kernels/hqq_aten_cuda.cpp:14-73]()

**Custom Operator Registration:**

The ATEN backend registers a custom PyTorch operator `hqq::hqq_aten_dequantize` that can be used with `torch.compile()` [hqq/core/quantize.py:257-263]():

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(W_q: Tensor, scale: Tensor, zero: Tensor, 
                        N: int, K: int, group_size: int, 
                        nbits: int, axis: int, packing: str) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, nbits, axis, packing)
```

This enables the CUDA kernels to work seamlessly with PyTorch's compilation and autograd systems.

Sources: [hqq/core/quantize.py:252-267](), [hqq/kernels/hqq_aten_cuda.cpp:28-54]()

---

# Page: Framework Integration

# Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/engine/base.py](hqq/engine/base.py)

</details>



## Purpose and Scope

This document provides an overview of HQQ's framework integration architecture, explaining how HQQ connects with different ML frameworks and inference engines. HQQ uses an engine-based architecture that enables quantization support across multiple frameworks through a common abstraction layer.

This page covers the high-level integration architecture and design patterns. For detailed usage guides for specific frameworks, see:
- HuggingFace Transformers integration: [4.1](#4.1)
- vLLM integration: [4.2](#4.2)
- Timm vision models: [4.3](#4.3)

For information about the underlying quantization mechanics, see [Core Quantization System](#3). For model lifecycle management after integration, see [Model Management](#5).

---

## Integration Architecture Overview

HQQ provides multiple pathways for integrating quantization into ML frameworks. The architecture is designed around the `HQQWrapper` abstract base class, which defines a common interface for framework-specific implementations.

### Engine Layer Design

```mermaid
graph TB
    subgraph "Abstract Base"
        WRAPPER["HQQWrapper<br/>(engine/base.py)<br/>Abstract framework adapter"]
    end
    
    subgraph "Concrete Implementations"
        HF_ENGINE["HQQModelForCausalLM<br/>(models/hf/base.py)<br/>HuggingFace models"]
        TIMM_ENGINE["HQQtimm<br/>(models/timm/base.py)<br/>Vision models"]
        CUSTOM["Custom Engines<br/>User extensions"]
    end
    
    subgraph "Core Functionality"
        QUANTIZE["quantize_model_()<br/>Quantize loaded model"]
        SAVE["save_quantized_()<br/>Serialize to disk"]
        LOAD["from_quantized()<br/>Load from disk/hub"]
        REGISTRY["_HQQ_REGISTRY<br/>Architecture mapping"]
    end
    
    subgraph "Framework APIs"
        HF_API["transformers.AutoModel<br/>+HqqConfig"]
        TIMM_API["timm.create_model<br/>wrapper"]
        VLLM_API["vLLM patches<br/>on-the-fly quant"]
    end
    
    WRAPPER --> HF_ENGINE
    WRAPPER --> TIMM_ENGINE
    WRAPPER --> CUSTOM
    
    WRAPPER --> QUANTIZE
    WRAPPER --> SAVE
    WRAPPER --> LOAD
    WRAPPER --> REGISTRY
    
    HF_ENGINE --> HF_API
    TIMM_ENGINE --> TIMM_API
    HF_ENGINE --> VLLM_API
    
    style WRAPPER fill:#f5f5f5
    style HF_ENGINE fill:#f5f5f5
    style TIMM_ENGINE fill:#f5f5f5
```

**Sources:** [hqq/engine/base.py:1-102](), [Readme.md:83-125]()

The `HQQWrapper` class provides:
- **Abstract interface** for framework integration [hqq/engine/base.py:13-16]()
- **Registry pattern** for architecture-specific implementations [hqq/engine/base.py:18-21]()
- **Common methods** for quantization, saving, and loading [hqq/engine/base.py:56-101]()
- **Validation logic** for ensuring model compatibility [hqq/engine/base.py:28-49]()

---

## Integration Pathways

HQQ supports four primary integration pathways, each optimized for different use cases and workflows.

### Pathway Comparison

| Pathway | Entry Point | Use Case | Model Support | Quantization Timing |
|---------|-------------|----------|---------------|---------------------|
| **HuggingFace Native** | `AutoModelForCausalLM.from_pretrained()` + `HqqConfig` | Standard HF workflows | Causal LMs | During model loading |
| **HQQ Library Direct** | `AutoHQQHFModel.quantize_model()` | Fine-grained control | Any HF model | After model loading |
| **vLLM Integration** | `set_vllm_onthefly_hqq_quant()` + `vllm.LLM()` | Production inference | vLLM-supported models | On-the-fly during loading |
| **Timm Vision** | `HQQtimm.create_model()` | Vision models | timm models | During or after loading |

**Sources:** [Readme.md:83-219]()

### Integration Flow Diagram

```mermaid
graph LR
    subgraph "User Entry Points"
        USER_HF["User: HF Transformers"]
        USER_LIB["User: HQQ Library"]
        USER_VLLM["User: vLLM"]
        USER_TIMM["User: Timm"]
    end
    
    subgraph "Integration Layer"
        HF_CONFIG["HqqConfig<br/>quantization_config"]
        AUTO_HQQ["AutoHQQHFModel<br/>quantize_model()"]
        VLLM_FUNC["set_vllm_onthefly_hqq_quant()"]
        TIMM_CLASS["HQQtimm.create_model()"]
    end
    
    subgraph "Engine Layer"
        ENGINE_HF["HQQModelForCausalLM<br/>_HQQ_REGISTRY"]
        ENGINE_TIMM["HQQtimm<br/>registry"]
        VLLM_PATCH["vLLM patching<br/>LinearMethodWithHQQ"]
    end
    
    subgraph "Core System"
        BASE_MODEL["BaseHQQModel<br/>quantize_model()"]
        HQQLINEAR["HQQLinear<br/>layer replacement"]
    end
    
    USER_HF --> HF_CONFIG
    USER_LIB --> AUTO_HQQ
    USER_VLLM --> VLLM_FUNC
    USER_TIMM --> TIMM_CLASS
    
    HF_CONFIG --> ENGINE_HF
    AUTO_HQQ --> ENGINE_HF
    VLLM_FUNC --> VLLM_PATCH
    TIMM_CLASS --> ENGINE_TIMM
    
    ENGINE_HF --> BASE_MODEL
    ENGINE_TIMM --> BASE_MODEL
    VLLM_PATCH --> HQQLINEAR
    
    BASE_MODEL --> HQQLINEAR
    
    style HF_CONFIG fill:#f5f5f5
    style AUTO_HQQ fill:#f5f5f5
    style ENGINE_HF fill:#f5f5f5
    style ENGINE_TIMM fill:#f5f5f5
```

**Sources:** [Readme.md:83-219](), [hqq/engine/base.py:13-102]()

---

## Registry System

The engine layer uses a registry pattern to map model architectures to their corresponding quantization implementations. This allows HQQ to support new architectures without modifying core code.

### Registry Architecture

```mermaid
graph TB
    subgraph "Registry Lookup"
        ARCH_KEY["Model.arch_key<br/>e.g., 'llama', 'mistral'"]
        GET_CLASS["_get_hqq_class()<br/>Registry lookup"]
        REGISTRY["_HQQ_REGISTRY<br/>arch -> class mapping"]
    end
    
    subgraph "Architecture Classes"
        LLAMA["LlamaHQQ<br/>Llama architecture"]
        MISTRAL["MistralHQQ<br/>Mistral architecture"]
        VIT["ViTHQQ<br/>Vision transformer"]
        GENERIC["BaseHQQModel<br/>Fallback/base"]
    end
    
    subgraph "Operations"
        QUANTIZE_OP["quantize_model()<br/>Linear layer replacement"]
        SAVE_OP["save_quantized()<br/>Serialize state"]
        LOAD_OP["from_quantized()<br/>Restore state"]
        TAGS["get_linear_tags()<br/>Layer identification"]
    end
    
    ARCH_KEY --> GET_CLASS
    GET_CLASS --> REGISTRY
    
    REGISTRY --> LLAMA
    REGISTRY --> MISTRAL
    REGISTRY --> VIT
    REGISTRY --> GENERIC
    
    LLAMA --> QUANTIZE_OP
    MISTRAL --> QUANTIZE_OP
    VIT --> QUANTIZE_OP
    GENERIC --> QUANTIZE_OP
    
    QUANTIZE_OP --> TAGS
    LLAMA --> SAVE_OP
    LLAMA --> LOAD_OP
    
    style REGISTRY fill:#f5f5f5
    style GET_CLASS fill:#f5f5f5
```

**Sources:** [hqq/engine/base.py:18-41]()

### Registry Methods

The `HQQWrapper` provides several class methods for registry management:

| Method | Purpose | Location |
|--------|---------|----------|
| `_get_hqq_class()` | Retrieve class from registry by architecture key | [hqq/engine/base.py:18-21]() |
| `_check_arch_support()` | Validate architecture is registered | [hqq/engine/base.py:37-41]() |
| `_get_arch_key_from_save_dir()` | Extract architecture from saved model | [hqq/engine/base.py:14-16]() |
| `get_linear_tags()` | Get layer identification patterns | [hqq/engine/base.py:100-101]() |

---

## Model Quantization Workflow

The framework integration layer orchestrates the complete quantization workflow through a consistent interface across all frameworks.

### Quantization Flow

```mermaid
flowchart TD
    START["Model Instance<br/>from framework"]
    
    CHECK_QUANT{"_is_quantizable()<br/>Has hqq_quantized attr?"}
    
    MAKE_QUANT["_make_quantizable()<br/>Add hqq_quantized=False<br/>Set base_class"]
    
    CHECK_ARCH["_check_arch_support()<br/>Validate in registry"]
    
    CHECK_ALREADY{"_check_if_already_quantized()<br/>Already quantized?"}
    
    GET_CLASS["_get_hqq_class()<br/>Get architecture class"]
    
    QUANTIZE["BaseHQQModel.quantize_model()<br/>Replace linear layers"]
    
    SET_FLAG["_set_quantized()<br/>hqq_quantized=True"]
    
    END["Quantized Model"]
    
    ERROR_ARCH["Error: Unsupported<br/>architecture"]
    ERROR_ALREADY["Error: Already<br/>quantized"]
    
    START --> CHECK_QUANT
    CHECK_QUANT -->|No| MAKE_QUANT
    CHECK_QUANT -->|Yes| CHECK_ARCH
    MAKE_QUANT --> CHECK_ARCH
    
    CHECK_ARCH -->|Not registered| ERROR_ARCH
    CHECK_ARCH -->|Registered| CHECK_ALREADY
    
    CHECK_ALREADY -->|Yes| ERROR_ALREADY
    CHECK_ALREADY -->|No| GET_CLASS
    
    GET_CLASS --> QUANTIZE
    QUANTIZE --> SET_FLAG
    SET_FLAG --> END
    
    style START fill:#f5f5f5
    style QUANTIZE fill:#f5f5f5
    style END fill:#f5f5f5
```

**Sources:** [hqq/engine/base.py:56-67]()

### Key Methods in Workflow

The `quantize_model_()` method [hqq/engine/base.py:56-67]() performs the following steps:

1. **Initialization check** via `_is_quantizable()` [hqq/engine/base.py:28-29]()
2. **Model preparation** via `_make_quantizable()` [hqq/engine/base.py:32-34]()
3. **Architecture validation** via `_check_arch_support()` [hqq/engine/base.py:37-41]()
4. **Duplicate prevention** via `_check_if_already_quantized()` [hqq/engine/base.py:44-45]()
5. **Delegation to architecture-specific implementation** via registry lookup [hqq/engine/base.py:64-66]()
6. **State update** via `_set_quantized()` [hqq/engine/base.py:52-53]()

---

## Serialization and Loading

The framework integration layer provides unified methods for saving and loading quantized models across different frameworks.

### Serialization Flow

```mermaid
graph TB
    subgraph "Saving"
        SAVE_START["Quantized Model"]
        CHECK_SAVE["_check_if_not_quantized()<br/>Validate quantized state"]
        GET_SAVE_CLASS["_get_hqq_class()<br/>Get arch class"]
        SAVE_IMPL["Architecture.save_quantized()<br/>Framework-specific save"]
        SAVE_END["Saved files:<br/>qmodel.pt, config.json"]
    end
    
    subgraph "Loading"
        LOAD_START["save_dir or HF hub"]
        DOWNLOAD["try_snapshot_download()<br/>Download if hub"]
        GET_ARCH["_get_arch_key_from_save_dir()<br/>Read config.json"]
        CHECK_LOAD["_check_arch_support()<br/>Validate support"]
        GET_LOAD_CLASS["_get_hqq_class()<br/>Get arch class"]
        LOAD_IMPL["Architecture.from_quantized()<br/>Framework-specific load"]
        MAKE_LOADABLE["_make_quantizable()<br/>quantized=True"]
        LOAD_END["Loaded Model"]
    end
    
    SAVE_START --> CHECK_SAVE
    CHECK_SAVE --> GET_SAVE_CLASS
    GET_SAVE_CLASS --> SAVE_IMPL
    SAVE_IMPL --> SAVE_END
    
    LOAD_START --> DOWNLOAD
    DOWNLOAD --> GET_ARCH
    GET_ARCH --> CHECK_LOAD
    CHECK_LOAD --> GET_LOAD_CLASS
    GET_LOAD_CLASS --> LOAD_IMPL
    LOAD_IMPL --> MAKE_LOADABLE
    MAKE_LOADABLE --> LOAD_END
    
    style SAVE_IMPL fill:#f5f5f5
    style LOAD_IMPL fill:#f5f5f5
```

**Sources:** [hqq/engine/base.py:69-97]()

### Save and Load Methods

| Method | Purpose | Parameters | Location |
|--------|---------|------------|----------|
| `save_quantized_()` | Save quantized model to disk | `model`, `save_dir` | [hqq/engine/base.py:69-72]() |
| `from_quantized()` | Load quantized model from disk/hub | `save_dir_or_hub`, `compute_dtype`, `device`, `cache_dir`, `adapter` | [hqq/engine/base.py:74-97]() |

The `from_quantized()` method supports both local directories and HuggingFace Hub paths through the `try_snapshot_download()` helper [hqq/engine/base.py:84]().

---

## Integration Selection Guide

Choose the appropriate integration pathway based on your use case:

### When to Use Each Integration

**HuggingFace Native Integration** ([4.1](#4.1))
- **Use when:** Working within standard HF workflows, want seamless compatibility with transformers ecosystem
- **Advantages:** Transparent integration, standard `save_pretrained()`/`from_pretrained()` support
- **Limitations:** Less control over quantization process, limited to HF-supported models
- **Example:** [Readme.md:84-99]()

**HQQ Library Direct** ([4.1](#4.1))
- **Use when:** Need fine-grained control, custom quantization configs, or working with non-standard models
- **Advantages:** Maximum flexibility, explicit control, supports custom per-layer configs
- **Limitations:** More verbose API, requires manual model management
- **Example:** [Readme.md:101-125]()

**vLLM Integration** ([4.2](#4.2))
- **Use when:** Deploying for production inference, need high throughput, want on-the-fly quantization
- **Advantages:** Best inference performance, supports multiple quantization modes (int8, fp8, mxfp8)
- **Limitations:** Requires vLLM setup, limited to vLLM-supported architectures
- **Example:** [Readme.md:193-219]()

**Timm Vision Models** ([4.3](#4.3))
- **Use when:** Quantizing vision models, working with image classification or detection
- **Advantages:** Vision-specific optimizations, timm ecosystem compatibility
- **Limitations:** Limited to vision architectures
- **Example:** Referenced in architecture overview

---

## Framework-Agnostic Design

HQQ's engine architecture maintains framework independence at the core quantization layer while providing framework-specific adapters at the integration layer.

### Abstraction Layers

```mermaid
graph TB
    subgraph "Application Layer"
        APP["User Application"]
    end
    
    subgraph "Framework Layer"
        FW_HF["transformers API"]
        FW_VLLM["vLLM API"]
        FW_TIMM["timm API"]
    end
    
    subgraph "Integration Layer"
        INT_HF["HQQModelForCausalLM<br/>HqqConfig"]
        INT_VLLM["set_vllm_onthefly_hqq_quant<br/>LinearMethodWithHQQ"]
        INT_TIMM["HQQtimm<br/>create_model wrapper"]
    end
    
    subgraph "Engine Layer"
        ENGINE["HQQWrapper<br/>_HQQ_REGISTRY<br/>Common interface"]
    end
    
    subgraph "Core Layer"
        CORE["BaseHQQModel<br/>quantize_model()<br/>Framework-agnostic"]
        LINEAR["HQQLinear<br/>Quantized layers"]
        QUANTIZER["Quantizer<br/>Low-level ops"]
    end
    
    APP --> FW_HF
    APP --> FW_VLLM
    APP --> FW_TIMM
    
    FW_HF --> INT_HF
    FW_VLLM --> INT_VLLM
    FW_TIMM --> INT_TIMM
    
    INT_HF --> ENGINE
    INT_VLLM --> ENGINE
    INT_TIMM --> ENGINE
    
    ENGINE --> CORE
    CORE --> LINEAR
    LINEAR --> QUANTIZER
    
    style ENGINE fill:#f5f5f5
    style CORE fill:#f5f5f5
```

**Sources:** [hqq/engine/base.py:1-102]()

This layered architecture ensures:
- **Core quantization logic** remains independent of framework specifics
- **Framework adapters** handle framework-specific model loading and saving
- **Registry pattern** enables easy addition of new architectures
- **Common interface** provides consistent API across frameworks

The `HQQWrapper` base class enforces this abstraction by delegating all model-specific operations to architecture classes while maintaining a framework-agnostic interface [hqq/engine/base.py:13-102]().

---

# Page: HuggingFace Transformers

# HuggingFace Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/engine/hf.py](hqq/engine/hf.py)
- [hqq/engine/timm.py](hqq/engine/timm.py)
- [hqq/models/base.py](hqq/models/base.py)

</details>



## Purpose and Scope

This page documents HQQ's integration with HuggingFace Transformers, covering the two primary approaches for quantizing and using transformer models: the **native Transformers integration** using `HqqConfig`, and the **HQQ library approach** using `AutoHQQHFModel`. 

For backend optimization after quantization, see [Backend Selection with prepare_for_inference](#6.1). For fine-tuning quantized models, see [PEFT and Fine-Tuning](#7). For vision models, see [Timm Vision Models](#4.3).

**Sources:** [Readme.md:83-127]()

---

## Integration Architecture Overview

HQQ provides two distinct integration pathways with HuggingFace Transformers, each with different trade-offs in terms of simplicity and control.

```mermaid
graph TB
    subgraph "User Entry Points"
        HF_API["transformers.AutoModelForCausalLM"]
        HQQ_API["hqq.models.hf.base.AutoHQQHFModel"]
    end
    
    subgraph "Configuration Layer"
        HQQ_CONFIG["transformers.HqqConfig<br/>nbits, group_size<br/>dynamic_config"]
        BASE_CONFIG["hqq.core.quantize.BaseQuantizeConfig<br/>nbits, group_size, axis"]
    end
    
    subgraph "Engine Layer"
        ENGINE["hqq.engine.hf.HQQModelForCausalLM<br/>extends AutoModelForCausalLM<br/>Registry: _HQQ_REGISTRY"]
    end
    
    subgraph "Model Management Layer"
        BASE_MODEL["hqq.models.base.BaseHQQModel<br/>quantize_model()<br/>save_quantized()<br/>from_quantized()"]
        
        ARCH_SPECIFIC["Architecture-Specific Classes<br/>LlamaHQQ<br/>MistralHQQ<br/>PhiHQQ<br/>MixtralHQQ"]
    end
    
    subgraph "Core Quantization"
        HQQLINEAR["HQQLinear<br/>Replaces nn.Linear"]
    end
    
    subgraph "Serialization Formats"
        HF_FORMAT["HF Compatible<br/>save_pretrained()<br/>from_pretrained()"]
        HQQ_FORMAT["HQQ Native<br/>qmodel.pt + config.json"]
        SAFETENSORS["SafeTensors<br/>model.safetensors"]
    end
    
    HF_API -->|"quantization_config="| HQQ_CONFIG
    HQQ_API --> BASE_CONFIG
    
    HQQ_CONFIG --> ENGINE
    ENGINE --> ARCH_SPECIFIC
    
    HQQ_API --> BASE_MODEL
    BASE_MODEL --> ARCH_SPECIFIC
    
    ARCH_SPECIFIC --> HQQLINEAR
    
    ENGINE --> HF_FORMAT
    BASE_MODEL --> HQQ_FORMAT
    BASE_MODEL --> SAFETENSORS
    
    style HQQ_CONFIG fill:#f9f9f9
    style BASE_CONFIG fill:#f9f9f9
    style ENGINE fill:#f9f9f9
    style BASE_MODEL fill:#f9f9f9
```

**Sources:** [hqq/engine/hf.py:1-74](), [hqq/models/base.py:224-543](), [Readme.md:83-127]()

---

## Native Transformers Integration (HqqConfig)

### Using HqqConfig

The simplest integration method uses HuggingFace's native `quantization_config` parameter with the `HqqConfig` class. This approach requires minimal code changes and integrates seamlessly with the standard Transformers API.

```python
from transformers import AutoModelForCausalLM, HqqConfig

# Configure quantization
quant_config = HqqConfig(nbits=4, group_size=64)

# Load and quantize in one step
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=torch.float16, 
    device_map="cuda", 
    quantization_config=quant_config
)
```

**Key characteristics:**
- Uses `transformers.HqqConfig` for configuration
- Quantization happens automatically during `from_pretrained()`
- Compatible with `save_pretrained()` and `from_pretrained()` for persistence
- Integrates with HuggingFace's device_map and distributed loading
- Simpler API but less control over the quantization process

**Sources:** [Readme.md:84-99](), [hqq/engine/hf.py:26-74]()

### HQQModelForCausalLM Engine

The `HQQModelForCausalLM` class in [hqq/engine/hf.py:26-74]() extends `transformers.AutoModelForCausalLM` and implements the `HQQWrapper` interface. It handles the native integration by:

1. Intercepting `from_pretrained()` calls to inject quantization logic
2. Validating and normalizing parameters via `_validate_params()`
3. Making models quantizable via `_make_quantizable()` which adds methods like `quantize_model()` and `save_quantized()`
4. Using a registry pattern to map model architectures to HQQ implementation classes

```mermaid
graph LR
    subgraph "Registry Pattern"
        REGISTRY["_HQQ_REGISTRY<br/>dict mapping"]
        
        LLAMA["LlamaForCausalLM → LlamaHQQ"]
        MISTRAL["MistralForCausalLM → MistralHQQ"]
        PHI["PhiForCausalLM → PhiHQQ"]
        MIXTRAL["MixtralForCausalLM → MixtralHQQ"]
    end
    
    REGISTRY --> LLAMA
    REGISTRY --> MISTRAL
    REGISTRY --> PHI
    REGISTRY --> MIXTRAL
    
    subgraph "Model Methods"
        METHODS["Methods added to model:<br/>• quantize_model()<br/>• save_quantized()<br/>• base_class<br/>• hqq_quantized"]
    end
    
    LLAMA --> METHODS
    MISTRAL --> METHODS
    PHI --> METHODS
    MIXTRAL --> METHODS
```

**Sources:** [hqq/engine/hf.py:13-74]()

### Save and Load with Native Integration

Models quantized with `HqqConfig` use standard HuggingFace serialization:

```python
# Save quantized model
model.save_pretrained(save_dir)
tokenizer.save_pretrained(save_dir)

# Load quantized model
model = AutoModelForCausalLM.from_pretrained(
    save_dir,
    device_map="cuda"
)
```

**Important:** Models saved with the native integration are only compatible with `from_pretrained()`, not with HQQ library's `from_quantized()` method.

**Sources:** [Readme.md:99](), [hqq/engine/hf.py:64-68]()

---

## HQQ Library Integration (AutoHQQHFModel)

### Overview

The `AutoHQQHFModel` class provides more explicit control over the quantization process. Unlike the native integration which quantizes during model loading, this approach loads the model first and then quantizes it as a separate step.

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig

# Load model (unquantized)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=torch.float16
)

# Quantize as separate step
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=torch.float16, 
    device='cuda'
)
```

**Key characteristics:**
- Uses `hqq.core.quantize.BaseQuantizeConfig` for configuration
- Explicit quantization step via `quantize_model()`
- More control over device placement and multi-GPU distribution
- Supports custom per-layer quantization configurations
- Different serialization formats (HQQ native, SafeTensors)

**Sources:** [Readme.md:102-112](), [examples/hqq_lib_demo.py:12-23]()

### Quantization Process Flow

```mermaid
flowchart TB
    START["Load unquantized model<br/>AutoModelForCausalLM.from_pretrained()"]
    
    SETUP["BaseHQQModel.setup_model()<br/>• autoname_modules()<br/>• set_auto_linear_tags()"]
    
    CONFIG_CHECK{"Quantization Config<br/>Type"}
    
    PER_LAYER["Per-layer config<br/>dict with linear_tags as keys"]
    UNIFORM["Uniform config<br/>BaseQuantizeConfig"]
    
    DEVICE_MAP["Device Map Setup<br/>• Single device (str)<br/>• Multiple devices (list)<br/>• Custom mapping (dict)"]
    
    PATCH["BasePatch.patch_model()<br/>• Iterate through linear layers<br/>• Replace nn.Linear with HQQLinear<br/>• Apply quant_config per layer"]
    
    DEVICE_HOOK["Multi-GPU Hooks<br/>forward_device_hooked()<br/>Auto device switching"]
    
    QUANTIZED["Quantized Model<br/>model.hqq_quantized = True"]
    
    START --> SETUP
    SETUP --> CONFIG_CHECK
    
    CONFIG_CHECK -->|"keys match linear_tags"| PER_LAYER
    CONFIG_CHECK -->|"otherwise"| UNIFORM
    
    PER_LAYER --> DEVICE_MAP
    UNIFORM --> DEVICE_MAP
    
    DEVICE_MAP --> PATCH
    PATCH --> DEVICE_HOOK
    DEVICE_HOOK --> QUANTIZED
```

**Sources:** [hqq/models/base.py:266-401]()

### Device Management and Multi-GPU Support

The `quantize_model()` method supports three device specification modes:

| Mode | Input Type | Example | Use Case |
|------|------------|---------|----------|
| Single Device | `str` | `device="cuda"` | Single GPU quantization |
| Multiple Devices | `list` | `device=["cuda:0", "cuda:1"]` | Automatic distribution across GPUs |
| Custom Mapping | `dict` | `device={"model.layers.0": "cuda:0", ...}` | Fine-grained control over layer placement |

When using multiple devices, the system automatically:
1. Identifies model blocks (typically `model.layers.[i]`)
2. Distributes blocks across devices
3. Injects device hooks via `forward_device_hooked()` to move tensors between devices during forward passes

**Sources:** [hqq/models/base.py:307-395]()

### Linear Layer Tags

The `linear_tags` attribute identifies quantizable layers in the model. These are extracted automatically using `get_linear_tags_from_model()` which:

1. Scans all `named_modules()` in the model
2. Filters for modules in `_QUANT_LAYERS` (nn.Linear, HQQLinear, etc.)
3. Converts full names to tags via `name_to_linear_tag()`: `"model.layers.31.self_attn.k_proj"` → `"self_attn.k_proj"`

Example linear tags for Llama models:
- `"self_attn.q_proj"`
- `"self_attn.k_proj"`
- `"self_attn.v_proj"`
- `"self_attn.o_proj"`
- `"mlp.gate_proj"`
- `"mlp.up_proj"`
- `"mlp.down_proj"`

**Sources:** [hqq/models/base.py:60-86](), [hqq/models/base.py:165-174]()

---

## Serialization Formats

### HQQ Native Format (save_quantized / from_quantized)

The HQQ native format stores models in a custom format optimized for HQQ:

```python
# Save in HQQ native format
AutoHQQHFModel.save_quantized(model, save_dir)

# Load from HQQ native format
model = AutoHQQHFModel.from_quantized(
    save_dir,
    compute_dtype=torch.float16,
    device="cuda"
)
```

**File structure:**
- `config.json` - Model architecture configuration
- `qmodel.pt` - Quantized weights and metadata

**Key characteristics:**
- Stores weights via `serialize_weights()` which iterates through named modules
- Each `HQQLinear` layer stores: `W_q` (quantized weights), `meta` (scale, zero-point)
- Module hierarchy preserved via dictionary keys
- Only compatible with `from_quantized()`, not `from_pretrained()`

**Sources:** [hqq/models/base.py:424-435](), [hqq/models/base.py:463-543]()

### Serialization Process

```mermaid
graph TB
    MODEL["Quantized Model"]
    
    subgraph "serialize_weights()"
        ITERATE["Iterate named_modules()"]
        
        FILTER["Filter: skip ignore_layers"]
        
        STATE["Get module.state_dict()"]
        
        WEIGHTS["Build weights dict<br/>{module_name: state_dict}"]
    end
    
    subgraph "HQQLinear State"
        WQ["W_q: packed quantized weights"]
        META["meta: scale, zero_point, shape"]
        BIAS["bias (optional)"]
    end
    
    subgraph "Other Layers State"
        PARAMS["weight, bias, etc."]
    end
    
    SAVE["torch.save(weights, qmodel.pt)"]
    
    MODEL --> ITERATE
    ITERATE --> FILTER
    FILTER --> STATE
    STATE --> WEIGHTS
    
    STATE -.->|"if HQQLinear"| WQ
    STATE -.->|"if HQQLinear"| META
    STATE -.->|"if HQQLinear"| BIAS
    
    STATE -.->|"other layers"| PARAMS
    
    WEIGHTS --> SAVE
```

**Sources:** [hqq/models/base.py:404-422]()

### SafeTensors Format (save_to_safetensors)

For maximum compatibility with HuggingFace Hub and vLLM, use SafeTensors format:

```python
# Save as SafeTensors
AutoHQQHFModel.save_to_safetensors(
    model, 
    save_dir,
    num_blocks_per_file=5
)
```

**Key characteristics:**
- Splits large models into multiple `.safetensors` files
- Creates `model.safetensors.index.json` with weight mapping
- Compatible with `transformers.from_pretrained()` and vLLM
- Preserves full model state including quantized layers

The method:
1. Extracts `model.state_dict()` including all quantized weights
2. Groups layers by blocks (`model.layers.[i]`)
3. Chunks weights across files based on `num_blocks_per_file`
4. Generates index mapping each weight to its file

**Sources:** [hqq/models/base.py:545-647](), [Readme.md:120-121]()

---

## Custom Per-Layer Quantization

Both integration methods support per-layer quantization configurations, allowing different quantization settings for different layer types.

### With HqqConfig (Native)

```python
from transformers import HqqConfig

# Define configs for different layer types
q4_config = {'nbits': 4, 'group_size': 64}
q3_config = {'nbits': 3, 'group_size': 32}

# Apply different configs to different layers
quant_config = HqqConfig(dynamic_config={
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
})
```

**Sources:** [Readme.md:158-174]()

### With AutoHQQHFModel (Library)

```python
from hqq.core.quantize import BaseQuantizeConfig

# Define configs
q4_config = BaseQuantizeConfig(nbits=4, group_size=64)
q3_config = BaseQuantizeConfig(nbits=3, group_size=32)

# Create mapping
quant_config = {
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
}

AutoHQQHFModel.quantize_model(model, quant_config=quant_config, ...)
```

**Key points:**
- Use layer tags (from `model.linear_tags`) as dictionary keys
- Layers not specified in the config use `None` (remain unquantized)
- Set a layer to `None` explicitly to skip quantization

**Sources:** [Readme.md:176-191](), [hqq/models/base.py:283-289]()

### Per-Layer Configuration Logic

```mermaid
graph TB
    QUANT_CONFIG["quant_config input"]
    
    CHECK{"Config keys match<br/>linear_tags?"}
    
    EXPLICIT["Per-layer mode:<br/>patch_params = {tag: None for tag in linear_tags}<br/>patch_params.update(quant_config)"]
    
    UNIFORM["Uniform mode:<br/>patch_params = {tag: quant_config for tag in linear_tags}"]
    
    PATCH["patch_linearlayers()"]
    
    LAYER_ITERATE["For each linear layer"]
    
    TAG_LOOKUP["Get linear_tag from layer name"]
    
    PARAM_GET["patch_param = patch_params[linear_tag]"]
    
    DECIDE{"patch_param<br/>is None?"}
    
    SKIP["Keep as nn.Linear<br/>or convert to compute_dtype"]
    
    QUANTIZE["Replace with HQQLinear<br/>using patch_param config"]
    
    QUANT_CONFIG --> CHECK
    
    CHECK -->|"Yes"| EXPLICIT
    CHECK -->|"No"| UNIFORM
    
    EXPLICIT --> PATCH
    UNIFORM --> PATCH
    
    PATCH --> LAYER_ITERATE
    LAYER_ITERATE --> TAG_LOOKUP
    TAG_LOOKUP --> PARAM_GET
    PARAM_GET --> DECIDE
    
    DECIDE -->|"Yes"| SKIP
    DECIDE -->|"No"| QUANTIZE
```

**Sources:** [hqq/models/base.py:282-289](), [hqq/models/base.py:134-161]()

---

## Model Architecture Support

HQQ uses a registry pattern to support different transformer architectures. Each architecture has a dedicated implementation class that extends `BaseHQQModel` with architecture-specific logic.

### Supported Architectures

| Architecture | Config Key | HQQ Class | Module Path |
|--------------|------------|-----------|-------------|
| Llama | `LlamaForCausalLM` | `LlamaHQQ` | `hqq.models.hf.llama` |
| Mistral | `MistralForCausalLM` | `MistralHQQ` | `hqq.models.hf.mistral` |
| Mixtral | `MixtralForCausalLM` | `MixtralHQQ` | `hqq.models.hf.mixtral` |
| Phi | `PhiForCausalLM` | `PhiHQQ` | `hqq.models.hf.phi` |

The registry is defined in [hqq/engine/hf.py:13-17]() as `_HQQ_REGISTRY`.

### Registry Resolution Process

```mermaid
graph LR
    MODEL["model.config.architectures[0]"]
    
    REGISTRY["_HQQ_REGISTRY lookup"]
    
    HQQ_CLASS["Architecture-specific<br/>HQQ class"]
    
    METHODS["Class methods:<br/>• cache_model()<br/>• create_model()<br/>• get_linear_tags()"]
    
    BASE["BaseHQQModel<br/>common methods:<br/>• quantize_model()<br/>• save_quantized()<br/>• from_quantized()"]
    
    MODEL --> REGISTRY
    REGISTRY --> HQQ_CLASS
    HQQ_CLASS --> METHODS
    HQQ_CLASS -.->|"inherits"| BASE
```

**Sources:** [hqq/engine/hf.py:8-27](), [hqq/models/base.py:224-543]()

### Architecture-Specific Classes

Each architecture class implements:

1. **`cache_model(model, save_dir)`**: Saves model config (typically `model.config.to_json_file()`)
2. **`create_model(save_dir, kwargs)`**: Creates empty model from config for loading weights
3. **`get_linear_tags()`**: Returns default linear tags for the architecture (optional)

These methods allow the base quantization and serialization logic in `BaseHQQModel` to work across different architectures.

**Sources:** [hqq/models/base.py:228-237]()

---

## Complete Usage Example

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference

# Configuration
model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'
device = 'cuda:0'
compute_dtype = torch.bfloat16

# Load unquantized model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype,
    attn_implementation="sdpa"
)

# Quantize
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=compute_dtype,
    device=device
)

# Optimize for inference
prepare_for_inference(model, backend="torchao_int4")

# Generate
inputs = tokenizer("Write an essay about large language models.", return_tensors="pt")
outputs = model.generate(**inputs.to(device), max_new_tokens=512)
print(tokenizer.decode(outputs[0]))

# Save
save_dir = "./quantized_model"
AutoHQQHFModel.save_quantized(model, save_dir)
tokenizer.save_pretrained(save_dir)

# Load later
model = AutoHQQHFModel.from_quantized(
    save_dir,
    compute_dtype=compute_dtype,
    device=device
)
```

**Sources:** [examples/hqq_lib_demo.py:1-62]()

---

## Summary Table: Native vs Library Integration

| Aspect | Native (HqqConfig) | Library (AutoHQQHFModel) |
|--------|-------------------|--------------------------|
| **Import** | `from transformers import HqqConfig` | `from hqq.models.hf.base import AutoHQQHFModel` |
| **Config Class** | `HqqConfig` | `BaseQuantizeConfig` |
| **Quantization** | Automatic during `from_pretrained()` | Explicit via `quantize_model()` |
| **Save Method** | `model.save_pretrained()` | `AutoHQQHFModel.save_quantized()` |
| **Load Method** | `AutoModelForCausalLM.from_pretrained()` | `AutoHQQHFModel.from_quantized()` |
| **Format Compatibility** | HuggingFace standard | HQQ native or SafeTensors |
| **Multi-GPU Control** | Via `device_map` parameter | Via `device` parameter (str/list/dict) |
| **Simplicity** | Higher (fewer steps) | Lower (more explicit control) |
| **Flexibility** | Lower | Higher |

**Sources:** [Readme.md:83-127](), [hqq/models/base.py:266-543]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/vllm.py](examples/vllm.py)
- [hqq/utils/aria.py](hqq/utils/aria.py)
- [hqq/utils/vllm.py](hqq/utils/vllm.py)

</details>



## Purpose and Scope

This document describes how HQQ integrates with [vLLM](https://github.com/vllm-project/vllm), a high-throughput inference engine. The integration supports both **on-the-fly quantization** (quantizing models during vLLM initialization) and **pre-quantized models** (loading models that were quantized offline).

For general HQQ quantization concepts, see [Core Quantization System](#3). For backend optimization details, see [Backend Reference](#8). For saving pre-quantized models compatible with vLLM, see [Saving and Loading](#5.2).

---

## Integration Architecture

The vLLM integration follows vLLM's quantization plugin system, registering HQQ as a quantization configuration that vLLM can recognize and use. The integration provides multiple pathways depending on whether models are quantized on-the-fly or pre-quantized.

### System Components

```mermaid
graph TB
    subgraph "User Interface"
        SET_QUANT["set_vllm_onthefly_hqq_quant()"]
        VLLM_LLM["vllm.LLM(model_id)"]
    end
    
    subgraph "vLLM Integration Layer"
        ONTHEFLY_CONFIG["HQQOnTheFlyConfig"]
        PREQUANT_CONFIGS["Pre-quantized Configs:<br/>HQQMarlinPrequantizedConfig<br/>HQQGemLitePrequantizedConfig<br/>HQQPytorchPrequantizedConfig"]
    end
    
    subgraph "Linear Method Implementations"
        ONTHEFLY_METHOD["HQQOnTheFlyMethod"]
        GEMLITE_LINEAR["HQQGemLiteVLLMLinear"]
        PYTORCH_LINEAR["HQQPytorchVLLMLinear"]
        MARLIN_LINEAR["HQQMarlinLinear"]
    end
    
    subgraph "Backend Execution"
        GEMLITE["GemLiteLinear<br/>Triton kernels"]
        HQQLINEAR["HQQLinear<br/>PyTorch backend"]
        MARLIN["Marlin<br/>Pre-packed format"]
    end
    
    subgraph "Weight Management"
        WEIGHT_PARAM["HQQweightParameter<br/>HQQOnTheFlyweightParameter"]
        WEIGHT_LOADER["Weight Loading:<br/>load_merged_column_weight<br/>load_row_parallel_weight<br/>load_qkv_weight"]
    end
    
    SET_QUANT -->|"patches LinearBase.__init__"| ONTHEFLY_CONFIG
    VLLM_LLM -->|"reads config from model"| PREQUANT_CONFIGS
    
    ONTHEFLY_CONFIG -->|"creates"| ONTHEFLY_METHOD
    PREQUANT_CONFIGS -->|"creates"| GEMLITE_LINEAR
    PREQUANT_CONFIGS -->|"creates"| PYTORCH_LINEAR
    PREQUANT_CONFIGS -->|"creates"| MARLIN_LINEAR
    
    ONTHEFLY_METHOD -->|"quantizes to"| GEMLITE
    ONTHEFLY_METHOD -->|"quantizes to"| HQQLINEAR
    GEMLITE_LINEAR -->|"uses"| GEMLITE
    PYTORCH_LINEAR -->|"uses"| HQQLINEAR
    MARLIN_LINEAR -->|"uses"| MARLIN
    
    ONTHEFLY_METHOD -.->|"manages"| WEIGHT_PARAM
    GEMLITE_LINEAR -.->|"manages"| WEIGHT_PARAM
    PYTORCH_LINEAR -.->|"manages"| WEIGHT_PARAM
    WEIGHT_PARAM -.->|"implements"| WEIGHT_LOADER
```

**Sources:** [hqq/utils/vllm.py:1-919](), [Readme.md:193-219]()

---

## Quantization Configuration Classes

HQQ provides multiple configuration classes for different use cases:

| Configuration Class | Purpose | Registration Name | Use Case |
|-------------------|---------|-------------------|----------|
| `HQQOnTheFlyConfig` | On-the-fly quantization | `hqq_onthefly` | Quantize during vLLM initialization |
| `HQQGemLiteConfig` | Pre-quantized GemLite | `hqq_gemlite` | Load pre-quantized models with GemLite backend |
| `HQQPytorchConfig` | Pre-quantized PyTorch | `hqq_torch` | Load pre-quantized models with PyTorch backend |
| `HQQMarlinConfig` | Pre-quantized Marlin | `hqq_marlin` | Load pre-quantized models in Marlin format |

### Configuration Parameters

```mermaid
graph LR
    subgraph "HQQOnTheFlyConfig Parameters"
        WEIGHT_BITS["weight_bits<br/>1, 2, 4, 8"]
        GROUP_SIZE["group_size<br/>32, 64, 128, None"]
        QUANT_MODE["quant_mode<br/>int8_weightonly<br/>int4_weightonly<br/>int8_dynamic<br/>fp8_dynamic<br/>mxfp8_dynamic<br/>mxfp4_weightonly<br/>mxfp4_dynamic<br/>nvfp4_dynamic"]
        SKIP_MODULES["skip_modules<br/>['lm_head', 'visual', 'vision']"]
    end
    
    subgraph "Base Config Parameters"
        WEIGHT_BITS_BASE["weight_bits<br/>Bits per weight"]
        GROUP_SIZE_BASE["group_size<br/>Quantization group size"]
        AXIS["axis<br/>0 or 1"]
        SKIP_MODULES_BASE["skip_modules<br/>Layers to skip"]
    end
```

**Sources:** [hqq/utils/vllm.py:578-643](), [hqq/utils/vllm.py:184-231]()

---

## On-the-Fly Quantization

On-the-fly quantization quantizes models as they are loaded into vLLM, eliminating the need to save quantized checkpoints.

### Entry Point and Workflow

```mermaid
sequenceDiagram
    participant User
    participant set_vllm_onthefly_hqq_quant
    participant LinearBase.__init__
    participant HQQOnTheFlyConfig
    participant HQQOnTheFlyMethod
    participant Backend as "Backend (GemLite/HQQLinear)"
    
    User->>set_vllm_onthefly_hqq_quant: Call with weight_bits, group_size, quant_mode
    set_vllm_onthefly_hqq_quant->>LinearBase.__init__: Patch to inject HQQOnTheFlyConfig
    User->>vllm.LLM: Create LLM instance
    vllm.LLM->>LinearBase.__init__: Initialize linear layers
    LinearBase.__init__->>HQQOnTheFlyConfig: Create config instance
    HQQOnTheFlyConfig->>HQQOnTheFlyMethod: get_quant_method()
    HQQOnTheFlyMethod->>HQQOnTheFlyMethod: create_weights()
    Note over HQQOnTheFlyMethod: Registers weight parameter
    vllm.LLM->>HQQOnTheFlyMethod: Load original weights
    HQQOnTheFlyMethod->>HQQOnTheFlyMethod: process_weights_after_loading()
    HQQOnTheFlyMethod->>Backend: Quantize weights
    Backend-->>HQQOnTheFlyMethod: Return quantized layer
    HQQOnTheFlyMethod->>HQQOnTheFlyMethod: Compile forward pass (optional)
```

**Sources:** [hqq/utils/vllm.py:836-868](), [hqq/utils/vllm.py:645-801]()

### Usage Example

The basic usage pattern:

```python
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant

# Configure on-the-fly quantization before creating vLLM instance
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='int4_weightonly',
    skip_modules=['lm_head', 'visual', 'vision']
)

# Create vLLM instance - quantization happens automatically
llm = vllm.LLM(model="meta-llama/Llama-3.1-8B-Instruct")
```

**Sources:** [Readme.md:197-219](), [examples/vllm.py:1-21]()

---

## Quantization Modes

HQQ supports multiple quantization modes in vLLM, each with different characteristics:

### Integer Quantization Modes

| Mode | Weight Bits | Activation | Description |
|------|------------|------------|-------------|
| `int8_weightonly` | 8-bit | FP16/BF16 | A16W8 - INT8 weight-only quantization |
| `int4_weightonly` | 4-bit | FP16/BF16 | A16W4 - HQQ weight-only quantization |
| `int8_dynamic` | 8-bit | 8-bit | A8W8 - INT8 × INT8 dynamic quantization |

### Floating Point Quantization Modes

| Mode | Weight Bits | Activation | Description |
|------|------------|------------|-------------|
| `fp8_dynamic` | 8-bit | 8-bit | A8W8 - FP8 × FP8 dynamic quantization |
| `mxfp8_dynamic` | 8-bit | 8-bit | MXFP8 × MXFP8 dynamic (group_size controls post_scale) |
| `mxfp4_weightonly` | 4-bit | FP16/BF16 | A16W4 - MXFP4 weight-only |
| `mxfp4_dynamic` | 4-bit | 4-bit | A4W4 - MXFP4 × MXFP4 dynamic |
| `nvfp4_dynamic` | 4-bit | 4-bit | A4W4 - NVFP4 × NVFP4 dynamic |

### Mode-Specific Processing

```mermaid
graph TB
    subgraph "Weight Processing by Mode"
        WEIGHT["Original FP Weights"]
        
        CHECK_BITS{"weight_bits?"}
        
        INT8["8-bit Processing"]
        INT4["4-bit Processing"]
        
        CHECK_MODE_8{"quant_mode?"}
        CHECK_MODE_4{"quant_mode?"}
        
        GEMLITE_INT8["GemLite A16W8/A8W8/MXFP8"]
        HQQLINEAR_INT8["HQQLinear INT8"]
        
        MXFP_CHECK{"MXFP/NVFP?"}
        GEMLITE_MXFP["GemLite MXFP/NVFP"]
        HQQLINEAR_INT4["HQQLinear INT4"]
        GEMLITE_INT4["GemLite A16Wn"]
    end
    
    WEIGHT --> CHECK_BITS
    CHECK_BITS -->|"8"| INT8
    CHECK_BITS -->|"4"| INT4
    
    INT8 --> CHECK_MODE_8
    CHECK_MODE_8 -->|"dynamic/fp8/mxfp8"| GEMLITE_INT8
    CHECK_MODE_8 -->|"weightonly"| HQQLINEAR_INT8
    
    INT4 --> CHECK_MODE_4
    CHECK_MODE_4 --> MXFP_CHECK
    MXFP_CHECK -->|"Yes"| GEMLITE_MXFP
    MXFP_CHECK -->|"No"| HQQLINEAR_INT4
    HQQLINEAR_INT4 --> GEMLITE_INT4
```

**Sources:** [hqq/utils/vllm.py:701-778](), [Readme.md:203-216]()

---

## Backend Selection

The vLLM integration uses a global backend selector that determines which execution backend to use:

### Backend Enum

The `VLLM_HQQ_BACKEND` enum defines available backends:

```python
class VLLM_HQQ_BACKEND:
    MARLIN = HQQMarlinConfig
    GEMLITE = HQQGemLiteConfig
    PYTORCH = HQQPytorchConfig
```

The default backend is `GEMLITE` [hqq/utils/vllm.py:570]().

### Backend Selection Logic

```mermaid
graph TB
    START["process_weights_after_loading()"]
    
    CHECK_BACKEND{"DEFAULT_VLLM_HQQ_BACKEND"}
    
    MARLIN_PATH["Marlin Backend"]
    GEMLITE_PATH["GemLite Backend"]
    PYTORCH_PATH["PyTorch Backend"]
    
    CHECK_8BIT{"weight_bits == 8"}
    CHECK_4BIT{"weight_bits == 4"}
    
    GEMLITE_8BIT["GemLite 8-bit processors<br/>A8W8/A16W8/MXFP8"]
    HQQLINEAR_8BIT["HQQLinear 8-bit"]
    
    GEMLITE_4BIT["GemLite 4-bit processors<br/>MXFP4/NVFP4/A16Wn"]
    HQQLINEAR_4BIT["HQQLinear 4-bit"]
    
    FALLBACK["Fallback to PyTorch"]
    
    START --> CHECK_BACKEND
    CHECK_BACKEND -->|"MARLIN"| MARLIN_PATH
    CHECK_BACKEND -->|"GEMLITE"| GEMLITE_PATH
    CHECK_BACKEND -->|"PYTORCH"| PYTORCH_PATH
    
    GEMLITE_PATH --> CHECK_8BIT
    CHECK_8BIT -->|"Yes"| GEMLITE_8BIT
    CHECK_8BIT -->|"No"| CHECK_4BIT
    
    CHECK_4BIT -->|"Yes"| GEMLITE_4BIT
    
    GEMLITE_8BIT -.->|"Exception"| FALLBACK
    GEMLITE_4BIT -.->|"Exception"| FALLBACK
    
    PYTORCH_PATH --> HQQLINEAR_8BIT
    PYTORCH_PATH --> HQQLINEAR_4BIT
    
    FALLBACK --> HQQLINEAR_8BIT
    FALLBACK --> HQQLINEAR_4BIT
```

**Sources:** [hqq/utils/vllm.py:685-788](), [hqq/utils/vllm.py:564-571]()

### Changing the Backend

```python
from hqq.utils.vllm import set_vllm_hqq_backend, VLLM_HQQ_BACKEND

# Set backend before loading model
set_vllm_hqq_backend(VLLM_HQQ_BACKEND.PYTORCH)
```

**Sources:** [hqq/utils/vllm.py:825-832]()

---

## Pre-Quantized Model Integration

HQQ can load models that were quantized offline and saved in HQQ format. This requires specific configuration classes registered with vLLM.

### Configuration Classes for Pre-Quantized Models

```mermaid
graph TB
    subgraph "Base Configuration"
        BASE["HQQBaseVLLMConfig"]
        BASE_LINEAR["HQQBaseVLLMLinear"]
    end
    
    subgraph "Specialized Configurations"
        PYTORCH_CONFIG["HQQPytorchConfig<br/>@register: hqq_torch"]
        GEMLITE_CONFIG["HQQGemLiteConfig<br/>@register: hqq_gemlite"]
        MARLIN_CONFIG["HQQMarlinConfig<br/>@register: hqq_marlin"]
    end
    
    subgraph "Linear Method Implementations"
        PYTORCH_LINEAR["HQQPytorchVLLMLinear"]
        GEMLITE_LINEAR["HQQGemLiteVLLMLinear"]
        MARLIN_LINEAR["HQQMarlinLinear"]
    end
    
    BASE --> PYTORCH_CONFIG
    BASE --> GEMLITE_CONFIG
    
    PYTORCH_CONFIG --> PYTORCH_LINEAR
    GEMLITE_CONFIG --> GEMLITE_LINEAR
    MARLIN_CONFIG --> MARLIN_LINEAR
    
    BASE_LINEAR --> PYTORCH_LINEAR
    BASE_LINEAR --> GEMLITE_LINEAR
```

**Sources:** [hqq/utils/vllm.py:174-178](), [hqq/utils/vllm.py:410-414](), [hqq/utils/vllm.py:502-506]()

### Weight Loading Architecture

Pre-quantized models use custom parameter classes to handle different parallelization strategies:

```mermaid
graph TB
    subgraph "Parameter Classes"
        BASE_PARAM["BasevLLMParameter"]
        PACKED_PARAM["PackedvLLMParameter"]
        HQQ_WEIGHT["HQQweightParameter"]
        HQQ_SCALE["HQQZeroScaleParameter"]
        HQQ_EMPTY["HQQEmptyParameter"]
    end
    
    subgraph "Weight Loading Methods"
        MERGED_COL["load_merged_column_weight()"]
        ROW_PARALLEL["load_row_parallel_weight()"]
        QKV["load_qkv_weight()"]
    end
    
    subgraph "Weight Transformations"
        UNPACK["Quantizer.unpack()"]
        RESHAPE["Reshape operations"]
        GPTQ_PACK["gptq_pack()"]
    end
    
    BASE_PARAM --> PACKED_PARAM
    PACKED_PARAM --> HQQ_WEIGHT
    PACKED_PARAM --> HQQ_SCALE
    BASE_PARAM --> HQQ_EMPTY
    
    HQQ_WEIGHT --> MERGED_COL
    HQQ_WEIGHT --> ROW_PARALLEL
    HQQ_WEIGHT --> QKV
    
    MERGED_COL --> UNPACK
    ROW_PARALLEL --> UNPACK
    QKV --> UNPACK
    
    UNPACK --> RESHAPE
    RESHAPE --> GPTQ_PACK
```

**Sources:** [hqq/utils/vllm.py:111-151](), [hqq/utils/vllm.py:257-328]()

---

## Weight Unpacking and Packing

The vLLM integration handles conversion between HQQ's packed format and formats suitable for different backends.

### Unpacking Process

HQQ weights are stored in a packed format where multiple low-bit values are packed into larger integer types. The unpacking process:

1. **Read packed weights** from `layer.W_q` (packed as int32)
2. **Unpack to uint8** using bit shifts and masks
3. **Reshape** according to parallelization strategy
4. **Repack** in target format (e.g., GPTQ format for GemLite)

### Optimized Unpacking Functions

```mermaid
graph LR
    subgraph "Unpacking Implementations"
        TORCH_UNPACK["Torch Implementation<br/>Shifts and masks"]
        GEMLITE_UNPACK["GemLite Triton Implementation<br/>unpack_over_rows_triton()"]
    end
    
    subgraph "Usage"
        CHECK_GEMLITE{"GemLite<br/>available?"}
        UNPACK_ROWS["unpack_rows()"]
    end
    
    UNPACK_ROWS --> CHECK_GEMLITE
    CHECK_GEMLITE -->|"Yes"| GEMLITE_UNPACK
    CHECK_GEMLITE -->|"No"| TORCH_UNPACK
```

**Sources:** [hqq/utils/vllm.py:53-100](), [hqq/utils/vllm.py:79-89]()

### GPTQ Packing

For backends like GemLite that expect GPTQ-style packing, HQQ uses optimized packing functions:

```python
def gptq_pack(q_w: torch.Tensor, num_bits: int, size_k: int, size_n: int):
    # When GemLite is available, uses Triton kernel
    out = gemlite.bitpack.pack_weights_over_rows_triton(
        q_w, num_bits, packing_bitwidth=32, transpose=False
    )[0]
    return out
```

**Sources:** [hqq/utils/vllm.py:80-88]()

---

## Process Flow: On-the-Fly Quantization

The complete process for on-the-fly quantization:

```mermaid
sequenceDiagram
    participant User
    participant vLLM
    participant HQQOnTheFlyMethod
    participant HQQLinear
    participant GemLite
    
    Note over User: Before creating vLLM.LLM
    User->>set_vllm_onthefly_hqq_quant: Configure quantization
    
    Note over User: Create vLLM instance
    User->>vLLM: LLM(model_id)
    
    loop For each linear layer
        vLLM->>HQQOnTheFlyMethod: create_weights()
        HQQOnTheFlyMethod-->>vLLM: Register weight parameter
        
        vLLM->>HQQOnTheFlyMethod: Load FP weights
        
        vLLM->>HQQOnTheFlyMethod: process_weights_after_loading()
        
        alt weight_bits == 8
            HQQOnTheFlyMethod->>GemLite: Create A16W8/A8W8 processor
            GemLite-->>HQQOnTheFlyMethod: Quantized layer
        else weight_bits == 4 and MXFP/NVFP
            HQQOnTheFlyMethod->>GemLite: Create MXFP/NVFP processor
            GemLite-->>HQQOnTheFlyMethod: Quantized layer
        else weight_bits == 4 and INT mode
            HQQOnTheFlyMethod->>HQQLinear: Quantize with HQQ
            HQQLinear-->>HQQOnTheFlyMethod: HQQLinear layer
            HQQOnTheFlyMethod->>GemLite: Convert to GemLite A16Wn
            GemLite-->>HQQOnTheFlyMethod: Optimized layer
        end
        
        opt Compilation enabled
            HQQOnTheFlyMethod->>HQQOnTheFlyMethod: torch.compile(layer.forward)
        end
        
        HQQOnTheFlyMethod->>HQQOnTheFlyMethod: Delete original weights
    end
    
    vLLM-->>User: Quantized model ready
```

**Sources:** [hqq/utils/vllm.py:685-788]()

---

## Layer Skipping

Both on-the-fly and pre-quantized configurations support skipping specific modules:

```python
# Skip vision-related layers and language model head
skip_modules = ['lm_head', 'visual', 'vision']

set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='int4_weightonly',
    skip_modules=skip_modules
)
```

### Skip Logic Implementation

```mermaid
graph TB
    CHECK_SKIP["is_layer_skipped(prefix)"]
    SPLIT["Split prefix by '.'"]
    CHECK_MATCH{"Any skip_module<br/>in components?"}
    RETURN_UNQUANT["Return UnquantizedLinearMethod()"]
    RETURN_QUANT["Return HQQ LinearMethod"]
    
    CHECK_SKIP --> SPLIT
    SPLIT --> CHECK_MATCH
    CHECK_MATCH -->|"Yes"| RETURN_UNQUANT
    CHECK_MATCH -->|"No"| RETURN_QUANT
```

**Sources:** [hqq/utils/vllm.py:233-240](), [hqq/utils/vllm.py:626-633]()

---

## PyTorch Backend Implementation

The PyTorch backend for vLLM uses pure PyTorch operations with optional compilation.

### Weight Processing

```mermaid
graph TB
    LOAD["Load packed weights"]
    UNPACK["Unpack using unpack_rows()"]
    RESHAPE["Reshape: T.reshape(-1, group_size)"]
    REPACK["Repack using Quantizer.pack()"]
    STORE["Store as nn.Parameter"]
    
    LOAD --> UNPACK
    UNPACK --> RESHAPE
    RESHAPE --> REPACK
    REPACK --> STORE
```

### Dequantization

The PyTorch backend uses a compiled dequantization function:

```python
@torch.compile()
def dequantize(self, layer):
    scale = layer.scale.view(-1, 1)
    zero = layer.zero.view(-1, 1)
    group_size = self.quant_config.group_size
    
    W_q = Quantizer.unpack[self.quant_config.packing](
        layer.W_q, dtype=layer.compute_dtype
    )
    W_q = W_q.view(-1, group_size)
    W_r = ((W_q - zero) * scale).view(layer.current_shape)
    return W_r
```

**Sources:** [hqq/utils/vllm.py:438-451](), [hqq/utils/vllm.py:422-436]()

---

## GemLite Backend Implementation

The GemLite backend uses Triton kernels for optimized inference.

### Initialization Process

```mermaid
graph TB
    CREATE["process_weights_after_loading()"]
    UNPACK_WEIGHTS["Unpack weights<br/>unpack(layer, dtype=uint8)"]
    INIT_GEMLITE["Initialize GemLiteLinear<br/>in_features, out_features, dtype"]
    PACK["gemlite_linear.pack()<br/>W_q, scale, zero, bias"]
    REPLACE["Replace layer parameters<br/>layer.gemlite_linear"]
    CLEANUP["Delete W_q, scale, zero<br/>torch.cuda.empty_cache()"]
    
    CREATE --> UNPACK_WEIGHTS
    UNPACK_WEIGHTS --> INIT_GEMLITE
    INIT_GEMLITE --> PACK
    PACK --> REPLACE
    REPLACE --> CLEANUP
```

**Sources:** [hqq/utils/vllm.py:517-545]()

### Forward Pass

The GemLite backend simply delegates to the GemLite linear layer:

```python
def apply(self, layer: torch.nn.Module, x: torch.Tensor, 
          bias: Optional[torch.Tensor] = None) -> torch.Tensor:
    out = layer.gemlite_linear(x)
    if bias is not None:
        out += bias
    return out
```

**Sources:** [hqq/utils/vllm.py:547-558]()

---

## Compilation Options

The vLLM integration supports optional compilation of forward passes:

```python
# Global compilation options
COMPILE_OPTIONS = {}  # {"mode": "max-autotune-no-cudagraphs"}

# Enable/disable compilation
HQQOnTheFlyMethod.enable_compile = True
```

When enabled, the forward pass of each quantized layer is compiled:

```python
if HQQOnTheFlyMethod.enable_compile:
    layer.quant_layer.forward = torch.compile(
        layer.quant_layer.forward, **COMPILE_OPTIONS
    )
```

**Sources:** [hqq/utils/vllm.py:571](), [hqq/utils/vllm.py:783-784]()

---

## Practical Examples

### Example 1: Basic On-the-Fly Quantization

```python
from vllm import LLM
from vllm.sampling_params import SamplingParams
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant

# Configure 4-bit weight-only quantization
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='int4_weightonly',
    skip_modules=['lm_head']
)

# Create vLLM instance
llm = LLM(
    model="meta-llama/Llama-3.1-8B-Instruct",
    max_model_len=4096,
    gpu_memory_utilization=0.80,
    dtype=torch.float16
)

# Generate
sampling_params = SamplingParams(temperature=0.8, top_p=0.95, max_tokens=1024)
outputs = llm.generate(["What is the capital of Germany?"], sampling_params)
```

**Sources:** [examples/vllm.py:1-21]()

### Example 2: Dynamic 8-bit Quantization

```python
# A8W8 INT8 dynamic quantization
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=None,
    quant_mode='int8_dynamic',
    skip_modules=['lm_head']
)

llm = LLM(model=model_id, dtype=torch.float16)
```

**Sources:** [examples/vllm.py:12](), [Readme.md:206]()

### Example 3: MXFP8 Quantization

```python
# MXFP8 x MXFP8 with post_scale=True
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=None,
    quant_mode='mxfp8_dynamic',
    skip_modules=['lm_head']
)

# MXFP8 x MXFP8 with post_scale=False
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=32,
    quant_mode='mxfp8_dynamic',
    skip_modules=['lm_head']
)
```

**Sources:** [Readme.md:210-211]()

### Example 4: Loading Pre-Quantized Model

```python
# First, save model in HQQ format compatible with vLLM
from hqq.models.hf.base import AutoHQQHFModel

# Quantize and save
model = AutoHQQHFModel.from_quantized(quantized_model_path)
AutoHQQHFModel.save_to_safetensors(model, vllm_save_dir)

# Later, load in vLLM (will auto-detect quantization config)
llm = vllm.LLM(model=vllm_save_dir)
```

**Sources:** [Readme.md:120-121]()

---

## Multi-Backend Support in Specialized Models

Some specialized implementations (e.g., Aria models with grouped GEMM) demonstrate advanced integration patterns:

```mermaid
graph TB
    subgraph "Aria Model Integration"
        GROUPED_GEMM["HQQGroupedGemm<br/>Quantized expert layers"]
        QUANT_EXPERT["quant_expert()<br/>Per-expert quantization"]
        PATCH_INT4["patch_hqq_to_aoint4()<br/>Convert to TorchAO int4"]
        FORWARD_PREFILL["forward_seq_gemm_prefill<br/>Batched inference"]
        FORWARD_DECODE["forward_seq_gemm_decode<br/>Single token"]
    end
    
    GROUPED_GEMM --> QUANT_EXPERT
    QUANT_EXPERT --> PATCH_INT4
    
    GROUPED_GEMM --> FORWARD_PREFILL
    GROUPED_GEMM --> FORWARD_DECODE
```

**Sources:** [hqq/utils/aria.py:19-176]()

---

## Summary

The vLLM integration provides:

- **On-the-fly quantization** via `set_vllm_onthefly_hqq_quant()` for runtime quantization
- **Pre-quantized model loading** with multiple backend options (GemLite, PyTorch, Marlin)
- **Multiple quantization modes** including INT8, FP8, MXFP8, and various bit-widths
- **Flexible backend selection** with automatic fallback mechanisms
- **Optimized weight loading** supporting tensor parallelism strategies
- **Compilation support** for optimized inference performance

The integration follows vLLM's plugin architecture, registering quantization configs that vLLM recognizes and uses during model initialization. All quantization happens transparently within vLLM's loading pipeline.

---

# Page: Timm Vision Models

# Timm Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/engine/hf.py](hqq/engine/hf.py)
- [hqq/engine/timm.py](hqq/engine/timm.py)

</details>



## Purpose and Scope

This document covers HQQ's integration with the [timm (PyTorch Image Models)](https://github.com/huggingface/pytorch-image-models) library for quantizing vision models. The `HQQtimm` engine provides a drop-in replacement for `timm.create_model()` that enables quantization of vision transformers and other image classification models.

For quantizing language models with HuggingFace transformers, see [HuggingFace Transformers](#4.1). For general quantization concepts and the core `HQQLinear` layer, see [Core Quantization System](#3).

**Sources:** [hqq/engine/timm.py:1-69](), [Readme.md:1-273]()

---

## Architecture Overview

The timm integration follows the same engine architecture pattern as HuggingFace integration, using the `HQQWrapper` base class and a registry system to map model architectures to their corresponding HQQ implementations.

### Engine Architecture

```mermaid
graph TB
    subgraph "User Interface"
        USER["User Code"]
        TIMM_API["timm.create_model()<br/>Standard timm API"]
    end
    
    subgraph "Engine Layer - hqq/engine/timm.py"
        HQQTIMM["HQQtimm<br/>Main engine class<br/>Extends HQQWrapper"]
        CREATE["create_model()<br/>classmethod<br/>Wraps timm.create_model"]
        MAKE_QUANT["_make_quantizable()<br/>Adds quantization methods<br/>to model instance"]
        REGISTRY["_HQQ_REGISTRY<br/>dict mapping model names<br/>to HQQ classes"]
    end
    
    subgraph "Model Implementation - hqq/models/timm/"
        VITCLIP["ViTCLIPHQQ<br/>Extends BaseHQQModel<br/>Vision Transformer implementation"]
        TAGS["get_linear_tags()<br/>Returns layer patterns<br/>for quantization"]
    end
    
    subgraph "Core Quantization"
        BASE["BaseHQQModel<br/>Base quantization logic"]
        HQQLINEAR["HQQLinear<br/>Quantized linear layers"]
    end
    
    USER -->|"HQQtimm.create_model()"| CREATE
    TIMM_API -.->|wrapped by| CREATE
    CREATE --> MAKE_QUANT
    MAKE_QUANT -->|adds methods| MODEL["Model Instance<br/>with quantize_model()<br/>save_quantized()"]
    CREATE -.->|looks up| REGISTRY
    REGISTRY -.->|maps to| VITCLIP
    MODEL -->|"model.quantize_model()"| VITCLIP
    VITCLIP --> TAGS
    VITCLIP --> BASE
    BASE --> HQQLINEAR
    
    style HQQTIMM fill:#e1f5ff
    style VITCLIP fill:#fff3e0
    style REGISTRY fill:#e8f5e9
```

**Diagram:** HQQtimm Engine Architecture - Shows how the timm engine wraps timm's API and extends models with quantization capabilities

**Sources:** [hqq/engine/timm.py:1-69](), [hqq/engine/base.py:1-100]()

---

## Model Registry and Support

The timm integration maintains a registry that maps timm model architecture names to their corresponding HQQ implementation classes. Currently, HQQ supports ViT-CLIP models through the `ViTCLIPHQQ` class.

### Supported Models

| Model Architecture | HQQ Implementation | Patch Size | Resolution |
|-------------------|-------------------|------------|------------|
| `vit_huge_patch14_clip_336` | `ViTCLIPHQQ` | 14 | 336×336 |
| `vit_huge_patch14_clip_224` | `ViTCLIPHQQ` | 14 | 224×224 |
| `vit_large_patch14_clip_224` | `ViTCLIPHQQ` | 14 | 224×224 |
| `vit_large_patch14_clip_336` | `ViTCLIPHQQ` | 14 | 336×336 |
| `vit_base_patch16_clip_384` | `ViTCLIPHQQ` | 16 | 384×384 |
| `vit_base_patch32_clip_448` | `ViTCLIPHQQ` | 32 | 448×448 |
| `vit_base_patch32_clip_384` | `ViTCLIPHQQ` | 32 | 384×384 |
| `vit_base_patch16_clip_224` | `ViTCLIPHQQ` | 16 | 224×224 |
| `vit_base_patch32_clip_224` | `ViTCLIPHQQ` | 32 | 224×224 |

The registry is defined as a dictionary mapping model names to implementation classes:

```
_HQQ_REGISTRY["vit_huge_patch14_clip_336"] = ViTCLIPHQQ
_HQQ_REGISTRY["vit_huge_patch14_clip_224"] = ViTCLIPHQQ
...
```

**Sources:** [hqq/engine/timm.py:12-21]()

---

## Core Components

### HQQtimm Class

The `HQQtimm` class serves as the main entry point for quantizing timm models. It extends `HQQWrapper` and provides timm-specific model loading and management.

**Key Attributes:**
- `_HQQ_REGISTRY`: Dictionary mapping model architecture names to HQQ implementation classes

**Key Methods:**

| Method | Type | Purpose |
|--------|------|---------|
| `create_model()` | classmethod | Wraps `timm.create_model()` and adds quantization methods |
| `_make_quantizable()` | classmethod | Extends model instance with quantization capabilities |
| `_validate_params()` | classmethod | Validates input parameters (currently no-op) |
| `_get_arch_key_from_save_dir()` | classmethod | Retrieves architecture key from saved model directory |

**Sources:** [hqq/engine/timm.py:24-68]()

### The _make_quantizable Method

The `_make_quantizable()` method transforms a standard timm model into an HQQ-quantizable model by adding new attributes and methods:

**Added Attributes:**
- `model.hqq_quantized`: Boolean flag indicating quantization status
- `model.arch_key`: Architecture name from model's default configuration
- `model.base_class`: Reference to the HQQ implementation class

**Added Methods:**
- `model.quantize_model()`: Lambda wrapping `cls.quantize_model_()` with model-specific parameters
- `model.save_quantized()`: Lambda wrapping `cls.save_quantized_()` for saving quantized weights
- `model.cuda()`, `model.to()`, `model.float()`, `model.half()`: Overridden to prevent device/dtype changes after quantization

**Sources:** [hqq/engine/timm.py:30-51]()

---

## Usage Workflow

### Model Creation and Quantization

```mermaid
flowchart TB
    subgraph "Step 1: Create Model"
        CREATE_CALL["HQQtimm.create_model()<br/>Pass timm model name<br/>and standard timm params"]
        
        TIMM_LOAD["timm.create_model()<br/>Loads pretrained weights<br/>Creates model instance"]
        
        ADD_METHODS["_make_quantizable()<br/>Adds quantization methods<br/>Sets arch_key from config"]
    end
    
    subgraph "Step 2: Configure Quantization"
        QUANT_CFG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
        
        COMPUTE["compute_dtype<br/>torch.float16/bfloat16"]
        
        DEVICE["device<br/>cuda/cpu"]
    end
    
    subgraph "Step 3: Quantize"
        QUANT_CALL["model.quantize_model()<br/>Applies quantization config"]
        
        GET_CLASS["_get_hqq_class()<br/>Looks up in _HQQ_REGISTRY<br/>Returns ViTCLIPHQQ"]
        
        GET_TAGS["ViTCLIPHQQ.get_linear_tags()<br/>Returns patterns for<br/>attention and MLP layers"]
        
        REPLACE["BaseHQQModel.quantize_model_()<br/>Replaces nn.Linear with HQQLinear"]
    end
    
    subgraph "Step 4: Inference or Save"
        INFER["Standard inference<br/>model(images)"]
        
        SAVE["model.save_quantized()<br/>Saves to directory"]
        
        BACKEND["Optional: prepare_for_inference()<br/>Select optimized backend"]
    end
    
    CREATE_CALL --> TIMM_LOAD
    TIMM_LOAD --> ADD_METHODS
    ADD_METHODS --> MODEL_OUT["Model instance with<br/>quantize_model() method"]
    
    QUANT_CFG --> QUANT_CALL
    COMPUTE --> QUANT_CALL
    DEVICE --> QUANT_CALL
    MODEL_OUT --> QUANT_CALL
    
    QUANT_CALL --> GET_CLASS
    GET_CLASS --> GET_TAGS
    GET_TAGS --> REPLACE
    
    REPLACE --> INFER
    REPLACE --> SAVE
    REPLACE --> BACKEND
    
    style CREATE_CALL fill:#e1f5ff
    style QUANT_CALL fill:#fff3e0
    style REPLACE fill:#e8f5e9
```

**Diagram:** Timm Model Quantization Workflow - From model creation through quantization to inference

**Sources:** [hqq/engine/timm.py:30-68](), [hqq/models/base.py:1-500]()

### Example Usage Pattern

The typical workflow for quantizing a timm vision model:

1. **Create Model**: Use `HQQtimm.create_model()` instead of `timm.create_model()`
   ```python
   from hqq.engine.timm import HQQtimm
   model = HQQtimm.create_model('vit_base_patch16_clip_224', pretrained=True)
   ```

2. **Configure Quantization**: Define quantization parameters
   ```python
   from hqq.core.quantize import BaseQuantizeConfig
   quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
   ```

3. **Quantize**: Call the added quantization method
   ```python
   model.quantize_model(
       quant_config=quant_config,
       compute_dtype=torch.float16,
       device='cuda'
   )
   ```

4. **Optimize (Optional)**: Apply backend optimization
   ```python
   from hqq.utils.patching import prepare_for_inference
   prepare_for_inference(model, backend="gemlite")
   ```

5. **Save or Inference**: Use the quantized model
   ```python
   # Save
   model.save_quantized('./quantized_vit')
   
   # Or run inference
   output = model(input_images)
   ```

**Sources:** [hqq/engine/timm.py:58-62](), [Readme.md:56-74]()

---

## Loading Quantized Models

### From Saved Directory

The `HQQtimm` class provides a unified loading interface through the `HQQWrapper` base class:

```mermaid
graph TB
    SAVE_DIR["Save Directory"]
    
    subgraph "Loading Process"
        FROM_QUANT["HQQtimm.from_quantized()<br/>Inherited from HQQWrapper"]
        
        GET_ARCH["_get_arch_key_from_save_dir()<br/>Reads config.json<br/>Extracts architecture field"]
        
        LOOKUP["Look up in _HQQ_REGISTRY<br/>Find ViTCLIPHQQ class"]
        
        LOAD["BaseHQQModel.from_quantized()<br/>Loads quantized weights<br/>Reconstructs HQQLinear layers"]
    end
    
    MODEL_OUT["Loaded Model<br/>Ready for inference"]
    
    SAVE_DIR --> FROM_QUANT
    FROM_QUANT --> GET_ARCH
    GET_ARCH --> LOOKUP
    LOOKUP --> LOAD
    LOAD --> MODEL_OUT
    
    style FROM_QUANT fill:#e1f5ff
    style GET_ARCH fill:#fff3e0
```

**Diagram:** Loading Flow for Quantized Timm Models

The architecture key is retrieved from the saved configuration file:
- Configuration is stored as JSON in the save directory
- The `architecture` field contains the timm model name
- This name is used to look up the appropriate HQQ implementation class

**Sources:** [hqq/engine/timm.py:64-68](), [hqq/engine/base.py:1-100]()

---

## Implementation Details

### Model-Specific Overrides

When a model is made quantizable, certain methods are overridden to prevent unintended behavior after quantization:

**Device and Dtype Methods:**
- `model.cuda()`, `model.to()`: Return model unchanged if quantized (prevent device moves)
- `model.float()`, `model.half()`: Return model unchanged if quantized (prevent dtype changes)

These overrides ensure that:
1. Quantized models remain on their assigned device
2. The `compute_dtype` specified during quantization is preserved
3. Users cannot accidentally break quantization by calling standard PyTorch methods

**Sources:** [hqq/engine/timm.py:47-50]()

### Configuration Persistence

The architecture key is persisted in the model's configuration during saving:

1. During `save_quantized()`, the model's `arch_key` (from `model.default_cfg["architecture"]`) is saved
2. During loading, `_get_arch_key_from_save_dir()` reads this from `config.json`
3. The architecture key is used to retrieve the correct implementation class from `_HQQ_REGISTRY`

This ensures that saved models can be loaded without requiring the user to specify the model architecture again.

**Sources:** [hqq/engine/timm.py:33-33](), [hqq/engine/timm.py:64-68]()

---

## Comparison to HuggingFace Integration

Both `HQQtimm` and `HQQModelForCausalLM` follow similar architectural patterns but with framework-specific adaptations:

| Aspect | HQQtimm | HQQModelForCausalLM |
|--------|---------|---------------------|
| **Base API** | `timm.create_model()` | `transformers.AutoModelForCausalLM.from_pretrained()` |
| **Entry Method** | `create_model()` classmethod | `from_pretrained()` classmethod |
| **Registry Keys** | Timm model names (e.g., `vit_base_patch16_clip_224`) | HF architecture names (e.g., `LlamaForCausalLM`) |
| **Architecture Source** | `model.default_cfg["architecture"]` | `model.config.architectures[0]` |
| **Supported Models** | ViT-CLIP variants | Llama, Mistral, Mixtral, Phi |
| **Parameter Validation** | Minimal (no-op `_validate_params`) | Forces CPU loading, disables 4/8-bit |

Despite these differences, both engines:
- Extend `HQQWrapper` base class
- Use the `_make_quantizable()` pattern to add methods
- Maintain a `_HQQ_REGISTRY` for architecture-to-class mapping
- Override device/dtype methods after quantization
- Provide `quantize_model()` and `save_quantized()` on model instances

**Sources:** [hqq/engine/timm.py:24-68](), [hqq/engine/hf.py:26-74]()

---

## Extending Support to New Models

To add support for new timm model architectures:

1. **Create Model-Specific Class**: Implement a new class extending `BaseHQQModel` (e.g., `MyModelHQQ`)
2. **Implement `get_linear_tags()`**: Return layer name patterns for quantization
3. **Register Architecture**: Add to `_HQQ_REGISTRY` in `hqq/engine/timm.py`
4. **Test**: Verify quantization and inference work correctly

Example registry addition:
```python
from hqq.models.timm.mymodel import MyModelHQQ
_HQQ_REGISTRY["my_new_model"] = MyModelHQQ
```

The registry pattern allows easy extensibility without modifying core engine logic.

**Sources:** [hqq/engine/timm.py:12-21](), [hqq/models/base.py:1-500]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/models/base.py](hqq/models/base.py)

</details>



## Purpose and Scope

This page documents the model management layer in HQQ, which orchestrates the complete lifecycle of quantized models: quantization, serialization, device placement, and multi-GPU distribution. The primary components are `BaseHQQModel` (handles model operations) and `BasePatch` (handles layer replacement).

For backend-specific optimizations after quantization, see [Backend Selection with prepare_for_inference](#6.1). For details on the core quantization algorithms, see [Core Quantization System](#3). For framework-specific loading (HuggingFace, vLLM, Timm), see [Framework Integration](#4).

---

## Model Lifecycle Overview

```mermaid
stateDiagram-v2
    [*] --> UnquantizedModel: "Load from HF/disk"
    
    UnquantizedModel --> ModelSetup: "setup_model()"
    note right of ModelSetup
        autoname_modules()
        set_auto_linear_tags()
    end note
    
    ModelSetup --> Quantization: "quantize_model()"
    note right of Quantization
        Iterate through linear layers
        Replace nn.Linear with HQQLinear
        Apply device mapping
    end note
    
    Quantization --> QuantizedModel: "model.hqq_quantized = True"
    
    QuantizedModel --> Serialization: "save_quantized()"
    note right of Serialization
        serialize_weights()
        cache_model()
        save_weights()
    end note
    
    Serialization --> Disk: "qmodel.pt + config.json"
    
    Disk --> Loading: "from_quantized()"
    note left of Loading
        create_model()
        load_weights()
        patch_model()
    end note
    
    Loading --> QuantizedModel
    
    QuantizedModel --> SafeTensors: "save_to_safetensors()"
    SafeTensors --> HFFormat: "model.safetensors"
    
    QuantizedModel --> BackendOpt: "prepare_for_inference()"
    BackendOpt --> OptimizedModel: "Ready for inference"
    
    OptimizedModel --> [*]
```

**Sources:** [hqq/models/base.py:224-543]()

---

## Core Components

### BaseHQQModel Class

`BaseHQQModel` is the abstract base class that defines the model management interface. Concrete implementations (e.g., `AutoHQQHFModel` for HuggingFace models) must override the abstract methods.

```mermaid
classDiagram
    class BaseHQQModel {
        <<abstract>>
        +create_model(save_dir, kwargs)* 
        +cache_model(model, save_dir)*
        +quantize_model(model, quant_config, compute_dtype, device)
        +save_quantized(model, save_dir, verbose)
        +from_quantized(save_dir_or_hub, compute_dtype, device, cache_dir, adapter)
        +save_to_safetensors(model, save_dir, num_blocks_per_file, verbose)
        +serialize_weights(model, verbose)
        +load_weights(save_dir, map_location)
        +save_weights(weights, save_dir)
        +setup_model(model)
        +try_snapshot_download(save_dir_or_hub, cache_dir)
        +post_module_load(model, weights)
        +get_config_file(save_dir)
        +get_weight_file(save_dir)
    }
    
    class BasePatch {
        +patch_model(model, patch_nonlinear_fct, patch_linear_fct, patch_params, verbose)
        +patch_linearlayers(model, patch_fct, patch_params, verbose)
        +patch_nonlinearlayers(model, patch_fct, verbose)
        +set_auto_linear_tags(model, ignore)
        +get_linear_tags()
        +get_ignore_layers(model)
        +autoname_modules(model)
        +freeze_model(model)
    }
    
    class AutoHQQHFModel {
        "HuggingFace implementation"
        +create_model(save_dir, kwargs)
        +cache_model(model, save_dir)
    }
    
    BaseHQQModel --|> BasePatch : "inherits"
    AutoHQQHFModel --|> BaseHQQModel : "implements"
```

| Method | Purpose | Abstract |
|--------|---------|----------|
| `create_model` | Create empty model from architecture config | Yes |
| `cache_model` | Save model architecture (without weights) | Yes |
| `quantize_model` | Replace nn.Linear with HQQLinear | No |
| `save_quantized` | Serialize quantized model to disk | No |
| `from_quantized` | Load quantized model from disk/hub | No |
| `save_to_safetensors` | Export to HuggingFace-compatible format | No |
| `setup_model` | Initialize model tags and naming | No |

**Sources:** [hqq/models/base.py:224-238](), [hqq/models/base.py:260-264]()

### BasePatch Class

`BasePatch` provides the layer replacement mechanism. It iterates through the model and applies patching functions to replace layers.

```mermaid
graph TB
    subgraph "BasePatch.patch_model()"
        START["model.eval()<br/>freeze_model(model)"]
        AUTO["autoname_modules(model)"]
        NONLIN["patch_nonlinearlayers()<br/>Iterate non-linear layers"]
        LIN["patch_linearlayers()<br/>Iterate linear layers"]
        CLEAN["cleanup()"]
        
        START --> AUTO
        AUTO --> NONLIN
        NONLIN --> LIN
        LIN --> CLEAN
    end
    
    subgraph "patch_linearlayers() Details"
        IGNORE["get_ignore_layers(model)"]
        MAP["Build tmp_mapping<br/>{name: module}"]
        ITER["for name in tmp_mapping:"]
        TAG["linear_tag = name_to_linear_tag(name)"]
        PARAM["Get patch_param for tag"]
        PATCH["new_module = patch_fct(module, param)"]
        REPLACE["setattr(parent, child_name, new_module)"]
        
        IGNORE --> MAP
        MAP --> ITER
        ITER --> TAG
        TAG --> PARAM
        PARAM --> PATCH
        PATCH --> REPLACE
    end
    
    LIN -.-> IGNORE
```

**Sources:** [hqq/models/base.py:110-222]()

### Layer Identification System

HQQ uses "linear tags" to identify and group layers for quantization configuration. The tag extraction process strips away model structure prefixes.

```mermaid
graph LR
    FULL["Full Layer Name:<br/>model.layers.31.self_attn.k_proj"]
    STRIP["name_to_linear_tag()"]
    TAG["Linear Tag:<br/>self_attn.k_proj"]
    
    FULL --> STRIP
    STRIP --> TAG
    
    subgraph "Tag Extraction Logic"
        SPLIT["Split by '.'"]
        FILTER["Filter out:<br/>- 'model'<br/>- 'layers'<br/>- numeric strings"]
        JOIN["Join remaining parts"]
        
        SPLIT --> FILTER
        FILTER --> JOIN
    end
    
    STRIP -.-> SPLIT
```

**Key Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `name_to_linear_tag` | Extract linear tag from full module name | [hqq/models/base.py:61-68]() |
| `get_linear_tags_from_model` | Find all unique linear tags in model | [hqq/models/base.py:81-86]() |
| `get_all_children_from_model` | Get all leaf module names | [hqq/models/base.py:72-77]() |
| `find_parent` | Find parent module for a given name | [hqq/models/base.py:47-52]() |
| `is_leaf_module` | Check if module has no children | [hqq/models/base.py:56-57]() |

**Sources:** [hqq/models/base.py:46-86]()

---

## Quantization Process

### The quantize_model Pipeline

The `quantize_model` method orchestrates the complete quantization process with multi-GPU support.

```mermaid
flowchart TB
    INPUT["quantize_model(model, quant_config, compute_dtype, device)"]
    
    CHECK{"model.hqq_quantized?"}
    SKIP["Print warning<br/>return"]
    
    SETUP["setup_model(model)<br/>- autoname_modules()<br/>- set_auto_linear_tags()"]
    
    CONFIG{"quant_config<br/>structure?"}
    
    PERLAYER["Per-layer config:<br/>patch_params = quant_config<br/>+ fill missing tags with None"]
    UNIFORM["Uniform config:<br/>patch_params = {tag: quant_config}"]
    
    NODES["Get all_nodes from model"]
    BLOCKS["Extract block names<br/>model.layers.0, model.layers.1, ..."]
    
    DEVICE{"device type?"}
    
    STR["Single device string<br/>device_map = {node: device}"]
    LIST["List of devices<br/>Distribute blocks across devices"]
    DICT["Dict of {block: device}<br/>device_map = device"]
    
    NODEMAP["Map each node to block's device<br/>device_map[node] = device_map[node_to_block[node]]"]
    
    PATCH["patch_model(model, _patch_other, _patch_linear, patch_params)"]
    
    MULTI{"num_devices > 1?"}
    
    HOOKS["Insert device hooks:<br/>- Input node forward hook<br/>- Block forward hooks"]
    
    FLAG["model.hqq_quantized = True<br/>model.base_class = cls"]
    
    INPUT --> CHECK
    CHECK -->|True| SKIP
    CHECK -->|False| SETUP
    SETUP --> CONFIG
    CONFIG -->|Has linear tags| PERLAYER
    CONFIG -->|Dict without tags| UNIFORM
    PERLAYER --> NODES
    UNIFORM --> NODES
    NODES --> BLOCKS
    BLOCKS --> DEVICE
    DEVICE -->|str| STR
    DEVICE -->|list| LIST
    DEVICE -->|dict| DICT
    STR --> NODEMAP
    LIST --> NODEMAP
    DICT --> NODEMAP
    NODEMAP --> PATCH
    PATCH --> MULTI
    MULTI -->|Yes| HOOKS
    MULTI -->|No| FLAG
    HOOKS --> FLAG
```

**Sources:** [hqq/models/base.py:266-401]()

### Linear Layer Replacement

During quantization, `nn.Linear` layers are replaced with `HQQLinear` layers. The replacement function (`_patch_linear`) is defined inline within `quantize_model`.

```mermaid
sequenceDiagram
    participant PM as "patch_model"
    participant PL as "_patch_linear"
    participant Linear as "nn.Linear"
    participant HQQ as "HQQLinear"
    
    PM->>PM: Iterate linear layers
    PM->>PL: _patch_linear(linear_layer, quant_config)
    
    alt Already HQQLinear
        PL->>PM: Return unchanged layer
    else quant_config is None
        PL->>Linear: linear_layer.to(device, dtype)
        Linear->>PL: Unquantized layer on device
        PL->>PM: Return unquantized layer
    else Normal quantization
        PL->>HQQ: HQQLinear(linear_layer, quant_config, compute_dtype, device)
        Note over HQQ: Quantize weights<br/>Store W_q, scale, zero
        HQQ->>PL: Quantized layer
        PL->>PM: Return quantized layer
    end
    
    PM->>PM: setattr(parent, child_name, new_module)
```

**Key Code Structure:**

```python
# Defined in quantize_model at line 350-367
def _patch_linear(linear_layer, quant_config):
    if type(linear_layer) is HQQLinear:
        return linear_layer
    
    current_device = device_map[linear_layer.name]
    
    if quant_config is not None:
        out_module = HQQLinear(
            linear_layer,
            quant_config,
            compute_dtype=compute_dtype,
            device=current_device,
        )
    else:
        out_module = linear_layer.to(device=current_device, dtype=compute_dtype)
    
    out_module.device = current_device
    return out_module
```

**Sources:** [hqq/models/base.py:350-367]()

---

## Device Management

### Single Device vs Multi-Device

HQQ supports three device specification modes: single device string, list of devices, or explicit device mapping dictionary.

```mermaid
graph TB
    DEV_INPUT["device parameter"]
    
    subgraph "Device Type Processing"
        STR["type: str<br/>Example: 'cuda'"]
        LIST["type: list<br/>Example: ['cuda:0', 'cuda:1']"]
        DICT["type: dict<br/>Example: {'model.layers.0': 'cuda:0'}"]
    end
    
    subgraph "Device Map Construction"
        SINGLE["Single device map:<br/>device_map = {node: device}"]
        MULTI["Multi-device map:<br/>Distribute blocks evenly"]
        EXPLICIT["Use provided mapping"]
    end
    
    subgraph "Block Distribution Strategy (list mode)"
        BLOCKS["all_blocks = ['model.layers.0', ..., 'model.layers.N']"]
        STEP["step = len(blocks) // num_devices"]
        ASSIGN["for i in range(0, len(blocks), step):<br/>    blocks[i:i+step] -> device[k]"]
        FIRST["First device gets embedding layers"]
        LAST["Last device gets output layers"]
    end
    
    DEV_INPUT --> STR
    DEV_INPUT --> LIST
    DEV_INPUT --> DICT
    
    STR --> SINGLE
    LIST --> MULTI
    DICT --> EXPLICIT
    
    MULTI --> BLOCKS
    BLOCKS --> FIRST
    FIRST --> STEP
    STEP --> ASSIGN
    ASSIGN --> LAST
```

**Device Mapping Logic:**

| Input Type | Example | Behavior |
|------------|---------|----------|
| `str` | `"cuda"` | All nodes on single device |
| `list` | `["cuda:0", "cuda:1"]` | Distribute blocks evenly across devices |
| `dict` | `{"model.layers.0": "cuda:0", ...}` | Use explicit mapping |

**Sources:** [hqq/models/base.py:307-347]()

### Multi-GPU Device Hooks

When `num_devices > 1`, HQQ inserts forward hooks to automatically move tensors to the correct device during the forward pass.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Hook as "forward_device_hooked"
    participant Layer as "Layer/Block"
    participant Device as "Target Device"
    
    User->>Hook: forward(*args, **kwargs)
    Note over Hook: Check each arg/kwarg
    
    loop For each tensor arg
        Hook->>Hook: if isinstance(arg, torch.Tensor)
        Hook->>Device: arg.to(self.device)
        Device->>Hook: Moved tensor
    end
    
    loop For each tensor kwarg
        Hook->>Hook: if isinstance(kwarg[i], torch.Tensor)
        Hook->>Device: kwarg[i].to(self.device)
        Device->>Hook: Moved tensor
    end
    
    Hook->>Layer: self.forward_orig(*args, **kwargs)
    Layer->>Hook: Output tensor
    Hook->>User: Return output
```

**Hook Installation Process:**

1. **Input Node Hook** - Ensures first layer receives data on correct device [hqq/models/base.py:380-386]()
2. **Block Hooks** - Each transformer block automatically moves inputs to its assigned device [hqq/models/base.py:389-394]()

The hook function `forward_device_hooked` is defined at [hqq/models/base.py:89-106]().

**Sources:** [hqq/models/base.py:376-394](), [hqq/models/base.py:89-106]()

---

## Serialization and Deserialization

### Saving Quantized Models

HQQ provides two main serialization formats: HQQ native format and SafeTensors format.

```mermaid
graph TB
    MODEL["Quantized Model"]
    
    subgraph "save_quantized() - Native Format"
        CACHE["cache_model(model, save_dir)<br/>Save architecture config"]
        SERIAL["serialize_weights(model)<br/>Extract state dicts"]
        SAVE["save_weights(weights, save_dir)<br/>torch.save to qmodel.pt"]
    end
    
    subgraph "save_to_safetensors() - HF Compatible"
        CONFIG["config.to_json_file()<br/>Save config.json"]
        STATE["model.state_dict()<br/>Get all tensors"]
        CHUNK{"Chunking needed?"}
        SINGLE["Save to model.safetensors"]
        MULTI["Split into multiple files:<br/>model-00001-of-N.safetensors"]
        INDEX["Create index.json<br/>weight_map + metadata"]
    end
    
    MODEL --> CACHE
    MODEL --> CONFIG
    
    CACHE --> SERIAL
    SERIAL --> SAVE
    
    CONFIG --> STATE
    STATE --> CHUNK
    CHUNK -->|num_chunks <= 1| SINGLE
    CHUNK -->|num_chunks > 1| MULTI
    MULTI --> INDEX
```

**File Outputs:**

| Format | Files Created | Usage |
|--------|---------------|-------|
| Native HQQ | `config.json` + `qmodel.pt` | Load with `from_quantized()` |
| SafeTensors | `config.json` + `model.safetensors` | Load with HF `from_pretrained()` or vLLM |
| SafeTensors (chunked) | `config.json` + `model-XXXXX-of-N.safetensors` + `model.safetensors.index.json` | Load large models |

**Sources:** [hqq/models/base.py:424-434](), [hqq/models/base.py:545-647]()

### Weight Serialization Details

The `serialize_weights` method iterates through all modules and extracts their `state_dict`.

```mermaid
flowchart LR
    START["serialize_weights(model)"]
    WEIGHTS["weights = {}"]
    IGNORE["ignore_keys = get_ignore_layers(model)"]
    
    ITER["for name, module in model.named_modules():"]
    CHECK{"name in ignore_keys?"}
    SKIP["Skip"]
    
    FLAG["module.encoded_state_dict = False"]
    EXTRACT["state_dict = module.state_dict()"]
    
    EMPTY{"len(state_dict) > 0?"}
    ADD["weights[name] = dict(state_dict)"]
    
    RETURN["return weights"]
    
    START --> WEIGHTS
    WEIGHTS --> IGNORE
    IGNORE --> ITER
    ITER --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| FLAG
    FLAG --> EXTRACT
    EXTRACT --> EMPTY
    EMPTY -->|Yes| ADD
    EMPTY -->|No| ITER
    ADD --> ITER
    ITER --> RETURN
```

**Important Note:** The flag `module.encoded_state_dict = False` at [hqq/models/base.py:413]() disables SafeTensors-specific encoding, which is necessary for HQQ's custom weight format.

**Sources:** [hqq/models/base.py:404-422]()

### Loading Quantized Models

The `from_quantized` method loads a saved quantized model from disk or HuggingFace Hub.

```mermaid
flowchart TB
    INPUT["from_quantized(save_dir_or_hub, compute_dtype, device, cache_dir, adapter)"]
    
    DOWNLOAD["try_snapshot_download()<br/>Download from hub if needed"]
    
    CREATE["create_model(save_dir, kwargs)<br/>Empty model from config"]
    
    SETUP["setup_model(model)<br/>Name layers and set tags"]
    
    LOAD["load_weights(save_dir, device)<br/>torch.load qmodel.pt"]
    
    PATCH["patch_model(model, _load_module, _load_module, ...)"]
    
    subgraph "_load_module logic"
        MOD_CHECK{"module.name in weights?"}
        MOD_EMPTY["Return empty module"]
        
        STATE["state_dict = weights[module.name]"]
        
        HQQ_CHECK{"'W_q' in state_dict?"}
        HQQ_CREATE["Create HQQLinear<br/>load_state_dict(state_dict)"]
        OTHER["Load parameters manually<br/>setattr(module, key, param)"]
    end
    
    POST["post_module_load(model, weights)<br/>Load non-module weights"]
    
    FLAG["model.hqq_quantized = True<br/>model.base_class = cls"]
    
    ADAPTER{"adapter != None?"}
    LORA["PeftUtils.load_lora_weights()<br/>PeftUtils.cast_lora_weights()"]
    
    RETURN["return model"]
    
    INPUT --> DOWNLOAD
    DOWNLOAD --> CREATE
    CREATE --> SETUP
    SETUP --> LOAD
    LOAD --> PATCH
    
    PATCH --> MOD_CHECK
    MOD_CHECK -->|No| MOD_EMPTY
    MOD_CHECK -->|Yes| STATE
    STATE --> HQQ_CHECK
    HQQ_CHECK -->|Yes| HQQ_CREATE
    HQQ_CHECK -->|No| OTHER
    
    HQQ_CREATE --> POST
    OTHER --> POST
    MOD_EMPTY --> POST
    
    POST --> FLAG
    FLAG --> ADAPTER
    ADAPTER -->|Yes| LORA
    ADAPTER -->|No| RETURN
    LORA --> RETURN
```

**Key Features:**

- **Hub Integration**: Automatically downloads from HuggingFace Hub if not found locally [hqq/models/base.py:436-455]()
- **Manual Weight Loading**: Bypasses `load_state_dict()` to work with `init_empty_weights()` [hqq/models/base.py:493-520]()
- **Adapter Support**: Optionally load LoRA weights after base model [hqq/models/base.py:536-541]()

**Sources:** [hqq/models/base.py:463-543]()

---

## SafeTensors Export Strategy

For compatibility with HuggingFace transformers and vLLM, HQQ can export models in SafeTensors format with intelligent chunking.

```mermaid
graph TB
    MODEL["model.state_dict()"]
    
    CALC["Calculate num_layers<br/>from config or by counting"]
    
    CHUNKS["num_chunks = num_layers / num_blocks_per_file"]
    
    SINGLE{"num_chunks <= 1?"}
    
    ONESAVE["save_file(tensors, 'model.safetensors')"]
    
    subgraph "Multi-File Strategy"
        FILES["Generate file list:<br/>model-00001-of-N.safetensors"]
        STEP["chunk_step = num_layers / num_chunks"]
        
        LOOP["for chunk_id in 1..num_chunks:"]
        
        LAST{"chunk_id == num_chunks?"}
        REMAINING["Save all remaining keys"]
        TAGS["Create layer tags:<br/>layers.X. for chunk range"]
        FILTER["Filter tensors by tags"]
        
        SAVECHUNK["save_file(chunk, filename)"]
        BUILDIDX["Build index:<br/>{key: filename}"]
    end
    
    WRITEIDX["Write model.safetensors.index.json"]
    
    MODEL --> CALC
    CALC --> CHUNKS
    CHUNKS --> SINGLE
    SINGLE -->|Yes| ONESAVE
    SINGLE -->|No| FILES
    
    FILES --> STEP
    STEP --> LOOP
    LOOP --> LAST
    LAST -->|Yes| REMAINING
    LAST -->|No| TAGS
    TAGS --> FILTER
    FILTER --> SAVECHUNK
    REMAINING --> SAVECHUNK
    SAVECHUNK --> BUILDIDX
    BUILDIDX --> LOOP
    LOOP --> WRITEIDX
```

**Chunking Strategy:**

1. **Single File**: If model has few layers (`num_chunks <= 1`), save all tensors to `model.safetensors` [hqq/models/base.py:592-594]()
2. **Multi-File**: Split layers across files based on `num_blocks_per_file` parameter [hqq/models/base.py:608-641]()
3. **Index File**: Create `model.safetensors.index.json` with weight-to-file mapping [hqq/models/base.py:645-647]()

The chunking uses layer-based tags (`layers.0.`, `layers.1.`, etc.) to group related tensors together [hqq/models/base.py:623-626]().

**Sources:** [hqq/models/base.py:545-647]()

---

## Configuration Management

### Model Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant QM as "quantize_model"
    participant Model
    participant Tags as "linear_tags"
    
    User->>QM: Pass quant_config dict
    
    QM->>Model: setup_model(model)
    Model->>Tags: set_auto_linear_tags(model)
    Tags->>Model: model.linear_tags = [...]
    
    alt Per-Layer Config
        Note over QM: Config keys match linear_tags
        QM->>QM: patch_params = {key: None} + quant_config
        Note over QM: Missing layers set to None (skip)
    else Uniform Config
        Note over QM: Config is dict without linear tags
        QM->>QM: patch_params = {tag: quant_config for tag in linear_tags}
        Note over QM: All layers use same config
    end
    
    QM->>Model: patch_linearlayers(model, _patch_linear, patch_params)
    
    loop For each linear layer
        Model->>Model: linear_tag = name_to_linear_tag(name)
        Model->>Model: patch_param = patch_params[linear_tag]
        alt patch_param is None
            Model->>Model: Skip quantization (leave as nn.Linear)
        else patch_param is config
            Model->>Model: Replace with HQQLinear(config)
        end
    end
```

**Configuration Examples:**

```python
# Uniform quantization - all layers use same config
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config, ...)

# Per-layer quantization - different configs for different layers
quant_config = {
    'self_attn.q_proj': BaseQuantizeConfig(nbits=4, group_size=64),
    'self_attn.k_proj': BaseQuantizeConfig(nbits=4, group_size=64),
    'mlp.gate_proj': BaseQuantizeConfig(nbits=3, group_size=32),
    'mlp.up_proj': None,  # Skip this layer
}
AutoHQQHFModel.quantize_model(model, quant_config=quant_config, ...)
```

**Sources:** [hqq/models/base.py:282-289]()

---

## Integration with Other Systems

### Relationship to Other Components

```mermaid
graph TB
    subgraph "Users / Entry Points"
        HF["HuggingFace Integration<br/>HqqConfig"]
        LIB["HQQ Library<br/>AutoHQQHFModel"]
        VLLM["vLLM Integration"]
    end
    
    subgraph "Model Management Layer [THIS PAGE]"
        BASE["BaseHQQModel<br/>quantize_model()<br/>save_quantized()<br/>from_quantized()"]
        PATCH["BasePatch<br/>patch_linearlayers()<br/>patch_nonlinearlayers()"]
        TAGS["Layer Tagging<br/>name_to_linear_tag()<br/>get_linear_tags_from_model()"]
    end
    
    subgraph "Core Quantization"
        HQQLIN["HQQLinear<br/>Quantized layer"]
        QUANT["Quantizer<br/>Low-level ops"]
        CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
    end
    
    subgraph "Backend Optimization"
        PREP["prepare_for_inference<br/>Backend selection"]
        BACKENDS["TorchAO, BitBlas,<br/>GemLite, etc."]
    end
    
    subgraph "PEFT / Fine-Tuning"
        LORA["PeftUtils<br/>add_lora, load_lora"]
        HQQLORA["HQQLinearLoRA"]
    end
    
    HF --> BASE
    LIB --> BASE
    VLLM -.-> BASE
    
    BASE --> PATCH
    PATCH --> TAGS
    PATCH --> HQQLIN
    
    HQQLIN --> QUANT
    HQQLIN --> CONFIG
    
    BASE --> PREP
    PREP --> BACKENDS
    
    BASE --> LORA
    LORA --> HQQLORA
    HQQLORA --> HQQLIN
```

**Sources:** [hqq/models/base.py:1-648](), [Readme.md:1-273]()

---

# Page: Quantizing Models

# Quantizing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [hqq/models/base.py](hqq/models/base.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This page provides a step-by-step guide to quantizing models using HQQ. It covers the practical workflows and APIs for applying quantization to neural networks, from individual layers to entire models. For details about the underlying quantization algorithms and parameters, see [Quantizer and HQQLinear](#3.1) and [Quantization Configuration](#3.2). For saving and loading quantized models, see [Saving and Loading](#5.2).

The quantization process replaces `torch.nn.Linear` layers with `HQQLinear` layers that store weights in compressed low-bit representations. This page demonstrates three primary approaches:

1. **Layer-level quantization**: Directly replacing individual `nn.Linear` layers with `HQQLinear`
2. **Model-level quantization**: Quantizing entire models using `BaseHQQModel.quantize_model()`
3. **Framework-integrated quantization**: Using HuggingFace Transformers' native quantization API

---

## Quantization Approaches Overview

### Approach Comparison

```mermaid
graph LR
    subgraph "Approach 1: Layer-Level"
        L1["nn.Linear layer"] --> L2["HQQLinear()"]
        L2 --> L3["Single quantized layer"]
    end
    
    subgraph "Approach 2: Model-Level"
        M1["Full model"] --> M2["BaseHQQModel.quantize_model()"]
        M2 --> M3["Fully quantized model"]
    end
    
    subgraph "Approach 3: Framework Integration"
        F1["Model ID"] --> F2["AutoModelForCausalLM.from_pretrained()"]
        F2 --> F3["Quantized model"]
    end
```

**Workflow Selection Decision Tree**

```mermaid
graph TD
    START["Need to quantize a model?"] --> Q1{"Using HuggingFace<br/>Transformers?"}
    
    Q1 -->|Yes| Q2{"Want automatic<br/>handling?"}
    Q2 -->|Yes| HF["Use HqqConfig +<br/>from_pretrained()"]
    Q2 -->|No| HQLIB["Use AutoHQQHFModel.<br/>quantize_model()"]
    
    Q1 -->|No| Q3{"Quantizing<br/>single layer?"}
    Q3 -->|Yes| LAYER["Use HQQLinear<br/>directly"]
    Q3 -->|No| Q4{"Vision model<br/>(timm)?"}
    
    Q4 -->|Yes| TIMM["Use HQQtimm.<br/>create_model()"]
    Q4 -->|No| BASE["Use BaseHQQModel.<br/>quantize_model()"]
    
    HF --> END["Quantized Model"]
    HQLIB --> END
    LAYER --> END
    TIMM --> END
    BASE --> END
```

Sources: [Readme.md:56-125](), [hqq/models/base.py:266-401]()

---

## Layer-Level Quantization with HQQLinear

The most direct way to quantize is replacing individual `nn.Linear` layers with `HQQLinear`. This approach gives maximum control over each layer.

### Basic Layer Quantization

```python
from hqq.core.quantize import HQQLinear, BaseQuantizeConfig
import torch

# Create quantization configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)

# Replace a linear layer
original_layer = torch.nn.Linear(4096, 4096)
quantized_layer = HQQLinear(
    original_layer,           # torch.nn.Linear or None
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda',
    initialize=True,          # Quantize immediately
    del_orig=True            # Delete original weights
)
```

### HQQLinear Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `linear_layer` | `nn.Module \| None` | Source linear layer to quantize, or None to create empty |
| `quant_config` | `dict` | Quantization configuration from `BaseQuantizeConfig()` |
| `compute_dtype` | `torch.dtype` | Dtype for computation (float16/bfloat16/float32) |
| `device` | `str` | Target device ('cuda', 'cpu', or specific device ID) |
| `initialize` | `bool` | If True, quantize immediately; if False, defer quantization |
| `del_orig` | `bool` | If True, delete original layer after quantization |

### Layer Quantization Process

```mermaid
graph LR
    subgraph "Input"
        INPUT["nn.Linear layer<br/>weight: [out_features, in_features]<br/>bias: [out_features] or None"]
    end
    
    subgraph "HQQLinear.__init__"
        INIT["Store config<br/>and parameters"]
        INIT --> CHECK{"initialize=True?"}
    end
    
    subgraph "HQQLinear.initialize()"
        QUANT["Quantizer.quantize()"]
        QUANT --> PACK["Pack weights<br/>W_q, meta"]
        PACK --> CUDA["Move to device<br/>HQQLinear.cuda()"]
    end
    
    subgraph "Output"
        OUTPUT["HQQLinear<br/>W_q: packed tensor<br/>meta: dict<br/>bias: tensor<br/>ready: True"]
    end
    
    INPUT --> INIT
    CHECK -->|Yes| QUANT
    CHECK -->|No| SKIP["ready=False"]
    CUDA --> OUTPUT
    SKIP --> OUTPUT
```

The initialization flow is handled by:
- [hqq/core/quantize.py:391-426]() - `HQQLinear.__init__()`
- [hqq/core/quantize.py:431-463]() - `HQQLinear.initialize()`
- [hqq/core/quantize.py:789-833]() - `HQQLinear.quantize()`

### Deferred Initialization

For memory efficiency, you can defer quantization:

```python
# Create layer without quantizing
layer = HQQLinear(
    original_layer,
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda',
    initialize=False  # Defer quantization
)

# Quantize later
layer.initialize()
```

Sources: [Readme.md:56-74](), [hqq/core/quantize.py:391-463](), [tests/test_quantize.py:75-122]()

---

## Model-Level Quantization with BaseHQQModel

For quantizing entire models, `BaseHQQModel.quantize_model()` automates the process of finding and replacing all linear layers.

### Model Quantization Process

```mermaid
graph TD
    subgraph "Input"
        MODEL["Model<br/>(any nn.Module)"]
        CONFIG["quant_config<br/>(dict or BaseQuantizeConfig)"]
        DEVICE["device<br/>(str, list, or dict)"]
    end
    
    subgraph "BaseHQQModel.quantize_model()"
        SETUP["setup_model()<br/>- autoname_modules()<br/>- set_auto_linear_tags()"]
        
        SETUP --> PARSE["Parse configuration<br/>linear_tags → patch_params"]
        
        PARSE --> MAP["Build device_map<br/>node → device mapping"]
        
        MAP --> PATCH["patch_model()<br/>- patch_nonlinearlayers()<br/>- patch_linearlayers()"]
        
        PATCH --> HOOK{"Multi-GPU?"}
        HOOK -->|Yes| DEVICE_HOOK["Add forward_device_hooked"]
        HOOK -->|No| SKIP
        DEVICE_HOOK --> DONE
        SKIP --> DONE
    end
    
    subgraph "Output"
        DONE["Quantized model<br/>hqq_quantized=True"]
    end
    
    MODEL --> SETUP
    CONFIG --> PARSE
    DEVICE --> MAP
```

### Quantization Configuration Patterns

**Pattern 1: Uniform Configuration**

All linear layers use the same settings:

```python
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig

# Single config for all layers
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)

AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda'
)
```

**Pattern 2: Per-Layer Configuration**

Different settings for different layer types:

```python
# Per-layer configs
q4_config = BaseQuantizeConfig(nbits=4, group_size=64)
q3_config = BaseQuantizeConfig(nbits=3, group_size=32)

quant_config = {
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
}

AutoHQQHFModel.quantize_model(model, quant_config=quant_config)
```

**Pattern 3: Selective Quantization**

Skip certain layers by setting config to `None`:

```python
quant_config = {
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'mlp.gate_proj': None,  # Skip quantization
}
```

### Linear Tags System

```mermaid
graph TD
    subgraph "Layer Name Hierarchy"
        FULL["Full name:<br/>model.layers.0.self_attn.q_proj"]
        FULL --> EXTRACT["name_to_linear_tag()"]
        EXTRACT --> TAG["Linear tag:<br/>self_attn.q_proj"]
    end
    
    subgraph "Model Linear Tags"
        MODEL["model.linear_tags"] --> LIST["['self_attn.q_proj'<br/>'self_attn.k_proj'<br/>'self_attn.v_proj'<br/>'self_attn.o_proj'<br/>'mlp.gate_proj'<br/>'mlp.up_proj'<br/>'mlp.down_proj']"]
    end
    
    subgraph "Config Matching"
        TAG --> MATCH["Match tag in<br/>quant_config dict"]
        LIST --> MATCH
        MATCH --> APPLY["Apply config to<br/>all layers with tag"]
    end
```

The `linear_tags` system identifies layer types:
- [hqq/models/base.py:60-68]() - `name_to_linear_tag()` extracts tag from full name
- [hqq/models/base.py:81-86]() - `get_linear_tags_from_model()` collects all unique tags
- [hqq/models/base.py:283-289]() - Configuration is matched to tags

Sources: [hqq/models/base.py:266-401](), [Readme.md:176-191]()

---

## HuggingFace Integration

HQQ integrates with Transformers' native quantization system through `HqqConfig`.

### Using HqqConfig

```python
from transformers import AutoModelForCausalLM, HqqConfig

# Create quantization config
quant_config = HqqConfig(nbits=4, group_size=64)

# Load and quantize in one step
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16,
    device_map="cuda",
    quantization_config=quant_config
)
```

### HqqConfig with Dynamic Per-Layer Settings

```python
from transformers import HqqConfig

# Different configs per layer type
q4_config = {'nbits': 4, 'group_size': 64}
q3_config = {'nbits': 3, 'group_size': 32}

quant_config = HqqConfig(dynamic_config={
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    'mlp.down_proj': q3_config,
})

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=quant_config,
    torch_dtype=torch.float16,
    device_map="cuda"
)
```

### HuggingFace vs HQQ Library Comparison

| Aspect | HuggingFace Integration | HQQ Library |
|--------|------------------------|-------------|
| Import | `from transformers import HqqConfig` | `from hqq.models.hf.base import AutoHQQHFModel` |
| Loading | `AutoModelForCausalLM.from_pretrained()` | Load model, then `quantize_model()` |
| Config format | `HqqConfig` object | `BaseQuantizeConfig` dict |
| Serialization | `save_pretrained()` / `from_pretrained()` | `save_quantized()` / `from_quantized()` |
| Compatibility | Standard HF ecosystem | HQQ-specific format |

Sources: [Readme.md:83-99](), [Readme.md:159-175]()

---

## HQQ Library Direct Usage

The HQQ library provides more control over the quantization process.

### Two-Step Quantization Workflow

```mermaid
graph LR
    subgraph "Step 1: Load Model"
        LOAD["AutoModelForCausalLM.<br/>from_pretrained()"]
        LOAD --> CPU["Model loaded<br/>on CPU<br/>torch_dtype=float16"]
    end
    
    subgraph "Step 2: Quantize"
        CPU --> QUANT["AutoHQQHFModel.<br/>quantize_model()"]
        QUANT --> GPU["Quantized model<br/>on GPU<br/>with HQQLinear layers"]
    end
```

### Implementation Example

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig

# Step 1: Load model on CPU
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16
)

# Step 2: Quantize
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda'
)
```

### Layer Patching Mechanism

```mermaid
graph TD
    subgraph "Model Traversal"
        START["model.named_modules()"] --> CHECK{"Module type?"}
    end
    
    subgraph "Linear Layer Path"
        CHECK -->|nn.Linear or HQQLinear| TAG["Extract linear_tag"]
        TAG --> LOOKUP["Lookup config in<br/>patch_params[tag]"]
        LOOKUP --> REPLACE["_patch_linear():<br/>Create HQQLinear"]
    end
    
    subgraph "Other Layer Path"
        CHECK -->|Other| CAST["_patch_other():<br/>Cast to compute_dtype<br/>Move to device"]
    end
    
    subgraph "Output"
        REPLACE --> UPDATED["Updated model"]
        CAST --> UPDATED
    end
```

The patching process is implemented in:
- [hqq/models/base.py:206-221]() - `BasePatch.patch_model()` orchestrates the process
- [hqq/models/base.py:135-161]() - `patch_linearlayers()` handles linear layers
- [hqq/models/base.py:350-373]() - `_patch_linear()` creates `HQQLinear` instances

Sources: [Readme.md:102-125](), [hqq/models/base.py:266-401]()

---

## Device Management During Quantization

HQQ supports multiple device placement strategies during quantization.

### Device Placement Strategies

**Strategy 1: Single Device (String)**

```python
# All layers on one device
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    device='cuda'  # or 'cuda:0', 'cuda:1', etc.
)
```

**Strategy 2: Multi-Device (List)**

```python
# Distribute across multiple GPUs
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    device=['cuda:0', 'cuda:1', 'cuda:2', 'cuda:3']
)
```

**Strategy 3: Custom Device Map (Dict)**

```python
# Explicit control over block placement
device_map = {
    'model.embed_tokens': 'cuda:0',
    'model.layers.0': 'cuda:0',
    'model.layers.1': 'cuda:0',
    'model.layers.2': 'cuda:1',
    'model.layers.3': 'cuda:1',
    'model.norm': 'cuda:1',
    'lm_head': 'cuda:1',
}

AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    device=device_map
)
```

### Device Mapping Process

```mermaid
graph TD
    subgraph "Device Input Processing"
        INPUT{"device type?"}
        INPUT -->|str| SINGLE["Single device mode<br/>num_devices=1"]
        INPUT -->|list| MULTI["Multi-device mode<br/>num_devices=len(device)"]
        INPUT -->|dict| CUSTOM["Custom device map<br/>num_devices=len(set(values))"]
    end
    
    subgraph "Node-to-Device Mapping"
        SINGLE --> BUILD_SINGLE["device_map = {node: device}"]
        MULTI --> BUILD_MULTI["Distribute blocks<br/>across devices evenly"]
        CUSTOM --> BUILD_CUSTOM["Use provided mapping"]
        
        BUILD_SINGLE --> NODE_MAP["node_to_device"]
        BUILD_MULTI --> NODE_MAP
        BUILD_CUSTOM --> NODE_MAP
    end
    
    subgraph "Layer Assignment"
        NODE_MAP --> ASSIGN["For each module:<br/>module.device = device_map[name]"]
    end
    
    subgraph "Multi-GPU Hooks"
        ASSIGN --> HOOK_CHECK{"num_devices > 1?"}
        HOOK_CHECK -->|Yes| ADD_HOOKS["Add forward_device_hooked<br/>to input node and blocks"]
        HOOK_CHECK -->|No| SKIP["No hooks needed"]
    end
```

The device mapping logic is in:
- [hqq/models/base.py:307-347]() - Device map construction
- [hqq/models/base.py:376-394]() - Multi-device hook insertion
- [hqq/models/base.py:89-106]() - `forward_device_hooked()` function

### Multi-GPU Considerations

When using multiple GPUs, HQQ automatically adds device transfer hooks:

1. **Input node hook**: Ensures first layer receives inputs on correct device
2. **Block hooks**: Transfers tensors between devices at block boundaries

The hooks use `forward_device_hooked()` [hqq/models/base.py:89-106]() which:
- Wraps the original forward function
- Automatically moves inputs to the layer's assigned device
- Preserves both positional and keyword arguments

Sources: [hqq/models/base.py:266-401]()

---

## Per-Layer Configuration Patterns

### Configuration Dictionary Structure

```mermaid
graph LR
    subgraph "Input: quant_config dict"
        DICT["quant_config = {<br/>'self_attn.q_proj': config1,<br/>'self_attn.k_proj': config2,<br/>'mlp.gate_proj': None,<br/>}"]
    end
    
    subgraph "Processing in quantize_model()"
        CHECK{"Keys match<br/>model.linear_tags?"}
        CHECK -->|Yes| PER_LAYER["Use per-layer configs"]
        CHECK -->|No| UNIFORM["Apply same config<br/>to all layers"]
    end
    
    subgraph "patch_params Creation"
        PER_LAYER --> MERGE["patch_params = {<br/>tag: None for tag in linear_tags<br/>}<br/>patch_params.update(quant_config)"]
        UNIFORM --> COPY["patch_params = {<br/>tag: quant_config for tag in linear_tags<br/>}"]
    end
    
    subgraph "Layer Replacement"
        MERGE --> PATCH["For each layer:<br/>config = patch_params[linear_tag]<br/>Create HQQLinear if config else skip"]
        COPY --> PATCH
    end
```

### Mixed Precision Example

```python
# 4-bit for attention, 3-bit for MLP, skip embeddings
from hqq.core.quantize import BaseQuantizeConfig

q4_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
q3_config = BaseQuantizeConfig(nbits=3, group_size=32, axis=1)
q2_config = BaseQuantizeConfig(nbits=2, group_size=64, axis=1)

quant_config = {
    # Attention: 4-bit
    'self_attn.q_proj': q4_config,
    'self_attn.k_proj': q4_config,
    'self_attn.v_proj': q4_config,
    'self_attn.o_proj': q4_config,
    
    # MLP: 3-bit
    'mlp.gate_proj': q3_config,
    'mlp.up_proj': q3_config,
    
    # Output projection: 2-bit
    'mlp.down_proj': q2_config,
}
```

### Layer Tag Extraction

The system extracts layer tags by removing model structure markers:

```python
# Full name: "model.layers.31.self_attn.k_proj"
# Linear tag: "self_attn.k_proj"

# Implementation in name_to_linear_tag()
def name_to_linear_tag(name: str) -> str:
    return ".".join([
        n for n in name.split(".")
        if ((n not in ["model", "layers"]) and (not n.isnumeric()))
    ])
```

This is implemented in [hqq/models/base.py:60-68]().

Sources: [Readme.md:157-191](), [hqq/models/base.py:283-289]()

---

## Quantization Configuration Reference

### BaseQuantizeConfig Parameters

The `BaseQuantizeConfig()` function creates quantization configurations:

```python
from hqq.core.quantize import BaseQuantizeConfig

config = BaseQuantizeConfig(
    nbits=4,              # Bits: 1, 2, 3, 4, 8
    group_size=64,        # Group size: 32, 64, 128, or None
    quant_zero=False,     # Quantize zero-points (deprecated)
    quant_scale=False,    # Quantize scales (deprecated)
    offload_meta=False,   # Offload metadata to CPU (deprecated)
    view_as_float=False,  # Store as float vs packed int
    axis=1,               # Quantization axis: 0 or 1
)
```

### Parameter Effects

| Parameter | Values | Effect |
|-----------|--------|--------|
| `nbits` | 1, 2, 3, 4, 8 | Bits per weight value; lower = more compression |
| `group_size` | 32, 64, 128, None | Quantization granularity; smaller = better quality |
| `axis` | 0, 1 | Axis=0: better quality; Axis=1: enables fast backends |
| `view_as_float` | bool | If True, store packed weights as compute_dtype instead of uint8/int32 |

### Axis Selection Impact

```mermaid
graph TD
    AXIS["axis parameter"] --> CHOICE{"Value?"}
    
    CHOICE -->|"axis=0"| AX0_PROS["Advantages:<br/>- Better quantization quality<br/>- Especially at low bits"]
    CHOICE -->|"axis=0"| AX0_CONS["Limitations:<br/>- Only ATEN backend available<br/>- No optimized backends<br/>- Slower inference"]
    
    CHOICE -->|"axis=1"| AX1_PROS["Advantages:<br/>- Optimized backends supported<br/>- torchao_int4, bitblas, gemlite<br/>- Much faster inference"]
    CHOICE -->|"axis=1"| AX1_CONS["Limitations:<br/>- Slightly lower quality<br/>- Especially at very low bits"]
```

**Recommended Settings:**

- **Production inference**: `axis=1, nbits=4, group_size=64` (enables fast backends)
- **Best quality**: `axis=0, nbits=4, group_size=64` (slower but better)
- **Maximum compression**: `axis=1, nbits=2, group_size=64`

Sources: [hqq/core/quantize.py:1076-1152](), [Readme.md:27-32]()

---

## Complete Quantization Examples

### Example 1: Basic Model Quantization

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
import torch

# Load model
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16
)

# Create config
quant_config = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    axis=1,  # Enable optimized backends
    view_as_float=True
)

# Quantize
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda'
)
```

### Example 2: Mixed Precision with Multi-GPU

```python
# Define per-layer configs
attention_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
mlp_config = BaseQuantizeConfig(nbits=3, group_size=32, axis=1)

quant_config = {
    'self_attn.q_proj': attention_config,
    'self_attn.k_proj': attention_config,
    'self_attn.v_proj': attention_config,
    'self_attn.o_proj': attention_config,
    'mlp.gate_proj': mlp_config,
    'mlp.up_proj': mlp_config,
    'mlp.down_proj': mlp_config,
}

# Quantize across 4 GPUs
AutoHQQHFModel.quantize_model(
    model,
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device=['cuda:0', 'cuda:1', 'cuda:2', 'cuda:3']
)
```

### Example 3: HuggingFace Native API

```python
from transformers import AutoModelForCausalLM, HqqConfig

# One-step load and quantize
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16,
    device_map="cuda",
    quantization_config=HqqConfig(nbits=4, group_size=64)
)

# Save for later
model.save_pretrained("./quantized_model")

# Load quantized model
model = AutoModelForCausalLM.from_pretrained("./quantized_model")
```

Sources: [Readme.md:83-125](), [tests/test_quantize.py:185-203]()

---

## Troubleshooting and Best Practices

### Common Issues

**Issue: "Model was already quantized"**
- **Cause**: Calling `quantize_model()` twice on the same model
- **Solution**: Check `model.hqq_quantized` flag before quantization
- **Code**: [hqq/models/base.py:275-277]()

**Issue: Group size not divisible**
- **Cause**: `group_size` doesn't evenly divide tensor dimensions
- **Solution**: Use `group_size=None` for full-tensor quantization, or ensure divisibility
- **Code**: [hqq/core/quantize.py:94-100]()

**Issue: Axis parameter warnings**
- **Cause**: Using optimized backends with `axis=0`
- **Solution**: Use `axis=1` for optimized backends, or use ATEN backend with `axis=0`
- **Code**: [hqq/core/quantize.py:500-510]()

### Best Practices

1. **Always specify `view_as_float=True`** for safetensors compatibility and cleaner serialization
2. **Use `del_orig=True`** when quantizing to free memory immediately
3. **Set `group_size=None` carefully**: Provides full-tensor quantization but loses granularity
4. **Check device memory**: Quantization temporarily requires full-precision weights + quantized weights
5. **Test configurations**: Run inference tests before deploying to ensure quality meets requirements

### Memory Optimization Tips

```mermaid
graph TD
    START["Need to quantize<br/>large model"] --> MEM{"Memory<br/>sufficient?"}
    
    MEM -->|No| OPT1["Option 1:<br/>Quantize layer-by-layer<br/>with initialize=False"]
    MEM -->|No| OPT2["Option 2:<br/>Use device='cpu'<br/>then move to GPU"]
    MEM -->|No| OPT3["Option 3:<br/>Multi-GPU device map<br/>distribute blocks"]
    
    MEM -->|Yes| DIRECT["Direct quantization<br/>with quantize_model()"]
    
    OPT1 --> CHECK
    OPT2 --> CHECK
    OPT3 --> CHECK
    DIRECT --> CHECK
    
    CHECK["Quantized model"] --> VERIFY["Verify:<br/>- Check forward pass<br/>- Compare outputs<br/>- Measure perplexity"]
```

Sources: [hqq/core/quantize.py:391-463](), [hqq/models/base.py:266-401]()

---

# Page: Saving and Loading

# Saving and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/models/base.py](hqq/models/base.py)

</details>



This page documents all methods for serializing and deserializing quantized HQQ models. It covers the native HQQ format (`save_quantized`, `from_quantized`), the universal safetensors format (`save_to_safetensors`), and HuggingFace Hub integration for model distribution and sharing.

For information about the initial quantization process, see [Quantizing Models](#5.1). For backend optimization after loading, see [Backend Selection with prepare_for_inference](#6.1).

---

## Serialization Formats

HQQ supports three distinct serialization formats, each with different compatibility characteristics:

| Format | Save Method | Load Method | HF Hub Compatible | Transformers Compatible | Use Case |
|--------|-------------|-------------|-------------------|------------------------|----------|
| **HQQ Native** | `AutoHQQHFModel.save_quantized()` | `AutoHQQHFModel.from_quantized()` | ✅ Yes | ❌ No | Maximum flexibility, HQQ-specific features |
| **Safetensors** | `AutoHQQHFModel.save_to_safetensors()` | `AutoModelForCausalLM.from_pretrained()` | ✅ Yes | ✅ Yes | Universal compatibility, production deployment |
| **HF Native** | `model.save_pretrained()` | `AutoModelForCausalLM.from_pretrained()` | ✅ Yes | ✅ Yes | When using HqqConfig integration |

**Sources:** [Readme.md:99-128](), [hqq/models/base.py:425-647]()

---

## Saving Models

### HQQ Native Format - save_quantized

The `save_quantized` method creates an HQQ-specific format optimized for flexibility and custom features. This format stores quantized weights and metadata in a proprietary structure.

```mermaid
flowchart TB
    MODEL["Quantized Model<br/>(HQQLinear layers)"]
    
    SAVE_QUANT["BaseHQQModel.save_quantized<br/>(model, save_dir)"]
    
    CACHE["cache_model()<br/>Save architecture config"]
    
    SERIALIZE["serialize_weights()<br/>Extract state_dicts"]
    
    subgraph "Per-Module Processing"
        MODULE["For each module:<br/>module.state_dict()"]
        DISABLE["encoded_state_dict = False"]
        EXTRACT["Extract W_q, meta, etc."]
    end
    
    SAVE_WEIGHTS["save_weights()<br/>torch.save to qmodel.pt"]
    
    subgraph "Output Files"
        CONFIG["config.json<br/>Model architecture"]
        WEIGHTS["qmodel.pt<br/>Quantized weights dict"]
    end
    
    MODEL --> SAVE_QUANT
    SAVE_QUANT --> CACHE
    SAVE_QUANT --> SERIALIZE
    
    CACHE --> CONFIG
    
    SERIALIZE --> MODULE
    MODULE --> DISABLE
    DISABLE --> EXTRACT
    EXTRACT --> SAVE_WEIGHTS
    
    SAVE_WEIGHTS --> WEIGHTS
    
    style SAVE_QUANT fill:#e1f5ff
    style SERIALIZE fill:#fff3e0
    style CONFIG fill:#e8f5e9
    style WEIGHTS fill:#e8f5e9
```

**Key implementation details:**

- **Method:** `BaseHQQModel.save_quantized(model, save_dir, verbose=False)` [hqq/models/base.py:425-434]()
- **Architecture storage:** `cache_model(model, save_dir)` saves model configuration [hqq/models/base.py:233-235]()
- **Weight serialization:** `serialize_weights(model)` iterates through all modules and extracts their `state_dict()` [hqq/models/base.py:404-422]()
- **File output:** `save_weights(weights, save_dir)` uses `torch.save()` to write `qmodel.pt` [hqq/models/base.py:248-250]()
- **Encoding control:** Sets `module.encoded_state_dict = False` to disable safetensors encoding [hqq/models/base.py:413]()

**Usage example:**

```python
from hqq.models.hf.base import AutoHQQHFModel

# After quantizing model
AutoHQQHFModel.save_quantized(model, save_dir="./quantized_model")
```

**Important:** Models must be saved **before** any patching operations (like `prepare_for_inference`) to ensure compatibility [Readme.md:117]().

**Sources:** [hqq/models/base.py:425-434](), [hqq/models/base.py:404-422](), [Readme.md:113-125]()

---

### Safetensors Format - save_to_safetensors

The `save_to_safetensors` method creates a universal format compatible with HuggingFace transformers, vLLM, and other frameworks. This format splits large models across multiple files for efficient loading.

```mermaid
flowchart TB
    MODEL["Quantized Model"]
    
    SAVE_ST["BaseHQQModel.save_to_safetensors<br/>(model, save_dir, num_blocks_per_file)"]
    
    GET_LAYERS["Determine num_layers<br/>from config or count"]
    
    STATE_DICT["model.state_dict()<br/>Extract all tensors"]
    
    CALC_CHUNKS["Calculate num_chunks<br/>= num_layers // num_blocks_per_file"]
    
    SINGLE{"num_chunks <= 1?"}
    
    SINGLE_FILE["Save as single<br/>model.safetensors"]
    
    subgraph "Multi-File Processing"
        ITERATE["For each chunk_id"]
        SELECT_LAYERS["Select layers for chunk<br/>based on layer index"]
        SAVE_CHUNK["save_file(chunk, model-xxxxx-of-xxxxx.safetensors)"]
        BUILD_INDEX["Build weight_map index"]
    end
    
    INDEX_FILE["Save model.safetensors.index.json<br/>{weight_map, metadata}"]
    
    CONFIG_JSON["Save config.json<br/>from model.config"]
    
    MODEL --> SAVE_ST
    SAVE_ST --> GET_LAYERS
    GET_LAYERS --> STATE_DICT
    STATE_DICT --> CALC_CHUNKS
    CALC_CHUNKS --> SINGLE
    
    SINGLE -->|Yes| SINGLE_FILE
    SINGLE -->|No| ITERATE
    
    ITERATE --> SELECT_LAYERS
    SELECT_LAYERS --> SAVE_CHUNK
    SAVE_CHUNK --> BUILD_INDEX
    BUILD_INDEX --> INDEX_FILE
    
    SAVE_ST --> CONFIG_JSON
    
    style SAVE_ST fill:#e1f5ff
    style SAVE_CHUNK fill:#fff3e0
    style INDEX_FILE fill:#e8f5e9
    style CONFIG_JSON fill:#e8f5e9
```

**Key implementation details:**

- **Method:** `BaseHQQModel.save_to_safetensors(model, save_dir, num_blocks_per_file=5, verbose=True)` [hqq/models/base.py:545-647]()
- **Layer counting:** Attempts to use `model.config.num_hidden_layers`, falls back to counting linear layers [hqq/models/base.py:571-574]()
- **Chunking strategy:** Splits model into `num_layers // num_blocks_per_file` chunks [hqq/models/base.py:589]()
- **Single file optimization:** If `num_chunks <= 1`, saves as single `model.safetensors` [hqq/models/base.py:592-594]()
- **File naming:** Uses pattern `model-{i:05d}-of-{num_files:05d}.safetensors` [hqq/models/base.py:552-554]()
- **Index generation:** Creates `model.safetensors.index.json` mapping weights to files [hqq/models/base.py:645-647]()
- **Config handling:** Removes internal attributes like `_attn_implementation_autoset` before saving [hqq/models/base.py:583-584]()

**Usage example:**

```python
from hqq.models.hf.base import AutoHQQHFModel

# Save as safetensors with 5 layers per file
AutoHQQHFModel.save_to_safetensors(
    model, 
    save_dir="./model_safetensors",
    num_blocks_per_file=5
)
```

**File structure for multi-file output:**
```
model_safetensors/
├── config.json
├── model-00001-of-00003.safetensors
├── model-00002-of-00003.safetensors
├── model-00003-of-00003.safetensors
└── model.safetensors.index.json
```

**Sources:** [hqq/models/base.py:545-647](), [Readme.md:120-121]()

---

### HuggingFace Native Format - save_pretrained

When using HQQ through the HuggingFace transformers integration with `HqqConfig`, models can be saved using the standard `save_pretrained` method.

```python
from transformers import AutoModelForCausalLM, HqqConfig

# Quantize via HF integration
quant_config = HqqConfig(nbits=4, group_size=64)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    quantization_config=quant_config,
    device_map="cuda"
)

# Save using standard HF method
model.save_pretrained("./hf_quantized_model")
```

This format is fully compatible with `from_pretrained` and the HuggingFace ecosystem.

**Sources:** [Readme.md:84-99]()

---

## Loading Models

### HQQ Native Format - from_quantized

The `from_quantized` method loads models saved with `save_quantized`, supporting both local paths and HuggingFace Hub repositories.

```mermaid
flowchart TB
    INPUT["save_dir_or_hub<br/>(path or hub repo)"]
    
    FROM_Q["BaseHQQModel.from_quantized<br/>(save_dir_or_hub, compute_dtype, device)"]
    
    SNAPSHOT["try_snapshot_download()<br/>Download from HF Hub if needed"]
    
    CHECK_FILES{"Files exist?<br/>config.json<br/>qmodel.pt"}
    
    ERROR["Raise Exception:<br/>Missing files"]
    
    CREATE["create_model(save_dir)<br/>Create empty model"]
    
    SETUP["setup_model(model)<br/>autoname_modules<br/>set_auto_linear_tags"]
    
    LOAD_W["load_weights(save_dir, device)<br/>torch.load qmodel.pt"]
    
    subgraph "Module Loading"
        PATCH_CALL["patch_model()<br/>with _load_module"]
        
        FOR_EACH["For each module"]
        
        CHECK_W{"W_q in<br/>state_dict?"}
        
        CREATE_HQQ["Create HQQLinear<br/>load_state_dict"]
        
        LOAD_PARAM["Load as nn.Parameter<br/>for non-quantized layers"]
    end
    
    POST_LOAD["post_module_load()<br/>Load non-module weights"]
    
    ADAPTER{"adapter<br/>specified?"}
    
    LOAD_LORA["PeftUtils.load_lora_weights<br/>PeftUtils.cast_lora_weights"]
    
    OUTPUT["Loaded Model"]
    
    INPUT --> FROM_Q
    FROM_Q --> SNAPSHOT
    SNAPSHOT --> CHECK_FILES
    
    CHECK_FILES -->|No| ERROR
    CHECK_FILES -->|Yes| CREATE
    
    CREATE --> SETUP
    SETUP --> LOAD_W
    LOAD_W --> PATCH_CALL
    
    PATCH_CALL --> FOR_EACH
    FOR_EACH --> CHECK_W
    
    CHECK_W -->|Yes| CREATE_HQQ
    CHECK_W -->|No| LOAD_PARAM
    
    CREATE_HQQ --> POST_LOAD
    LOAD_PARAM --> POST_LOAD
    
    POST_LOAD --> ADAPTER
    
    ADAPTER -->|Yes| LOAD_LORA
    ADAPTER -->|No| OUTPUT
    
    LOAD_LORA --> OUTPUT
    
    style FROM_Q fill:#e1f5ff
    style SNAPSHOT fill:#fff3e0
    style CREATE_HQQ fill:#e8f5e9
    style OUTPUT fill:#f3e5f5
```

**Key implementation details:**

- **Method:** `BaseHQQModel.from_quantized(save_dir_or_hub, compute_dtype=float16, device="cuda", cache_dir="", adapter=None, **kwargs)` [hqq/models/base.py:463-543]()
- **Hub integration:** `try_snapshot_download()` uses `huggingface_hub.snapshot_download()` for remote repositories [hqq/models/base.py:436-455]()
- **Model creation:** `create_model(save_dir, kwargs)` is framework-specific (abstract method) [hqq/models/base.py:228-230]()
- **Weight loading:** Uses `torch.load()` with `weights_only=True` for security [hqq/models/base.py:254-257]()
- **Module reconstruction:** `_load_module` closure checks for `W_q` key to distinguish quantized layers [hqq/models/base.py:499]()
- **HQQLinear initialization:** Creates new `HQQLinear` with `linear_layer=None` and loads state dict [hqq/models/base.py:500-506]()
- **Non-module weights:** `post_module_load()` handles weights not part of any module [hqq/models/base.py:458-460]()
- **Adapter support:** Automatically loads LoRA adapters if `adapter` parameter specified [hqq/models/base.py:536-541]()

**Usage examples:**

```python
from hqq.models.hf.base import AutoHQQHFModel

# Load from local directory
model = AutoHQQHFModel.from_quantized(
    "./quantized_model",
    compute_dtype=torch.float16,
    device="cuda"
)

# Load from HuggingFace Hub
model = AutoHQQHFModel.from_quantized(
    "username/model-hqq-4bit",
    cache_dir="./hf_cache"
)

# Load with LoRA adapter
model = AutoHQQHFModel.from_quantized(
    "./quantized_model",
    adapter="lora_weights.pt"
)
```

**Sources:** [hqq/models/base.py:463-543](), [hqq/models/base.py:436-455](), [Readme.md:123-125]()

---

### HuggingFace Format - from_pretrained

Models saved as safetensors or via HuggingFace integration can be loaded using the standard transformers API.

```python
from transformers import AutoModelForCausalLM

# Load safetensors format
model = AutoModelForCausalLM.from_pretrained(
    "./model_safetensors",
    device_map="cuda"
)

# Load from HuggingFace Hub
model = AutoModelForCausalLM.from_pretrained(
    "username/model-hqq-4bit",
    device_map="cuda"
)
```

This method works for models saved with `save_to_safetensors` or `save_pretrained` but **not** for models saved with `save_quantized`.

**Sources:** [Readme.md:99](), [Readme.md:127]()

---

## File Structure and Formats

### HQQ Native Format Directory Structure

```
quantized_model/
├── config.json          # Model architecture configuration
└── qmodel.pt           # Quantized weights (torch.save format)
```

**config.json:** Framework-specific configuration saved by `cache_model()` [hqq/models/base.py:233-235]()

**qmodel.pt:** Dictionary mapping module names to state dicts containing:
- `W_q`: Quantized weights (packed bits)
- `meta`: Quantization metadata (scale, zero, shape)
- Additional layer parameters

**Sources:** [hqq/models/base.py:240-250]()

---

### Safetensors Format Directory Structure

#### Single File (small models)
```
model_safetensors/
├── config.json          # HuggingFace model config
└── model.safetensors   # All weights in one file
```

#### Multi-File (large models)
```
model_safetensors/
├── config.json                      # HuggingFace model config
├── model-00001-of-00003.safetensors # First chunk of weights
├── model-00002-of-00003.safetensors # Second chunk
├── model-00003-of-00003.safetensors # Final chunk
└── model.safetensors.index.json    # Weight-to-file mapping
```

**model.safetensors.index.json structure:**
```json
{
  "weight_map": {
    "model.layers.0.self_attn.q_proj.W_q": "model-00001-of-00003.safetensors",
    "model.layers.0.self_attn.q_proj.meta.scale": "model-00001-of-00003.safetensors",
    ...
  },
  "metadata": {
    "total_size": 4294967296
  }
}
```

**Sources:** [hqq/models/base.py:545-647]()

---

## Format Comparison and Selection Guide

```mermaid
flowchart TB
    START["Need to save<br/>quantized model"]
    
    USE_CASE{"Primary<br/>use case?"}
    
    HQQ_FEATURES["Using HQQ-specific features?<br/>• Custom quantization configs<br/>• Adapter management<br/>• Manual patching"]
    
    UNIVERSAL["Need universal compatibility?<br/>• Load with transformers<br/>• Use with vLLM<br/>• Deploy to HF Hub"]
    
    INTEGRATED["Used HqqConfig<br/>for quantization?"]
    
    SAVE_QUANTIZED["save_quantized()<br/>+ from_quantized()"]
    
    SAVE_SAFETENSORS["save_to_safetensors()<br/>+ from_pretrained()"]
    
    SAVE_PRETRAINED["save_pretrained()<br/>+ from_pretrained()"]
    
    NOTE_COMPAT["⚠️ Not compatible with<br/>transformers from_pretrained"]
    
    NOTE_UNIVERSAL["✅ Universal compatibility<br/>✅ HF Hub ready"]
    
    START --> USE_CASE
    
    USE_CASE -->|HQQ-specific| HQQ_FEATURES
    USE_CASE -->|Universal| UNIVERSAL
    USE_CASE -->|HF Integration| INTEGRATED
    
    HQQ_FEATURES --> SAVE_QUANTIZED
    UNIVERSAL --> SAVE_SAFETENSORS
    INTEGRATED --> SAVE_PRETRAINED
    
    SAVE_QUANTIZED --> NOTE_COMPAT
    SAVE_SAFETENSORS --> NOTE_UNIVERSAL
    SAVE_PRETRAINED --> NOTE_UNIVERSAL
    
    style SAVE_QUANTIZED fill:#e1f5ff
    style SAVE_SAFETENSORS fill:#fff3e0
    style SAVE_PRETRAINED fill:#e8f5e9
```

**Decision criteria:**

| Scenario | Recommended Format | Reason |
|----------|-------------------|---------|
| Research/experimentation with custom configs | HQQ Native (`save_quantized`) | Maximum flexibility, fast iteration |
| Production deployment | Safetensors (`save_to_safetensors`) | Universal compatibility, efficient loading |
| Sharing on HuggingFace Hub | Safetensors or HF Native | Standard format, broad ecosystem support |
| Using HqqConfig integration | HF Native (`save_pretrained`) | Seamless transformers integration |
| Managing LoRA adapters | HQQ Native | Built-in adapter support |
| vLLM deployment | Safetensors | vLLM compatibility [Readme.md:194-219]() |

**Sources:** [Readme.md:99-128](), [hqq/models/base.py:425-647]()

---

## Important Considerations

### Pre-Save Requirements

**Models must be saved BEFORE patching operations:**

```python
# ✅ CORRECT - Save before prepare_for_inference
AutoHQQHFModel.save_quantized(model, save_dir)
prepare_for_inference(model, backend="torchao_int4")

# ❌ WRONG - Patching makes model incompatible with save
prepare_for_inference(model, backend="torchao_int4")
AutoHQQHFModel.save_quantized(model, save_dir)  # May fail or produce incompatible output
```

The `prepare_for_inference` function modifies model layers to use backend-specific implementations, which may not be serializable with the native format [Readme.md:117]().

**Sources:** [Readme.md:117]()

---

### Cross-Format Compatibility

```mermaid
graph LR
    HQQ_SAVE["save_quantized<br/>(HQQ format)"]
    ST_SAVE["save_to_safetensors<br/>(Safetensors)"]
    HF_SAVE["save_pretrained<br/>(HF format)"]
    
    HQQ_LOAD["from_quantized"]
    HF_LOAD["from_pretrained"]
    
    HQQ_SAVE -->|✅| HQQ_LOAD
    HQQ_SAVE -.->|❌| HF_LOAD
    
    ST_SAVE -->|❌| HQQ_LOAD
    ST_SAVE -->|✅| HF_LOAD
    
    HF_SAVE -->|❌| HQQ_LOAD
    HF_SAVE -->|✅| HF_LOAD
    
    style HQQ_SAVE fill:#e1f5ff
    style ST_SAVE fill:#fff3e0
    style HF_SAVE fill:#e8f5e9
```

**Key compatibility rules:**

1. **HQQ format → HQQ loader only:** Models saved with `save_quantized` can ONLY be loaded with `from_quantized` [Readme.md:127]()
2. **Safetensors → HF loader:** Models saved with `save_to_safetensors` use standard `from_pretrained` [Readme.md:120-121]()
3. **No cross-loading:** HQQ format is not compatible with `from_pretrained`, and safetensors format is not compatible with `from_quantized`
4. **One-way conversion:** You can convert HQQ format to safetensors by loading with `from_quantized` and saving with `save_to_safetensors`

**Sources:** [Readme.md:99-128]()

---

### Device Placement During Loading

The `from_quantized` method supports flexible device placement:

```python
# Single device
model = AutoHQQHFModel.from_quantized(save_dir, device="cuda:0")

# Will be placed on specified device during loading
# Uses torch.load() with map_location parameter
```

Device mapping is handled by the `map_location` parameter in `torch.load()` [hqq/models/base.py:254-257]().

For multi-GPU placement after loading, see [Device Management and Multi-GPU](#5.3).

**Sources:** [hqq/models/base.py:463-543](), [hqq/models/base.py:254-257]()

---

### HuggingFace Hub Integration

Both HQQ native and safetensors formats support HuggingFace Hub:

```python
# Save locally first
AutoHQQHFModel.save_quantized(model, "./local_model")

# Then push to hub using huggingface_hub
from huggingface_hub import upload_folder
upload_folder(
    folder_path="./local_model",
    repo_id="username/model-hqq-4bit",
    repo_type="model"
)

# Load from hub
model = AutoHQQHFModel.from_quantized(
    "username/model-hqq-4bit",
    cache_dir="./hf_cache"  # Optional cache directory
)
```

The `try_snapshot_download` method automatically handles hub downloads using `huggingface_hub.snapshot_download()` [hqq/models/base.py:436-455]().

**Sources:** [hqq/models/base.py:436-455](), [hqq/models/base.py:463-473]()

---

### State Dict Encoding Control

HQQ controls safetensors encoding during serialization:

```python
# Inside serialize_weights [hqq/models/base.py:413]
module.encoded_state_dict = False
state_dict = module.state_dict()
```

This ensures quantized parameters are stored in their native format rather than being re-encoded for safetensors during the `save_quantized` process.

**Sources:** [hqq/models/base.py:413]()

---

## Method Reference

### BaseHQQModel Class Methods

**Saving methods:**
- `save_quantized(model, save_dir, verbose=False)` [hqq/models/base.py:425-434]()
- `save_to_safetensors(model, save_dir, num_blocks_per_file=5, verbose=True)` [hqq/models/base.py:545-647]()
- `serialize_weights(model, verbose=False) -> dict` [hqq/models/base.py:404-422]()
- `save_weights(weights, save_dir)` [hqq/models/base.py:248-250]()

**Loading methods:**
- `from_quantized(save_dir_or_hub, compute_dtype=float16, device="cuda", cache_dir="", adapter=None, **kwargs)` [hqq/models/base.py:463-543]()
- `load_weights(save_dir, map_location=None)` [hqq/models/base.py:253-257]()
- `try_snapshot_download(save_dir_or_hub, cache_dir="")` [hqq/models/base.py:436-455]()

**Configuration methods:**
- `cache_model(model, save_dir)` - Abstract, framework-specific [hqq/models/base.py:233-235]()
- `create_model(save_dir, kwargs)` - Abstract, framework-specific [hqq/models/base.py:228-230]()
- `post_module_load(model, weights)` - Hook for non-module weights [hqq/models/base.py:458-460]()

**File path helpers:**
- `get_config_file(save_dir) -> str` [hqq/models/base.py:240-241]()
- `get_weight_file(save_dir) -> str` [hqq/models/base.py:243-245]()

**Sources:** [hqq/models/base.py:224-647]()

---

# Page: Device Management and Multi-GPU

# Device Management and Multi-GPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [hqq/models/base.py](hqq/models/base.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



This page describes how HQQ manages device placement for quantized models and supports multi-GPU distribution. Device management is critical for optimizing memory usage and inference performance across single or multiple GPUs.

**Scope**: This page covers device placement strategies for `HQQLinear` layers, multi-GPU model distribution, device mapping configuration, and automatic input routing mechanisms. For model quantization configuration, see [5.1](#5.1). For saving/loading models with device considerations, see [5.2](#5.2).

## Device Placement for HQQLinear Layers

### Core Device Methods

`HQQLinear` provides device management methods that handle both quantized weights (`W_q`) and quantization metadata (scale, zero):

```mermaid
graph TB
    subgraph "HQQLinear Device State"
        WQ["W_q: quantized weights"]
        META["meta: dict with scale/zero/shape"]
        BIAS["bias: optional bias tensor"]
        DEVICE_ATTR["device: str attribute"]
        COMPUTE_DTYPE["compute_dtype: torch.dtype"]
    end
    
    subgraph "Device Operations"
        CUDA["cuda(device)<br/>Move to GPU"]
        TO["to(*args, **kwargs)<br/>Limited support"]
        CPU["cpu()<br/>Move to CPU"]
    end
    
    subgraph "Internal Device Logic"
        QUANTIZER_CUDA["Quantizer.cuda(W_q, meta, device)<br/>Moves both weights and metadata"]
        QUANTIZER_CPU["Quantizer.cpu(W_q, meta)<br/>Out-of-place copy to CPU"]
        PARAM_WRAP["nn.Parameter wrapping<br/>for autograd compatibility"]
    end
    
    CUDA --> QUANTIZER_CUDA
    CPU --> QUANTIZER_CPU
    
    QUANTIZER_CUDA --> WQ
    QUANTIZER_CUDA --> META
    QUANTIZER_CUDA --> BIAS
    
    QUANTIZER_CPU --> WQ
    QUANTIZER_CPU --> META
```

**Figure 1: HQQLinear Device Management Architecture**

The `cuda()` method is the primary device placement mechanism. It handles several components:

- **Quantized weights** (`W_q`): Moved to target device and wrapped as `nn.Parameter`
- **Scale/zero metadata**: All tensors in `meta` dict moved to target device with `compute_dtype`
- **Quantized metadata**: If scale/zero are themselves quantized, their metadata is also moved
- **Offloaded metadata**: Special handling for CPU pinned memory (see Metadata Offloading section)
- **Bias**: If present, moved to target device with `compute_dtype`

Sources: [hqq/core/quantize.py:515-583]()

### Device Placement During Initialization

When creating an `HQQLinear` layer, the `device` parameter controls where quantization occurs and where the layer resides:

```mermaid
flowchart LR
    INIT["HQQLinear.__init__<br/>device parameter"]
    
    QUANT["quantize()<br/>Performs quantization<br/>on specified device"]
    
    CUDA_CALL["cuda(device)<br/>Final device placement"]
    
    GPU_MEM["GPU Memory<br/>W_q + metadata"]
    
    INIT -->|"device='cuda:0'"| QUANT
    QUANT --> CUDA_CALL
    CUDA_CALL --> GPU_MEM
    
    INIT2["HQQLinear.__init__<br/>device='cpu'"]
    QUANT2["quantize()<br/>on CPU"]
    CPU_MEM["CPU Memory<br/>W_q + metadata"]
    
    INIT2 --> QUANT2
    QUANT2 --> CPU_MEM
```

**Figure 2: Device Flow During Layer Initialization**

Sources: [hqq/core/quantize.py:391-426](), [hqq/core/quantize.py:789-833]()

### Quantizer Device Utilities

The `Quantizer` class provides low-level device management utilities:

| Method | Purpose | Behavior |
|--------|---------|----------|
| `Quantizer.cuda(W_q, meta, device)` | Move to GPU (in-place) | Modifies `W_q` and `meta` directly, moves all tensors to `device` |
| `Quantizer.cpu(W_q, meta)` | Move to CPU (out-of-place) | Creates new copies on CPU, original remains unchanged |
| `Quantizer.to_inplace(W_q, meta, device)` | Generic in-place move | Used by `cuda()`, modifies inputs |
| `Quantizer.to_ooplace(W_q, meta, device)` | Generic out-of-place move | Used by `cpu()`, creates copies |

The in-place vs. out-of-place distinction is important for memory management. GPU transfers typically use in-place operations to avoid memory duplication, while CPU operations use out-of-place to preserve GPU data.

Sources: [hqq/core/quantize.py:202-248]()

## Multi-GPU Model Distribution

### Device Specification Formats

`BaseHQQModel.quantize_model()` supports three device specification formats for distributing models across multiple GPUs:

```mermaid
graph TB
    subgraph "Device Specification Formats"
        STR["String Format<br/>device='cuda:0'<br/>Single device for entire model"]
        
        LIST["List Format<br/>device=['cuda:0', 'cuda:1', 'cuda:2']<br/>Automatic layer distribution"]
        
        DICT["Dict Format<br/>device={'model.layers.0': 'cuda:0',<br/>'model.layers.1': 'cuda:1'}"]
    end
    
    subgraph "Device Map Creation"
        BUILD_MAP["Build device_map dict<br/>Maps every node to a device"]
        
        NODE_TO_BLOCK["node_to_block mapping<br/>Associates nodes with blocks"]
        
        ALL_NODES["all_nodes list<br/>Ordered children from model"]
        
        ALL_BLOCKS["all_blocks list<br/>model.layers.[0-N]"]
    end
    
    subgraph "Result"
        FINAL_MAP["device_map: dict<br/>node_name -> device"]
    end
    
    STR --> BUILD_MAP
    LIST --> BUILD_MAP
    DICT --> BUILD_MAP
    
    ALL_NODES --> BUILD_MAP
    ALL_BLOCKS --> BUILD_MAP
    
    BUILD_MAP --> NODE_TO_BLOCK
    NODE_TO_BLOCK --> FINAL_MAP
```

**Figure 3: Device Specification Processing Flow**

Sources: [hqq/models/base.py:272-347]()

### Single Device Distribution (String Format)

```python
device = "cuda:0"
```

The simplest format places the entire model on a single device. The system creates a uniform `device_map` where every node maps to the same device.

```mermaid
flowchart TB
    INPUT["device='cuda:0'"]
    
    UNIFORM["device_map = {<br/>node: 'cuda:0' for node in all_nodes<br/>}"]
    
    MODEL["All layers on cuda:0<br/>model.layers.0 → cuda:0<br/>model.layers.1 → cuda:0<br/>...<br/>lm_head → cuda:0"]
    
    INPUT --> UNIFORM
    UNIFORM --> MODEL
```

**Figure 4: Single Device Distribution**

Sources: [hqq/models/base.py:320-322]()

### Multi-Device Distribution (List Format)

```python
device = ["cuda:0", "cuda:1", "cuda:2"]
```

The list format enables automatic distribution across multiple GPUs with intelligent placement:

```mermaid
graph TB
    subgraph "Distribution Algorithm"
        CALC_STEP["step = len(all_blocks) // num_devices<br/>Blocks per device"]
        
        FIRST["First device (cuda:0):<br/>Input layers before .layers"]
        
        MIDDLE["Middle devices:<br/>Distribute all_blocks evenly<br/>step blocks per device"]
        
        LAST["Last device (cuda:N-1):<br/>Output layers after .layers"]
    end
    
    subgraph "Example: 3 GPUs, 12 layers"
        GPU0["cuda:0<br/>embed_tokens<br/>layers.0-3"]
        
        GPU1["cuda:1<br/>layers.4-7"]
        
        GPU2["cuda:2<br/>layers.8-11<br/>norm<br/>lm_head"]
    end
    
    CALC_STEP --> FIRST
    FIRST --> MIDDLE
    MIDDLE --> LAST
    
    FIRST -.->|"maps to"| GPU0
    MIDDLE -.->|"maps to"| GPU1
    MIDDLE -.->|"maps to"| GPU2
    LAST -.->|"maps to"| GPU2
```

**Figure 5: Multi-Device Distribution Strategy**

The algorithm ensures:
1. **Input layers** (embedding, etc.) on first device
2. **Transformer blocks** distributed evenly across middle devices
3. **Output layers** (layer norm, lm_head) on last device
4. **Node-to-block mapping** ensures all nodes within a block share the same device

Sources: [hqq/models/base.py:324-347]()

### Custom Distribution (Dict Format)

```python
device = {
    "model.layers.0": "cuda:0",
    "model.layers.1": "cuda:0",
    "model.layers.2": "cuda:1",
    "model.layers.3": "cuda:1"
}
```

The dict format provides explicit control over block placement. The system extends this to all nodes within each block using the `node_to_block` mapping.

```mermaid
flowchart LR
    DICT["User-specified dict<br/>{block: device}"]
    
    NODE_MAP["node_to_block mapping<br/>node → parent block"]
    
    EXTEND["Extend to all nodes<br/>device_map[node] = device_map[node_to_block[node]]"]
    
    FINAL["Final device_map<br/>Every node has device"]
    
    DICT --> NODE_MAP
    NODE_MAP --> EXTEND
    EXTEND --> FINAL
```

**Figure 6: Custom Device Mapping Extension**

Sources: [hqq/models/base.py:307-347]()

## Device Hooks for Automatic Input Routing

### Forward Hook Mechanism

When a model is distributed across multiple GPUs (`num_devices > 1`), HQQ installs device hooks to automatically route inputs to the correct device. This prevents device mismatch errors during forward passes.

```mermaid
graph TB
    subgraph "Hook Installation"
        DETECT["num_devices > 1<br/>Multi-GPU detected"]
        
        INPUT_HOOK["Install hook on input node<br/>model.embed_tokens<br/>or first child"]
        
        LAYER_HOOKS["Install hooks on all<br/>core_model.layers[i]"]
        
        STORE_ORIG["Store original forward:<br/>layer.forward_orig = layer.forward"]
        
        REPLACE["Replace forward:<br/>layer.forward = forward_device_hooked"]
    end
    
    subgraph "Hook Function"
        FWD_HOOKED["forward_device_hooked(self, *args, **kwargs)"]
        
        MOVE_ARGS["Move all args to self.device<br/>args[i] = args[i].to(self.device)"]
        
        MOVE_KWARGS["Move all kwargs to self.device<br/>kwargs[k] = kwargs[k].to(self.device)"]
        
        CALL_ORIG["Call self.forward_orig(*args, **kwargs)"]
    end
    
    DETECT --> INPUT_HOOK
    DETECT --> LAYER_HOOKS
    
    INPUT_HOOK --> STORE_ORIG
    LAYER_HOOKS --> STORE_ORIG
    
    STORE_ORIG --> REPLACE
    
    REPLACE --> FWD_HOOKED
    
    FWD_HOOKED --> MOVE_ARGS
    FWD_HOOKED --> MOVE_KWARGS
    MOVE_ARGS --> CALL_ORIG
    MOVE_KWARGS --> CALL_ORIG
```

**Figure 7: Device Hook Installation and Execution**

Sources: [hqq/models/base.py:376-394](), [hqq/models/base.py:89-106]()

### Hook Implementation Details

The `forward_device_hooked` function wraps the original forward method:

**Key behavior:**
- **Tensor detection**: Checks if arguments are `torch.Tensor` or `torch.nn.Parameter`
- **Device transfer**: Moves all detected tensors to `self.device`
- **Pass-through**: Calls original `forward_orig` with moved arguments
- **Compatible with torch.compile**: Designed to work with compilation

Example scenario with 2 GPUs:

```mermaid
sequenceDiagram
    participant Input as "Input (cuda:0)"
    participant Embed as "embed_tokens (cuda:0)"
    participant L0 as "layers[0] (cuda:0)"
    participant L1 as "layers[1] (cuda:1)"
    participant L2 as "layers[2] (cuda:1)"
    participant Head as "lm_head (cuda:1)"
    
    Input->>Embed: forward(input_ids)
    Note over Embed: Hook: input already on cuda:0
    Embed->>L0: forward(embeddings)
    Note over L0: Hook: embeddings already on cuda:0
    L0->>L1: forward(hidden_states)
    Note over L1: Hook: moves hidden_states to cuda:1
    L1->>L2: forward(hidden_states)
    Note over L2: Hook: hidden_states already on cuda:1
    L2->>Head: forward(hidden_states)
    Note over Head: On cuda:1, no hook needed
```

**Figure 8: Multi-GPU Inference Flow with Hooks**

Sources: [hqq/models/base.py:89-106](), [hqq/models/base.py:376-394]()

### Device Attribute Assignment

During model patching, each layer receives a `device` attribute set from `device_map`:

```python
# From _patch_linear function
out_module.device = current_device

# From _patch_other function  
layer.device = current_device
```

This `device` attribute is used by the hook function to determine where to move inputs:

```python
args[i] = args[i].to(self.device)
kwargs[i] = kwargs[i].to(self.device)
```

Sources: [hqq/models/base.py:349-372]()

## Metadata Offloading

### CPU Pinned Memory for Metadata

HQQ supports offloading quantization metadata (scale, zero) to CPU pinned memory while keeping quantized weights on GPU. This reduces GPU memory usage at the cost of slightly slower dequantization.

```mermaid
graph TB
    subgraph "Metadata Storage Options"
        GPU_META["GPU Storage<br/>scale, zero on GPU<br/>Fast access<br/>More VRAM usage"]
        
        CPU_META["CPU Pinned Memory<br/>scale, zero on CPU<br/>Slower access<br/>Less VRAM usage"]
    end
    
    subgraph "Configuration"
        QUANT_CONFIG["BaseQuantizeConfig(...<br/>offload_meta=True<br/>)"]
        
        OFFLOAD_FLAG["HQQLinear.offload_meta = True"]
    end
    
    subgraph "Implementation in cuda()"
        CHECK["if self.offload_meta"]
        
        PACK["Pack scale/zero together:<br/>zero_scale = torch.stack((zero, scale))"]
        
        PIN["Move to CPU pinned:<br/>zero_scale.cpu().pin_memory()"]
    end
    
    subgraph "Usage in dequantize_aten()"
        LOAD["zero_scale.to(device, non_blocking=True)"]
        
        UNPACK["meta['zero'], meta['scale'] = zero_scale[0], [1]"]
        
        DEQUANT["Use for dequantization"]
    end
    
    QUANT_CONFIG --> OFFLOAD_FLAG
    OFFLOAD_FLAG --> CHECK
    
    CHECK -->|"True"| PACK
    PACK --> PIN
    PIN --> CPU_META
    
    CPU_META --> LOAD
    LOAD --> UNPACK
    UNPACK --> DEQUANT
    
    CHECK -->|"False"| GPU_META
```

**Figure 9: Metadata Offloading Architecture**

Sources: [hqq/models/base.py:410-414](), [hqq/core/quantize.py:552-567](), [hqq/core/quantize.py:759-763]()

### Offloading Implementation

The offloading mechanism operates during the `cuda()` call:

1. **Packing**: Scale and zero are stacked into a single `zero_scale` tensor
2. **Pinning**: Moved to CPU with `pin_memory()` for faster GPU transfers
3. **Non-blocking transfer**: During dequantization, transferred to GPU with `non_blocking=True`

**Performance characteristics:**
- **Memory savings**: Approximately 2x reduction in metadata memory (scale + zero moved to CPU)
- **Latency increase**: ~5-10% slower dequantization due to CPU→GPU transfer
- **Best for**: Memory-constrained scenarios where VRAM is limited

Sources: [hqq/core/quantize.py:552-567](), [hqq/core/quantize.py:936-944]()

### Deprecated Quantized Metadata

Earlier versions supported quantizing scale/zero parameters themselves (`quant_scale`, `quant_zero`). This is now deprecated:

```python
# Deprecated - will be ignored
quant_config = BaseQuantizeConfig(
    nbits=4,
    group_size=64,
    quant_scale=True,  # Deprecated
    quant_zero=True,   # Deprecated
    offload_meta=True  # Also deprecated
)
```

The system prints warnings and ignores these parameters during initialization.

Sources: [hqq/core/quantize.py:432-439](), [hqq/core/quantize.py:1076-1116]()

## Device Management During Optimization

### Optimizer Device Handling

The weight optimization functions in `hqq/core/optimize.py` support explicit device specification for memory management during optimization:

```mermaid
flowchart TB
    START["optimize_weights_proximal(tensor, scale, zero, ..., device)"]
    
    DETECT["if device is None:<br/>device = tensor.device"]
    
    DTYPE["if device.type == 'cuda':<br/>dtype = float16<br/>else:<br/>dtype = float32"]
    
    MOVE["W_f = tensor.to(device, dtype)<br/>scale = scale.to(device, dtype)<br/>zero = zero.to(device, dtype)"]
    
    OPTIMIZE["Optimization iterations on device"]
    
    RETURN["scale.to(original_device)<br/>zero.to(original_device)<br/>W_q.to(original_device)"]
    
    START --> DETECT
    DETECT --> DTYPE
    DTYPE --> MOVE
    MOVE --> OPTIMIZE
    OPTIMIZE --> RETURN
```

**Figure 10: Optimization Device Flow**

The optimization can be performed on a different device (typically GPU) for speed, then results are moved back to the original device. This is useful when:
- Model weights are on CPU but you want to optimize on GPU
- Using distributed setups where optimization happens on specific devices

Sources: [hqq/core/optimize.py:112-196](), [hqq/core/optimize.py:208-255]()

## Complete Multi-GPU Quantization Flow

### End-to-End Device Mapping

```mermaid
graph TB
    subgraph "1. Input"
        MODEL["Model (unquantized)"]
        DEVICE_SPEC["device specification<br/>(str/list/dict)"]
        QUANT_CFG["quant_config"]
    end
    
    subgraph "2. Setup Phase"
        GET_NODES["get_all_children_from_model()<br/>Extract ordered node names"]
        
        GET_BLOCKS["Extract block names<br/>model.layers.[0-N]"]
        
        NODE_TO_BLOCK["Build node_to_block mapping<br/>Associate nodes with parent blocks"]
        
        BUILD_DMAP["Build device_map<br/>Based on device specification format"]
    end
    
    subgraph "3. Patching Phase"
        PATCH_LINEAR["_patch_linear(layer, quant_config)<br/>current_device = device_map[layer.name]"]
        
        CREATE_HQQ["HQQLinear(layer, quant_config,<br/>device=current_device)"]
        
        SET_DEVICE["out_module.device = current_device"]
    end
    
    subgraph "4. Hook Installation (if multi-GPU)"
        INSTALL_INPUT["Install hook on input node"]
        
        INSTALL_LAYERS["Install hooks on all layers<br/>layer.forward = forward_device_hooked"]
    end
    
    subgraph "5. Result"
        QUANTIZED["Quantized model<br/>Layers distributed across devices<br/>Automatic input routing"]
    end
    
    MODEL --> GET_NODES
    DEVICE_SPEC --> BUILD_DMAP
    
    GET_NODES --> GET_BLOCKS
    GET_BLOCKS --> NODE_TO_BLOCK
    NODE_TO_BLOCK --> BUILD_DMAP
    
    BUILD_DMAP --> PATCH_LINEAR
    PATCH_LINEAR --> CREATE_HQQ
    CREATE_HQQ --> SET_DEVICE
    
    SET_DEVICE --> INSTALL_INPUT
    INSTALL_INPUT --> INSTALL_LAYERS
    INSTALL_LAYERS --> QUANTIZED
```

**Figure 11: Complete Multi-GPU Quantization Pipeline**

Sources: [hqq/models/base.py:267-401]()

## Best Practices

### Device Selection Guidelines

| Scenario | Recommended Configuration | Notes |
|----------|--------------------------|-------|
| Single GPU, fits in VRAM | `device="cuda"` or `device="cuda:0"` | Simplest, fastest |
| Single GPU, near VRAM limit | `device="cuda"` with `offload_meta=True` | Saves ~1-2GB VRAM |
| Multiple GPUs, automatic distribution | `device=["cuda:0", "cuda:1", ...]` | Even distribution across GPUs |
| Multiple GPUs, custom distribution | `device={"model.layers.0": "cuda:0", ...}` | Fine-grained control |
| CPU-only inference | `device="cpu"` | Slower but no GPU required |
| CPU quantization, GPU inference | Quantize with `device="cpu"`, then call `.cuda()` | Saves GPU memory during quantization |

### Memory Optimization Tips

1. **Quantize on CPU first**: For very large models, quantize on CPU then move to GPU layer by layer
   ```python
   # Quantize on CPU
   model = quantize_model(model, quant_config, device="cpu")
   # Move to GPU after quantization
   model.cuda("cuda:0")
   ```

2. **Use metadata offloading for memory-constrained setups**:
   ```python
   quant_config = BaseQuantizeConfig(nbits=4, group_size=64, offload_meta=True)
   ```

3. **Distribute intelligently**: Place memory-intensive layers (embeddings, large attention) on GPUs with more VRAM

4. **Monitor device hooks**: The automatic input routing adds minimal overhead (~1-2% latency) but ensures correctness

Sources: [hqq/models/base.py:267-401](), [hqq/core/quantize.py:391-426]()

### Multi-GPU Inference Patterns

**Pattern 1: Balanced distribution**
```python
# Even distribution across all GPUs
device = ["cuda:0", "cuda:1", "cuda:2", "cuda:3"]
model = quantize_model(model, quant_config, device=device)
```

**Pattern 2: Hybrid distribution**
```python
# Most layers on GPU 0, overflow to GPU 1
device = {
    "model.layers.0": "cuda:0",
    "model.layers.1": "cuda:0",
    "model.layers.2": "cuda:0",
    "model.layers.3": "cuda:1"  # Overflow
}
model = quantize_model(model, quant_config, device=device)
```

**Pattern 3: Embeddings on separate GPU**
```python
# Keep embeddings on GPU 0, distribute layers across 1-3
device = {
    "model.embed_tokens": "cuda:0",
    "model.layers.0": "cuda:1",
    "model.layers.1": "cuda:1",
    # ... continue mapping
}
```

Sources: [hqq/models/base.py:307-347]()

---

# Page: Inference Optimization

# Inference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/utils/patching.py](hqq/utils/patching.py)

</details>



## Purpose and Scope

This page provides an overview of inference optimization techniques available in HQQ for improving the runtime performance of quantized models. After quantizing a model (see [Quantizing Models](#5.1)), HQQ offers a multi-stage optimization pipeline that transforms the quantized model into a production-ready inference engine.

The optimization pipeline consists of three main stages:
1. **Backend Selection**: Converting HQQLinear layers to use hardware-optimized kernels
2. **Compilation**: Applying `torch.compile` for graph-level optimizations
3. **Execution Optimization**: Enabling CUDA graphs and static caching to reduce overhead

For detailed information on specific optimization techniques:
- Backend selection and configuration: see [Backend Selection with prepare_for_inference](#6.1)
- Compilation and CUDA graphs: see [Compilation and CUDA Graphs](#6.2)
- Optimized text generation: see [Text Generation with HFGenerator](#6.3)
- Individual backend implementations: see [Backend Reference](#8)

## Optimization Pipeline Architecture

The inference optimization pipeline transforms a quantized model through multiple stages, each applying specific optimizations. The central function coordinating this process is `prepare_for_inference()`.

**Optimization Pipeline Flow**

```mermaid
flowchart TB
    QM["Quantized Model<br/>HQQLinear layers<br/>W_q + metadata"]
    
    PREP["prepare_for_inference()<br/>hqq/utils/patching.py"]
    
    subgraph Stage1["Stage 1: Layer Patching"]
        ADD_CFG["patch_add_quant_config<br/>Add quant_config attribute"]
        PATCH_HQQ["patch_hqq_inference<br/>Optimize HQQLinear.forward"]
        PATCH_LORA["patch_lora_inference<br/>Optimize LoRA forward"]
    end
    
    subgraph Stage2["Stage 2: Backend Selection"]
        CHECK{"backend<br/>parameter"}
        
        DEFAULT["default<br/>Keep native backend"]
        GEMLITE["gemlite<br/>patch_hqq_to_gemlite"]
        BITBLAS["bitblas<br/>patch_hqq_to_bitblas"]
        TORCHAO["torchao_int4<br/>patch_hqq_to_aoint4"]
    end
    
    subgraph Stage3["Stage 3: Post-Processing"]
        MERGE["patch_merge_zeros_with_lora<br/>Optional: merge zeros"]
        ADD_WEIGHT["patch_add_weight_param<br/>Add dummy weight"]
        INDUCTOR["recommended_inductor_config_setter<br/>Configure torch._inductor"]
    end
    
    OUTPUT["Optimized Model<br/>Ready for inference"]
    
    QM --> PREP
    PREP --> ADD_CFG
    ADD_CFG --> PATCH_HQQ
    PATCH_HQQ --> PATCH_LORA
    
    PATCH_LORA --> CHECK
    
    CHECK -->|"backend='default'"| DEFAULT
    CHECK -->|"backend='gemlite'"| GEMLITE
    CHECK -->|"backend='bitblas'"| BITBLAS
    CHECK -->|"backend='torchao_int4'"| TORCHAO
    
    DEFAULT --> MERGE
    GEMLITE --> MERGE
    BITBLAS --> MERGE
    TORCHAO --> MERGE
    
    MERGE --> ADD_WEIGHT
    ADD_WEIGHT --> INDUCTOR
    
    INDUCTOR --> OUTPUT
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-153]()

## Core Optimization Functions

The optimization system is built around a set of patching functions that modify model layers to improve inference performance. These functions are applied through the `patch_linearlayers()` utility.

**Key Function Mapping**

```mermaid
graph TB
    subgraph Functions["Core Functions in hqq/utils/patching.py"]
        PREP["prepare_for_inference(model, allow_merge, backend, verbose)<br/>Lines 129-178<br/>Main entry point"]
        
        PATCH_LL["patch_linearlayers(model, fct, patch_param, verbose)<br/>Lines 26-35<br/>Traverses model and applies function"]
        
        ADD_QC["patch_add_quant_config(layer, patch_param)<br/>Lines 54-60<br/>Adds quant_config to layers"]
        
        PATCH_HQQ["patch_hqq_inference(layer, patch_param)<br/>Lines 81-97<br/>Optimizes HQQLinear forward pass"]
        
        PATCH_LORA["patch_lora_inference(layer, patch_param)<br/>Lines 101-108<br/>Optimizes LoRA forward pass"]
        
        MERGE_Z["patch_merge_zeros_with_lora(layer, patch_params)<br/>Lines 193-257<br/>Merges quantization zeros with LoRA"]
        
        ADD_W["patch_add_weight_param(layer, patch_param)<br/>Lines 63-77<br/>Adds dummy weight parameter"]
        
        IND_CFG["recommended_inductor_config_setter()<br/>Lines 111-126<br/>Sets inductor config"]
    end
    
    subgraph Targets["Target Layer Types"]
        HQQL["HQQLinear"]
        HQQLL["HQQLinearLoRA"]
    end
    
    PREP --> PATCH_LL
    PATCH_LL --> ADD_QC
    PATCH_LL --> PATCH_HQQ
    PATCH_LL --> PATCH_LORA
    PATCH_LL --> MERGE_Z
    PATCH_LL --> ADD_W
    
    PREP --> IND_CFG
    
    ADD_QC -.->|"applies to"| HQQL
    ADD_QC -.->|"applies to"| HQQLL
    PATCH_HQQ -.->|"applies to"| HQQL
    PATCH_HQQ -.->|"applies to"| HQQLL
    PATCH_LORA -.->|"applies to"| HQQLL
    MERGE_Z -.->|"applies to"| HQQLL
```

**Sources**: [hqq/utils/patching.py:26-35](), [hqq/utils/patching.py:54-60](), [hqq/utils/patching.py:81-97](), [hqq/utils/patching.py:101-108]()

## Backend Patching Mechanism

Backend patching converts `HQQLinear` layers to use optimized implementations. Each backend has specific requirements and constraints that are validated before patching.

**Backend Selection Logic**

| Backend Parameter | Target Function | Constraints | Source Lines |
|------------------|----------------|-------------|--------------|
| `"default"` | None (native backend) | Any configuration | N/A |
| `"gemlite"` | `patch_hqq_to_gemlite()` | nbits=1/2/4/8, axis=1 | [140-148]() |
| `"bitblas"` | `patch_hqq_to_bitblas()` | nbits=4/2/1, axis=1, float16 | [150-158]() |
| `"torchao_int4"` | `patch_hqq_to_aoint4()` | nbits=4, axis=1, bfloat16 | [160-162]() |

The backend selection process in `prepare_for_inference()`:

```mermaid
flowchart LR
    INPUT["Backend<br/>Parameter"]
    
    subgraph Validation["Backend Validation"]
        CHK_GL["Check GemLite<br/>availability"]
        CHK_BB["Check BitBlas<br/>availability"]
        CHK_AO["TorchAO<br/>always available"]
    end
    
    subgraph Patching["Apply Patches"]
        PATCH_GL["patch_linearlayers(model,<br/>patch_hqq_to_gemlite)"]
        PATCH_BB["patch_linearlayers(model,<br/>patch_hqq_to_bitblas)"]
        PATCH_AO["patch_linearlayers(model,<br/>patch_hqq_to_aoint4)"]
        SKIP["Keep native<br/>HQQLinear"]
    end
    
    subgraph Fallback["Fallback Behavior"]
        WARN["Print warning if<br/>constraints not met"]
        NATIVE["Revert to native<br/>backend for layer"]
    end
    
    INPUT -->|"gemlite"| CHK_GL
    INPUT -->|"bitblas"| CHK_BB
    INPUT -->|"torchao_int4"| CHK_AO
    INPUT -->|"default"| SKIP
    
    CHK_GL -->|"available"| PATCH_GL
    CHK_BB -->|"available"| PATCH_BB
    CHK_AO --> PATCH_AO
    
    PATCH_GL -.->|"invalid config"| WARN
    PATCH_BB -.->|"invalid config"| WARN
    PATCH_AO -.->|"invalid config"| WARN
    
    WARN --> NATIVE
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-156]()

## Inductor Configuration

When using the `torchao_int4` backend, HQQ automatically configures PyTorch's inductor compiler for optimal performance with quantized operations. This is done through `recommended_inductor_config_setter()`.

**Inductor Settings Applied**

| Setting | Value | Purpose |
|---------|-------|---------|
| `coordinate_descent_tuning` | `True` | Enable coordinate descent tuning for better kernel selection |
| `coordinate_descent_check_all_directions` | `True` | Check all optimization directions |
| `force_fuse_int_mm_with_mul` | `True` | Fuse integer matrix multiply with scaling multiplication |
| `fx_graph_cache` | `True` | Cache FX graphs for faster recompilation |
| `triton.unique_kernel_names` | `True` | Generate unique kernel names for Triton |
| `float32_matmul_precision` | `"high"` | Use high precision for float32 matmul |

These settings are applied automatically when calling:
```python
prepare_for_inference(model, backend="torchao_int4")
```

**Sources**: [hqq/utils/patching.py:111-126](), [hqq/utils/patching.py:160-162]()

## Layer Forward Pass Optimization

The `patch_hqq_inference()` and `patch_lora_inference()` functions replace the standard forward pass implementations with optimized versions that reduce overhead.

**HQQLinear Forward Optimization**

The optimized forward pass ([hqq/utils/patching.py:82-86]()):
```python
def forward_hqq_inferece(self, x):
    out = torch.matmul(x.to(self.device), self.dequantize().T)
    if self.bias is not None:
        out += self.bias
    return out
```

This replaces the standard forward pass to:
- Directly call `dequantize()` without intermediate steps
- Perform transposed matrix multiplication in one operation
- Minimize function call overhead

**LoRA Forward Optimization**

For `HQQLinearLoRA` layers ([hqq/utils/patching.py:102-104]()):
```python
def forward_lora_inference(self, x):
    out = torch.matmul(torch.matmul(x, self.lora_A), self.lora_B) * self.scaling
    return out
```

This optimized version:
- Combines LoRA computation into a single expression
- Eliminates conditional checks present in training mode
- Pre-multiplies scaling factor

**Sources**: [hqq/utils/patching.py:81-97](), [hqq/utils/patching.py:101-108]()

## Zero-LoRA Merging Optimization

For specific quantization configurations (`axis=1`, `group_size=None`), HQQ can merge the quantization zero-point with LoRA weights to reduce computation during inference. This is enabled through `patch_merge_zeros_with_lora()`.

**Zero Merging Process**

```mermaid
flowchart TB
    CHECK{"Check config:<br/>axis=1?<br/>group_size=None?"}
    
    EXTRACT["Extract quantization<br/>parameters:<br/>scale, zero, shape"]
    
    COMPUTE["Compute shift vector:<br/>u = scale * (-zero + z_shift)"]
    
    DECIDE{"keep_lora=True?"}
    
    CONCAT["Concatenate to LoRA:<br/>A = [A | ones]<br/>B = [B | u]"]
    
    SEPARATE["Store u separately:<br/>self.u = u"]
    
    ZERO["Set meta['zero'] = 0"]
    
    PATCH_FWD["Patch forward pass:<br/>Use symmetric quantization"]
    
    CHECK -->|"Yes"| EXTRACT
    CHECK -->|"No"| SKIP["Skip merging"]
    
    EXTRACT --> COMPUTE
    COMPUTE --> DECIDE
    
    DECIDE -->|"False"| CONCAT
    DECIDE -->|"True"| SEPARATE
    
    CONCAT --> ZERO
    SEPARATE --> ZERO
    
    ZERO --> PATCH_FWD
```

The merged forward pass uses symmetric quantization ([hqq/utils/patching.py:233-242]()):
```python
W_r = Quantizer.unpack[meta["packing"]](W_q, dtype=compute_dtype).t()
scale = meta["scale"].t()
out = torch.matmul(x, (W_r - self.z_shift)) * scale  # Symmetric quant
```

**Sources**: [hqq/utils/patching.py:193-257]()

## Usage Examples

### Basic Inference Optimization

```python
from hqq.utils.patching import prepare_for_inference

# After quantizing your model
prepare_for_inference(model, backend="gemlite")
```

### TorchAO Backend with Inductor

```python
# TorchAO backend automatically configures inductor
prepare_for_inference(model, backend="torchao_int4")

# Now the model is optimized for torch.compile
compiled_model = torch.compile(model)
```

### With Zero-LoRA Merging

```python
# For models with LoRA adapters
# Requires: axis=1, group_size=None
prepare_for_inference(
    model, 
    backend="gemlite",
    allow_merge=True  # Enable zero-LoRA merging
)
```

**Sources**: [Readme.md:139-153]()

## Performance Characteristics

The optimization pipeline achieves significant performance improvements for inference workloads. Performance varies based on:

- **Backend selection**: Optimized backends (gemlite, bitblas, torchao) provide 2-4x speedup over native PyTorch
- **Compilation**: `torch.compile` adds 10-30% improvement on top of backend optimization
- **CUDA graphs**: Reduces kernel launch overhead by 5-15% for small batch sizes
- **Hardware**: Modern GPUs (RTX 3090/4090, Ada Lovelace) benefit most from optimized backends

**Benchmark Reference** (from README): Llama3-8B 4-bit quantized model on RTX 4090 achieves ~158 tokens/second with full optimization pipeline.

For detailed backend-specific performance characteristics, see:
- [Backend Reference](#8)
- [Compilation and CUDA Graphs](#6.2)
- [Text Generation with HFGenerator](#6.3)

**Sources**: [Readme.md:153](), [Readme.md:24-25]()

## Optimization Workflow Summary

**Complete Optimization Process**

```mermaid
flowchart TB
    START["Start: Quantized Model"]
    
    QUANT["Quantization Phase<br/>See page 5.1"]
    
    PREP["Call prepare_for_inference()<br/>Select backend parameter"]
    
    STAGE1["Stage 1: Patching<br/>- Add quant_config<br/>- Optimize forward passes"]
    
    STAGE2["Stage 2: Backend<br/>- Convert to optimized kernels<br/>- Validate constraints"]
    
    STAGE3["Stage 3: Post-process<br/>- Merge zeros (optional)<br/>- Add weight params<br/>- Configure inductor"]
    
    COMPILE["Optional: torch.compile<br/>See page 6.2"]
    
    CUDA["Optional: CUDA graphs<br/>See page 6.2"]
    
    GEN["Production Inference<br/>Use HFGenerator (page 6.3)<br/>or model.generate()"]
    
    START --> QUANT
    QUANT --> PREP
    PREP --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> COMPILE
    COMPILE --> CUDA
    CUDA --> GEN
```

**Sources**: [hqq/utils/patching.py:129-178](), [Readme.md:139-153]()

---

# Page: Backend Selection with prepare_for_inference

# Backend Selection with prepare_for_inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/utils/patching.py](hqq/utils/patching.py)

</details>



## Purpose and Scope

The `prepare_for_inference` function is the primary interface for optimizing quantized HQQ models for inference by selecting and applying hardware-optimized backends. After a model has been quantized (see [Quantizing Models](#5.1)), this function transforms `HQQLinear` layers to use optimized execution paths based on hardware capabilities and quantization configuration.

This page covers backend selection logic, constraint validation, patching mechanisms, and usage patterns. For information about the quantization process itself, see [Core Quantization System](#3). For compilation and CUDA graph optimizations that can be applied after backend selection, see [Compilation and CUDA Graphs](#6.2). For using the `HFGenerator` which internally handles backend selection, see [Text Generation with HFGenerator](#6.3).

## Function Overview

The `prepare_for_inference` function is located at [hqq/utils/patching.py:129-178]() and orchestrates multiple optimization passes over a quantized model:

```python
prepare_for_inference(
    model, 
    allow_merge=False, 
    backend="default", 
    verbose=False
)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `torch.nn.Module` | required | Quantized model containing `HQQLinear` layers |
| `allow_merge` | `bool` | `False` | Enable zero-point merging with LoRA weights (axis=1, group_size=None only) |
| `backend` | `str` | `"default"` | Target backend: `"default"`, `"torchao_int4"`, `"bitblas"`, `"gemlite"`, `"marlin"` |
| `verbose` | `bool` | `False` | Print detailed patching information |

### Optimization Passes

The function applies the following transformations in sequence:

1. **Add quantization config** - Ensures all `HQQLinear` layers have a `quant_config` attribute [hqq/utils/patching.py:135]()
2. **Optimize HQQ forward** - Replaces forward pass with inference-optimized version [hqq/utils/patching.py:136]()
3. **Optimize LoRA forward** - Optimizes `HQQLinearLoRA` forward pass if present [hqq/utils/patching.py:137]()
4. **Backend-specific patching** - Converts layers to optimized backend if constraints are met [hqq/utils/patching.py:140-162]()
5. **Zero-LoRA merging** - Optionally merges quantization zeros into LoRA weights [hqq/utils/patching.py:164-170]()
6. **Add weight parameter** - Adds dummy weight parameter for compatibility [hqq/utils/patching.py:172-176]()

**Sources:** [hqq/utils/patching.py:129-178](), [Readme.md:129-156]()

## Backend Types and Availability

```mermaid
graph TB
    subgraph "Native Backends - Always Available"
        PYTORCH["HQQBackend.PYTORCH<br/>Pure PyTorch implementation<br/>Any configuration"]
        PYTORCH_COMPILE["HQQBackend.PYTORCH_COMPILE<br/>torch.compile enabled<br/>Any configuration"]
        ATEN["HQQBackend.ATEN<br/>Custom CUDA kernels<br/>axis=0 ONLY"]
    end
    
    subgraph "Optimized Backends - Conditional"
        TORCHAO["backend='torchao_int4'<br/>TorchAO int4pack_mm<br/>Constraints enforced"]
        BITBLAS["backend='bitblas'<br/>BitBlas kernels<br/>Constraints enforced"]
        GEMLITE["backend='gemlite'<br/>GemLite Triton kernels<br/>Constraints enforced"]
        MARLIN["backend='marlin'<br/>Marlin format<br/>Pre-quantized only"]
    end
    
    PREPARE["prepare_for_inference()<br/>backend parameter"]
    
    PREPARE -->|"backend='default'"| DEFAULT_PATH["No backend patching<br/>Uses HQQLinear native backend"]
    PREPARE -->|"backend='torchao_int4'"| TORCHAO
    PREPARE -->|"backend='bitblas'"| BITBLAS
    PREPARE -->|"backend='gemlite'"| GEMLITE
    PREPARE -->|"backend='marlin'"| MARLIN
    
    DEFAULT_PATH -.->|"Set separately via"| PYTORCH
    DEFAULT_PATH -.->|"HQQLinear.set_backend()"| PYTORCH_COMPILE
    DEFAULT_PATH -.->|"on layer instances"| ATEN
    
    TORCHAO -->|"Constraints not met"| FALLBACK["Fallback to native backend<br/>Warning printed"]
    BITBLAS -->|"Constraints not met"| FALLBACK
    GEMLITE -->|"Constraints not met"| FALLBACK
```

### Native Backends

Native backends are always available and work with any quantization configuration. They are set on individual `HQQLinear` layers using the class method:

```python
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # Compiled
HQQLinear.set_backend(HQQBackend.ATEN)             # CUDA kernels, axis=0 only
```

Native backend selection is independent of `prepare_for_inference` and occurs at the `HQQLinear` layer level.

### Optimized Backends

Optimized backends are selected via the `backend` parameter of `prepare_for_inference`. These backends patch `HQQLinear` layers to use hardware-optimized kernels, but require specific quantization configurations.

**Sources:** [hqq/utils/patching.py:140-162](), [Readme.md:129-156](), Diagram 3 from high-level architecture

## Backend Constraint Matrix

```mermaid
graph LR
    subgraph "TorchAO Constraints"
        TA_BITS["nbits = 4"]
        TA_AXIS["axis = 1"]
        TA_DTYPE["compute_dtype = bfloat16"]
        TA_GRP["group_size ∈ {None, 32, 64, 128, 256}"]
    end
    
    subgraph "BitBlas Constraints"
        BB_BITS["nbits ∈ {4, 2, 1}"]
        BB_AXIS["axis = 1"]
        BB_DTYPE["compute_dtype = float16"]
        BB_GRP["group_size ∈ {128, None}"]
    end
    
    subgraph "GemLite Constraints"
        GL_BITS["nbits ∈ {1, 2, 4, 8}"]
        GL_AXIS["axis = 1"]
        GL_DTYPE["compute_dtype = float16"]
        GL_GRP["group_size = flexible"]
    end
    
    LAYER["HQQLinear Layer<br/>meta dict"]
    
    LAYER --> TA_BITS
    LAYER --> BB_BITS
    LAYER --> GL_BITS
    
    TA_BITS --> TA_VALID{"All constraints<br/>satisfied?"}
    TA_AXIS --> TA_VALID
    TA_DTYPE --> TA_VALID
    TA_GRP --> TA_VALID
    
    BB_BITS --> BB_VALID{"All constraints<br/>satisfied?"}
    BB_AXIS --> BB_VALID
    BB_DTYPE --> BB_VALID
    BB_GRP --> BB_VALID
    
    GL_BITS --> GL_VALID{"All constraints<br/>satisfied?"}
    GL_AXIS --> GL_VALID
    GL_DTYPE --> GL_VALID
    GL_GRP --> GL_VALID
    
    TA_VALID -->|Yes| TA_PATCH["patch_hqq_to_aoint4()"]
    TA_VALID -->|No| FALLBACK["Keep HQQLinear<br/>Print warning"]
    
    BB_VALID -->|Yes| BB_PATCH["patch_hqq_to_bitblas()"]
    BB_VALID -->|No| FALLBACK
    
    GL_VALID -->|Yes| GL_PATCH["patch_hqq_to_gemlite()"]
    GL_VALID -->|No| FALLBACK
```

### Detailed Constraint Requirements

| Backend | nbits | axis | compute_dtype | group_size | Hardware |
|---------|-------|------|---------------|------------|----------|
| **torchao_int4** | 4 | 1 | `bfloat16` | None, 32, 64, 128, 256 | Ada GPUs (4090) |
| **bitblas** | 4, 2, 1 | 1 | `float16` | 128, None | 3090, 4090 |
| **gemlite** | 1, 2, 4, 8 | 1 | `float16` | flexible | Modern GPUs |
| **marlin** | Varies | Pre-quantized format | - | - | Ampere+ |

**Important:** The `axis` parameter is critical - `axis=0` provides better quantization quality but only works with native backends, while `axis=1` enables optimized backend support.

**Sources:** [Readme.md:27-31, 146-153](), Diagram 3 from high-level architecture

## Backend Patching Process

```mermaid
flowchart TB
    START["prepare_for_inference(model, backend)"]
    
    START --> PATCH1["patch_add_quant_config()<br/>Ensure all layers have quant_config"]
    
    PATCH1 --> PATCH2["patch_hqq_inference()<br/>Optimize HQQLinear.forward"]
    
    PATCH2 --> PATCH3["patch_lora_inference()<br/>Optimize HQQLinearLoRA.forward"]
    
    PATCH3 --> CLEANUP1["cleanup()<br/>Free GPU memory"]
    
    CLEANUP1 --> BACKEND_CHECK{"Backend<br/>parameter"}
    
    BACKEND_CHECK -->|"'gemlite'"| CHECK_GL{"gemlite<br/>installed?"}
    BACKEND_CHECK -->|"'bitblas'"| CHECK_BB{"bitblas<br/>installed?"}
    BACKEND_CHECK -->|"'torchao_int4'"| PATCH_AO["patch_linearlayers()<br/>patch_hqq_to_aoint4"]
    BACKEND_CHECK -->|"'default'"| SKIP_BACKEND["Skip backend patching"]
    
    CHECK_GL -->|Yes| PATCH_GL["patch_linearlayers()<br/>patch_hqq_to_gemlite"]
    CHECK_GL -->|No| ERROR_GL["Raise RuntimeError"]
    
    CHECK_BB -->|Yes| PATCH_BB["patch_linearlayers()<br/>patch_hqq_to_bitblas"]
    CHECK_BB -->|No| ERROR_BB["Raise RuntimeError"]
    
    PATCH_AO --> INDUCTOR["recommended_inductor_config_setter()<br/>Set torch._inductor.config"]
    
    PATCH_GL --> MERGE_CHECK
    PATCH_BB --> MERGE_CHECK
    INDUCTOR --> MERGE_CHECK
    SKIP_BACKEND --> MERGE_CHECK
    
    MERGE_CHECK{"allow_merge<br/>parameter"}
    
    MERGE_CHECK -->|True| PATCH_MERGE["patch_merge_zeros_with_lora()<br/>Merge quantization zeros into LoRA"]
    MERGE_CHECK -->|False| ADD_WEIGHT
    
    PATCH_MERGE --> ADD_WEIGHT["patch_add_weight_param()<br/>Add dummy weight parameter"]
    
    ADD_WEIGHT --> CLEANUP2["cleanup()<br/>Final memory cleanup"]
    
    CLEANUP2 --> END["Return optimized model"]
```

### Layer-Level Patching Function

The `patch_linearlayers` function [hqq/utils/patching.py:26-35]() recursively traverses the model and applies a patching function to each `HQQLinear` or `HQQLinearLoRA` layer:

```python
def patch_linearlayers(model, fct, patch_param=None, verbose=False):
    def _patch_linear(model):
        for name, layer in model.named_children():
            if isinstance(layer, (HQQLinear, HQQLinearLoRA)):
                setattr(model, name, fct(layer, patch_param))
            else:
                _patch_linear(layer)
    _patch_linear(model)
```

This allows each backend-specific patching function to operate on individual layers while maintaining model structure.

**Sources:** [hqq/utils/patching.py:26-178]()

## Backend-Specific Implementations

### TorchAO Int4 Backend

Converts `HQQLinear` layers to use `torch.ops.aten._weight_int4pack_mm` operation. The patching function is imported from:

```python
from ..backends.torchao import patch_hqq_to_aoint4
```

Applied at [hqq/utils/patching.py:160-162]() when `backend="torchao_int4"`. After patching, the function sets recommended inductor configurations for optimal performance:

- `coordinate_descent_tuning = True`
- `coordinate_descent_check_all_directions = True`
- `force_fuse_int_mm_with_mul = True`
- `fx_graph_cache = True`
- `triton.unique_kernel_names = True`
- `torch.set_float32_matmul_precision("high")`

These settings are applied via `recommended_inductor_config_setter()` [hqq/utils/patching.py:111-126]().

**Performance:** ~158 tokens/sec for Llama-8B 4-bit on RTX 4090.

### BitBlas Backend

Converts layers to use BitBlas optimized kernels for 4-bit, 2-bit, and 1-bit quantization:

```python
from ..backends.bitblas import patch_hqq_to_bitblas
```

Applied at [hqq/utils/patching.py:150-158]() when `backend="bitblas"`. If BitBlas is not installed, raises a `RuntimeError` with installation instructions.

### GemLite Backend

Converts layers to use GemLite Triton kernels supporting 1-8 bit quantization:

```python
from ..backends.gemlite import patch_hqq_to_gemlite
```

Applied at [hqq/utils/patching.py:140-148]() when `backend="gemlite"`. Most flexible backend in terms of bit-width support.

### Marlin Backend

Supports pre-quantized Marlin format. The import is wrapped in a try-except block:

```python
try:
    from ..backends.marlin import patch_hqq_to_marlin
except Exception:
    patch_hqq_to_marlin = None
```

Defined at [hqq/utils/patching.py:12-15](). Note that Marlin backend is not explicitly handled in the main `prepare_for_inference` flow but is available for manual patching.

**Sources:** [hqq/utils/patching.py:10-24, 140-162](), [Readme.md:146-153]()

## Usage Patterns

### Basic Backend Selection

```python
from hqq.utils.patching import prepare_for_inference

# After quantizing model with axis=1
prepare_for_inference(model, backend="gemlite", verbose=True)
```

### Complete Quantization and Optimization Workflow

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference

# Load model
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=torch.float16
)

# Quantize with axis=1 for backend compatibility
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=torch.float16, 
    device='cuda'
)

# Optimize for inference
prepare_for_inference(model, backend="gemlite")
```

### Backend Selection with Conditional Logic

```python
import torch
from hqq.utils.patching import prepare_for_inference

# Choose backend based on compute dtype
backend = "torchao_int4" if compute_dtype == torch.bfloat16 else "gemlite"
compute_dtype = torch.bfloat16 if backend == "torchao_int4" else torch.float16

# Apply optimization
prepare_for_inference(model, backend=backend, verbose=True)
```

**Sources:** [examples/hqq_lib_demo.py:1-62](), [Readme.md:102-125, 139-156]()

## Recommended Configurations

### High Performance (4-bit)

```python
# Configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
compute_dtype = torch.bfloat16

# Optimization
prepare_for_inference(model, backend="torchao_int4")
```

**Best for:** Ada GPUs (RTX 4090), maximum throughput
**Expected speed:** ~158 tok/s for Llama-8B on 4090

### Maximum Flexibility (1-8 bit)

```python
# Configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
compute_dtype = torch.float16

# Optimization
prepare_for_inference(model, backend="gemlite")
```

**Best for:** Experimenting with different bit widths, modern GPUs
**Supports:** 1, 2, 4, 8 bit quantization

### Best Quality (axis=0)

```python
# Configuration
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)

# No backend parameter - uses native backends only
HQQLinear.set_backend(HQQBackend.ATEN)  # Set before prepare_for_inference
prepare_for_inference(model)
```

**Best for:** Maximum quantization quality, when speed is less critical
**Note:** Cannot use optimized backends with axis=0

### Production Deployment

```python
from hqq.utils.patching import prepare_for_inference

# Optimize for inference
prepare_for_inference(model, backend="gemlite", verbose=True)

# Additional optimizations (see page 6.2 for details)
# - torch.compile
# - CUDA graphs
# - Static caching
```

**Sources:** [Readme.md:27-31, 146-153](), [examples/hqq_lib_demo.py:6-31]()

## Advanced Features

### Zero-LoRA Merging

The `allow_merge` parameter enables merging quantization zero-points into LoRA weights for symmetric quantization. This optimization only works with `axis=1` and `group_size=None`:

```python
prepare_for_inference(
    model, 
    backend="gemlite",
    allow_merge=True
)
```

The merging logic is implemented in `patch_merge_zeros_with_lora` [hqq/utils/patching.py:193-257](). When constraints are not met, the function prints a warning and skips merging for that layer [hqq/utils/patching.py:197-199]().

**Note:** `allow_merge` is automatically set to `False` when using `backend="torchao_int4"` [hqq/utils/patching.py:132-133]().

### Inductor Configuration

For TorchAO backend, inductor configurations are automatically set to optimize for quantized operations. The configuration setter [hqq/utils/patching.py:111-126]() enables:

- Coordinate descent tuning for better kernel selection
- Force fusion of int matmul with multiplication
- Graph caching for faster recompilation
- Unique kernel names for Triton

These settings are adapted from PyTorch's torchao recommendations and significantly improve compilation and inference performance.

**Sources:** [hqq/utils/patching.py:111-126, 132-133, 164-170, 193-257]()

## Integration with Other Systems

### HFGenerator Integration

The `HFGenerator` class [Text Generation with HFGenerator](#6.3) automatically calls `prepare_for_inference` during initialization when a backend is specified. Users can either call `prepare_for_inference` manually before creating the generator or let the generator handle it.

### VLLM Integration

For vLLM deployments, backend selection is handled differently using on-the-fly quantization configurations. See [vLLM Integration](#4.2) for details. The `prepare_for_inference` function is not used in vLLM workflows.

### Saving After Optimization

Models should be saved **before** calling `prepare_for_inference`, as backend patching modifies layer structure in ways that may not be serialization-compatible:

```python
# Correct order
AutoHQQHFModel.quantize_model(model, ...)
AutoHQQHFModel.save_quantized(model, save_dir)  # Save first
prepare_for_inference(model, backend="gemlite")  # Then optimize

# Loading
model = AutoHQQHFModel.from_quantized(save_dir)
prepare_for_inference(model, backend="gemlite")  # Optimize after loading
```

**Sources:** [Readme.md:117-125](), [examples/hqq_lib_demo.py:25-31]()

## Troubleshooting

### Backend Not Available

If a backend import fails, the corresponding `patch_hqq_to_*` function is set to `None` [hqq/utils/patching.py:12-24](). When attempting to use an unavailable backend, `prepare_for_inference` raises a `RuntimeError` with installation instructions:

```
BitBlas backend is not available. Check if bitblas is correctly installed 
if you want to use the BitBlas backend (https://github.com/mobiusml/bitblas/).
```

**Solution:** Install the required backend library:
- GemLite: `pip install git+https://github.com/mobiusml/gemlite.git`
- BitBlas: `pip install git+https://github.com/mobiusml/bitblas.git`
- TorchAO: Included with PyTorch 2.0+

### Constraint Violations

When a layer's quantization configuration doesn't meet backend constraints, the patching function skips that layer and falls back to the native backend. With `verbose=True`, warnings are printed for each skipped layer.

**Common causes:**
- Wrong `axis` value (must be 1 for optimized backends)
- Incompatible `compute_dtype` (bfloat16 for TorchAO, float16 for others)
- Unsupported `group_size` values
- Wrong `nbits` for the backend

### Memory Issues

The `prepare_for_inference` function calls `cleanup()` [hqq/utils/patching.py:138, 177]() to free GPU memory after patching operations. If memory issues persist, consider:
- Reducing batch size
- Using gradient checkpointing during quantization
- Ensuring model is quantized on CPU before moving to GPU

**Sources:** [hqq/utils/patching.py:12-24, 140-162](), [Readme.md:146-153]()

---

# Page: Compilation and CUDA Graphs

# Compilation and CUDA Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/utils/generation_hf.py](hqq/utils/generation_hf.py)

</details>



## Purpose and Scope

This page documents HQQ's inference optimization techniques using PyTorch's `torch.compile` and CUDA graphs. These optimizations reduce computational overhead and improve token generation throughput for quantized models. The `HFGenerator` class provides a unified interface for applying these optimizations.

For backend selection and kernel optimizations, see [Backend Selection with prepare_for_inference](#6.1). For high-level text generation usage, see [Text Generation with HFGenerator](#6.3).

## Overview

HQQ implements a multi-stage optimization pipeline for inference:

1. **Compilation**: Using `torch.compile` to fuse operations and optimize execution
2. **Static Caching**: Pre-allocating KV cache memory to eliminate dynamic allocations
3. **CUDA Graphs**: Capturing and replaying computation graphs to minimize kernel launch overhead

These optimizations can achieve ~158 tokens/second for Llama3-8B 4-bit models on RTX 4090 GPUs.

**Sources:** [Readme.md:24-28](), [hqq/utils/generation_hf.py:1-12]()

## Static Caching

### StaticCache Implementation

HQQ uses `transformers.StaticCache` to pre-allocate key-value cache memory. This eliminates dynamic memory allocation during token generation, which is critical for both compilation and CUDA graph capture.

```mermaid
graph LR
    subgraph "Traditional KV Cache"
        DYN["Dynamic Allocation<br/>Each token allocates<br/>new memory"]
    end
    
    subgraph "Static Cache"
        PREALLOC["Pre-allocated Tensor<br/>max_cache_len size<br/>Fixed memory"]
        INDEX["Index-based Access<br/>cache_position tracks<br/>current position"]
    end
    
    DYN -->|"Optimization"| PREALLOC
    PREALLOC --> INDEX
    
    subgraph "Benefits"
        COMP["torch.compile<br/>compatible"]
        CUDA["CUDA graph<br/>compatible"]
        PERF["Reduced overhead<br/>No allocations"]
    end
    
    INDEX --> COMP
    INDEX --> CUDA
    INDEX --> PERF
```

The cache is initialized in `HFGenerator.setup_cache()`:

```python
StaticCache(
    config=model.config,
    max_batch_size=1,
    max_cache_len=cache_size,
    device=model.device,
    dtype=model.dtype
)
```

**Key Configuration:**
- `max_cache_len`: Defines maximum sequence length, rounded to next power of 2
- `cache_position`: Tracks current position in the cache tensor
- Must be reset between generation calls using `reset_cache()`

**Sources:** [hqq/utils/generation_hf.py:190-206](), [hqq/utils/generation_hf.py:313-327]()

## Compilation Strategies

HQQ provides three compilation approaches with different trade-offs:

### Strategy Comparison

| Strategy | Compilation Scope | Benefits | Limitations | Use Case |
|----------|------------------|----------|-------------|----------|
| **None** | No compilation | Maximum compatibility | Slowest execution | Debugging, unsupported models |
| **Partial** | `decode_one_token` only | Balanced speed/compatibility | Prefill not optimized | Production default |
| **Full** | Entire `model.forward` | Maximum optimization | Potential graph breaks | Best performance when compatible |
| **Runtime Patching** | Separate prefill/decode | Dynamic dispatch | Most complex setup | Advanced use cases |

```mermaid
graph TB
    subgraph "Compilation Pipeline"
        MODEL["Model<br/>HQQ Quantized"]
        
        CHOICE{"Compilation<br/>Strategy"}
        
        NONE["No Compilation<br/>Standard PyTorch"]
        PARTIAL["Partial Compilation<br/>compile(decode_one_token)"]
        FULL["Full Compilation<br/>compile(model.forward)"]
        RUNTIME["Runtime Patching<br/>Dynamic dispatch"]
    end
    
    subgraph "decode_one_token Function"
        DECODE_INPUT["Input: cur_token<br/>cache_position<br/>past_key_values"]
        MODEL_FWD["model.forward"]
        LOGITS["Extract logits"]
        ARGMAX["torch.argmax<br/>or sample()"]
        DECODE_OUTPUT["Output: new_token"]
        
        DECODE_INPUT --> MODEL_FWD
        MODEL_FWD --> LOGITS
        LOGITS --> ARGMAX
        ARGMAX --> DECODE_OUTPUT
    end
    
    subgraph "Optimized Execution"
        COMPILED_GRAPH["Compiled Graph<br/>Fused operations<br/>Kernel optimizations"]
        CUDA_GRAPH_OPT["CUDA Graph Ready<br/>Static shapes<br/>No allocations"]
    end
    
    MODEL --> CHOICE
    
    CHOICE -->|"compile=None"| NONE
    CHOICE -->|"compile='partial'"| PARTIAL
    CHOICE -->|"compile='full'"| FULL
    CHOICE -->|"runtime patch"| RUNTIME
    
    PARTIAL --> DECODE_INPUT
    FULL --> MODEL_FWD
    RUNTIME --> MODEL_FWD
    
    DECODE_OUTPUT --> COMPILED_GRAPH
    COMPILED_GRAPH --> CUDA_GRAPH_OPT
```

**Sources:** [hqq/utils/generation_hf.py:209-226](), [hqq/utils/generation_hf.py:270-310]()

### Partial Compilation

Compiles only the `decode_one_token` function, which is called repeatedly during token generation:

```python
self.decode_one_token = torch.compile(
    decode_one_token, 
    mode="reduce-overhead", 
    fullgraph=True
)
```

This is the recommended default as it:
- Optimizes the hot path (decode loop)
- Maintains compatibility with most models
- Enables CUDA graph capture

**Sources:** [hqq/utils/generation_hf.py:169-177](), [hqq/utils/generation_hf.py:209-211]()

### Full Compilation

Compiles the entire forward pass:

```python
self.model.forward = torch.compile(
    self.model.forward,
    mode="reduce-overhead",
    fullgraph=True
)
```

Requires warmup to trigger compilation. Uses `SDPBackend.MATH` during warmup to ensure compatibility.

**Sources:** [hqq/utils/generation_hf.py:213-225]()

### Runtime Patching

The `patch_model_for_compiled_runtime()` function implements dynamic dispatch between prefill and decode phases:

```mermaid
graph TB
    subgraph "Patched Model"
        FORWARD["custom_forward"]
        
        CHECK{"input_ids.shape[-1]<br/>== 1?"}
        
        PREFILL["forward_prefill<br/>Optional: compiled<br/>Dynamic shapes"]
        DECODE["forward_decode<br/>torch.compile<br/>reduce-overhead<br/>fullgraph=True"]
    end
    
    subgraph "Generation Phases"
        PREFILL_PHASE["Prefill Phase<br/>Process entire prompt<br/>Variable length input"]
        DECODE_PHASE["Decode Phase<br/>Generate tokens<br/>Fixed shape (batch, 1)"]
    end
    
    INPUT["Input Tokens"] --> FORWARD
    FORWARD --> CHECK
    
    CHECK -->|"Yes<br/>(single token)"| DECODE
    CHECK -->|"No<br/>(multi token)"| PREFILL
    
    PREFILL --> PREFILL_PHASE
    DECODE --> DECODE_PHASE
    
    DECODE_PHASE --> OUTPUT["Generated Tokens"]
```

The function separates prefill (variable-length) from decode (fixed-shape) to maximize compilation effectiveness:

```python
def custom_forward(*args, **kwargs):
    if (len(args) > 0 and args[0].shape[-1] == 1) or \
       ("input_ids" in kwargs and kwargs["input_ids"].shape[-1] == 1):
        return forward_decode(*args, **kwargs)  # Compiled
    else:
        return forward_prefill(*args, **kwargs)  # Optionally compiled
```

**Key Parameters:**
- `compile_prefill=False`: Whether to compile prefill phase (often incompatible)
- `warmup=True`: Runs warmup prompts to trigger compilation
- `max_new_tokens`: Maximum tokens for static cache sizing
- `patch_accelerate=True`: Fixes accelerate compatibility with torch.compile

**Sources:** [hqq/utils/generation_hf.py:50-113](), [hqq/utils/generation_hf.py:81-91]()

## HFGenerator Class

`HFGenerator` encapsulates compilation, static caching, and CUDA graph support in a single interface.

### Architecture

```mermaid
graph TB
    subgraph "HFGenerator Components"
        INIT["__init__<br/>- model, tokenizer<br/>- max_new_tokens<br/>- cache_size<br/>- compile option"]
        
        CACHE["Static Cache<br/>- StaticCache instance<br/>- pre-allocated tensors<br/>- cache_position tracking"]
        
        COMPILE_CONFIG["Compilation Config<br/>- compile_options dict<br/>- mode: reduce-overhead<br/>- fullgraph: True"]
        
        DECODE_FUNC["decode_one_token<br/>- _no_sample variant<br/>- _sampled variant<br/>- Optionally compiled"]
    end
    
    subgraph "Generation Pipeline"
        SETUP["setup()<br/>- reset_cache()<br/>- initialize tensors<br/>- set positions"]
        
        PREFILL["prefill()<br/>- process prompt<br/>- get first token<br/>- update cache"]
        
        ITERATE["next_token_iterator<br/>- loop max_new_tokens<br/>- call gen_next_token<br/>- check eos_token"]
        
        GEN_NEXT["gen_next_token<br/>- Raw: decode_one_token<br/>- CUDA graph: replay"]
    end
    
    subgraph "CUDA Graph Support"
        ENABLE["enable_cuda_graph()<br/>- warmup(1)<br/>- set capture flag<br/>- warmup(1) to capture"]
        
        CAPTURE["Capture Process<br/>- static_input/output<br/>- torch.cuda.CUDAGraph<br/>- capture_begin/end"]
        
        REPLAY["Replay Process<br/>- cuda_graph.replay()<br/>- No kernel launches<br/>- Fixed overhead"]
    end
    
    INIT --> CACHE
    INIT --> COMPILE_CONFIG
    INIT --> DECODE_FUNC
    
    CACHE --> SETUP
    DECODE_FUNC --> PREFILL
    SETUP --> PREFILL
    PREFILL --> ITERATE
    ITERATE --> GEN_NEXT
    
    GEN_NEXT -.->|"if enabled"| REPLAY
    ENABLE --> CAPTURE
    CAPTURE --> REPLAY
```

**Sources:** [hqq/utils/generation_hf.py:117-188]()

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | nn.Module | Required | Quantized HQQ model |
| `tokenizer` | Tokenizer | Required | HuggingFace tokenizer |
| `max_new_tokens` | int | 1000 | Maximum tokens to generate |
| `cache_size` | int | None | Cache size (auto: next power of 2) |
| `do_sample` | bool | False | Enable sampling vs greedy |
| `temperature` | float | 0.6 | Sampling temperature |
| `top_k` | int | 5 | Top-k sampling parameter |
| `compile` | str | None | "partial", "full", or None |
| `compile_options` | dict | See below | Options for torch.compile |
| `patch_accelerate` | bool | True | Fix accelerate device hooks |

**Default compile_options:**
```python
{
    "mode": "reduce-overhead",
    "fullgraph": True
}
```

**Sources:** [hqq/utils/generation_hf.py:118-151]()

### Compilation Configuration

The class sets PyTorch compilation flags for optimal performance:

```python
torch._dynamo.config.cache_size_limit = 64
torch._dynamo.config.capture_scalar_outputs = True
torch._inductor.config.fx_graph_cache = True
torch._dynamo.config.inline_inbuilt_nn_modules = False  # PyTorch 2.5.0 fix
```

These flags:
- `cache_size_limit`: Limits compilation cache size
- `capture_scalar_outputs`: Allows scalar tensor outputs in graphs
- `fx_graph_cache`: Enables graph caching for faster recompilation
- `inline_inbuilt_nn_modules`: Prevents inlining issues in PyTorch 2.5.0+

**Sources:** [hqq/utils/generation_hf.py:133-139](), [hqq/utils/generation_hf.py:61]()

### Warmup Process

The `warmup()` method triggers compilation by generating with predefined prompts:

```python
WARMUP_PROMPTS = [
    "Write an essay about large language models.",
    "Tell me a funny joke!",
    "How to make a yummy chocolate cake?",
    "Who is Elon Musk?",
    "Write a Python code snippet that adds two numbers together.",
]
```

Warmup is essential because:
- PyTorch's compiler needs 5-10 runs to fully optimize
- First few runs trace and compile the graph
- Subsequent runs use cached compiled graphs

**Sources:** [hqq/utils/generation_hf.py:13-19](), [hqq/utils/generation_hf.py:228-231]()

## CUDA Graphs

CUDA graphs capture the entire sequence of CUDA operations and replay them with minimal overhead. This eliminates kernel launch overhead, which becomes significant for small workloads like single-token generation.

### Benefits

| Aspect | Without CUDA Graphs | With CUDA Graphs |
|--------|---------------------|------------------|
| Kernel Launch | CPU launches each kernel | Single replay call |
| Synchronization | Multiple CPU-GPU syncs | Minimal synchronization |
| Overhead | ~10-20μs per token | ~1-2μs per token |
| Compatibility | Works with any code | Requires static shapes |

### CUDA Graph Capture Process

```mermaid
graph TB
    subgraph "Capture Prerequisites"
        STATIC_CACHE["Static Cache<br/>Fixed memory layout"]
        COMPILED["Compiled Model<br/>torch.compile applied"]
        STATIC_SHAPES["Static Input Shapes<br/>batch=1, seq_len=1"]
    end
    
    subgraph "Capture Sequence"
        WARMUP_ENABLE["1. enable_cuda_graph()<br/>First warmup(1)"]
        
        SET_FLAG["2. Set Flag<br/>do_capture_graph = True"]
        
        WARMUP_CAPTURE["3. Second warmup(1)<br/>Triggers capture"]
        
        CREATE_STREAM["4. Create CUDA Stream<br/>torch.cuda.Stream()"]
        
        WARMUP_GRAPH["5. Graph Warmup<br/>3 iterations<br/>torch.cuda.synchronize()"]
        
        CAPTURE_BEGIN["6. Begin Capture<br/>cuda_graph.capture_begin()"]
        
        RUN_DECODE["7. Execute decode_one_token<br/>with static_input"]
        
        COPY_OUTPUT["8. Copy Output<br/>static_output.copy_(out)"]
        
        CAPTURE_END["9. End Capture<br/>cuda_graph.capture_end()"]
        
        TURN_OFF["10. Turn Off Flag<br/>do_capture_graph = False"]
    end
    
    subgraph "Replay Phase"
        COPY_INPUT["1. Copy Input<br/>static_input.copy_(next_token)"]
        
        REPLAY["2. Replay Graph<br/>cuda_graph.replay()"]
        
        READ_OUTPUT["3. Read Output<br/>next_token = static_output"]
    end
    
    STATIC_CACHE --> WARMUP_ENABLE
    COMPILED --> WARMUP_ENABLE
    STATIC_SHAPES --> WARMUP_ENABLE
    
    WARMUP_ENABLE --> SET_FLAG
    SET_FLAG --> WARMUP_CAPTURE
    WARMUP_CAPTURE --> CREATE_STREAM
    CREATE_STREAM --> WARMUP_GRAPH
    WARMUP_GRAPH --> CAPTURE_BEGIN
    CAPTURE_BEGIN --> RUN_DECODE
    RUN_DECODE --> COPY_OUTPUT
    COPY_OUTPUT --> CAPTURE_END
    CAPTURE_END --> TURN_OFF
    
    TURN_OFF --> COPY_INPUT
    COPY_INPUT --> REPLAY
    REPLAY --> READ_OUTPUT
```

**Sources:** [hqq/utils/generation_hf.py:362-421]()

### Implementation Details

#### Static Input/Output Tensors

CUDA graphs require pre-allocated static tensors:

```python
self.static_input  = torch.zeros((1, 1), device=device, dtype=torch.int32)
self.static_output = torch.zeros((1, 1), device=device, dtype=torch.int32)
```

These tensors are reused for every token generation, with data copied in/out.

**Sources:** [hqq/utils/generation_hf.py:183-186]()

#### Capture Method (gen_next_token_withgraph_v1)

The capture happens once during the second warmup iteration:

```python
# Warm-up: 3 iterations to stabilize
with torch.cuda.stream(stream):
    for _ in range(3):
        with sdpa_kernel([SDPBackend.MATH]):
            _ = self.decode_one_token(
                self.static_input,
                None,
                cache_position=self.cache_position,
                past_key_values=self.past_key_values,
                temperature=self.temperature,
                top_k=self.top_k,
            )
    torch.cuda.synchronize()

# Capture
self.cuda_graph = torch.cuda.CUDAGraph()
with torch.cuda.stream(stream):
    self.cuda_graph.capture_begin()
    # ... execute decode_one_token ...
    self.cuda_graph.capture_end()
```

**Key Details:**
- Uses dedicated CUDA stream for isolation
- 3 warmup iterations stabilize memory allocations
- `SDPBackend.MATH` ensures deterministic attention computation
- All operations must have static shapes and memory addresses

**Sources:** [hqq/utils/generation_hf.py:375-421]()

#### Replay Method

After capture, token generation simply replays the graph:

```python
def gen_next_token_withgraph_v1(self, next_token):
    self.static_input.copy_(next_token)
    self.cache_position += 1
    
    if self.do_capture_graph:
        # ... capture logic ...
        self.do_capture_graph = False
    else:
        self.cuda_graph.replay()
    
    next_token = self.static_output
    self.generated_ids[:, self.cache_position] = next_token.int()
    return next_token
```

The replay path is extremely fast because:
- No CPU-GPU synchronization
- No kernel launch overhead
- All work submitted in single call

**Sources:** [hqq/utils/generation_hf.py:375-421]()

### Alternative Implementation (v2)

`gen_next_token_withgraph_v2` differs in when `cache_position` is updated:

| Version | cache_position Update | Input Copy | Use Case |
|---------|----------------------|------------|----------|
| v1 | Before replay | Before replay | Default, more predictable |
| v2 | After replay | Inside capture & before replay | Alternative timing |

Both implementations achieve similar performance. Version 1 is used by default.

**Sources:** [hqq/utils/generation_hf.py:423-469]()

## Performance Considerations

### Compilation Trade-offs

```mermaid
graph LR
    subgraph "Compilation Overhead"
        FIRST_RUN["First Run<br/>~30-60 seconds<br/>Graph tracing"]
        COMPILE_TIME["Compilation<br/>~10-20 seconds<br/>Optimization"]
        CACHE["Cached Graph<br/>Instant reuse<br/>Same shapes"]
    end
    
    subgraph "Runtime Performance"
        INTERPRETED["Interpreted<br/>~100-120 tok/s<br/>Full overhead"]
        COMPILED["Compiled<br/>~140-160 tok/s<br/>Fused kernels"]
        WITH_GRAPH["+ CUDA Graph<br/>~150-170 tok/s<br/>Minimal overhead"]
    end
    
    FIRST_RUN --> COMPILE_TIME
    COMPILE_TIME --> CACHE
    
    INTERPRETED -->|"torch.compile"| COMPILED
    COMPILED -->|"CUDA graph"| WITH_GRAPH
```

### Best Practices

1. **Always warmup compiled models**: Use `HFGenerator.warmup()` or `patch_model_for_compiled_runtime(warmup=True)`

2. **Use static cache**: Essential for both compilation and CUDA graphs
   ```python
   model.generation_config.cache_implementation = "static"
   ```

3. **Choose appropriate compilation strategy**:
   - Production: `compile="partial"` (best compatibility)
   - Maximum speed: `compile="full"` (if no graph breaks)
   - Debugging: `compile=None`

4. **Enable CUDA graphs for repeated generation**:
   ```python
   generator = HFGenerator(model, tokenizer, compile="partial")
   generator.warmup()
   generator.enable_cuda_graph()
   ```

5. **Batch size = 1 for CUDA graphs**: CUDA graphs are most effective for single-sequence generation

6. **Use appropriate backends**: Combine with optimized backends from [prepare_for_inference](#6.1) for maximum performance

**Sources:** [Readme.md:153](), [hqq/utils/generation_hf.py:362-373]()

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Graph breaks | Dynamic shapes, control flow | Use `compile="partial"` or fix dynamic ops |
| Slow first run | Compilation overhead | Expected, subsequent runs are fast |
| OOM during warmup | Large cache_size | Reduce max_new_tokens or cache_size |
| CUDA graph failure | Dynamic operations in decode | Ensure decode_one_token is fully static |
| Accelerate errors | Device hook incompatibility | Use patch_accelerate=True |

**Sources:** [hqq/utils/generation_hf.py:22-47](), [hqq/utils/generation_hf.py:54-55]()

## Usage Examples

### Basic Compilation

```python
from hqq.utils.generation_hf import HFGenerator

# Partial compilation (recommended)
generator = HFGenerator(
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=1000,
    compile="partial"
)

# Warmup to trigger compilation
generator.warmup()

# Generate
output = generator.generate("Tell me about quantum computing")
```

### Full Compilation

```python
generator = HFGenerator(
    model=model,
    tokenizer=tokenizer,
    compile="full",
    compile_options={
        "mode": "max-autotune",  # More aggressive optimization
        "fullgraph": True
    }
)
generator.warmup()
```

### CUDA Graph Acceleration

```python
# Create generator with compilation
generator = HFGenerator(
    model=model,
    tokenizer=tokenizer,
    compile="partial"
)

# Warmup + enable CUDA graphs
generator.warmup()
generator.enable_cuda_graph()

# Generate with CUDA graphs
output = generator.generate("Explain machine learning", print_tokens=True)
```

### Runtime Patching

```python
from hqq.utils.generation_hf import patch_model_for_compiled_runtime

# Patch model for compiled runtime
patch_model_for_compiled_runtime(
    model=model,
    tokenizer=tokenizer,
    warmup=True,
    max_new_tokens=1000,
    compile_prefill=False  # Don't compile prefill (better compatibility)
)

# Use standard generate
output = model.generate(
    **tokenizer("Hello", return_tensors="pt").to(model.device),
    max_new_tokens=100,
    cache_implementation="static"
)
```

### Sampling with Compilation

```python
generator = HFGenerator(
    model=model,
    tokenizer=tokenizer,
    do_sample=True,
    temperature=0.7,
    top_k=50,
    compile="partial"
)

generator.warmup()
output = generator.generate("Write a creative story")
```

**Sources:** [hqq/utils/generation_hf.py:117-188](), [hqq/utils/generation_hf.py:507-513]()

## Integration with Backend Optimization

Compilation and CUDA graphs work best when combined with optimized backends:

```mermaid
graph TB
    subgraph "Optimization Stack"
        QUANT["Quantized Model<br/>HQQLinear layers"]
        
        BACKEND["Backend Selection<br/>prepare_for_inference"]
        
        COMPILE["Compilation<br/>torch.compile"]
        
        CUDAGRAPH["CUDA Graphs<br/>Graph capture"]
    end
    
    subgraph "Backend Options"
        TORCHAO["TorchAO<br/>int4pack_mm"]
        GEMLITE["GemLite<br/>Triton kernels"]
        BITBLAS["BitBlas<br/>Custom kernels"]
    end
    
    subgraph "Performance Impact"
        BASELINE["Baseline<br/>~80-100 tok/s"]
        BACKEND_OPT["+ Backend<br/>~130-140 tok/s"]
        COMPILED_OPT["+ Compile<br/>~150-160 tok/s"]
        GRAPH_OPT["+ CUDA Graph<br/>~160-170 tok/s"]
    end
    
    QUANT --> BACKEND
    BACKEND --> TORCHAO
    BACKEND --> GEMLITE
    BACKEND --> BITBLAS
    
    TORCHAO --> COMPILE
    GEMLITE --> COMPILE
    BITBLAS --> COMPILE
    
    COMPILE --> CUDAGRAPH
    
    QUANT -.->|"No optimization"| BASELINE
    BACKEND -.->|"Backend only"| BACKEND_OPT
    COMPILE -.->|"+ Compilation"| COMPILED_OPT
    CUDAGRAPH -.->|"Full stack"| GRAPH_OPT
```

**Recommended workflow:**
1. Quantize model with appropriate config
2. Apply backend optimization via `prepare_for_inference(model, backend="gemlite")`
3. Initialize `HFGenerator` with `compile="partial"`
4. Warmup to trigger compilation
5. Enable CUDA graphs for maximum performance

**Sources:** [Readme.md:139-153](), [hqq/utils/generation_hf.py:117-188]()

---

# Page: Text Generation with HFGenerator

# Text Generation with HFGenerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [hqq/utils/generation_hf.py](hqq/utils/generation_hf.py)

</details>



## Purpose and Scope

This document describes the `HFGenerator` class, a high-performance text generation wrapper that optimizes inference for quantized HuggingFace models. `HFGenerator` provides advanced optimizations including `torch.compile` integration, CUDA graph capture, static KV caching, and custom sampling implementations to achieve maximum token generation throughput.

For general inference optimization techniques including backend selection, see [Backend Selection with prepare_for_inference](#6.1). For CUDA graph and compilation concepts, see [Compilation and CUDA Graphs](#6.2). For the underlying model quantization, see [Quantizing Models](#5.1).

---

## Overview

The `HFGenerator` class [hqq/utils/generation_hf.py:117-541]() is a specialized text generation interface designed to maximize performance of quantized models. It replaces the standard HuggingFace `model.generate()` with a custom implementation that supports:

- **Compilation modes**: Partial or full model compilation via `torch.compile`
- **CUDA graph capture**: Eliminates kernel launch overhead during token decoding
- **Static caching**: Pre-allocated KV cache via `StaticCache` to avoid dynamic memory allocations
- **Custom sampling**: Optimized sampling implementations compatible with compiled execution
- **Real-time streaming**: Token-by-token output printing during generation
- **Configurable decoding**: Greedy or sampled decoding with temperature and top-k control

**Sources:** [hqq/utils/generation_hf.py:1-20](), [examples/hqq_lib_demo.py:34-48]()

---

## Architecture and Components

```mermaid
graph TB
    subgraph "HFGenerator Components"
        INIT["HFGenerator.__init__<br/>Model + Tokenizer<br/>Configuration"]
        
        CACHE["StaticCache<br/>past_key_values<br/>Pre-allocated KV cache<br/>max_cache_len"]
        
        COMPILE["Compilation System<br/>decode_one_token<br/>model.forward"]
        
        DECODE_NS["decode_one_token_no_sample<br/>Greedy decoding<br/>torch.argmax"]
        
        DECODE_S["decode_one_token_sampled<br/>Temperature sampling<br/>Top-k filtering"]
        
        GRAPH["CUDA Graph System<br/>static_input/output<br/>cuda_graph<br/>stream"]
    end
    
    subgraph "Generation Pipeline"
        SETUP["setup()<br/>Reset cache<br/>Initialize buffers<br/>generated_ids"]
        
        PREFILL["prefill()<br/>Process full prompt<br/>Get first token"]
        
        ITER["next_token_iterator()<br/>Decode loop<br/>Token generation"]
        
        GEN_TOKEN["gen_next_token()<br/>Single token generation<br/>Cache update"]
        
        OUTPUT["Result Dictionary<br/>output_text<br/>output_tokens<br/>input_tokens"]
    end
    
    subgraph "Public Interface"
        GENERATE["generate()<br/>Main entry point<br/>Prompt to text"]
        
        WARMUP["warmup()<br/>torch.compile warmup<br/>WARMUP_PROMPTS"]
        
        ENABLE_GRAPH["enable_cuda_graph()<br/>Capture decode graph<br/>Optimize execution"]
    end
    
    INIT --> CACHE
    INIT --> COMPILE
    INIT --> DECODE_NS
    INIT --> DECODE_S
    COMPILE -.->|compiles| DECODE_NS
    COMPILE -.->|compiles| DECODE_S
    
    GENERATE --> SETUP
    SETUP --> PREFILL
    PREFILL --> ITER
    ITER --> GEN_TOKEN
    GEN_TOKEN --> DECODE_NS
    GEN_TOKEN --> DECODE_S
    ITER --> OUTPUT
    
    WARMUP -.->|exercises| GENERATE
    ENABLE_GRAPH --> WARMUP
    ENABLE_GRAPH --> GRAPH
    GRAPH -.->|wraps| GEN_TOKEN
    
    CACHE -.->|used by| PREFILL
    CACHE -.->|used by| GEN_TOKEN
```

**Figure 1: HFGenerator Architecture and Component Relationships**

The `HFGenerator` architecture consists of three layers: core components (caching, compilation, decoding), the generation pipeline (setup, prefill, iteration), and the public interface (generate, warmup, CUDA graphs).

**Sources:** [hqq/utils/generation_hf.py:117-187](), [hqq/utils/generation_hf.py:507-541]()

---

## Initialization and Configuration

### Constructor Parameters

The `HFGenerator.__init__()` method [hqq/utils/generation_hf.py:118-180]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `nn.Module` | Required | Quantized HuggingFace model |
| `tokenizer` | `PreTrainedTokenizer` | Required | HuggingFace tokenizer |
| `max_new_tokens` | `int` | 1000 | Maximum tokens to generate |
| `cache_size` | `int` | `None` | KV cache size (auto-calculated if None) |
| `do_sample` | `bool` | `False` | Enable sampling (vs greedy decoding) |
| `temperature` | `float` | 0.6 | Sampling temperature (if `do_sample=True`) |
| `top_k` | `int` | 5 | Top-k filtering (if `do_sample=True`) |
| `compile` | `str` | `None` | Compilation mode: `None`, `"partial"`, or `"full"` |
| `compile_options` | `Dict` | `{"mode": "reduce-overhead", "fullgraph": True}` | Options passed to `torch.compile` |
| `patch_accelerate` | `bool` | `True` | Apply accelerate compatibility patch |

### Initialization Flow

```mermaid
flowchart TB
    START["HFGenerator.__init__()"]
    
    CONFIG["Configure torch._dynamo<br/>cache_size_limit=64<br/>capture_scalar_outputs=True<br/>inline_inbuilt_nn_modules=False"]
    
    PATCH{"patch_accelerate<br/>==True?"}
    
    DO_PATCH["patch_accelerate_device_hook()<br/>Fix accelerate compatibility<br/>with torch.compile"]
    
    SAMPLE_CHECK{"do_sample<br/>==True?"}
    
    SET_NS["decode_one_token =<br/>decode_one_token_no_sample"]
    
    SET_S["decode_one_token =<br/>decode_one_token_sampled"]
    
    CACHE_SETUP["setup_cache()<br/>Create StaticCache<br/>max_cache_len = cache_size"]
    
    COMPILE_CHECK{"compile<br/>mode?"}
    
    PARTIAL["compile_partial()<br/>torch.compile(decode_one_token)"]
    
    FULL["compile_full()<br/>torch.compile(model.forward)"]
    
    NONE["No compilation"]
    
    INIT_MODEL["init()<br/>Configure tokenizer<br/>Set model to eval mode<br/>Enable static cache"]
    
    GRAPH_INIT["Initialize CUDA graph variables<br/>static_input/output<br/>cuda_graph=None"]
    
    END["HFGenerator ready"]
    
    START --> CONFIG
    CONFIG --> PATCH
    PATCH -->|Yes| DO_PATCH
    PATCH -->|No| SAMPLE_CHECK
    DO_PATCH --> SAMPLE_CHECK
    
    SAMPLE_CHECK -->|False| SET_NS
    SAMPLE_CHECK -->|True| SET_S
    
    SET_NS --> CACHE_SETUP
    SET_S --> CACHE_SETUP
    
    CACHE_SETUP --> COMPILE_CHECK
    
    COMPILE_CHECK -->|"partial"| PARTIAL
    COMPILE_CHECK -->|"full"| FULL
    COMPILE_CHECK -->|None| NONE
    
    PARTIAL --> INIT_MODEL
    FULL --> INIT_MODEL
    NONE --> INIT_MODEL
    
    INIT_MODEL --> GRAPH_INIT
    GRAPH_INIT --> END
```

**Figure 2: HFGenerator Initialization Sequence**

The initialization process configures PyTorch compilation settings, sets up the decoding function based on sampling mode, creates a static cache, applies optional compilation, and initializes model configuration for static cache usage.

**Sources:** [hqq/utils/generation_hf.py:118-187](), [hqq/utils/generation_hf.py:238-248]()

---

## Compilation Strategies

### Compilation Modes

`HFGenerator` supports three compilation strategies via the `compile` parameter:

#### 1. No Compilation (`compile=None`)

No PyTorch compilation is applied. This is the fallback mode with no compilation overhead but also no optimization benefits. Useful for debugging or when compilation is incompatible.

**Sources:** [hqq/utils/generation_hf.py:169-178]()

#### 2. Partial Compilation (`compile="partial"`)

Only the `decode_one_token` function is compiled [hqq/utils/generation_hf.py:209-211](). This is the recommended mode as it:

- Compiles the hot path (single token decoding loop)
- Avoids compilation issues with the prefill phase
- Provides significant speedup with minimal overhead
- Works reliably across different model architectures

```mermaid
graph LR
    subgraph "Partial Compilation Flow"
        INPUT["Input token<br/>(batch_size, 1)"]
        
        DECODE["decode_one_token<br/>COMPILED<br/>torch.compile wrapper"]
        
        MODEL["model.forward<br/>NOT COMPILED<br/>Regular execution"]
        
        CACHE["past_key_values<br/>StaticCache"]
        
        LOGITS["logits output<br/>(batch_size, vocab_size)"]
        
        TOKEN["Next token<br/>argmax or sample"]
    end
    
    INPUT --> DECODE
    DECODE --> MODEL
    MODEL --> CACHE
    MODEL --> LOGITS
    LOGITS --> TOKEN
    CACHE -.->|reused| MODEL
```

**Figure 3: Partial Compilation Mode - Only decode_one_token is Compiled**

**Sources:** [hqq/utils/generation_hf.py:209-211](), [examples/hqq_lib_demo.py:36-45]()

#### 3. Full Compilation (`compile="full"`)

The entire `model.forward` method is compiled [hqq/utils/generation_hf.py:213-225](). This mode:

- Compiles both prefill and decode phases
- Requires warmup to avoid recompilations
- Can provide maximum performance but is more fragile
- May have compatibility issues with some model architectures

**Compilation Options**

The `compile_options` dictionary is passed to `torch.compile` and supports:

| Option | Common Values | Description |
|--------|---------------|-------------|
| `mode` | `"reduce-overhead"`, `"max-autotune"`, `"max-autotune-no-cudagraphs"` | Compilation optimization level |
| `fullgraph` | `True`, `False` | Require single compilation graph (no breaks) |
| `dynamic` | `True`, `False` | Allow dynamic shapes (for prefill in full mode) |

**Sources:** [hqq/utils/generation_hf.py:128](), [hqq/utils/generation_hf.py:209-225](), [examples/hqq_lib_demo.py:44]()

---

## StaticCache Integration

### Cache Setup

`HFGenerator` uses `StaticCache` [hqq/utils/generation_hf.py:190-202]() from HuggingFace transformers to pre-allocate KV cache memory. This eliminates dynamic memory allocation during generation.

**Cache Size Calculation**

If `cache_size` is not specified, it is auto-calculated using `next_multiple()` [hqq/utils/generation_hf.py:233-236](), which rounds `max_new_tokens` up to the next power of 2 in the range [32, 524288]. This ensures efficient memory alignment.

**Cache Management**

| Method | Purpose |
|--------|---------|
| `setup_cache()` [hqq/utils/generation_hf.py:190-202]() | Creates `StaticCache` with model config, batch_size=1, and calculated cache length |
| `reset_cache()` [hqq/utils/generation_hf.py:205-206]() | Resets cache state before each generation call |

**Sources:** [hqq/utils/generation_hf.py:159-167](), [hqq/utils/generation_hf.py:190-206](), [hqq/utils/generation_hf.py:233-236]()

---

## Generation Process

### Token Generation Pipeline

```mermaid
flowchart TB
    subgraph "1. Setup Phase"
        GEN["generate(prompt)"]
        TOK["tokenize_prompt()<br/>Apply chat template<br/>Convert to input_ids"]
        SETUP["setup()<br/>Reset cache<br/>Allocate generated_ids<br/>Set cache_position"]
    end
    
    subgraph "2. Prefill Phase"
        PREFILL["prefill()<br/>Process full prompt<br/>Single forward pass"]
        MODEL_FP["model.forward()<br/>input_ids: (1, seq_len)<br/>Fill KV cache"]
        FIRST["Get first output token<br/>torch.argmax(logits[:, -1])"]
    end
    
    subgraph "3. Decode Loop"
        ITER["next_token_iterator()<br/>Loop: 1 to max_new_tokens"]
        
        GEN_NEXT["gen_next_token()<br/>Or gen_next_token_withgraph"]
        
        DECODE["decode_one_token()<br/>cur_token: (1, 1)<br/>cache_position += 1"]
        
        MODEL_D["model.forward()<br/>Single token input<br/>Update cache"]
        
        CHECK_EOS{"token ==<br/>eos_token_id?"}
        
        PRINT{"print_tokens<br/>==True?"}
        
        DO_PRINT["print_current_token()<br/>Real-time output"]
        
        CONTINUE["Continue loop"]
    end
    
    subgraph "4. Finalization"
        SYNC["torch.cuda.synchronize()"]
        EXTRACT["Extract tokens<br/>input_tokens<br/>output_tokens"]
        DECODE_TEXT["tokenizer.decode()<br/>output_text"]
        CLEANUP["Cleanup buffers<br/>empty_cache()"]
        RETURN["Return dictionary<br/>output_text, output_tokens, input_tokens"]
    end
    
    GEN --> TOK
    TOK --> SETUP
    SETUP --> PREFILL
    PREFILL --> MODEL_FP
    MODEL_FP --> FIRST
    
    FIRST --> ITER
    ITER --> GEN_NEXT
    GEN_NEXT --> DECODE
    DECODE --> MODEL_D
    MODEL_D --> CHECK_EOS
    
    CHECK_EOS -->|Yes| SYNC
    CHECK_EOS -->|No| PRINT
    
    PRINT -->|Yes| DO_PRINT
    PRINT -->|No| CONTINUE
    DO_PRINT --> CONTINUE
    CONTINUE --> ITER
    
    SYNC --> EXTRACT
    EXTRACT --> DECODE_TEXT
    DECODE_TEXT --> CLEANUP
    CLEANUP --> RETURN
```

**Figure 4: Complete Token Generation Pipeline from Prompt to Output**

**Sources:** [hqq/utils/generation_hf.py:507-513](), [hqq/utils/generation_hf.py:312-342](), [hqq/utils/generation_hf.py:344-357](), [hqq/utils/generation_hf.py:478-505]()

### Prefill and Decode Phases

#### Prefill Phase

The `prefill()` method [hqq/utils/generation_hf.py:329-342]() processes the entire prompt in a single forward pass:

1. Calls `model.forward()` with full `input_ids` tensor (shape: `(1, seq_length)`)
2. Populates the KV cache for all prompt tokens
3. Extracts logits and selects the first output token via `torch.argmax(logits[:, -1])`
4. Stores the token in `generated_ids` and updates `cache_position`

#### Decode Phase

The `gen_next_token()` method [hqq/utils/generation_hf.py:359-360]() (or its CUDA graph variant) generates one token at a time:

1. Calls `decode_one_token()` with single token input (shape: `(1, 1)`)
2. Uses `SDPBackend.MATH` for attention to avoid non-deterministic kernels
3. Updates `cache_position` and appends token to `generated_ids`
4. Returns the next token for the following iteration

**Sources:** [hqq/utils/generation_hf.py:329-342](), [hqq/utils/generation_hf.py:344-357](), [hqq/utils/generation_hf.py:270-310]()

---

## Sampling and Decoding

### Greedy Decoding

The `decode_one_token_no_sample()` method [hqq/utils/generation_hf.py:270-289]() implements deterministic greedy decoding:

- Calls `model.forward()` with current token and cache
- Extracts logits from the output
- Selects token with maximum probability: `torch.argmax(logits[:, -1], dim=-1)`
- Returns the new token

### Sampling with Temperature and Top-K

The `decode_one_token_sampled()` method [hqq/utils/generation_hf.py:291-310]() implements stochastic sampling:

1. Obtains logits from `model.forward()`
2. Applies temperature scaling via `logits_to_probs()` [hqq/utils/generation_hf.py:255-262]()
3. Applies top-k filtering by setting probabilities of non-top-k tokens to `-Inf`
4. Samples from the filtered distribution using `multinomial_sample_one_no_sync()` [hqq/utils/generation_hf.py:250-252]()

The sampling implementation is designed to be compatible with `torch.compile`, avoiding operations that break the compilation graph.

**Sources:** [hqq/utils/generation_hf.py:250-268](), [hqq/utils/generation_hf.py:270-310]()

---

## CUDA Graph Optimization

### Enabling CUDA Graphs

The `enable_cuda_graph()` method [hqq/utils/generation_hf.py:362-373]() captures the token decoding loop in a CUDA graph to eliminate kernel launch overhead:

```mermaid
flowchart TB
    START["enable_cuda_graph()"]
    
    WARMUP1["warmup(1)<br/>Compile and stabilize<br/>decode_one_token"]
    
    REPLACE["Replace gen_next_token<br/>with gen_next_token_withgraph_v1"]
    
    FLAG["Set do_capture_graph = True<br/>Signal capture on next call"]
    
    WARMUP2["warmup(1)<br/>Trigger graph capture<br/>during generation"]
    
    END["Return self<br/>Generator ready with CUDA graph"]
    
    START --> WARMUP1
    WARMUP1 --> REPLACE
    REPLACE --> FLAG
    FLAG --> WARMUP2
    WARMUP2 --> END
```

**Figure 5: CUDA Graph Enablement Flow**

**Sources:** [hqq/utils/generation_hf.py:362-373]()

### Graph Capture Process

The `gen_next_token_withgraph_v1()` method [hqq/utils/generation_hf.py:375-421]() performs CUDA graph capture on first invocation:

1. **Warm-up**: Copies input to `static_input` buffer, creates CUDA stream, runs `decode_one_token` 3 times to warm up
2. **Capture**: Uses `torch.cuda.CUDAGraph.capture_begin/end()` to record the decode operation
3. **Replay**: On subsequent calls, replays the captured graph instead of launching individual kernels
4. **State Update**: Updates `cache_position` and `generated_ids` after each replay

**Static Buffers**

CUDA graphs require static input/output buffers [hqq/utils/generation_hf.py:183-185]():

| Buffer | Shape | Purpose |
|--------|-------|---------|
| `static_input` | `(1, 1)` | Input token for captured graph |
| `static_output` | `(1, 1)` | Output token from captured graph |
| `cuda_graph` | N/A | Captured CUDA graph object |

**Sources:** [hqq/utils/generation_hf.py:183-187](), [hqq/utils/generation_hf.py:375-421]()

---

## Warmup Process

The `warmup()` method [hqq/utils/generation_hf.py:228-231]() exercises the generation pipeline with predefined prompts to trigger `torch.compile` optimizations:

- Uses `WARMUP_PROMPTS` [hqq/utils/generation_hf.py:13-19]() containing 5 diverse prompts
- Runs generation with each prompt (or subset if `max_samples` specified)
- Allows compiled functions to reach steady state (typically 5-10 runs)
- Returns `self` for method chaining

**Default Warmup Prompts:**
- "Write an essay about large language models."
- "Tell me a funny joke!"
- "How to make a yummy chocolate cake?"
- "Who is Elon Musk?"
- "Write a Python code snippet that adds two numbers together."

**Sources:** [hqq/utils/generation_hf.py:13-19](), [hqq/utils/generation_hf.py:228-231]()

---

## Usage Examples

### Basic Usage with Partial Compilation

```python
from hqq.utils.generation_hf import HFGenerator

# Create generator with partial compilation
gen = HFGenerator(
    model=quantized_model,
    tokenizer=tokenizer,
    max_new_tokens=512,
    compile="partial"
).warmup()

# Generate text
output = gen.generate("Write an essay about large language models.")
print(output["output_text"])
```

**Sources:** [examples/hqq_lib_demo.py:35-47](), [hqq/utils/generation_hf.py:507-513]()

### Advanced Usage with CUDA Graphs

```python
from hqq.utils.generation_hf import HFGenerator

# Create generator with custom compilation options
gen = HFGenerator(
    model=quantized_model,
    tokenizer=tokenizer,
    max_new_tokens=512,
    do_sample=True,
    temperature=0.7,
    top_k=10,
    compile="partial",
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()  # Enable CUDA graph optimization

# Generate with real-time token printing
output = gen.generate("Tell me a story.", print_tokens=True)
```

**Sources:** [examples/hqq_lib_demo.py:38-47]()

### Alternative: Using patch_model_for_compiled_runtime

For users who prefer the standard HuggingFace `model.generate()` API, the `patch_model_for_compiled_runtime()` function [hqq/utils/generation_hf.py:51-113]() patches a model to use static caching and compilation:

```python
from hqq.utils.generation_hf import patch_model_for_compiled_runtime

# Patch model for compiled runtime
patch_model_for_compiled_runtime(
    model,
    tokenizer,
    warmup=True,
    max_new_tokens=1000,
    compile_prefill=False  # Only compile decode phase
)

# Use standard HuggingFace API
inputs = tokenizer.apply_chat_template(
    [{"role": "user", "content": "Hello!"}],
    tokenize=True,
    return_tensors="pt"
)
outputs = model.generate(
    **inputs.to(model.device),
    max_new_tokens=1000,
    cache_implementation="static",
    pad_token_id=tokenizer.pad_token_id
)
```

This function patches the model's forward method to dispatch between compiled prefill and decode functions based on input shape [hqq/utils/generation_hf.py:81-91]().

**Sources:** [hqq/utils/generation_hf.py:51-113](), [examples/hqq_lib_demo.py:50-58]()

---

## Configuration Reference

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_new_tokens` | `int` | 1000 | Maximum number of tokens to generate |
| `do_sample` | `bool` | `False` | Enable sampling instead of greedy decoding |
| `temperature` | `float` | 0.6 | Temperature for sampling (if `do_sample=True`) |
| `top_k` | `int` | 5 | Number of top tokens to consider for sampling |
| `use_chat_template` | `bool` | `True` | Apply tokenizer's chat template to prompt |
| `verbose` | `bool` | `True` | Show progress bar during generation |
| `print_tokens` | `bool` | `False` | Print tokens in real-time as they are generated |

### Compilation Options

| Option | Values | Description |
|--------|--------|-------------|
| `mode` | `"default"`, `"reduce-overhead"`, `"max-autotune"`, `"max-autotune-no-cudagraphs"` | PyTorch compilation optimization level |
| `fullgraph` | `True`, `False` | Require single graph without breaks |
| `dynamic` | `True`, `False` | Support dynamic shapes (needed for prefill if compiling full model) |

### PyTorch Dynamo Configuration

`HFGenerator` automatically configures PyTorch's compilation system [hqq/utils/generation_hf.py:133-139]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `torch._dynamo.config.cache_size_limit` | 64 | Maximum number of cached compilation graphs |
| `torch._dynamo.config.capture_scalar_outputs` | `True` | Allow scalar outputs in compiled functions |
| `torch._dynamo.config.inline_inbuilt_nn_modules` | `False` | Fix for PyTorch 2.5.0+ compatibility |
| `torch._inductor.config.fx_graph_cache` | `True` | Enable FX graph caching for faster recompilation |

**Sources:** [hqq/utils/generation_hf.py:118-180](), [hqq/utils/generation_hf.py:507-541]()

---

## Performance Considerations

### Compilation Overhead

- **First run**: Compilation introduces 10-30 second overhead on first generation
- **Warmup**: Use `warmup()` method to amortize compilation cost before production use
- **Graph cache**: Subsequent runs with similar input shapes reuse compiled graphs

### CUDA Graph Benefits

- **Speedup**: Eliminates kernel launch overhead (~10-20% faster for small models)
- **Consistency**: Deterministic execution order and timing
- **Trade-offs**: Requires static shapes and may increase memory usage

### Memory Usage

| Component | Memory Impact |
|-----------|---------------|
| Static KV cache | Pre-allocates full cache (largest consumer) |
| Compiled graphs | Additional memory for cached graphs (~100-500MB) |
| Static buffers | Minimal (< 1MB for input/output tensors) |

### Recommended Settings

For **maximum throughput** (e.g., Llama-8B 4-bit on RTX 4090):
```python
gen = HFGenerator(
    model, tokenizer,
    max_new_tokens=512,
    compile="partial",
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()
```

For **debugging or compatibility**:
```python
gen = HFGenerator(
    model, tokenizer,
    max_new_tokens=512,
    compile=None  # No compilation
)
```

**Sources:** [hqq/utils/generation_hf.py:228-231](), [hqq/utils/generation_hf.py:362-373](), [examples/hqq_lib_demo.py:38-47]()

---

## Utility Functions

### patch_accelerate_device_hook()

The `patch_accelerate_device_hook()` function [hqq/utils/generation_hf.py:22-47]() patches HuggingFace Accelerate's `send_to_device` operation to be compatible with `torch.compile`. The original Accelerate implementation breaks compiled graphs due to unsupported operations. This patch is automatically applied when `patch_accelerate=True` in the constructor.

### tokenize_prompt()

The `tokenize_prompt()` method [hqq/utils/generation_hf.py:529-540]() processes raw text prompts:

1. Optionally applies the tokenizer's chat template if `use_chat_template=True`
2. Tokenizes the text and returns PyTorch tensors
3. Moves tensors to the model's device

### print_current_token()

The `print_current_token()` method [hqq/utils/generation_hf.py:471-476]() enables real-time token streaming:

- Decodes partial output from `generated_ids`
- Prints only new characters since last call
- Tracks output length to avoid re-printing
- Used when `print_tokens=True` in `generate()`

**Sources:** [hqq/utils/generation_hf.py:22-47](), [hqq/utils/generation_hf.py:471-476](), [hqq/utils/generation_hf.py:529-540]()

---

## Integration with Model Preparation

`HFGenerator` is typically used after quantization and backend optimization:

```mermaid
flowchart LR
    LOAD["Load model<br/>AutoModelForCausalLM"]
    
    QUANT["Quantize<br/>AutoHQQHFModel.quantize_model"]
    
    PREPARE["Optimize backend<br/>prepare_for_inference"]
    
    GENERATOR["Create HFGenerator<br/>with compilation + CUDA graph"]
    
    INFERENCE["High-performance<br/>text generation"]
    
    LOAD --> QUANT
    QUANT --> PREPARE
    PREPARE --> GENERATOR
    GENERATOR --> INFERENCE
```

**Figure 6: Typical Workflow from Model Loading to Optimized Generation**

For details on quantization, see [Quantizing Models](#5.1). For backend optimization, see [Backend Selection with prepare_for_inference](#6.1).

**Sources:** [examples/hqq_lib_demo.py:12-47]()

---

# Page: PEFT and Fine-Tuning

# PEFT and Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/peft.py](hqq/core/peft.py)

</details>



## Purpose and Scope

This document provides an overview of Parameter-Efficient Fine-Tuning (PEFT) capabilities in HQQ, focusing on how LoRA adapters can be added to quantized models for memory-efficient training. This page covers the architectural components and integration mechanisms. For detailed information about:
- Adding and managing LoRA adapters, see [LoRA Integration](#7.1)
- Complete training workflows and examples, see [Training Workflows](#7.2)
- Initial model quantization, see [Quantizing Models](#5.1)
- HuggingFace PEFT library integration, refer to the transformers documentation

## Overview

HQQ supports parameter-efficient fine-tuning through Low-Rank Adaptation (LoRA), enabling users to fine-tune large quantized models on consumer hardware. The system wraps frozen `HQQLinear` layers with trainable low-rank matrices, reducing trainable parameters to 0.1-1% of the full model while maintaining quantized base weights in memory.

### Key Features

| Feature | Description |
|---------|-------------|
| **Frozen Base Weights** | Quantized weights remain frozen during training, kept in low-bit format |
| **Low-Rank Adapters** | Trainable matrices of size `r × in_features` and `out_features × r` where `r << min(in_features, out_features)` |
| **Per-Layer Configuration** | Different LoRA ranks and parameters for different layer types (attention vs MLP) |
| **Memory Efficiency** | ~0.1-1% trainable parameters, full model stays quantized |
| **Multiple LoRA Types** | Default LoRA, LoRA with fake quantization, experimental grouped projection |
| **Flexible Training Dtype** | Train in float32/bfloat16 while base model stays in low-bit format |

Sources: [Readme.md:221-260](), [hqq/core/peft.py:1-555]()

## Core Architecture

The PEFT system in HQQ is built around wrapper modules that add trainable adapters to frozen quantized layers. The architecture maintains the base quantized model unchanged while enabling gradient flow through low-rank matrices.

```mermaid
graph TB
    subgraph "Base Quantized Layer"
        HQQLinear["HQQLinear<br/>Frozen quantized weights<br/>W_q, scale, zero"]
    end
    
    subgraph "LoRA Wrapper - HQQLinearLoRA"
        LoRA_Init["Initialization<br/>• Extract in_features, out_features<br/>• Set device, train_dtype<br/>• Handle bias"]
        
        LoRA_Params["LoRA Parameters<br/>• lora_A: in_features × r<br/>• lora_B: r × out_features<br/>• scaling: lora_alpha / r<br/>• dropout (optional)"]
        
        Forward["Forward Pass<br/>1. base_out = HQQLinear(x)<br/>2. lora_out = scaling * lora_B @ lora_A @ dropout(x)<br/>3. return base_out + lora_out + bias"]
    end
    
    subgraph "Utility Functions"
        PeftUtils["PeftUtils<br/>• add_lora()<br/>• merge_lora()<br/>• save_lora_weights()<br/>• load_lora_weights()<br/>• cast_lora_weights()"]
    end
    
    subgraph "Layer Patching"
        Patch["patch_linear_add_peft<br/>Wraps linear layers with LoRA"]
        
        MergePatch["patch_linear_merge_peft<br/>Merges LoRA back to quantized"]
        
        CastPatch["patch_linear_cast_peft<br/>Casts LoRA dtype"]
    end
    
    HQQLinear --> LoRA_Init
    LoRA_Init --> LoRA_Params
    LoRA_Params --> Forward
    
    PeftUtils --> Patch
    PeftUtils --> MergePatch
    PeftUtils --> CastPatch
    
    Patch --> Forward
    MergePatch --> HQQLinear
```

**Diagram: PEFT Architecture Components and Code Entities**

Sources: [hqq/core/peft.py:32-225](), [hqq/core/peft.py:414-555]()

## Key Components

### HQQLinearLoRA

The `HQQLinearLoRA` class is the primary wrapper that adds LoRA functionality to any linear layer (including `HQQLinear`). It maintains the original layer frozen while adding trainable low-rank matrices.

**Component Structure:**

```mermaid
graph LR
    subgraph "HQQLinearLoRA.__init__"
        Config["peft_config dict<br/>• r (rank)<br/>• lora_alpha<br/>• dropout<br/>• train_dtype<br/>• train_bias<br/>• lora_init (optional)"]
        
        InitLoRA["Initialize LoRA Matrices<br/>• lora_A: kaiming_uniform<br/>• lora_B: zeros<br/>• scaling = lora_alpha / r"]
        
        SetupBias["Bias Handling<br/>• Clone from linear_layer<br/>• Set requires_grad=train_bias<br/>• Cast to train_dtype if trainable"]
        
        Dropout["Dropout Layer<br/>nn.Dropout(p) or nn.Identity()"]
    end
    
    Config --> InitLoRA
    Config --> SetupBias
    Config --> Dropout
    
    subgraph "Forward Computation"
        Input["Input x"]
        BaseForward["linear_layer(x)<br/>Frozen weights"]
        LoRAForward["scaling * lora_B @ lora_A @ dropout(x)<br/>Trainable computation"]
        Combine["base_out + lora_out + bias"]
    end
    
    Input --> BaseForward
    Input --> LoRAForward
    BaseForward --> Combine
    LoRAForward --> Combine
```

**Diagram: HQQLinearLoRA Internal Structure**

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `__init__` | Initialize LoRA wrapper with configuration | [hqq/core/peft.py:33-128]() |
| `forward_lora` | Compute LoRA delta: `scaling * lora_B @ lora_A @ dropout(x)` | [hqq/core/peft.py:141-148]() |
| `forward` | Combined forward: base + lora + bias | [hqq/core/peft.py:150-165]() |
| `merge_and_quantize` | Merge LoRA into base weights and requantize | [hqq/core/peft.py:167-190]() |
| `cast` | Cast LoRA parameters to specified dtype | [hqq/core/peft.py:192-201]() |
| `state_dict` | Save LoRA parameters only | [hqq/core/peft.py:203-209]() |
| `load_state_dict` | Load LoRA parameters | [hqq/core/peft.py:211-224]() |

Sources: [hqq/core/peft.py:32-225]()

### LoRA Parameter Initialization

The initialization follows the original LoRA implementation with careful handling of data types:

```mermaid
graph TD
    Start["LoRA Weight Init"]
    
    CheckInit{"lora_init in<br/>peft_config?"}
    
    CustomInit["Use provided weights<br/>lora_A = peft_config['lora_init']['lora_A']<br/>lora_B = peft_config['lora_init']['lora_B']<br/>Cast to train_dtype"]
    
    DefaultInit["Default initialization<br/>lora_A: nn.init.kaiming_uniform_(a=sqrt(5))<br/>lora_B: nn.init.zeros_()"]
    
    AllocA["Allocate lora_A<br/>shape: (in_features, r)<br/>dtype: train_dtype<br/>device: layer.device<br/>requires_grad: True"]
    
    AllocB["Allocate lora_B<br/>shape: (r, out_features)<br/>dtype: train_dtype<br/>device: layer.device<br/>requires_grad: True"]
    
    Start --> AllocA
    Start --> AllocB
    AllocA --> CheckInit
    AllocB --> CheckInit
    CheckInit -->|Yes| CustomInit
    CheckInit -->|No| DefaultInit
```

**Diagram: LoRA Weight Initialization Flow**

Sources: [hqq/core/peft.py:89-128]()

### PeftUtils Class

The `PeftUtils` class provides high-level utilities for managing LoRA adapters on quantized models. All methods are class methods that operate on model instances.

**Method Overview:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_lora` | `(model, peft_config, base_class, verbose)` | Add LoRA adapters to all linear layers matching config |
| `merge_lora` | `(model, merge_lora_params, base_class, verbose)` | Merge LoRA weights back into quantized base weights |
| `cast_lora_weights` | `(model, dtype, base_class, verbose)` | Cast all LoRA parameters to specified dtype for faster inference |
| `save_lora_weights` | `(model, filename, base_class, verbose)` | Save only LoRA parameters (small file ~10-100MB) |
| `load_lora_weights` | `(model, filename, base_class, verbose)` | Load LoRA parameters and optionally create LoRA modules |

**add_lora Workflow:**

```mermaid
flowchart TD
    Start["PeftUtils.add_lora(model, peft_config)"]
    
    GetBase["Get base_class<br/>from model.base_class<br/>or argument"]
    
    Setup["base_class.setup_model(model)<br/>Initialize model structure"]
    
    Freeze["Freeze all parameters<br/>for param in model.parameters():<br/>    param.requires_grad = False"]
    
    Patch["base_class.patch_linearlayers(<br/>    model,<br/>    patch_linear_add_peft,<br/>    peft_config,<br/>    verbose<br/>)"]
    
    PatchFn["patch_linear_add_peft(layer, config)<br/>• Get lora_type from config<br/>• Create HQQLinearLoRA wrapper<br/>• Return wrapped layer"]
    
    AutoName["autoname_modules(model)<br/>Assign name attribute to each module"]
    
    SaveConfig["model.peft_config = peft_config<br/>Store config on model"]
    
    Start --> GetBase
    GetBase --> Setup
    Setup --> Freeze
    Freeze --> Patch
    Patch --> PatchFn
    PatchFn --> AutoName
    AutoName --> SaveConfig
```

**Diagram: PeftUtils.add_lora Execution Flow**

Sources: [hqq/core/peft.py:414-449]()

### LoRA Variants

HQQ provides three LoRA implementations for different use cases:

```mermaid
graph TB
    BaseClass["HQQLinearLoRA<br/>Standard LoRA implementation"]
    
    FakeQuant["HQQLinearLoRAWithFakeQuant<br/>Applies fake quantization during forward<br/>Merges weights then quantizes on each pass"]
    
    GroupedProj["HQQLinearGroupedProj<br/>Experimental: Grouped projections<br/>Uses eye matrices instead of low-rank"]
    
    Mapping["_HQQ_LORA_MAPPING dict<br/>• 'default' → HQQLinearLoRA<br/>• 'lora_with_fakequant' → HQQLinearLoRAWithFakeQuant<br/>• 'grouped_proj' → HQQLinearGroupedProj"]
    
    PatchFn["patch_linear_add_peft<br/>Selects class based on<br/>peft_config['lora_type']"]
    
    BaseClass --> Mapping
    FakeQuant --> Mapping
    GroupedProj --> Mapping
    Mapping --> PatchFn
```

**Diagram: LoRA Implementation Variants**

**Variant Details:**

| Variant | Class | Use Case | Forward Pass |
|---------|-------|----------|--------------|
| **Default** | `HQQLinearLoRA` | Standard training | Base output + LoRA delta computed separately |
| **Fake Quant** | `HQQLinearLoRAWithFakeQuant` | QAT-style training | Merges weights, applies fake quantization, then matmul |
| **Grouped Proj** | `HQQLinearGroupedProj` | Experimental | Applies grouped projections to dequantized weights |

Sources: [hqq/core/peft.py:228-370](), [hqq/core/peft.py:365-393]()

## Memory and Computational Benefits

### Trainable Parameter Reduction

The core benefit of LoRA with quantized models is the dramatic reduction in trainable parameters and memory usage.

**Parameter Count Comparison:**

For a linear layer with `in_features=4096` and `out_features=4096`:

| Configuration | Trainable Parameters | Memory (FP32) | Percentage |
|---------------|---------------------|---------------|------------|
| **Full Fine-tuning** | 16,777,216 | 64 MB | 100% |
| **LoRA r=8** | 65,536 | 256 KB | 0.39% |
| **LoRA r=16** | 131,072 | 512 KB | 0.78% |
| **LoRA r=32** | 262,144 | 1 MB | 1.56% |
| **LoRA r=64** | 524,288 | 2 MB | 3.12% |

**Formula:** `trainable_params = (in_features * r) + (r * out_features)`

### Memory Layout During Training

```mermaid
graph TB
    subgraph "GPU Memory Layout"
        Frozen["Frozen Base Weights<br/>HQQLinear W_q<br/>• 4-bit packed: ~1 MB<br/>• scale/zero: ~32 KB<br/>• Total: ~1.03 MB"]
        
        LoRA_A["lora_A weights<br/>• Shape: 4096 × 32<br/>• train_dtype (fp32): 512 KB<br/>• requires_grad=True"]
        
        LoRA_B["lora_B weights<br/>• Shape: 32 × 4096<br/>• train_dtype (fp32): 512 KB<br/>• requires_grad=True"]
        
        Gradients["Gradients<br/>• grad_lora_A: 512 KB<br/>• grad_lora_B: 512 KB<br/>• Total: 1 MB"]
        
        Activations["Activations & Temporaries<br/>Batch-dependent"]
    end
    
    Frozen -.->|"no gradients"| Frozen
    LoRA_A -->|"backward"| Gradients
    LoRA_B -->|"backward"| Gradients
```

**Diagram: Memory Distribution During LoRA Training**

**Key Observations:**
- Base weights remain in quantized format (~4-8 bits)
- Only LoRA matrices (`lora_A`, `lora_B`) require gradients
- Memory savings: ~98-99% compared to full fine-tuning
- Training dtype (`train_dtype`) independent of quantization dtype

Sources: [hqq/core/peft.py:42-46](), [hqq/core/peft.py:89-103]()

## Integration with Quantization System

### Layer Wrapping Mechanism

LoRA integration works through a patching system that wraps linear layers without modifying the quantization state:

```mermaid
flowchart LR
    Original["nn.Linear or<br/>HQQLinear<br/>Original layer"]
    
    Quantize["quantize_model()<br/>Convert to HQQLinear<br/>if not already"]
    
    AddLoRA["PeftUtils.add_lora()<br/>Wrap with HQQLinearLoRA"]
    
    Wrapped["HQQLinearLoRA<br/>• .linear_layer = HQQLinear (frozen)<br/>• .lora_A (trainable)<br/>• .lora_B (trainable)<br/>• .bias (optional, trainable)"]
    
    Forward["Forward Pass<br/>1. dequant = HQQLinear.forward(x)<br/>2. lora = lora_B @ lora_A @ x<br/>3. return dequant + lora"]
    
    Original --> Quantize
    Quantize --> AddLoRA
    AddLoRA --> Wrapped
    Wrapped --> Forward
```

**Diagram: Layer Transformation Pipeline**

### Forward Pass Computation

The forward pass combines frozen quantized computation with trainable LoRA computation:

**Mathematical Formula:**
```
output = W_dequant @ x + (lora_alpha / r) * (lora_B @ lora_A @ dropout(x)) + bias

where:
  W_dequant = HQQLinear.forward(x)  # Dequantizes W_q internally
  lora_A: (in_features, r)
  lora_B: (r, out_features)
  scaling: lora_alpha / r
```

**Implementation Flow:**

```mermaid
sequenceDiagram
    participant Input as Input x
    participant LoRA as HQQLinearLoRA
    participant Base as HQQLinear (frozen)
    participant Dropout as nn.Dropout
    participant MatMul as Matrix Operations
    
    Input->>Base: forward(x)
    Base->>Base: dequantize W_q using scale/zero
    Base->>Base: matmul(x, W_dequant)
    Base-->>LoRA: base_output
    
    Input->>Dropout: dropout(x)
    Dropout->>MatMul: x_dropped
    MatMul->>MatMul: x_dropped @ lora_A
    MatMul->>MatMul: result @ lora_B
    MatMul->>MatMul: result * (lora_alpha / r)
    MatMul-->>LoRA: lora_output
    
    LoRA->>LoRA: base_output + lora_output + bias
    LoRA-->>Input: final_output
```

**Diagram: Forward Pass Sequence with LoRA**

Sources: [hqq/core/peft.py:141-165]()

## Configuration and Usage Patterns

### Per-Layer Configuration

HQQ supports different LoRA configurations for different layer types, allowing fine-grained control over parameter allocation:

**Example Configuration Structure:**

```python
# Per-layer configuration from README
base_lora_params = {
    'lora_type': 'default',
    'r': 32,                    # rank
    'lora_alpha': 64,           # scaling factor
    'dropout': 0.05,            # dropout probability
    'train_dtype': torch.float32
}

lora_params = {
    'self_attn.q_proj': base_lora_params,
    'self_attn.k_proj': base_lora_params,
    'self_attn.v_proj': base_lora_params,
    'self_attn.o_proj': base_lora_params,
    'mlp.gate_proj': None,      # No LoRA on MLP layers
    'mlp.up_proj': None,
    'mlp.down_proj': None
}
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_type` | str | `'default'` | LoRA variant: `'default'`, `'lora_with_fakequant'`, `'grouped_proj'` |
| `r` | int | Required | Rank of LoRA matrices (typically 8-64) |
| `lora_alpha` | int | Required | Scaling parameter (typically 2*r) |
| `dropout` | float | `0.0` | Dropout probability for LoRA computation |
| `train_dtype` | torch.dtype | `torch.float32` | Training dtype for LoRA parameters |
| `train_bias` | bool | `False` | Whether to train bias parameters |
| `lora_init` | dict | `None` | Custom initialization for lora_A and lora_B |

Sources: [Readme.md:224-239](), [hqq/core/peft.py:83-87]()

## Serialization and Persistence

### State Format

LoRA weights are saved separately from base quantized weights, enabling flexible deployment:

**Save Format (v0.2):**
```python
{
    'peft_config': {
        # Original peft_config dict used during add_lora
    },
    'parameters': {
        'layer_name_1': {
            'lora_A': Tensor,
            'lora_B': Tensor,
            'scaling': float or Tensor,
            'bias': Tensor or None
        },
        'layer_name_2': { ... },
        ...
    }
}
```

**Loading Behavior:**
- If model has no LoRA modules: automatically calls `add_lora` with saved config
- If model already has LoRA modules: only loads weights
- Automatic dtype casting to `compute_dtype` during load

Sources: [hqq/core/peft.py:484-555](), [hqq/core/peft.py:203-224]()

## Relationship to Other Components

The PEFT system integrates with multiple HQQ components:

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| **HQQLinear** | Wrapped by `HQQLinearLoRA` | Provides frozen quantized base weights |
| **BaseHQQModel** | Uses `patch_linearlayers` | Model-level patching infrastructure |
| **Quantizer** | Used in `merge_and_quantize` | Requantizes merged weights |
| **Backend System** | Compatible with all backends | LoRA works with any dequantization backend |
| **HFGenerator** | Can be used for inference | Optimized generation with LoRA layers |

For detailed workflows including training loops, merging strategies, and inference optimization, see [Training Workflows](#7.2).

Sources: [hqq/core/peft.py:1-555](), [Readme.md:221-260]()

---

# Page: LoRA Integration

# LoRA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/peft.py](hqq/core/peft.py)

</details>



## Purpose and Scope

This page documents the technical implementation of Low-Rank Adaptation (LoRA) support for quantized HQQ models. LoRA enables parameter-efficient fine-tuning by adding trainable low-rank matrices to frozen quantized layers, reducing trainable parameters to 0.1-1% of the full model while maintaining model quality.

This page covers the core LoRA classes, configuration parameters, forward pass mechanics, and serialization. For complete training workflows including dataset preparation and optimizer configuration, see [Training Workflows](#7.2). For information about the quantization system that LoRA builds upon, see [Quantizer and HQQLinear](#3.1).

## Core Components

The LoRA integration system consists of three primary classes that wrap quantized linear layers:

### HQQLinearLoRA

`HQQLinearLoRA` is the main LoRA wrapper class that adds trainable low-rank adapters to any linear layer, including `HQQLinear` quantized layers and standard `nn.Linear` layers.

**Class Structure:**
- **Location:** [hqq/core/peft.py:32-225]()
- **Wraps:** Any `nn.Module` with `in_features` and `out_features` attributes
- **Trainable Parameters:**
  - `lora_A`: Input projection matrix of shape `[in_features, r]`
  - `lora_B`: Output projection matrix of shape `[r, out_features]`
  - `bias`: Optional trainable bias (if `train_bias=True`)
- **Frozen Parameters:** The wrapped `linear_layer` weights remain frozen

**Key Attributes:**
```
lora_A          # nn.Parameter: Low-rank input projection
lora_B          # nn.Parameter: Low-rank output projection
scaling         # float: lora_alpha / r (scaling factor)
linear_layer    # nn.Module: Frozen base layer (HQQLinear or nn.Linear)
peft_drop       # nn.Dropout or nn.Identity
train_dtype     # torch.dtype: Dtype for LoRA parameters during training
compute_dtype   # torch.dtype: Dtype for inference computation
```

**Initialization:** [hqq/core/peft.py:89-127]()
- `lora_A` is initialized using Kaiming uniform initialization
- `lora_B` is initialized to zeros (standard LoRA practice)
- Custom initialization can be provided via `peft_config['lora_init']`

Sources: [hqq/core/peft.py:32-127]()

### HQQLinearLoRAWithFakeQuant

`HQQLinearLoRAWithFakeQuant` extends `HQQLinearLoRA` to simulate quantization error during training by applying fake quantization to the merged weights in each forward pass.

**Location:** [hqq/core/peft.py:228-268]()

**Behavior:** Instead of computing `base_output + lora_delta` separately, this variant:
1. Dequantizes base weights: `W = linear_layer.dequantize()`
2. Merges LoRA: `W = W + (lora_A @ lora_B) * scaling`
3. Applies fake quantization: `W_fq = quantize(W); W_est = dequantize(W_fq)`
4. Computes output: `out = x @ W_est.t()`

This approach trains the LoRA adapters to compensate for quantization error, potentially improving quality at lower bit widths.

Sources: [hqq/core/peft.py:228-268]()

### HQQLinearGroupedProj

`HQQLinearGroupedProj` is an experimental variant that applies learnable group-wise projections to quantized weights instead of additive LoRA deltas.

**Location:** [hqq/core/peft.py:272-363]()

**Configuration Parameters:**
- `proj_size`: Size of each projection group
- `proj_num`: Number of projection groups
- `zero_trainable`: If `True`, makes quantization zero-points trainable

This approach is experimental and may provide benefits for specific quantization configurations.

Sources: [hqq/core/peft.py:272-363]()

## LoRA Configuration

LoRA behavior is controlled via the `peft_config` dictionary passed to the LoRA wrapper classes. The configuration specifies rank, scaling, dropout, and training parameters.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `r` | int | Required | Rank of the low-rank decomposition (typically 8-64) |
| `lora_alpha` | int | Required | Scaling parameter (typically 16-32, often 2×r) |
| `dropout` | float | 0.0 | Dropout probability applied before LoRA projection |
| `train_dtype` | torch.dtype | torch.float32 | Data type for LoRA parameters during training |
| `train_bias` | bool | False | Whether to make bias trainable |
| `lora_type` | str | 'default' | Type of LoRA implementation ('default', 'lora_with_fakequant', 'grouped_proj') |
| `lora_init` | dict | None | Custom initialization for `lora_A` and `lora_B` |

### Example Configurations

**Basic LoRA Configuration:**
```python
base_lora_params = {
    'lora_type': 'default',
    'r': 32,
    'lora_alpha': 64,
    'dropout': 0.05,
    'train_dtype': torch.float32
}
```

**Per-Layer Configuration:**
```python
lora_params = {
    'self_attn.q_proj': base_lora_params,
    'self_attn.k_proj': base_lora_params,
    'self_attn.v_proj': base_lora_params,
    'self_attn.o_proj': base_lora_params,
    'mlp.gate_proj': None,  # No LoRA for this layer
    'mlp.up_proj': None,
    'mlp.down_proj': None
}
```

The per-layer configuration allows selective LoRA application, commonly used to only adapt attention layers while keeping MLP layers frozen.

Sources: [Readme.md:228-236](), [hqq/core/peft.py:33-127]()

## Architecture Overview

The following diagram illustrates how `HQQLinearLoRA` wraps a quantized layer and manages the interaction between frozen base weights and trainable LoRA parameters:

```mermaid
graph TB
    subgraph "HQQLinearLoRA Module"
        INPUT["Input Tensor x<br/>(batch_size, seq_len, in_features)"]
        
        BASE["linear_layer.forward(x)<br/>Frozen HQQLinear or nn.Linear<br/>W_q, scale, zero"]
        
        DROPOUT["peft_drop(x)<br/>nn.Dropout or Identity"]
        
        LORA_A["lora_A projection<br/>x @ lora_A<br/>(in_features, r)"]
        
        LORA_B["lora_B projection<br/>temp @ lora_B<br/>(r, out_features)"]
        
        SCALE["Apply scaling<br/>lora_output * (lora_alpha / r)"]
        
        ADD["Element-wise addition<br/>base_output + lora_delta"]
        
        BIAS["Add bias (optional)<br/>+ self.bias"]
        
        OUTPUT["Output Tensor<br/>(batch_size, seq_len, out_features)"]
    end
    
    subgraph "Parameters"
        FROZEN["Frozen Parameters:<br/>linear_layer.W_q<br/>linear_layer.meta"]
        
        TRAINABLE["Trainable Parameters:<br/>lora_A (in_features × r)<br/>lora_B (r × out_features)<br/>bias (optional)"]
    end
    
    INPUT --> BASE
    INPUT --> DROPOUT
    
    DROPOUT --> LORA_A
    LORA_A --> LORA_B
    LORA_B --> SCALE
    
    BASE --> ADD
    SCALE --> ADD
    
    ADD --> BIAS
    BIAS --> OUTPUT
    
    FROZEN -.-> BASE
    TRAINABLE -.-> LORA_A
    TRAINABLE -.-> LORA_B
    TRAINABLE -.-> BIAS
```

**Diagram: HQQLinearLoRA Forward Pass Architecture**

Sources: [hqq/core/peft.py:141-165]()

## Forward Pass Mechanics

### Standard Forward Pass

The `forward` method in `HQQLinearLoRA` combines outputs from the frozen base layer and the trainable LoRA path:

**Implementation:** [hqq/core/peft.py:150-165]()

**Computation Steps:**
1. **Base layer computation:** `out = linear_layer(x)` 
   - For `HQQLinear`, this dequantizes weights and performs matmul
   - For `nn.Linear`, this is standard matrix multiplication
   
2. **LoRA computation:** `lora_delta = forward_lora(x)`
   - Implemented in [hqq/core/peft.py:141-148]()
   - Applies dropout: `x_drop = peft_drop(x)`
   - Projects to rank-r space: `temp = x_drop @ lora_A`
   - Projects back to output space: `lora_out = temp @ lora_B`
   - Scales: `lora_delta = lora_out * (lora_alpha / r)`

3. **Combine outputs:** `out = out + lora_delta.to(out.dtype)`
   - LoRA delta is computed in `train_dtype` (typically float32)
   - Cast back to input dtype for addition

4. **Add bias (if enabled):** `out = out + bias`

### Data Type Handling

The forward pass carefully manages data types to balance training stability and memory efficiency:

```mermaid
graph LR
    INPUT_DTYPE["Input x.dtype<br/>(e.g., float16)"]
    
    BASE_COMPUTE["Base Layer<br/>compute_dtype<br/>(float16/bfloat16)"]
    
    LORA_COMPUTE["LoRA Computation<br/>train_dtype<br/>(float32)"]
    
    CAST["Cast to input dtype<br/>.to(x.dtype)"]
    
    OUTPUT_DTYPE["Output dtype<br/>(matches input)"]
    
    INPUT_DTYPE --> BASE_COMPUTE
    INPUT_DTYPE --> LORA_COMPUTE
    BASE_COMPUTE --> CAST
    LORA_COMPUTE --> CAST
    CAST --> OUTPUT_DTYPE
```

**Diagram: Data Type Flow in Forward Pass**

- **Base layer:** Uses `compute_dtype` (typically float16 or bfloat16 for memory efficiency)
- **LoRA parameters:** Stored in `train_dtype` (typically float32 for training stability)
- **Output:** Cast back to input dtype to maintain consistency with model expectations

Sources: [hqq/core/peft.py:130-165]()

## Training Integration

### Freezing Base Model

When LoRA is added to a model, all parameters except the LoRA adapters are frozen:

**Implementation:** [hqq/core/peft.py:437-438]()

```python
for param in model.parameters():
    param.requires_grad = False
```

The LoRA parameters (`lora_A`, `lora_B`, and optionally `bias`) are created with `requires_grad=True`, making them the only trainable components.

### Trainable Parameter Count

For a single linear layer with dimensions `[in_features, out_features]` and LoRA rank `r`:

**Original Parameters:** `in_features × out_features`

**LoRA Parameters:** `in_features × r + r × out_features`

**Ratio:** For typical values (in_features=4096, out_features=4096, r=32):
- Original: 16,777,216 parameters
- LoRA: 262,144 parameters  
- Reduction: **98.4% fewer trainable parameters**

### Gradient Computation

During backpropagation:
- Gradients flow through the LoRA path: `∂L/∂lora_A` and `∂L/∂lora_B`
- No gradients computed for `linear_layer` weights (frozen)
- Memory savings: Only need to store optimizer states for ~1% of parameters

Sources: [hqq/core/peft.py:437-438](), [Readme.md:221-259]()

## PeftUtils API

The `PeftUtils` class provides high-level utilities for managing LoRA throughout the model lifecycle. This class operates on entire models, automatically discovering and patching linear layers.

### Class Methods Overview

```mermaid
graph TB
    MODEL["Model with HQQLinear layers"]
    
    ADD["PeftUtils.add_lora()<br/>Wraps layers with HQQLinearLoRA<br/>Freezes base parameters"]
    
    TRAIN["Training Loop<br/>(external)"]
    
    CAST["PeftUtils.cast_lora_weights()<br/>Convert LoRA to compute_dtype<br/>For faster inference"]
    
    SAVE_LORA["PeftUtils.save_lora_weights()<br/>Save only LoRA parameters<br/>Small checkpoint (~10-100MB)"]
    
    LOAD_LORA["PeftUtils.load_lora_weights()<br/>Load LoRA parameters<br/>Automatically calls add_lora if needed"]
    
    MERGE["PeftUtils.merge_lora()<br/>Merge LoRA into base weights<br/>Creates new quantized layer"]
    
    MODEL --> ADD
    ADD --> TRAIN
    TRAIN --> CAST
    TRAIN --> SAVE_LORA
    TRAIN --> MERGE
    
    SAVE_LORA --> LOAD_LORA
    LOAD_LORA --> TRAIN
```

**Diagram: PeftUtils Method Workflow**

Sources: [hqq/core/peft.py:414-555]()

### add_lora

Adds LoRA adapters to all linear layers matching the configuration keys.

**Signature:** `PeftUtils.add_lora(model, peft_config, base_class=None, verbose=True)`

**Parameters:**
- `model`: The quantized model to add LoRA to
- `peft_config`: Dictionary mapping layer tags to LoRA configurations
- `base_class`: Model-specific base class (e.g., `LlamaHQQ`), auto-detected if available
- `verbose`: Whether to print progress information

**Implementation:** [hqq/core/peft.py:427-449]()

**Process:**
1. Calls `base_class.setup_model(model)` to initialize model state
2. Freezes all model parameters: `param.requires_grad = False`
3. Patches linear layers using `patch_linear_add_peft` [hqq/core/peft.py:384-393]()
4. Auto-names modules for serialization
5. Stores `peft_config` on model for later reference

**Example:**
```python
from hqq.core.peft import PeftUtils

lora_config = {
    'self_attn.q_proj': {'r': 32, 'lora_alpha': 64, 'dropout': 0.05, 'train_dtype': torch.float32},
    'self_attn.k_proj': {'r': 32, 'lora_alpha': 64, 'dropout': 0.05, 'train_dtype': torch.float32},
}

PeftUtils.add_lora(model, lora_config)
```

Sources: [hqq/core/peft.py:427-449](), [Readme.md:224-239]()

### cast_lora_weights

Converts LoRA weights to a different dtype, typically to match `compute_dtype` for faster inference.

**Signature:** `PeftUtils.cast_lora_weights(model, dtype, base_class=None, verbose=True)`

**Implementation:** [hqq/core/peft.py:463-481]()

After training with `train_dtype=torch.float32`, calling `cast_lora_weights(model, torch.float16)` converts LoRA parameters to float16, reducing memory and improving inference speed without significant quality loss.

Sources: [hqq/core/peft.py:192-201](), [hqq/core/peft.py:463-481](), [Readme.md:246-248]()

### save_lora_weights

Saves only the LoRA adapter weights to a checkpoint file, producing small files (typically 10-100MB) compared to full model checkpoints.

**Signature:** `PeftUtils.save_lora_weights(model, filename, base_class=None, verbose=True)`

**Implementation:** [hqq/core/peft.py:483-515]()

**Saved Data Structure:**
```python
{
    'peft_config': dict,  # Original LoRA configuration
    'parameters': {
        'layer_name_1': {
            'lora_A': Tensor,
            'lora_B': Tensor,
            'scaling': float,
            'bias': Tensor or None
        },
        'layer_name_2': {...},
        ...
    }
}
```

The checkpoint includes both the configuration (for reconstructing LoRA modules) and the trained weights.

Sources: [hqq/core/peft.py:483-515](), [Readme.md:250-251]()

### load_lora_weights

Loads LoRA adapter weights from a checkpoint file. Automatically adds LoRA modules if they don't exist.

**Signature:** `PeftUtils.load_lora_weights(model, filename, base_class=None, verbose=True)`

**Implementation:** [hqq/core/peft.py:517-555]()

**Process:**
1. Loads checkpoint from file
2. If model doesn't have `peft_config` attribute (no LoRA modules), calls `add_lora` automatically
3. Loads weights into each LoRA module via `load_state_dict` [hqq/core/peft.py:211-224]()
4. Automatically casts weights to `compute_dtype`

**Version Compatibility:**
- **V0.2 format** (current): Includes `peft_config` and `parameters` keys
- **V0.1 format** (legacy): Only includes `parameters`, requires manual `add_lora` call

Sources: [hqq/core/peft.py:517-555](), [Readme.md:253-254]()

### merge_lora

Merges trained LoRA adapters back into the base quantized weights, producing a new quantized layer without LoRA overhead.

**Signature:** `PeftUtils.merge_lora(model, merge_lora_params, base_class=None, verbose=True)`

**Parameters:**
- `merge_lora_params`: Dictionary mapping layer tags to quantization configs for re-quantization

**Implementation:** [hqq/core/peft.py:451-461]()

**Per-Layer Merge Process:** [hqq/core/peft.py:167-190]()
1. Dequantize base weights: `W = linear_layer.dequantize()`
2. Compute LoRA contribution: `W_lora = (lora_A @ lora_B) * scaling`
3. Merge: `W_merged = W + W_lora.t()`
4. Re-quantize with new config: `new_layer = HQQLinear(None, quant_config); new_layer.quantize(W_merged)`

This produces a single quantized layer with merged weights, eliminating LoRA computation overhead during inference.

Sources: [hqq/core/peft.py:167-190](), [hqq/core/peft.py:451-461]()

## Serialization Format

### State Dict Structure

Each `HQQLinearLoRA` layer has a state dict containing its trainable parameters:

**Implementation:** [hqq/core/peft.py:203-209]()

```python
{
    'lora_A': Tensor,      # Shape: [in_features, r]
    'lora_B': Tensor,      # Shape: [r, out_features]
    'scaling': float or Tensor,  # lora_alpha / r
    'bias': Tensor or None       # Shape: [out_features]
}
```

### Global Checkpoint Format

When saving via `PeftUtils.save_lora_weights`, the checkpoint contains:

```python
{
    'peft_config': {
        'layer_tag_1': {...},  # LoRA config for this layer
        'layer_tag_2': {...},
        ...
    },
    'parameters': {
        'model.layer.0.self_attn.q_proj': {
            'lora_A': Tensor,
            'lora_B': Tensor,
            'scaling': float,
            'bias': Tensor
        },
        'model.layer.0.self_attn.k_proj': {...},
        ...
    }
}
```

The layer names are obtained via `autoname_modules` [hqq/core/peft.py:378-380](), which assigns each module a `name` attribute corresponding to its position in the model hierarchy.

Sources: [hqq/core/peft.py:203-209](), [hqq/core/peft.py:483-515]()

## LoRA Type Mapping

The system supports multiple LoRA implementations via the `lora_type` configuration parameter:

**Mapping Definition:** [hqq/core/peft.py:365-370]()

| lora_type | Class | Description |
|-----------|-------|-------------|
| `'default'` | `HQQLinearLoRA` | Standard LoRA implementation |
| `'lora_with_fakequant'` | `HQQLinearLoRAWithFakeQuant` | LoRA with fake quantization in forward pass |
| `'grouped_proj'` | `HQQLinearGroupedProj` | Experimental grouped projection approach |

The mapping is used by `patch_linear_add_peft` [hqq/core/peft.py:384-393]() to instantiate the appropriate class based on configuration.

Sources: [hqq/core/peft.py:365-393]()

## Integration with Base Classes

The `PeftUtils` methods require a `base_class` parameter that specifies the model architecture (e.g., `LlamaHQQ`, `MixtralHQQ`). This base class provides architecture-specific methods for layer patching.

### Required Base Class Methods

The base class must implement:

**Method:** `setup_model(model)`
- Initializes model state, typically sets `model.linear_tags`

**Method:** `patch_linearlayers(model, patch_fn, patch_params, verbose=True)`
- Iterates through linear layers and applies `patch_fn` to each
- Uses `linear_tags` to identify which layers to patch

### Automatic Detection

If `base_class=None`, the system attempts to auto-detect via `model.base_class` attribute:

**Implementation:** [hqq/core/peft.py:415-425]()

```python
base_class = getattr(model, "base_class", None)
assert base_class is not None, "You need to provide the base HQQ class..."
```

For unsupported architectures, `AutoHQQHFModel` can be used as a generic base class.

Sources: [hqq/core/peft.py:415-425](), [hqq/core/peft.py:431-449]()

## Layer Detection and Patching

The patching system uses a functional approach to modify layers in place:

### Patch Functions

**add_lora patch:** [hqq/core/peft.py:384-393]()
```python
def patch_linear_add_peft(layer, patch_params):
    if patch_params:  # If config provided for this layer
        lora_type = patch_params.get('lora_type', 'default')
        new_layer = _HQQ_LORA_MAPPING[lora_type](layer, patch_params)
    else:  # No config, leave layer unchanged
        new_layer = layer
    return new_layer
```

**merge_lora patch:** [hqq/core/peft.py:396-404]()
```python
def patch_linear_merge_peft(layer, patch_params):
    if patch_params:  # If quant_config provided
        new_layer = layer.merge_and_quantize(patch_params)
        del layer
        cleanup()
    else:
        new_layer = layer
    return new_layer
```

**cast patch:** [hqq/core/peft.py:407-410]()
```python
def patch_linear_cast_peft(layer, patch_params):
    if is_hqq_lora_layer(layer):
        layer.cast(patch_params)
    return layer
```

### Layer Type Detection

**Function:** `is_hqq_lora_layer(layer)` [hqq/core/peft.py:373-374]()

Checks if a layer is any type of HQQ LoRA layer by testing membership in `_HQQ_LORA_CLASSES`.

Sources: [hqq/core/peft.py:365-410]()

## Advanced Configuration

### Custom Initialization

Custom initial weights can be provided for LoRA matrices:

**Configuration:**
```python
peft_config = {
    'r': 32,
    'lora_alpha': 64,
    'lora_init': {
        'lora_A': custom_A_tensor,  # Shape: [in_features, r]
        'lora_B': custom_B_tensor,  # Shape: [r, out_features]
    }
}
```

**Implementation:** [hqq/core/peft.py:106-123]()

This is useful for:
- Transfer learning from another LoRA checkpoint
- Initializing with specific patterns
- Debugging and experimentation

### Trainable Bias

By default, bias parameters are frozen. To make them trainable:

**Configuration:**
```python
peft_config = {
    'r': 32,
    'lora_alpha': 64,
    'train_bias': True  # Makes bias trainable
}
```

**Implementation:** [hqq/core/peft.py:56-71]()

If the original layer has no bias but `train_bias=True`, a zero-initialized trainable bias is created.

### Dropout

Dropout is applied to the input before the LoRA projection:

**Configuration:**
```python
peft_config = {
    'r': 32,
    'lora_alpha': 64,
    'dropout': 0.05  # 5% dropout
}
```

**Implementation:** [hqq/core/peft.py:74-81]()

If `dropout=0.0` or not specified, an `nn.Identity` is used instead of `nn.Dropout`, eliminating any overhead.

Sources: [hqq/core/peft.py:56-127]()

## Memory and Performance

### Memory Footprint

For a model with `N` linear layer parameters and LoRA rank `r`:

**Base model (quantized):** ~`N × nbits / 8` bytes (e.g., 4-bit = N/2 bytes)

**LoRA parameters (float32):** ~`2 × N × r / max(in_features, out_features) × 4` bytes

**Example:** Llama-7B (7 billion parameters, r=32, float32 LoRA)
- Base 4-bit: ~3.5 GB
- LoRA: ~60 MB
- Total: ~3.56 GB (vs ~14 GB for float16 full fine-tuning)

### Training Performance

**Benefits:**
- Reduced optimizer memory (only LoRA parameters need optimizer states)
- Faster backward pass (fewer gradients to compute)
- Smaller checkpoints (only LoRA weights need saving)

**Overhead:**
- Additional matmul operations in forward pass: `x @ lora_A @ lora_B`
- Typically <5% slowdown compared to frozen model inference

### Inference Optimization

After training, LoRA can be optimized for inference:

1. **Cast to compute_dtype:** `PeftUtils.cast_lora_weights(model, dtype=torch.float16)`
   - Reduces memory by 50% (float32 → float16)
   - Minimal quality impact

2. **Merge into base:** `PeftUtils.merge_lora(model, quant_config)`
   - Eliminates LoRA computation overhead
   - Single quantized layer instead of layer + LoRA
   - Requires re-quantization

Sources: [Readme.md:221-259](), [hqq/core/peft.py:167-201]()

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/core/peft.py](hqq/core/peft.py)
- [hqq/utils/patching.py](hqq/utils/patching.py)

</details>



## Purpose and Scope

This page documents complete end-to-end workflows for fine-tuning quantized models using LoRA (Low-Rank Adaptation) and other PEFT techniques. It covers the entire lifecycle: adding LoRA adapters to quantized models, training, and post-training optimization strategies including merging, saving, and loading adapters.

For details on the underlying LoRA integration architecture and `HQQLinearLoRA` implementation, see [LoRA Integration](#7.1). For general quantization workflows without fine-tuning, see [Quantizing Models](#5.1).

---

## Training Lifecycle Overview

```mermaid
flowchart TB
    subgraph "Phase 1: Setup"
        QUANT_MODEL["Quantized Model<br/>HQQLinear layers"]
        PEFT_CONFIG["peft_config dict<br/>r, lora_alpha, dropout<br/>train_dtype, train_bias"]
        ADD_LORA["PeftUtils.add_lora()"]
    end
    
    subgraph "Phase 2: Training"
        FREEZE["Freeze base model<br/>Only LoRA params trainable"]
        TRAIN_LOOP["PyTorch Training Loop<br/>Forward → Loss → Backward<br/>Update lora_A, lora_B"]
        OPTIM["Optimizer updates<br/>AdamW, SGD, etc."]
    end
    
    subgraph "Phase 3: Post-Training Options"
        OPTION_A["Option A: Save LoRA Only<br/>PeftUtils.save_lora_weights()"]
        OPTION_B["Option B: Merge & Requantize<br/>PeftUtils.merge_lora()"]
        OPTION_C["Option C: Merge Zeros<br/>patch_merge_zeros_with_lora()"]
        OPTION_D["Option D: Cast dtype<br/>PeftUtils.cast_lora_weights()"]
    end
    
    subgraph "Phase 4: Deployment"
        LOAD_LORA["Load LoRA weights<br/>PeftUtils.load_lora_weights()"]
        INFERENCE_OPT["prepare_for_inference()<br/>allow_merge parameter"]
        DEPLOY["Production Inference"]
    end
    
    QUANT_MODEL --> ADD_LORA
    PEFT_CONFIG --> ADD_LORA
    ADD_LORA --> FREEZE
    FREEZE --> TRAIN_LOOP
    TRAIN_LOOP --> OPTIM
    OPTIM -->|iterate| TRAIN_LOOP
    
    OPTIM --> OPTION_A
    OPTIM --> OPTION_B
    OPTIM --> OPTION_C
    OPTIM --> OPTION_D
    
    OPTION_A --> LOAD_LORA
    OPTION_B --> INFERENCE_OPT
    OPTION_C --> INFERENCE_OPT
    OPTION_D --> LOAD_LORA
    
    LOAD_LORA --> INFERENCE_OPT
    INFERENCE_OPT --> DEPLOY
```

**Sources:** [hqq/core/peft.py:414-555](), [hqq/utils/patching.py:129-178](), [hqq/utils/patching.py:193-257]()

---

## Workflow 1: Standard Training with LoRA Adapters

### Step 1: Add LoRA to Quantized Model

The `PeftUtils.add_lora()` method wraps quantized `HQQLinear` layers with `HQQLinearLoRA` modules.

```python
from hqq.core.peft import PeftUtils

# Configure LoRA parameters
peft_config = {
    'r': 16,                    # LoRA rank
    'lora_alpha': 32,           # Scaling factor
    'dropout': 0.05,            # Dropout probability
    'train_dtype': torch.float32,  # Training precision
    'train_bias': True          # Train bias terms
}

# Add LoRA adapters to model
PeftUtils.add_lora(
    model=model,
    peft_config=peft_config,
    base_class=None,  # Auto-detected from model.base_class
    verbose=True
)
```

**Key Operations:**
- Freezes all base model parameters (`param.requires_grad = False`)
- Patches linear layers using `base_class.patch_linearlayers()`
- Creates trainable `lora_A` (in_features × r) and `lora_B` (r × out_features) matrices
- Assigns module names via `autoname_modules()`
- Stores `peft_config` in `model.peft_config`

**Sources:** [hqq/core/peft.py:427-449]()

### Step 2: Training Loop

Standard PyTorch training with the modified model. Only LoRA parameters receive gradients.

```python
import torch
from torch.optim import AdamW

# Setup optimizer - only LoRA params are trainable
optimizer = AdamW(model.parameters(), lr=1e-4)

# Training loop
for batch in dataloader:
    optimizer.zero_grad()
    
    # Forward pass - combines base + LoRA
    outputs = model(batch['input_ids'])
    loss = criterion(outputs, batch['labels'])
    
    # Backward - gradients only for lora_A, lora_B
    loss.backward()
    optimizer.step()
```

**Memory Efficiency:** Only 0.1-1% of parameters are trainable, significantly reducing memory requirements compared to full fine-tuning.

**Sources:** [hqq/core/peft.py:141-165]()

### Step 3: Save LoRA Weights

Save only the trained LoRA adapters as a small checkpoint file.

```python
# Save LoRA weights only (typically 10-100 MB)
PeftUtils.save_lora_weights(
    model=model,
    filename='lora_weights.pt',
    base_class=None,
    verbose=True
)
```

**Saved Structure:**
```python
{
    'peft_config': {
        'r': 16,
        'lora_alpha': 32,
        'dropout': 0.05,
        # ... other config
    },
    'parameters': {
        'model.layers.0.self_attn.q_proj': {
            'lora_A': tensor(...),
            'lora_B': tensor(...),
            'scaling': 2.0,
            'bias': tensor(...)
        },
        # ... other layers
    }
}
```

**Sources:** [hqq/core/peft.py:483-515]()

### Step 4: Load LoRA Weights

Load saved LoRA adapters for inference or continued training.

```python
# Load base quantized model
model = AutoHQQHFModel.from_quantized(model_path)

# Load LoRA weights
PeftUtils.load_lora_weights(
    model=model,
    filename='lora_weights.pt',
    base_class=None,
    verbose=True
)
```

**Automatic LoRA Creation:** If loading v0.2 format (includes `peft_config`), automatically creates LoRA modules if they don't exist via `PeftUtils.add_lora()`.

**Sources:** [hqq/core/peft.py:517-555]()

---

## Workflow 2: Merge and Re-quantize

This workflow merges trained LoRA weights back into the base model and re-quantizes to create a single-layer inference model.

```mermaid
flowchart LR
    subgraph "Input"
        LORA_MODEL["HQQLinearLoRA<br/>frozen W_q + trainable LoRA"]
    end
    
    subgraph "Merge Process"
        DEQUANT["Dequantize base weights<br/>W = linear_layer.forward(I)"]
        MERGE["Merge LoRA delta<br/>W += (lora_A @ lora_B) * scaling"]
        REQUANT["Re-quantize merged weights<br/>new_hqq_layer.quantize(W)"]
    end
    
    subgraph "Output"
        NEW_HQQ["New HQQLinear<br/>Single quantized layer<br/>No LoRA overhead"]
    end
    
    LORA_MODEL --> DEQUANT
    DEQUANT --> MERGE
    MERGE --> REQUANT
    REQUANT --> NEW_HQQ
```

**Sources:** [hqq/core/peft.py:167-190](), [hqq/core/peft.py:452-461]()

### Merging Process

```python
# Define merge parameters (quantization config for merged weights)
merge_config = {
    'nbits': 4,
    'group_size': 64,
    'quant_zero': True,
    'quant_scale': False,
    'axis': 1
}

# Merge LoRA into base weights and re-quantize
PeftUtils.merge_lora(
    model=model,
    merge_lora_params=merge_config,
    base_class=None,
    verbose=True
)
```

**Per-Layer Merge:** The method calls `patch_linear_merge_peft()` on each `HQQLinearLoRA` layer, which invokes `layer.merge_and_quantize()`.

**Internal Operations ([hqq/core/peft.py:167-190]()):**
1. Dequantize base weights: `W = linear_layer(torch.eye(...)).t()`
2. Compute LoRA delta: `delta = (lora_A @ lora_B) * scaling`
3. Merge: `W += delta`
4. Create new `HQQLinear` layer
5. Quantize merged weights: `new_hqq_layer.quantize(W, **quant_config)`

**Trade-offs:**
- **Pros:** Single layer, no LoRA overhead during inference, simpler deployment
- **Cons:** Slight accuracy loss from re-quantization, larger checkpoint size

**Sources:** [hqq/core/peft.py:396-404](), [hqq/core/peft.py:452-461]()

---

## Workflow 3: Merge Zeros Optimization

A specialized optimization for symmetric quantization (`axis=1`, `group_size=None`) that merges quantization zero-points into LoRA weights for more efficient inference.

### Configuration Matrix

| Parameter | Required Value | Reason |
|-----------|---------------|---------|
| `axis` | 1 | Zero-point structure must be per-column |
| `group_size` | `None` | Per-tensor quantization required |
| Quantization | Symmetric | Zero-point merging only valid for symmetric |

**Sources:** [hqq/utils/patching.py:193-257]()

### Applying Zero Merge

```python
from hqq.utils.patching import patch_linearlayers, patch_merge_zeros_with_lora

# Apply zero merge optimization
patch_linearlayers(
    model,
    patch_merge_zeros_with_lora,
    patch_params={'z_shift': 8, 'keep_lora': False},
    verbose=True
)
```

**Parameters:**
- `z_shift`: Quantization offset (typically 8 for 4-bit symmetric)
- `keep_lora`: If `False`, merges zeros into LoRA matrices; if `True`, stores as separate parameter

**Sources:** [hqq/utils/patching.py:193-257]()

### Mathematical Operation

```mermaid
flowchart TB
    subgraph "Standard Quantization"
        STD_FORWARD["y = (W_q * scale + zero) @ x + lora_delta"]
    end
    
    subgraph "After Zero Merge"
        ZERO_TO_U["u = scale * (-zero + z_shift)"]
        MERGE_INTO_LORA["Append u to LoRA_B<br/>Append ones to LoRA_A"]
        NEW_FORWARD["y = (W_q - z_shift) * scale @ x + lora_delta"]
    end
    
    STD_FORWARD --> ZERO_TO_U
    ZERO_TO_U --> MERGE_INTO_LORA
    MERGE_INTO_LORA --> NEW_FORWARD
```

**Implementation Details ([hqq/utils/patching.py:193-257]()):**

1. **Compute zero offset:** `u = scale * (-zero + z_shift)`
2. **Expand LoRA matrices:**
   - `lora_A = concat(lora_A, ones)` - Append column of ones
   - `lora_B = concat(lora_B, u)` - Append zero offset row
3. **Update quantization:** Set `meta['zero'] = 0.0` (zeros absorbed)
4. **Modified forward:** `out = (W_q - z_shift) * scale @ x`

**Performance Benefit:** Eliminates explicit zero-point addition in forward pass, reducing computational overhead.

**Sources:** [hqq/utils/patching.py:193-257]()

### Integration with prepare_for_inference

The zero merge can be automatically applied during inference preparation:

```python
from hqq.utils.patching import prepare_for_inference

prepare_for_inference(
    model,
    allow_merge=True,  # Enable zero merge for compatible layers
    backend='torchao_int4',
    verbose=True
)
```

**Note:** `allow_merge=True` only applies to layers matching the configuration requirements. Incompatible layers are skipped with a warning.

**Sources:** [hqq/utils/patching.py:129-178]()

---

## Configuration Options

### peft_config Dictionary

Complete specification of LoRA configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `r` | int | Required | LoRA rank (typically 8-64) |
| `lora_alpha` | int | Required | Scaling factor (typically 16-32) |
| `dropout` | float | 0.0 | Dropout probability for LoRA path |
| `train_dtype` | torch.dtype | `torch.float` | Training precision (float32/bfloat16) |
| `train_bias` | bool | False | Whether to train bias parameters |
| `lora_init` | dict | None | Custom initialization for lora_A/lora_B |
| `lora_type` | str | "default" | LoRA variant: "default", "lora_with_fakequant", "grouped_proj" |

**Sources:** [hqq/core/peft.py:32-128]()

### Default Initialization

When `lora_init` is not provided ([hqq/core/peft.py:125-127]()):
- `lora_A`: Kaiming uniform initialization (`nn.init.kaiming_uniform_`)
- `lora_B`: Zero initialization (`nn.init.zeros_`)

This follows the original LoRA paper convention where the LoRA path initially adds zero to the base model output.

### Per-Layer Configuration

Different LoRA ranks can be applied to different layer types:

```python
# Example: Different ranks for attention vs MLP
peft_config = {
    'self_attn.q_proj': {'r': 32, 'lora_alpha': 64},
    'self_attn.k_proj': {'r': 32, 'lora_alpha': 64},
    'self_attn.v_proj': {'r': 32, 'lora_alpha': 64},
    'self_attn.o_proj': {'r': 32, 'lora_alpha': 64},
    'mlp.gate_proj': {'r': 16, 'lora_alpha': 32},
    'mlp.up_proj': {'r': 16, 'lora_alpha': 32},
    'mlp.down_proj': {'r': 16, 'lora_alpha': 32},
    # Common parameters
    'dropout': 0.05,
    'train_dtype': torch.bfloat16,
}
```

**Sources:** [hqq/core/peft.py:427-449]()

---

## Advanced Features

### Casting LoRA Weights

After training, cast LoRA weights to inference dtype for faster computation:

```python
# Cast LoRA weights to float16 for inference
PeftUtils.cast_lora_weights(
    model=model,
    dtype=torch.float16,
    base_class=None,
    verbose=True
)
```

**Affected Parameters:**
- `lora_A.data`
- `lora_B.data`
- `bias.data` (if trainable)
- `scaling` (if it's a tensor)

**Sources:** [hqq/core/peft.py:463-481](), [hqq/core/peft.py:192-201]()

### Multi-GPU Training with FSDP

HQQ supports Fully Sharded Data Parallel (FSDP) training for large models:

```python
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP

# Wrap model with FSDP after adding LoRA
model = FSDP(model, ...)

# Training proceeds normally
```

**Reference Implementation:** See Answer.AI's `fsdp_qlora` for complete FSDP + QLoRA setup.

**Sources:** Diagram 6 from architecture overview

### State Management

#### Saving State

```python
# Option 1: Save complete model state
torch.save(model.state_dict(), 'full_state.pt')

# Option 2: Save only LoRA weights (recommended)
PeftUtils.save_lora_weights(model, 'lora_only.pt')
```

#### Loading State

```python
# Load base quantized model
model = AutoHQQHFModel.from_quantized('model_dir')

# Add LoRA structure
PeftUtils.add_lora(model, peft_config)

# Load trained weights
PeftUtils.load_lora_weights(model, 'lora_only.pt')
```

**Version Compatibility:**
- **v0.2 format:** Includes `peft_config` and `parameters` - automatically creates LoRA modules
- **v0.1 format:** Only includes `parameters` - requires manual `add_lora()` call first

**Sources:** [hqq/core/peft.py:517-555]()

---

## Complete Example Workflow

```mermaid
sequenceDiagram
    participant User
    participant Model as Quantized Model
    participant PeftUtils
    participant Trainer as Training Loop
    participant Storage

    User->>Model: Load quantized model
    User->>PeftUtils: add_lora(model, peft_config)
    PeftUtils->>Model: Wrap HQQLinear → HQQLinearLoRA
    PeftUtils->>Model: Freeze base params
    
    User->>Trainer: Start training
    loop Training Epochs
        Trainer->>Model: forward(x)
        Model-->>Trainer: output
        Trainer->>Trainer: compute loss
        Trainer->>Model: backward()
        Note over Model: Gradients only for<br/>lora_A, lora_B, bias
        Trainer->>Trainer: optimizer.step()
    end
    
    alt Save LoRA Only
        User->>PeftUtils: save_lora_weights(model, 'lora.pt')
        PeftUtils->>Storage: Save lora_A, lora_B (10-100MB)
    else Merge and Requantize
        User->>PeftUtils: merge_lora(model, merge_config)
        PeftUtils->>Model: Dequantize + merge + requantize
    else Apply Zero Merge
        User->>PeftUtils: patch_merge_zeros_with_lora(model)
        PeftUtils->>Model: Merge zeros into LoRA
    end
    
    User->>Model: prepare_for_inference(backend='torchao_int4')
    User->>Model: Run inference
```

**Sources:** [hqq/core/peft.py:414-555](), [hqq/utils/patching.py:129-178](), [hqq/utils/patching.py:193-257]()

---

## Inference Optimization

After training, optimize the model for production inference:

```python
from hqq.utils.patching import prepare_for_inference

# Optimize with zero merge (if compatible)
prepare_for_inference(
    model,
    allow_merge=True,
    backend='torchao_int4',
    verbose=True
)
```

**Optimization Steps Applied:**
1. Add quantization config to layers ([hqq/utils/patching.py:135]())
2. Patch HQQ layers for optimized inference ([hqq/utils/patching.py:136]())
3. Patch LoRA layers for optimized inference ([hqq/utils/patching.py:137]())
4. Convert to selected backend (TorchAO, BitBlas, GemLite) ([hqq/utils/patching.py:140-162]())
5. Optionally merge zeros with LoRA ([hqq/utils/patching.py:164-170]())
6. Add dummy weight parameters for compatibility ([hqq/utils/patching.py:172-176]())

For detailed backend selection and compilation options, see [Backend Selection with prepare_for_inference](#6.1) and [Compilation and CUDA Graphs](#6.2).

**Sources:** [hqq/utils/patching.py:129-178]()

---

# Page: Backend Reference

# Backend Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



This document provides comprehensive technical documentation of all available inference backends in HQQ, including their implementation details, constraints, hardware requirements, and performance characteristics. For information about how to use these backends in practice, see [Backend Selection with prepare_for_inference](#6.1). For the core quantization system that these backends operate on, see [Core Quantization System](#3).

## Overview of Backend System

HQQ supports multiple inference backends that provide different trade-offs between compatibility, performance, and hardware requirements. The backend system is designed with two tiers:

**Native Backends**: Always available, work with any quantization configuration, implemented in pure PyTorch or with HQQ's custom CUDA kernels. These backends prioritize compatibility and ease of use.

**Optimized Backends**: Conditionally available based on hardware and quantization configuration, implemented using specialized libraries and fused kernels. These backends prioritize maximum inference throughput but have strict constraints.

The backend architecture enables transparent switching between implementations while maintaining the same `HQQLinear` interface. When an optimized backend's constraints are not met, the system automatically falls back to native backends with a warning message.

Sources: [hqq/core/quantize.py:269-286](), [Readme.md:129-156]()

## Backend Architecture and Enumeration

```mermaid
graph TB
    subgraph "Backend Enumeration"
        ENUM["HQQBackend Enum<br/>(quantize.py:269-286)"]
        
        PYTORCH["PYTORCH<br/>forward_pytorch_backprop"]
        PYTORCH_COMPILE["PYTORCH_COMPILE<br/>forward_pytorch_backprop_compile"]
        ATEN["ATEN<br/>forward_aten_backprop"]
    end
    
    subgraph "HQQLinear Layer"
        HQQLINEAR["HQQLinear<br/>(quantize.py:387)"]
        SET_BACKEND["set_backend(backend)<br/>(quantize.py:498-512)"]
        FORWARD["forward attribute<br/>dynamically set"]
    end
    
    subgraph "Forward Implementations"
        FWD_PY["forward_pytorch_backprop<br/>(quantize.py:888-889)"]
        FWD_PY_COMPILE["forward_pytorch_backprop_compile<br/>(quantize.py:891-892)"]
        FWD_ATEN["forward_aten_backprop<br/>(quantize.py:1051-1052)"]
    end
    
    subgraph "External Patching"
        PREPARE["prepare_for_inference<br/>utils/patching.py"]
        PATCH_TORCHAO["patch_hqq_to_aoint4"]
        PATCH_BITBLAS["patch_hqq_to_bitblas"]
        PATCH_GEMLITE["patch_hqq_to_gemlite"]
    end
    
    ENUM --> PYTORCH
    ENUM --> PYTORCH_COMPILE
    ENUM --> ATEN
    
    HQQLINEAR --> SET_BACKEND
    SET_BACKEND --> FORWARD
    
    PYTORCH --> FWD_PY
    PYTORCH_COMPILE --> FWD_PY_COMPILE
    ATEN --> FWD_ATEN
    
    FORWARD -.->|"runtime dispatch"| FWD_PY
    FORWARD -.->|"runtime dispatch"| FWD_PY_COMPILE
    FORWARD -.->|"runtime dispatch"| FWD_ATEN
    
    PREPARE --> PATCH_TORCHAO
    PREPARE --> PATCH_BITBLAS
    PREPARE --> PATCH_GEMLITE
    
    PATCH_TORCHAO -.->|"replaces"| HQQLINEAR
    PATCH_BITBLAS -.->|"replaces"| HQQLINEAR
    PATCH_GEMLITE -.->|"replaces"| HQQLINEAR
```

The `HQQBackend` enum defines backend identifiers that map directly to forward method names in the `HQQLinear` class. The `set_backend()` class method dynamically assigns the appropriate forward method to the `forward` attribute, enabling zero-overhead backend switching at the class level.

Native backends are set via `HQQLinear.set_backend()` and affect all instances. Optimized backends are enabled via `prepare_for_inference()`, which replaces `HQQLinear` layers with specialized implementations from external libraries.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512](), [Readme.md:131-156]()

## Native Backend Implementations

### PYTORCH Backend

The default backend using pure PyTorch operations with gradient support for fine-tuning.

**Implementation**: [hqq/core/quantize.py:888-889]()

```python
def forward_pytorch_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul, self.bias)
```

**Characteristics**:
- **Compatibility**: Works with any quantization configuration (nbits: 1-8, axis: 0 or 1, any group_size)
- **Performance**: Slowest of all backends but most flexible
- **Memory**: No caching, lower memory usage during training
- **Gradient Support**: Full backward pass support via custom autograd function
- **Hardware**: CPU and GPU compatible

The backend uses `HQQMatmulNoCacheMul` autograd function [322-352]() which dequantizes weights on-the-fly without caching, reducing memory usage at the cost of repeated dequantization operations.

Sources: [hqq/core/quantize.py:288-352](), [hqq/core/quantize.py:888-889]()

### PYTORCH_COMPILE Backend

PyTorch backend with `torch.compile` optimization for improved performance.

**Implementation**: [hqq/core/quantize.py:891-892]()

```python
def forward_pytorch_backprop_compile(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul_compile, self.bias)
```

**Characteristics**:
- **Compatibility**: Works with any quantization configuration
- **Performance**: ~2-3x faster than PYTORCH backend after compilation warmup
- **Requirements**: PyTorch 2.0+ with `torch.compile` support
- **Compilation**: First invocation compiles the dequantization + matmul operation
- **Best For**: Inference and training when axis=0 quantization is needed

The `matmul_compile` method [884-886]() applies `@torch.compile()` decorator to the matmul operation, enabling TorchInductor optimizations.

Sources: [hqq/core/quantize.py:884-886](), [hqq/core/quantize.py:891-892]()

### ATEN Backend

Custom CUDA kernel backend for high-performance axis=0 quantization.

**Implementation**: [hqq/core/quantize.py:1043-1052]()

```python
def forward_aten_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheDeq.apply(x, self.dequantize_aten, self.bias)
```

**Characteristics**:
- **Compatibility**: **axis=0 ONLY**, any nbits, any group_size
- **Performance**: ~2-4x faster than PYTORCH_COMPILE for axis=0
- **Requirements**: CUDA build, GPU runtime only
- **Installation**: Requires building with `pip install hqq` (automatic CUDA kernel compilation)
- **Quality**: axis=0 typically provides better quantization quality than axis=1

**CUDA Kernel Implementation**:

The ATEN backend uses a custom operator registered via `torch.library.custom_op` [257-263]():

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(W_q: Tensor, scale: Tensor, zero: Tensor, 
                        N: int, K: int, group_size: int, nbits: int, 
                        axis: int, packing: str) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, nbits, axis, packing)
```

The actual kernel is implemented in `hqq_aten_cuda_kernel.cu` and performs fused unpacking + dequantization in a single CUDA kernel, significantly reducing memory bandwidth requirements.

**Dequantization Process**: [908-976]()

The `dequantize_aten()` method handles:
1. Unpacking zero_scale tensors from pinned CPU memory if meta-data offloading is enabled
2. Dequantizing quantized scale/zero parameters if they exist
3. Calling the CUDA kernel for final weight dequantization
4. Cleanup of temporary tensors

**Backend Availability Check**: [252-267]()

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

Sources: [hqq/core/quantize.py:252-267](), [hqq/core/quantize.py:257-263](), [hqq/core/quantize.py:908-976](), [hqq/core/quantize.py:1043-1052](), [Readme.md:135-137]()

## Backend Constraints Matrix

| Backend | nbits | axis | group_size | compute_dtype | Hardware | Availability |
|---------|-------|------|------------|---------------|----------|--------------|
| **PYTORCH** | 1-8 | 0, 1 | Any | Any | CPU/GPU | Always |
| **PYTORCH_COMPILE** | 1-8 | 0, 1 | Any | Any | GPU | PyTorch 2.0+ |
| **ATEN** | 1-8 | **0 only** | Any | Any | GPU | CUDA build required |
| **TorchAO** | **4 only** | **1 only** | None, 32, 64, 128, 256 | bfloat16 | Ada GPUs (4090) | External library |
| **BitBlas** | 1, 2, **4** | **1 only** | None, 128 | float16 | 3090/4090 | External library |
| **GemLite** | 1, 2, 4, 8 | **1 only** | Flexible | float16 | Modern GPUs | External library |
| **Marlin** | Pre-quantized | **1 only** | Specific format | - | Ampere+ | External library |

**Key Constraint**: Optimized backends (TorchAO, BitBlas, GemLite, Marlin) **require axis=1** quantization. Native backends are needed when axis=0 is required for better quality.

Sources: [Readme.md:129-156](), [hqq/core/quantize.py:498-512]()

## Backend Selection and Fallback Logic

```mermaid
flowchart TD
    START["Model Quantization<br/>HQQLinear layers created"]
    
    NATIVE_SET{"Native Backend<br/>Selection"}
    
    OPT_PREP["prepare_for_inference<br/>backend parameter"]
    
    VALIDATE{"Configuration<br/>Validation"}
    
    PYTORCH["PYTORCH Backend<br/>Default, always works"]
    PYTORCH_COMPILE["PYTORCH_COMPILE<br/>torch.compile enabled"]
    ATEN["ATEN Backend<br/>axis=0 only"]
    
    CHECK_TORCHAO{"TorchAO Constraints<br/>nbits=4, axis=1<br/>bfloat16, group_size valid"}
    CHECK_BITBLAS{"BitBlas Constraints<br/>nbits=1/2/4, axis=1<br/>float16, group_size valid"}
    CHECK_GEMLITE{"GemLite Constraints<br/>nbits=1-8, axis=1<br/>float16"}
    
    APPLY_TORCHAO["Apply TorchAO<br/>patch_hqq_to_aoint4"]
    APPLY_BITBLAS["Apply BitBlas<br/>patch_hqq_to_bitblas"]
    APPLY_GEMLITE["Apply GemLite<br/>patch_hqq_to_gemlite"]
    
    FALLBACK["Fallback to Native<br/>Warning message printed"]
    
    DONE["Ready for Inference"]
    
    START --> NATIVE_SET
    
    NATIVE_SET -->|"HQQLinear.set_backend"| PYTORCH
    NATIVE_SET -->|"HQQLinear.set_backend"| PYTORCH_COMPILE
    NATIVE_SET -->|"HQQLinear.set_backend"| ATEN
    
    START --> OPT_PREP
    OPT_PREP --> VALIDATE
    
    VALIDATE -->|"backend='torchao_int4'"| CHECK_TORCHAO
    VALIDATE -->|"backend='bitblas'"| CHECK_BITBLAS
    VALIDATE -->|"backend='gemlite'"| CHECK_GEMLITE
    
    CHECK_TORCHAO -->|"Valid"| APPLY_TORCHAO
    CHECK_TORCHAO -->|"Invalid"| FALLBACK
    
    CHECK_BITBLAS -->|"Valid"| APPLY_BITBLAS
    CHECK_BITBLAS -->|"Invalid"| FALLBACK
    
    CHECK_GEMLITE -->|"Valid"| APPLY_GEMLITE
    CHECK_GEMLITE -->|"Invalid"| FALLBACK
    
    PYTORCH --> DONE
    PYTORCH_COMPILE --> DONE
    ATEN --> DONE
    APPLY_TORCHAO --> DONE
    APPLY_BITBLAS --> DONE
    APPLY_GEMLITE --> DONE
    FALLBACK --> DONE
```

**Native Backend Selection** [498-512]():

```python
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # With torch.compile
HQQLinear.set_backend(HQQBackend.ATEN)             # CUDA kernel (axis=0 only)
```

Setting a backend that doesn't meet requirements (e.g., ATEN with axis=1) prints a warning but doesn't fail. The incompatible configuration simply won't execute correctly.

**Optimized Backend Selection** (see [Backend Selection with prepare_for_inference](#6.1)):

```python
from hqq.utils.patching import prepare_for_inference

prepare_for_inference(model, backend="torchao_int4")  # TorchAO
prepare_for_inference(model, backend="bitblas")       # BitBlas
prepare_for_inference(model, backend="gemlite")       # GemLite
```

The `prepare_for_inference()` function validates constraints for each layer and either applies the optimization or falls back to the native backend with a warning message.

Sources: [hqq/core/quantize.py:498-512](), [Readme.md:140-156]()

## Performance Characteristics

### Benchmark Results

Measured on Llama-3-8B model with 4-bit quantization on RTX 4090 GPU:

| Backend | Tokens/sec | Memory (GB) | Compilation Time | Notes |
|---------|-----------|-------------|------------------|-------|
| PYTORCH | ~50-70 | 4.5 | None | Baseline, always works |
| PYTORCH_COMPILE | ~90-110 | 4.5 | 30-60s | First run compiles |
| ATEN (axis=0) | ~100-120 | 4.5 | None | Better quality, axis=0 only |
| TorchAO (axis=1) | **~158** | 4.2 | None | Best for 4-bit, batch<4 |
| BitBlas (axis=1) | ~140-150 | 4.3 | Kernel compilation | Good for 4/2-bit |
| GemLite (axis=1) | ~150-170 | 4.2 | None | Most flexible optimized |

### Backend Selection Decision Tree

**For Maximum Quality**:
- Use **axis=0** quantization
- Select **ATEN** backend if on GPU with CUDA build
- Fallback to **PYTORCH_COMPILE** if ATEN unavailable

**For Maximum Speed**:
- Use **axis=1** quantization with constraints:
  - **nbits=4, group_size=64** → TorchAO or GemLite
  - **nbits=2** → BitBlas or GemLite
  - **nbits=1, 8** → GemLite only
- Ensure compute_dtype and hardware meet backend requirements

**For Maximum Compatibility**:
- Use **PYTORCH** or **PYTORCH_COMPILE** backends
- Works with any configuration
- Moderate performance

**For Training/Fine-tuning**:
- Use native backends only (PYTORCH, PYTORCH_COMPILE, ATEN)
- Optimized backends don't support gradient computation
- See [PEFT and Fine-Tuning](#7) for LoRA integration

Sources: [Readme.md:24-31](), [Readme.md:153]()

## Backend Implementation Details

### Dequantization Strategies

**Native Backends** [184-199]():

All native backends use `Quantizer.dequantize()` which performs:
1. Bit unpacking if `view_as_float=False`
2. View conversion if `view_as_float=True`
3. Dequantization: `W_r = (W_q - zero) * scale`
4. Reshape to original tensor shape

**ATEN Backend** [908-976]():

Uses custom CUDA operator `hqq::hqq_aten_dequantize` that fuses:
1. Bit unpacking
2. Dequantization arithmetic
3. No intermediate allocations

Achieves ~2x speedup for axis=0 by reducing memory bandwidth.

**Optimized Backends**:

Each optimized backend (TorchAO, BitBlas, GemLite) implements its own fused kernel that combines dequantization with matrix multiplication in a single operation. These kernels are highly optimized for specific bit widths and GPU architectures.

Sources: [hqq/core/quantize.py:184-199](), [hqq/core/quantize.py:908-976]()

### Gradient Support

**Training-Compatible Backends**:

Native backends implement custom autograd functions to support gradient computation:

- `HQQMatmulNoCacheMul` [322-352](): Used by PYTORCH and PYTORCH_COMPILE backends, supports backward pass through input
- `HQQMatmulNoCacheDeq` [289-319](): Used by ATEN backend, caches nothing during forward pass
- `HQQMatmulCachedDeq` [356-381](): Alternative that caches dequantized weights (not default due to memory)

**Gradient Flow**: Gradients flow only through the input tensor `x`, not through quantized weights. This enables fine-tuning with frozen quantized base weights and trainable adapters (e.g., LoRA).

**Optimized Backends**: Do not implement gradient computation. Cannot be used during training or fine-tuning.

Sources: [hqq/core/quantize.py:289-381]()

## Backend Availability Detection

```mermaid
graph TB
    subgraph "Native Backend Detection"
        CHECK_CUDA["Check CUDA Build<br/>import hqq_aten"]
        CUDA_YES["hqq_aten_is_available = True<br/>ATEN backend enabled"]
        CUDA_NO["hqq_aten_is_available = False<br/>ATEN unavailable"]
    end
    
    subgraph "Optimized Backend Detection"
        IMPORT_TORCHAO["Try import torchao"]
        IMPORT_BITBLAS["Try import bitblas"]
        IMPORT_GEMLITE["Try import gemlite"]
        
        TORCHAO_YES["TorchAO available<br/>patch_hqq_to_aoint4"]
        TORCHAO_NO["TorchAO unavailable<br/>Fallback"]
        
        BITBLAS_YES["BitBlas available<br/>patch_hqq_to_bitblas"]
        BITBLAS_NO["BitBlas unavailable<br/>Fallback"]
        
        GEMLITE_YES["GemLite available<br/>patch_hqq_to_gemlite"]
        GEMLITE_NO["GemLite unavailable<br/>Fallback"]
    end
    
    CHECK_CUDA -->|"Success"| CUDA_YES
    CHECK_CUDA -->|"Exception"| CUDA_NO
    
    IMPORT_TORCHAO -->|"Success"| TORCHAO_YES
    IMPORT_TORCHAO -->|"ImportError"| TORCHAO_NO
    
    IMPORT_BITBLAS -->|"Success"| BITBLAS_YES
    IMPORT_BITBLAS -->|"ImportError"| BITBLAS_NO
    
    IMPORT_GEMLITE -->|"Success"| GEMLITE_YES
    IMPORT_GEMLITE -->|"ImportError"| GEMLITE_NO
```

**ATEN Backend Detection** [252-267]():

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

The `hqq_aten` library is automatically built during `pip install hqq` if CUDA is available and `DISABLE_CUDA=1` environment variable is not set.

**Warning Messages** [500-510]():

When setting ATEN backend, a warning is printed if it's unavailable or if the user should be aware of axis=0 requirement:

```python
if "aten" in backend.value and PRINT_ATEN_WARNING:
    if hqq_aten_is_available is False:
        print(colored("ATEN/CUDA backend not availabe. Make sure you install the hqq_aten library.", "yellow"))
        return
    print(colored("Warning: the ATEN/CUDA backend only supports axis=0 and GPU runtime.", "yellow"))
```

**Optimized Backend Detection**: Handled by `prepare_for_inference()` in [hqq/utils/patching.py](). If an optimized backend's library is not installed, the function catches the import error and falls back to native backends.

Sources: [hqq/core/quantize.py:252-267](), [hqq/core/quantize.py:498-512](), [Readme.md:49-50]()

## Backend-Specific Configuration Requirements

### TorchAO Backend

**Strict Requirements**:
- `nbits = 4` (exactly)
- `axis = 1` (required)
- `compute_dtype = torch.bfloat16` (required)
- `group_size` ∈ {None, 32, 64, 128, 256}
- Hardware: Ada architecture GPUs (e.g., RTX 4090)

**Optimal Configuration**:
```python
quant_config = BaseQuantizeConfig(
    nbits=4, 
    group_size=64, 
    axis=1,
    view_as_float=True
)
# Then during inference:
prepare_for_inference(model, backend="torchao_int4")
```

**Backend Operation**: Uses `torch.ops.aten._weight_int4pack_mm` for fused int4 weight packing and matrix multiplication.

### BitBlas Backend

**Requirements**:
- `nbits` ∈ {1, 2, 4}
- `axis = 1` (required)
- `compute_dtype = torch.float16` (required)
- `group_size` ∈ {None, 128}
- Hardware: RTX 3090 or RTX 4090 recommended

**Note**: BitBlas performs kernel compilation on first use, which may take several minutes. Compiled kernels are cached for subsequent runs.

### GemLite Backend

**Requirements**:
- `nbits` ∈ {1, 2, 4, 8}
- `axis = 1` (required)
- `compute_dtype = torch.float16` (required)
- `group_size`: Flexible (most permissive)
- Hardware: Modern NVIDIA GPUs with compute capability 7.0+

**Advantages**: Most flexible optimized backend, supports widest range of bit widths (1-8 bits), implemented in Triton for portability.

**Installation**: Requires separate installation of the `gemlite` package (see [vLLM Integration](#4.2) for details).

Sources: [Readme.md:147-152]()

## Example: Backend Selection Workflow

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig, HQQLinear, HQQBackend
from hqq.utils.patching import prepare_for_inference

# Step 1: Load and quantize model
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-3B")

# For maximum quality, use axis=0
quant_config_quality = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config_quality)

# Set native ATEN backend for axis=0
HQQLinear.set_backend(HQQBackend.ATEN)  # Fast for axis=0

# For maximum speed, re-quantize with axis=1
quant_config_speed = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3.2-3B")
AutoHQQHFModel.quantize_model(model, quant_config=quant_config_speed, 
                               compute_dtype=torch.bfloat16)

# Apply optimized backend (will fallback if unavailable)
prepare_for_inference(model, backend="torchao_int4")  # ~158 tok/s on 4090

# For training/fine-tuning, use native backends only
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # Supports gradients
```

Sources: [Readme.md:102-125](), [Readme.md:140-152]()

---

# Page: PyTorch and ATEN Backends

# PyTorch and ATEN Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This page documents the native backends available in HQQ: the PyTorch and ATEN/CUDA backends. These backends provide the core dequantization and inference capabilities that are always available without requiring external dependencies. Unlike the optimized inference backends covered in [8.2](#8.2), [8.3](#8.3), and [8.4](#8.4), native backends work with any quantization configuration but may offer lower performance.

This page covers backend selection, dequantization implementations, forward pass variants, and backward pass support. For information about compiling models with `torch.compile` and CUDA graphs, see [6.2](#6.2).

---

## Backend Architecture Overview

```mermaid
graph TB
    subgraph "HQQLinear Core"
        HQQLINEAR["HQQLinear<br/>W_q + metadata"]
        SET_BACKEND["HQQLinear.set_backend()<br/>Class-level backend setting"]
    end
    
    subgraph "HQQBackend Enum"
        ENUM["HQQBackend enum<br/>Maps backend name to<br/>forward function name"]
        
        PYTORCH["PYTORCH<br/>'forward_pytorch_backprop'"]
        PYTORCH_COMPILE["PYTORCH_COMPILE<br/>'forward_pytorch_backprop_compile'"]
        ATEN["ATEN<br/>'forward_aten_backprop'"]
        
        PYTORCH_FWD["PYTORCH_FORWARD<br/>'forward_pytorch'"]
        PYTORCH_FWD_COMPILE["PYTORCH_FORWARD_COMPILE<br/>'forward_pytorch_compile'"]
        ATEN_FWD["ATEN_FORWARD<br/>'forward_aten'"]
    end
    
    subgraph "Forward Implementations"
        FWD_PYTORCH_BP["forward_pytorch_backprop()<br/>HQQMatmulNoCacheMul"]
        FWD_PYTORCH_BP_C["forward_pytorch_backprop_compile()<br/>Compiled version"]
        FWD_PYTORCH["forward_pytorch()<br/>Direct dequantize + matmul"]
        FWD_PYTORCH_C["forward_pytorch_compile()<br/>torch.compile decorator"]
        FWD_ATEN["forward_aten()<br/>dequantize_aten + matmul"]
        FWD_ATEN_BP["forward_aten_backprop()<br/>HQQMatmulNoCacheDeq"]
    end
    
    subgraph "Dequantization Methods"
        DEQ_PYTORCH["dequantize()<br/>Pure PyTorch ops<br/>Quantizer.dequantize"]
        DEQ_ATEN["dequantize_aten()<br/>hqq_aten_dequantize<br/>Custom CUDA kernel"]
        DEQ_ATEN_STREAMS["dequantize_aten_with_streams()<br/>Parallel loading via streams"]
    end
    
    subgraph "Autograd Functions"
        NOCACHE_MUL["HQQMatmulNoCacheMul<br/>No weight caching<br/>Uses matmul function"]
        NOCACHE_DEQ["HQQMatmulNoCacheDeq<br/>No weight caching<br/>Uses dequantize function"]
        CACHED["HQQMatmulCachedDeq<br/>Caches dequantized weights"]
    end
    
    SET_BACKEND --> ENUM
    ENUM --> PYTORCH
    ENUM --> PYTORCH_COMPILE
    ENUM --> ATEN
    
    PYTORCH --> FWD_PYTORCH_BP
    PYTORCH_COMPILE --> FWD_PYTORCH_BP_C
    ATEN --> FWD_ATEN_BP
    PYTORCH_FWD --> FWD_PYTORCH
    PYTORCH_FWD_COMPILE --> FWD_PYTORCH_C
    ATEN_FWD --> FWD_ATEN
    
    FWD_PYTORCH_BP --> NOCACHE_MUL
    FWD_PYTORCH_BP_C --> NOCACHE_MUL
    FWD_PYTORCH --> DEQ_PYTORCH
    FWD_PYTORCH_C --> DEQ_PYTORCH
    FWD_ATEN --> DEQ_ATEN
    FWD_ATEN_BP --> NOCACHE_DEQ
    
    NOCACHE_MUL --> DEQ_PYTORCH
    NOCACHE_DEQ --> DEQ_ATEN
    
    DEQ_ATEN --> DEQ_ATEN_STREAMS
```

**Backend Selection and Forward Dispatch**

The native backends use a dynamic dispatch mechanism where the `HQQLinear.set_backend()` class method sets the forward function for all `HQQLinear` instances. Each backend enum value maps to a specific forward implementation method name.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512]()

---

## HQQBackend Enum

The `HQQBackend` enum defines all available native backends:

| Backend | Forward Function | Backprop Support | Compilation | Description |
|---------|-----------------|------------------|-------------|-------------|
| `PYTORCH` | `forward_pytorch_backprop` | Yes | No | Pure PyTorch with autograd |
| `PYTORCH_COMPILE` | `forward_pytorch_backprop_compile` | Yes | Yes | Compiled autograd variant |
| `ATEN` | `forward_aten_backprop` | Yes | No | CUDA kernels with autograd |
| `PYTORCH_FORWARD` | `forward_pytorch` | No | No | Simple forward-only |
| `PYTORCH_FORWARD_COMPILE` | `forward_pytorch_compile` | No | Yes | Compiled forward-only |
| `ATEN_FORWARD` | `forward_aten` | No | No | CUDA kernels forward-only |
| `ATEN_FORWARD_INT8` | `forward_aten_int8` | No | No | Experimental int8 matmul |

**Aliases for backward compatibility:**
- `PYTORCH_BACKPROP` → `PYTORCH`
- `PYTORCH_BACKPROP_COMPILE` → `PYTORCH_COMPILE`
- `ATEN_BACKPROP` → `ATEN`

Sources: [hqq/core/quantize.py:269-286]()

---

## PyTorch Backend

### Overview

The PyTorch backend provides pure PyTorch implementations using standard tensor operations. It works with any quantization configuration (any `nbits`, `group_size`, `axis`) and requires no special dependencies.

### Forward Pass Variants

#### forward_pytorch_backprop

```python
def forward_pytorch_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul, self.bias)
```

Uses the `HQQMatmulNoCacheMul` autograd function which calls `self.matmul()` without caching the dequantized weights. Suitable for training where memory is constrained.

Sources: [hqq/core/quantize.py:888-889]()

#### forward_pytorch_backprop_compile

```python
def forward_pytorch_backprop_compile(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheMul.apply(x, self.matmul_compile, self.bias)
```

Same as above but uses `self.matmul_compile()` which has a `@torch.compile()` decorator for optimized execution.

Sources: [hqq/core/quantize.py:891-892](), [hqq/core/quantize.py:884-886]()

#### forward_pytorch

```python
def forward_pytorch(self, x: Tensor) -> Tensor:
    out = torch.matmul(x, self.dequantize().t())
    if self.bias is not None:
        out += self.bias
    return out
```

Direct implementation without autograd wrapper. Dequantizes the full weight matrix and performs standard matrix multiplication.

Sources: [hqq/core/quantize.py:894-898]()

#### forward_pytorch_compile

```python
@torch.compile()
def forward_pytorch_compile(self, x: Tensor) -> Tensor:
    return self.forward_pytorch(x)
```

Compiled version of `forward_pytorch` using `torch.compile()` decorator. Can provide significant speedups for inference.

Sources: [hqq/core/quantize.py:900-902]()

### Dequantization Implementation

```mermaid
flowchart TB
    START["dequantize()"]
    
    CHECK_PACKED{"meta['packing']<br/>exists?"}
    
    UNPACK_FLOAT{"meta['view_as_float']?"}
    VIEW["W_q.view(unpack_view_dtype)"]
    SKIP_VIEW["Skip view conversion"]
    
    UNPACK["Quantizer.unpack[packing]()<br/>BitPack operations"]
    UNPACK_3BIT["Special 3-bit handling<br/>Trim to correct size"]
    
    NO_UNPACK["W_r = W_q.to(compute_dtype)"]
    
    DEQUANT["W_r = (W_r - zero) * scale"]
    RESHAPE["W_r.reshape(shape)"]
    
    RETURN["Return W_r"]
    
    START --> CHECK_PACKED
    CHECK_PACKED -->|Yes| UNPACK_FLOAT
    CHECK_PACKED -->|No| NO_UNPACK
    
    UNPACK_FLOAT -->|True| VIEW
    UNPACK_FLOAT -->|False| SKIP_VIEW
    
    VIEW --> UNPACK
    SKIP_VIEW --> UNPACK
    
    UNPACK --> UNPACK_3BIT
    UNPACK_3BIT --> DEQUANT
    NO_UNPACK --> DEQUANT
    
    DEQUANT --> RESHAPE
    RESHAPE --> RETURN
```

**PyTorch Dequantization Flow**

The `dequantize()` method implements standard PyTorch dequantization:

1. **Unpacking**: If weights are bit-packed, unpack using `Quantizer.unpack[]` methods
2. **View conversion**: If `view_as_float=True`, convert from integer view to float view
3. **Dequantization formula**: `W_r = (W_q - zero) * scale`
4. **Reshape**: Restore original weight shape

Sources: [hqq/core/quantize.py:844-878](), [hqq/core/quantize.py:182-199]()

### Autograd Functions

#### HQQMatmulNoCacheMul

```python
class HQQMatmulNoCacheMul(torch.autograd.Function):
    @staticmethod
    def forward(x, matmul, bias):
        out = matmul(x, transpose=True)
        if bias is not None:
            out += bias
        return out
    
    @staticmethod
    def backward(ctx, grad_output):
        x, bias = ctx.saved_tensors
        grad_input = ctx.matmul(grad_output, transpose=False)
        grad_bias = grad_output.sum(0) if bias is not None else None
        return grad_input, None, grad_bias
```

This autograd function doesn't cache the dequantized weights, saving memory at the cost of recomputing dequantization during backward pass.

Sources: [hqq/core/quantize.py:322-352]()

#### HQQMatmulCachedDeq

```python
class HQQMatmulCachedDeq(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, hqq_layer, bias):
        weight_tmp = hqq_layer.dequantize()
        out = torch.matmul(x, weight_tmp.t())
        if bias is not None:
            out += bias
        ctx.save_for_backward(x, bias, weight_tmp)
        return out
```

Caches the dequantized weight matrix in the context for reuse during backward pass. Faster but uses more memory.

Sources: [hqq/core/quantize.py:356-381]()

---

## PyTorch Compile Backend

The `PYTORCH_COMPILE` backend uses PyTorch 2.0's `torch.compile()` to JIT-compile the forward and dequantization operations. This can provide substantial speedups without changing the quantization format.

### Usage

```python
from hqq.core.quantize import HQQLinear, HQQBackend

# Set compile backend for all HQQLinear layers
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)

# Or use specific forward-only compile variant
HQQLinear.set_backend(HQQBackend.PYTORCH_FORWARD_COMPILE)
```

### Compilation Strategy

The compiled backend wraps either the `matmul_compile()` method or `forward_pytorch_compile()` method with `@torch.compile()`:

```python
@torch.compile()
def matmul_compile(self, *args, **kwargs):
    return self.matmul(*args, **kwargs)

@torch.compile()
def forward_pytorch_compile(self, x: Tensor) -> Tensor:
    return self.forward_pytorch(x)
```

PyTorch's compiler optimizes the dequantization and matrix multiplication operations into fused kernels.

Sources: [hqq/core/quantize.py:884-886](), [hqq/core/quantize.py:900-902]()

---

## ATEN/CUDA Backend

### Overview

The ATEN backend provides custom CUDA kernels for accelerated dequantization. It requires building the `hqq_aten` extension and **only supports `axis=0` quantization**.

### Availability Check

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
    
    @torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
    def hqq_aten_dequantize(W_q, scale, zero, N, K, group_size, 
                           nbits, axis, packing):
        return hqq_aten.dequantize(W_q, scale, zero, N, K, 
                                  group_size, nbits, axis, packing)
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

The backend registers a custom op `hqq::hqq_aten_dequantize` that dispatches to the CUDA kernel implementation.

Sources: [hqq/core/quantize.py:252-267]()

### Backend Selection Warning

When setting the ATEN backend, HQQ prints a warning about constraints:

```python
@classmethod
def set_backend(cls, backend: HQQBackend):
    if "aten" in backend.value and PRINT_ATEN_WARNING:
        if hqq_aten_is_available is False:
            print(colored("ATEN/CUDA backend not availabe. "
                         "Make sure you install the hqq_aten library.", 
                         "yellow"))
            return
        print(colored("Warning: the ATEN/CUDA backend only supports "
                     "axis=0 and GPU runtime.", "yellow"))
```

Sources: [hqq/core/quantize.py:498-512]()

### Forward Pass Variants

#### forward_aten

```python
def forward_aten(self, x: Tensor) -> Tensor:
    W_est = self.dequantize_aten()
    out = torch.matmul(x, W_est.t())
    if self.bias is not None:
        out += self.bias
    return out
```

Forward-only implementation using ATEN dequantization.

Sources: [hqq/core/quantize.py:1043-1049]()

#### forward_aten_backprop

```python
def forward_aten_backprop(self, x: Tensor) -> Tensor:
    return HQQMatmulNoCacheDeq.apply(x, self.dequantize_aten, self.bias)
```

Backprop-enabled variant using `HQQMatmulNoCacheDeq` autograd function.

Sources: [hqq/core/quantize.py:1051-1052]()

### ATEN Dequantization

```mermaid
flowchart TB
    START["dequantize_aten()"]
    
    ASSERT["Assert axis == 0<br/>'only axis=0 is supported'"]
    
    ZERO_SCALE_CHECK{"'zero_scale'<br/>in meta?"}
    UNPACK_ZS["Unpack zero_scale<br/>to zero, scale<br/>or zero_q, scale_q"]
    SKIP_ZS["Use existing<br/>zero, scale"]
    
    QUANT_ZERO{"meta['quant_zero']?"}
    DEQUANT_ZERO["dequantize zero_q<br/>Using dequantize_Wq_aten<br/>or Quantizer.dequantize"]
    SKIP_DEQUANT_ZERO["Use zero directly"]
    
    QUANT_SCALE{"meta['quant_scale']?"}
    DEQUANT_SCALE["dequantize scale_q<br/>Using dequantize_Wq_aten<br/>or Quantizer.dequantize"]
    SKIP_DEQUANT_SCALE["Use scale directly"]
    
    DEQUANT_WQ["dequantize_Wq_aten(W_q, meta)<br/>hqq_aten_dequantize custom op"]
    
    CLEANUP["Delete temporary keys<br/>from meta"]
    RETURN["Return W_est"]
    
    START --> ASSERT
    ASSERT --> ZERO_SCALE_CHECK
    
    ZERO_SCALE_CHECK -->|Yes| UNPACK_ZS
    ZERO_SCALE_CHECK -->|No| SKIP_ZS
    
    UNPACK_ZS --> QUANT_ZERO
    SKIP_ZS --> QUANT_ZERO
    
    QUANT_ZERO -->|Yes| DEQUANT_ZERO
    QUANT_ZERO -->|No| SKIP_DEQUANT_ZERO
    
    DEQUANT_ZERO --> QUANT_SCALE
    SKIP_DEQUANT_ZERO --> QUANT_SCALE
    
    QUANT_SCALE -->|Yes| DEQUANT_SCALE
    QUANT_SCALE -->|No| SKIP_DEQUANT_SCALE
    
    DEQUANT_SCALE --> DEQUANT_WQ
    SKIP_DEQUANT_SCALE --> DEQUANT_WQ
    
    DEQUANT_WQ --> CLEANUP
    CLEANUP --> RETURN
```

**ATEN Dequantization Flow**

The `dequantize_aten()` method follows a similar pattern to PyTorch dequantization but uses CUDA kernels:

1. **Assert axis=0**: ATEN backend only supports axis=0 quantization
2. **Load metadata**: Unpack `zero_scale` if offloaded, handle quantized zero/scale
3. **Call CUDA kernel**: `hqq_aten_dequantize` performs unpacking and dequantization in CUDA

Sources: [hqq/core/quantize.py:925-976]()

### dequantize_Wq_aten

```python
def dequantize_Wq_aten(self, W_q: Tensor, meta: dict):
    if meta["view_as_float"]:
        W_q = W_q.view(meta["unpack_view_dtype"])
    
    N, K = meta["shape"]
    
    return hqq_aten_dequantize(
        W_q,
        meta["scale"],
        meta["zero"],
        N, K,
        meta["group_size"] if meta["group_size"] else -1,
        meta["nbits"],
        meta["axis"],
        meta["packing"],
    )
```

Helper method that prepares parameters and calls the custom CUDA op. The kernel handles bit unpacking and dequantization in a single fused operation.

Sources: [hqq/core/quantize.py:908-923]()

### Stream-Based Dequantization

For models with offloaded metadata, `dequantize_aten_with_streams()` uses CUDA streams to parallelize data loading:

```python
def dequantize_aten_with_streams(self):
    # Create streams
    if hasattr(self, "stream_zero") is False:
        self.stream_zero = torch.cuda.Stream()
        self.stream_scale = torch.cuda.Stream()
    
    # Load and dequantize zero in parallel
    with torch.cuda.stream(self.stream_zero):
        # Dequantize zero_q...
    
    # Load and dequantize scale in parallel
    with torch.cuda.stream(self.stream_scale):
        # Dequantize scale_q...
    
    # Wait for streams to finish
    torch.cuda.synchronize()
    
    # Reconstruct the weights
    W_est = self.dequantize_Wq_aten(W_q, meta)
```

This approach overlaps CPU-to-GPU transfers with dequantization operations, reducing latency when metadata is offloaded to CPU.

Sources: [hqq/core/quantize.py:979-1041]()

---

## Backend Selection and Configuration

### Setting Backend Globally

```python
from hqq.core.quantize import HQQLinear, HQQBackend

# Set backend for all HQQLinear instances
HQQLinear.set_backend(HQQBackend.PYTORCH)          # Default
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)  # Compiled
HQQLinear.set_backend(HQQBackend.ATEN)             # CUDA kernels
```

The backend setting is class-level and affects all `HQQLinear` layers. It must be set before performing inference.

Sources: [hqq/core/quantize.py:498-512](), [Readme.md:131-136]()

### Backend Constraints

| Backend | Axis Support | Device | Dependencies | Backprop |
|---------|-------------|--------|--------------|----------|
| `PYTORCH` | 0, 1 | CPU, CUDA | None | Yes |
| `PYTORCH_COMPILE` | 0, 1 | CPU, CUDA | PyTorch 2.0+ | Yes |
| `ATEN` | **0 only** | **CUDA only** | `hqq_aten` | Yes |

### Usage Example

```python
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig, HQQBackend, HQQLinear

# Load and quantize model
model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16)
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config)

# Set ATEN backend (axis=0 required)
HQQLinear.set_backend(HQQBackend.ATEN)

# For axis=1, must use PyTorch backend
quant_config_axis1 = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config_axis1)
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)
```

Sources: [Readme.md:131-156](), [tests/test_quantize.py:75-164]()

---

## Comparison: PyTorch vs ATEN

```mermaid
graph TB
    subgraph "PyTorch Backend"
        PY_INPUT["Input: W_q, scale, zero"]
        
        PY_UNPACK["Bit unpacking<br/>BitPack.unpack_*()<br/>Pure Python/PyTorch"]
        
        PY_DEQUANT["Dequantization<br/>(W_q - zero) * scale<br/>PyTorch tensor ops"]
        
        PY_RESHAPE["Reshape<br/>torch.reshape()"]
        
        PY_OUTPUT["Output: W_r"]
    end
    
    subgraph "ATEN Backend"
        ATEN_INPUT["Input: W_q, scale, zero"]
        
        ATEN_CHECK["Axis check<br/>assert axis == 0"]
        
        ATEN_KERNEL["hqq_aten_dequantize<br/>Fused CUDA kernel<br/>Unpack + dequant + reshape"]
        
        ATEN_OUTPUT["Output: W_r"]
    end
    
    PY_INPUT --> PY_UNPACK
    PY_UNPACK --> PY_DEQUANT
    PY_DEQUANT --> PY_RESHAPE
    PY_RESHAPE --> PY_OUTPUT
    
    ATEN_INPUT --> ATEN_CHECK
    ATEN_CHECK --> ATEN_KERNEL
    ATEN_KERNEL --> ATEN_OUTPUT
    
    style PY_UNPACK fill:#f9f9f9
    style PY_DEQUANT fill:#f9f9f9
    style PY_RESHAPE fill:#f9f9f9
    style ATEN_KERNEL fill:#f0f0f0
```

**Key Differences**

| Aspect | PyTorch | ATEN |
|--------|---------|------|
| **Implementation** | Pure Python/PyTorch ops | Custom CUDA kernels |
| **Operations** | Sequential: unpack → dequant → reshape | Fused kernel: all-in-one |
| **Axis support** | 0 and 1 | 0 only |
| **Performance** | Good, especially with compile | Better for axis=0 |
| **Dependencies** | None | Requires `hqq_aten` build |
| **Portability** | CPU and GPU | GPU only |

Sources: [hqq/core/quantize.py:182-199](), [hqq/core/quantize.py:908-976]()

---

## Performance Characteristics

### Relative Performance

From the README and high-level diagrams, the performance hierarchy is:

1. **ATEN Backend** (axis=0): Fastest for axis=0 quantization due to fused CUDA kernels
2. **PyTorch Compile**: Significant speedup over vanilla PyTorch via JIT compilation
3. **PyTorch**: Baseline performance, works everywhere

However, for axis=1 quantization (required by optimized backends like TorchAO), PyTorch backends are the only native option. The optimized inference backends ([8.2](#8.2)-[8.4](#8.4)) provide much better performance for axis=1.

### Recommended Settings

**For axis=0 (better quality):**
```python
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)
HQQLinear.set_backend(HQQBackend.ATEN)
```

**For axis=1 (optimized inference):**
```python
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)
# Then use prepare_for_inference() for optimized backends
```

Sources: [Readme.md:27-31](), [Readme.md:131-153]()

---

## Training Support

### Backward Pass Implementation

The `*_backprop` variants support training by implementing custom backward passes:

```python
class HQQMatmulNoCacheDeq(torch.autograd.Function):
    @staticmethod
    def backward(ctx, grad_output):
        x, bias = ctx.saved_tensors
        
        grad_input = None
        if ctx.needs_input_grad[0]:
            grad_input = torch.matmul(grad_output, ctx.dequantize())
        
        grad_bias = None
        if bias is not None and ctx.needs_input_grad[2]:
            grad_bias = grad_output.sum(0)
        
        # Weight gradient not defined for frozen quantized weights
        return grad_input, None, grad_bias
```

**Key points:**
- Gradients computed for input activations and bias
- Quantized weights remain frozen (no gradient)
- Memory-efficient: doesn't cache dequantized weights
- Used for PEFT/LoRA training where base weights are frozen

Sources: [hqq/core/quantize.py:289-319](), [hqq/core/quantize.py:322-352]()

### Usage in Training

```python
from hqq.core.peft import PeftUtils

# Quantize model
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=0)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config)

# Set backend with backprop support
HQQLinear.set_backend(HQQBackend.ATEN_BACKPROP)
# or
HQQLinear.set_backend(HQQBackend.PYTORCH_BACKPROP)

# Add LoRA adapters (trainable)
lora_params = {'r': 32, 'lora_alpha': 64, 'dropout': 0.05}
PeftUtils.add_lora(model, lora_params)

# Train with standard PyTorch/HF Trainer
# Base quantized weights frozen, LoRA weights trainable
```

For full training workflows, see [7.2](#7.2).

Sources: [Readme.md:221-255]()

---

## Integration with torch.compile

### Full Graph Compilation

Native backends are designed to be compatible with `torch.compile()`:

```python
# Compile the entire model
model = torch.compile(model, mode='reduce-overhead')

# Or compile individual forward passes
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)
```

The `PYTORCH_COMPILE` backend specifically decorates forward methods with `@torch.compile()`.

### Fake Implementations

For ATEN backend to work with `torch.compile`, a fake implementation is registered:

```python
@torch.library.register_fake("hqq::hqq_aten_dequantize")
def hqq_aten_dequantize_fake(W_q, scale, zero, N, K, group_size, 
                            nbits, axis, packing):
    return torch.empty((N, K), device=W_q.device, dtype=scale.dtype)
```

This allows the compiler to trace through ATEN operations without actually executing them during graph construction.

Sources: [hqq/core/quantize.py:261-263](), [Readme.md:18]()

---

## Experimental Features

### INT8 Dynamic Quantization (ATEN_FORWARD_INT8)

An experimental backend that dynamically quantizes activations to INT8:

```python
def forward_aten_int8(self, x: Tensor) -> Tensor:
    W_est = self.dequantize_aten()
    out = self._matmul_int8(x[0], W_est.t())[None, ...]
    if self.bias is not None:
        out += self.bias
    return out

@torch.compile()
def _matmul_int8(self, A, B):
    dtype = A.dtype
    A, scale_A = self._get_int8_matrix(A)
    B, scale_B = self._get_int8_matrix(B)
    return (torch._int_mm(A, B) * (scale_A * scale_B)).to(dtype)
```

This uses `torch._int_mm` for INT8 matrix multiplication, potentially offering speedups on hardware with INT8 support.

Sources: [hqq/core/quantize.py:1054-1073]()

---

## Summary

### Backend Selection Guide

```mermaid
flowchart TD
    START["Choose Backend"]
    
    AXIS{"Quantization<br/>axis?"}
    
    AXIS0["axis=0"]
    AXIS1["axis=1"]
    
    HAS_ATEN{"hqq_aten<br/>available?"}
    
    NEED_SPEED{"Need max<br/>speed?"}
    
    ATEN["Use ATEN<br/>HQQBackend.ATEN"]
    PYTORCH_C["Use PyTorch Compile<br/>HQQBackend.PYTORCH_COMPILE"]
    PYTORCH["Use PyTorch<br/>HQQBackend.PYTORCH"]
    
    OPT_BACKEND["Consider optimized<br/>backends instead<br/>See [8.2-8.4]"]
    
    START --> AXIS
    
    AXIS -->|0| AXIS0
    AXIS -->|1| AXIS1
    
    AXIS0 --> HAS_ATEN
    
    HAS_ATEN -->|Yes| ATEN
    HAS_ATEN -->|No| NEED_SPEED
    
    NEED_SPEED -->|Yes| PYTORCH_C
    NEED_SPEED -->|No| PYTORCH
    
    AXIS1 --> OPT_BACKEND
    OPT_BACKEND -.->|Or use native| PYTORCH_C
```

**Quick Reference**

- **Best quality**: `axis=0` + `HQQBackend.ATEN`
- **Best axis=1 native**: `axis=1` + `HQQBackend.PYTORCH_COMPILE`
- **Best overall speed**: `axis=1` + optimized backends (see [6.1](#6.1))
- **Most portable**: `HQQBackend.PYTORCH` (works everywhere)
- **Training**: Use `*_BACKPROP` variants with frozen base + LoRA

Sources: [Readme.md:27-31](), [Readme.md:131-156]()

---

# Page: TorchAO Backend

# TorchAO Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/backends/torchao.py](hqq/backends/torchao.py)

</details>



## Purpose and Scope

This document describes the TorchAO backend implementation for HQQ, which provides optimized 4-bit inference using PyTorch's `torch.ops.aten._weight_int4pack_mm` kernel. This backend converts HQQ-quantized weights into TorchAO's int4pack format for accelerated matrix multiplication on modern NVIDIA GPUs (Ada architecture and later).

For general backend selection and optimization strategies, see [Backend Selection with prepare_for_inference](#6.1). For other optimized backends, see [BitBlas Backend](#8.3) and [GemLite Backend](#8.4). For native HQQ backends, see [PyTorch and ATEN Backends](#8.1).

---

## Overview

The TorchAO backend enables HQQ to leverage PyTorch's highly optimized `_weight_int4pack_mm` operation, which provides fast 4-bit weight-only quantization inference. This backend is particularly effective for small batch sizes (<4) on Ada GPUs (e.g., RTX 4090).

The backend works by converting HQQ's quantized weight representation into TorchAO's specific packed int4 format, allowing seamless integration with PyTorch's native int4 matrix multiplication kernels without modifying the core quantization algorithm.

**Key characteristics:**
- **Target hardware:** Ada GPUs (RTX 4090, RTX 4080, etc.)
- **Bit precision:** 4-bit only
- **Performance:** ~158 tokens/sec for Llama-8B 4-bit on RTX 4090
- **Optimal use case:** Small batch size inference (<4)

Sources: [hqq/backends/torchao.py:1-11](), [Readme.md:150-153]()

---

## Configuration Requirements and Constraints

The TorchAO backend has strict configuration requirements that must be satisfied for successful activation:

| Parameter | Required Value | Notes |
|-----------|---------------|-------|
| `nbits` | 4 | Only 4-bit quantization supported |
| `axis` | 1 | Channel-wise quantization (axis=0 not supported) |
| `compute_dtype` | `torch.bfloat16` | Only bfloat16 compute dtype supported |
| `group_size` | `None`, 32, 64, 128, or 256 | Limited group size options |
| `inner_k_tiles` | 2, 4, or 8 | Internal tiling parameter (default: 8) |

If any of these constraints are violated, HQQ will automatically fall back to native backends with a warning message.

```mermaid
flowchart TD
    Input["HQQLinear Layer<br/>Quantized Weights"]
    
    CheckNbits{"nbits == 4?"}
    CheckAxis{"axis == 1?"}
    CheckDtype{"compute_dtype<br/>== bfloat16?"}
    CheckGroupsize{"group_size in<br/>[None,32,64,128,256]?"}
    
    Convert["Convert to TorchAO<br/>HQQLinearTorchWeightOnlynt4"]
    Fallback["Keep HQQLinear<br/>Use native backend"]
    
    Input --> CheckNbits
    CheckNbits -->|No| Fallback
    CheckNbits -->|Yes| CheckAxis
    CheckAxis -->|No| Fallback
    CheckAxis -->|Yes| CheckDtype
    CheckDtype -->|No| Fallback
    CheckDtype -->|Yes| CheckGroupsize
    CheckGroupsize -->|No| Fallback
    CheckGroupsize -->|Yes| Convert
    
    style Convert fill:#f9f9f9
    style Fallback fill:#f9f9f9
```

**Constraint Validation Diagram**

Sources: [hqq/backends/torchao.py:71-77](), [hqq/backends/torchao.py:309-311]()

---

## Architecture and Components

### Core Class: HQQLinearTorchWeightOnlynt4

The `HQQLinearTorchWeightOnlynt4` class is the primary component that wraps HQQ quantized weights in TorchAO's format.

```mermaid
classDiagram
    class HQQLinearTorchWeightOnlynt4 {
        +Tensor weight_int4pack
        +Tensor scales_and_zeros
        +Optional[Tensor] bias
        +int groupsize
        +int nbits
        +int axis
        +int inner_k_tiles
        +bool padding
        +dtype compute_dtype
        +str device
        +initialize()
        +initialize_with_hqq_quants(W_q, meta, bias)
        +forward(x)
        +matmul(x)
        +dequantize()
    }
    
    class HQQLinear {
        +Tensor W_q
        +dict meta
        +forward(x)
        +dequantize()
    }
    
    class TorchAOKernels {
        <<PyTorch Ops>>
        +_convert_weight_to_int4pack()
        +_weight_int4pack_mm()
    }
    
    HQQLinear ..> HQQLinearTorchWeightOnlynt4 : "converted via<br/>patch_hqq_to_aoint4"
    HQQLinearTorchWeightOnlynt4 --> TorchAOKernels : "uses"
```

**TorchAO Backend Class Architecture**

The class stores two key tensors:
1. **`weight_int4pack`**: The packed int4 weight tensor in TorchAO's specific layout format
2. **`scales_and_zeros`**: Combined quantization scales and zero-points in the expected format

Sources: [hqq/backends/torchao.py:23-83](), [hqq/backends/torchao.py:193-197]()

### Weight Conversion Process

The conversion from HQQ format to TorchAO format involves several transformation steps:

```mermaid
flowchart LR
    subgraph "HQQ Format"
        HQQ_Wq["W_q<br/>(quantized weights)"]
        HQQ_scale["scale<br/>(quantization scale)"]
        HQQ_zero["zero<br/>(zero-point)"]
    end
    
    subgraph "Intermediate Transformation"
        Unpack["Unpack if needed"]
        Reshape["Reshape for grouping"]
        Transform["hqq_quants_to_torch_quants"]
    end
    
    subgraph "TorchAO Format"
        TorchAO_Wq["W_q_torch<br/>(torch format)"]
        TorchAO_scale["scales_torch"]
        TorchAO_zero["zeros_torch"]
        Pack1["_convert_weight_to_int4pack"]
        Pack2["pack_scales_and_zeros"]
        Final_weight["weight_int4pack"]
        Final_meta["scales_and_zeros"]
    end
    
    HQQ_Wq --> Unpack
    HQQ_scale --> Transform
    HQQ_zero --> Transform
    Unpack --> Reshape
    Reshape --> Transform
    
    Transform --> TorchAO_Wq
    Transform --> TorchAO_scale
    Transform --> TorchAO_zero
    
    TorchAO_Wq --> Pack1
    TorchAO_scale --> Pack2
    TorchAO_zero --> Pack2
    
    Pack1 --> Final_weight
    Pack2 --> Final_meta
```

**HQQ to TorchAO Weight Conversion Pipeline**

The conversion process is implemented in the `process_hqq_quants` method and involves:

1. **Unpacking**: If HQQ weights are bit-packed, unpack them first [hqq/backends/torchao.py:181-182]()
2. **Group size handling**: If group_size is None, reshape to default 128 groups [hqq/backends/torchao.py:184-188]()
3. **Format conversion**: Transform HQQ quantization parameters to TorchAO's expected format [hqq/backends/torchao.py:190-192]()
4. **Weight packing**: Convert to int4pack format using `torch.ops.aten._convert_weight_to_int4pack` [hqq/backends/torchao.py:193-195]()
5. **Metadata packing**: Combine scales and zeros into a single tensor [hqq/backends/torchao.py:196]()

Sources: [hqq/backends/torchao.py:175-199]()

### Quantization Format Conversion Details

The `hqq_quants_to_torch_quants` method performs the critical format transformation:

**HQQ Quantization Format:**
```
W_dequant = (W_q - zero) * scale
```

**TorchAO Quantization Format:**
```
W_dequant = W_q_torch * scale + min_val
where min_val = new_zero - scale * dump
```

The conversion logic computes:
- `new_zeros = (scales * dump) - zeros * scales` where `dump = 2^(nbits-1) = 8` for 4-bit
- `min_val = new_zeros - scales * dump`
- Requantizes the weights into TorchAO's integer range [0, 15]

For PyTorch 2.5+, the weights are further packed by combining pairs of 4-bit values:
```python
W_q_packed = (W_q[::, ::2] << 4 | W_q[::, 1::2]).to(torch.uint8)
```

Sources: [hqq/backends/torchao.py:201-241]()

---

## Integration and Usage

### Enabling TorchAO Backend

The TorchAO backend is activated using the `prepare_for_inference` function:

```python
from hqq.utils.patching import prepare_for_inference

# Load and quantize model first
model = AutoHQQHFModel.from_quantized(save_dir)

# Convert to TorchAO backend
prepare_for_inference(model, backend="torchao_int4")
```

This automatically patches all compatible `HQQLinear` layers to use `HQQLinearTorchWeightOnlynt4`.

**Alternative direct patching:**
```python
from hqq.backends.torchao import replace_with_torchInt4

replace_with_torchInt4(model)
```

Sources: [Readme.md:150-151](), [hqq/backends/torchao.py:342-344]()

### Patching Mechanism

```mermaid
flowchart TD
    Model["Quantized Model<br/>with HQQLinear layers"]
    
    PrepareInference["prepare_for_inference<br/>backend='torchao_int4'"]
    
    Iterate["Iterate through<br/>all linear layers"]
    
    CheckType{"Layer is<br/>HQQLinear or<br/>HQQLinearLoRA?"}
    
    CheckConfig{"Config matches<br/>TorchAO constraints?"}
    
    ExtractLayer["Extract HQQLinear<br/>from LoRA wrapper"]
    
    CreateTorchAO["Create HQQLinearTorchWeightOnlynt4"]
    
    InitQuants["initialize_with_hqq_quants<br/>W_q, meta, bias"]
    
    ReplaceLayer["Replace layer<br/>in model"]
    
    SkipLayer["Skip layer<br/>keep original"]
    
    CleanupMem["Cleanup memory<br/>torch.cuda.empty_cache"]
    
    FinalModel["Model with<br/>TorchAO layers"]
    
    Model --> PrepareInference
    PrepareInference --> Iterate
    Iterate --> CheckType
    
    CheckType -->|No| SkipLayer
    CheckType -->|Yes| CheckConfig
    
    CheckConfig -->|No| SkipLayer
    CheckConfig -->|Yes| ExtractLayer
    
    ExtractLayer --> CreateTorchAO
    CreateTorchAO --> InitQuants
    InitQuants --> ReplaceLayer
    ReplaceLayer --> CleanupMem
    
    SkipLayer --> Iterate
    CleanupMem --> Iterate
    
    Iterate -->|Done| FinalModel
```

**Layer Patching Process Flow**

The patching is performed by `patch_hqq_to_aoint4` function which:
1. Checks if layer is `HQQLinear` or `HQQLinearLoRA` [hqq/backends/torchao.py:299-307]()
2. Validates nbits=4 and axis=1 [hqq/backends/torchao.py:309-311]()
3. Creates new `HQQLinearTorchWeightOnlynt4` instance [hqq/backends/torchao.py:315-323]()
4. Initializes with existing quantized weights [hqq/backends/torchao.py:324-326]()
5. Cleans up original layer to free memory [hqq/backends/torchao.py:328-331]()
6. Returns the new layer (or wraps back in LoRA if needed) [hqq/backends/torchao.py:333-339]()

Sources: [hqq/backends/torchao.py:299-339]()

---

## Forward Pass Implementation

The forward pass uses the highly optimized TorchAO kernel:

```mermaid
flowchart LR
    Input["Input tensor x<br/>shape: [..., in_features]"]
    
    CheckPad{"in_features_diff > 0?"}
    Pad["F.pad(x, (0, diff))"]
    
    Reshape["Reshape to 2D<br/>[-1, in_features]"]
    
    MatMul["torch.ops.aten._weight_int4pack_mm<br/>x, weight_int4pack, groupsize, scales_and_zeros"]
    
    ReshapeOut["Reshape output<br/>[..., out_features]"]
    
    CheckBias{"bias exists?"}
    AddBias["out += bias"]
    
    Output["Output tensor"]
    
    Input --> CheckPad
    CheckPad -->|Yes| Pad
    CheckPad -->|No| Reshape
    Pad --> Reshape
    
    Reshape --> MatMul
    MatMul --> ReshapeOut
    
    ReshapeOut --> CheckBias
    CheckBias -->|Yes| AddBias
    CheckBias -->|No| Output
    AddBias --> Output
```

**TorchAO Forward Pass Data Flow**

The `forward` method implementation:
1. Pads input if padding was applied during initialization [hqq/backends/torchao.py:280-281]()
2. Calls `matmul` which reshapes input to 2D [hqq/backends/torchao.py:263-264]()
3. Executes `torch.ops.aten._weight_int4pack_mm` kernel [hqq/backends/torchao.py:265-267]()
4. Reshapes output to original batch dimensions [hqq/backends/torchao.py:268-269]()
5. Adds bias if present [hqq/backends/torchao.py:285-286]()

The `_weight_int4pack_mm` operation is the core TorchAO kernel that performs efficient 4-bit matrix multiplication with on-the-fly dequantization.

Sources: [hqq/backends/torchao.py:261-287]()

---

## Advanced Features

### Padding Support

The backend supports optional input padding to align dimensions to multiples of 1024 for potential performance improvements:

- Controlled by `padding` parameter (default: True during fresh quantization)
- When enabled, pads `in_features` to next multiple of 1024 [hqq/backends/torchao.py:170-173]()
- Input tensors are padded at inference time [hqq/backends/torchao.py:280-281]()
- Disabled when converting from existing HQQ quantization [hqq/backends/torchao.py:86-88]()

### Inner K-Tiles Parameter

The `inner_k_tiles` parameter controls the internal tiling used by `_convert_weight_to_int4pack`:

- Valid values: 2, 4, 8 (default: 8) [hqq/backends/torchao.py:77]()
- Affects memory layout and cache efficiency
- Higher values may improve performance on larger matrices

### Force Requantization Mode

An alternative patching function `patch_hqq_to_aoint4_force_requantize` is available that:
1. Dequantizes HQQ weights to full precision [hqq/backends/torchao.py:364]()
2. Requantizes with TorchAO backend with padding enabled [hqq/backends/torchao.py:370-378]()
3. Potentially provides better performance due to padding [hqq/backends/torchao.py:347]()

This mode trades off quantization time for inference performance.

Sources: [hqq/backends/torchao.py:348-398]()

---

## Performance Characteristics

### Benchmark Results

On RTX 4090 with Llama-8B 4-bit model:
- **Throughput**: ~158 tokens/second
- **Optimal batch size**: <4
- **Memory overhead**: Minimal (similar to HQQ native)

### Performance Considerations

| Factor | Impact |
|--------|--------|
| **Batch size** | Optimized for small batches (<4) |
| **GPU architecture** | Best on Ada (RTX 40xx series) |
| **Group size** | Smaller groups (32, 64) may have slightly lower throughput |
| **Sequence length** | Generally consistent across different lengths |

### Comparison with Other Backends

```mermaid
graph LR
    subgraph "Backend Selection Strategy"
        TorchAO["TorchAO<br/>4-bit, axis=1<br/>bfloat16<br/>~158 tok/s"]
        
        BitBlas["BitBlas<br/>4/2-bit, axis=1<br/>float16<br/>High throughput"]
        
        GemLite["GemLite<br/>1-8 bit, axis=1<br/>float16<br/>Very High throughput"]
        
        Native["Native<br/>Any config<br/>Baseline speed"]
    end
    
    UseCase1["Small batch<br/>Ada GPU<br/>4-bit only"]
    UseCase2["Flexible bits<br/>Any GPU<br/>Max performance"]
    UseCase3["Max compatibility<br/>Any config"]
    
    UseCase1 --> TorchAO
    UseCase2 --> GemLite
    UseCase3 --> Native
    
    TorchAO -.->|not Ada or<br/>batch>4| BitBlas
    BitBlas -.->|unsupported| GemLite
    GemLite -.->|not installed| Native
```

**Backend Selection Decision Tree**

TorchAO is ideal when:
- Using 4-bit quantization specifically
- Running on Ada GPUs (RTX 40xx)
- Small batch size inference (<4)
- Need stable PyTorch-native performance

Use alternatives when:
- Need other bit-widths → GemLite
- Need higher throughput → BitBlas or GemLite  
- Need axis=0 quantization → Native ATEN backend

Sources: [Readme.md:153](), [hqq/backends/torchao.py:10]()

---

## Limitations and Fallback Behavior

### Known Limitations

1. **4-bit only**: No support for 2-bit, 3-bit, or 8-bit quantization
2. **axis=1 only**: Cannot use axis=0 (typically higher quality)
3. **bfloat16 compute dtype**: No float16 support
4. **Limited group sizes**: Only None, 32, 64, 128, 256 supported
5. **GPU requirements**: Optimized for Ada architecture

### Automatic Fallback

When constraints are not met, HQQ automatically falls back to native backends:

```mermaid
flowchart TD
    Attempt["Attempt TorchAO<br/>backend activation"]
    
    Validate["Validate all<br/>constraints"]
    
    CheckPass{"All checks<br/>passed?"}
    
    ApplyTorchAO["Apply TorchAO<br/>backend"]
    
    PrintWarning["Print warning:<br/>'Skipping aoint4<br/>conversion for [layer]'"]
    
    UseFallback["Keep HQQLinear<br/>use PYTORCH or<br/>PYTORCH_COMPILE"]
    
    Success["TorchAO backend<br/>active"]
    
    Compatible["Compatible inference<br/>with fallback"]
    
    Attempt --> Validate
    Validate --> CheckPass
    
    CheckPass -->|Yes| ApplyTorchAO
    CheckPass -->|No| PrintWarning
    
    ApplyTorchAO --> Success
    PrintWarning --> UseFallback
    UseFallback --> Compatible
```

**Constraint Validation and Fallback Logic**

The fallback behavior ensures:
- Models always run, even with incompatible configurations
- Clear warnings indicate which layers couldn't use TorchAO [hqq/backends/torchao.py:310]()
- Mixed backends possible (some layers TorchAO, others native)
- No manual intervention required

Sources: [hqq/backends/torchao.py:309-311](), [Readme.md:155]()

---

## Integration with LoRA

The TorchAO backend fully supports LoRA adapters through `HQQLinearLoRA`:

```mermaid
graph TB
    HQQLinearLoRA["HQQLinearLoRA<br/>LoRA wrapper"]
    
    BaseLayer["linear_layer:<br/>HQQLinear"]
    
    LoRAParams["lora_A, lora_B<br/>trainable parameters"]
    
    Convert["patch_hqq_to_aoint4"]
    
    TorchAOLayer["linear_layer:<br/>HQQLinearTorchWeightOnlynt4"]
    
    PreserveLoRA["Keep LoRA parameters<br/>and forward logic"]
    
    HQQLinearLoRA --> BaseLayer
    HQQLinearLoRA --> LoRAParams
    
    BaseLayer --> Convert
    Convert --> TorchAOLayer
    
    TorchAOLayer --> PreserveLoRA
    LoRAParams --> PreserveLoRA
    
    PreserveLoRA -.->|wrapped in| HQQLinearLoRA
```

**LoRA Integration Architecture**

The patching process:
1. Detects if layer is `HQQLinearLoRA` [hqq/backends/torchao.py:303-304]()
2. Extracts the internal `HQQLinear` layer [hqq/backends/torchao.py:304]()
3. Converts only the base layer to TorchAO format [hqq/backends/torchao.py:324-326]()
4. Wraps the TorchAO layer back into the LoRA wrapper [hqq/backends/torchao.py:336-338]()
5. Preserves all LoRA parameters and training capability

This allows fine-tuned LoRA adapters to work seamlessly with TorchAO-optimized base layers.

Sources: [hqq/backends/torchao.py:299-339]()

---

## PyTorch Version Compatibility

The backend handles different PyTorch versions for weight packing:

**PyTorch < 2.5:**
- Weights stored as int32 without additional packing
- Direct conversion to int4pack format [hqq/backends/torchao.py:193-195]()

**PyTorch >= 2.5:**
- Additional uint8 packing step applied [hqq/backends/torchao.py:231-233]()
- Combines adjacent 4-bit values: `(W_q[::, ::2] << 4 | W_q[::, 1::2])`
- Reduces memory footprint further

The version detection is automatic: `float(torch.__version__[:3]) >= 2.5`

Sources: [hqq/backends/torchao.py:231-233]()

---

## Summary

The TorchAO backend provides a production-ready path for deploying 4-bit HQQ models with optimized inference performance on modern NVIDIA GPUs. Key points:

**Strengths:**
- Native PyTorch integration (no external dependencies)
- Excellent performance for small batch inference
- Simple activation through `prepare_for_inference`
- Automatic fallback for incompatible layers
- Full LoRA compatibility

**Trade-offs:**
- Limited to 4-bit quantization
- Requires specific configuration (axis=1, bfloat16)
- Optimized for Ada GPUs specifically

**Recommended Usage:**
- Production deployment of 4-bit models
- Small batch size inference workloads
- RTX 4090 or similar Ada GPU hardware
- Scenarios requiring stable PyTorch-native performance

For maximum flexibility across different bit-widths and configurations, consider [GemLite Backend](#8.4). For axis=0 quantization, use [PyTorch and ATEN Backends](#8.1).

Sources: [Readme.md:129-156](), [hqq/backends/torchao.py:1-11]()

---

# Page: BitBlas Backend

# BitBlas Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/backends/bitblas.py](hqq/backends/bitblas.py)

</details>



## Purpose and Scope

This document describes the BitBlas backend integration for HQQ quantization. BitBlas is a hardware-optimized inference backend that provides high-performance matrix multiplication for 4-bit, 2-bit, and 1-bit quantized models on NVIDIA GPUs (specifically 3090/4090 series). This backend converts `HQQLinear` layers to use Microsoft's [BitBLAS library](https://github.com/microsoft/BitBLAS) for accelerated inference.

For general backend selection and usage, see [Backend Selection with prepare_for_inference](#6.1). For native backend implementations, see [PyTorch and ATEN Backends](#8.1). For other optimized backends, see [TorchAO Backend](#8.2) and [GemLite Backend](#8.4).

**Sources:** [Readme.md:1-273](), [hqq/backends/bitblas.py:1-208]()

## Overview

The BitBlas backend provides fused, optimized kernels for low-bit quantized matrix multiplication. It targets specific quantization configurations (4/2/1-bit with axis=1) and offers significant performance improvements over native PyTorch implementations on compatible hardware. The backend is enabled via the `prepare_for_inference` function after model quantization.

```mermaid
graph TB
    QUANTIZED["Quantized Model<br/>HQQLinear layers"]
    PREPARE["prepare_for_inference<br/>backend='bitblas'"]
    CHECK{"Validation<br/>Check constraints"}
    CONVERT["patch_hqq_to_bitblas<br/>Layer conversion"]
    BITBLAS_LAYER["HQQLinearBitBlas<br/>Optimized layer"]
    FALLBACK["Keep HQQLinear<br/>Use native backend"]
    
    QUANTIZED --> PREPARE
    PREPARE --> CHECK
    CHECK -->|"Valid config"| CONVERT
    CHECK -->|"Invalid config"| FALLBACK
    CONVERT --> BITBLAS_LAYER
    
    style QUANTIZED fill:#f9f9f9
    style BITBLAS_LAYER fill:#f9f9f9
```

**Diagram: BitBlas Backend Activation Flow**

**Sources:** [hqq/backends/bitblas.py:205-208](), [Readme.md:139-156]()

## Configuration Constraints

The BitBlas backend only supports specific quantization configurations. These constraints are validated by the `HQQLinearBitBlas.check` method before conversion.

### Supported Configurations

| Parameter | Supported Values | Notes |
|-----------|-----------------|-------|
| `nbits` | 4, 2, 1 | Bit precision for quantized weights |
| `axis` | 1 | Quantization axis (axis=0 not supported) |
| `compute_dtype` | `torch.float16` | Only float16 supported, not bfloat16 |
| `group_size` | None, 32, 64, 128, 256 | Number of elements per quantization group |

### Hardware Requirements

- **GPU**: NVIDIA 3090 or 4090 series
- **CUDA**: Compatible CUDA installation
- **BitBLAS Library**: Must be installed separately

### Example Configuration

```python
# Valid configuration for BitBlas
quant_config = BaseQuantizeConfig(
    nbits=4,
    group_size=128,
    axis=1  # Required for BitBlas
)

# Enable BitBlas backend after quantization
from hqq.utils.patching import prepare_for_inference
prepare_for_inference(model, backend="bitblas")
```

**Sources:** [hqq/backends/bitblas.py:126-133](), [Readme.md:147-153]()

## Architecture and Components

The BitBlas backend consists of three main components: the custom operator, the layer wrapper, and the patching system.

```mermaid
graph TB
    subgraph "Core Components"
        CUSTOM_OP["Custom Operator<br/>hqq::matmul_bitblas<br/>torch.library.custom_op"]
        FAKE_OP["Fake Implementation<br/>matmul_bitblas_fake<br/>For torch.compile"]
        WRAPPER["HQQLinearBitBlas<br/>torch.nn.Module"]
        ENG_CACHE["ENG_CACHE<br/>Cached matmul configs"]
    end
    
    subgraph "Patching System"
        PATCH_FUNC["patch_hqq_to_bitblas<br/>Layer conversion"]
        REPLACE_FUNC["replace_with_bitblas<br/>Model-level patching"]
        PATCH_LINEAR["patch_linearlayers<br/>Iterate all layers"]
    end
    
    subgraph "BitBLAS Library"
        MATMUL_CONFIG["bitblas.MatmulConfig<br/>Configuration"]
        MATMUL_ENG["bitblas.Matmul<br/>Execution engine"]
    end
    
    WRAPPER --> CUSTOM_OP
    CUSTOM_OP --> ENG_CACHE
    ENG_CACHE --> MATMUL_ENG
    WRAPPER --> MATMUL_CONFIG
    MATMUL_CONFIG --> MATMUL_ENG
    
    REPLACE_FUNC --> PATCH_LINEAR
    PATCH_LINEAR --> PATCH_FUNC
    PATCH_FUNC --> WRAPPER
    
    style CUSTOM_OP fill:#f9f9f9
    style WRAPPER fill:#f9f9f9
```

**Diagram: BitBlas Backend Architecture**

**Sources:** [hqq/backends/bitblas.py:18-37](), [hqq/backends/bitblas.py:39-163](), [hqq/backends/bitblas.py:165-208]()

### HQQLinearBitBlas Class

The `HQQLinearBitBlas` class is the core layer implementation that wraps BitBlas operations. It inherits from `torch.nn.Module` and provides a compatible interface with `HQQLinear`.

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `W_q` | Tensor | Transformed quantized weights in BitBlas format |
| `scale` | Tensor | Scaling factors (reshaped to BitBlas layout) |
| `zero` | Tensor | Zero-point values (reshaped to BitBlas layout) |
| `matmul_eng` | bitblas.Matmul | Cached matmul engine instance |
| `eng_tag` | str | Cache key for engine reuse |
| `group_size` | int | Elements per quantization group |
| `nbits` | int | Bit precision (4, 2, or 1) |

**Initialization Process:**

1. Extract metadata from original `HQQLinear` layer [hqq/backends/bitblas.py:52-62]()
2. Unpack quantized weights [hqq/backends/bitblas.py:64]()
3. Handle `group_size=None` by reshaping to `group_size=128` [hqq/backends/bitblas.py:68-73]()
4. Create `bitblas.MatmulConfig` with layer specifications [hqq/backends/bitblas.py:89-104]()
5. Retrieve or create cached matmul engine [hqq/backends/bitblas.py:106-111]()
6. Transform weights to BitBlas format [hqq/backends/bitblas.py:113]()
7. Reshape metadata tensors to BitBlas layout [hqq/backends/bitblas.py:114-115]()

**Sources:** [hqq/backends/bitblas.py:39-124]()

### Custom Operator: hqq::matmul_bitblas

The backend implements a custom PyTorch operator to enable proper integration with `torch.compile` and other PyTorch optimization features.

```mermaid
graph LR
    INPUT["Input Tensor x"]
    RESHAPE1["Reshape to 2D<br/>[-1, in_features]"]
    MATMUL["BitBlas Matmul<br/>ENG_CACHE[eng_tag]"]
    RESHAPE2["Reshape to output<br/>[..., out_features]"]
    OUTPUT["Output Tensor"]
    
    INPUT --> RESHAPE1
    RESHAPE1 --> MATMUL
    MATMUL --> RESHAPE2
    RESHAPE2 --> OUTPUT
    
    FAKE["Fake Implementation<br/>matmul_bitblas_fake<br/>Returns empty tensor"]
    
    style MATMUL fill:#f9f9f9
    style FAKE fill:#f9f9f9
```

**Diagram: Custom Operator Data Flow**

The custom operator is registered using PyTorch's library API:
- **Real implementation** (`matmul_bitblas`): Performs actual computation using cached BitBlas engine [hqq/backends/bitblas.py:18-27]()
- **Fake implementation** (`matmul_bitblas_fake`): Returns appropriately shaped empty tensor for graph tracing [hqq/backends/bitblas.py:30-36]()

**Sources:** [hqq/backends/bitblas.py:18-37](), [hqq/backends/bitblas.py:146-150]()

## Engine Caching Mechanism

The BitBlas backend uses a caching strategy to avoid redundant matmul configuration creation, which is computationally expensive.

### Cache Key Generation

The `eng_tag` is constructed from layer parameters: `str(shape) + "_" + str(nbits) + "_" + str(group_size)` [hqq/backends/bitblas.py:84-86](). This ensures that layers with identical configurations share the same matmul engine.

### ENG_CACHE Dictionary

The class-level `ENG_CACHE` dictionary stores `bitblas.Matmul` instances keyed by `eng_tag` [hqq/backends/bitblas.py:46](). Before creating a new engine, the code checks if one already exists for the configuration [hqq/backends/bitblas.py:106-109]().

```mermaid
graph TB
    INIT["Layer Initialization"]
    GEN_TAG["Generate eng_tag<br/>shape_nbits_groupsize"]
    CHECK{"eng_tag in<br/>ENG_CACHE?"}
    USE_CACHED["Use cached engine<br/>ENG_CACHE[eng_tag]"]
    CREATE_NEW["Create new engine<br/>bitblas.Matmul"]
    STORE["Store in ENG_CACHE<br/>ENG_CACHE[eng_tag] = engine"]
    ASSIGN["Assign to layer<br/>self.matmul_eng"]
    
    INIT --> GEN_TAG
    GEN_TAG --> CHECK
    CHECK -->|"Yes"| USE_CACHED
    CHECK -->|"No"| CREATE_NEW
    CREATE_NEW --> STORE
    STORE --> ASSIGN
    USE_CACHED --> ASSIGN
    
    style ENG_CACHE fill:#f9f9f9
```

**Diagram: Engine Caching Flow**

**Sources:** [hqq/backends/bitblas.py:46-47](), [hqq/backends/bitblas.py:84-111]()

## Patching and Conversion

The conversion from `HQQLinear` to `HQQLinearBitBlas` is performed through a patching mechanism that traverses the model and replaces compatible layers.

### Patching Functions

```mermaid
graph TB
    MODEL["Quantized Model"]
    REPLACE["replace_with_bitblas<br/>Entry point"]
    PATCH_LINEAR["patch_linearlayers<br/>Iterate all linear layers"]
    PATCH_HQQ["patch_hqq_to_bitblas<br/>Per-layer conversion"]
    
    CHECK_LAYER{"Layer type?"}
    CHECK_VALID{"Valid config?"}
    
    HQQLINEAR["HQQLinear"]
    HQQLORA["HQQLinearLoRA"]
    OTHER["Other Layer"]
    
    CONVERT["Create HQQLinearBitBlas"]
    CLEANUP["Delete old layer<br/>torch.cuda.empty_cache"]
    WRAP_LORA["Wrap in LoRA<br/>layer.linear_layer = new"]
    SKIP["Skip conversion<br/>Return original"]
    
    MODEL --> REPLACE
    REPLACE --> PATCH_LINEAR
    PATCH_LINEAR --> PATCH_HQQ
    PATCH_HQQ --> CHECK_LAYER
    
    CHECK_LAYER -->|"HQQLinear"| HQQLINEAR
    CHECK_LAYER -->|"HQQLinearLoRA"| HQQLORA
    CHECK_LAYER -->|"Other"| OTHER
    
    HQQLINEAR --> CHECK_VALID
    HQQLORA --> CHECK_VALID
    OTHER --> SKIP
    
    CHECK_VALID -->|"Valid"| CONVERT
    CHECK_VALID -->|"Invalid"| SKIP
    
    CONVERT --> CLEANUP
    CLEANUP -->|"HQQLinear"| DONE["Return new layer"]
    CLEANUP -->|"HQQLinearLoRA"| WRAP_LORA
    WRAP_LORA --> DONE
    
    style CONVERT fill:#f9f9f9
```

**Diagram: Layer Patching Process**

### patch_hqq_to_bitblas Function

This function handles individual layer conversion [hqq/backends/bitblas.py:174-202]():

1. **Extract HQQ layer**: Handle both `HQQLinear` and `HQQLinearLoRA` types [hqq/backends/bitblas.py:175-182]()
2. **Validate configuration**: Call `HQQLinearBitBlas.check` to verify constraints [hqq/backends/bitblas.py:184-186]()
3. **Create BitBlas layer**: Initialize `HQQLinearBitBlas` with validated layer [hqq/backends/bitblas.py:188]()
4. **Clean up**: Delete old tensors and clear CUDA cache [hqq/backends/bitblas.py:190-194]()
5. **Return result**: Either new layer directly or wrapped in LoRA [hqq/backends/bitblas.py:196-202]()

**Sources:** [hqq/backends/bitblas.py:166-208]()

## Metadata Transformation

BitBlas requires metadata (scale and zero-point) in a different layout than HQQ's axis=1 format. The transformation handles two cases:

### Standard Group Size

For specified `group_size` values (32, 64, 128, 256), metadata tensors are reshaped from HQQ's format to BitBlas format:

- **HQQ format**: `((in_features * out_features) // group_size, 1)` [hqq/backends/bitblas.py:79-82]()
- **BitBlas format**: `(out_features, in_features // group_size)` [hqq/backends/bitblas.py:75-78]()

The reshape is performed using `.view()` [hqq/backends/bitblas.py:114-115]().

### group_size=None Case

When `group_size=None`, the metadata must be transformed:

1. Default to `group_size=128` [hqq/backends/bitblas.py:70]()
2. Reshape weight matrix [hqq/backends/bitblas.py:71]()
3. Expand metadata using `reshape_meta_axis1` method [hqq/backends/bitblas.py:72-73]()

The `reshape_meta_axis1` method [hqq/backends/bitblas.py:118-124]():
- Repeats metadata across feature dimension
- Reshapes to original weight shape
- Averages groups to create new group structure
- Returns as non-trainable parameter

**Sources:** [hqq/backends/bitblas.py:68-124]()

## Forward Pass Implementation

The `HQQLinearBitBlas` layer implements standard `forward` and `matmul` methods compatible with PyTorch's execution model.

### Matmul Method

The matmul operation uses the custom operator [hqq/backends/bitblas.py:146-150]():

```python
def matmul(self, x: Tensor) -> Tensor:
    return matmul_bitblas(
        x.to(self.device), 
        self.W_q, 
        self.scale, 
        self.zero, 
        self.out_features, 
        self.eng_tag
    )
```

This delegates to the `hqq::matmul_bitblas` custom operator, which:
1. Reshapes input to 2D [hqq/backends/bitblas.py:22-23]()
2. Calls cached BitBlas engine [hqq/backends/bitblas.py:24]()
3. Reshapes output back to original dimensions [hqq/backends/bitblas.py:25-26]()

### Forward Method

The forward pass adds bias if present [hqq/backends/bitblas.py:158-162]():

```python
def forward(self, x: Tensor) -> Tensor:
    out = self.matmul(x)
    if self.bias is not None:
        out += self.bias
    return out
```

### Dequantization

The `dequantize` method reconstructs full-precision weights by multiplying with an identity matrix [hqq/backends/bitblas.py:153-156]():

```python
def dequantize(self) -> Tensor:
    return self.matmul(
        torch.eye(self.in_features, dtype=self.compute_dtype, device=self.device)
    )[: self.in_features].t()
```

**Sources:** [hqq/backends/bitblas.py:146-162]()

## BitBLAS MatmulConfig

The `bitblas.MatmulConfig` defines the matrix multiplication configuration for the BitBlas library [hqq/backends/bitblas.py:89-104]().

### Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `M` | `[1]` | Batch size(s), defaults to single sequence |
| `N` | `out_features` | Output dimension |
| `K` | `in_features` | Input dimension |
| `A_dtype` | `"float16"` | Input activation dtype |
| `W_dtype` | `"uint4"/"uint2"/"uint1"` | Weight dtype based on nbits |
| `accum_dtype` | `"float16"` | Accumulation dtype |
| `out_dtype` | `"float16"` | Output dtype |
| `layout` | `"nt"` | Non-transposed layout |
| `with_bias` | `False` | Bias handled separately |
| `group_size` | Layer-specific | Quantization group size |
| `with_scaling` | `True` | Use scaling factors |
| `with_zeros` | `True` | Use zero-points |
| `zeros_mode` | `"original"` | Zero-point mode |

The dtype for weights is mapped from bit precision [hqq/backends/bitblas.py:40-44]():
- 4-bit → `"uint4"`
- 2-bit → `"uint2"`
- 1-bit → `"uint1"`

**Sources:** [hqq/backends/bitblas.py:40-104]()

## Performance Considerations

### Memory Management

The conversion process includes explicit memory cleanup:
- Delete original weight tensors [hqq/backends/bitblas.py:190-193]()
- Clear CUDA cache after conversion [hqq/backends/bitblas.py:116](), [hqq/backends/bitblas.py:194]()
- Use `del` statements to free references

### Engine Reuse

The caching mechanism significantly reduces initialization overhead:
- Configuration creation is expensive, done once per unique configuration
- Multiple layers with same dimensions share single engine
- Cache persists across model instances

### torch.compile Compatibility

The custom operator design enables `torch.compile` integration:
- Fake implementation provides graph tracing [hqq/backends/bitblas.py:30-36]()
- Real implementation executes actual computation [hqq/backends/bitblas.py:18-27]()
- No dynamic control flow in forward pass

**Sources:** [hqq/backends/bitblas.py:46-47](), [hqq/backends/bitblas.py:190-194]()

## Limitations and Fallback

The BitBlas backend has strict constraints. When layers don't meet requirements, the patching system skips conversion and prints a warning message [hqq/backends/bitblas.py:184-186]().

### Automatic Fallback

Invalid configurations result in:
1. Warning message: `"Skipping BitBLas conversion for [layer_name]"` [hqq/backends/bitblas.py:185]()
2. Layer remains as `HQQLinear` with native backend
3. Model continues to function with mixed backends

### Common Reasons for Fallback

- `axis=0` (only axis=1 supported)
- `compute_dtype=bfloat16` (only float16 supported)
- `nbits` not in [1, 2, 4]
- `group_size` not in [None, 32, 64, 128, 256]
- Incompatible GPU architecture

### LoRA Support

The patching system properly handles `HQQLinearLoRA` layers:
- Extracts base `HQQLinear` from LoRA wrapper [hqq/backends/bitblas.py:178-179]()
- Converts base layer to BitBlas [hqq/backends/bitblas.py:188]()
- Wraps converted layer back in LoRA structure [hqq/backends/bitblas.py:199-202]()
- LoRA adapters continue to work on top of BitBlas layers

**Sources:** [hqq/backends/bitblas.py:126-133](), [hqq/backends/bitblas.py:174-202]()

## Usage Example

```python
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference

# Load model
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-7b-hf",
    torch_dtype=torch.float16
)

# Quantize with BitBlas-compatible config
quant_config = BaseQuantizeConfig(
    nbits=4,
    group_size=128,
    axis=1  # Required for BitBlas
)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=torch.float16,  # Required for BitBlas
    device='cuda'
)

# Enable BitBlas backend
prepare_for_inference(model, backend="bitblas")

# Run inference
outputs = model.generate(input_ids, max_length=100)
```

**Sources:** [Readme.md:102-153](), [hqq/backends/bitblas.py:1-208]()

---

# Page: GemLite Backend

# GemLite Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/utils/aria.py](hqq/utils/aria.py)
- [hqq/utils/vllm.py](hqq/utils/vllm.py)

</details>



## Purpose and Scope

This document describes the GemLite backend for HQQ quantized models. GemLite is an optimized inference backend that provides high-performance matrix multiplication kernels for low-bit quantized weights using Triton. It supports a wide range of quantization formats (1, 2, 4, and 8 bits) with various activation precisions.

For general backend selection and the `prepare_for_inference` function, see [Backend Selection with prepare_for_inference](#6.1). For information about other backends like TorchAO and BitBlas, see [TorchAO Backend](#8.2) and [BitBlas Backend](#8.3).

**Sources:** [Readme.md:147-153](), [hqq/utils/vllm.py:72-103]()

---

## Overview

GemLite is an external library ([https://github.com/mobiusml/gemlite](https://github.com/mobiusml/gemlite)) that provides optimized Triton-based kernels for quantized matrix multiplication. It is the most flexible HQQ backend, supporting:

- **Bit widths**: 1, 2, 4, and 8 bits
- **Activation types**: INT8, FP8, MXFP8, MXFP4, NVFP4, and FP16
- **Weight types**: INT, FP8, MXFP8, MXFP4, NVFP4
- **Quantization axis**: axis=1 only (column-wise quantization)
- **Compute dtypes**: float16 and bfloat16

GemLite is the default backend for vLLM integration and can be used standalone via the `prepare_for_inference` function.

**Sources:** [Readme.md:147-153](), [hqq/utils/vllm.py:472-507]()

---

## Availability and Installation

GemLite is an optional dependency and must be installed separately:

```bash
pip install gemlite
```

The HQQ library checks for GemLite availability at import time. If not available, HQQ logs a warning and falls back to native backends when GemLite is requested.

**Sources:** [hqq/utils/vllm.py:72-103]()

### Availability Check

```mermaid
graph TB
    IMPORT["Import gemlite at module load"]
    CHECK{"Import successful?"}
    SET_FLAG["Set gemlite_is_available = True"]
    LOG_WARNING["Log warning message<br/>Set gemlite_is_available = False"]
    FALLBACK["Runtime: Fall back to<br/>native backends if needed"]
    
    IMPORT --> CHECK
    CHECK -->|Yes| SET_FLAG
    CHECK -->|No| LOG_WARNING
    LOG_WARNING --> FALLBACK
```

**Sources:** [hqq/utils/vllm.py:72-103]()

---

## Supported Configurations

### Constraints

| Parameter | Requirement | Notes |
|-----------|-------------|-------|
| `nbits` | 1, 2, 4, or 8 | Full range supported |
| `axis` | 1 only | Column-wise quantization required |
| `compute_dtype` | float16 or bfloat16 | Both supported |
| `group_size` | Flexible | Any valid group_size |

Unlike TorchAO (4-bit only) and BitBlas (4/2-bit only), GemLite supports the full spectrum of quantization bit widths that HQQ offers.

**Sources:** [Readme.md:147-148](), [hqq/utils/vllm.py:482-483]()

### Quantization Modes

GemLite supports multiple quantization modes, particularly useful in vLLM integration:

#### 8-bit Modes

| Mode | Description | Processor |
|------|-------------|-----------|
| `int8_weightonly` | A16W8 - INT8 weight only | `A16W8` |
| `int8_dynamic` | A8W8 - INT8 × INT8 dynamic | `A8W8_int8_dynamic` |
| `fp8_dynamic` | A8W8 - FP8 × FP8 dynamic | `A8W8_fp8_dynamic` |
| `mxfp8_dynamic` (no group) | A8W8 - MXFP8 × MXFP8 (post_scale=True) | `A8W8_MXFP_dynamic` |
| `mxfp8_dynamic` (with group) | A8W8 - MXFP8 × MXFP8 (post_scale=False) | `A8W8_MXFP_dynamic` |

#### 4-bit Modes

| Mode | Description | Processor |
|------|-------------|-----------|
| `int4_weightonly` | A16W4 - HQQ weight only | `A16Wn` |
| `mxfp4_weightonly` | A16W4 - MXFP4 weight only | `A16W4_MXFP` |
| `mxfp8_dynamic` (4-bit) | A8W4 - MXFP8 × MXFP4 dynamic | `A8W4_MXFP_dynamic` |
| `mxfp4_dynamic` | A4W4 - MXFP4 × MXFP4 dynamic | `A4W4_MXFP_dynamic` |
| `nvfp4_dynamic` | A4W4 - NVFP4 × NVFP4 dynamic | `A4W4_NVFP_dynamic` |

**Sources:** [hqq/utils/vllm.py:701-778]()

---

## Integration Methods

### Direct Integration via prepare_for_inference

The simplest way to use GemLite is through the `prepare_for_inference` function after quantizing a model:

```python
from hqq.utils.patching import prepare_for_inference

# After quantizing your model
prepare_for_inference(model, backend="gemlite")
```

This patches all `HQQLinear` layers in the model to use GemLite's optimized kernels.

**Sources:** [Readme.md:147-148]()

### Integration Architecture

```mermaid
graph TB
    subgraph "User Code"
        MODEL["Quantized Model<br/>(HQQLinear layers)"]
        PREPARE["prepare_for_inference(model, backend='gemlite')"]
    end
    
    subgraph "Patching System"
        PATCH_FN["patch_hqq_to_gemlite"]
        ITERATE["Iterate over all modules"]
        CHECK{"Is HQQLinear?"}
    end
    
    subgraph "Layer Conversion"
        EXTRACT["Extract W_q, scale, zero"]
        CREATE_GL["GemLiteLinear(...)"]
        PACK["gemlite_linear.pack(...)"]
        REPLACE["Replace HQQLinear<br/>with GemLiteLinear"]
    end
    
    subgraph "GemLite Library"
        GEMLITE_LINEAR["GemLiteLinear"]
        TRITON_KERNELS["Optimized Triton Kernels"]
    end
    
    MODEL --> PREPARE
    PREPARE --> PATCH_FN
    PATCH_FN --> ITERATE
    ITERATE --> CHECK
    CHECK -->|Yes| EXTRACT
    CHECK -->|No| ITERATE
    EXTRACT --> CREATE_GL
    CREATE_GL --> PACK
    PACK --> REPLACE
    
    CREATE_GL --> GEMLITE_LINEAR
    GEMLITE_LINEAR --> TRITON_KERNELS
```

**Sources:** [hqq/utils/vllm.py:508-545]()

---

## vLLM Integration

GemLite is deeply integrated with vLLM as the default backend for HQQ quantization. There are two primary use cases:

### 1. Pre-quantized Models

For models that are already quantized with HQQ, vLLM can load them directly using the GemLite backend:

```python
from vllm import LLM

# The model must be saved with HQQ quantization
llm = LLM("path/to/hqq-quantized-model")
```

The quantization configuration is detected from the model's `quantize_config.json` file and mapped to the appropriate backend.

**Sources:** [hqq/utils/vllm.py:502-507]()

### 2. On-the-Fly Quantization

GemLite supports on-the-fly quantization where models are quantized during loading:

```python
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant
from vllm import LLM

# Configure on-the-fly quantization
set_vllm_onthefly_hqq_quant(
    weight_bits=4, 
    group_size=128, 
    quant_mode='int4_weightonly',
    skip_modules=['lm_head', 'visual', 'vision']
)

# Load and quantize
llm = LLM("meta-llama/Llama-3.2-3B-Instruct", 
          max_model_len=4096, 
          gpu_memory_utilization=0.80, 
          dtype=torch.float16)
```

**Sources:** [Readme.md:196-219](), [hqq/utils/vllm.py:836-868]()

---

## vLLM Backend Configuration

### Backend Selection Hierarchy

```mermaid
graph TB
    START["vLLM Model Loading"]
    CHECK_CONFIG{"Check quantization<br/>config tag"}
    
    subgraph "Pre-quantized Path"
        HQQ_GEMLITE["'hqq_gemlite' tag"]
        HQQ_TORCH["'hqq_torch' tag"]
        HQQ_MARLIN["'hqq_marlin' tag"]
    end
    
    subgraph "On-the-fly Path"
        ONTHEFLY["'hqq_onthefly' tag"]
        PROCESS["HQQOnTheFlyMethod"]
        SELECT_BACKEND{"DEFAULT_VLLM_HQQ_BACKEND"}
    end
    
    subgraph "Backend Classes"
        GL_CONFIG["HQQGemLiteConfig"]
        GL_LINEAR["HQQGemLiteVLLMLinear"]
        PT_CONFIG["HQQPytorchConfig"]
        PT_LINEAR["HQQPytorchVLLMLinear"]
    end
    
    START --> CHECK_CONFIG
    CHECK_CONFIG --> HQQ_GEMLITE
    CHECK_CONFIG --> HQQ_TORCH
    CHECK_CONFIG --> HQQ_MARLIN
    CHECK_CONFIG --> ONTHEFLY
    
    HQQ_GEMLITE --> GL_CONFIG
    HQQ_TORCH --> PT_CONFIG
    
    GL_CONFIG --> GL_LINEAR
    PT_CONFIG --> PT_LINEAR
    
    ONTHEFLY --> PROCESS
    PROCESS --> SELECT_BACKEND
    SELECT_BACKEND -->|GEMLITE| GL_LINEAR
    SELECT_BACKEND -->|PYTORCH| PT_LINEAR
```

**Sources:** [hqq/utils/vllm.py:174-507](), [hqq/utils/vllm.py:564-571]()

### Configuration Classes

#### HQQGemLiteConfig

The `HQQGemLiteConfig` class defines the configuration for pre-quantized models using GemLite:

- Inherits from `HQQBaseVLLMConfig`
- Enforces `axis=1` constraint
- Registers as `'hqq_gemlite'` quantization config
- Returns `HQQGemLiteVLLMLinear` as the quantization method

**Sources:** [hqq/utils/vllm.py:472-507]()

#### HQQGemLiteVLLMLinear

The `HQQGemLiteVLLMLinear` class implements the actual linear layer using GemLite:

**Key Methods:**

1. **`create_weights`** (inherited from `HQQBaseVLLMLinear`): Creates parameter placeholders for `W_q`, `scale`, and `zero`

2. **`process_weights_after_loading`**: Converts loaded HQQ weights to GemLite format
   - Unpacks quantized weights from HQQ format
   - Creates a `GemLiteLinear` instance
   - Calls `gemlite_linear.pack()` to prepare weights for Triton kernels
   - Deletes original HQQ parameters to save memory

3. **`apply`**: Forward pass implementation
   - Simply calls `layer.gemlite_linear(x)`
   - Adds bias if present

**Sources:** [hqq/utils/vllm.py:508-559]()

---

## Weight Processing Pipeline

### From HQQ to GemLite

```mermaid
graph TB
    subgraph "vLLM Weight Loading"
        LOAD_SAFETENSORS["Load from safetensors"]
        PACKED_WEIGHTS["W_q (packed int32)<br/>scale (float16/bfloat16)<br/>zero (float16/bfloat16)"]
    end
    
    subgraph "HQQweightParameter Loading"
        PARAM_CLASS["HQQweightParameter"]
        UNPACK_HQQ["Quantizer.unpack()"]
        GPTQ_PACK["gptq_pack()<br/>(using gemlite.bitpack)"]
    end
    
    subgraph "GemLite Conversion"
        UNPACK_ROWS["unpack_rows()<br/>(gemlite.bitpack.unpack_over_rows_triton)"]
        RESHAPE["Reshape to<br/>(out_features, in_features)"]
        CREATE_GEMLITE["GemLiteLinear(...)"]
        PACK_GEMLITE["gemlite_linear.pack()"]
    end
    
    subgraph "Runtime"
        TRITON_KERNEL["Optimized Triton matmul"]
    end
    
    LOAD_SAFETENSORS --> PACKED_WEIGHTS
    PACKED_WEIGHTS --> PARAM_CLASS
    PARAM_CLASS --> UNPACK_HQQ
    UNPACK_HQQ --> GPTQ_PACK
    
    GPTQ_PACK --> UNPACK_ROWS
    UNPACK_ROWS --> RESHAPE
    RESHAPE --> CREATE_GEMLITE
    CREATE_GEMLITE --> PACK_GEMLITE
    
    PACK_GEMLITE --> TRITON_KERNEL
```

**Sources:** [hqq/utils/vllm.py:109-151](), [hqq/utils/vllm.py:517-545]()

### Optimized Packing Functions

When GemLite is available, HQQ uses its optimized packing and unpacking functions:

#### `gptq_pack` (lines 80-88)
- Replaces the standard GPTQ packing with GemLite's Triton implementation
- Uses `gemlite.bitpack.pack_weights_over_rows_triton`
- Significantly faster than CPU-based packing
- Packing bitwidth: 32 (packs into int32)

#### `unpack_rows` (lines 91-99)
- Replaces standard unpacking with Triton implementation
- Uses `gemlite.bitpack.unpack_over_rows_triton`
- Returns unpacked weights in specified dtype (typically uint8)

**Sources:** [hqq/utils/vllm.py:80-99]()

---

## On-the-Fly Quantization Implementation

The `HQQOnTheFlyMethod` class enables quantization during model loading in vLLM. This is particularly useful for:
- Reducing model storage requirements (store FP16, quantize on load)
- Experimenting with different quantization settings without re-quantizing
- Supporting exotic quantization formats (MXFP, NVFP)

### Quantization Flow

```mermaid
graph TB
    subgraph "Model Loading"
        LOAD_FP["Load FP16/BF16 weights"]
        CREATE_PARAM["Create weight parameter"]
    end
    
    subgraph "process_weights_after_loading"
        GET_CONFIG["Get weight_bits, group_size,<br/>quant_mode from config"]
        CHECK_BITS{"weight_bits?"}
    end
    
    subgraph "8-bit Path"
        CHECK_MODE_8{"quant_mode?"}
        DYNAMIC_8["'dynamic' in mode"]
        WEIGHTONLY_8["weight-only mode"]
        SELECT_PROC_8["Select processor:<br/>A8W8_int8_dynamic<br/>A8W8_fp8_dynamic<br/>A8W8_MXFP_dynamic<br/>A16W8_MXFP<br/>A16W8"]
        CREATE_GL_8["processor.from_linear()"]
    end
    
    subgraph "4-bit Path"
        CHECK_MODE_4{"MXFP/NVFP<br/>or INT?"}
        MXFP_PATH["MXFP/NVFP processors:<br/>A8W4_MXFP_dynamic<br/>A4W4_MXFP_dynamic<br/>A16W4_MXFP<br/>A4W4_NVFP_dynamic"]
        INT_PATH["HQQLinear.from_weights()<br/>then A16Wn processor"]
        CREATE_GL_4["processor.from_linear()<br/>or from_hqqlinear()"]
    end
    
    subgraph "Finalization"
        COMPILE["torch.compile(forward)"]
        CLEANUP["Delete FP weights"]
    end
    
    LOAD_FP --> CREATE_PARAM
    CREATE_PARAM --> GET_CONFIG
    GET_CONFIG --> CHECK_BITS
    
    CHECK_BITS -->|8| CHECK_MODE_8
    CHECK_MODE_8 --> DYNAMIC_8
    CHECK_MODE_8 --> WEIGHTONLY_8
    DYNAMIC_8 --> SELECT_PROC_8
    WEIGHTONLY_8 --> SELECT_PROC_8
    SELECT_PROC_8 --> CREATE_GL_8
    
    CHECK_BITS -->|4| CHECK_MODE_4
    CHECK_MODE_4 --> MXFP_PATH
    CHECK_MODE_4 --> INT_PATH
    MXFP_PATH --> CREATE_GL_4
    INT_PATH --> CREATE_GL_4
    
    CREATE_GL_8 --> COMPILE
    CREATE_GL_4 --> COMPILE
    COMPILE --> CLEANUP
```

**Sources:** [hqq/utils/vllm.py:685-801]()

### GemLite Processor Classes

GemLite provides helper classes for different quantization schemes:

| Processor | Quantization Scheme | Usage |
|-----------|---------------------|-------|
| `A16W8` | 16-bit activation, 8-bit weight | Weight-only quantization |
| `A16W8_MXFP` | 16-bit activation, MXFP8 weight | MXFP weight-only |
| `A8W8_int8_dynamic` | 8-bit × 8-bit INT8 | Dynamic quantization |
| `A8W8_fp8_dynamic` | 8-bit × 8-bit FP8 | FP8 dynamic quantization |
| `A8W8_MXFP_dynamic` | 8-bit × 8-bit MXFP8 | MXFP8 dynamic quantization |
| `A16Wn` | 16-bit activation, n-bit weight | Generic weight-only (1/2/4-bit) |
| `A16W4_MXFP` | 16-bit activation, MXFP4 weight | MXFP4 weight-only |
| `A8W4_MXFP_dynamic` | 8-bit × 4-bit MXFP | Mixed precision MXFP |
| `A4W4_MXFP_dynamic` | 4-bit × 4-bit MXFP | Full MXFP4 |
| `A4W4_NVFP_dynamic` | 4-bit × 4-bit NVFP | Full NVFP4 |

**Sources:** [hqq/utils/vllm.py:701-778]()

### Conversion Methods

GemLite processors support two conversion methods:

1. **`from_linear(torch.nn.Linear)`**: Converts a standard PyTorch Linear layer
   - Used for FP8/MXFP quantization modes
   - Direct quantization from FP16/BF16 weights

2. **`from_hqqlinear(HQQLinear)`**: Converts an HQQLinear layer
   - Used for INT quantization modes
   - First quantizes with HQQ, then converts to GemLite format

**Sources:** [hqq/utils/vllm.py:770-777]()

---

## Error Handling and Fallbacks

GemLite integration includes robust error handling:

### Import-time Fallback

If GemLite cannot be imported, a warning is logged and the system falls back gracefully:

```python
try:
    import gemlite
    from gemlite import DType, GemLiteLinear
    from gemlite.core import TORCH_TO_DTYPE
    gemlite_is_available = True
except Exception as e:
    logger.warning("Gemlite backend not available. Make sure the lib installed...")
    gemlite_is_available = False
```

**Sources:** [hqq/utils/vllm.py:72-103]()

### Runtime Fallback in vLLM

In vLLM configurations, if GemLite conversion fails, the system falls back to PyTorch backend:

```python
# In HQQGemLiteConfig.get_quant_method()
try:
    return HQQGemLiteVLLMLinear(self)
except:
    return HQQPytorchVLLMLinear(self)
```

**Sources:** [hqq/utils/vllm.py:495-499]()

### On-the-Fly Quantization Fallback

During on-the-fly quantization, if GemLite processing fails, the system logs an error and falls back to HQQLinear:

```python
try:
    layer.quant_layer = processor.from_hqqlinear(layer.quant_layer)
except Exception:
    logger.error(f'Failed A16Wn gemlite conversion, using Pytorch backend. weights.shape={shape}')
```

**Sources:** [hqq/utils/vllm.py:770-777]()

---

## Performance Characteristics

GemLite offers several performance advantages:

### Strengths

1. **Wide Bit-width Support**: Unlike other backends, GemLite supports 1, 2, 4, and 8-bit quantization
2. **Flexible Activation Types**: Supports INT8, FP8, MXFP formats for activations
3. **Triton Optimization**: Uses optimized Triton kernels for modern GPUs
4. **Default vLLM Backend**: Thoroughly tested and optimized for production inference
5. **Fast Packing**: Optimized bitpacking operations reduce quantization overhead

### Considerations

1. **External Dependency**: Requires separate GemLite installation
2. **Axis Constraint**: Only supports `axis=1` (column-wise quantization)
3. **GPU-only**: Requires CUDA-capable GPU
4. **Memory Overhead**: Conversion process temporarily increases memory usage

### Expected Performance

Based on the README, you should expect approximately **~158 tokens/sec** with a Llama3-8B 4-bit quantized model on an RTX 4090 GPU when using GemLite backend.

**Sources:** [Readme.md:153]()

---

## Usage Examples

### Example 1: Basic GemLite Backend

```python
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig
from hqq.utils.patching import prepare_for_inference
import torch

# Load model
model = AutoHQQHFModel.from_pretrained("meta-llama/Llama-3-8B")

# Quantize with 4-bit, axis=1
quant_config = BaseQuantizeConfig(nbits=4, group_size=64, axis=1)
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=torch.float16,
    device='cuda'
)

# Switch to GemLite backend
prepare_for_inference(model, backend="gemlite")

# Model is now ready for inference with GemLite
```

### Example 2: vLLM with On-the-Fly Quantization

```python
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant
from vllm import LLM
import torch

# Configure 4-bit INT quantization
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='int4_weightonly',
    skip_modules=['lm_head']
)

# Load with on-the-fly quantization
llm = LLM(
    "meta-llama/Llama-3.2-3B-Instruct",
    max_model_len=4096,
    dtype=torch.float16
)

# Generate
output = llm.generate(["Hello, how are you?"])
```

### Example 3: vLLM with MXFP8 Dynamic Quantization

```python
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant
from vllm import LLM
import torch

# Configure MXFP8 dynamic quantization (A8W8)
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=32,  # With group_size: post_scale=False
    quant_mode='mxfp8_dynamic',
    skip_modules=['lm_head', 'visual']
)

# Load model
llm = LLM(
    "meta-llama/Llama-3.2-3B-Instruct",
    max_model_len=4096,
    dtype=torch.float16
)
```

**Sources:** [Readme.md:196-219](), [hqq/utils/vllm.py:836-868]()

---

## Comparison with Other Backends

| Feature | GemLite | TorchAO | BitBlas | PyTorch |
|---------|---------|---------|---------|---------|
| Bit widths | 1, 2, 4, 8 | 4 only | 1, 2, 4 | Any |
| Axis support | 1 only | 1 only | 1 only | 0 and 1 |
| Compute dtype | float16, bfloat16 | bfloat16 | float16 | Any |
| Group size | Flexible | Limited | Limited | Any |
| Activation quant | Yes (INT8, FP8, MXFP) | No | No | No |
| CUDA required | Yes | Yes | Yes | No |
| External dependency | Yes | No (PyTorch native) | Yes | No |
| Performance | High | High | High | Medium |
| Default vLLM | Yes | No | No | Yes (fallback) |

**Sources:** [Readme.md:147-153](), [hqq/utils/vllm.py:472-559]()

---

## Summary

GemLite is the most versatile and feature-rich backend for HQQ quantization, offering:

- Comprehensive bit-width support (1-8 bits)
- Multiple quantization formats (INT, FP8, MXFP, NVFP)
- Optimized Triton kernels for high performance
- Deep integration with vLLM for production inference
- Flexible on-the-fly quantization capabilities

It is the recommended backend for production deployments when using vLLM and when working with quantization formats beyond 4-bit INT. The main constraint is the requirement for `axis=1` quantization, which may result in slightly lower quality compared to `axis=0` but enables the use of optimized fused kernels.

**Sources:** [Readme.md:147-153](), [hqq/utils/vllm.py:472-559](), [hqq/utils/vllm.py:564-571]()

---

# Page: CUDA Kernels Implementation

# CUDA Kernels Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [hqq/kernels/hqq_aten_cuda.cpp](hqq/kernels/hqq_aten_cuda.cpp)
- [hqq/kernels/hqq_aten_cuda_kernel.cu](hqq/kernels/hqq_aten_cuda_kernel.cu)
- [hqq/kernels/hqq_aten_torch.cpp](hqq/kernels/hqq_aten_torch.cpp)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



## Purpose and Scope

This page documents the low-level CUDA kernel implementation for HQQ's ATEN backend. These kernels provide hardware-accelerated unpacking and dequantization operations for quantized weights stored in 1 to 8-bit formats. The CUDA kernels are invoked by the ATEN backend and provide significant performance improvements over pure PyTorch implementations for axis=0 quantization.

For information about the ATEN backend that uses these kernels, see [PyTorch and ATEN Backends](#8.1). For general backend selection and usage, see [Backend Selection with prepare_for_inference](#6.1).

**Key Constraints:**
- **Axis Support:** Only axis=0 quantization is supported
- **Device:** GPU execution only (CUDA required)
- **Compilation:** Requires CUDA toolkit and compilation during installation

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:1-429](), [hqq/core/quantize.py:251-268]()

---

## Architecture Overview

The CUDA kernel implementation consists of three main components: kernel implementations, C++ bindings, and PyTorch integration.

### System Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        HQQLinear["HQQLinear<br/>hqq/core/quantize.py"]
        CustomOp["hqq_aten_dequantize<br/>torch.library.custom_op"]
        FakeImpl["hqq_aten_dequantize_fake<br/>Meta tensor implementation"]
    end
    
    subgraph "C++ Binding Layer"
        PyBind["PYBIND11_MODULE<br/>hqq_aten_cuda.cpp"]
        Dispatcher["dequantize()<br/>Dispatch by packing type"]
    end
    
    subgraph "CUDA Kernel Layer"
        Kernel8["dequantize_8bit_u8_kernel<br/>8-bit dequantization"]
        Kernel4["dequantize_4bit_u8_kernel<br/>4-bit unpack + dequantize"]
        Kernel3["dequantize_3bit_32_kernel<br/>3-bit unpack + dequantize"]
        Kernel2["dequantize_2bit_u8_kernel<br/>2-bit unpack + dequantize"]
        Kernel1["dequantize_1bit_u8_kernel<br/>1-bit unpack + dequantize"]
    end
    
    HQQLinear -->|"dequantize_aten()"| CustomOp
    CustomOp --> PyBind
    PyBind --> Dispatcher
    
    Dispatcher -->|"packing='8bit_u8'"| Kernel8
    Dispatcher -->|"packing='4bit_u8'"| Kernel4
    Dispatcher -->|"packing='3bit_32'"| Kernel3
    Dispatcher -->|"packing='2bit_u8'"| Kernel2
    Dispatcher -->|"packing='1bit_u8'"| Kernel1
    
    CustomOp -.->|"compile time"| FakeImpl
```

Sources: [hqq/kernels/hqq_aten_cuda.cpp:1-74](), [hqq/core/quantize.py:252-267]()

---

## Kernel Configuration

### Execution Parameters

The CUDA kernels use fixed configuration parameters optimized for typical GPU architectures:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `BLOCK_SIZE` | 256 | Threads per block for kernel execution |
| `SHARED_SIZE` | 512 | Shared memory size (currently unused) |
| `cdiv(a,b)` | `(a+b-1)/b` | Ceiling division for block calculation |

**Kernel Launch Pattern:**
```cpp
int blocks = cdiv(n, BLOCK_SIZE);  // n = h * w (packed tensor size)
kernel<<<blocks, BLOCK_SIZE>>>(...);
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:15-17]()

### Data Type Support

The kernels support multiple compute data types through a custom dispatcher that extends PyTorch's native AT_DISPATCH:

```cpp
#define AT_DISPATCHER_CASE(...)   \
  AT_DISPATCH_CASE(at::ScalarType::Double, __VA_ARGS__) \
  AT_DISPATCH_CASE(at::ScalarType::Float, __VA_ARGS__)  \
  AT_DISPATCH_CASE(at::ScalarType::Half, __VA_ARGS__)  \
  AT_DISPATCH_CASE(at::ScalarType::BFloat16, __VA_ARGS__)
```

Supported types: `float64`, `float32`, `float16`, `bfloat16`

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:19-28]()

---

## Kernel Operations by Bit Width

### Operation Overview

Each bit width has dedicated kernels that perform unpacking and dequantization in a single pass for efficiency. The general operation follows this pattern:

```
W_dequantized[i] = (W_unpacked[i] - zero[j]) * scale[j]
```

where `j = i % w` indexes the per-column scale/zero parameters.

### 8-bit Quantization

**Packing:** 1 element per uint8 (no packing)  
**Kernel:** `dequantize_8bit_u8_kernel`

```mermaid
graph LR
    Input["Wq_packed<br/>[h, w] uint8"]
    Scale["scale<br/>[w] scalar_t"]
    Zero["zero<br/>[w] scalar_t"]
    Kernel["dequantize_8bit_u8_kernel"]
    Output["W_r<br/>[h, w] scalar_t"]
    
    Input --> Kernel
    Scale --> Kernel
    Zero --> Kernel
    Kernel --> Output
```

**Implementation:**
- Direct cast from `uint8` to compute dtype
- Apply affine transformation: `(scalar_t(Wq_packed[i]) - zero[j]) * scale[j]`
- No unpacking step required

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:35-74]()

### 4-bit Quantization

**Packing:** 2 elements per uint8  
**Kernel:** `dequantize_4bit_u8_kernel`

**Bit Layout:**
```
uint8: [7:4] | [3:0]
       high  | low
```

**Unpacking Logic:**
```cpp
W_r[i]     = (scalar_t((_Wq & 0xF0) >> 4) - _zero) * _scale;  // High nibble
W_r[i + n] = (scalar_t((_Wq & 0x0F))      - _zero) * _scale;  // Low nibble
```

**Output Layout:** Results in `[2*h, w]` tensor where the first `h` rows contain high nibbles, and the next `h` rows contain low nibbles.

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:80-152]()

### 3-bit Quantization

**Packing:** 10 elements per int32  
**Kernel:** `dequantize_3bit_32_kernel`

**Bit Layout (30 bits used, 2 bits unused):**
```
int32: [29:27][26:24][23:21][20:18][17:15][14:12][11:9][8:6][5:3][2:0]
       chunk1 chunk2 chunk3 chunk4 chunk5 chunk6 chunk7 chunk8 chunk9 chunk10
```

**Special Handling:**
- Uses `int32` instead of `uint8` for storage
- Produces `[10*h, w]` output
- Requires slicing to `group_size` after unpacking (since 10 elements don't align with typical group sizes)

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:336-428]()

### 2-bit Quantization

**Packing:** 4 elements per uint8  
**Kernel:** `dequantize_2bit_u8_kernel`

**Bit Layout:**
```
uint8: [7:6] | [5:4] | [3:2] | [1:0]
       1st   | 2nd   | 3rd   | 4th
```

**Unpacking Logic:**
```cpp
W_r[i]       = (scalar_t((_Wq & 0xC0) >> 6) - _zero) * _scale;  // Bits 7-6
W_r[i + n]   = (scalar_t((_Wq & 0x30) >> 4) - _zero) * _scale;  // Bits 5-4
W_r[i + n*2] = (scalar_t((_Wq & 0x0C) >> 2) - _zero) * _scale;  // Bits 3-2
W_r[i + n*3] = (scalar_t((_Wq & 0x03))      - _zero) * _scale;  // Bits 1-0
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:158-237]()

### 1-bit Quantization

**Packing:** 8 elements per uint8  
**Kernel:** `dequantize_1bit_u8_kernel`

**Bit Layout:**
```
uint8: [7] | [6] | [5] | [4] | [3] | [2] | [1] | [0]
```

**Output:** Produces `[8*h, w]` tensor with each bit extracted to a separate element.

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:243-329]()

---

## Packing Format Reference

```mermaid
graph TD
    subgraph "Bit Width to Packing Mapping"
        B8["8-bit"] --> P8["8bit_u8<br/>1 element/uint8<br/>unpack_view_dtype: uint8"]
        B4["4-bit"] --> P4["4bit_u8<br/>2 elements/uint8<br/>unpack_view_dtype: uint8"]
        B3["3-bit"] --> P3["3bit_32<br/>10 elements/int32<br/>unpack_view_dtype: int32"]
        B2["2-bit"] --> P2["2bit_u8<br/>4 elements/uint8<br/>unpack_view_dtype: uint8"]
        B1["1-bit"] --> P1["1bit_u8<br/>8 elements/uint8<br/>unpack_view_dtype: uint8"]
    end
```

Sources: [hqq/core/quantize.py:40-73]()

---

## PyTorch Integration

### Custom Operator Registration

The CUDA kernels are exposed to PyTorch through a custom operator that integrates with PyTorch's compilation and autograd systems:

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(W_q: Tensor, scale: Tensor, zero: Tensor, 
                         N: int, K: int, group_size: int, 
                         nbits: int, axis: int, packing: str) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, 
                                nbits, axis, packing)
```

**Fake Implementation for Compilation:**
```python
@torch.library.register_fake("hqq::hqq_aten_dequantize")
def hqq_aten_dequantize_fake(...) -> Tensor:
    return torch.empty((N, K), device=W_q.device, dtype=scale.dtype)
```

This allows `torch.compile` to trace through dequantization operations without executing them.

Sources: [hqq/core/quantize.py:257-263]()

### C++ Dispatcher

The main dispatcher function routes to the appropriate kernel based on the `packing` parameter:

```cpp
inline torch::Tensor dequantize(
    torch::Tensor &Wq_packed, 
    torch::Tensor &scale, 
    torch::Tensor &zero, 
    int N, int K, int group_size, 
    int nbits, int axis, 
    std::string packing)
{
    assert(axis == 0 && "Only axis=0 is supported.");
    
    torch::Tensor W_r;
    
    if(packing=="8bit_u8"){W_r = dequantize_8bit_u8(Wq_packed, scale, zero);}
    if(packing=="4bit_u8"){W_r = dequantize_4bit_u8(Wq_packed, scale, zero);}
    if(packing=="3bit_32"){W_r = dequantize_3bit_32(Wq_packed, scale, zero);}
    if(packing=="2bit_u8"){W_r = dequantize_2bit_u8(Wq_packed, scale, zero);}
    if(packing=="1bit_u8"){W_r = dequantize_1bit_u8(Wq_packed, scale, zero);}
    
    // Handle 3-bit slicing
    if(group_size>0 && nbits==3) {
        W_r = W_r.slice(axis, 0, group_size); 
    }
    
    std::vector<int64_t> shape = {N, K};
    return W_r.reshape(shape);
}
```

Sources: [hqq/kernels/hqq_aten_cuda.cpp:32-54]()

---

## Usage from HQQLinear

### Dequantization Methods

The `HQQLinear` class provides multiple dequantization methods that use the CUDA kernels:

```mermaid
graph TD
    subgraph "HQQLinear Dequantization Paths"
        Method1["dequantize_Wq_aten()<br/>Single tensor dequantization"]
        Method2["dequantize_aten()<br/>With zero/scale unpacking"]
        Method3["dequantize_aten_with_streams()<br/>Async zero/scale loading"]
    end
    
    Method1 -->|calls| CUDAKernel["hqq_aten_dequantize<br/>CUDA kernel dispatch"]
    Method2 -->|manages metadata| Method1
    Method3 -->|CUDA streams| Method1
    
    CUDAKernel --> Output["Dequantized weights<br/>[N, K] tensor"]
```

**Basic Dequantization:**
```python
def dequantize_Wq_aten(self, W_q: Tensor, meta: dict):
    if meta["view_as_float"]:
        W_q = W_q.view(meta["unpack_view_dtype"])
    
    N, K = meta["shape"]
    
    return hqq_aten_dequantize(
        W_q,
        meta["scale"],
        meta["zero"],
        N, K,
        meta["group_size"] if meta["group_size"] else -1,
        meta["nbits"],
        meta["axis"],
        meta["packing"],
    )
```

Sources: [hqq/core/quantize.py:908-923]()

**With Metadata Unpacking:**

The `dequantize_aten()` method handles unpacking of quantized scales and zeros before calling the kernel:

```python
def dequantize_aten(self):
    assert self.ready, "model was not quantized"
    assert self.meta["axis"] == 0, "only axis=0 is supported"
    
    W_q, meta = self.W_q, self.meta
    device = W_q.device
    
    # Unpack zero_scale if packed together
    if "zero_scale" in meta:
        zero_scale = meta["zero_scale"].to(device=device, non_blocking=True)
        if zero_scale.dtype == uint8:
            meta["zero_q"], meta["scale_q"] = zero_scale[0], zero_scale[1]
        else:
            meta["zero"], meta["scale"] = zero_scale[0], zero_scale[1]
    
    # Dequantize scale/zero if quantized
    if meta["quant_zero"]:
        meta["zero"] = self.dequantize_Wq_aten(...)
    
    if meta["quant_scale"]:
        meta["scale"] = self.dequantize_Wq_aten(...)
    
    # Dequantize weights
    W_est = self.dequantize_Wq_aten(W_q, meta)
    
    return W_est
```

Sources: [hqq/core/quantize.py:925-976]()

**Asynchronous Stream Version:**

For improved performance with offloaded metadata, CUDA streams enable overlapped data transfers:

```python
def dequantize_aten_with_streams(self):
    if not hasattr(self, "stream_zero"):
        self.stream_zero = torch.cuda.Stream()
        self.stream_scale = torch.cuda.Stream()
    
    with torch.cuda.stream(self.stream_zero):
        if meta["quant_zero"]:
            meta["zero"] = self.dequantize_Wq_aten(
                meta["zero_q"].to(device=device, non_blocking=True),
                meta["meta_zero"]
            )
    
    with torch.cuda.stream(self.stream_scale):
        if meta["quant_scale"]:
            meta["scale"] = self.dequantize_Wq_aten(
                meta["scale_q"].to(device=device, non_blocking=True),
                meta["meta_scale"]
            )
    
    torch.cuda.synchronize()
    W_est = self.dequantize_Wq_aten(W_q, meta)
    return W_est
```

Sources: [hqq/core/quantize.py:979-1041]()

---

## Performance Characteristics

### Memory Access Patterns

```mermaid
graph LR
    subgraph "Coalesced Memory Access"
        Thread0["Thread 0<br/>i=0"]
        Thread1["Thread 1<br/>i=1"]
        ThreadN["Thread N<br/>i=N"]
        
        Memory["Wq_packed<br/>Contiguous memory"]
        
        Thread0 -->|read Wq[0]| Memory
        Thread1 -->|read Wq[1]| Memory
        ThreadN -->|read Wq[N]| Memory
    end
    
    subgraph "Scale/Zero Access"
        ScaleMem["scale[j]<br/>j = i % w"]
        ZeroMem["zero[j]<br/>j = i % w"]
        
        Thread0 -.->|"broadcast"| ScaleMem
        Thread1 -.->|"broadcast"| ScaleMem
        ThreadN -.->|"broadcast"| ScaleMem
    end
```

**Key Optimizations:**
1. **Coalesced Access:** Threads access consecutive memory locations in `Wq_packed`
2. **Broadcast Reads:** Scale and zero values are broadcast across threads processing the same column
3. **Single Pass:** Unpacking and dequantization occur in one kernel launch
4. **No Synchronization:** Each thread operates independently

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:36-42](), [hqq/kernels/hqq_aten_cuda_kernel.cu:110-122]()

### Availability Check

The CUDA backend is conditionally compiled and requires proper installation:

```python
hqq_aten_is_available = False
try:
    import hqq_aten
    hqq_aten_is_available = True
except Exception:
    hqq_aten = None
    hqq_aten_is_available = False
```

Users are warned if attempting to use the ATEN backend without proper installation:

```python
if "aten" in backend.value and PRINT_ATEN_WARNING:
    if hqq_aten_is_available is False:
        print(colored("ATEN/CUDA backend not available. "
                      "Make sure you install the hqq_aten library.", "yellow"))
```

Sources: [hqq/core/quantize.py:251-267](), [hqq/core/quantize.py:498-510]()

---

## Compilation and Installation

### Build System

The CUDA kernels are compiled as a PyTorch extension during package installation. The build process requires:

**Requirements:**
- CUDA Toolkit (nvcc compiler)
- PyTorch with CUDA support
- C++14 or later compiler
- pybind11

**Build Artifacts:**
- `hqq_aten.so` (Linux) or `hqq_aten.dll` (Windows)
- Python module: `import hqq_aten`

For installation instructions, see [Installation](#2.1).

Sources: [hqq/kernels/hqq_aten_cuda.cpp:1-10](), [hqq/kernels/hqq_aten_cuda.cpp:57-73]()

---

## Limitations and Constraints

### Axis Support

**Critical Limitation:** Only axis=0 quantization is supported by the CUDA kernels.

```cpp
assert(axis == 0 && "Only axis=0 is supported.");
```

**Rationale:** The kernel implementations are optimized for axis=0 where:
- Scales and zeros are per-column (`[1, K]` shape)
- Each thread computes `j = i % w` to access the correct scale/zero value
- Memory access patterns align with GPU architecture

**Workaround:** For axis=1 quantization, use the PyTorch backend or optimized backends like TorchAO, BitBlas, or GemLite. See [Backend Selection](#6.1).

Sources: [hqq/kernels/hqq_aten_cuda.cpp:35](), [hqq/core/quantize.py:928-930]()

### Input Requirements

**Tensor Contiguity:**
All input tensors must be contiguous in memory:

```cpp
#define CHECK_CONTIGUOUS(x) TORCH_CHECK(x.is_contiguous(), #x " must be contiguous.")
```

**Device Requirements:**
- All tensors must be on the same CUDA device
- CPU execution is not supported

**Pre-dequantized Metadata:**
The `scale` and `zero` tensors must be:
- Already dequantized (if they were quantized)
- On the target device
- In the compute dtype

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:12-14](), [hqq/kernels/hqq_aten_cuda.cpp:28-31]()

---

## Error Handling

### Validation Checks

**Python Layer:**
```python
assert self.meta["axis"] == 0, "only axis=0 is supported. Use HQQLinear.set_backend(HQQBackend.PYTORCH) instead."
```

**C++ Layer:**
```cpp
CHECK_CUDA(x);        // Verify CUDA tensor
CHECK_CONTIGUOUS(x);  // Verify contiguous memory
assert(axis == 0);    // Verify axis constraint
```

**Kernel Launch:**
```cpp
C10_CUDA_KERNEL_LAUNCH_CHECK();  // Check for kernel errors
```

Sources: [hqq/kernels/hqq_aten_cuda_kernel.cu:12-14](), [hqq/kernels/hqq_aten_cuda_kernel.cu:72]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/engine/base.py](hqq/engine/base.py)
- [hqq/models/base.py](hqq/models/base.py)

</details>



This document covers advanced features and internal systems of HQQ intended for power users, contributors, and developers extending the framework. The material assumes familiarity with basic HQQ concepts covered in earlier sections.

This page provides an overview of three major subsystems:
- **Engine Architecture** - Framework integration and registry patterns (see [9.1](#9.1) for details)
- **Model Patching System** - Layer replacement and model transformation mechanisms (see [9.2](#9.2) for details)
- **Custom Backend Development** - Extending HQQ with new quantization backends (see [9.3](#9.3) for details)

For information about using these systems as an end-user, see [Framework Integration](#4) and [Inference Optimization](#6). This section focuses on the internal architecture and extension points.

---

## System Architecture Overview

HQQ is designed with a layered architecture that separates concerns between framework integration, model management, and quantization execution. Understanding this architecture is essential for extending HQQ or integrating it with new frameworks.

### Architecture Layers

```mermaid
graph TB
    subgraph "Framework Integration Layer"
        HQQWrapper["HQQWrapper<br/>Abstract base class"]
        HQQModelForCausalLM["HQQModelForCausalLM<br/>HuggingFace integration"]
        HQQtimm["HQQtimm<br/>Timm integration"]
        VLLM["vLLM patches<br/>On-the-fly quantization"]
    end
    
    subgraph "Model Management Layer"
        BaseHQQModel["BaseHQQModel<br/>Model lifecycle management"]
        BasePatch["BasePatch<br/>Layer patching logic"]
    end
    
    subgraph "Registry System"
        REGISTRY["_HQQ_REGISTRY<br/>Architecture to implementation mapping"]
    end
    
    subgraph "Core Quantization"
        HQQLinear["HQQLinear<br/>Quantized layers"]
        Quantizer["Quantizer<br/>Low-level operations"]
    end
    
    HQQWrapper --> REGISTRY
    HQQModelForCausalLM --> HQQWrapper
    HQQtimm --> HQQWrapper
    VLLM -.-> HQQWrapper
    
    HQQWrapper --> BaseHQQModel
    BaseHQQModel --> BasePatch
    
    REGISTRY --> BaseHQQModel
    
    BasePatch --> HQQLinear
    HQQLinear --> Quantizer
    
    style HQQWrapper fill:#f9f9f9
    style BaseHQQModel fill:#f9f9f9
    style REGISTRY fill:#f0f0f0
```

**Architecture Layers Explained**

The architecture consists of four primary layers that interact through well-defined interfaces:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Framework Integration** | `HQQWrapper`, `HQQModelForCausalLM`, `HQQtimm` | Provides framework-specific APIs and handles model loading/saving for each framework |
| **Registry System** | `_HQQ_REGISTRY` dictionary | Maps model architectures (e.g., "llama", "mistral") to implementation classes |
| **Model Management** | `BaseHQQModel`, `BasePatch` | Manages model lifecycle, serialization, and layer patching |
| **Core Quantization** | `HQQLinear`, `Quantizer` | Executes low-level quantization and inference operations |

Sources: [hqq/engine/base.py:1-102](), [hqq/models/base.py:1-648]()

---

## The Engine System

The engine system provides a unified interface for integrating HQQ with different ML frameworks. It uses an abstract base class pattern with framework-specific implementations.

### HQQWrapper Base Class

The `HQQWrapper` class [hqq/engine/base.py:13-102]() defines the interface that all framework integrations must implement. It provides three categories of functionality:

**Core Methods**

```mermaid
graph LR
    subgraph "HQQWrapper Interface"
        quantize_model_["quantize_model_()<br/>Quantize a loaded model"]
        save_quantized_["save_quantized_()<br/>Save quantized model"]
        from_quantized["from_quantized()<br/>Load quantized model"]
    end
    
    subgraph "Protected Helpers"
        _get_arch_key["_get_arch_key_from_save_dir()<br/>Extract architecture key"]
        _get_hqq_class["_get_hqq_class()<br/>Lookup implementation"]
        _check_arch_support["_check_arch_support()<br/>Validate architecture"]
    end
    
    subgraph "Registry Access"
        _HQQ_REGISTRY["_HQQ_REGISTRY<br/>Dict mapping arch to class"]
    end
    
    quantize_model_ --> _get_hqq_class
    save_quantized_ --> _get_hqq_class
    from_quantized --> _get_arch_key
    from_quantized --> _check_arch_support
    
    _get_hqq_class --> _HQQ_REGISTRY
    _check_arch_support --> _HQQ_REGISTRY
    
    style _HQQ_REGISTRY fill:#f0f0f0
```

**Method Summary**

| Method | Purpose | Required Override |
|--------|---------|------------------|
| `_get_arch_key_from_save_dir()` | Extract model architecture identifier from saved config | ✓ Yes |
| `_get_hqq_class()` | Retrieve implementation class from registry | ✗ No (provided) |
| `quantize_model_()` | Quantize an already-loaded model | ✗ No (provided) |
| `save_quantized_()` | Save quantized model to disk | ✗ No (provided) |
| `from_quantized()` | Load quantized model from disk or HuggingFace Hub | ✗ No (provided) |

Sources: [hqq/engine/base.py:13-102]()

### Registry Pattern

The engine system uses a registry dictionary (`_HQQ_REGISTRY`) to map model architectures to their corresponding `BaseHQQModel` implementations. This enables runtime polymorphism without hardcoded conditionals.

**Registry Lookup Flow**

```mermaid
flowchart TB
    INPUT["Model or save_dir"]
    
    GET_KEY{"Extract arch_key"}
    GET_KEY -->|"From model object"| MODEL_ATTR["model.arch_key attribute"]
    GET_KEY -->|"From save_dir"| CONFIG["_get_arch_key_from_save_dir()"]
    
    MODEL_ATTR --> LOOKUP["_HQQ_REGISTRY[arch_key]"]
    CONFIG --> LOOKUP
    
    LOOKUP --> VALIDATE{"Architecture<br/>supported?"}
    
    VALIDATE -->|Yes| CLASS["BaseHQQModel subclass<br/>e.g., LlamaHQQ"]
    VALIDATE -->|No| ERROR["Assertion error"]
    
    CLASS --> USE["Use class methods:<br/>quantize_model()<br/>save_quantized()<br/>from_quantized()"]
    
    style LOOKUP fill:#f0f0f0
```

The registry is populated by framework-specific engines when they import their model implementations. For example, `HQQModelForCausalLM` registers all supported HuggingFace architectures.

**Key Methods**

- `_get_hqq_class(arg)` [hqq/engine/base.py:19-21]() - Retrieves implementation class from registry given architecture key or model object
- `_check_arch_support(arg)` [hqq/engine/base.py:37-41]() - Validates that an architecture is registered before proceeding

Sources: [hqq/engine/base.py:13-102]()

---

## The Patching System

The patching system is responsible for transforming a standard neural network model into a quantized model by replacing layers. This system is built around two core abstractions: `BasePatch` for defining patching logic, and `BaseHQQModel` for orchestrating the patching process.

### BasePatch Class

The `BasePatch` class [hqq/models/base.py:110-222]() provides the foundational layer patching functionality. It separates the patching of linear layers (which get quantized) from non-linear layers (which get moved to appropriate devices/dtypes).

**Patching Architecture**

```mermaid
graph TB
    subgraph "Model Structure"
        MODEL["Original Model<br/>nn.Linear layers"]
    end
    
    subgraph "BasePatch Methods"
        SETUP["set_auto_linear_tags()<br/>Identify quantizable layers"]
        AUTONAME["autoname_modules()<br/>Assign .name to all modules"]
        FREEZE["freeze_model()<br/>Set requires_grad=False"]
    end
    
    subgraph "Layer Iteration"
        PATCH_LINEAR["patch_linearlayers()<br/>Process nn.Linear"]
        PATCH_NONLINEAR["patch_nonlinearlayers()<br/>Process other layers"]
    end
    
    subgraph "Patching Functions"
        LINEAR_FCT["patch_linear_fct<br/>nn.Linear → HQQLinear"]
        NONLINEAR_FCT["patch_nonlinear_fct<br/>Move to device/dtype"]
    end
    
    subgraph "Patched Model"
        PATCHED["Patched Model<br/>HQQLinear layers"]
    end
    
    MODEL --> SETUP
    SETUP --> AUTONAME
    AUTONAME --> FREEZE
    
    FREEZE --> PATCH_LINEAR
    FREEZE --> PATCH_NONLINEAR
    
    PATCH_LINEAR --> LINEAR_FCT
    PATCH_NONLINEAR --> NONLINEAR_FCT
    
    LINEAR_FCT --> PATCHED
    NONLINEAR_FCT --> PATCHED
    
    style SETUP fill:#f9f9f9
    style PATCH_LINEAR fill:#f0f0f0
    style LINEAR_FCT fill:#f0f0f0
```

**Core Patching Methods**

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `patch_linearlayers()` | Iterate through linear layers and apply patching function | `patch_fct`, `patch_params` | Modified model |
| `patch_nonlinearlayers()` | Iterate through non-linear layers and apply patching function | `patch_fct` | Modified model |
| `patch_model()` | Main entry point that orchestrates complete patching process | Both patch functions | Fully patched model |

Sources: [hqq/models/base.py:110-222]()

### Linear Tag System

The patching system uses a **linear tag** mechanism to identify and configure quantization on a per-layer basis. Linear tags are canonical identifiers for layer types (e.g., `"self_attn.q_proj"`, `"mlp.up_proj"`).

**Tag Generation Process**

```mermaid
flowchart LR
    FULL["Full module name<br/>model.layers.31.self_attn.q_proj"]
    
    SPLIT["Split by '.'"]
    
    FILTER["Filter out:<br/>• 'model'<br/>• 'layers'<br/>• Numeric strings"]
    
    REJOIN["Rejoin with '.'"]
    
    TAG["Linear tag<br/>self_attn.q_proj"]
    
    FULL --> SPLIT
    SPLIT --> FILTER
    FILTER --> REJOIN
    REJOIN --> TAG
```

The function `name_to_linear_tag()` [hqq/models/base.py:61-68]() performs this transformation. This allows configuration dictionaries to specify quantization parameters per layer type rather than per layer instance.

**Example Tag Usage**

```python
# Instead of specifying each layer individually:
# "model.layers.0.self_attn.q_proj": {...}
# "model.layers.1.self_attn.q_proj": {...}
# ...

# Use tags to configure all instances:
quant_config = {
    "self_attn.q_proj": {"nbits": 4, "group_size": 64},
    "self_attn.k_proj": {"nbits": 4, "group_size": 64},
    "mlp.up_proj": {"nbits": 2, "group_size": 128},  # More aggressive for MLP
}
```

**Key Functions**

- `get_linear_tags_from_model()` [hqq/models/base.py:81-86]() - Extracts all unique linear tags from a model
- `name_to_linear_tag()` [hqq/models/base.py:61-68]() - Converts full module name to canonical tag
- `find_parent()` [hqq/models/base.py:47-52]() - Locates parent module for layer replacement

Sources: [hqq/models/base.py:41-87]()

---

## BaseHQQModel Class

The `BaseHQQModel` class [hqq/models/base.py:224-648]() implements the high-level model management functionality including quantization, serialization, and loading. It works in conjunction with `BasePatch` to provide the complete model lifecycle management.

### Abstract Methods

Framework-specific implementations must override these methods:

| Method | Purpose | Implementation Required |
|--------|---------|------------------------|
| `create_model()` | Create empty model from architecture config | ✓ Yes |
| `cache_model()` | Save model architecture config (not weights) | ✓ Yes |

### Quantization Pipeline

The `quantize_model()` method [hqq/models/base.py:266-401]() orchestrates the complete quantization process:

```mermaid
flowchart TB
    START["quantize_model() called"]
    
    CHECK{"Already<br/>quantized?"}
    CHECK -->|Yes| SKIP["Print warning and return"]
    CHECK -->|No| SETUP["setup_model()<br/>Set linear_tags, autoname"]
    
    SETUP --> CONFIG["Process quant_config<br/>Map tags to params"]
    
    CONFIG --> DEVICE_MAP["Build device_map<br/>Single GPU / Multi-GPU / Dict"]
    
    DEVICE_MAP --> NODES["Get all model nodes<br/>get_all_children_from_model()"]
    
    NODES --> BLOCKS["Extract block structure<br/>model.layers[i]"]
    
    BLOCKS --> MAP["Map nodes to devices"]
    
    MAP --> DEFINE_PATCH["Define patching functions:<br/>_patch_linear()<br/>_patch_other()"]
    
    DEFINE_PATCH --> PATCH["BasePatch.patch_model()"]
    
    PATCH --> MULTI_GPU{"Multi-GPU?"}
    
    MULTI_GPU -->|Yes| HOOKS["Insert device hooks<br/>forward_device_hooked()"]
    MULTI_GPU -->|No| MARK
    
    HOOKS --> MARK["Set model.hqq_quantized=True"]
    
    MARK --> END["Return quantized model"]
    
    style SETUP fill:#f9f9f9
    style PATCH fill:#f0f0f0
```

**Key Features**

1. **Per-Layer Configuration**: Supports different quantization configs per linear tag
2. **Multi-GPU Support**: Automatically distributes model across devices with device hooks
3. **Device Mapping**: Three modes - single device string, device list, or explicit dict
4. **Selective Quantization**: Layers can be skipped by setting config to `None`

Sources: [hqq/models/base.py:266-401]()

### Multi-GPU Device Management

For multi-GPU setups, `quantize_model()` inserts device hooks [hqq/models/base.py:377-394]() that automatically move tensors to the correct device during forward passes.

**Device Hook Mechanism**

```mermaid
graph TB
    subgraph "Original Forward"
        ORIG_FWD["module.forward(*args, **kwargs)"]
    end
    
    subgraph "Modified Forward"
        HOOK["forward_device_hooked()"]
        MOVE_ARGS["Move args to module.device"]
        MOVE_KWARGS["Move kwargs to module.device"]
        CALL_ORIG["Call module.forward_orig()"]
    end
    
    subgraph "Setup Process"
        SAVE["Save original forward:<br/>module.forward_orig = module.forward"]
        REPLACE["Replace forward:<br/>module.forward = partial(forward_device_hooked, module)"]
        ASSIGN["Assign device:<br/>module.device = device_map[name]"]
    end
    
    SAVE --> ASSIGN
    ASSIGN --> REPLACE
    
    REPLACE --> HOOK
    HOOK --> MOVE_ARGS
    MOVE_ARGS --> MOVE_KWARGS
    MOVE_KWARGS --> CALL_ORIG
    
    style HOOK fill:#f0f0f0
```

The `forward_device_hooked()` function [hqq/models/base.py:89-106]() wraps the original forward method and ensures all inputs are on the correct device before calling the original implementation.

Sources: [hqq/models/base.py:89-106](), [hqq/models/base.py:377-394]()

---

## Serialization System

HQQ provides a flexible serialization system that supports multiple formats and loading strategies. The system is built around three core operations: serialization, saving, and loading.

### Serialization Methods

**Weight Serialization Flow**

```mermaid
flowchart TB
    MODEL["Quantized Model"]
    
    SERIALIZE["serialize_weights()<br/>Iterate named_modules()"]
    
    FILTER{"Is module<br/>ignorable?"}
    FILTER -->|Yes| SKIP["Skip module"]
    FILTER -->|No| STATE["module.state_dict()"]
    
    STATE --> ENCODE["Set encoded_state_dict=False"]
    ENCODE --> DICT["Add to weights dict:<br/>weights[name] = state_dict"]
    
    MODEL --> SERIALIZE
    SERIALIZE --> FILTER
    
    DICT --> SAVE_PT["Option 1: save_quantized()<br/>torch.save() → qmodel.pt"]
    DICT --> SAVE_ST["Option 2: save_to_safetensors()<br/>save_file() → *.safetensors"]
    
    style SERIALIZE fill:#f9f9f9
```

**Save Methods Comparison**

| Method | Format | Features | Use Case |
|--------|--------|----------|----------|
| `save_quantized()` | PyTorch `.pt` | Single file, simple | Local development, small models |
| `save_to_safetensors()` | Safetensors | Multi-file chunking, index.json | HuggingFace Hub, large models |

The `serialize_weights()` method [hqq/models/base.py:404-422]() iterates through all named modules, extracts their state dictionaries, and builds a nested dictionary structure. It sets `encoded_state_dict=False` on each module to disable special encoding for safetensors compatibility.

Sources: [hqq/models/base.py:404-435](), [hqq/models/base.py:545-648]()

### Safetensors Format

The `save_to_safetensors()` method [hqq/models/base.py:545-648]() implements HuggingFace-compatible safetensors format with intelligent chunking for large models.

**Chunking Strategy**

```mermaid
graph TB
    COUNT["Count model layers<br/>num_hidden_layers or count manually"]
    
    CALC["Calculate chunks<br/>num_chunks = layers / num_blocks_per_file"]
    
    SINGLE{"num_chunks ≤ 1?"}
    SINGLE -->|Yes| ONE["Save single file:<br/>model.safetensors"]
    SINGLE -->|No| MULTI["Save multiple files:<br/>model-00001-of-N.safetensors"]
    
    MULTI --> ASSIGN["Assign keys to files<br/>by layer number"]
    
    ASSIGN --> INDEX["Generate index.json:<br/>weight_map + metadata"]
    
    COUNT --> CALC
    CALC --> SINGLE
    
    style COUNT fill:#f9f9f9
```

**Index Structure**

The generated `model.safetensors.index.json` contains:
```python
{
    "weight_map": {
        "model.layers.0.self_attn.q_proj.W_q": "model-00001-of-00005.safetensors",
        "model.layers.0.self_attn.q_proj.meta": "model-00001-of-00005.safetensors",
        # ... more mappings
    },
    "metadata": {
        "total_size": 8589934592  # Total bytes
    }
}
```

Sources: [hqq/models/base.py:545-648]()

---

## Loading System

The `from_quantized()` method [hqq/models/base.py:463-543]() implements a sophisticated loading system that supports both local directories and HuggingFace Hub downloads.

### Loading Flow

```mermaid
flowchart TB
    INPUT["save_dir_or_hub path"]
    
    SNAPSHOT["try_snapshot_download()<br/>Local or HF Hub"]
    
    EXISTS{"Local path<br/>exists?"}
    EXISTS -->|Yes| VALIDATE_LOCAL["Verify config and weights"]
    EXISTS -->|No| DOWNLOAD["snapshot_download()<br/>from HuggingFace Hub"]
    
    DOWNLOAD --> VALIDATE_HUB["Verify config and weights"]
    
    VALIDATE_LOCAL --> CREATE["create_model()<br/>Empty model from config"]
    VALIDATE_HUB --> CREATE
    
    CREATE --> SETUP["setup_model()<br/>Name modules, set linear_tags"]
    
    SETUP --> LOAD_WEIGHTS["load_weights()<br/>torch.load(qmodel.pt)"]
    
    LOAD_WEIGHTS --> PATCH["patch_model() with _load_module<br/>Manually load state_dict per module"]
    
    PATCH --> POST["post_module_load()<br/>Load non-module weights"]
    
    POST --> ADAPTER{"adapter param<br/>provided?"}
    
    ADAPTER -->|Yes| LOAD_LORA["PeftUtils.load_lora_weights()"]
    ADAPTER -->|No| MARK["Set model.hqq_quantized=True"]
    
    LOAD_LORA --> MARK
    MARK --> RETURN["Return model"]
    
    style SNAPSHOT fill:#f9f9f9
    style PATCH fill:#f0f0f0
```

### Manual State Dict Loading

The loading system uses a custom patching approach rather than PyTorch's `load_state_dict()` because it needs to handle models initialized with `init_empty_weights()`.

**_load_module Function**

```mermaid
graph TB
    MODULE["Module to load"]
    
    CHECK{"Is module<br/>in weights?"}
    CHECK -->|No| MOVE["Move to device/dtype<br/>Return unchanged"]
    CHECK -->|Yes| STATE["Get state_dict from weights"]
    
    STATE --> HQQ{"Has 'W_q'<br/>key?"}
    
    HQQ -->|Yes| CREATE_HQQ["Create new HQQLinear<br/>HQQLinear(None, None, ...)"]
    HQQ -->|No| CREATE_PARAM["Create nn.Parameters<br/>for each key"]
    
    CREATE_HQQ --> LOAD_HQQ["module.load_state_dict()"]
    CREATE_PARAM --> SET_PARAM["setattr(module, key, param)"]
    
    LOAD_HQQ --> RETURN["Return loaded module"]
    SET_PARAM --> RETURN
    MOVE --> RETURN
    
    MODULE --> CHECK
    
    style CREATE_HQQ fill:#f0f0f0
```

The `_load_module` function [hqq/models/base.py:493-520]() handles two cases:
1. **HQQLinear modules**: Creates a new `HQQLinear` instance and loads its state
2. **Other modules**: Manually creates `nn.Parameter` objects for each weight

Sources: [hqq/models/base.py:463-543]()

---

## Backend Integration Points

HQQ maintains lists of recognized quantized layer types to enable proper handling during patching and serialization.

### Layer Type Registry

**Global Layer Lists**

```mermaid
graph TB
    subgraph "Core Layer Types"
        NN_LINEAR["nn.Linear<br/>Standard PyTorch layer"]
        HQQLinear["HQQLinear<br/>Base quantized layer"]
    end
    
    subgraph "LoRA Extensions"
        LORA_CLASSES["_HQQ_LORA_CLASSES<br/>HQQLinearLoRA variants"]
    end
    
    subgraph "Backend Implementations"
        TORCHAO["HQQLinearTorchWeightOnlynt4"]
        BITBLAS["HQQLinearBitBlas"]
        MARLIN["MarlinLinear"]
        BACKEND_LIST["_HQQ_BACKEND_CLASSES"]
    end
    
    subgraph "Combined Registry"
        QUANT_LAYERS["_QUANT_LAYERS<br/>All quantizable layer types"]
    end
    
    NN_LINEAR --> QUANT_LAYERS
    HQQLinear --> QUANT_LAYERS
    LORA_CLASSES --> QUANT_LAYERS
    
    TORCHAO --> BACKEND_LIST
    BITBLAS --> BACKEND_LIST
    MARLIN --> BACKEND_LIST
    
    BACKEND_LIST --> QUANT_LAYERS
    
    style QUANT_LAYERS fill:#f0f0f0
```

**Layer Type Lists**

The module defines several lists at [hqq/models/base.py:19-43]():

| List | Purpose | Contents |
|------|---------|----------|
| `_HQQ_BACKEND_CLASSES` | Backend-specific layer implementations | `HQQLinearTorchWeightOnlynt4`, `HQQLinearBitBlas`, `MarlinLinear` |
| `_HQQ_LORA_CLASSES` | LoRA-enhanced quantized layers | Imported from `hqq.core.peft` |
| `_QUANT_LAYERS` | All quantizable layer types | Union of above + `nn.Linear` + `HQQLinear` |
| `_IGNORE_LINEAR` | Layers to skip during quantization | `["lm_head"]` by default |

These lists are used by patching functions to identify which layers should be quantized and how to handle different layer types during serialization.

Sources: [hqq/models/base.py:19-43]()

---

## Utility Functions

Several utility functions support the core patching and quantization operations:

### Module Navigation

| Function | Location | Purpose |
|----------|----------|---------|
| `find_parent()` | [hqq/models/base.py:47-52]() | Locate parent module of a named child |
| `is_leaf_module()` | [hqq/models/base.py:56-57]() | Check if module has no submodules |
| `get_all_children_from_model()` | [hqq/models/base.py:72-77]() | Extract all leaf module names |

### Module Inspection

**Module Traversal Pattern**

```mermaid
graph LR
    MODEL["model.named_modules()"]
    
    FILTER["Filter by criteria"]
    
    LEAF{"is_leaf_module?"}
    QUANT{"type in _QUANT_LAYERS?"}
    IGNORE{"name in ignore_tags?"}
    
    COLLECT["Collect matching modules"]
    
    MODEL --> FILTER
    FILTER --> LEAF
    FILTER --> QUANT
    FILTER --> IGNORE
    
    LEAF -->|Yes| COLLECT
    QUANT -->|Yes| COLLECT
    IGNORE -->|No| COLLECT
```

These functions enable the patching system to navigate complex model hierarchies and identify layers for replacement or configuration.

Sources: [hqq/models/base.py:47-77]()

---

## Extension Guidelines

### Adding New Framework Support

To integrate HQQ with a new ML framework:

1. **Create Engine Wrapper**: Subclass `HQQWrapper` and implement `_get_arch_key_from_save_dir()`
2. **Create Model Classes**: For each architecture, subclass `BaseHQQModel` and implement:
   - `create_model()` - Load empty model from config
   - `cache_model()` - Save model architecture config
3. **Define Linear Tags**: Override `BasePatch.get_linear_tags()` if architecture uses custom layer names
4. **Register Architectures**: Populate `_HQQ_REGISTRY` with architecture to class mappings
5. **Handle Patching**: Override `BasePatch.patch_model()` if custom layer replacement logic is needed

**Example Structure**

```python
# my_framework_integration.py
from hqq.engine.base import HQQWrapper
from hqq.models.base import BaseHQQModel, BasePatch

class MyFrameworkHQQ(BaseHQQModel, BasePatch):
    @classmethod
    def create_model(cls, save_dir, kwargs):
        # Load architecture from save_dir/config.json
        # Return empty model
        pass
    
    @classmethod
    def cache_model(cls, model, save_dir):
        # Save config.json without weights
        pass
    
    @classmethod
    def get_linear_tags(cls):
        # Return list of quantizable layer types
        return ["attention.qkv", "ffn.up", "ffn.down"]

class MyFrameworkWrapper(HQQWrapper):
    _HQQ_REGISTRY = {
        "my_arch_v1": MyFrameworkHQQ,
        "my_arch_v2": MyFrameworkHQQ,
    }
    
    @classmethod
    def _get_arch_key_from_save_dir(cls, save_dir):
        # Parse config to extract architecture identifier
        config = json.load(open(f"{save_dir}/config.json"))
        return config["architecture"]
```

### Adding New Backends

To add a custom quantization backend (see [9.3](#9.3) for full details):

1. **Implement Backend Layer**: Create a layer class that inherits from or mimics `HQQLinear` interface
2. **Register Layer Type**: Add to `_HQQ_BACKEND_CLASSES` in [hqq/models/base.py:24-38]()
3. **Implement Patching Function**: Create a function in `prepare_for_inference` or similar that converts `HQQLinear` to your backend
4. **Define Constraints**: Document bit-width, axis, group_size, and dtype requirements

Sources: [hqq/models/base.py:1-648](), [hqq/engine/base.py:1-102]()

---

## Advanced Considerations

### State Management

The quantization system tracks model state through several attributes:

| Attribute | Purpose | Set By |
|-----------|---------|--------|
| `model.hqq_quantized` | Whether model has been quantized | `quantize_model()`, `from_quantized()` |
| `model.base_class` | Reference to `BaseHQQModel` subclass | `quantize_model()`, `from_quantized()` |
| `model.linear_tags` | List of quantizable layer types | `set_auto_linear_tags()` |
| `model.save_dir` | Path where model was loaded from | `from_quantized()` |
| `module.name` | Fully-qualified module name | `autoname_modules()` |
| `module.device` | Target device for multi-GPU | `quantize_model()` |

These attributes enable the system to make decisions about whether a model can be quantized, saved, or needs special handling.

### Memory Management

The patching system includes cleanup operations to free memory during layer replacement:

```python
# From hqq/core/utils.py
def cleanup():
    torch.cuda.empty_cache()
    gc.collect()
```

This is called after major patching operations at [hqq/models/base.py:132](), [hqq/models/base.py:161](), and [hqq/models/base.py:221]() to ensure intermediate tensors are released.

### Error Handling

The engine system uses assertions for validation:

- `_check_arch_support()` - Ensures architecture is registered
- `_check_if_already_quantized()` - Prevents double quantization
- `_check_if_not_quantized()` - Validates model state before operations requiring quantization

These checks prevent common usage errors and provide clear error messages.

Sources: [hqq/models/base.py:1-648](), [hqq/engine/base.py:1-102]()

---

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/engine/base.py](hqq/engine/base.py)
- [hqq/engine/hf.py](hqq/engine/hf.py)
- [hqq/engine/timm.py](hqq/engine/timm.py)

</details>



## Purpose and Scope

This document describes the engine system that provides a unified interface for integrating HQQ quantization with different machine learning frameworks. The engine architecture consists of an abstract base class (`HQQWrapper`) and concrete implementations for specific frameworks (HuggingFace Transformers, timm). The system uses a registry pattern to map model architectures to their corresponding HQQ implementations.

For information about specific framework usage, see [HuggingFace Transformers](#4.1) and [Timm Vision Models](#4.3). For details on the model patching mechanisms used by engines, see [Model Patching System](#9.2).

---

## System Overview

The engine system provides a standardized way to add HQQ quantization support to models from different frameworks without modifying the original framework code. Each engine acts as a wrapper that intercepts model creation and adds quantization capabilities.

### Engine Architecture Diagram

```mermaid
graph TB
    subgraph "Abstract Base Layer"
        HQQWrapper["HQQWrapper<br/>engine/base.py<br/>Abstract interface"]
    end
    
    subgraph "Concrete Engines"
        HQQModelForCausalLM["HQQModelForCausalLM<br/>engine/hf.py<br/>Extends AutoModelForCausalLM"]
        HQQtimm["HQQtimm<br/>engine/timm.py<br/>Wraps timm.create_model"]
    end
    
    subgraph "Registry System"
        HF_REGISTRY["_HQQ_REGISTRY (HF)<br/>LlamaForCausalLM → LlamaHQQ<br/>MixtralForCausalLM → MixtralHQQ<br/>PhiForCausalLM → PhiHQQ<br/>MistralForCausalLM → MistralHQQ"]
        
        TIMM_REGISTRY["_HQQ_REGISTRY (timm)<br/>vit_*_clip_* → ViTCLIPHQQ"]
    end
    
    subgraph "Model Implementations"
        LlamaHQQ["LlamaHQQ<br/>models/hf/llama.py"]
        MixtralHQQ["MixtralHQQ<br/>models/hf/mixtral.py"]
        PhiHQQ["PhiHQQ<br/>models/hf/phi.py"]
        MistralHQQ["MistralHQQ<br/>models/hf/mistral.py"]
        ViTCLIPHQQ["ViTCLIPHQQ<br/>models/timm/vit_clip.py"]
    end
    
    subgraph "Framework Models"
        HF_MODELS["HuggingFace Models<br/>AutoModelForCausalLM"]
        TIMM_MODELS["timm Models<br/>timm.create_model"]
    end
    
    HQQWrapper --> HQQModelForCausalLM
    HQQWrapper --> HQQtimm
    
    HQQModelForCausalLM --> HF_REGISTRY
    HQQtimm --> TIMM_REGISTRY
    
    HF_REGISTRY --> LlamaHQQ
    HF_REGISTRY --> MixtralHQQ
    HF_REGISTRY --> PhiHQQ
    HF_REGISTRY --> MistralHQQ
    
    TIMM_REGISTRY --> ViTCLIPHQQ
    
    HQQModelForCausalLM -.->|"inherits from"| HF_MODELS
    HQQtimm -.->|"wraps"| TIMM_MODELS
```

**Sources:** [hqq/engine/base.py:1-102](), [hqq/engine/hf.py:1-74](), [hqq/engine/timm.py:1-69]()

---

## HQQWrapper Base Class

The `HQQWrapper` class [hqq/engine/base.py:13-102]() serves as an abstract base that defines the common interface for all engine implementations. It provides methods for quantization lifecycle management and uses template method pattern to delegate framework-specific operations to subclasses.

### Core Methods

| Method | Purpose | Responsibility |
|--------|---------|----------------|
| `quantize_model_()` | Quantize a model in-place | Validates model, selects HQQ class from registry, delegates to implementation |
| `save_quantized_()` | Save quantized model to disk | Validates quantization state, delegates to implementation |
| `from_quantized()` | Load quantized model from disk/hub | Downloads from hub if needed, selects class from registry, loads model |
| `get_linear_tags()` | Get linear layer identifiers | Delegates to model-specific implementation |

### Abstract Methods (Subclass Responsibilities)

| Method | Purpose | Implementation Required |
|--------|---------|-------------------------|
| `_get_arch_key_from_save_dir()` | Extract architecture identifier from saved model | Each framework has different config format |
| `_validate_params()` | Validate/modify framework-specific parameters | Framework-specific parameter handling |

### State Management Methods

The wrapper provides several helper methods for tracking quantization state:

- **`_is_quantizable()`** [hqq/engine/base.py:28-29]() - Checks if model has `hqq_quantized` attribute
- **`_make_quantizable()`** [hqq/engine/base.py:32-34]() - Adds quantization interface to model
- **`_set_quantized()`** [hqq/engine/base.py:52-53]() - Updates quantization state flag
- **`_check_if_already_quantized()`** [hqq/engine/base.py:44-45]() - Prevents double quantization
- **`_check_if_not_quantized()`** [hqq/engine/base.py:48-49]() - Ensures model is quantized before save

**Sources:** [hqq/engine/base.py:13-102]()

---

## Registry Pattern

The registry pattern is central to the engine architecture, providing a mapping from model architecture identifiers to their corresponding HQQ implementation classes. Each engine maintains its own `_HQQ_REGISTRY` dictionary.

### Registry Lookup Flow

```mermaid
flowchart TD
    START["Model or save_dir provided"]
    
    GET_ARCH{"Get architecture key"}
    GET_ARCH -->|"From model"| MODEL_ARCH["model.arch_key or<br/>model.config.architectures[0]"]
    GET_ARCH -->|"From string"| STRING_ARCH["Direct string"]
    GET_ARCH -->|"From save_dir"| SAVED_ARCH["_get_arch_key_from_save_dir()"]
    
    MODEL_ARCH --> CHECK
    STRING_ARCH --> CHECK
    SAVED_ARCH --> CHECK
    
    CHECK{"Architecture<br/>in registry?"}
    
    CHECK -->|"Yes"| LOOKUP["_get_hqq_class(arch)<br/>Returns class from<br/>_HQQ_REGISTRY[arch]"]
    CHECK -->|"No"| ERROR["Raise AssertionError:<br/>'Model architecture X<br/>not supported yet'"]
    
    LOOKUP --> USE["Use HQQ class for:<br/>• quantize_model()<br/>• save_quantized()<br/>• from_quantized()<br/>• get_linear_tags()"]
    
    style START fill:#f9f9f9
    style LOOKUP fill:#f0f0f0
    style USE fill:#f0f0f0
```

### HuggingFace Registry

The HuggingFace engine [hqq/engine/hf.py:13-17]() maps architecture names to HQQ model classes:

```python
_HQQ_REGISTRY = {
    "LlamaForCausalLM": LlamaHQQ,
    "MixtralForCausalLM": MixtralHQQ,
    "PhiForCausalLM": PhiHQQ,
    "MistralForCausalLM": MistralHQQ
}
```

The architecture key is extracted from `model.config.architectures[0]` [hqq/engine/hf.py:35]() for loaded models or from the config file [hqq/engine/hf.py:71-73]() for saved models.

### Timm Registry

The timm engine [hqq/engine/timm.py:12-21]() maps model names to HQQ implementations:

```python
_HQQ_REGISTRY = {
    "vit_huge_patch14_clip_336": ViTCLIPHQQ,
    "vit_huge_patch14_clip_224": ViTCLIPHQQ,
    "vit_large_patch14_clip_224": ViTCLIPHQQ,
    # ... more variants
}
```

The architecture key is extracted from `model.default_cfg["architecture"]` [hqq/engine/timm.py:33]() for loaded models or from the config JSON [hqq/engine/timm.py:65-68]() for saved models.

**Sources:** [hqq/engine/base.py:19-21](), [hqq/engine/base.py:37-41](), [hqq/engine/hf.py:13-17](), [hqq/engine/timm.py:12-21]()

---

## HQQModelForCausalLM Engine

The `HQQModelForCausalLM` class [hqq/engine/hf.py:26-74]() extends HuggingFace's `AutoModelForCausalLM` to add HQQ quantization support for causal language models. It intercepts the `from_pretrained()` method to inject quantization capabilities.

### Class Hierarchy

```mermaid
graph TB
    AutoModelForCausalLM["transformers.AutoModelForCausalLM<br/>Base HuggingFace class"]
    HQQWrapper["HQQWrapper<br/>Abstract engine interface"]
    HQQModelForCausalLM["HQQModelForCausalLM<br/>Concrete HF engine"]
    
    AutoModelForCausalLM --> HQQModelForCausalLM
    HQQWrapper --> HQQModelForCausalLM
    
    HQQModelForCausalLM -->|"uses"| Registry["_HQQ_REGISTRY"]
    Registry --> LlamaHQQ["LlamaHQQ"]
    Registry --> MixtralHQQ["MixtralHQQ"]
    Registry --> PhiHQQ["PhiHQQ"]
    Registry --> MistralHQQ["MistralHQQ"]
```

### Method Overrides

| Method | Override Behavior |
|--------|-------------------|
| `from_pretrained()` [hqq/engine/hf.py:64-68]() | Validates parameters, loads model unquantized on CPU, makes it quantizable |
| `_validate_params()` [hqq/engine/hf.py:57-61]() | Forces `load_in_4bit=False`, `load_in_8bit=False`, `device_map=None` to ensure CPU loading |
| `_make_quantizable()` [hqq/engine/hf.py:33-53]() | Adds quantization interface and overrides device movement methods |
| `_get_arch_key_from_save_dir()` [hqq/engine/hf.py:71-73]() | Extracts architecture from `AutoConfig.from_pretrained()` |

### Quantizable Interface Injection

When a model is made quantizable [hqq/engine/hf.py:33-53](), the engine adds several attributes and methods:

| Added Member | Type | Purpose |
|--------------|------|---------|
| `hqq_quantized` | bool | Tracks whether model is quantized |
| `arch_key` | str | Architecture identifier from config |
| `quantize_model` | method | Lambda wrapping `quantize_model_()` |
| `save_quantized` | method | Lambda wrapping `save_quantized_()` |
| `base_class` | class | Reference to HQQ implementation class |

Additionally, when quantized, device movement methods are overridden to be no-ops [hqq/engine/hf.py:49-52]() since quantized models manage their own device placement.

**Sources:** [hqq/engine/hf.py:26-74]()

---

## HQQtimm Engine

The `HQQtimm` class [hqq/engine/timm.py:24-69]() provides quantization support for timm vision models. Unlike the HuggingFace engine which inherits from the framework class, this engine uses a wrapper approach.

### Class Structure

```mermaid
graph TB
    HQQWrapper["HQQWrapper<br/>Abstract engine interface"]
    HQQtimm["HQQtimm<br/>Timm engine wrapper"]
    TimmAPI["timm.create_model<br/>Original timm API"]
    
    HQQWrapper --> HQQtimm
    HQQtimm -->|"wraps"| TimmAPI
    
    HQQtimm -->|"uses"| Registry["_HQQ_REGISTRY"]
    Registry --> ViTCLIPHQQ["ViTCLIPHQQ<br/>ViT CLIP implementations"]
```

### Key Differences from HF Engine

| Aspect | HQQModelForCausalLM | HQQtimm |
|--------|---------------------|---------|
| Integration approach | Inherits from framework class | Wrapper around framework API |
| Model creation | `from_pretrained()` | `create_model()` [hqq/engine/timm.py:58-62]() |
| Architecture key source | `config.architectures[0]` | `default_cfg["architecture"]` [hqq/engine/timm.py:33]() |
| Registry scope | Multiple architectures | Primarily ViT variants |
| Config format | HuggingFace config.json | Custom JSON with "architecture" field [hqq/engine/timm.py:66-68]() |

### Supported Architectures

The timm engine currently supports ViT-CLIP models [hqq/engine/timm.py:13-21]():
- `vit_huge_patch14_clip_336`, `vit_huge_patch14_clip_224`
- `vit_large_patch14_clip_224`, `vit_large_patch14_clip_336`
- `vit_base_patch16_clip_384`, `vit_base_patch32_clip_448`
- `vit_base_patch32_clip_384`, `vit_base_patch16_clip_224`, `vit_base_patch32_clip_224`

All variants map to the `ViTCLIPHQQ` implementation class.

**Sources:** [hqq/engine/timm.py:24-69]()

---

## Model Lifecycle Management

The engine system manages the complete lifecycle of a model from unquantized to quantized state, including validation, transformation, and persistence.

### Lifecycle State Diagram

```mermaid
stateDiagram-v2
    [*] --> Loaded: from_pretrained() or create_model()
    
    Loaded --> Quantizable: _make_quantizable(quantized=False)
    
    state Quantizable {
        [*] --> Unquantized
        note right of Unquantized
            hqq_quantized = False
            Device ops enabled
            quantize_model() available
        end note
    }
    
    Quantizable --> Quantized: quantize_model_()
    
    state Quantized {
        [*] --> Active
        note right of Active
            hqq_quantized = True
            Device ops disabled
            save_quantized() available
        end note
    }
    
    Quantized --> Saved: save_quantized_()
    
    Saved --> [*]
    
    Saved --> Loaded: from_quantized()
```

### State Transitions

#### 1. Loading (Framework → Quantizable)

```mermaid
sequenceDiagram
    participant User
    participant Engine as "HQQModelForCausalLM<br/>or HQQtimm"
    participant Framework as "transformers or timm"
    
    User->>Engine: from_pretrained() or create_model()
    Engine->>Engine: _validate_params()
    Note over Engine: Force CPU, disable<br/>framework quantization
    Engine->>Framework: Load model
    Framework-->>Engine: Unquantized model
    Engine->>Engine: _make_quantizable(quantized=False)
    Note over Engine: Add hqq_quantized=False<br/>Add quantize_model()<br/>Add save_quantized()<br/>Set arch_key
    Engine-->>User: Quantizable model
```

#### 2. Quantization (Quantizable → Quantized)

```mermaid
sequenceDiagram
    participant User
    participant Engine as "HQQWrapper"
    participant Model as "Quantizable Model"
    participant HQQClass as "LlamaHQQ/ViTCLIPHQQ/etc"
    
    User->>Model: model.quantize_model(quant_config)
    Model->>Engine: quantize_model_(model, quant_config)
    Engine->>Engine: _check_if_already_quantized()
    Engine->>Engine: _check_arch_support()
    Engine->>Engine: _get_hqq_class(model)
    Note over Engine: Look up in _HQQ_REGISTRY
    Engine->>HQQClass: quantize_model(model, quant_config)
    Note over HQQClass: Replace nn.Linear with<br/>HQQLinear layers
    HQQClass-->>Engine: Quantized
    Engine->>Engine: _set_quantized(model, True)
    Engine-->>User: Model now quantized
```

#### 3. Saving (Quantized → Disk)

The save operation [hqq/engine/base.py:70-72]() validates that the model is quantized before delegating to the architecture-specific implementation:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "HQQWrapper"
    participant HQQClass as "Architecture-specific<br/>HQQ class"
    
    User->>Engine: model.save_quantized(save_dir)
    Engine->>Engine: _check_if_not_quantized()
    Note over Engine: Raises if not quantized
    Engine->>Engine: _get_hqq_class(model)
    Engine->>HQQClass: save_quantized(model, save_dir)
    Note over HQQClass: Save weights, metadata,<br/>config to save_dir
    HQQClass-->>User: Saved to disk
```

#### 4. Loading (Disk → Quantized)

The load operation [hqq/engine/base.py:75-97]() is a class method that reconstructs a quantized model from saved files:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "HQQWrapper"
    participant BaseModel as "BaseHQQModel"
    participant HQQClass as "Architecture-specific<br/>HQQ class"
    
    User->>Engine: from_quantized(save_dir_or_hub)
    Engine->>BaseModel: try_snapshot_download()
    Note over BaseModel: Download from hub<br/>if needed
    BaseModel-->>Engine: Local save_dir
    Engine->>Engine: _get_arch_key_from_save_dir(save_dir)
    Engine->>Engine: _check_arch_support(arch_key)
    Engine->>Engine: _get_hqq_class(arch_key)
    Engine->>HQQClass: from_quantized(save_dir, compute_dtype, device)
    Note over HQQClass: Load config, weights,<br/>reconstruct model
    HQQClass-->>Engine: Quantized model
    Engine->>Engine: _make_quantizable(model, quantized=True)
    Engine-->>User: Ready-to-use quantized model
```

**Sources:** [hqq/engine/base.py:57-97]()

---

## Device Management Override

When a model is quantized, the engine overrides standard PyTorch device movement methods [hqq/engine/hf.py:49-52]() and [hqq/engine/timm.py:47-50]() to prevent accidental device transfers that could break quantization state.

### Overridden Methods

| Method | Behavior When Quantized | Reason |
|--------|-------------------------|--------|
| `.cuda()` | Returns model unchanged | Device placement handled by HQQLinear |
| `.to()` | Returns model unchanged | Device placement handled by HQQLinear |
| `.float()` | Returns model unchanged | Dtype managed by quantization config |
| `.half()` | Returns model unchanged | Dtype managed by quantization config |

When `quantized=False`, these methods retain their original behavior, allowing normal PyTorch device/dtype management.

### Device Placement in Quantized Models

Quantized models manage device placement at the layer level through `HQQLinear` rather than at the model level. This is because:

1. Quantized weights are stored in a packed format that requires special unpacking operations
2. Different layers may use different backends with specific device requirements
3. The `compute_dtype` parameter (not the weight dtype) determines computation device

**Sources:** [hqq/engine/hf.py:49-52](), [hqq/engine/timm.py:47-50]()

---

## Extension Points

The engine architecture is designed for extensibility, allowing new framework integrations to be added with minimal code.

### Adding a New Framework Engine

To add support for a new framework, create a new engine class that:

1. **Inherits from `HQQWrapper`**
   ```python
   class HQQNewFramework(HQQWrapper):
       _HQQ_REGISTRY = {}
   ```

2. **Implements Required Abstract Methods**
   - `_get_arch_key_from_save_dir(save_dir)` - Extract architecture identifier from saved config

3. **Implements Optional Methods**
   - `_validate_params(params)` - Validate/modify framework parameters
   - `_make_quantizable(model, quantized)` - Add quantization interface to model

4. **Populates Registry**
   ```python
   _HQQ_REGISTRY["ArchName"] = ArchHQQClass
   ```

5. **Provides Model Creation Method**
   - For frameworks with class-based loading (like HuggingFace), inherit from the framework class
   - For frameworks with function-based loading (like timm), wrap the creation function

### Adding Support for New Architectures

To add support for a new model architecture within an existing framework:

1. **Create Architecture-Specific HQQ Class**
   - Inherit from `BaseHQQModel` (see [Model Patching System](#9.2))
   - Implement `get_linear_tags()` to identify linear layers
   - Optionally override `get_layers()` for custom layer extraction

2. **Register in Appropriate Engine**
   ```python
   # In hqq/engine/hf.py or hqq/engine/timm.py
   _HQQ_REGISTRY["NewArchForCausalLM"] = NewArchHQQ
   ```

3. **Test Lifecycle**
   - Verify `from_pretrained()` or `create_model()` works
   - Verify `quantize_model()` correctly identifies and replaces layers
   - Verify `save_quantized()` and `from_quantized()` roundtrip

**Sources:** [hqq/engine/base.py:13-102]()

---

## Integration with Other Systems

The engine system interfaces with several other components in the HQQ architecture:

| Component | Relationship | Interface |
|-----------|--------------|-----------|
| **BaseHQQModel** | Delegates to | Engines call `BaseHQQModel.try_snapshot_download()` [hqq/engine/base.py:84]() |
| **Architecture Classes** | Uses via registry | Engines look up and instantiate architecture-specific classes |
| **Model Patching** | Triggers | `quantize_model()` triggers patching system to replace layers |
| **Quantization Config** | Passes through | Engines pass `quant_config` to architecture implementations |
| **Device Management** | Coordinates | Engines override device methods after quantization |

The engine acts as the entry point for users while delegating actual quantization work to architecture-specific implementations and the core quantization system.

**Sources:** [hqq/engine/base.py:1-102](), [hqq/engine/hf.py:1-74](), [hqq/engine/timm.py:1-69]()

---

# Page: Model Patching System

# Model Patching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/models/base.py](hqq/models/base.py)
- [hqq/utils/patching.py](hqq/utils/patching.py)

</details>



The model patching system is the mechanism that transforms neural network models by identifying, replacing, and modifying layers. It is the foundation for converting standard PyTorch models into quantized models and applying various optimizations. The system is built around the `BasePatch` class which provides infrastructure for iterating through model layers and applying transformation functions.

This document covers the patching infrastructure, layer identification, and transformation mechanisms. For information about the quantization process itself, see [Core Quantization System](#3). For backend-specific optimizations applied through patching, see [Backend Reference](#8). For model lifecycle management that uses patching, see [Model Management](#5).

## Architecture Overview

The patching system consists of two main components: the base patching infrastructure in `BasePatch` and utility patching functions that perform specific transformations. The system operates by traversing the model's module tree, identifying target layers, and applying transformation functions to replace or modify them.

```mermaid
graph TB
    subgraph "BasePatch Infrastructure"
        BP["BasePatch<br/>Abstract base class"]
        PM["patch_model()<br/>Main orchestration"]
        PLL["patch_linearlayers()<br/>Linear layer iteration"]
        PNLL["patch_nonlinearlayers()<br/>Non-linear layer iteration"]
    end
    
    subgraph "Layer Identification"
        LT["linear_tags<br/>Layer name patterns"]
        GLTFM["get_linear_tags_from_model()<br/>Extract layer types"]
        NTLT["name_to_linear_tag()<br/>Convert full path to tag"]
        QL["_QUANT_LAYERS<br/>[nn.Linear, HQQLinear, LoRA, backends]"]
    end
    
    subgraph "Transformation Functions"
        PATCH_LINEAR["patch_fct(module, params)<br/>Transform linear layers"]
        PATCH_OTHER["patch_fct(module)<br/>Transform other layers"]
    end
    
    subgraph "Model Tree"
        MODEL["PyTorch Model<br/>nn.Module tree"]
        FIND_PARENT["find_parent(model, name)<br/>Navigate module tree"]
        LEAF["is_leaf_module(module)<br/>Check if leaf node"]
    end
    
    BP --> PM
    PM --> PLL
    PM --> PNLL
    
    PLL --> LT
    PLL --> GLTFM
    GLTFM --> NTLT
    GLTFM --> QL
    
    PLL --> PATCH_LINEAR
    PNLL --> PATCH_OTHER
    
    PATCH_LINEAR --> FIND_PARENT
    PATCH_OTHER --> FIND_PARENT
    FIND_PARENT --> MODEL
    LEAF --> MODEL
    
    MODEL --> GLTFM
```

**Sources:** [hqq/models/base.py:110-222](), [hqq/models/base.py:41-87]()

## BasePatch Class

The `BasePatch` class provides the core patching infrastructure. It is an abstract base class designed to be subclassed by framework-specific implementations (e.g., `AutoHQQHFModel` for HuggingFace).

### Core Methods

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `patch_model()` | Main orchestration function | `model`, `patch_nonlinear_fct`, `patch_linear_fct`, `patch_params`, `verbose` | None |
| `patch_linearlayers()` | Iterate and patch linear layers | `model`, `patch_fct`, `patch_params`, `verbose` | None |
| `patch_nonlinearlayers()` | Iterate and patch non-linear layers | `model`, `patch_fct`, `verbose` | None |
| `set_auto_linear_tags()` | Set layer tags for patching | `model`, `ignore` | None |
| `get_linear_tags()` | Get available linear layer tags | None | `list[str]` |
| `get_ignore_layers()` | Get layers to skip | `model` | `list[str]` |
| `autoname_modules()` | Assign names to all modules | `model` | None |
| `freeze_model()` | Freeze all parameters | `model` | None |

The `patch_model()` method orchestrates the entire patching process:

```mermaid
flowchart TD
    START["patch_model() called"]
    EVAL["model.eval()<br/>Set to evaluation mode"]
    FREEZE["freeze_model()<br/>Set requires_grad=False"]
    NAME["autoname_modules()<br/>Assign module.name"]
    NONLIN["patch_nonlinearlayers()<br/>Transform non-linear layers"]
    LIN["patch_linearlayers()<br/>Transform linear layers"]
    CLEANUP["cleanup()<br/>Free memory"]
    END["Patched model returned"]
    
    START --> EVAL
    EVAL --> FREEZE
    FREEZE --> NAME
    NAME --> NONLIN
    NONLIN --> LIN
    LIN --> CLEANUP
    CLEANUP --> END
```

**Sources:** [hqq/models/base.py:207-221]()

## Layer Identification System

The patching system uses a tagging mechanism to identify and categorize layers. This allows for per-layer configuration and selective patching.

### Layer Tag Generation

The `name_to_linear_tag()` function converts full module paths into standardized tags:

```
Full path:     "model.layers.31.self_attn.k_proj"
Linear tag:    "self_attn.k_proj"

Process:
1. Split by '.'
2. Filter out 'model', 'layers', and numeric indices
3. Rejoin remaining parts
```

This normalization allows the same configuration to apply to layers at different depths (e.g., all `self_attn.k_proj` layers in all transformer blocks).

### Qualified Layer Types

The `_QUANT_LAYERS` list defines what constitutes a "linear layer" for patching purposes:

```python
_QUANT_LAYERS = [
    nn.Linear,           # Standard PyTorch linear layer
    HQQLinear,          # Quantized linear layer
    HQQLinearLoRA,      # LoRA-enabled quantized layer
    HQQLinearTorchWeightOnlynt4,  # TorchAO backend
    HQQLinearBitBlas,   # BitBlas backend
    MarlinLinear        # Marlin backend
]
```

This extensible list allows the patching system to recognize both standard and custom layer types.

**Sources:** [hqq/models/base.py:41-43](), [hqq/models/base.py:60-68](), [hqq/models/base.py:80-86]()

## Patching Workflow

The patching workflow involves identifying layers, creating transformation functions, and applying them systematically through the model tree.

### Linear Layer Patching

The `patch_linearlayers()` method handles replacement of linear layers:

```mermaid
flowchart LR
    START["patch_linearlayers() called"]
    IGNORE["get_ignore_layers()<br/>Identify non-leaf modules"]
    MAP["Build tmp_mapping<br/>{name: module}"]
    ITER["For each layer"]
    CHECK{"name in ignore?"}
    SKIP["Skip layer"]
    TAG["name_to_linear_tag()<br/>Get layer tag"]
    PARAM["Get patch_params[tag]"]
    CALL["patch_fct(module, param)"]
    REPLACE["setattr on parent"]
    NEXT["Next layer"]
    DONE["Cleanup and return"]
    
    START --> IGNORE
    IGNORE --> MAP
    MAP --> ITER
    ITER --> CHECK
    CHECK -->|Yes| SKIP
    CHECK -->|No| TAG
    SKIP --> NEXT
    TAG --> PARAM
    PARAM --> CALL
    CALL --> REPLACE
    REPLACE --> NEXT
    NEXT -->|More layers| ITER
    NEXT -->|Done| DONE
```

The patching function receives two parameters:
1. `module`: The layer to be transformed
2. `patch_param`: Configuration specific to this layer's tag (can be `None`)

**Sources:** [hqq/models/base.py:136-161]()

### Finding Parent Modules

Layer replacement requires updating the parent module's attribute. The `find_parent()` function navigates the module tree:

```python
# For path "model.layers.3.self_attn.q_proj"
# Returns the module at "model.layers.3.self_attn"

def find_parent(model, name: str) -> nn.Module:
    module_tree = name.split(".")[:-1]  # Split and remove last component
    parent = model
    for m in module_tree:
        parent = parent._modules[m]     # Navigate through _modules dict
    return parent
```

The layer is then replaced via `setattr(parent, "q_proj", new_module)`.

**Sources:** [hqq/models/base.py:47-52]()

## Quantization Patching

The primary use of the patching system is to convert standard linear layers into quantized `HQQLinear` layers. This is implemented in `BaseHQQModel.quantize_model()`.

### Quantization Patch Function

The quantization transformation function created in `quantize_model()`:

```python
def _patch_linear(linear_layer, quant_config):
    # Skip if already quantized
    if type(linear_layer) is HQQLinear:
        return linear_layer
    
    # Get device from device map
    current_device = device_map[linear_layer.name]
    
    # Create quantized layer if config provided
    if quant_config is not None:
        out_module = HQQLinear(
            linear_layer,
            quant_config,
            compute_dtype=compute_dtype,
            device=current_device,
        )
    else:
        # Just move to device if no quantization
        out_module = linear_layer.to(device=current_device, dtype=compute_dtype)
    
    out_module.device = current_device
    return out_module
```

### Configuration Mapping

Quantization supports two configuration modes:

**Mode 1: Uniform Configuration**
```python
quant_config = {'nbits': 4, 'group_size': 64}
# Applied to all linear layers
```

**Mode 2: Per-Layer Configuration**
```python
quant_config = {
    'self_attn.q_proj': {'nbits': 4, 'group_size': 64},
    'self_attn.k_proj': {'nbits': 4, 'group_size': 64},
    'self_attn.v_proj': {'nbits': 4, 'group_size': 64},
    'self_attn.o_proj': {'nbits': 4, 'group_size': 128},
    'mlp.gate_proj': {'nbits': 2, 'group_size': 16},
    'mlp.up_proj': None,  # Skip quantization
}
```

The system automatically detects the mode based on whether keys match `linear_tags`.

**Sources:** [hqq/models/base.py:266-401]()

## Inference Optimization Patching

The `prepare_for_inference()` function applies multiple patching operations to optimize quantized models for inference. This is the main entry point for backend selection and optimization.

```mermaid
graph TB
    START["prepare_for_inference(model, backend)"]
    
    subgraph "Stage 1: Configuration Setup"
        ADD_CONFIG["patch_add_quant_config<br/>Ensure quant_config exists"]
        OPT_HQQ["patch_hqq_inference<br/>Optimize HQQLinear.forward"]
        OPT_LORA["patch_lora_inference<br/>Optimize LoRA forward"]
    end
    
    subgraph "Stage 2: Backend Selection"
        CHECK_BACKEND{"backend type?"}
        GEMLITE["patch_hqq_to_gemlite<br/>Convert to GemLite"]
        BITBLAS["patch_hqq_to_bitblas<br/>Convert to BitBlas"]
        TORCHAO["patch_hqq_to_aoint4<br/>Convert to TorchAO<br/>+ inductor config"]
        DEFAULT["Keep native backend"]
    end
    
    subgraph "Stage 3: Post-Processing"
        MERGE_CHECK{"allow_merge?"}
        MERGE["patch_merge_zeros_with_lora<br/>Merge zeros into LoRA"]
        ADD_WEIGHT["patch_add_weight_param<br/>Add dummy weight attribute"]
        CLEANUP_FINAL["cleanup()"]
    end
    
    START --> ADD_CONFIG
    ADD_CONFIG --> OPT_HQQ
    OPT_HQQ --> OPT_LORA
    OPT_LORA --> CHECK_BACKEND
    
    CHECK_BACKEND -->|gemlite| GEMLITE
    CHECK_BACKEND -->|bitblas| BITBLAS
    CHECK_BACKEND -->|torchao_int4| TORCHAO
    CHECK_BACKEND -->|default| DEFAULT
    
    GEMLITE --> MERGE_CHECK
    BITBLAS --> MERGE_CHECK
    TORCHAO --> MERGE_CHECK
    DEFAULT --> MERGE_CHECK
    
    MERGE_CHECK -->|Yes| MERGE
    MERGE_CHECK -->|No| ADD_WEIGHT
    MERGE --> ADD_WEIGHT
    ADD_WEIGHT --> CLEANUP_FINAL
```

**Sources:** [hqq/utils/patching.py:129-178]()

### Inference Optimization Patches

#### patch_hqq_inference

Replaces the `HQQLinear.forward()` method with an optimized version for inference:

```python
def forward_hqq_inferece(self, x):
    out = torch.matmul(x.to(self.device), self.dequantize().T)
    if self.bias is not None:
        out += self.bias
    return out
```

This simplified forward pass is faster than the training-oriented version.

#### patch_lora_inference

Optimizes the LoRA computation in `HQQLinearLoRA`:

```python
def forward_lora_inference(self, x):
    out = torch.matmul(torch.matmul(x, self.lora_A), self.lora_B) * self.scaling
    return out
```

**Sources:** [hqq/utils/patching.py:81-108]()

### Configuration Initialization

The `patch_add_quant_config()` function ensures every quantized layer has a `quant_config` attribute, reconstructing it from metadata if necessary:

```python
def autoset_quant_config(hqq_layer, patch_param=None):
    if patch_param is not None:
        setattr(hqq_layer, 'quant_config', patch_param)
    
    if hqq_layer.quant_config is None:
        setattr(hqq_layer, 'quant_config', BaseQuantizeConfig(
            nbits=hqq_layer.meta['nbits'], 
            group_size=hqq_layer.meta['group_size'], 
            axis=hqq_layer.meta['axis'], 
            quant_scale=hqq_layer.meta['quant_scale'], 
            quant_zero=hqq_layer.meta['quant_zero'],
        ))
```

This is required because loaded models may not have the original `quant_config` object.

**Sources:** [hqq/utils/patching.py:38-60]()

## Advanced Patching Operations

### Zero-Point Merging with LoRA

The `patch_merge_zeros_with_lora()` function performs an advanced optimization for models with both quantization and LoRA adapters. It merges the quantization zero-point offset into the LoRA weights, enabling more efficient symmetric quantization.

**Constraints:**
- Only works with `axis=1` and `group_size=None`
- Requires `HQQLinearLoRA` layers

**Process:**

```mermaid
flowchart TB
    START["patch_merge_zeros_with_lora() called"]
    CHECK{"Check constraints<br/>axis=1?<br/>group_size=None?"}
    SKIP["Skip patching<br/>Return layer unchanged"]
    
    subgraph "Zero Offset Calculation"
        EXTRACT["Extract meta:<br/>scale, zero, shape"]
        COMPUTE["u = scale * (-zero + z_shift)<br/>Shape: [1, out_features]"]
    end
    
    subgraph "LoRA Modification"
        MODE{"keep_lora mode?"}
        KEEP["Store u as parameter<br/>Apply in forward()"]
        MERGE["Concatenate to LoRA:<br/>A' = [A; ones]<br/>B' = [B, u]"]
    end
    
    subgraph "Update Forward Pass"
        SET_ZERO["Set meta['zero'] = 0.0"]
        PATCH_FORWARD["Replace forward():<br/>Symmetric quantization"]
    end
    
    START --> CHECK
    CHECK -->|No| SKIP
    CHECK -->|Yes| EXTRACT
    EXTRACT --> COMPUTE
    COMPUTE --> MODE
    MODE -->|keep_lora=True| KEEP
    MODE -->|keep_lora=False| MERGE
    KEEP --> SET_ZERO
    MERGE --> SET_ZERO
    SET_ZERO --> PATCH_FORWARD
```

The resulting forward pass computes:
```python
W_r = unpack(W_q).t()
out = matmul(x, (W_r - z_shift)) * scale  # Symmetric quantization
out += matmul(x.sum(axis=-1, keepdim=True), u)  # Zero correction
out += forward_lora(x) + bias  # LoRA and bias
```

**Sources:** [hqq/utils/patching.py:193-257]()

### Weight Parameter Addition

The `patch_add_weight_param()` function adds a dummy `weight` attribute to layers that don't have one. This is required for compatibility with certain frameworks that expect all layers to have a `weight` attribute:

```python
layer.weight = torch.nn.Parameter(
    torch.zeros((1,), device=device_, dtype=dtype_), 
    requires_grad=False
)
```

**Sources:** [hqq/utils/patching.py:63-77]()

## Multi-GPU Device Hooks

For multi-GPU configurations, the patching system inserts device-switching hooks that automatically move tensors to the correct device during forward passes.

```python
def forward_device_hooked(self, *args, **kwargs):
    args = list(args)
    
    # Move tensor arguments to layer's device
    for i in range(len(args)):
        if isinstance(args[i], (torch.Tensor, torch.nn.Parameter)):
            args[i] = args[i].to(self.device)
    
    # Move tensor kwargs to layer's device
    for i in kwargs:
        if isinstance(kwargs[i], (torch.Tensor, torch.nn.Parameter)):
            kwargs[i] = kwargs[i].to(self.device)
    
    return self.forward_orig(*args, **kwargs)
```

This hook is installed on:
1. The first input node (typically embedding layer)
2. All transformer blocks

The original forward method is saved as `forward_orig` and called after device placement.

**Sources:** [hqq/models/base.py:89-106](), [hqq/models/base.py:376-394]()

## Utility Patching Function

The `patch_linearlayers()` utility function in `hqq/utils/patching.py` provides a simplified interface for applying patches to quantized layers without the full `BasePatch` infrastructure:

```python
def patch_linearlayers(model, fct, patch_param=None, verbose=False):
    def _patch_linear(model):
        for name, layer in model.named_children():
            if isinstance(layer, (HQQLinear, HQQLinearLoRA)):
                setattr(model, name, fct(layer, patch_param))
            else:
                _patch_linear(layer)  # Recursive traversal
    
    _patch_linear(model)
```

This function recursively traverses the model tree and applies the transformation function to all quantized layers. Unlike `BasePatch.patch_linearlayers()`, it doesn't use the tagging system and operates directly on layer types.

**Sources:** [hqq/utils/patching.py:26-35]()

## Integration with BaseHQQModel

The patching system is tightly integrated with `BaseHQQModel`, which uses it for both quantization and loading:

**Quantization Flow:**
```
quantize_model() → setup_model() → patch_model()
                                    ├─ _patch_linear (quantize)
                                    └─ _patch_other (move to device)
```

**Loading Flow:**
```
from_quantized() → setup_model() → patch_model()
                                   ├─ _load_module (restore HQQLinear)
                                   └─ _load_module (restore parameters)
```

Both flows use the same `patch_model()` infrastructure but with different transformation functions.

**Sources:** [hqq/models/base.py:224-543]()

## Summary

The model patching system provides a flexible framework for transforming neural networks:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `BasePatch` | Core patching infrastructure | `patch_model()`, `patch_linearlayers()`, `patch_nonlinearlayers()` |
| Layer Identification | Tag-based layer categorization | `name_to_linear_tag()`, `get_linear_tags_from_model()` |
| Quantization | Convert to HQQLinear | `BaseHQQModel.quantize_model()` |
| Inference Optimization | Backend selection and optimization | `prepare_for_inference()`, various `patch_*` functions |
| Device Management | Multi-GPU support | `forward_device_hooked()`, device mapping |

The system's extensibility allows new backends and optimizations to be added through additional patching functions without modifying the core infrastructure.

---

# Page: Custom Backend Development

# Custom Backend Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hqq/backends/bitblas.py](hqq/backends/bitblas.py)
- [hqq/backends/torchao.py](hqq/backends/torchao.py)
- [hqq/core/optimize.py](hqq/core/optimize.py)
- [hqq/core/quantize.py](hqq/core/quantize.py)
- [tests/test_quantize.py](tests/test_quantize.py)

</details>



This page provides guidance for implementing custom backends to extend HQQ's quantization system with new hardware-optimized kernels or execution strategies. For information about using existing backends, see [Backend Selection with prepare_for_inference](#6.1). For details on specific backend implementations, see [Backend Reference](#8).

---

## Overview

HQQ's backend system allows the `HQQLinear` layer to use different execution strategies for forward passes. The core system provides native PyTorch and ATEN/CUDA backends, while optimized backends (TorchAO, BitBlas, GemLite) provide hardware-specific acceleration. Custom backend development enables integration of new accelerators, specialized kernels, or alternative quantization formats.

**Two Main Approaches:**

1. **Custom Forward Method**: Add a new forward implementation to `HQQLinear` for simple backends that work with HQQ's weight format
2. **Custom Layer Class**: Create a new layer class with custom weight formats for complex backends requiring specialized data layouts

---

## Backend System Architecture

The following diagram shows how backends integrate with HQQ's quantization system:

```mermaid
graph TB
    subgraph "HQQLinear Core"
        HQQLINEAR["HQQLinear"]
        WQ["W_q<br/>Quantized weights<br/>(packed bits)"]
        META["meta dict<br/>scale, zero, nbits<br/>group_size, axis"]
        DEQFN["dequantize()<br/>Reconstruct FP weights"]
    end
    
    subgraph "Backend Selection"
        BACKEND_ENUM["HQQBackend enum<br/>PYTORCH<br/>PYTORCH_COMPILE<br/>ATEN"]
        SET_BACKEND["HQQLinear.set_backend(backend)"]
        FORWARD_DISPATCH["Forward dispatch:<br/>cls.forward = getattr(cls, backend.value)"]
    end
    
    subgraph "Native Forward Methods"
        FWD_PYTORCH["forward_pytorch(x)<br/>torch.matmul(x, dequantize().t())"]
        FWD_PYTORCH_COMPILE["forward_pytorch_compile(x)<br/>@torch.compile decorated"]
        FWD_ATEN["forward_aten(x)<br/>hqq_aten_dequantize + matmul"]
        FWD_PYTORCH_BP["forward_pytorch_backprop(x)<br/>Custom autograd.Function"]
    end
    
    subgraph "Custom Backend Pattern"
        CUSTOM_FWD["Custom forward method<br/>Use different kernel<br/>or execution strategy"]
        CUSTOM_ENUM["Add to HQQBackend enum<br/>CUSTOM = 'forward_custom'"]
    end
    
    HQQLINEAR --> WQ
    HQQLINEAR --> META
    HQQLINEAR --> DEQFN
    HQQLINEAR --> BACKEND_ENUM
    
    BACKEND_ENUM --> SET_BACKEND
    SET_BACKEND --> FORWARD_DISPATCH
    
    FORWARD_DISPATCH -.-> FWD_PYTORCH
    FORWARD_DISPATCH -.-> FWD_PYTORCH_COMPILE
    FORWARD_DISPATCH -.-> FWD_ATEN
    FORWARD_DISPATCH -.-> FWD_PYTORCH_BP
    FORWARD_DISPATCH -.-> CUSTOM_FWD
    
    CUSTOM_FWD --> CUSTOM_ENUM
```

**Backend Selection Mechanism:**

The `HQQLinear.set_backend()` class method dynamically assigns the forward function by looking up the backend name in the `HQQBackend` enum and using `getattr()` to retrieve the corresponding method.

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512]()

---

## Approach 1: Custom Forward Method

For backends that work with HQQ's existing weight format (packed bits with scale/zero metadata), you can add a custom forward method directly to `HQQLinear`.

### Method Signature and Requirements

```python
def forward_custom_backend(self, x: Tensor) -> Tensor:
    """
    Custom forward implementation.
    
    Args:
        x: Input tensor [batch, seq_len, in_features]
    
    Returns:
        Output tensor [batch, seq_len, out_features]
    
    Available attributes:
        self.W_q: Quantized weights (packed bits)
        self.meta: Dict with scale, zero, nbits, group_size, axis, packing
        self.bias: Optional bias tensor
        self.compute_dtype: Target dtype for computation
        self.device: Device for computation
    """
    # Implementation here
    pass
```

### Implementation Pattern

The following diagram shows the typical flow for a custom forward method:

```mermaid
flowchart TB
    INPUT["Input x<br/>[batch, seq, in_features]"]
    
    subgraph "Dequantization Options"
        OPT1["Option 1: Use self.dequantize()<br/>Returns full FP weights"]
        OPT2["Option 2: Fused kernel<br/>Dequantize during matmul"]
        OPT3["Option 3: Custom dequantize<br/>Different unpacking logic"]
    end
    
    subgraph "Matmul Computation"
        MATMUL["Matrix multiplication<br/>Using custom kernel or library"]
    end
    
    subgraph "Post-Processing"
        BIAS_ADD["Add bias if self.bias is not None"]
        OUTPUT["Return output<br/>[batch, seq, out_features]"]
    end
    
    INPUT --> OPT1
    INPUT --> OPT2
    INPUT --> OPT3
    
    OPT1 --> MATMUL
    OPT2 --> MATMUL
    OPT3 --> MATMUL
    
    MATMUL --> BIAS_ADD
    BIAS_ADD --> OUTPUT
```

### Example: ATEN Backend Implementation

The ATEN backend demonstrates calling a custom CUDA kernel for dequantization:

[hqq/core/quantize.py:908-976]() shows the `dequantize_aten()` method which:
1. Handles packed zero/scale tensors
2. Unpacks quantized weights via custom CUDA kernel
3. Applies scale and zero-point transformations

[hqq/core/quantize.py:1043-1049]() shows the forward pass:
```python
def forward_aten(self, x: Tensor) -> Tensor:
    W_est = self.dequantize_aten()
    out = torch.matmul(x, W_est.t())
    if self.bias is not None:
        out += self.bias
    return out
```

### Adding Custom Backend to Enum

To register your custom forward method:

1. **Add enum entry** to `HQQBackend` in [hqq/core/quantize.py:269-286]():
```python
class HQQBackend(Enum):
    # Existing backends...
    CUSTOM_KERNEL = "forward_custom_kernel"
```

2. **Implement the method** in `HQQLinear` class:
```python
def forward_custom_kernel(self, x: Tensor) -> Tensor:
    # Your implementation
    pass
```

3. **Set the backend**:
```python
HQQLinear.set_backend(HQQBackend.CUSTOM_KERNEL)
```

Sources: [hqq/core/quantize.py:269-286](), [hqq/core/quantize.py:498-512](), [hqq/core/quantize.py:908-1049]()

---

## Approach 2: Custom Layer Class

For backends requiring specialized weight formats (like packed int4 layouts for specific hardware), create a custom layer class that replaces `HQQLinear`.

### Layer Class Architecture

```mermaid
graph TB
    subgraph "Source Layer"
        HQQLINEAR["HQQLinear<br/>Standard HQQ format<br/>W_q, scale, zero"]
    end
    
    subgraph "Custom Layer Class"
        CUSTOM_LAYER["CustomLinear<br/>Hardware-specific format"]
        INIT["__init__(hqq_layer)<br/>Extract weights/metadata"]
        PROCESS["process_weights()<br/>Convert to custom format"]
        CUSTOM_WQ["Custom W_q format<br/>Hardware-specific packing"]
        CUSTOM_META["Custom metadata<br/>Transformed scale/zero"]
        FWD["forward(x)<br/>Custom matmul kernel"]
        MATMUL["matmul(x)<br/>Hardware operation"]
        DEQ["dequantize()<br/>Optional: for debugging"]
    end
    
    subgraph "Integration"
        PATCH["patch_function(layer, params)<br/>Replace layer"]
        CHECK["Constraint checking<br/>nbits, axis, dtype"]
        REPLACE["Return custom_layer<br/>or fallback to original"]
    end
    
    HQQLINEAR --> INIT
    INIT --> PROCESS
    PROCESS --> CUSTOM_WQ
    PROCESS --> CUSTOM_META
    CUSTOM_WQ --> FWD
    CUSTOM_META --> FWD
    FWD --> MATMUL
    CUSTOM_LAYER --> DEQ
    
    HQQLINEAR --> PATCH
    PATCH --> CHECK
    CHECK --> REPLACE
    REPLACE -.-> CUSTOM_LAYER
```

### Implementation Components

#### 1. Layer Class Structure

Your custom layer should implement these core methods:

| Method | Purpose | Required |
|--------|---------|----------|
| `__init__(hqq_layer)` | Initialize from HQQLinear instance | Yes |
| `process_weights()` | Convert HQQ weights to custom format | Yes |
| `forward(x)` | Forward pass with custom kernel | Yes |
| `matmul(x)` | Matrix multiplication operation | Yes |
| `dequantize()` | Reconstruct FP weights (for debugging) | Optional |
| `check(hqq_layer)` | Validate compatibility | Recommended |

#### 2. Weight Format Conversion

The conversion process typically involves:

**TorchAO Example** [hqq/backends/torchao.py:176-241]():
1. Unpack HQQ quantized weights
2. Convert scale/zero from HQQ format to target format
3. Repack weights using hardware-specific packing
4. Transform metadata shapes

```mermaid
flowchart LR
    HQQ_WQ["HQQ W_q<br/>Packed bits<br/>axis=1 grouped"]
    UNPACK["Unpack to int values<br/>Quantizer.unpack()"]
    CONVERT["Convert quant params<br/>HQQ scale/zero → Target format"]
    REPACK["Hardware packing<br/>aten._convert_weight_to_int4pack"]
    CUSTOM_WQ["Custom W_q<br/>Hardware layout"]
    
    HQQ_WQ --> UNPACK
    UNPACK --> CONVERT
    CONVERT --> REPACK
    REPACK --> CUSTOM_WQ
```

**BitBlas Example** [hqq/backends/bitblas.py:64-116]():
1. Unpack weights to get raw quantized values
2. Reshape metadata for BitBlas format requirements
3. Transform weights using `matmul_eng.transform_weight()`
4. Adjust metadata tensor shapes

Sources: [hqq/backends/torchao.py:176-241](), [hqq/backends/bitblas.py:64-116]()

#### 3. Custom Layer Template

Here's a template based on existing implementations:

```python
class HQQLinearCustomBackend(torch.nn.Module):
    """Custom backend for HQQ quantized layers."""
    
    def __init__(self, hqq_layer):
        super().__init__()
        
        # Extract metadata
        self.group_size = hqq_layer.meta["group_size"]
        self.nbits = hqq_layer.meta["nbits"]
        self.axis = hqq_layer.meta["axis"]
        self.shape = hqq_layer.meta["shape"]
        self.compute_dtype = hqq_layer.compute_dtype
        self.device = hqq_layer.device
        self.in_features = self.shape[1]
        self.out_features = self.shape[0]
        
        # Copy bias
        self.bias = (
            hqq_layer.bias.clone() if hqq_layer.bias is not None else None
        )
        
        # Convert weights to custom format
        self.W_q = self.convert_weights(hqq_layer)
        self.scale, self.zero = self.convert_metadata(hqq_layer)
        
    @staticmethod
    def check(hqq_layer):
        """Validate that layer is compatible with this backend."""
        is_valid = True
        is_valid = is_valid and hqq_layer.meta["nbits"] in [4, 2]
        is_valid = is_valid and hqq_layer.meta["axis"] == 1
        is_valid = is_valid and hqq_layer.compute_dtype == torch.float16
        return is_valid
    
    def convert_weights(self, hqq_layer):
        """Convert HQQ weights to custom format."""
        # Unpack if needed
        W_q = hqq_layer.unpack()
        
        # Apply custom transformation
        # ... hardware-specific logic ...
        
        return W_q
    
    def convert_metadata(self, hqq_layer):
        """Convert scale/zero to custom format."""
        scale = hqq_layer.meta["scale"]
        zero = hqq_layer.meta["zero"]
        
        # Transform metadata
        # ... reshape, reformat, etc ...
        
        return scale, zero
    
    def matmul(self, x: Tensor) -> Tensor:
        """Custom matrix multiplication."""
        # Call hardware kernel
        # out = custom_kernel(x, self.W_q, self.scale, self.zero, ...)
        return out
    
    def forward(self, x: Tensor) -> Tensor:
        """Forward pass."""
        out = self.matmul(x)
        if self.bias is not None:
            out += self.bias
        return out
    
    def dequantize(self) -> Tensor:
        """Optional: reconstruct FP weights for debugging."""
        # Use identity matrix trick or custom dequant logic
        return self.matmul(
            torch.eye(self.in_features, dtype=self.compute_dtype, device=self.device)
        ).t()
```

Sources: [hqq/backends/bitblas.py:39-163](), [hqq/backends/torchao.py:23-288]()

---

## Custom Op Registration for torch.compile

For compatibility with `torch.compile`, custom operations must be registered with PyTorch's custom op system.

### Registration Pattern

```mermaid
flowchart TB
    DEFINE["Define custom op<br/>@torch.library.custom_op"]
    IMPL["Implementation function<br/>Actual computation"]
    FAKE["Fake implementation<br/>@torch.library.register_fake<br/>Returns empty tensor with correct shape"]
    COMPILE["torch.compile compatibility<br/>Compiler can trace through"]
    
    DEFINE --> IMPL
    DEFINE --> FAKE
    FAKE --> COMPILE
```

### Example: BitBlas Custom Op

[hqq/backends/bitblas.py:18-36]() demonstrates registering a custom matmul operation:

```python
@torch.library.custom_op("hqq::matmul_bitblas", mutates_args=())
def matmul_bitblas(
    x: Tensor, W_q: Tensor, scale: Tensor, zero: Tensor, 
    out_features: int, eng_tag: str
) -> Tensor:
    # Actual implementation
    origin_x_size = x.size()
    x = x.reshape(-1, origin_x_size[-1])
    c = HQQLinearBitBlas.ENG_CACHE[eng_tag](x, W_q, scale=scale, zeros=zero)
    new_shape = origin_x_size[:-1] + (out_features,)
    c = c.reshape(new_shape)
    return c

@torch.library.register_fake("hqq::matmul_bitblas")
def matmul_bitblas_fake(
    x: Tensor, W_q: Tensor, scale: Tensor, zero: Tensor,
    out_features: int, eng_tag: str
) -> Tensor:
    # Fake implementation for shape inference
    return torch.empty(
        [x.shape[0], x.shape[1], out_features], 
        device=W_q.device, 
        dtype=scale.dtype
    )
```

**Key Points:**
- Custom op name uses namespace `"hqq::"` to avoid conflicts
- `mutates_args=()` indicates no in-place modifications
- Fake implementation must return tensor with correct shape/dtype/device
- Used in forward pass: [hqq/backends/bitblas.py:146-150]()

### ATEN Backend Registration

The ATEN backend also uses custom op registration [hqq/core/quantize.py:257-263]():

```python
@torch.library.custom_op("hqq::hqq_aten_dequantize", mutates_args=())
def hqq_aten_dequantize(
    W_q: Tensor, scale: Tensor, zero: Tensor, 
    N: int, K: int, group_size: int, nbits: int, axis: int, packing: str
) -> Tensor:
    return hqq_aten.dequantize(W_q, scale, zero, N, K, group_size, nbits, axis, packing)
```

Sources: [hqq/backends/bitblas.py:18-36](), [hqq/core/quantize.py:257-263]()

---

## Model Integration via Patching

Once you have a custom layer class, you need to integrate it into models by replacing `HQQLinear` layers.

### Patching Architecture

```mermaid
graph TB
    subgraph "Model Traversal"
        MODEL["HQQ Quantized Model<br/>Contains HQQLinear layers"]
        PATCH_CALL["patch_linearlayers(model, patch_fn)"]
        ITER["Iterate all modules<br/>base_class.patch_linearlayers()"]
    end
    
    subgraph "Patch Function Logic"
        PATCH_FN["patch_hqq_to_custom(layer, params)"]
        TYPE_CHECK{"isinstance(layer, HQQLinear)<br/>or HQQLinearLoRA?"}
        EXTRACT["Extract hqq_layer"]
        VALIDATE["check(hqq_layer)<br/>Validate constraints"]
        VALID{"Valid?"}
        CREATE["Create custom layer<br/>CustomLinear(hqq_layer)"]
        CLEANUP["Delete old layer data<br/>torch.cuda.empty_cache()"]
        RETURN_CUSTOM["Return custom layer"]
        RETURN_ORIG["Return original layer<br/>+ print warning"]
    end
    
    MODEL --> PATCH_CALL
    PATCH_CALL --> ITER
    ITER --> PATCH_FN
    PATCH_FN --> TYPE_CHECK
    TYPE_CHECK -->|Yes| EXTRACT
    TYPE_CHECK -->|No| RETURN_ORIG
    EXTRACT --> VALIDATE
    VALIDATE --> VALID
    VALID -->|Yes| CREATE
    VALID -->|No| RETURN_ORIG
    CREATE --> CLEANUP
    CLEANUP --> RETURN_CUSTOM
```

### Patch Function Template

Based on [hqq/backends/bitblas.py:174-207]() and [hqq/backends/torchao.py:299-344]():

```python
def patch_hqq_to_custom(layer, patch_params):
    """Replace HQQLinear with custom backend layer."""
    
    # Extract HQQLinear from layer (may be wrapped in LoRA)
    hqq_layer = None
    if isinstance(layer, HQQLinear):
        hqq_layer = layer
    elif isinstance(layer, HQQLinearLoRA):
        hqq_layer = layer.linear_layer
    
    if hqq_layer is None:
        return layer
    
    # Validate constraints
    if not HQQLinearCustomBackend.check(hqq_layer):
        print(f"Skipping custom backend for {getattr(hqq_layer, 'name', None)}")
        return layer
    
    # Create custom layer
    custom_layer = HQQLinearCustomBackend(hqq_layer)
    
    # Cleanup old layer
    del hqq_layer.W_q
    del hqq_layer.meta
    del hqq_layer
    torch.cuda.empty_cache()
    
    # Return appropriate type
    if isinstance(layer, HQQLinear):
        return custom_layer
    
    if isinstance(layer, HQQLinearLoRA):
        # Preserve LoRA wrapper
        layer.linear_layer = custom_layer
        return layer
    
    return layer


def replace_with_custom_backend(model):
    """Apply patching to entire model."""
    patch_linearlayers(model, patch_hqq_to_custom)
    cleanup()
```

**Important Considerations:**
1. **LoRA Compatibility**: Check if layer is `HQQLinearLoRA` and preserve the wrapper
2. **Constraint Validation**: Use `check()` method to verify compatibility
3. **Memory Cleanup**: Delete old tensors and call `torch.cuda.empty_cache()`
4. **Fallback Logic**: Return original layer if constraints not met
5. **Layer Names**: Use `getattr(hqq_layer, 'name', None)` for debugging

Sources: [hqq/backends/bitblas.py:166-207](), [hqq/backends/torchao.py:291-344]()

---

## Constraint Validation

Backends typically have specific requirements that must be validated before conversion.

### Common Constraints

| Constraint | Description | Example Backends |
|------------|-------------|------------------|
| `nbits` | Supported bit-widths | TorchAO: 4-bit only<br/>BitBlas: 1,2,4-bit |
| `axis` | Quantization axis | TorchAO/BitBlas: axis=1 only |
| `group_size` | Grouping parameter | TorchAO: 32,64,128,256 or None<br/>BitBlas: 128 or None |
| `compute_dtype` | Computation data type | TorchAO: bfloat16<br/>BitBlas: float16 |
| Hardware | GPU architecture | BitBlas: 3090/4090<br/>TorchAO: Ada GPUs |

### Validation Implementation

Example from [hqq/backends/torchao.py:62-77]():

```python
assert self.axis == 1, "Only axis==1 is supported"
assert self.nbits in [4], "Unsupported nbits."
assert self.compute_dtype is bfloat16, "Only bfloat16 compute_dtype is supported."
assert self.groupsize in [None, 32, 64, 128, 256], "Unsupported groupsize."
assert self.inner_k_tiles in [2, 4, 8], "Unsupported tile."
```

Example from [hqq/backends/bitblas.py:127-133]():

```python
@staticmethod
def check(hqq_layer):
    is_valid = True
    is_valid = is_valid and hqq_layer.meta["nbits"] in [4, 2, 1]
    is_valid = is_valid and hqq_layer.meta["axis"] in [1]
    is_valid = is_valid and hqq_layer.meta["group_size"] in [None, 32, 64, 128, 256]
    is_valid = is_valid and hqq_layer.compute_dtype in [float16]
    return is_valid
```

### Constraint Checking Pattern

```mermaid
flowchart TB
    LAYER["HQQLinear layer"]
    
    subgraph "Constraint Checks"
        CHECK_NBITS["Check nbits<br/>meta['nbits'] in supported_bits"]
        CHECK_AXIS["Check axis<br/>meta['axis'] == required_axis"]
        CHECK_DTYPE["Check compute_dtype<br/>compute_dtype == required_dtype"]
        CHECK_GROUP["Check group_size<br/>meta['group_size'] in supported_sizes"]
    end
    
    RESULT{"All checks pass?"}
    CONVERT["Proceed with conversion"]
    SKIP["Skip conversion<br/>Print warning<br/>Return original layer"]
    
    LAYER --> CHECK_NBITS
    CHECK_NBITS --> CHECK_AXIS
    CHECK_AXIS --> CHECK_DTYPE
    CHECK_DTYPE --> CHECK_GROUP
    CHECK_GROUP --> RESULT
    
    RESULT -->|Yes| CONVERT
    RESULT -->|No| SKIP
```

Sources: [hqq/backends/torchao.py:62-77](), [hqq/backends/bitblas.py:127-133]()

---

## Weight Format Conversion Details

Converting HQQ weights to custom formats is often the most complex part of backend development.

### HQQ Weight Format

HQQ stores quantized weights with the following structure:

**Quantized Weights (`W_q`):**
- Packed bits stored efficiently (e.g., 2 4-bit values per uint8)
- Shape depends on packing format
- Accessed via `Quantizer.unpack[meta["packing"]](W_q)` to get unpacked values

**Metadata (`meta` dict):**
```python
{
    "scale": Tensor,      # Dequantization scale factor
    "zero": Tensor,       # Zero-point offset
    "nbits": int,         # Bit width (1-8)
    "group_size": int,    # Group size for quantization
    "axis": int,          # Quantization axis (0 or 1)
    "shape": tuple,       # Original weight shape [out_features, in_features]
    "packing": str,       # Packing format ("4bit_u8", "2bit_u8", etc.)
}
```

### Conversion Flow

```mermaid
flowchart TB
    subgraph "HQQ Format"
        HQQ_WQ["W_q (packed)<br/>BitPacked format"]
        HQQ_META["meta dict<br/>scale, zero<br/>nbits, group_size, axis"]
    end
    
    subgraph "Unpacking"
        UNPACK["Quantizer.unpack(W_q)<br/>Returns int tensor"]
        UNPACKED["Unpacked W_q<br/>Integer values [0, 2^nbits-1]"]
    end
    
    subgraph "Metadata Transform"
        META_EXTRACT["Extract scale, zero"]
        META_RESHAPE["Reshape for target format<br/>Different grouping/axis"]
        META_CONVERT["Convert quantization params<br/>HQQ format → Target format"]
    end
    
    subgraph "Weight Transform"
        WEIGHT_RESHAPE["Reshape weights<br/>Match target layout"]
        WEIGHT_REPACK["Repack with target packing<br/>Hardware-specific bit layout"]
        WEIGHT_TRANSFORM["Apply target kernel transform<br/>E.g., matmul_eng.transform_weight()"]
    end
    
    subgraph "Custom Format"
        CUSTOM_WQ["Custom W_q<br/>Hardware layout"]
        CUSTOM_META["Custom metadata<br/>Transformed scale/zero"]
    end
    
    HQQ_WQ --> UNPACK
    HQQ_META --> META_EXTRACT
    
    UNPACK --> UNPACKED
    UNPACKED --> WEIGHT_RESHAPE
    
    META_EXTRACT --> META_RESHAPE
    META_RESHAPE --> META_CONVERT
    
    WEIGHT_RESHAPE --> WEIGHT_REPACK
    WEIGHT_REPACK --> WEIGHT_TRANSFORM
    
    WEIGHT_TRANSFORM --> CUSTOM_WQ
    META_CONVERT --> CUSTOM_META
```

### TorchAO Conversion Example

The TorchAO backend [hqq/backends/torchao.py:201-241]() converts HQQ quantization parameters to PyTorch's int4 format:

**Parameter Transformation:**
1. HQQ uses: `W_dequant = (W_q - zero) * scale`
2. PyTorch uses: `W_dequant = W_q * scale + zero_offset`
3. Conversion: `new_zero = (scale * dump) - zero * scale` where `dump = 2^(nbits-1)`

**Weight Transformation:**
```python
def hqq_quants_to_torch_quants(self, W_q, scales, zeros, shape, nbits=4):
    # Convert quantization parameters
    max_int = 2**nbits - 1
    dump = 2 ** (nbits - 1)
    new_zeros = (scales * dump) - zeros * scales
    min_val = new_zeros - scales * dump
    
    # Dequantize with HQQ params
    W_r = (W_q - zeros) * scales
    
    # Re-quantize with PyTorch params
    W_q = (W_r.sub(min_val)
              .div(scales)
              .round()
              .clamp_(0, max_int)
              .to(torch.int32)
              .reshape(shape))
    
    # Pack for int4pack_mm
    if float(torch.__version__[:3]) >= 2.5:
        W_q = (W_q[::, ::2] << 4 | W_q[::, 1::2]).to(torch.uint8)
    
    return W_q, scales, new_zeros
```

### BitBlas Conversion Example

BitBlas [hqq/backends/bitblas.py:64-116]() requires different metadata shapes and weight transformation:

```python
# Reshape metadata from HQQ format to BitBlas format
self.meta_shape_bitblas = (
    self.out_features,
    self.in_features // self.group_size,
)
self.meta_shape_hqq = (
    (self.in_features * self.out_features) // self.group_size,
    1,
)  # axis=1

# Transform weights using BitBlas kernel
self.W_q = self.matmul_eng.transform_weight(
    self.W_q.reshape(self.shape)
).to(self.device)

# Reshape metadata to match BitBlas expectations
self.zero.data = self.zero.data.view(self.meta_shape_bitblas)
self.scale.data = self.scale.data.view(self.meta_shape_bitblas)
```

**Handling group_size=None:**

When `group_size=None`, weights are quantized per-channel. Custom backends often need to artificially group these:

```python
if self.group_size is None:
    self.group_size = 128  # Default grouping
    self.W_q = self.W_q.reshape([-1, self.group_size])
    self.scale = self.reshape_meta_axis1(self.scale, self.group_size, self.shape)
    self.zero = self.reshape_meta_axis1(self.zero, self.group_size, self.shape)
```

Sources: [hqq/backends/torchao.py:201-241](), [hqq/backends/bitblas.py:64-125]()

---

## Best Practices and Guidelines

### Development Checklist

1. **Constraint Definition**
   - [ ] Document supported nbits, axis, compute_dtype
   - [ ] Define supported group_sizes
   - [ ] Specify hardware requirements
   - [ ] Implement `check()` static method

2. **Weight Conversion**
   - [ ] Handle unpacking of HQQ weights
   - [ ] Implement metadata transformation
   - [ ] Handle edge cases (group_size=None, etc.)
   - [ ] Test with various weight shapes

3. **Forward Pass**
   - [ ] Implement efficient matmul operation
   - [ ] Handle bias addition
   - [ ] Support variable batch sizes and sequence lengths
   - [ ] Test numerical accuracy vs. dequantize + matmul

4. **Integration**
   - [ ] Implement patching function
   - [ ] Handle HQQLinearLoRA wrapper
   - [ ] Add proper error messages and warnings
   - [ ] Include memory cleanup

5. **torch.compile Compatibility**
   - [ ] Register custom ops if needed
   - [ ] Implement fake functions for shape inference
   - [ ] Test with torch.compile enabled
   - [ ] Verify no graph breaks

6. **Testing**
   - [ ] Unit tests for weight conversion
   - [ ] Forward pass accuracy tests
   - [ ] End-to-end model tests
   - [ ] Performance benchmarks

### Performance Optimization Tips

1. **Memory Management**
   - Delete intermediate tensors explicitly
   - Call `torch.cuda.empty_cache()` after conversions
   - Use `contiguous()` tensors for CUDA kernels
   - Pin memory for CPU-GPU transfers if needed

2. **Kernel Optimization**
   - Fuse dequantization with matmul when possible
   - Use vendor-optimized libraries (cuBLAS, Triton, etc.)
   - Minimize data type conversions
   - Batch operations when possible

3. **Caching**
   - Cache compiled kernels (see BitBlas.ENG_CACHE example)
   - Reuse configurations for layers with same shapes
   - Cache weight transformations if deterministic

### Debugging Strategies

1. **Implement `dequantize()` method** to verify weight conversion:
```python
def dequantize(self) -> Tensor:
    """Reconstruct FP weights for debugging."""
    eye = torch.eye(self.in_features, dtype=self.compute_dtype, device=self.device)
    return self.matmul(eye).t()
```

2. **Compare outputs** with native HQQLinear:
```python
# Original HQQLinear
x = torch.randn(...).to(device)
y_ref = hqq_layer.forward(x)

# Custom backend
custom_layer = HQQLinearCustomBackend(hqq_layer)
y_custom = custom_layer.forward(x)

# Check similarity
error = torch.abs(y_ref - y_custom).max()
print(f"Max error: {error}")
```

3. **Profile performance**:
```python
import torch.utils.benchmark as benchmark

t = benchmark.Timer(
    stmt='layer.forward(x)',
    setup='x = torch.randn(batch, seq, in_features).to(device)',
    globals={'layer': layer, 'device': device, ...}
)
print(t.timeit(100))
```

### Common Pitfalls

| Issue | Symptom | Solution |
|-------|---------|----------|
| Shape mismatch | Runtime errors in matmul | Verify metadata reshaping matches kernel expectations |
| Dtype mismatch | Numerical errors or crashes | Ensure all tensors use correct compute_dtype |
| Non-contiguous tensors | Kernel failures | Call `.contiguous()` before custom ops |
| Memory leaks | OOM on repeated use | Delete old tensors, call empty_cache() |
| Graph breaks | Slow torch.compile | Register custom ops properly |
| Wrong axis handling | Poor accuracy | Verify axis parameter matches backend requirements |

Sources: [hqq/backends/torchao.py:23-398](), [hqq/backends/bitblas.py:39-208]()

---

## Integration with prepare_for_inference

Custom backends should integrate with HQQ's `prepare_for_inference` function to enable automatic backend selection. See [Backend Selection with prepare_for_inference](#6.1) for details on how this function orchestrates backend patching.

To add your custom backend:

1. Create a patching function following the pattern above
2. Add a conditional branch in `prepare_for_inference` (or equivalent)
3. Document constraints and requirements
4. Provide usage examples

Example integration pattern:
```python
def prepare_for_inference(model, backend='auto', ...):
    if backend == 'custom':
        replace_with_custom_backend(model)
    elif backend == 'torchao_int4':
        replace_with_torchInt4(model)
    # ... other backends
```

---

## Summary

Custom backend development in HQQ involves either:

1. **Simple backends**: Add a custom forward method to `HQQLinear` and register it in `HQQBackend` enum
2. **Complex backends**: Create a custom layer class with specialized weight formats and patching logic

Key implementation steps:
- Define and validate constraints
- Convert weight formats if needed
- Implement forward pass with custom kernel
- Register custom ops for torch.compile compatibility
- Integrate via patching functions
- Test thoroughly for correctness and performance

The modular architecture allows backends to coexist, with automatic fallback when constraints aren't met, enabling flexible deployment across different hardware platforms.

Sources: [hqq/core/quantize.py:269-1073](), [hqq/backends/torchao.py:1-398](), [hqq/backends/bitblas.py:1-208]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)
- [examples/vllm.py](examples/vllm.py)

</details>



## Purpose and Scope

This page provides complete working examples demonstrating common HQQ workflows and use cases. Each example shows end-to-end implementation with actual code paths, parameter configurations, and expected outputs. These tutorials are designed to help you quickly understand how to apply HQQ in real-world scenarios.

For detailed documentation on specific components:
- Core quantization concepts and configuration: see [Core Quantization System](#3)
- HuggingFace integration details: see [HuggingFace Transformers](#4.1)
- vLLM integration specifics: see [vLLM Integration](#4.2)
- Backend optimization techniques: see [Backend Selection with prepare_for_inference](#6.1)
- Fine-tuning workflows: see [PEFT and Fine-Tuning](#7)

The examples directory contains production-ready code that demonstrates:
- Basic model quantization and inference workflows
- Integration with vLLM for high-throughput deployment
- Parameter-efficient fine-tuning with LoRA adapters

---

## Example Files Overview

The HQQ repository provides two primary example scripts demonstrating different integration approaches:

| Example File | Primary Use Case | Key APIs Used | Target Audience |
|--------------|------------------|---------------|-----------------|
| `examples/hqq_lib_demo.py` | Direct HQQ library usage with maximum control | `AutoHQQHFModel`, `HFGenerator`, `prepare_for_inference` | Users needing fine-grained control over quantization |
| `examples/vllm.py` | Production inference with vLLM engine | `set_vllm_onthefly_hqq_quant`, `vllm.LLM` | Production deployments requiring high throughput |

```mermaid
graph TB
    subgraph "Example Scripts"
        HQQ_LIB["examples/hqq_lib_demo.py<br/>Direct Library Usage"]
        VLLM_EX["examples/vllm.py<br/>vLLM Integration"]
    end
    
    subgraph "Core HQQ APIs"
        AUTO_HQQ["AutoHQQHFModel<br/>quantize_model()<br/>save_quantized()"]
        BASE_CONFIG["BaseQuantizeConfig<br/>nbits, group_size, axis"]
        PREPARE["prepare_for_inference()<br/>Backend selection"]
        GENERATOR["HFGenerator<br/>Optimized generation"]
    end
    
    subgraph "vLLM APIs"
        SET_VLLM["set_vllm_onthefly_hqq_quant()<br/>Configuration"]
        VLLM_LLM["vllm.LLM<br/>On-the-fly quantization"]
    end
    
    subgraph "Common Dependencies"
        TRANSFORMERS["transformers<br/>AutoModelForCausalLM<br/>AutoTokenizer"]
        TORCH["PyTorch<br/>torch.bfloat16/float16"]
    end
    
    HQQ_LIB --> AUTO_HQQ
    HQQ_LIB --> BASE_CONFIG
    HQQ_LIB --> PREPARE
    HQQ_LIB --> GENERATOR
    HQQ_LIB --> TRANSFORMERS
    HQQ_LIB --> TORCH
    
    VLLM_EX --> SET_VLLM
    VLLM_EX --> VLLM_LLM
    VLLM_EX --> TORCH
    
    AUTO_HQQ -.->|uses| BASE_CONFIG
    GENERATOR -.->|requires| PREPARE
```

**Example Selection Matrix:**

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

## Basic Quantization Workflow

### Complete Execution Flow

The `examples/hqq_lib_demo.py` script demonstrates the canonical HQQ quantization workflow, covering model loading, quantization, backend optimization, and inference.

```mermaid
flowchart TB
    START["Script Start<br/>examples/hqq_lib_demo.py"]
    
    subgraph "Configuration Phase"
        CONFIG["Set Parameters<br/>device = 'cuda:0'<br/>backend = 'torchao_int4'<br/>compute_dtype = torch.bfloat16<br/>model_id"]
    end
    
    subgraph "Model Loading Phase"
        LOAD_TOK["Load Tokenizer<br/>AutoTokenizer.from_pretrained()"]
        LOAD_MODEL["Load Model<br/>AutoModelForCausalLM.from_pretrained()<br/>torch_dtype=compute_dtype<br/>attn_implementation='sdpa'"]
    end
    
    subgraph "Quantization Phase"
        QUANT_CFG["Create Quantization Config<br/>BaseQuantizeConfig<br/>nbits=4, group_size=64, axis=1"]
        QUANTIZE["Quantize Model<br/>AutoHQQHFModel.quantize_model()<br/>In-place modification"]
    end
    
    subgraph "Optimization Phase"
        PREPARE_INF["Backend Optimization<br/>prepare_for_inference()<br/>backend='torchao_int4'<br/>Patches layers"]
    end
    
    subgraph "Inference Phase - Option 1"
        CREATE_GEN["Create HFGenerator<br/>max_new_tokens=512<br/>compile='partial'<br/>enable_cuda_graph()"]
        GENERATE["Generate Text<br/>gen.generate()<br/>print_tokens=False"]
    end
    
    subgraph "Inference Phase - Option 2"
        PATCH_RT["Patch for Runtime<br/>patch_model_for_compiled_runtime()<br/>Separates prefill/decode"]
        MODEL_GEN["Standard Generate<br/>model.generate()<br/>cache_implementation='static'"]
    end
    
    START --> CONFIG
    CONFIG --> LOAD_TOK
    CONFIG --> LOAD_MODEL
    LOAD_TOK --> QUANT_CFG
    LOAD_MODEL --> QUANT_CFG
    QUANT_CFG --> QUANTIZE
    QUANTIZE --> PREPARE_INF
    
    PREPARE_INF --> CREATE_GEN
    CREATE_GEN --> GENERATE
    
    PREPARE_INF -.->|alternative| PATCH_RT
    PATCH_RT -.-> MODEL_GEN
```

**Code Entity Mapping:**

Sources: [examples/hqq_lib_demo.py:1-62]()

### Configuration Parameters

The example demonstrates critical configuration choices:

**Device and Compute Settings** [examples/hqq_lib_demo.py:6-9]():
- `device = 'cuda:0'`: Target GPU device
- `backend = "torchao_int4"`: Backend selection (alternatives: `"bitblas"`, `"gemlite"`)
- `compute_dtype = torch.bfloat16`: Computation precision (bfloat16 for torchao_int4, float16 for others)
- `cache_dir = None`: Optional model cache directory

**Quantization Configuration** [examples/hqq_lib_demo.py:22]():
- `BaseQuantizeConfig(nbits=4, group_size=64, axis=1)`: 4-bit quantization with 64-element groups along axis=1

**Backend Selection Logic:**

| Backend | Compute Dtype | Supported Bits | Axis Requirements | Hardware |
|---------|--------------|----------------|-------------------|----------|
| `torchao_int4` | `torch.bfloat16` | 4-bit only | axis=1 | Ada GPUs (RTX 4090) |
| `bitblas` | `torch.float16` | 4-bit, 2-bit | axis=1 | RTX 3090/4090 |
| `gemlite` | `torch.float16` | 1-8 bit | axis=1 | Modern GPUs |

Sources: [examples/hqq_lib_demo.py:6-11]()

### Model Loading and Quantization

**Loading Phase** [examples/hqq_lib_demo.py:18-19]():
```python
# Tokenizer loading
AutoTokenizer.from_pretrained(model_id, cache_dir=cache_dir)

# Model loading with specific configurations
AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype,      # Match backend requirements
    attn_implementation="sdpa",     # Use scaled dot-product attention
    cache_dir=cache_dir
)
```

**Quantization Execution** [examples/hqq_lib_demo.py:22-23]():
```python
# In-place quantization
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config,
    compute_dtype=compute_dtype, 
    device=device
)
```

This operation:
1. Identifies all `nn.Linear` layers in the model
2. Converts each to `HQQLinear` with quantized weights
3. Stores quantization metadata (scale, zero-point)
4. Moves quantized model to specified device

Sources: [examples/hqq_lib_demo.py:18-23]()

### Backend Optimization

**Optimization Call** [examples/hqq_lib_demo.py:30-31]():
```python
prepare_for_inference(model, backend=backend, verbose=True)
```

This function:
- Validates backend compatibility with quantization config
- Patches `HQQLinear` layers to use optimized kernels
- For `torchao_int4`: calls `patch_hqq_to_aoint4()`
- For `bitblas`: calls `patch_hqq_to_bitblas()`
- For `gemlite`: calls `patch_hqq_to_gemlite()`
- Falls back to native PyTorch backend if constraints not met

**Backend Constraint Validation:**

```mermaid
graph TB
    PREPARE["prepare_for_inference()<br/>backend parameter"]
    
    CHECK{"Validate<br/>Configuration"}
    
    CHECK -->|"backend='torchao_int4'<br/>nbits=4, axis=1, bfloat16"| PATCH_AO["patch_hqq_to_aoint4()<br/>Use torch.ops.aten<br/>_weight_int4pack_mm"]
    
    CHECK -->|"backend='bitblas'<br/>nbits=4/2, axis=1, float16"| PATCH_BB["patch_hqq_to_bitblas()<br/>Use BitBlas kernels"]
    
    CHECK -->|"backend='gemlite'<br/>nbits=1-8, axis=1"| PATCH_GL["patch_hqq_to_gemlite()<br/>Use Triton kernels"]
    
    CHECK -->|"invalid config"| FALLBACK["Fallback to Native<br/>PyTorch/ATEN backend<br/>Print warning"]
    
    PATCH_AO --> DONE["Optimized Model"]
    PATCH_BB --> DONE
    PATCH_GL --> DONE
    FALLBACK --> DONE
```

Sources: [examples/hqq_lib_demo.py:30-31]()

### Inference with HFGenerator

**HFGenerator Configuration** [examples/hqq_lib_demo.py:38-45]():
```python
gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",                                           # Compile decode_one_token only
    compile_options={"mode": "max-autotune-no-cudagraphs",      # Aggressive optimization
                     "fullgraph": True}                          # Compile entire function
).enable_cuda_graph()                                           # Use CUDA graphs for decode
```

**HFGenerator Features:**
- `compile="partial"`: Compiles only `decode_one_token()` function for faster iteration
- `compile="full"`: Compiles entire `model.forward()`
- `compile="runtime"`: Dynamic dispatch between compiled prefill/decode
- `enable_cuda_graph()`: Captures decode loop as CUDA graph to eliminate kernel launch overhead

**Generation Execution** [examples/hqq_lib_demo.py:47]():
```python
out = gen.generate("Write an essay about large language models.", print_tokens=False)
```

The `print_tokens=False` parameter controls real-time token streaming output.

Sources: [examples/hqq_lib_demo.py:35-48]()

### Alternative: Standard model.generate()

**Runtime Patching Approach** [examples/hqq_lib_demo.py:51-58]():
```python
# Patch for optimized runtime
patch_model_for_compiled_runtime(model, tokenizer)

# Apply chat template
inputs = tokenizer.apply_chat_template(
    [{"role": "user", "content": prompt}],
    tokenize=True,
    add_generation_prompt=True,
    return_tensors="pt",
    return_dict=True
)

# Generate with static cache
outputs = model.generate(
    **inputs.to(model.device),
    max_new_tokens=1000,
    cache_implementation="static",  # Pre-allocated KV cache
    pad_token_id=tokenizer.pad_token_id
)
```

This approach:
- Uses standard HuggingFace `generate()` API
- Applies `patch_model_for_compiled_runtime()` for optimization
- Requires `cache_implementation="static"` for torch.compile compatibility

Sources: [examples/hqq_lib_demo.py:51-58]()

---

## vLLM Integration Example

### vLLM On-The-Fly Quantization Flow

The `examples/vllm.py` script demonstrates vLLM integration with on-the-fly quantization, where models are quantized during loading rather than pre-quantized.

```mermaid
flowchart TB
    START["Script Start<br/>examples/vllm.py"]
    
    subgraph "Import Phase"
        IMPORT_TORCH["import torch"]
        IMPORT_VLLM["from vllm import LLM, SamplingParams"]
        IMPORT_HQQ["from hqq.utils.vllm<br/>import set_vllm_onthefly_hqq_quant"]
    end
    
    subgraph "Configuration Phase"
        SET_QUANT["set_vllm_onthefly_hqq_quant()<br/>weight_bits=4<br/>group_size=128<br/>quant_mode='static'<br/>skip_modules=['lm_head']"]
        
        ALT_INT8["Alternative: dynamic_int8<br/>weight_bits=8, group_size=None"]
        ALT_FP8["Alternative: dynamic_fp8<br/>weight_bits=8, group_size=None"]
    end
    
    subgraph "Model Loading Phase"
        CREATE_LLM["vllm.LLM()<br/>model=model_id<br/>max_model_len=4096<br/>gpu_memory_utilization=0.80<br/>dtype=torch.float16"]
        
        QUANT_HOOK["Quantization Hook Active<br/>Intercepts model loading<br/>Quantizes layers on-the-fly"]
    end
    
    subgraph "Inference Phase"
        SAMPLING["SamplingParams<br/>temperature=0.8<br/>top_p=0.95<br/>max_tokens=1024"]
        GENERATE["llm.generate()<br/>prompt list<br/>sampling_params"]
        OUTPUT["Extract Output<br/>outputs[0].outputs[0].text"]
    end
    
    START --> IMPORT_TORCH
    IMPORT_TORCH --> IMPORT_VLLM
    IMPORT_VLLM --> IMPORT_HQQ
    
    IMPORT_HQQ --> SET_QUANT
    SET_QUANT -.->|alternative| ALT_INT8
    SET_QUANT -.->|alternative| ALT_FP8
    
    SET_QUANT --> CREATE_LLM
    CREATE_LLM --> QUANT_HOOK
    QUANT_HOOK --> SAMPLING
    SAMPLING --> GENERATE
    GENERATE --> OUTPUT
```

Sources: [examples/vllm.py:1-21]()

### vLLM Configuration Options

**Quantization Mode Configuration** [examples/vllm.py:11]():

| Configuration | Weight Bits | Group Size | Quant Mode | Use Case |
|---------------|-------------|------------|------------|----------|
| A16W4 (4-bit) | 4 | 128 | `'static'` | Standard 4-bit quantization |
| A8W8 (int8) | 8 | `None` | `'dynamic_int8'` | Dynamic int8 activation + weight |
| A8W8 (fp8) | 8 | `None` | `'dynamic_fp8'` | Dynamic fp8 activation + weight |

**Function Call Syntax:**
```python
set_vllm_onthefly_hqq_quant(
    weight_bits=4,              # Quantization bit-width
    group_size=128,             # Quantization group size
    quant_mode='static',        # Quantization mode
    skip_modules=['lm_head']    # Modules to skip (keep in full precision)
)
```

**Key Parameters:**
- `weight_bits`: Controls weight quantization precision (1-8 bits)
- `group_size`: Number of elements per quantization group (smaller = finer granularity)
- `quant_mode`: Quantization strategy (`'static'`, `'dynamic_int8'`, `'dynamic_fp8'`, `'mxfp8'`)
- `skip_modules`: Layer names to exclude from quantization (typically output projection layers)

Sources: [examples/vllm.py:10-13]()

### vLLM Model Initialization

**LLM Object Creation** [examples/vllm.py:17]():
```python
llm = LLM(
    model=model_id,                    # HuggingFace model identifier
    max_model_len=4096,                # Maximum sequence length
    gpu_memory_utilization=0.80,       # GPU memory allocation (80%)
    dtype=torch.float16                # Computation dtype
)
```

**Execution Sequence:**
1. `set_vllm_onthefly_hqq_quant()` installs quantization hook in vLLM's model loading pipeline
2. `vllm.LLM()` constructor triggers model loading
3. Quantization hook intercepts each layer during loading
4. Layers are quantized according to configured parameters
5. Quantized model is ready for inference immediately

**Memory Management:**
- `gpu_memory_utilization=0.80`: Reserves 80% of GPU memory for model and KV cache
- Remaining 20% available for CUDA operations and overhead
- vLLM automatically manages KV cache allocation within reserved memory

Sources: [examples/vllm.py:15-17]()

### Inference and Sampling

**Sampling Configuration** [examples/vllm.py:18]():
```python
sampling_params = SamplingParams(
    temperature=0.8,        # Sampling temperature (higher = more random)
    top_p=0.95,            # Nucleus sampling threshold
    max_tokens=1024        # Maximum tokens to generate
)
```

**Generation Call** [examples/vllm.py:19-20]():
```python
outputs = llm.generate(
    ["What is the capital of Germany?"],  # List of prompts (batch processing)
    sampling_params                        # Sampling configuration
)

# Extract generated text
print(outputs[0].outputs[0].text)
```

**Output Structure:**
- `outputs[i]`: Result for i-th prompt in batch
- `outputs[i].outputs[j]`: j-th generation (if multiple generations requested)
- `outputs[i].outputs[j].text`: Generated text string

Sources: [examples/vllm.py:18-20]()

---

## Environment Setup and Dependencies

### Installation Commands

Both examples require specific installation steps to set up dependencies:

**For HQQ Library Demo** [examples/hqq_lib_demo.py:1-3]():
```bash
pip install git+https://github.com/mobiusml/hqq.git
pip install git+https://github.com/mobiusml/gemlite.git  # Optional: for gemlite backend
```

**Runtime Environment Variables:**
```bash
OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=0 ipython3
```
- `OMP_NUM_THREADS=8`: Limits CPU parallelism to prevent oversubscription
- `CUDA_VISIBLE_DEVICES=0`: Selects specific GPU device

**For vLLM Demo** [examples/vllm.py:1-3]():
```bash
DISABLE_CUDA=1 pip install git+https://github.com/mobiusml/hqq
pip install git+https://github.com/mobiusml/gemlite
VLLM_USE_V1=0 TRITON_PRINT_AUTOTUNING=1 ipython3
```
- `DISABLE_CUDA=1`: Disables CUDA kernel compilation during HQQ installation (vLLM handles CUDA separately)
- `VLLM_USE_V1=0`: Uses vLLM legacy runtime (v0)
- `TRITON_PRINT_AUTOTUNING=1`: Enables Triton kernel autotuning output for debugging

Sources: [examples/hqq_lib_demo.py:1-3](), [examples/vllm.py:1-3]()

### Python Package Dependencies

**Required Imports for HQQ Library Usage:**
```python
import torch                                          # PyTorch framework
from transformers import AutoModelForCausalLM         # HF model loading
from transformers import AutoTokenizer                # HF tokenizer
from hqq.models.hf.base import AutoHQQHFModel        # HQQ model utilities
from hqq.core.quantize import BaseQuantizeConfig     # Quantization configuration
from hqq.utils.patching import prepare_for_inference # Backend optimization
from hqq.utils.generation_hf import HFGenerator      # Optimized generation
```

**Required Imports for vLLM Usage:**
```python
import torch                                         # PyTorch framework
from vllm import LLM                                # vLLM inference engine
from vllm.sampling_params import SamplingParams     # Sampling configuration
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant  # vLLM quantization hook
```

Sources: [examples/hqq_lib_demo.py:5-15](), [examples/vllm.py:5-10]()

---

## Comparison: HQQ Library vs. vLLM Integration

### Workflow Comparison

```mermaid
graph TB
    subgraph "HQQ Library Workflow"
        HQQ1["Load Full Model<br/>AutoModelForCausalLM"]
        HQQ2["Quantize Model<br/>AutoHQQHFModel.quantize_model()"]
        HQQ3["Optimize Backend<br/>prepare_for_inference()"]
        HQQ4["Generate<br/>HFGenerator or model.generate()"]
        
        HQQ1 --> HQQ2
        HQQ2 --> HQQ3
        HQQ3 --> HQQ4
    end
    
    subgraph "vLLM Workflow"
        VLLM1["Configure Quantization<br/>set_vllm_onthefly_hqq_quant()"]
        VLLM2["Load Model<br/>vllm.LLM()<br/>Quantizes during loading"]
        VLLM3["Generate<br/>llm.generate()"]
        
        VLLM1 --> VLLM2
        VLLM2 --> VLLM3
    end
```

### Feature Comparison Matrix

| Feature | HQQ Library (`hqq_lib_demo.py`) | vLLM Integration (`vllm.py`) |
|---------|--------------------------------|------------------------------|
| **Quantization Timing** | Post-loading (explicit call) | On-the-fly (during loading) |
| **Backend Selection** | Manual via `prepare_for_inference()` | Automatic (vLLM managed) |
| **Supported Backends** | torchao_int4, bitblas, gemlite, marlin | vLLM-compatible backends |
| **Configuration Flexibility** | High (per-layer configs possible) | Medium (model-level configs) |
| **Compilation Options** | `torch.compile`, CUDA graphs via `HFGenerator` | vLLM internal optimizations |
| **Memory Management** | Manual device placement | Automatic via `gpu_memory_utilization` |
| **Batch Inference** | Limited (standard HF batching) | Optimized (continuous batching) |
| **Serving/Production** | Manual setup required | Production-ready out of box |
| **Model Saving** | `save_quantized()`, `save_to_safetensors()` | Not applicable (on-the-fly) |
| **Fine-tuning Support** | Yes (via `PeftUtils`) | No (inference only) |
| **Best Use Case** | Development, experimentation, fine-tuning | Production inference, serving |

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

## Running the Examples

### Executing HQQ Library Demo

**Step 1: Install dependencies**
```bash
pip install git+https://github.com/mobiusml/hqq.git
pip install git+https://github.com/mobiusml/gemlite.git  # Optional for gemlite backend
```

**Step 2: Run script**
```bash
OMP_NUM_THREADS=8 CUDA_VISIBLE_DEVICES=0 python examples/hqq_lib_demo.py
```

**Expected Output:**
1. Model loading progress (downloading from HuggingFace Hub if not cached)
2. Quantization progress with layer information
3. Backend optimization messages (if `verbose=True`)
4. Generated text output

**Customization Options:**
- Modify `model_id` [examples/hqq_lib_demo.py:10]() to use different models
- Adjust `quant_config` parameters [examples/hqq_lib_demo.py:22]() for different quantization settings
- Change `backend` [examples/hqq_lib_demo.py:7]() to test different execution backends
- Modify generation parameters in `HFGenerator` [examples/hqq_lib_demo.py:38-45]()

Sources: [examples/hqq_lib_demo.py:1-62]()

### Executing vLLM Demo

**Step 1: Install dependencies**
```bash
DISABLE_CUDA=1 pip install git+https://github.com/mobiusml/hqq
pip install vllm
pip install git+https://github.com/mobiusml/gemlite  # Optional
```

**Step 2: Run script**
```bash
VLLM_USE_V1=0 python examples/vllm.py
```

**Expected Output:**
1. vLLM initialization logs
2. Model loading with on-the-fly quantization
3. Generated response to prompt
4. Token generation statistics (tokens/second)

**Customization Options:**
- Modify quantization parameters in `set_vllm_onthefly_hqq_quant()` [examples/vllm.py:11]()
- Adjust `max_model_len` and `gpu_memory_utilization` [examples/vllm.py:17]()
- Change `SamplingParams` [examples/vllm.py:18]() for different generation behavior
- Test different models by changing `model_id` [examples/vllm.py:15]()

Sources: [examples/vllm.py:1-21]()

---

## Common Patterns and Best Practices

### Model Loading Patterns

**Pattern 1: Load and Quantize Separately** (HQQ Library)
```
Load model → Quantize model → Optimize backend → Inference
```
- Use when: Need control over each step, want to save quantized model
- See: [examples/hqq_lib_demo.py:18-31]()

**Pattern 2: On-the-Fly Quantization** (vLLM)
```
Configure quantization → Load model (auto-quantizes) → Inference
```
- Use when: Production serving, don't need to save quantized model
- See: [examples/vllm.py:11-17]()

### Backend Selection Strategy

```mermaid
graph TB
    START{"Use Case?"}
    
    START -->|"Development<br/>Debugging"| DEV["Use PyTorch Backend<br/>No special setup<br/>Works everywhere"]
    
    START -->|"RTX 4090<br/>4-bit quantization"| ADA["Use torchao_int4<br/>~158 tok/s<br/>nbits=4, axis=1"]
    
    START -->|"RTX 3090/4090<br/>4-bit or 2-bit"| AMPERE["Use bitblas<br/>High performance<br/>nbits=4/2, axis=1"]
    
    START -->|"Flexible bits<br/>1-8 bit"| FLEX["Use gemlite<br/>Most flexible<br/>nbits=1-8, axis=1"]
    
    START -->|"Production serving<br/>High throughput"| PROD["Use vLLM<br/>Automatic backend<br/>Continuous batching"]
```

### Memory Optimization Tips

**For HQQ Library:**
- Use smaller `group_size` for better quality but higher memory usage
- Choose `axis=1` to enable optimized backends (axis=0 only works with native backends)
- Set `compute_dtype=torch.bfloat16` on newer GPUs for speed
- Enable CUDA graphs via `HFGenerator.enable_cuda_graph()` for decode optimization

**For vLLM:**
- Adjust `gpu_memory_utilization` based on model size and batch requirements
- Use `max_model_len` to limit sequence length and reduce memory
- Skip quantizing output layers with `skip_modules=['lm_head']` if needed
- Consider `quant_mode='dynamic_int8'` for mixed precision scenarios

Sources: [examples/hqq_lib_demo.py:6-11](), [examples/hqq_lib_demo.py:38-45](), [examples/vllm.py:11](), [examples/vllm.py:17]()

---

## Integration with Other Pages

These examples demonstrate concepts detailed in other documentation sections:

- **Quantization Configuration:** Examples use `BaseQuantizeConfig` - see [Quantization Configuration](#3.2) for parameter details
- **Backend Optimization:** Examples call `prepare_for_inference()` - see [Backend Selection with prepare_for_inference](#6.1) for backend comparison
- **HFGenerator Usage:** Examples show optimized generation - see [Text Generation with HFGenerator](#6.3) for advanced features
- **vLLM Integration:** Examples demonstrate on-the-fly quantization - see [vLLM Integration](#4.2) for full API reference
- **Model Saving:** HQQ library example mentions serialization - see [Saving and Loading](#5.2) for all serialization methods
- **Fine-tuning:** For LoRA examples - see [PEFT and Fine-Tuning](#7) and [Fine-Tuning with LoRA Example](#10.3)

Sources: [examples/hqq_lib_demo.py:1-62](), [examples/vllm.py:1-21]()

---

# Page: Basic Quantization Example

# Basic Quantization Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/hqq_lib_demo.py](examples/hqq_lib_demo.py)

</details>



## Purpose and Scope

This page provides a complete, step-by-step walkthrough of quantizing a language model with HQQ and running inference. It demonstrates the fundamental workflow using the HQQ library API (`AutoHQQHFModel`), covering model loading, quantization configuration, layer replacement, and text generation.

For advanced optimization techniques like backend selection and compilation, see [Backend Selection with prepare_for_inference](#6.1) and [Compilation and CUDA Graphs](#6.2). For HuggingFace-native integration using `quantization_config`, see [HuggingFace Transformers](#4.1). For fine-tuning quantized models, see [LoRA Integration](#7.1).

## Prerequisites

The example assumes:
- PyTorch 2.0+ installed with CUDA support
- HQQ library installed: `pip install hqq` or `pip install git+https://github.com/dropbox/hqq.git`
- Transformers library for model loading
- Access to a CUDA-capable GPU

## Complete Workflow Overview

```mermaid
flowchart TB
    subgraph "Step 1: Model Loading"
        LOAD_MODEL["AutoModelForCausalLM.from_pretrained<br/>torch_dtype=compute_dtype<br/>Load to CPU initially"]
        LOAD_TOK["AutoTokenizer.from_pretrained<br/>For text encoding/decoding"]
    end
    
    subgraph "Step 2: Quantization Configuration"
        CREATE_CFG["BaseQuantizeConfig<br/>nbits=4<br/>group_size=64<br/>axis=1"]
        DEVICE["Select device<br/>cuda:0"]
        DTYPE["Select compute_dtype<br/>float16 or bfloat16"]
    end
    
    subgraph "Step 3: Quantization Process"
        QUANTIZE["AutoHQQHFModel.quantize_model<br/>model, quant_config<br/>compute_dtype, device"]
        
        INTERNAL["Internal Process:<br/>1. Identify nn.Linear layers<br/>2. Replace with HQQLinear<br/>3. Quantize weights<br/>4. Pack to low-bit format"]
    end
    
    subgraph "Step 4: Optimization (Optional)"
        PREPARE["prepare_for_inference<br/>backend selection<br/>torchao_int4/bitblas/gemlite"]
    end
    
    subgraph "Step 5: Inference"
        GEN_SETUP["Setup generation:<br/>HFGenerator or model.generate"]
        RUN_INF["Generate text<br/>Input prompt → Output tokens"]
    end
    
    subgraph "Step 6: Persistence (Optional)"
        SAVE_HQQ["AutoHQQHFModel.save_quantized<br/>HQQ format"]
        SAVE_SAFE["AutoHQQHFModel.save_to_safetensors<br/>Universal format"]
        LOAD_HQQ["AutoHQQHFModel.from_quantized<br/>Load saved model"]
    end
    
    LOAD_MODEL --> CREATE_CFG
    LOAD_TOK --> CREATE_CFG
    CREATE_CFG --> QUANTIZE
    DEVICE --> QUANTIZE
    DTYPE --> QUANTIZE
    
    QUANTIZE --> INTERNAL
    INTERNAL --> PREPARE
    PREPARE --> GEN_SETUP
    
    GEN_SETUP --> RUN_INF
    
    RUN_INF --> SAVE_HQQ
    RUN_INF --> SAVE_SAFE
    SAVE_HQQ --> LOAD_HQQ
    SAVE_SAFE --> LOAD_HQQ
```

**Sources:** [examples/hqq_lib_demo.py:1-62](), [Readme.md:102-125]()

## Step-by-Step Walkthrough

### Step 1: Import Dependencies and Load Model

The workflow begins by loading a full-precision model from HuggingFace. The model is initially loaded in CPU or specified dtype before quantization.

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig

# Configuration
device = 'cuda:0'
compute_dtype = torch.float16  # or torch.bfloat16
model_id = 'meta-llama/Meta-Llama-3-8B-Instruct'

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id, 
    torch_dtype=compute_dtype,
    attn_implementation="sdpa"
)
```

**Key classes:**
- `AutoModelForCausalLM`: Standard transformers model loader
- `AutoTokenizer`: Text encoding/decoding
- `AutoHQQHFModel`: HQQ model management wrapper

The model at this point contains standard `torch.nn.Linear` layers that will be replaced with `HQQLinear` layers.

**Sources:** [examples/hqq_lib_demo.py:6-19](), [Readme.md:104-106]()

### Step 2: Configure Quantization Parameters

Create a quantization configuration that specifies how weights will be quantized. The configuration determines bit-width, grouping strategy, and quantization axis.

```python
quant_config = BaseQuantizeConfig(
    nbits=4,        # 4-bit quantization
    group_size=64,  # Group 64 weights together
    axis=1          # Quantize along axis=1 for fast inference
)
```

**Configuration parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `nbits` | 1-8 | Bits per weight. 4-bit recommended for quality/speed balance |
| `group_size` | 32-128 | Number of weights sharing scale/zero. Lower = better quality, higher memory |
| `axis` | 0 or 1 | Quantization axis. `axis=1` enables optimized backends, `axis=0` better quality |

For detailed parameter documentation, see [Quantization Configuration](#3.2).

**Sources:** [Readme.md:59-61](), [examples/hqq_lib_demo.py:22]()

### Step 3: Quantize the Model

The `AutoHQQHFModel.quantize_model` method performs in-place quantization by identifying and replacing linear layers throughout the model.

```python
AutoHQQHFModel.quantize_model(
    model, 
    quant_config=quant_config, 
    compute_dtype=compute_dtype, 
    device=device
)
```

**What happens internally:**

```mermaid
flowchart LR
    subgraph "Before Quantization"
        LINEAR1["nn.Linear<br/>weight: float16<br/>bias: float16"]
    end
    
    subgraph "Quantization Process"
        IDENTIFY["Identify linear layers<br/>using linear_tags<br/>pattern matching"]
        CALC["Calculate per-group<br/>scale, zero<br/>Quantizer.quantize"]
        PACK["Pack weights<br/>to int format<br/>4-bit → uint8 packed"]
    end
    
    subgraph "After Quantization"
        HQQLINEAR["HQQLinear<br/>W_q: packed uint8<br/>meta: scale, zero, shape<br/>compute_dtype: float16"]
    end
    
    LINEAR1 --> IDENTIFY
    IDENTIFY --> CALC
    CALC --> PACK
    PACK --> HQQLINEAR
```

After this step:
- All `nn.Linear` layers are replaced with `HQQLinear` layers
- Weights are stored in packed low-bit format
- Model size reduced to ~25-30% of original (for 4-bit)
- Model is on specified device and ready for inference

**Sources:** [Readme.md:108-111](), [examples/hqq_lib_demo.py:23]()

### Step 4: Optimize for Inference (Optional)

Apply backend optimization to use hardware-accelerated kernels for faster inference. This step is optional but recommended for production use.

```python
from hqq.utils.patching import prepare_for_inference

# Select backend based on configuration
prepare_for_inference(model, backend="torchao_int4", verbose=True)
```

**Backend selection matrix:**

| Backend | Supported Configs | Performance | Hardware |
|---------|-------------------|-------------|----------|
| `torchao_int4` | 4-bit, axis=1, bfloat16 | High (~158 tok/s) | Ada GPUs |
| `bitblas` | 4/2-bit, axis=1, float16 | High | RTX 3090/4090 |
| `gemlite` | 1-8 bit, axis=1, float16 | Very High | Modern GPUs |

If configuration doesn't match backend requirements, HQQ falls back to native PyTorch backend with a warning.

For detailed backend documentation, see [Backend Selection with prepare_for_inference](#6.1).

**Sources:** [examples/hqq_lib_demo.py:30-31](), [Readme.md:140-153]()

### Step 5: Run Inference

Two approaches are available for text generation: using the custom `HFGenerator` (recommended) or standard `model.generate()`.

**Approach A: Using HFGenerator (Recommended)**

```python
from hqq.utils.generation_hf import HFGenerator

# Create generator with optimizations
gen = HFGenerator(
    model,
    tokenizer,
    max_new_tokens=512,
    do_sample=True,
    compile="partial",  # Compile decode loop only
    compile_options={"mode": "max-autotune-no-cudagraphs", "fullgraph": True}
).enable_cuda_graph()

# Generate text
output = gen.generate("Write an essay about large language models.", print_tokens=False)
print(output)
```

**Approach B: Using model.generate()**

```python
from hqq.utils.generation_hf import patch_model_for_compiled_runtime

# Patch for compiled runtime
patch_model_for_compiled_runtime(model, tokenizer)

# Prepare input
prompt = "Write an essay about large language models."
inputs = tokenizer.apply_chat_template(
    [{"role": "user", "content": prompt}], 
    tokenize=True, 
    add_generation_prompt=True, 
    return_tensors="pt", 
    return_dict=True
)

# Generate
outputs = model.generate(
    **inputs.to(model.device), 
    max_new_tokens=1000,
    cache_implementation="static",
    pad_token_id=tokenizer.pad_token_id
)

print(tokenizer.decode(outputs[0]))
```

The `HFGenerator` approach provides better performance through integrated compilation, CUDA graphs, and static caching. For detailed generation options, see [Text Generation with HFGenerator](#6.3).

**Sources:** [examples/hqq_lib_demo.py:34-58](), [Readme.md:71-73]()

### Step 6: Save and Load Quantized Models

Quantized models can be saved in two formats: HQQ-specific format or universal safetensors format.

**Saving:**

```python
# Option 1: Save in HQQ format (fastest loading)
save_dir = "./quantized_model"
AutoHQQHFModel.save_quantized(model, save_dir)
tokenizer.save_pretrained(save_dir)

# Option 2: Save as safetensors (compatible with vLLM)
AutoHQQHFModel.save_to_safetensors(model, save_dir)
```

**Loading:**

```python
# Load HQQ format
model = AutoHQQHFModel.from_quantized(save_dir)
tokenizer = AutoTokenizer.from_pretrained(save_dir)
```

**Important notes:**
- Models must be saved **before** applying backend optimizations (`prepare_for_inference`)
- HQQ-format models are **not** compatible with `AutoModelForCausalLM.from_pretrained()`
- Safetensors format is compatible with vLLM and transformers
- HQQ format preserves all quantization metadata for exact reconstruction

For detailed serialization options, see [Saving and Loading](#5.2).

**Sources:** [Readme.md:113-125](), [examples/hqq_lib_demo.py:26-27]()

## Code Entity Reference

This diagram maps high-level concepts to specific code classes and functions:

```mermaid
graph TB
    subgraph "User Actions"
        ACTION_LOAD["Load Model"]
        ACTION_QUANT["Quantize Model"]
        ACTION_OPT["Optimize Inference"]
        ACTION_GEN["Generate Text"]
        ACTION_SAVE["Save Model"]
    end
    
    subgraph "Code Entities - Classes"
        CLS_AUTOHQQ["AutoHQQHFModel<br/>hqq.models.hf.base"]
        CLS_BASECFG["BaseQuantizeConfig<br/>hqq.core.quantize"]
        CLS_HQQLINEAR["HQQLinear<br/>hqq.core.quantize"]
        CLS_GENERATOR["HFGenerator<br/>hqq.utils.generation_hf"]
        CLS_QUANTIZER["Quantizer<br/>hqq.core.quantize"]
    end
    
    subgraph "Code Entities - Functions"
        FN_QUANTIZE["AutoHQQHFModel.quantize_model<br/>In-place layer replacement"]
        FN_PREPARE["prepare_for_inference<br/>hqq.utils.patching"]
        FN_SAVE_Q["AutoHQQHFModel.save_quantized<br/>HQQ format"]
        FN_SAVE_S["AutoHQQHFModel.save_to_safetensors<br/>Universal format"]
        FN_LOAD["AutoHQQHFModel.from_quantized<br/>Load HQQ model"]
        FN_PATCH["patch_model_for_compiled_runtime<br/>Optimize for model.generate"]
    end
    
    subgraph "Core Operations"
        OP_REPLACE["Replace nn.Linear<br/>with HQQLinear"]
        OP_DEQUANT["Dequantize weights<br/>HQQLinear.dequantize"]
        OP_FORWARD["Forward pass<br/>HQQLinear.forward"]
        OP_BACKEND["Set backend<br/>HQQLinear.set_backend"]
    end
    
    ACTION_LOAD --> CLS_AUTOHQQ
    ACTION_QUANT --> FN_QUANTIZE
    FN_QUANTIZE --> CLS_BASECFG
    FN_QUANTIZE --> OP_REPLACE
    OP_REPLACE --> CLS_HQQLINEAR
    
    ACTION_OPT --> FN_PREPARE
    FN_PREPARE --> OP_BACKEND
    
    ACTION_GEN --> CLS_GENERATOR
    ACTION_GEN --> FN_PATCH
    CLS_GENERATOR --> OP_FORWARD
    OP_FORWARD --> OP_DEQUANT
    
    ACTION_SAVE --> FN_SAVE_Q
    ACTION_SAVE --> FN_SAVE_S
    ACTION_SAVE --> FN_LOAD
    
    CLS_HQQLINEAR --> CLS_QUANTIZER
```

**Key code entities:**

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `AutoHQQHFModel` | Class | `hqq.models.hf.base` | Model lifecycle management |
| `BaseQuantizeConfig` | Class | `hqq.core.quantize` | Quantization parameter container |
| `HQQLinear` | Class | `hqq.core.quantize` | Quantized linear layer implementation |
| `Quantizer` | Class | `hqq.core.quantize` | Low-level quantization operations |
| `HFGenerator` | Class | `hqq.utils.generation_hf` | Optimized text generation |
| `quantize_model` | Method | `AutoHQQHFModel` | Main quantization entry point |
| `prepare_for_inference` | Function | `hqq.utils.patching` | Backend optimization |

**Sources:** [Readme.md:56-74](), [Readme.md:102-125](), [examples/hqq_lib_demo.py:1-62]()

## Expected Results

After completing this workflow, you should observe:

**Memory Reduction:**
- 4-bit quantization: ~70-75% memory reduction (25-30% of original)
- 2-bit quantization: ~80-85% memory reduction (15-20% of original)
- Example: Llama-3-8B 16-bit (~16GB) → 4-bit (~4-5GB)

**Performance:**
- Unoptimized (PyTorch backend): ~50-80 tokens/second
- Optimized (torchao_int4): ~150-160 tokens/second
- Llama-3-8B 4-bit on RTX 4090: ~158 tokens/second

**Quality:**
- `axis=1, group_size=64`: Minimal perplexity degradation (<5%)
- `axis=0, group_size=64`: Better quality, slower inference
- Lower group_size: Better quality, higher memory overhead

**Model characteristics:**
- All `nn.Linear` layers replaced with `HQQLinear`
- Weights stored in packed integer format
- Forward pass includes on-the-fly dequantization
- Compatible with standard PyTorch operations

**Sources:** [Readme.md:24-28](), [Readme.md:153](), [examples/hqq_lib_demo.py:7-8]()

## Common Issues and Solutions

**Issue: CUDA out of memory during quantization**
- Solution: Load model with `device_map="cpu"` initially, quantize layer-by-layer
- See [Device Management and Multi-GPU](#5.3)

**Issue: Slow inference after quantization**
- Solution: Apply `prepare_for_inference` with appropriate backend
- Ensure `axis=1` for optimized backend support
- See [Backend Selection with prepare_for_inference](#6.1)

**Issue: Backend not supported for configuration**
- Solution: Check backend constraints (nbits, axis, compute_dtype)
- HQQ falls back to native backend automatically
- See [Backend Reference](#8)

**Issue: Model quality degradation**
- Solution: Decrease `group_size` (e.g., 64→32) or use `axis=0`
- Consider per-layer quantization for sensitive layers
- See [Custom Quantization Configurations](#5.1)

**Sources:** [Readme.md:27-32](), [Readme.md:139-155]()

---

# Page: vLLM Deployment Example

# vLLM Deployment Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vllm.py](examples/vllm.py)
- [hqq/utils/aria.py](hqq/utils/aria.py)
- [hqq/utils/vllm.py](hqq/utils/vllm.py)

</details>



## Purpose and Scope

This page demonstrates how to deploy HQQ-quantized models using vLLM for high-throughput inference. It covers two primary deployment approaches: on-the-fly quantization where models are quantized during vLLM initialization, and loading pre-quantized models. The page includes practical examples, backend selection strategies, and configuration options for different quantization modes.

For general vLLM integration concepts and architecture, see [vLLM Integration](#4.2). For backend-specific optimizations, see [Backend Reference](#8).

---

## Overview: vLLM Deployment Workflow

```mermaid
flowchart TB
    subgraph "Pre-Deployment Setup"
        INSTALL["Install Dependencies<br/>hqq + vllm + gemlite"]
        CHOOSE{"Deployment<br/>Strategy"}
    end
    
    subgraph "On-The-Fly Quantization Path"
        SET_QUANT["set_vllm_onthefly_hqq_quant()<br/>Configure: weight_bits, group_size,<br/>quant_mode, skip_modules"]
        CREATE_LLM["vllm.LLM()<br/>Model loaded and quantized<br/>on-the-fly"]
    end
    
    subgraph "Pre-Quantized Path"
        LOAD_PREQUANT["vllm.LLM()<br/>quantization='hqq_gemlite'<br/>or 'hqq_torch' or 'hqq_marlin'"]
        SET_BACKEND["Optional:<br/>set_vllm_hqq_backend()"]
    end
    
    subgraph "Inference Phase"
        SAMPLING["SamplingParams<br/>temperature, top_p, max_tokens"]
        GENERATE["llm.generate()<br/>High-throughput inference"]
        OUTPUT["Generated outputs"]
    end
    
    INSTALL --> CHOOSE
    
    CHOOSE -->|"On-the-fly"| SET_QUANT
    CHOOSE -->|"Pre-quantized"| SET_BACKEND
    
    SET_QUANT --> CREATE_LLM
    SET_BACKEND --> LOAD_PREQUANT
    
    CREATE_LLM --> SAMPLING
    LOAD_PREQUANT --> SAMPLING
    
    SAMPLING --> GENERATE
    GENERATE --> OUTPUT
```

**Sources:** [examples/vllm.py:1-21](), [hqq/utils/vllm.py:835-869]()

---

## Basic On-The-Fly Quantization Example

The simplest deployment uses on-the-fly quantization where models are quantized during vLLM initialization:

```python
import torch
from vllm import LLM
from vllm.sampling_params import SamplingParams
from hqq.utils.vllm import set_vllm_onthefly_hqq_quant

# Configure on-the-fly quantization
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='static',
    skip_modules=['lm_head']
)

# Load model with vLLM
model_id = "meta-llama/Llama-3.1-8B-Instruct"
llm = LLM(
    model=model_id,
    max_model_len=4096,
    gpu_memory_utilization=0.80,
    dtype=torch.float16
)

# Run inference
sampling_params = SamplingParams(
    temperature=0.8,
    top_p=0.95,
    max_tokens=1024
)
outputs = llm.generate(
    ["What is the capital of Germany?"],
    sampling_params
)
print(outputs[0].outputs[0].text)
```

### Key Components

| Component | Description |
|-----------|-------------|
| `set_vllm_onthefly_hqq_quant` | Patches vLLM to enable automatic quantization |
| `weight_bits` | Quantization bit-width (1, 2, 4, or 8) |
| `group_size` | Granularity of quantization parameters |
| `quant_mode` | Quantization mode (static, dynamic, fp8, etc.) |
| `skip_modules` | Layers to keep unquantized (typically lm_head) |

**Sources:** [examples/vllm.py:9-20](), [hqq/utils/vllm.py:836-869]()

---

## On-The-Fly Quantization Architecture

```mermaid
graph TB
    subgraph "User Code"
        USER_CONFIG["set_vllm_onthefly_hqq_quant<br/>weight_bits=4<br/>group_size=128"]
        USER_LLM["vllm.LLM(model_id)"]
    end
    
    subgraph "vLLM Patching - hqq/utils/vllm.py:841-868"
        PATCH_INIT["Patches LinearBase.__init__<br/>Injects HQQOnTheFlyConfig"]
    end
    
    subgraph "Configuration Layer"
        ONTHEFLY_CONFIG["HQQOnTheFlyConfig<br/>hqq/utils/vllm.py:579-642"]
        GET_QUANT_METHOD["get_quant_method()<br/>Returns HQQOnTheFlyMethod"]
    end
    
    subgraph "Quantization Layer"
        ONTHEFLY_METHOD["HQQOnTheFlyMethod<br/>hqq/utils/vllm.py:645-801"]
        CREATE_WEIGHTS["create_weights()<br/>Registers weight parameter"]
        PROCESS_WEIGHTS["process_weights_after_loading()<br/>Quantizes on load"]
    end
    
    subgraph "Backend Selection - Lines 686-778"
        CHECK_NBITS{"weight_bits?"}
        BACKEND_8BIT["8-bit:<br/>gemlite A8W8 variants<br/>or HQQLinear"]
        BACKEND_4BIT["4-bit:<br/>MXFP/NVFP modes<br/>or HQQLinear + gemlite"]
    end
    
    subgraph "Execution"
        COMPILE["torch.compile()<br/>Optimized forward pass"]
        APPLY["apply()<br/>layer.quant_layer(x)"]
    end
    
    USER_CONFIG --> PATCH_INIT
    PATCH_INIT --> USER_LLM
    USER_LLM --> ONTHEFLY_CONFIG
    ONTHEFLY_CONFIG --> GET_QUANT_METHOD
    GET_QUANT_METHOD --> ONTHEFLY_METHOD
    ONTHEFLY_METHOD --> CREATE_WEIGHTS
    CREATE_WEIGHTS --> PROCESS_WEIGHTS
    PROCESS_WEIGHTS --> CHECK_NBITS
    
    CHECK_NBITS -->|"8"| BACKEND_8BIT
    CHECK_NBITS -->|"4"| BACKEND_4BIT
    
    BACKEND_8BIT --> COMPILE
    BACKEND_4BIT --> COMPILE
    COMPILE --> APPLY
```

**Sources:** [hqq/utils/vllm.py:836-869](), [hqq/utils/vllm.py:579-642](), [hqq/utils/vllm.py:645-801]()

---

## Quantization Modes

### Weight-Only Quantization (A16Wn)

Static quantization with 16-bit activations and n-bit weights:

```python
# 4-bit weight-only (default)
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=64,
    quant_mode='static',
    skip_modules=['lm_head']
)
```

### Dynamic 8-bit Quantization (A8W8)

Quantizes both activations and weights dynamically:

```python
# Integer 8-bit (A8W8 int8)
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=None,
    quant_mode='dynamic_int8',
    skip_modules=['lm_head']
)

# Floating-point 8-bit (A8W8 fp8)
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=None,
    quant_mode='dynamic_fp8',
    skip_modules=['lm_head']
)
```

### Microscaling Formats (MXFP)

Advanced quantization formats with block-wise scaling:

```python
# MXFP8 activations, MXFP8 weights
set_vllm_onthefly_hqq_quant(
    weight_bits=8,
    group_size=128,
    quant_mode='dynamic_mxfp8',
    skip_modules=['lm_head']
)

# MXFP8 activations, MXFP4 weights
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='dynamic_mxfp8',
    skip_modules=['lm_head']
)

# MXFP4 activations, MXFP4 weights
set_vllm_onthefly_hqq_quant(
    weight_bits=4,
    group_size=128,
    quant_mode='dynamic_mxfp4',
    skip_modules=['lm_head']
)
```

### Quantization Mode Mapping

```mermaid
graph LR
    subgraph "8-bit Modes"
        A8W8_INT["dynamic_int8<br/>Integer 8-bit"]
        A8W8_FP["dynamic_fp8<br/>Float 8-bit"]
        A8W8_MX["dynamic_mxfp8<br/>Microscaling 8-bit"]
        A16W8["static<br/>Weight-only 8-bit"]
    end
    
    subgraph "4-bit Modes"
        A16W4["static<br/>Weight-only 4-bit"]
        A8W4_MX["dynamic_mxfp8<br/>MXFP8 x MXFP4"]
        A4W4_MX["dynamic_mxfp4<br/>MXFP4 x MXFP4"]
        A4W4_NV["dynamic_nvfp4<br/>NVFP4 x NVFP4"]
    end
    
    subgraph "Implementation - hqq/utils/vllm.py"
        GEMLITE_8["gemlite.helper<br/>A8W8_* processors<br/>Lines 711-726"]
        GEMLITE_4["gemlite.helper<br/>A*W4_* processors<br/>Lines 749-777"]
        HQQ_LINEAR["HQQLinear.from_weights<br/>Fallback backend<br/>Lines 729-767"]
    end
    
    A8W8_INT --> GEMLITE_8
    A8W8_FP --> GEMLITE_8
    A8W8_MX --> GEMLITE_8
    A16W8 --> GEMLITE_8
    
    A16W4 --> HQQ_LINEAR
    A8W4_MX --> GEMLITE_4
    A4W4_MX --> GEMLITE_4
    A4W4_NV --> GEMLITE_4
    
    GEMLITE_8 -.->|fallback| HQQ_LINEAR
    GEMLITE_4 -.->|fallback| HQQ_LINEAR
```

**Sources:** [hqq/utils/vllm.py:701-778](), [examples/vllm.py:11-13]()

---

## Pre-Quantized Model Loading

For pre-quantized models saved in HQQ format:

```python
from vllm import LLM

# Load with GemLite backend (default, best performance)
llm = LLM(
    model="path/to/quantized/model",
    quantization="hqq_gemlite",
    dtype=torch.float16
)

# Load with PyTorch backend (maximum compatibility)
llm = LLM(
    model="path/to/quantized/model",
    quantization="hqq_torch",
    dtype=torch.float16
)

# Load with Marlin backend (pre-quantized Marlin format)
llm = LLM(
    model="path/to/marlin/quantized/model",
    quantization="hqq_marlin",
    dtype=torch.float16
)
```

### Backend Configurations

```mermaid
graph TB
    subgraph "Backend Configs"
        GEMLITE_CFG["HQQGemLiteConfig<br/>hqq/utils/vllm.py:472-506"]
        PYTORCH_CFG["HQQPytorchConfig<br/>hqq/utils/vllm.py:384-414"]
        MARLIN_CFG["HQQMarlinConfig<br/>vllm.model_executor.layers"]
    end
    
    subgraph "Linear Methods"
        GEMLITE_LINEAR["HQQGemLiteVLLMLinear<br/>hqq/utils/vllm.py:508-558"]
        PYTORCH_LINEAR["HQQPytorchVLLMLinear<br/>hqq/utils/vllm.py:416-465"]
        MARLIN_LINEAR["HQQMarlinLinear<br/>vllm native"]
    end
    
    subgraph "Execution Backend"
        GEMLITE_EXEC["GemLiteLinear<br/>Triton kernels<br/>1-8 bit support"]
        PYTORCH_EXEC["Quantizer.unpack<br/>+ torch.matmul<br/>Pure PyTorch"]
        MARLIN_EXEC["Marlin kernels<br/>Pre-packed format"]
    end
    
    GEMLITE_CFG -->|"get_quant_method()"| GEMLITE_LINEAR
    PYTORCH_CFG -->|"get_quant_method()"| PYTORCH_LINEAR
    MARLIN_CFG -->|"get_quant_method()"| MARLIN_LINEAR
    
    GEMLITE_LINEAR -->|"process_weights_after_loading"| GEMLITE_EXEC
    PYTORCH_LINEAR -->|"process_weights_after_loading"| PYTORCH_EXEC
    MARLIN_LINEAR -->|"process_weights_after_loading"| MARLIN_EXEC
```

**Sources:** [hqq/utils/vllm.py:384-558](), [hqq/utils/vllm.py:174-178]()

---

## Backend Selection and Management

### Setting Default Backend

```python
from hqq.utils.vllm import set_vllm_hqq_backend, VLLM_HQQ_BACKEND

# Use GemLite (best performance, requires installation)
set_vllm_hqq_backend(VLLM_HQQ_BACKEND.GEMLITE)

# Use PyTorch (maximum compatibility)
set_vllm_hqq_backend(VLLM_HQQ_BACKEND.PYTORCH)

# Use Marlin (pre-quantized models only)
set_vllm_hqq_backend(VLLM_HQQ_BACKEND.MARLIN)
```

### Backend Characteristics

| Backend | Bit Support | Axis | Requirements | Performance |
|---------|-------------|------|--------------|-------------|
| `GEMLITE` | 1, 2, 4, 8 | 1 | gemlite library | Highest |
| `PYTORCH` | 1, 2, 4, 8 | 0, 1 | None (pure torch) | Medium |
| `MARLIN` | 4 | - | Pre-quantized format | Highest |

**Sources:** [hqq/utils/vllm.py:564-833](), [hqq/utils/vllm.py:825-833]()

---

## Weight Loading and Distribution

### Weight Parameter Classes

The vLLM integration uses specialized parameter classes for efficient weight loading:

```mermaid
graph TB
    subgraph "Parameter Types"
        HQQ_WEIGHT["HQQweightParameter<br/>hqq/utils/vllm.py:111-151"]
        ONTHEFLY_WEIGHT["HQQOnTheFlyweightParameter<br/>hqq/utils/vllm.py:153-171"]
        ZERO_SCALE["HQQZeroScaleParameter<br/>vllm native"]
    end
    
    subgraph "Loading Methods"
        LOAD_COL["load_merged_column_weight<br/>Unpacks + GPTQ packs"]
        LOAD_ROW["load_row_parallel_weight<br/>Handles row parallelism"]
        LOAD_QKV["load_qkv_weight<br/>Attention projection"]
    end
    
    subgraph "Unpacking Pipeline"
        UNPACK["Quantizer.unpack<br/>Bit unpacking<br/>Lines 120, 131, 142"]
        RESHAPE["Reshape to target dims"]
        GPTQ_PACK["gptq_pack()<br/>Repack for vLLM<br/>Lines 80-88, 122-127"]
    end
    
    HQQ_WEIGHT --> LOAD_COL
    HQQ_WEIGHT --> LOAD_ROW
    HQQ_WEIGHT --> LOAD_QKV
    
    LOAD_COL --> UNPACK
    LOAD_ROW --> UNPACK
    LOAD_QKV --> UNPACK
    
    UNPACK --> RESHAPE
    RESHAPE --> GPTQ_PACK
```

**Sources:** [hqq/utils/vllm.py:111-171](), [hqq/utils/vllm.py:53-99]()

---

## Configuration Parameters

### HQQOnTheFlyConfig Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `weight_bits` | int | Quantization bits (1, 2, 4, 8) | 4 |
| `group_size` | int | Group size for quantization | 64 |
| `quant_mode` | str | Quantization mode (see modes table) | "static" |
| `skip_modules` | List[str] | Modules to skip quantization | ["lm_head", "visual", "vision"] |

### Base Configuration Parameters

For pre-quantized models (`HQQBaseVLLMConfig`):

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `weight_bits` | int | Quantization bits | Required |
| `group_size` | int | Group size | Required |
| `axis` | int | Quantization axis (0 or 1) | 1 |
| `skip_modules` | List[str] | Modules to skip | None |

**Sources:** [hqq/utils/vllm.py:579-624](), [hqq/utils/vllm.py:184-241]()

---

## Performance Considerations

### Compilation and Optimization

The on-the-fly method automatically applies `torch.compile` to the forward pass:

```python
# Enable/disable compilation globally
HQQOnTheFlyMethod.enable_compile = True  # Default

# Customize compilation options
COMPILE_OPTIONS = {"mode": "max-autotune-no-cudagraphs"}
```

### Memory Management

```mermaid
graph LR
    subgraph "Weight Loading"
        LOAD["Full precision weights<br/>loaded temporarily"]
        QUANT["Quantized on-the-fly<br/>~4-8x compression"]
        CLEANUP["torch.cuda.empty_cache()<br/>Lines 780, 788"]
    end
    
    subgraph "Backend Conversion"
        GEMLITE_PACK["GemLiteLinear.pack()<br/>Efficient format"]
        PYTORCH_PACK["Quantizer.pack<br/>Repacked format"]
    end
    
    subgraph "Final State"
        OPTIMIZED["Optimized representation<br/>Compiled forward pass"]
        DELETED["Original weights deleted<br/>Lines 543, 787"]
    end
    
    LOAD --> QUANT
    QUANT --> GEMLITE_PACK
    QUANT --> PYTORCH_PACK
    GEMLITE_PACK --> CLEANUP
    PYTORCH_PACK --> CLEANUP
    CLEANUP --> OPTIMIZED
    OPTIMIZED --> DELETED
```

**Sources:** [hqq/utils/vllm.py:780-789](), [hqq/utils/vllm.py:533-545]()

---

## Skip Modules Configuration

Certain modules should typically remain unquantized for optimal quality:

| Module Type | Reason to Skip | Example |
|-------------|----------------|---------|
| `lm_head` | Output projection, quality-sensitive | Language model head |
| `visual` | Vision encoder layers | Multi-modal models |
| `vision` | Vision processing | Multi-modal models |
| `embed_tokens` | Embedding layers | Input embeddings |

The skip check uses component matching:

```python
def is_layer_skipped(self, prefix: str) -> bool:
    components = prefix.split(".")
    return self.skip_modules is not None and any(
        module_name in components for module_name in self.skip_modules
    )
```

**Sources:** [hqq/utils/vllm.py:626-633](), [hqq/utils/vllm.py:233-240]()

---

## Advanced: Custom Backend Integration

For specialized deployment scenarios, you can override the quantization method:

```python
from hqq.utils.vllm import patch_vllm_quant_method

# Create custom config
custom_config = MyCustomQuantConfig(...)

# Override quantization method
patch_vllm_quant_method("hqq", custom_config)

# Load model
llm = LLM(model=model_id, quantization="hqq")
```

**Sources:** [hqq/utils/vllm.py:811-823]()

---

## Model-Specific Patches

### Mixtral MoE Support

For Mixtral and other MoE models, a specialized patch ensures proper expert quantization:

```python
from hqq.utils.vllm import patch_mixtral

# Apply Mixtral-specific patches
patch_mixtral()

# Then load model normally
llm = LLM(model="mistralai/Mixtral-8x7B-Instruct-v0.1")
```

The patch replaces the MLP implementation with `MixtralMLPRowParallel` that properly handles row-parallel linear layers with quantization.

**Sources:** [hqq/utils/vllm.py:875-918]()

---

## Summary

vLLM deployment with HQQ provides two main paths:

1. **On-the-fly quantization**: Use `set_vllm_onthefly_hqq_quant()` before creating the LLM instance for automatic quantization during model loading
2. **Pre-quantized models**: Load models with `quantization="hqq_gemlite"` or other backend identifiers

Key classes for understanding the implementation:
- `HQQOnTheFlyConfig` [hqq/utils/vllm.py:579-642]()
- `HQQOnTheFlyMethod` [hqq/utils/vllm.py:645-801]()
- `HQQGemLiteVLLMLinear` [hqq/utils/vllm.py:508-558]()
- `HQQPytorchVLLMLinear` [hqq/utils/vllm.py:416-465]()

The integration supports multiple quantization modes (static, dynamic, fp8, mxfp8) and backends (GemLite, PyTorch, Marlin) for flexible deployment scenarios.

---

# Page: Fine-Tuning with LoRA Example

# Fine-Tuning with LoRA Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/peft.py](hqq/core/peft.py)

</details>



## Purpose and Scope

This page provides a complete end-to-end example of fine-tuning a quantized HQQ model using LoRA (Low-Rank Adaptation) adapters. It demonstrates the practical workflow from loading a quantized model through training and inference with LoRA weights.

For detailed documentation on the LoRA integration mechanics and `HQQLinearLoRA` class, see [LoRA Integration](#7.1). For information on general training workflows and merge operations, see [Training Workflows](#7.2). For basic model quantization, see [Quantizing Models](#5.1).

---

## Overview

The HQQ library supports parameter-efficient fine-tuning of quantized models by wrapping `HQQLinear` layers with `HQQLinearLoRA` modules. This approach keeps the base quantized weights frozen and adds trainable low-rank matrices (lora_A and lora_B), reducing trainable parameters to 0.1-1% of the full model while maintaining training quality.

**Sources:** [Readme.md:221-259](), [hqq/core/peft.py:32-225]()

---

## Complete Fine-Tuning Workflow

The following diagram shows the complete workflow from loading a model to saving trained LoRA weights:

```mermaid
flowchart TB
    subgraph "Step 1: Model Preparation"
        LOAD["Load Model<br/>AutoModelForCausalLM"]
        QUANTIZE["Quantize Model<br/>AutoHQQHFModel.quantize_model"]
    end
    
    subgraph "Step 2: LoRA Configuration"
        LORA_CFG["Define LoRA Config<br/>• r: rank (8-64)<br/>• lora_alpha: 16-32<br/>• dropout: 0.0-0.1<br/>• train_dtype: float32/bfloat16"]
        
        LAYER_CFG["Per-Layer Config<br/>{'self_attn.q_proj': base_lora_params,<br/>'mlp.gate_proj': None, ...}"]
    end
    
    subgraph "Step 3: Add LoRA Adapters"
        ADD_LORA["PeftUtils.add_lora(model, lora_params)<br/>Wraps HQQLinear → HQQLinearLoRA"]
        
        FREEZE["Freeze Base Weights<br/>Only LoRA params trainable"]
    end
    
    subgraph "Step 4: Training Setup"
        BACKEND["Optional: Set Backend<br/>HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)"]
        
        TRAIN["Training Loop<br/>Standard PyTorch/HF Trainer<br/>Gradients only for lora_A, lora_B"]
    end
    
    subgraph "Step 5: Post-Training"
        EVAL["Switch to Eval Mode<br/>model.eval()"]
        
        CAST["Cast LoRA Weights<br/>PeftUtils.cast_lora_weights(model, compute_dtype)"]
    end
    
    subgraph "Step 6: Persistence"
        SAVE["Save LoRA Weights<br/>PeftUtils.save_lora_weights(model, filename)"]
        
        LOAD_LATER["Load LoRA Later<br/>PeftUtils.load_lora_weights(model, filename)"]
    end
    
    LOAD --> QUANTIZE
    QUANTIZE --> LORA_CFG
    LORA_CFG --> LAYER_CFG
    LAYER_CFG --> ADD_LORA
    ADD_LORA --> FREEZE
    FREEZE --> BACKEND
    BACKEND --> TRAIN
    TRAIN --> EVAL
    EVAL --> CAST
    CAST --> SAVE
    SAVE --> LOAD_LATER
```

**Sources:** [Readme.md:221-259](), [hqq/core/peft.py:414-554]()

---

## Step-by-Step Implementation

### Step 1: Load and Quantize the Model

First, load a pre-trained model and quantize it. You can either load a pre-quantized model or quantize on-the-fly:

```python
# Option A: Quantize from full precision
from transformers import AutoModelForCausalLM
from hqq.models.hf.base import AutoHQQHFModel
from hqq.core.quantize import BaseQuantizeConfig

model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16)
quant_config = BaseQuantizeConfig(nbits=4, group_size=64)
AutoHQQHFModel.quantize_model(model, quant_config=quant_config, device='cuda')

# Option B: Load pre-quantized model
model = AutoHQQHFModel.from_quantized(save_dir)
```

**Code References:**
- Model loading: [Readme.md:104-112]()
- Quantization API: [Readme.md:108-111]()

**Sources:** [Readme.md:102-125]()

---

### Step 2: Configure LoRA Parameters

Define the LoRA configuration with appropriate hyperparameters. The configuration can be global or per-layer:

```python
from hqq.core.peft import PeftUtils

# Base LoRA parameters
base_lora_params = {
    'lora_type': 'default',        # LoRA type (see lora_type options below)
    'r': 32,                        # LoRA rank
    'lora_alpha': 64,               # Scaling factor (typically 2*r)
    'dropout': 0.05,                # Dropout probability
    'train_dtype': torch.float32    # Training dtype (float32/bfloat16)
}

# Per-layer configuration - attention vs MLP layers
lora_params = {
    'self_attn.q_proj': base_lora_params,
    'self_attn.k_proj': base_lora_params,
    'self_attn.v_proj': base_lora_params,
    'self_attn.o_proj': base_lora_params,
    'mlp.gate_proj': None,          # None = skip LoRA for this layer
    'mlp.up_proj': None,
    'mlp.down_proj': None
}
```

**Configuration Parameters:**

| Parameter | Type | Description | Typical Values |
|-----------|------|-------------|----------------|
| `lora_type` | str | LoRA variant to use | `"default"`, `"lora_with_fakequant"`, `"grouped_proj"` |
| `r` | int | LoRA rank (dimensionality) | 8, 16, 32, 64 |
| `lora_alpha` | int | Scaling factor (alpha/r applied to output) | 16, 32, 64 (often 2*r) |
| `dropout` | float | Dropout probability | 0.0, 0.05, 0.1 |
| `train_dtype` | torch.dtype | Data type for LoRA weights during training | `torch.float32`, `torch.bfloat16` |
| `train_bias` | bool | Whether to train bias separately | `False`, `True` |

**Code References:**
- Configuration structure: [Readme.md:228-235]()
- `HQQLinearLoRA.__init__`: [hqq/core/peft.py:33-128]()

**Sources:** [Readme.md:228-235](), [hqq/core/peft.py:32-128]()

---

### Step 3: Add LoRA Adapters

Use `PeftUtils.add_lora` to wrap `HQQLinear` layers with `HQQLinearLoRA`:

```python
# Add LoRA adapters to the model
PeftUtils.add_lora(model, lora_params)

# Optional: Set inference backend
from hqq.core.quantize import HQQLinear, HQQBackend
HQQLinear.set_backend(HQQBackend.PYTORCH_COMPILE)
```

This operation:
1. Freezes all base model parameters ([hqq/core/peft.py:437-438]())
2. Patches linear layers by calling `patch_linearlayers` ([hqq/core/peft.py:441-443]())
3. Wraps matched layers with `HQQLinearLoRA` ([hqq/core/peft.py:384-393]())
4. Assigns names to all modules ([hqq/core/peft.py:446]())
5. Stores the config in `model.peft_config` ([hqq/core/peft.py:449]())

**Sources:** [Readme.md:239-242](), [hqq/core/peft.py:428-449]()

---

### HQQLinearLoRA Architecture

The following diagram shows how `HQQLinearLoRA` wraps the base `HQQLinear` layer:

```mermaid
graph TB
    subgraph "HQQLinearLoRA Module"
        INPUT["Input Tensor x"]
        
        subgraph "Base Layer (Frozen)"
            BASE["HQQLinear.forward(x)<br/>Dequantize + matmul<br/>W_q → W_dequant"]
        end
        
        subgraph "LoRA Path (Trainable)"
            DROPOUT["Dropout<br/>p=dropout"]
            LORA_A["lora_A matmul<br/>[in_features × r]"]
            LORA_B["lora_B matmul<br/>[r × out_features]"]
            SCALE["Scale by<br/>lora_alpha / r"]
        end
        
        COMBINE["Add Outputs<br/>base + lora_delta"]
        BIAS["Optional: Add Bias"]
        OUTPUT["Output Tensor"]
    end
    
    INPUT --> BASE
    INPUT --> DROPOUT
    DROPOUT --> LORA_A
    LORA_A --> LORA_B
    LORA_B --> SCALE
    
    BASE --> COMBINE
    SCALE --> COMBINE
    COMBINE --> BIAS
    BIAS --> OUTPUT
```

**Code References:**
- Forward pass implementation: [hqq/core/peft.py:150-165]()
- LoRA computation: [hqq/core/peft.py:141-148]()

**Sources:** [hqq/core/peft.py:32-165]()

---

### Step 4: Training

Train the model using standard PyTorch or HuggingFace Trainer. Only LoRA parameters receive gradients:

```python
# Training loop (conceptual - use actual training framework)
model.train()

for batch in dataloader:
    # Forward pass - base weights frozen, only LoRA params updated
    outputs = model(**batch)
    loss = outputs.loss
    
    # Backward pass - gradients only for lora_A, lora_B, optional bias
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
```

**Key Points:**
- Base `HQQLinear` weights remain frozen ([hqq/core/peft.py:154]())
- Only `lora_A`, `lora_B`, and optional `bias` parameters are trainable
- Forward pass combines frozen base output with LoRA delta ([hqq/core/peft.py:150-165]())
- Memory footprint is minimal: only ~0.1-1% of full model parameters

**Complete Example Reference:** [Readme.md:257]() mentions `examples/hqq_plus.py` for a full training example.

**Sources:** [Readme.md:244-249](), [hqq/core/peft.py:150-165]()

---

### Step 5: Post-Training Optimization

After training, cast LoRA weights to the model's compute dtype for faster inference:

```python
# Switch to evaluation mode
model.eval()

# Cast LoRA weights to compute_dtype (e.g., float16/bfloat16)
PeftUtils.cast_lora_weights(model, dtype=compute_dtype)
```

The `cast_lora_weights` method:
- Casts `lora_A.data` and `lora_B.data` to the specified dtype ([hqq/core/peft.py:193-194]())
- Casts bias if present ([hqq/core/peft.py:195-196]())
- Casts scaling factor if it's a Parameter or Tensor ([hqq/core/peft.py:197-200]())

**Sources:** [Readme.md:247-248](), [hqq/core/peft.py:464-481](), [hqq/core/peft.py:192-201]()

---

### Step 6: Save LoRA Weights

Save only the LoRA weights (small file size, typically 10-100MB):

```python
# Save LoRA weights
PeftUtils.save_lora_weights(model, 'lora_weights.pt')
```

The saved file contains:
- `peft_config`: Original LoRA configuration ([hqq/core/peft.py:513]())
- `parameters`: Dictionary mapping layer names to LoRA state dicts ([hqq/core/peft.py:513]())

Each layer's state dict includes ([hqq/core/peft.py:203-209]()):
- `lora_A`: Low-rank matrix A
- `lora_B`: Low-rank matrix B  
- `scaling`: Scaling factor (alpha/r)
- `bias`: Optional bias parameters

**Sources:** [Readme.md:250-251](), [hqq/core/peft.py:484-515](), [hqq/core/peft.py:203-209]()

---

### Step 7: Load LoRA Weights

Load saved LoRA weights into a quantized model:

```python
# Load base quantized model
model = AutoHQQHFModel.from_quantized(save_dir)

# Load LoRA weights - automatically adds LoRA adapters if needed
PeftUtils.load_lora_weights(model, 'lora_weights.pt')
```

The loading process:
1. Loads the checkpoint containing `peft_config` and `parameters` ([hqq/core/peft.py:526]())
2. If model doesn't have LoRA adapters, automatically adds them using the saved config ([hqq/core/peft.py:532-533]())
3. Loads state dicts for each LoRA layer ([hqq/core/peft.py:544-554]())
4. Casts weights to `compute_dtype` ([hqq/core/peft.py:212-224]())

**Sources:** [Readme.md:253-254](), [hqq/core/peft.py:518-554]()

---

## LoRA Type Variants

HQQ supports three LoRA variants through the `lora_type` parameter:

### LoRA Type Mapping

```mermaid
graph LR
    subgraph "LoRA Type Selection"
        DEFAULT["lora_type: 'default'"]
        FAKEQUANT["lora_type: 'lora_with_fakequant'"]
        GROUPED["lora_type: 'grouped_proj'"]
    end
    
    subgraph "Implementation Classes"
        LORA_CLASS["HQQLinearLoRA<br/>Standard LoRA"]
        FAKE_CLASS["HQQLinearLoRAWithFakeQuant<br/>Fake quantization during training"]
        GROUP_CLASS["HQQLinearGroupedProj<br/>Grouped projection matrices"]
    end
    
    DEFAULT --> LORA_CLASS
    FAKEQUANT --> FAKE_CLASS
    GROUPED --> GROUP_CLASS
```

| LoRA Type | Class | Description | Use Case |
|-----------|-------|-------------|----------|
| `"default"` | `HQQLinearLoRA` | Standard LoRA with frozen base + trainable A/B matrices | General fine-tuning |
| `"lora_with_fakequant"` | `HQQLinearLoRAWithFakeQuant` | Merges LoRA during forward, applies fake quantization | HQQ+ training (better low-bit quality) |
| `"grouped_proj"` | `HQQLinearGroupedProj` | Grouped projection matrices instead of LoRA | Experimental alternative |

**Code References:**
- Type mapping: [hqq/core/peft.py:366-370]()
- Selection logic: [hqq/core/peft.py:384-393]()

**Sources:** [hqq/core/peft.py:32-370]()

---

## Advanced Options

### Training Bias

Enable bias training with `train_bias=True`:

```python
lora_params = {
    'r': 32,
    'lora_alpha': 64,
    'train_bias': True,  # Make bias trainable
    'train_dtype': torch.float32
}
```

When enabled:
- Existing bias is cloned and made trainable ([hqq/core/peft.py:54-63]())
- If no bias exists, creates a zero-initialized trainable bias ([hqq/core/peft.py:65-71]())
- Bias is cast to `train_dtype` ([hqq/core/peft.py:63]())

**Sources:** [hqq/core/peft.py:54-71]()

---

### Initializing LoRA with Custom Weights

Initialize LoRA matrices with custom weights instead of default initialization:

```python
lora_params = {
    'r': 32,
    'lora_alpha': 64,
    'lora_init': {
        'lora_A': custom_A_tensor,  # [in_features × r]
        'lora_B': custom_B_tensor   # [r × out_features]
    }
}
```

Default initialization (when `lora_init` not provided):
- `lora_A`: Kaiming uniform initialization ([hqq/core/peft.py:126]())
- `lora_B`: Zero initialization ([hqq/core/peft.py:127]())

**Sources:** [hqq/core/peft.py:106-128]()

---

### Merging LoRA Back to Base Model

After training, merge LoRA weights back into the quantized base model:

```python
# Merge LoRA weights and re-quantize
merge_config = BaseQuantizeConfig(nbits=4, group_size=64)
PeftUtils.merge_lora(model, merge_config)
```

The merge process ([hqq/core/peft.py:167-190]()):
1. Dequantizes base weights: `W = linear_layer.dequantize()`
2. Merges LoRA delta: `W += (lora_A @ lora_B) * scaling`
3. Re-quantizes merged weights into new `HQQLinear` layer
4. Deletes original LoRA layer to free memory

**Sources:** [hqq/core/peft.py:452-461](), [hqq/core/peft.py:167-190]()

---

## Multi-GPU Training with FSDP

For multi-GPU training, HQQ recommends using FSDP (Fully Sharded Data Parallel) with the Answer.AI FSDP QLoRA implementation:

- Repository: https://github.com/AnswerDotAI/fsdp_qlora
- Mentioned in: [Readme.md:259]()

This enables efficient distributed training of quantized models with LoRA across multiple GPUs.

**Sources:** [Readme.md:259]()

---

## Class and Module Reference

### Key Classes

```mermaid
graph TB
    subgraph "PEFT Utility Layer"
        PEFT_UTILS["PeftUtils<br/>Static methods for LoRA management"]
    end
    
    subgraph "Core LoRA Classes"
        LORA_BASE["HQQLinearLoRA<br/>Standard LoRA wrapper"]
        LORA_FAKE["HQQLinearLoRAWithFakeQuant<br/>Extends HQQLinearLoRA"]
        LORA_GROUP["HQQLinearGroupedProj<br/>Alternative to LoRA"]
    end
    
    subgraph "Base Quantized Layer"
        HQQ_LINEAR["HQQLinear<br/>Frozen quantized weights"]
    end
    
    PEFT_UTILS -->|add_lora| LORA_BASE
    PEFT_UTILS -->|merge_lora| HQQ_LINEAR
    PEFT_UTILS -->|save/load_lora_weights| LORA_BASE
    
    LORA_BASE -->|wraps| HQQ_LINEAR
    LORA_FAKE -->|extends| LORA_BASE
```

| Class | Location | Purpose |
|-------|----------|---------|
| `PeftUtils` | [hqq/core/peft.py:414-555]() | Static methods for LoRA lifecycle management |
| `HQQLinearLoRA` | [hqq/core/peft.py:32-225]() | Standard LoRA wrapper for linear layers |
| `HQQLinearLoRAWithFakeQuant` | [hqq/core/peft.py:228-268]() | LoRA with fake quantization during training |
| `HQQLinearGroupedProj` | [hqq/core/peft.py:272-363]() | Grouped projection alternative (experimental) |

**Sources:** [hqq/core/peft.py:1-555]()

---

## Common Issues and Tips

### Memory Considerations

- **Training dtype**: Use `train_dtype=torch.float32` for stability, `torch.bfloat16` for memory efficiency
- **LoRA rank**: Lower `r` values (8-16) reduce memory but may limit adaptation capacity
- **Selective LoRA**: Apply LoRA only to attention layers (set MLP layers to `None`) to reduce trainable parameters

### Performance Optimization

- **Backend selection**: Use `HQQBackend.PYTORCH_COMPILE` for faster training ([Readme.md:242]())
- **Cast after training**: Always cast LoRA weights to `compute_dtype` after training for faster inference
- **Gradient checkpointing**: Enable gradient checkpointing in your trainer for large models

### Compatibility

- **Axis parameter**: LoRA works with both `axis=0` and `axis=1` quantization
- **Bit-width**: LoRA is compatible with all bit-widths (1-8 bits)
- **Backends**: LoRA forward pass is compatible with all inference backends

**Sources:** [Readme.md:221-259](), [hqq/core/peft.py:32-555]()