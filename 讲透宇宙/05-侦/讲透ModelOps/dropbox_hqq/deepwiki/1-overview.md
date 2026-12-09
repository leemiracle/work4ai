<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 1 Overview · fetched 2026-11-28 -->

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

