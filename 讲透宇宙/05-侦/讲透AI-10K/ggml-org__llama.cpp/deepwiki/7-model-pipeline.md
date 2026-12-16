<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 7 Model Pipeline · fetched 2026-11-19 -->

# Model Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-openvino.yml](.github/workflows/build-openvino.yml)
- [ci/run.sh](ci/run.sh)
- [conversion/base.py](conversion/base.py)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-model.h](src/llama-model.h)

</details>



## Purpose and Scope

This page outlines the model lifecycle in `llama.cpp`: obtaining model files, converting supported HuggingFace models to GGUF via `conversion/base.py`, optionally preparing lower-precision output, and loading the resulting model in the runtime (`src/llama-model.h`). It is a parent-page overview; for complete implementation details, see [GGUF File Format](#7.1), [Model Conversion from HuggingFace](#7.2), [Quantization Techniques](#7.3), and [Model Acquisition and Management](#7.4).

Sources: [conversion/base.py:83-142](), [src/llama-model.h:1-24]()

---

## Pipeline Overview

A typical path starts with a local model directory or a HuggingFace repository identifier. The conversion pipeline utilizes `ModelBase` subclasses in `conversion/base.py` to parse hyperparameters and map tensors before writing out standardized GGUF structures. GGUF output is then available for runtime loading [src/llama-model.h:18-21](), with quantization as an optional preparation step. For details, see [Model Acquisition and Management](#7.4), [Model Conversion from HuggingFace](#7.2), and [Quantization Techniques](#7.3).

### Model lifecycle: concepts mapped to code

Title: "ModelLifecycleDataflow"
```mermaid
flowchart LR
    A["ModelSource: local directory or HuggingFace repository"] --> B["convert_hf_to_gguf.py: parse_args"]
    B --> C["conversion/base.py: ModelBase and architecture selection"]
    C --> D["TensorNameMap: source tensor names to model tensor types"]
    D --> E["GGUFWriter: metadata and tensor output"]
    E --> F["Optional quantization stage"]
    E --> G["GGUF runtime loading"]
    F --> G
    G --> H["llama_model: architecture-specific model implementation"]
```

Sources: [conversion/base.py:83-142](), [src/llama-model.h:18-21]()

### Conversion and runtime: code entities

Title: "ConversionAndRuntimeCodeDispatch"
```mermaid
flowchart TB
    HF["HuggingFace model configuration and tensors"] --> DETECT["get_model_architecture"]
    DETECT --> CLASS["get_model_class"]
    CLASS --> BASE["ModelBase"]
    BASE --> MAP["TensorNameMap"]
    MAP --> WRITER["GGUFWriter"]
    WRITER --> META["Metadata and Tensors"]
    META --> ARCH["general.architecture"]
    ARCH --> ENUM["llm_type"]
    ENUM --> DISPATCH["llama_model"]
    DISPATCH --> IMPL["Model implementation subclass in src/models/"]
```

Sources: [conversion/base.py:83-181](), [src/llama-model.h:22-164]()

---

## Acquisition and Conversion

The conversion scripts accept a model directory or a remote HuggingFace repository name. Options include output type, split limits, and specialized exports. The conversion module hierarchy [conversion/base.py:83-142]() provides architecture selection and model classes (`ModelBase`), while tensor-name mappings connect source framework names to standardized model tensor categories. For details, see [Model Acquisition and Management](#7.4) and [Model Conversion from HuggingFace](#7.2).

| Pipeline concern | Code entity | Role |
|---|---|---|
| Input model | `dir_model` parameter [conversion/base.py:90]() | Accepts a local directory or repository path. |
| Remote input | `remote_hf_model_id` [conversion/base.py:105]() | Enables remote safetensors/config loading. |
| Architecture conversion | `ModelBase` [conversion/base.py:83]() | Base class for model conversion logic. |
| Tensor mapping | `tensor_map` [conversion/base.py:113]() | Holds source-name mappings for model tensors. |
| Output | `GGUFWriter` [conversion/base.py:100]() | Manages GGUF metadata, tensors, and shards. |

Sources: [conversion/base.py:83-142]()

---

## GGUF Output and Runtime Loading

GGUF provides a shared handoff between conversion and runtime loading [src/llama-model.h:18-21](). The format encodes binary structures, metadata key-values, and tensor storage with strict alignment rules. In the runtime, model definitions (`llm_type` [src/llama-model.h:23-163](), `llama_layer_posnet` [src/llama-model.h:172-205](), etc.) deserialize these structures into execution-ready memory layouts. For details, see [GGUF File Format](#7.1).

Sources: [src/llama-model.h:23-205]()

---

## Quantization

Conversion supports various output tensor types and precisions, which can be further optimized via quantization tools. Quantization reduces memory bandwidth requirements and model footprint, balancing performance and accuracy tradeoffs. Quantization workflows, imatrix generation, and quality metrics are covered in [Quantization Techniques](#7.3).

Sources: [conversion/base.py:127-138]()

---

## Architecture and Tokenizer Compatibility

The runtime associates GGUF architecture headers with internal model structures [src/llama-model.h:23-163](). Tokenization, vocabulary handling, and attention configurations (such as SWA and MLA in `llama_kv_cache` [src/llama-kv-cache.h:20]()) ensure proper context orchestration during inference. For details on architecture conversion, see [Model Conversion from HuggingFace](#7.2); for GGUF metadata and vocabulary details, see [GGUF File Format](#7.1).

Sources: [src/llama-kv-cache.h:20-120](), [src/llama-model.h:23-163]()

---

## Child Pages

- [GGUF File Format](#7.1) — Binary structure, metadata key-values, tensor storage, alignment, endianness, and `gguf-py` scripts.
- [Model Conversion from HuggingFace](#7.2) — Converter architecture (`ModelBase`), tensor mapping modules, and conversion pipelines.
- [Quantization Techniques](#7.3) — Quantization methods, `llama-quantize`, imatrix generation, and quality/performance tradeoffs.
- [Model Acquisition and Management](#7.4) — HuggingFace downloads, ModelScope integration, GGUF split files, and caching.

Sources: [conversion/base.py:83-115](), [src/llama-model.h:1-21]()

---

