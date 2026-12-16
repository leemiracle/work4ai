<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [android/README.md](android/README.md)
- [cpp/json_ffi/json_ffi_engine.cc](cpp/json_ffi/json_ffi_engine.cc)
- [cpp/multi_gpu/builtin.cc](cpp/multi_gpu/builtin.cc)
- [cpp/multi_gpu/multi_gpu_loader.cc](cpp/multi_gpu/multi_gpu_loader.cc)
- [cpp/serve/config.cc](cpp/serve/config.cc)
- [cpp/serve/config.h](cpp/serve/config.h)
- [cpp/serve/data.cc](cpp/serve/data.cc)
- [cpp/serve/data.h](cpp/serve/data.h)
- [cpp/serve/engine.cc](cpp/serve/engine.cc)
- [cpp/serve/engine.h](cpp/serve/engine.h)
- [cpp/serve/event_trace_recorder.cc](cpp/serve/event_trace_recorder.cc)
- [cpp/serve/function_table.cc](cpp/serve/function_table.cc)
- [cpp/serve/function_table.h](cpp/serve/function_table.h)
- [cpp/serve/model.cc](cpp/serve/model.cc)
- [cpp/serve/model.h](cpp/serve/model.h)
- [cpp/serve/radix_tree.cc](cpp/serve/radix_tree.cc)
- [cpp/serve/request.cc](cpp/serve/request.cc)
- [cpp/serve/request.h](cpp/serve/request.h)
- [cpp/serve/request_state.cc](cpp/serve/request_state.cc)
- [cpp/serve/request_state.h](cpp/serve/request_state.h)
- [cpp/serve/threaded_engine.cc](cpp/serve/threaded_engine.cc)
- [cpp/serve/threaded_engine.h](cpp/serve/threaded_engine.h)
- [cpp/tokenizers/streamer.cc](cpp/tokenizers/streamer.cc)
- [cpp/tokenizers/tokenizers.cc](cpp/tokenizers/tokenizers.cc)
- [docs/compilation/compile_models.rst](docs/compilation/compile_models.rst)
- [docs/compilation/convert_weights.rst](docs/compilation/convert_weights.rst)
- [docs/deploy/cli.rst](docs/deploy/cli.rst)
- [docs/deploy/ios.rst](docs/deploy/ios.rst)
- [docs/deploy/mlc_chat_config.rst](docs/deploy/mlc_chat_config.rst)
- [docs/index.rst](docs/index.rst)
- [docs/microserving/tutorial.rst](docs/microserving/tutorial.rst)
- [ios/README.md](ios/README.md)
- [python/mlc_llm/conversation_template/__init__.py](python/mlc_llm/conversation_template/__init__.py)
- [python/mlc_llm/conversation_template/ministral3.py](python/mlc_llm/conversation_template/ministral3.py)
- [python/mlc_llm/interface/gen_config.py](python/mlc_llm/interface/gen_config.py)
- [python/mlc_llm/interface/router.py](python/mlc_llm/interface/router.py)
- [python/mlc_llm/model/ministral3/__init__.py](python/mlc_llm/model/ministral3/__init__.py)
- [python/mlc_llm/model/ministral3/ministral3_loader.py](python/mlc_llm/model/ministral3/ministral3_loader.py)
- [python/mlc_llm/model/ministral3/ministral3_model.py](python/mlc_llm/model/ministral3/ministral3_model.py)
- [python/mlc_llm/model/model.py](python/mlc_llm/model/model.py)
- [python/mlc_llm/model/model_preset.py](python/mlc_llm/model/model_preset.py)
- [python/mlc_llm/protocol/debug_protocol.py](python/mlc_llm/protocol/debug_protocol.py)
- [python/mlc_llm/protocol/microserving_protocol.py](python/mlc_llm/protocol/microserving_protocol.py)
- [python/mlc_llm/quantization/block_scale_quantization.py](python/mlc_llm/quantization/block_scale_quantization.py)
- [python/mlc_llm/quantization/quantization.py](python/mlc_llm/quantization/quantization.py)
- [python/mlc_llm/router/router.py](python/mlc_llm/router/router.py)
- [python/mlc_llm/serve/entrypoints/microserving_entrypoints.py](python/mlc_llm/serve/entrypoints/microserving_entrypoints.py)
- [site/index.md](site/index.md)

</details>



This glossary provides definitions for codebase-specific terminology, jargon, and domain concepts used throughout the MLC LLM project. It covers the end-to-end lifecycle from model compilation to multi-platform deployment and serving.

## Core Concepts

### MLCEngine
The unified high-performance LLM inference engine that serves as the backbone for all MLC LLM deployment targets (Python, C++, iOS, Android, Web) [README.md:63-64](). It provides an OpenAI-compatible API and manages the request lifecycle, token sampling, and KV cache orchestration [cpp/serve/engine.cc:63-64]().

### TVM Unity
The compilation backend for MLC LLM. It uses the **Relax** (Recursive Lambda Abstractions) IR for graph-level optimizations and **TensorIR** (TIR) for low-level kernel code generation [README.md:91-95]().

### Disco
The distributed runtime component in TVM/MLC LLM used for multi-GPU execution. It manages worker processes/threads and provides collective communication primitives (e.g., `allreduce`) for Tensor Parallelism [cpp/serve/function_table.cc:73-82]().

---

## Compilation Domain

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **ModelConfig** | A dataclass representing the architecture-specific configuration of a model (e.g., `num_hidden_layers`, `hidden_size`). | [python/mlc_llm/model/model.py:53-59]() |
| **MLCChatConfig** | The primary configuration file (`mlc-chat-config.json`) used by the runtime to understand model metadata, quantization, and conversation templates. | [python/mlc_llm/interface/gen_config.py:128-146]() |
| **Quantization** | The process of compressing model weights. MLC supports various schemes like `GroupQuantize` and `BlockScaleQuantize`. | [python/mlc_llm/quantization/quantization.py:1-20]() |
| **Conversation Template** | A registry of chat formats (e.g., `llama-3`, `chatml`) that defines how system prompts and user messages are formatted into a single string for the model. | [python/mlc_llm/interface/gen_config.py:107-116]() |

**Sources:** [python/mlc_llm/model/model.py:53-59](), [python/mlc_llm/interface/gen_config.py:107-146](), [docs/compilation/compile_models.rst:95-102]()

---

## Runtime & Serving Domain

### Engine Actions
The `Engine` processes requests through a set of discrete `EngineAction` objects. Each action represents a specific step in the LLM inference pipeline.

*   **Prefill**: Processes input tokens to populate the KV cache and generate the first token.
*   **Decode**: Processes a single token for a batch of running requests.
*   **Verify**: In speculative decoding, validates draft tokens against the base model.

### KV Cache Management
MLC LLM uses a **Paged KV Cache** system to manage GPU memory efficiently.
*   **PagedKVCache**: The abstraction for storing Key-Value tensors in non-contiguous memory blocks.
*   **Prefix Cache**: A mechanism (often a Radix Tree) to reuse KV cache blocks for common prefixes (e.g., system prompts) [cpp/serve/radix_tree.cc:1-20]().

### Sampling
The process of selecting the next token from the output probability distribution.
*   **LogitProcessor**: Applies penalties (repetition, presence), biases, and softmax to raw logits [cpp/serve/logit_processor.h:1-20]().
*   **GPUSampler**: Performs top-p and top-k sampling directly on the GPU to minimize host-device synchronization [cpp/serve/sampler/sampler.h:1-30]().

**Sources:** [cpp/serve/engine.cc:104-147](), [cpp/serve/model.h:39-66](), [cpp/serve/config.cc:171-186]()

---

## System Architecture Diagrams

### From Natural Language to Code Entities: The Serving Path
This diagram bridges the conceptual "Request" to the specific C++ classes that handle it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User HTTP Request"]
        ModelID["'llama-3-8b'"]
    end

    subgraph "Code Entity Space"
        JSONFFI["JSONFFIEngine"]
        T_Engine["ThreadedEngine"]
        E_Impl["EngineImpl"]
        R_State["RequestState"]
        M_Impl["ModelImpl"]
        FT["FunctionTable"]

        JSONFFI -->|Async Call| T_Engine
        T_Engine -->|Step| E_Impl
        E_Impl -->|Tracks| R_State
        E_Impl -->|Executes| M_Impl
        M_Impl -->|GlobalFuncs| FT
    end

    UserRequest -.-> JSONFFI
    ModelID -.-> E_Impl
```
**Sources:** [cpp/serve/engine.cc:158-185](), [cpp/serve/threaded_engine.h:1-30](), [cpp/serve/model.cc:58-81](), [cpp/serve/function_table.cc:67-101]()

### Model Compilation Workflow
Mapping the compilation steps to the Python entrypoints and TVM artifacts.

```mermaid
graph LR
    subgraph "Compilation Phase"
        CW["mlc_llm convert_weight"]
        GC["mlc_llm gen_config"]
        C["mlc_llm compile"]
    end

    subgraph "Artifacts"
        W["Weights (ndarray)"]
        MCC["mlc-chat-config.json"]
        Lib["Model Library (.so/.dylib/.wasm)"]
    end

    subgraph "Code Entities"
        MODELS["MODELS Registry"]
        Quant["Quantization Registry"]
        TVM_P["_mlc_llm_pipeline"]
    end

    CW -->|Uses| MODELS
    CW -->|Uses| Quant
    CW --> W
    GC --> MCC
    C -->|Uses| TVM_P
    C --> Lib
```
**Sources:** [python/mlc_llm/model/model.py:133-187](), [python/mlc_llm/interface/gen_config.py:90-146](), [docs/compilation/compile_models.rst:116-121]()

---

## Deployment & Platform Jargon

| Term | Context | Definition | Code Pointer |
|:---|:---|:---|:---|
| **FFI (Foreign Function Interface)** | Runtime | The mechanism used to call C++ engine functions from Python, Swift, or Java. | [cpp/serve/engine.cc:27-30]() |
| **DRef** | Distributed | A "Distributed Reference" in Disco, pointing to a tensor or object residing on remote GPU workers. | [cpp/serve/function_table.cc:53-65]() |
| **System Lib** | Mobile/Web | A way to bundle the model library into the application binary rather than loading a dynamic `.so` file. | [cpp/serve/function_table.cc:106-114]() |
| **Microserving** | Serving | A disaggregated serving mode where prefill and decode steps are split across different engine instances. | [python/mlc_llm/router/router.py:1-30]() |
| **JIT (Just-In-Time)** | Python | Automatic compilation of the model library at runtime if a pre-compiled library is not provided. | [docs/compilation/compile_models.rst:20-21]() |

**Sources:** [cpp/serve/function_table.cc:53-114](), [python/mlc_llm/router/router.py:1-30](), [docs/compilation/compile_models.rst:20-21]()