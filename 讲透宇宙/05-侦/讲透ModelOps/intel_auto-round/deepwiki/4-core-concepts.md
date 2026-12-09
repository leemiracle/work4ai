<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 4 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)

</details>





This document explains the fundamental architecture and quantization mechanisms of AutoRound. It covers the core compressor abstraction, the factory pattern for model dispatch, the quantization pipeline, and the scheme system that defines quantization configurations.

For specific export format details, see [Export Formats](#9). For inference backend selection, see [Inference](#10). For command-line and API usage examples, see [Command Line Interface](#5) and [Python API Reference](#6).

---

## BaseCompressor Architecture

The `BaseOrchestrator` (aliased as `BaseCompressor`) class serves as the abstract foundation for all quantization operations in AutoRound. It defines the common interface and shared logic for quantizing different model types, including LLMs, MLLMs, and Diffusion models.

### Class Hierarchy

```mermaid
graph TB
    BC["BaseOrchestrator<br/>(auto_round/compressors/base.py)"]
    LLM["DataDrivenCompressor<br/>(auto_round/compressors/base.py)"]
    MLLM["MLLMMixin<br/>(auto_round/compressors/mllm_mixin.py)"]
    DIFF["DiffusionMixin<br/>(auto_round/compressors/diffusion_mixin.py)"]
    
    BC --> LLM
    BC --> MLLM_C["MLLMDataDrivenCompressor"]
    BC --> DIFF_C["DiffusionDataDrivenCompressor"]
    
    MLLM -.mixes into.-> MLLM_C
    DIFF -.mixes into.-> DIFF_C
    
    AR["AutoRound<br/>(auto_round/autoround.py)"]
    AR -.dispatches via _get_compressor_class.-> LLM
    AR -.dispatches via _get_compressor_class.-> MLLM_C
    AR -.dispatches via _get_compressor_class.-> DIFF_C
```

**Sources:** [auto_round/compressors/base.py:1-2218](), [auto_round/autoround.py:116-141]()

### Core Attributes and Methods

The `BaseOrchestrator` initializes with quantization configuration and provides methods for executing the quantization logic and exporting results. It manages the `CompressContext` and `ModelContext` to track state during the lifecycle.

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize compressor with scheme and hyperparameters | Parse scheme, validate configs, set device mapping [auto_round/compressors/base.py:206-250]() |
| `quantize()` | Execute quantization on the model | Wrap layers, calibrate, optimize, unwrap [auto_round/compressors/base.py:560-580]() |
| `save_quantized()` | Save quantized model to disk | Export to specified format via `ShardWriter` [auto_round/compressors/base.py:734-750]() |

The compressor stores scheme attributes directly as instance variables derived from the `QuantizationScheme` [auto_round/schemes.py:198-211](). It uses a property factory `_make_compressor_scheme_property` to sync these fields with the underlying scheme context [auto_round/compressors/base.py:157-171]().

**Sources:** [auto_round/compressors/base.py:157-171](), [auto_round/schemes.py:198-211]()

---

## AutoRound Factory Pattern

The `AutoRound` class implements a factory pattern. The `__new__` method dispatches to specific compressor implementations based on model architecture and user flags by calling `_get_compressor_class`.

### Factory Dispatch Logic

```mermaid
graph TD
    AR_NEW["AutoRound.__new__<br/>(auto_round/autoround.py)"]
    
    RESOLVE["resolve_model_type()<br/>(auto_round/utils/model.py)"]
    GET_CLASS["_get_compressor_class()<br/>(auto_round/autoround.py)"]
    
    CHECK_TYPE{"model_type?"}
    
    LLM["BaseCompressor (LLM)"]
    MLLM["MLLMMixin + BaseCompressor"]
    DIFF["DiffusionMixin + BaseCompressor"]
    
    AR_NEW --> RESOLVE
    RESOLVE --> GET_CLASS
    GET_CLASS --> CHECK_TYPE
    CHECK_TYPE -->|llm| LLM
    CHECK_TYPE -->|mllm| MLLM
    CHECK_TYPE -->|diffusion| DIFF
```

**Key Decision Points:**
- **Model Detection:** `resolve_model_type` prioritizes architecture class names (e.g., `MiMoAudioModel` mapped to `mimo_audio`) over generic model types to handle specialized multimodal logic [auto_round/utils/model.py:45-74]().
- **Special Handlers:** Certain models require `prepare_special_model_block_inputs` to handle complex inputs like shared KV states in Gemma4 or rotary embeddings in WanTransformer [auto_round/special_model_handler.py:99-137]().

**Sources:** [auto_round/autoround.py:116-141](), [auto_round/utils/model.py:45-74](), [auto_round/special_model_handler.py:99-137]()

---

## Quantization Pipeline

The quantization process follows a block-by-block workflow designed to minimize memory usage while maintaining high accuracy through iterative tuning.

### Pipeline Stage Details

1.  **Initialization:** The model is loaded and the `QuantizationScheme` is parsed from presets or user input [auto_round/schemes.py:125-141]().
2.  **Preparation:** Layer-specific configurations are resolved using `resolve_layer_config` [auto_round/compressors/base.py:39]().
3.  **Calibration:** Forward passes are performed on blocks (e.g., Transformer layers) to collect input activations using `block_forward` [auto_round/compressors/utils.py:118-181]().
4.  **Optimization:** The core **SignRound** algorithm uses sign-gradient descent to tune weight rounding. This stage optimizes the `v` parameter in `WrapperLinear` layers [auto_round/wrapper.py:104-119]().
5.  **Finalization:** Layers are unwrapped, weights are quantized, and the model is exported to formats like GGUF, GPTQ, or AutoRound [auto_round/formats.py:54-70]().

For details, see [Quantization Pipeline](#4.4).

**Sources:** [auto_round/compressors/utils.py:118-181](), [auto_round/wrapper.py:104-119](), [auto_round/schemes.py:125-141](), [auto_round/compressors/base.py:39](), [auto_round/formats.py:54-70]()

---

## QuantizationScheme System

The `QuantizationScheme` dataclass defines the configuration for both weights and activations.

### Scheme Structure

```mermaid
graph TB
    subgraph "QuantizationScheme Dataclass"
        SCHEME["QuantizationScheme<br/>(auto_round/schemes.py)"]
        
        WEIGHT["Weight Parameters"]
        W_BITS["bits: int = 4"]
        W_GROUP["group_size: int = 128"]
        W_SYM["sym: bool = True"]
        W_DTYPE["data_type: str = 'int'"]
        
        ACT["Activation Parameters"]
        A_BITS["act_bits: Optional[int]"]
        A_GROUP["act_group_size: Optional[int]"]
        A_SYM["act_sym: Optional[bool]"]
        A_DTYPE["act_data_type: Optional[str]"]
        A_DYN["act_dynamic: Optional[bool]"]
    end
    
    SCHEME --> WEIGHT
    SCHEME --> ACT
```

### Supported Data Types
AutoRound supports a wide variety of data types beyond standard integers:
- **Integer:** Standard `int` quantization with symmetric/asymmetric support [auto_round/data_type/int.py:125-163]().
- **Microscaling (MX):** Support for `mx_fp4`, `mx_fp8`, and `mx_int` formats using shared exponents [auto_round/schemes.py:180-181](). These are implemented in `MXFP4QuantLinear`, `MXFP8QuantLinear`, and `MXINT4QuantLinear` [auto_round/experimental/qmodules/mx.py:25]().
- **NVIDIA FP4:** Optimized `nv_fp4` implementations [auto_round/schemes.py:184-185](). These are implemented in `NVFP4QuantLinear` and `CuteNVFP4E5M3QuantLinear` [auto_round/experimental/qmodules/nvfp4.py](), [auto_round/experimental/qmodules/nvfp4_e5m3.py]().
- **Floating Point:** Standard `fp8` (E4M3/E5M2) and block-wise FP8 [auto_round/schemes.py:168-169](). `WeightFP8ActFP8StaticQuantLinear` handles static FP8 quantization [auto_round/experimental/qmodules/fp8_static.py]().

For details, see [Quantization Schemes](#4.1).

**Sources:** [auto_round/schemes.py:198-211](), [auto_round/data_type/int.py:125-163](), [auto_round/schemes.py:180-181](), [auto_round/experimental/qmodules/mx.py:25](), [auto_round/schemes.py:184-185](), [auto_round/experimental/qmodules/nvfp4.py](), [auto_round/experimental/qmodules/nvfp4_e5m3.py](), [auto_round/schemes.py:168-169](), [auto_round/experimental/qmodules/fp8_static.py]()

---

## AutoScheme: Automatic Mixed-Precision

The `AutoScheme` system automatically generates mixed-precision quantization configurations to achieve a target average bit width while minimizing accuracy loss.

### Sensitivity-Based Allocation
AutoScheme performs sensitivity analysis on model layers to determine which components are most sensitive to quantization. It uses `delta-loss` scoring to allocate bits across layers.

**Key Features:**
- **Shared Constraints:** Ensures that shared layers (like tied word embeddings) use compatible schemes to prevent memory reallocation issues [auto_round/utils/model.py:82-107]().
- **Adaptive Allocation:** Automatically balances bits across layers based on the `avg_bits` target [auto_round/compressors/base.py:28]().

For details, see [AutoScheme System](#4.3).

**Sources:** [auto_round/utils/model.py:82-107](), [auto_round/compressors/base.py:28]()

---

## Layer Configuration System

AutoRound allows for granular control over quantization settings through the `layer_config` system. Users can specify settings for specific layers or groups of layers using names or regex patterns.

### Configuration Hierarchy
1.  **Global Scheme:** The default `scheme` applied to the entire model [auto_round/compressors/base.py:157-171]().
2.  **Layer Config:** Overrides specific layers (e.g., `lm_head`) or matches layers via regex [auto_round/compressors/base.py:115-116]().
3.  **Automatic Skipping:** Layers like `lm_head` or tied parameters are often kept in full precision for stability [test/unit/common/utils/test_shard_writer.py:103-119]().

For details, see [Layer Configuration](#4.2).

**Sources:** [auto_round/compressors/base.py:157-171](), [auto_round/compressors/base.py:115-116](), [test/unit/common/utils/test_shard_writer.py:103-119]()

---

