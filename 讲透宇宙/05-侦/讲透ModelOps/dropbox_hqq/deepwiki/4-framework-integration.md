<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 4 Framework Integration · fetched 2026-11-28 -->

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

