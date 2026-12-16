<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 3 Model Management · fetched 2026-11-19 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [ggml/include/gguf.h](ggml/include/gguf.h)
- [ggml/src/gguf.cpp](ggml/src/gguf.cpp)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-impl.cpp](src/llama-impl.cpp)
- [src/llama-mmap.cpp](src/llama-mmap.cpp)
- [src/llama-mmap.h](src/llama-mmap.h)
- [src/llama-model-loader.cpp](src/llama-model-loader.cpp)
- [src/llama-model-loader.h](src/llama-model-loader.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-quant.cpp](src/llama-quant.cpp)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tools/quantize/quantize.cpp](tools/quantize/quantize.cpp)

</details>



Model Management in KoboldCpp encompasses the complete lifecycle of AI models—from their original source formats through conversion, persistent storage, and runtime loading. This includes support for multiple model formats, the GGUF binary format specification, conversion pipelines, quantization methods, and runtime model loading infrastructure.

For details on model inference after loading, please refer to [Text Generation Pipeline](#6). For hardware-specific acceleration and optimization, see [Hardware Acceleration](#5).

## Overview

KoboldCpp’s model management system operates across three major stages: source format ingestion and conversion, storage in the GGUF format, and runtime loading with allocation optimized for diverse hardware backends. This system supports an extensive range of LLM architectures, rich metadata, sophisticated tensor naming mappings, and various quantization schemes for memory and performance efficiency.

### Model Management Workflow

```mermaid
graph LR
    subgraph "Source Formats"
        HF["HuggingFace<br/>config.json<br/>model.safetensors"]
        ST["SafeTensors<br/>.safetensors files"]
        PT["PyTorch<br/>.bin files"]
    end
    
    subgraph "Conversion Layer"
        CONV["convert_hf_to_gguf.py<br/>ModelBase classes"]
        TMAP["TensorNameMap<br/>Architecture-specific mappings"]
        DEQUANT["Dequantization<br/>FP8, bitnet, GPTQ"]
        WRITER["GGUFWriter<br/>Binary serialization"]
    end
    
    subgraph "Storage Format"
        GGUF["GGUF Binary File<br/>header + metadata + tensors"]
        LEGACY["Legacy Formats<br/>GGJT variants"]
    end
    
    subgraph "Runtime Loading"
        LOADER["llama_model_loader<br/>Format & arch detection"]
        ARCH["load_arch()<br/>Identify architecture"]
        HPARAMS["load_hparams()<br/>Extract hyperparameters"]
        VOCAB["load_vocab()<br/>Tokenizer initialization"]
        TENSORS["load_tensors()<br/>Weight tensor loading"]
    end
    
    subgraph "Loaded Model"
        MODEL["llama_model<br/>In-memory structure"]
        BUFS["ggml_backend_buffer<br/>Hardware buffers"]
    end
    
    HF --> CONV
    ST --> CONV
    PT --> CONV
    
    CONV --> TMAP
    TMAP --> DEQUANT
    DEQUANT --> WRITER
    
    WRITER --> GGUF
    WRITER --> LEGACY
    
    GGUF --> LOADER
    LEGACY --> LOADER
    
    LOADER --> ARCH
    ARCH --> HPARAMS
    HPARAMS --> VOCAB
    VOCAB --> TENSORS
    
    TENSORS --> MODEL
    TENSORS --> BUFS
```

**Sources:** [convert_hf_to_gguf.py:1-171](), [src/llama-model.cpp:1-150](), [src/llama-model-loader.h:1-50]()

## Key Components

### Model Formats

KoboldCpp uses the GGUF (GGML Universal File) format as its primary model storage format. GGUF files embed model metadata, tensor layout, and raw weight data in a structured binary container optimized for rapid deserialization and hardware alignment.

Backward compatibility exists for legacy GGML formats (GGJT and variants), enabling broader model support. Additionally, source formats from the HuggingFace ecosystem such as SafeTensors and PyTorch `.bin` files are supported as conversion inputs.

For comprehensive format details, including GGUF layout and metadata keys, see [GGUF File Format Specification](#3.2). Legacy format support is covered under [Backward Compatibility and Legacy Support](#14).

**Sources:** [gguf-py/gguf/constants.py:10-134](), [src/llama-arch.h:10-167]()

### Conversion Pipeline

The conversion pipeline is orchestrated by the Python script `convert_hf_to_gguf.py`. It employs an extensible set of classes—rooted in `ModelBase`—to accommodate different architectures and source formats. This system handles tensor name remapping, dequantization of pre-quantized weights (e.g., BitNet, FP8, GPTQ), and serialization into GGUF.

- `ModelBase`: Abstract base converter class encapsulating shared logic [convert_hf_to_gguf.py:70-175]()
- Architecture-specific classes inherit to implement format peculiarities and tensor mapping [convert_hf_to_gguf.py:200-316]()
- `TensorNameMap`: Centralized mapping from source tensor names to standard GGUF tensor names, managing varied naming conventions across architectures [gguf-py/gguf/tensor_mapping.py:1-150]()
- `GGUFWriter`: Efficient binary file serializer with support for sharded output, metadata embedding, and tensor data alignment [gguf-py/gguf/gguf_writer.py:50-200]()

This pipeline improves compatibility and yields an optimized model file ready for runtime loading.

For details on workflow and internals, see [Model Conversion Pipeline](#3.3).

**Sources:** [convert_hf_to_gguf.py:53-175](), [gguf-py/gguf/tensor_mapping.py:1-100](), [gguf-py/gguf/gguf_writer.py:60-200]()

### Architecture Detection and Support

KoboldCpp supports over 100 distinctive model architectures identified by the `llm_arch` enumeration (`LLM_ARCH_*`). The architecture influences how tensor names are mapped, how hyperparameters are parsed, and which model class is instantiated at runtime.

- `llm_arch` enum lists architectures such as `LLM_ARCH_LLAMA`, `LLM_ARCH_QWEN2`, `LLM_ARCH_PHI3`, and many specialized variants [src/llama-arch.h:10-167]()
- Architecture names map to enums in `LLM_ARCH_NAMES` for string conversions [src/llama-arch.cpp:7-120]()
- `llama_model_mapping()` factory instantiates appropriate model classes based on architecture [src/llama-model.cpp:198-220]()

This architecture-driven approach enables uniform treatment of diverse models while accommodating their unique tensor layouts and hyperparameter sets.

```mermaid
graph TB
    ENUM["llm_arch (LLM_ARCH_LLAMA, LLAMA_ARCH_QWEN2, etc.)"]
    NAMES["LLM_ARCH_NAMES (string mappings)"]
    LOADER["llama_model::load_arch() - detect architecture"]
    VALIDATE["Tensor name pattern validation"]
    MODEL_CLASSES["src/models/*.cpp - architecture-specific model classes"]
    GRAPH_BUILD["llm_build_graph() - compile computation graph"]
    
    ENUM --> NAMES
    LOADER --> ENUM
    LOADER --> VALIDATE
    VALIDATE --> MODEL_CLASSES
    MODEL_CLASSES --> GRAPH_BUILD
```

For complete architecture support and model implementations, see [Supported Model Formats](#3.1).

**Sources:** [src/llama-arch.h:10-167](), [src/llama-arch.cpp:8-130](), [src/llama-model.cpp:198-220]()

### Runtime Model Loading

At runtime, models are loaded via a multi-step process:

- **Format Detection:** Using magic numbers and file metadata to identify GGUF or legacy formats
- **Architecture Identification:** Reading metadata keys (e.g., `general.architecture`) to select the proper model class
- **Hyperparameter Extraction:** Loading context length, embedding sizes, layer counts, quantization version, etc.
- **Vocabulary Initialization:** Loading tokenizer data and special tokens
- **Tensor Loading:** Mapping tensors to `ggml_tensor`s and allocating buffers aligned to device constraints

The `llama_model_loader` struct centralizes the file I/O and tensor indexing logic. Memory mapped loading (`mmap`) is used where supported for performance. Buffers for tensor storage are allocated based on hardware backend selection, such as CPU or GPU.

Corresponding structures include:

| Component             | Description                                         | Reference                             |
|-----------------------|-----------------------------------------------------|-------------------------------------|
| `llama_model_loader`  | Coordinates file reading and tensor indexing         | [src/llama-model-loader.h:1-50]()   |
| `llama_hparams`       | Holds model hyperparameters extracted from files     | [src/llama-hparams.h:52-191]()      |
| `llama_vocab`         | Tokenizer vocab data loading and token mapping       | [src/llama-vocab.cpp:1-225]()       |
| `llama_model`         | Represents the loaded model in memory with all tensors| [src/llama-model.cpp:1-150]()       |

For an in-depth runtime loading description, see [Model Loading at Runtime](#3.4).

**Sources:** [src/llama-model.cpp:1-150](), [src/llama-hparams.h:52-191](), [src/llama-model-loader.h:1-50](), [src/llama-vocab.cpp:1-225]()

### Tensor Name Mapping

Given the heterogeneity in tensor naming across source formats and model architectures, KoboldCpp standardizes tensor names using the `TensorNameMap` class.

- It defines mappings from architecture-specific tensor keys to canonical GGUF keys such as `token_embd.weight`, `lm_head.weight`, etc.
- These mappings enable uniform handling downstream in the inference engine and conversion code.
- The mapping accounts for token embeddings, output layers, normalization weights, RoPE parameters, and specialized tensors (e.g., sparse adapters, vision embeddings).

```mermaid
graph LR
    SRC_NAMES["Model Source Tensor Names<br/>(e.g. 'transformer.wte', 'lm_head')"]
    TNAME_MAP["TensorNameMap<br/>Name mappings by MODEL_TENSOR enum"]
    STD_NAMES["Standardized GGUF Tensor Names<br/>(e.g. 'token_embd.weight')"]
    
    SRC_NAMES --> TNAME_MAP
    TNAME_MAP --> STD_NAMES
```

Tensor name normalization occurs primarily during the conversion phase but is critical to consistent runtime tensor loading and processing.

**Sources:** [gguf-py/gguf/tensor_mapping.py:1-148](), [src/llama-model.cpp:150-188]()

### Quantization Types and Methods

KoboldCpp supports a diversity of quantization schemes to compress model weights:

- **K-quants (Q2_K to Q6_K):** Lower-bit quantization balanced for performance on CPUs.
- **IQ-quants (IQ1_S to IQ4_XS):** Importance-aware quantization targeting prioritized parameters.
- **BitNet and MXFP4:** Specialized low-bit floating point and bit-level quantizations.
- **Legacy Quants:** Such as Q4_0, Q8_0 originating from llama.cpp and its ecosystems.

Quantization metadata is embedded in GGUF files to inform runtime precision and decode logic. The quantization process is managed by `llama-quant.cpp` and the `quantize` tool in `tools/quantize/`.

Trade-offs include accuracy vs. memory usage and computation speed per backend.

For full details, see [Quantization Types and Methods](#3.5).

**Sources:** [src/llama-quant.cpp:1-206](), [convert_hf_to_gguf.py:147-160](), [gguf-py/gguf/constants.py:20-35]()

### Vocabulary and Tokenization

Vocabulary handling is separate from weight tensors. KoboldCpp supports multiple tokenizer types:

- **SPM (SentencePiece):** Byte-level BPE with fallback tokenization [src/llama-vocab.cpp:95-114]()
- **BPE (Byte Pair Encoding):** GPT-2 style byte-level tokenization
- **WPM (WordPiece Model):** BERT/Baidu style tokenization
- **UGM (Unigram Model):** T5-style unigram tokenization

Vocabulary data and tokenizer parameters are stored in GGUF metadata keys allowing runtime tokenizer initialization consistent with the original model.

**Sources:** [src/llama-vocab.cpp:1-225](), [convert_hf_to_gguf_update.py:28-33]()

## Code Entity Reference: Bridge Diagrams

### 1. From Concepts to Conversion Classes

This diagram connects natural language components of the conversion pipeline to the Python classes implementing them.

```mermaid
graph TB
    ModelBase["ModelBase (convert_hf_to_gguf.py:79-175)"]
    TextModel["TextModel (convert_hf_to_gguf.py:728)"]
    MmprojModel["MmprojModel (convert_hf_to_gguf.py:123)"]
    LlamaModel["LlamaModel subclass<br/>registered name 'llama'"]
    QwenModel["QwenModel subclass<br/>registered name 'qwen2'"]
    Phi3Model["Phi3Model subclass<br/>registered name 'phi3'"]

    ModelBase --> TextModel
    ModelBase --> MmprojModel
    TextModel --> LlamaModel
    TextModel --> QwenModel
    TextModel --> Phi3Model
```

**Sources:** [convert_hf_to_gguf.py:70-175](), [convert_hf_to_gguf.py:120-140]()

### 2. Architecture Detection to Runtime Model Classes

Shows the flow from detected architecture strings to runtime C++ model classes.

```mermaid
graph LR
    GGUFArchKey["GGUF Metadata Key<br/>general.architecture"]
    load_arch["llama_model::load_arch() (src/llama-model.cpp:199-220)"]
    ArchEnum["llm_arch Enum (src/llama-arch.h:13-167)"]
    ArchNames["LLM_ARCH_NAMES mapping (src/llama-arch.cpp:8-130)"]
    ModelClasses["Arch-specific model classes<br/>src/models/*.cpp"]
    
    GGUFArchKey --> load_arch
    load_arch --> ArchEnum
    load_arch --> ArchNames
    ArchEnum --> ModelClasses
```

**Sources:** [src/llama-arch.h:10-167](), [src/llama-arch.cpp:7-130](), [src/llama-model.cpp:198-220]()

## Related Pages

- [Supported Model Formats](#3.1) — Full list of architectures, file formats, and backward compatibility
- [GGUF File Format Specification](#3.2) — GGUF structure details and metadata descriptions
- [Model Conversion Pipeline](#3.3) — Conversion script workflow and architecture converters
- [Model Loading at Runtime](#3.4) — Format detection, hyperparameters, vocab and tensor loading
- [Quantization Types and Methods](#3.5) — Quant formats, trade-offs, ggml-quants.c usage

**Sources:** [src/llama-model.cpp:1-150](), [gguf-py/gguf/constants.py:1-134](), [gguf-py/gguf/gguf_writer.py:1-200]()

---

