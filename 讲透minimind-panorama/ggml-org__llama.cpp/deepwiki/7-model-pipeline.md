<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 7 Model Pipeline · fetched 2026-11-26 -->

# Model Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion/__init__.py](conversion/__init__.py)
- [conversion/base.py](conversion/base.py)
- [convert_hf_to_gguf.py](convert_hf_to_gguf.py)
- [convert_hf_to_gguf_update.py](convert_hf_to_gguf_update.py)
- [gguf-py/gguf/constants.py](gguf-py/gguf/constants.py)
- [gguf-py/gguf/gguf_writer.py](gguf-py/gguf/gguf_writer.py)
- [gguf-py/gguf/tensor_mapping.py](gguf-py/gguf/tensor_mapping.py)
- [src/llama-arch.cpp](src/llama-arch.cpp)
- [src/llama-arch.h](src/llama-arch.h)
- [src/llama-hparams.cpp](src/llama-hparams.cpp)
- [src/llama-hparams.h](src/llama-hparams.h)
- [src/llama-model-saver.cpp](src/llama-model-saver.cpp)
- [src/llama-model.cpp](src/llama-model.cpp)
- [src/llama-model.h](src/llama-model.h)
- [src/llama-vocab.cpp](src/llama-vocab.cpp)
- [src/llama-vocab.h](src/llama-vocab.h)
- [src/models/models.h](src/models/models.h)
- [tests/fusion/MTL.csv](tests/fusion/MTL.csv)
- [tests/test-llama-archs.cpp](tests/test-llama-archs.cpp)

</details>



## Purpose and Scope

This page outlines the model lifecycle in `llama.cpp`: obtaining model files, converting supported HuggingFace models to GGUF via `convert_hf_to_gguf.py` [convert_hf_to_gguf.py:1-50]() and `conversion/base.py`, optionally preparing lower-precision output [convert_hf_to_gguf.py:60-62](), and loading the resulting model in the runtime (`src/llama-model.h`) [src/llama-model.h:1-21](). It is a parent-page overview; for complete implementation details, see [GGUF File Format](#7.1), [Model Conversion from HuggingFace](#7.2), [Quantization Techniques](#7.3), and [Model Acquisition and Management](#7.4).

Sources: [convert_hf_to_gguf.py:1-62](), [src/llama-model.h:1-21]()

---

## Pipeline Overview

A typical path starts with a local model directory or a HuggingFace repository identifier [convert_hf_to_gguf.py:68-71](). The conversion pipeline utilizes `ModelBase` subclasses in `conversion/base.py` to parse hyperparameters and map tensors (`TensorNameMap`) before writing out standardized GGUF structures via `GGUFWriter` [gguf-py/gguf/gguf_writer.py:67-116](). GGUF output is then available for runtime loading [src/llama-model.h:18-21](), with quantization as an optional preparation step. For details, see [Model Acquisition and Management](#7.4), [Model Conversion from HuggingFace](#7.2), and [Quantization Techniques](#7.3).

Title: "ModelLifecycleDataflow"
```mermaid
flowchart LR
    A["ModelSource"] --> B["convert_hf_to_gguf.py"]
    B --> C["ModelBase"]
    C --> D["TensorNameMap"]
    D --> E["GGUFWriter"]
    E --> F["QuantizationStage"]
    E --> G["RuntimeLoading"]
    F --> G
    G --> H["llama_model"]
```

Sources: [convert_hf_to_gguf.py:48-71](), [gguf-py/gguf/gguf_writer.py:67-116](), [src/llama-model.h:18-21]()

Title: "ConversionAndRuntimeCodeDispatch"
```mermaid
flowchart TB
    HF["HuggingFaceModel"] --> DETECT["get_model_architecture"]
    DETECT --> CLASS["get_model_class"]
    CLASS --> BASE["ModelBase"]
    BASE --> MAP["TensorNameMap"]
    MAP --> WRITER["GGUFWriter"]
    WRITER --> META["GGUFWriterState"]
    META --> ARCH["general.architecture"]
    ARCH --> ENUM["llm_type"]
    ENUM --> DISPATCH["llama_model_mapping"]
    DISPATCH --> IMPL["llama_model_llama"]
```

Sources: [convert_hf_to_gguf.py:18-27](), [src/llama-model.cpp:43-52](), [src/llama-model.h:23-26]()

---

## Acquisition and Conversion

The conversion scripts accept a model directory or a remote HuggingFace repository name [convert_hf_to_gguf.py:68-71](). Options include output type (`--outtype`) [convert_hf_to_gguf.py:60-62](), split limits, and specialized exports [convert_hf_to_gguf.py:89-123](). The conversion module hierarchy [conversion/base.py] provides architecture selection and model classes (`ModelBase`), while tensor-name mappings (`TensorNameMap`) connect source framework names to standardized model tensor categories [gguf-py/gguf/tensor_mapping.py:8-39](). For details, see [Model Acquisition and Management](#7.4) and [Model Conversion from HuggingFace](#7.2).

| Pipeline concern | Code entity | Role |
|---|---|---|
| Input model | `parse_args` [convert_hf_to_gguf.py:48-71]() | Accepts a local directory or repository path. |
| Remote input | `--remote` flag [convert_hf_to_gguf.py:113-116]() | Enables remote safetensors/config loading. |
| Architecture conversion | `ModelBase` [conversion/base.py] | Base class for model conversion logic. |
| Tensor mapping | `TensorNameMap` [gguf-py/gguf/tensor_mapping.py:8-9]() | Holds source-name mappings for model tensors. |
| Output | `GGUFWriter` [gguf-py/gguf/gguf_writer.py:67-116]() | Manages GGUF metadata, tensors, and shards. |

Sources: [convert_hf_to_gguf.py:48-116](), [gguf-py/gguf/tensor_mapping.py:8-39](), [gguf-py/gguf/gguf_writer.py:67-116]()

---

## GGUF Output and Runtime Loading

GGUF provides a shared handoff between conversion and runtime loading [src/llama-model.h:18-21](). The format encodes binary structures (`GGUF_MAGIC`, `GGUF_VERSION`), metadata key-values (`Keys::General` [gguf-py/gguf/constants.py:21-28]()), and tensor storage with strict alignment rules (`GGUF_DEFAULT_ALIGNMENT` [gguf-py/gguf/constants.py:10-15]()). In the runtime, model definitions (`llm_type` [src/llama-model.h:23-163](), `llama_layer_posnet` [src/llama-model.h:172-205](), etc.) deserialize these structures into execution-ready memory layouts. For details, see [GGUF File Format](#7.1).

Sources: [gguf-py/gguf/constants.py:10-28](), [src/llama-model.h:18-205]()

---

## Quantization

Conversion supports various output tensor types and precisions (e.g., `--outtype f32, f16, bf16, q8_0`) [convert_hf_to_gguf.py:60-62](), which can be further optimized via quantization tools (`llama-quantize`). Quantization reduces memory bandwidth requirements and model footprint, balancing performance and accuracy tradeoffs. Quantization workflows, imatrix generation, and quality metrics are covered in [Quantization Techniques](#7.3).

Sources: [convert_hf_to_gguf.py:60-62]()

---

## Architecture and Tokenizer Compatibility

The runtime associates GGUF architecture headers (`llm_arch` [src/llama-arch.h:13-195]()) with internal model structures [src/llama-model.h:23-163](). Tokenization, vocabulary handling (`llama_vocab` [src/llama-vocab.cpp:1-65]()), and attention configurations ensure proper context orchestration during inference. For details on architecture conversion, see [Model Conversion from HuggingFace](#7.2); for GGUF metadata and vocabulary details, see [GGUF File Format](#7.1).

Sources: [src/llama-arch.h:13-195](), [src/llama-vocab.cpp:1-65](), [src/llama-model.h:23-163]()

---

## Child Pages

- [GGUF File Format](#7.1) — Binary structure, metadata key-values, tensor storage, alignment, endianness, and `gguf-py` scripts.
- [Model Conversion from HuggingFace](#7.2) — Converter architecture (`ModelBase`), tensor mapping modules, and conversion pipelines.
- [Quantization Techniques](#7.3) — Quantization methods, `llama-quantize`, imatrix generation, and quality/performance tradeoffs.
- [Model Acquisition and Management](#7.4) — HuggingFace downloads, ModelScope integration, GGUF split files, and caching.

Sources: [convert_hf_to_gguf.py:1-50](), [src/llama-model.h:1-21]()

---

