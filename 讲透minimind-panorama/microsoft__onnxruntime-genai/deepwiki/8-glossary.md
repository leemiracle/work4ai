<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 8 Glossary · fetched 2026-11-26 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmake/deps.txt](cmake/deps.txt)
- [docs/engine_c_api_spec.md](docs/engine_c_api_spec.md)
- [docs/paged_attention_engine.md](docs/paged_attention_engine.md)
- [examples/python/qwen-3.6-mtp.py](examples/python/qwen-3.6-mtp.py)
- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/engine/engine.cpp](src/engine/engine.cpp)
- [src/engine/engine.h](src/engine/engine.h)
- [src/engine/request.cpp](src/engine/request.cpp)
- [src/engine/request.h](src/engine/request.h)
- [src/engine/scheduled_requests.cpp](src/engine/scheduled_requests.cpp)
- [src/engine/scheduled_requests.h](src/engine/scheduled_requests.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/model_type.h](src/models/model_type.h)
- [src/python/py/models/README.md](src/python/py/models/README.md)
- [src/python/py/models/builder.py](src/python/py/models/builder.py)
- [src/python/py/models/builders/__init__.py](src/python/py/models/builders/__init__.py)
- [src/python/py/models/builders/base.py](src/python/py/models/builders/base.py)
- [src/python/py/models/builders/gptoss.py](src/python/py/models/builders/gptoss.py)
- [src/python/py/models/builders/qwen.py](src/python/py/models/builders/qwen.py)
- [src/python/py/models/loaders/modelopt.py](src/python/py/models/loaders/modelopt.py)
- [test/cpp/engine/engine_run_tests.cpp](test/cpp/engine/engine_run_tests.cpp)
- [test/cpp/engine/engine_test_doubles.h](test/cpp/engine/engine_test_doubles.h)
- [test/cpp/engine/request_lifecycle_tests.cpp](test/cpp/engine/request_lifecycle_tests.cpp)
- [test/python/builder/test_mixed_precision_config.py](test/python/builder/test_mixed_precision_config.py)
- [test/python/builder/test_precision.py](test/python/builder/test_precision.py)
- [test/python/builder/test_qwen_fp8_linear_attn.py](test/python/builder/test_qwen_fp8_linear_attn.py)
- [test/python/builder/test_qwen_nvfp4_validation.py](test/python/builder/test_qwen_nvfp4_validation.py)

</details>





This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the ONNX Runtime GenAI repository.

## Core Domain Concepts

### Generative AI Loop
The high-level iterative process of generating text or multimodal content. It involves taking input tokens, running them through a model to produce logits, sampling a new token, and appending it back to the input for the next iteration until an End-of-Stream (EOS) condition is met.
*   **Implementation**: Managed by the `Generator` class and its `GenerateNextToken()` method.
*   **Sources**: [README.md:9-13]()

### KV Cache (Key-Value Cache)
A performance optimization for transformer models that stores the "Key" and "Value" tensors of previous tokens in the self-attention layers. This prevents redundant computations during incremental decoding.
*   **Implementation**: Defined in `src/models/kv_cache.h` and implemented across various cache types like `DefaultKeyValueCache`.
*   **Sources**: [src/models/model.h:21-25]()

### Logits Processing
The transformation of raw model output scores (logits) into a probability distribution. This includes applying penalties (repetition), temperature scaling, and constraints (Top-K/Top-P).
*   **Implementation**: Handled in `src/models/logits.cpp` and `src/search.cpp`.
*   **Sources**: [src/engine/engine.cpp:6-7]()

### Paged Attention Engine
A system for managing KV cache memory and scheduling requests in a continuous batching manner. It allows requests to enter and leave the active batch independently, optimizing GPU utilization.
*   **Implementation**: Core components are in `src/engine/` including `Engine`, `Scheduler`, `CacheManager`, and `ModelExecutor`.
*   **Sources**: [docs/paged_attention_engine.md:1-10]()

#### Paged KV Cache
A memory management technique used by the Paged Attention Engine where the KV cache is divided into fixed-size blocks. Requests own a "block table" that maps logical sequence positions to physical blocks, allowing for flexible memory allocation and sharing.
*   **Implementation**: `PagedKeyValueCache` in `src/engine/paged_key_value_cache.h`.
*   **Sources**: [docs/paged_attention_engine.md:55-57]()

#### Continuous Batching
A scheduling strategy where the engine dynamically forms new batches for each step, allowing requests to be added or removed independently. This contrasts with static batching, where a fixed batch runs until all sequences are complete.
*   **Implementation**: `DynamicBatchScheduler` in `src/engine/scheduler.h`.
*   **Sources**: [docs/paged_attention_engine.md:51-54]()

---

## Codebase-Specific Terms

### OGA (ONNX GenAI API)
The prefix used for the C API and internal handle types to distinguish them from standard ONNX Runtime (ORT) types.
*   **Code Pointers**: `OgaModel`, `OgaGenerator`, `OgaTokenizer`.
*   **Sources**: [docs/engine_c_api_spec.md:20-33]()

### State
An object that encapsulates the runtime execution context for a single generation request, including input/output tensors, OrtRunOptions, and graph capture identifiers.
*   **Class**: `Generators::State`
*   **Sources**: [src/models/model.cpp:84-93](), [src/models/model.h:25-26]()

### Model Builder
A Python-based subsystem used to convert Hugging Face models into optimized ONNX models compatible with this library. It handles quantization and configuration generation.
*   **Entry Point**: `src/python/py/models/builder.py`
*   **Sources**: [src/python/py/models/README.md:1-2](), [src/python/py/models/builder.py:10-11]()

### Guidance / Constrained Decoding
A feature that allows forcing the model output to follow a specific grammar (e.g., JSON or Regex) using the `llguidance` library.
*   **Implementation**: `ConstrainedLogitsProcessor`.
*   **Sources**: [cmake/deps.txt:19-20](), [src/engine/engine.cpp:7]()

### MTP (Multi-Token Prediction)
A speculative decoding technique, often used with Qwen models, where a small, fast "drafter" model predicts multiple tokens ahead, which are then verified by the larger "main" model.
*   **Implementation**: `MTPModel` in `src/python/py/models/builders/mtp.py`, `CreateMtpDecoderConfig` in [src/config.cpp:90-148]().
*   **Sources**: [src/python/py/models/README.md:33](), [src/config.cpp:90-148]()

### Drafter
A smaller, faster model used in speculative decoding to propose a sequence of tokens that the main model then verifies. Examples include DFlash2 and DSpark.
*   **Implementation**: `DFlash2Drafter` and `DSparkDrafter` classes.
*   **Sources**: [src/python/py/models/README.md:27-28]()

---

## Code Entity Space Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities.

### Generator Lifecycle and Data Flow
This diagram maps the logical generation steps to the C++ classes and methods that execute them.

```mermaid
graph TD
    subgraph "Natural Language / User Intent"
        Prompt["User Prompt (String)"]
    end

    subgraph "Code Entity Space (C++)"
        OgaTokenizer["OgaTokenizer::Encode()"]
        OgaGenerator["OgaGenerator::AppendTokens()"]
        StateRun["State::Run()"]
        Search["Search::SelectNextToken()"]
        KVCacheUpdate["KV_Cache::Update()"]
    end

    Prompt --> OgaTokenizer
    OgaTokenizer -->|"Token IDs"| OgaGenerator
    OgaGenerator -->|"Inference"| StateRun
    StateRun -->|"Logits"| Search
    Search -->|"Next Token"| KVCacheUpdate
    KVCacheUpdate -->|"Loop Back"| OgaGenerator
```
**Sources**: [src/models/model.h:25-26](), [src/models/model.cpp:84-93](), [README.md:73-85]()

### Configuration and Model Initialization
This diagram shows how JSON configuration files are transformed into internal C++ structures.

```mermaid
graph LR
    subgraph "Filesystem"
        JSON["genai_config.json"]
    end

    subgraph "Code Entity Space"
        ConfigClass["Generators::Config"]
        ModelClass["Generators::Model"]
        SessionOptions["OrtSessionOptions"]
        NormalizeProvider["NormalizeProviderName()"]
    end

    JSON --> ConfigClass
    ConfigClass -->|"Model Architecture"| ModelClass
    ConfigClass -->|"EP Settings"| NormalizeProvider
    NormalizeProvider --> SessionOptions
    SessionOptions -->|"Session Creation"| ModelClass
```
**Sources**: [src/config.h:16-110](), [src/config.cpp:151-157](), [src/models/model.h:149-151]()

### Model Builder Process
This diagram illustrates the flow from a Hugging Face model to an ONNX Runtime GenAI optimized model.

```mermaid
graph TD
    subgraph "Hugging Face Ecosystem"
        HFModel["Hugging Face Model (PyTorch)"]
        HFConfig["AutoConfig.from_pretrained()"]
        HFTokenizer["AutoTokenizer.from_pretrained()"]
    end

    subgraph "ONNX Runtime GenAI Builder (Python)"
        BuilderScript["builder.py"]
        BaseModelClass["builders.Model"]
        QuantConfig["quantization.QuantConfig"]
        ONNXGraph["onnx_ir.Graph"]
        ONNXModel["onnx_ir.Model"]
    end

    HFModel --> BuilderScript
    HFConfig --> BuilderScript
    HFTokenizer --> BuilderScript
    BuilderScript -->|"Loads config & tokenizer"| BaseModelClass
    BaseModelClass -->|"Applies quantization"| QuantConfig
    BaseModelClass -->|"Constructs ONNX graph"| ONNXGraph
    ONNXGraph --> ONNXModel
    ONNXModel -->|"Saves to disk"| OptimizedONNX["Optimized ONNX Model (.onnx)"]
    OptimizedONNX --> ConfigJSON["genai_config.json"]
```
**Sources**: [src/python/py/models/builder.py:93-123](), [src/python/py/models/builders/base.py:44-137](), [src/python/py/models/README.md:1-2]()

---

## Technical Terms Table

| Term | Description | Relevant Code |
| :--- | :--- | :--- |
| **EP** | Execution Provider (e.g., CUDA, DML, QNN). Hardware-specific backend for ORT. | `NormalizeProviderName()` in [src/config.cpp:151]() |
| **Logit Slicing** | Extracting specific indices from the logit tensor, often used in multi-modal models. | `Config::Defaults::LogitsName` in [src/config.h:29]() |
| **Graph Capture** | CUDA/WebGPU optimization that records GPU command sequences to reduce CPU overhead. | `State::GraphIdForLength()` in [src/models/model.cpp:95-107]() |
| **Indirection Buffer** | A buffer used in Beam Search to map logical sequences to physical KV cache slots. | `Config::Defaults::CacheIndirectionName` in [src/config.h:73]() |
| **Past Key Values** | The internal name for the KV Cache tensors in the ONNX model graph. | `Config::Defaults::PastKeyName` in [src/config.h:21]() |
| **State Window** | A configuration for recurrent/convolutional states, defining the number of retained per-position states. Used in models like Qwen3.5/3.8. | `Model::context_length_attrs["state_window"]` in [src/python/py/models/builders/base.py:57]() |
| **State Update Capacity** | The maximum number of token state transitions that can be compactly recorded by a single forward pass, particularly for recurrent states. | `Model::context_length_attrs["state_update_capacity"]` in [src/python/py/models/builders/base.py:59]() |
| **Windowed KV Cache** | A bounded KV cache used for sliding-attention layers, where only a recent window of KV pairs is retained. | `Model::context_length_attrs["window_kv_cache"]` in [src/python/py/models/builders/base.py:60]() |

**Sources**: [src/config.h:16-86](), [src/models/model.cpp:95-107](), [src/config.cpp:151-157](), [src/python/py/models/builders/base.py:57-61]()