<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 10 Inference · fetched 2026-11-28 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)

</details>



## Purpose and Scope

This document provides a high-level overview of how quantized models produced by AutoRound are loaded and used for inference across multiple hardware backends and integration frameworks. It introduces the backend selection mechanism, the model loading and conversion workflow, cross-device compatibility, and inference framework integration.

Detailed technical explanations and backend-specific implementations are covered in dedicated child pages:

- Backend Selection [Backend Selection](#10.1)
- Model Loading and Conversion [Model Loading and Conversion](#10.2)
- Hardware Compatibility [Hardware Compatibility](#10.3)
- Inference Integration [Inference Integration](#10.4)

## Overview

AutoRound's inference system automates the selection and preparation of the best available backend for quantized model loading, ensuring optimal hardware utilization without manual backend management. The core concepts include:

1. **Quantization Configuration Loading**: Reading the `quantization_config` from model metadata to understand layer quantization parameters.
2. **Backend Compatibility Checks**: Evaluating hardware device support, quantization scheme compatibility, and layer dimensional constraints against registered backends.
3. **Backend Selection**: Picking the backend with the highest priority that meets all the requirements.
4. **Model Conversion**: Replacing standard PyTorch linear layers with custom quantized linear implementations (`QuantLinear`) dynamically imported based on backend.
5. **Post Initialization**: Running backend-specific setup routines such as weight repacking and kernel initialization.

This system supports multiple backends spanning CPU (Intel/AMD), CUDA GPUs, Intel GPUs (XPU), and Habana Gaudi HPU accelerators. When the highest-performance backend is unavailable, fallback backends ensure inference remains functional.

Sources: [auto_round/inference/backend.py:1-139](), [auto_round/inference/convert_model.py:565-636]()

---

## Loading Quantized Models

### Basic Model Loading

Quantized models can be loaded seamlessly using the standard Transformers API. AutoRound automatically detects quantization metadata and triggers the backend selection and layer conversion process.

Example usage:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Intel/DeepSeek-R1-Distill-Qwen-7B-int4-auto_round"
model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    device_map="auto", 
    torch_dtype="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

> **Important:** Do not manually move quantized models across devices after loading (e.g., avoid `model.to('cpu')`) because some backends perform device-specific packing which can cause errors.

Sources: [auto_round/inference/convert_model.py:565-636]()

### Model Conversion Workflow

The internal workflow that occurs during quantized model loading can be summarized as follows:

```mermaid
graph TB
    subgraph "Natural Language Space"
        LoadRequest["Request to Load Quantized Model"]
        HardwareTarget["Target Hardware Device"]
    end

    subgraph "Code Entity Space: Config and Selection"
        QuantConfig["Load quantization_config (convert_model.py:get_layer_config)"]
        QuantScheme["QuantizationScheme (schemes.py)"]
        DeviceInfer["infer_target_device() (convert_model.py)"]
        BackendLookup["get_layer_backend(), check_compatible() (backend.py)"]
        BackendRegistry["BackendInfos (backend.py)"]
        BackendSelect["get_highest_priority_backend() (backend.py)"]
    end

    subgraph "Code Entity Space: Model Transformation"
        LayerReplacement["_replace_by_quant_layers() (convert_model.py)"]
        DynamicImport["dynamic_import_inference_linear() (backend.py)"]
        CreateQuantLayer["_create_quant_layer() (convert_model.py)"]
        PostInit["post_init() (convert_model.py)"]
    end

    LoadRequest --> QuantConfig
    HardwareTarget --> DeviceInfer
    QuantConfig --> QuantScheme
    QuantScheme --> BackendLookup
    DeviceInfer --> BackendLookup
    BackendLookup --> BackendRegistry
    BackendLookup --> BackendSelect
    BackendSelect --> LayerReplacement
    LayerReplacement --> DynamicImport
    DynamicImport --> CreateQuantLayer
    CreateQuantLayer --> PostInit
    PostInit --> Ready["Quantized Model Ready for Inference"]
```

This pipeline bridges the user’s intent ("load model for CPU or GPU") to concrete PyTorch modules that implement quantized computations.

Sources: [auto_round/inference/convert_model.py:565-636](), [auto_round/inference/convert_model.py:178-297](), [auto_round/inference/backend.py:959-1028]()

---

## Backend Selection System

### Backend Registry and Compatibility Checking

Backend selection in AutoRound revolves around a structured registry `BackendInfos` containing `BackendInfo` dataclasses that detail capabilities such as supported bit widths, devices, quantization symmetries, and OS constraints. Each backend is assigned a priority score for automatic selection.

The compatibility for each model layer against a backend is validated by `check_compatible()` using feature dimension checks (e.g., input/output features must be multiples of certain values). Example feature checkers include `feature_multiply_checker_32` for 32-aligned features.

This backend registry and checking system ensures selected backends are both functionally suitable and optimized for the given quantized model and hardware.

For comprehensive detail, see the dedicated Backend Selection page [Backend Selection](#10.1).

Sources: [auto_round/inference/backend.py:45-105](), [auto_round/inference/backend.py:617-687]()

### Dynamic Import and Layer Replacement

AutoRound defers importing backend-specific modules until required, using `dynamic_import_inference_linear()` to load the correct `QuantLinear` class for the selected backend. This keeps dependencies minimal and reduces overhead.

During model conversion (`_replace_by_quant_layers()`), standard linear modules (`nn.Linear`) are replaced per-layer with the backend's quantized implementation. This replacement is sensitive to layer-specific configs, backend compatibility, and adjusts behavior as needed (e.g., skipping untouched layers).

See [Model Loading and Conversion](#10.2) for detailed conversion implementation.

Sources: [auto_round/inference/backend.py:690-795](), [auto_round/inference/convert_model.py:306-369]()

---

## Hardware Compatibility

AutoRound supports multiple hardware platforms with backend implementations fine-tuned for each:

| Hardware        | Backends and Description                               |
|-----------------|--------------------------------------------------------|
| **CPU**         | ARK backend provides optimized INT2/4/8 kernels for Intel/AMD CPUs using auto_round_kernel extension. |
| **Intel GPU (XPU)** | IPEX kernels with ARK extensions for Intel discrete GPUs. |
| **CUDA GPUs**   | Multiple CUDA backends including Marlin GPTQ kernels (priority 6), ExLlamaV2, and AWQ GEMM kernels. |
| **Habana HPU**  | Specialized Habana Gaudi support through `hpu` backend with zero-point optimizations. |

Diagram mapping backend code to hardware targets:

```mermaid
graph LR
    subgraph "Hardware Targets"
        CPU["CPU (Intel/AMD)"]
        CUDA["NVIDIA GPU (CUDA)"]
        XPU["Intel GPU (XPU)"]
        HPU["Habana HPU"]
    end

    subgraph "Backend Modules"
        ARK["auto_round_kernel (ARK)"]
        MARLIN["gptqmodel_marlin (auto_round_extension.cuda)"]
        EXLLAMA2["auto_gptq exllamav2"]
        IPEX["ipex_gptq, ipex_awq"]
        HPU_BACKEND["hpu backend"]
    end

    ARK --> CPU
    ARK --> XPU
    MARLIN --> CUDA
    EXLLAMA2 --> CUDA
    IPEX --> XPU
    IPEX --> CPU
    HPU_BACKEND --> HPU
```

Detailed hardware-specific configurations, multi-GPU setups, and kernel-level optimizations are documented in the Hardware Compatibility page [Hardware Compatibility](#10.3).

Sources: [auto_round/inference/backend.py:201-615]()

---

## Inference Integration

AutoRound quantized models are compatible with a variety of inference frameworks and formats:

- **vLLM**: Supports AutoRound native formats, GPTQ, AWQ, and includes MXFP4 MoE layers optimized for quantized inference.
- **Experimental QModules**: Provided within the AutoRound repo are cutting-edge quantized linear implementations like `MXFP4QuantLinear`, `NVFP4QuantLinear`, and `WeightFP8ActFP8StaticQuantLinear`. These can be used for custom local inference experiments.
- **GGUF Format**: Models exported in GGUF format integrate with llama.cpp and similar engines, utilizing the `GGUFDTypeSelector` to map internal quantized tensors correctly.

For framework-specific integration usage, examples, and adapter code, see the Inference Integration page [Inference Integration](#10.4).

Sources: [auto_round/inference/backend.py:24-27](), [auto_round/experimental/qmodules/__init__.py:16-25](), [auto_round/export/export_to_gguf/gguf_dtype.py:171-191]()

---

# References and Next Steps

For detailed implementation and development information, please consult the child pages covering:

- [Backend Selection](#10.1)
- [Model Loading and Conversion](#10.2)
- [Hardware Compatibility](#10.3)
- [Inference Integration](#10.4)

These pages dive deeper into the backend APIs, model conversion internals, device-specific tuning, and integration samples.

---
Sources:  
- auto_round/inference/backend.py:1-139, 201-615, 617-687, 690-795, 959-1028  
- auto_round/inference/convert_model.py:178-297, 306-369, 565-636  
- auto_round/experimental/qmodules/__init__.py:16-25  
- auto_round/export/export_to_gguf/gguf_dtype.py:171-191

---

