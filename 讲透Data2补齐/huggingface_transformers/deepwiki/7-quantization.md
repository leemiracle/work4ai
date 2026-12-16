<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 7 Quantization · fetched 2026-11-22 -->

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and scope

The quantization framework provides a shared interface for configuring quantization and integrating quantizers with model loading. The central abstraction, `HfQuantizer`, is designed for use in the `PreTrainedModel.from_pretrained` loading flow. This parent page outlines the framework and its backend families; detailed method coverage belongs in the child pages. [src/transformers/quantizers/base.py:74-84]()

Sources: [src/transformers/quantizers/base.py:74-84]()

## Core infrastructure

### The `HfQuantizer` base class

`HfQuantizer` holds a `QuantizationConfigMixin` configuration and defines shared hooks for environment validation, parameter selection, device-map and memory adjustments, and quantization lifecycle behavior. Backend-specific subclasses implement these hooks to adapt loading to their libraries, hardware requirements, and checkpoint formats. [src/transformers/quantizers/base.py:74-90](), [src/transformers/quantizers/base.py:112-162]()

The base class also provides helpers such as `get_keys_to_not_convert`, which identifies tied weights, the last parameter, and output embeddings as candidates to leave unconverted. Backend implementations can use this when deciding which modules to quantize. [src/transformers/quantizers/base.py:39-63]()

Sources: [src/transformers/quantizers/base.py:39-90](), [src/transformers/quantizers/base.py:112-162]()

### Quantization lifecycle overview

A backend-specific quantizer can validate its runtime environment, prepare the model before loading weights, identify parameters that need quantization, and finalize backend-specific state after loading. For example, the bitsandbytes 4-bit quantizer validates dependencies and backend availability, replaces eligible linear layers before loading, and sets a loaded-in-4-bit flag afterward. [src/transformers/quantizers/quantizer_bnb_4bit.py:44-68](), [src/transformers/quantizers/quantizer_bnb_4bit.py:113-140]()

This lifecycle is shared at the interface level, while module replacement, checkpoint conversion, supported devices, and serialization details vary by backend. [src/transformers/quantizers/base.py:74-84](), [src/transformers/quantizers/quantizer_bnb_4bit.py:113-157]()

Sources: [src/transformers/quantizers/base.py:74-84](), [src/transformers/quantizers/quantizer_bnb_4bit.py:44-68](), [src/transformers/quantizers/quantizer_bnb_4bit.py:113-157]()

### Quantization dispatch flow

The diagram connects configuration and loading concepts to the corresponding quantizer classes. `HfQuantizer` is the shared base; the shown backend subclasses provide examples of implementations. [src/transformers/quantizers/base.py:74-90](), [src/transformers/quantizers/quantizer_bnb_4bit.py:44-50](), [src/transformers/quantizers/quantizer_bnb_8bit.py:44-50](), [src/transformers/quantizers/quantizer_torchao.py:55-61](), [src/transformers/quantizers/quantizer_finegrained_fp8.py:18-25]()

**Diagram: Quantization configuration and backend entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        QuantConfig["Quantization configuration"]
        ModelLoad["Model loading with from_pretrained"]
        Backend["Backend-specific quantization"]
    end

    subgraph "Code Entity Space"
        ConfigMixin["QuantizationConfigMixin"]
        Base["HfQuantizer"]
        Bnb4["Bnb4BitHfQuantizer"]
        Bnb8["Bnb8BitHfQuantizer"]
        TorchAo["TorchAoHfQuantizer"]
        Fp8["FineGrainedFP8HfQuantizer"]
    end

    QuantConfig -->|"represented by"| ConfigMixin
    ConfigMixin -->|"held by"| Base
    ModelLoad -->|"quantizer loading scope"| Base
    Bnb4 -->|"inherits"| Base
    Bnb8 -->|"inherits"| Base
    TorchAo -->|"inherits"| Base
    Fp8 -->|"inherits"| Base
    Base -->|"backend-specific implementation"| Backend
```

Sources: [src/transformers/quantizers/base.py:19-20](), [src/transformers/quantizers/base.py:74-90](), [src/transformers/quantizers/quantizer_bnb_4bit.py:44-50](), [src/transformers/quantizers/quantizer_bnb_8bit.py:44-50](), [src/transformers/quantizers/quantizer_torchao.py:55-61](), [src/transformers/quantizers/quantizer_finegrained_fp8.py:18-25]()

### Loading and backend hooks

Backend hooks connect the shared quantizer interface to model preparation and weight loading. In the bitsandbytes implementation, `_process_model_before_weight_loading` calls `replace_with_bnb_linear`; its loading operations also expose backend-specific deserialization. [src/transformers/quantizers/quantizer_bnb_4bit.py:113-135](), [src/transformers/quantizers/quantizer_bnb_4bit.py:171-174]()

Other backends may use different preparation or conversion paths. For instance, the fine-grained FP8 quantizer replaces linear layers before loading and applies a post-loading adjustment. [src/transformers/quantizers/quantizer_finegrained_fp8.py:112-141]()

**Diagram: Quantizer hooks and loading entities**

```mermaid
sequenceDiagram
    participant Load as "PreTrainedModel.from_pretrained"
    participant Quantizer as "HfQuantizer"
    participant Bnb as "Bnb4BitHfQuantizer"
    participant Replace as "replace_with_bnb_linear"
    participant Weights as "Checkpoint weights"

    Load->>Quantizer: "quantizer lifecycle"
    Quantizer->>Bnb: "backend implementation"
    Bnb->>Replace: "_process_model_before_weight_loading"
    Replace->>Weights: "prepare model structure for loading"
    Weights->>Bnb: "backend-specific loading operations"
```

Sources: [src/transformers/quantizers/base.py:74-84](), [src/transformers/quantizers/quantizer_bnb_4bit.py:113-135](), [src/transformers/quantizers/quantizer_bnb_4bit.py:171-174]()

## Supported backends

### BitsAndBytes, GPTQ & AWQ

Bitsandbytes has dedicated 4-bit and 8-bit quantizers, `Bnb4BitHfQuantizer` and `Bnb8BitHfQuantizer`. Both extend `HfQuantizer`, validate required dependencies and backend availability, and provide backend-specific handling for model loading. [src/transformers/quantizers/quantizer_bnb_4bit.py:44-68](), [src/transformers/quantizers/quantizer_bnb_8bit.py:44-68]()

GPTQ and AWQ are covered with this backend family in the child page. For details, see [BitsAndBytes, GPTQ & AWQ](#7.1).

Sources: [src/transformers/quantizers/quantizer_bnb_4bit.py:44-68](), [src/transformers/quantizers/quantizer_bnb_8bit.py:44-68]()

### FP8, GGUF/GGML & Other Quantization Backends

The broader backend family includes `TorchAoHfQuantizer`, `FineGrainedFP8HfQuantizer`, and `Mxfp4HfQuantizer`. Their implementations illustrate the framework’s range: TorchAO checks its dependency and selects parameters for quantization; fine-grained FP8 validates device requirements and prepares FP8 layers; MXFP4 validates runtime support for its format. [src/transformers/quantizers/quantizer_torchao.py:55-70](), [src/transformers/quantizers/quantizer_finegrained_fp8.py:18-46](), [src/transformers/quantizers/quantizer_mxfp4.py:42-75]()

The child page covers these and other backends, including GGUF/GGML loading, in more detail. For details, see [FP8, GGUF/GGML & Other Quantization Backends](#7.2).

Sources: [src/transformers/quantizers/quantizer_torchao.py:55-70](), [src/transformers/quantizers/quantizer_finegrained_fp8.py:18-46](), [src/transformers/quantizers/quantizer_mxfp4.py:42-75]()

## Child pages for details

- **[BitsAndBytes, GPTQ & AWQ](#7.1)** — 4-bit and 8-bit bitsandbytes, GPTQ and AWQ quantizers and configs, and linear-layer replacement during loading.
- **[FP8, GGUF/GGML & Other Quantization Backends](#7.2)** — Fine-grained FP8, MXFP4, FBGEMM-FP8, TorchAO, HQQ, Quanto, EETQ, AQLM, CompressedTensors, VPTQ, SpQR, and GGUF/GGML loading.

Sources: [src/transformers/quantizers/base.py:74-84](), [src/transformers/quantizers/quantizer_bnb_4bit.py:44-50](), [src/transformers/quantizers/quantizer_torchao.py:55-61](), [src/transformers/quantizers/quantizer_finegrained_fp8.py:18-25](), [src/transformers/quantizers/quantizer_mxfp4.py:42-48]()

---

