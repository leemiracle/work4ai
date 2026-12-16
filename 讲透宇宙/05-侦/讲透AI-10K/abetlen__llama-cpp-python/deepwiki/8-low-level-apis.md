<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 8 Low-Level APIs · fetched 2026-11-19 -->

# Low-Level APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)

</details>





## Purpose and Scope

The Low-Level APIs provide direct access to llama.cpp functionality through two complementary layers: Python wrapper classes that manage native resources, and raw ctypes bindings to the C API. These APIs are designed for advanced users who need fine-grained control over model loading, context management, batch processing, or sampling behavior that goes beyond what the high-level `Llama` class provides.

For typical use cases involving text generation, chat completion, or embeddings, see the [High-Level API (Llama Class)](#4) documentation. The low-level APIs are primarily useful when:
- Building custom inference pipelines with non-standard sampling strategies
- Implementing specialized batching or sequence management
- Integrating llama.cpp into frameworks that require direct resource control
- Debugging or profiling specific components of the inference stack

This page provides an architectural overview of the low-level API layers. For detailed documentation of specific components, see:
- [Internal Wrappers](#8.1) — Document LlamaModel, LlamaContext, LlamaBatch, and LlamaSampler classes
- [C Bindings Layer](#8.2) — Explain the ctypes bindings for direct access to llama.cpp C API functions
- [Type Definitions](#8.3) — Document the ctypes structures, enums, and types used in the bindings

Sources: [llama_cpp/_internals.py:1-857](), [llama_cpp/llama_cpp.py:1-300]()

## Architectural Overview

The low-level APIs form a two-layer bridge between Python code and the native llama.cpp library:

**System Architecture: Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "Python Application Layer"
        APP["User Code"]
    end
    
    subgraph "Internal Wrappers Layer (_internals.py)"
        LM["LlamaModel<br/>Model Loading & Vocab"]
        LC["LlamaContext<br/>Inference Context & KV Cache"]
        LB["LlamaBatch<br/>Token Batch Management"]
        LS["LlamaSampler<br/>Sampling Chain"]
        LTD["LlamaTokenDataArray<br/>Logits Container"]
    end
    
    subgraph "C Bindings Layer (llama_cpp.py)"
        LOAD["llama_model_load_from_file()<br/>llama_model_free()"]
        INIT["llama_init_from_model()<br/>llama_free()"]
        BATCH["llama_batch_init()<br/>llama_batch_free()"]
        DECODE["llama_decode()<br/>llama_encode()"]
        SAMPLE["llama_sampler_*()<br/>Sampler Functions"]
        TYPES["ctypes Structures<br/>llama_model_params<br/>llama_context_params<br/>llama_batch"]
    end
    
    subgraph "Native Layer"
        NATIVE["libllama.so/dylib/dll<br/>llama.cpp Implementation"]
    end
    
    APP --> LM
    APP --> LC
    APP --> LB
    APP --> LS
    APP --> LTD
    
    LM --> LOAD
    LC --> INIT
    LC --> DECODE
    LB --> BATCH
    LS --> SAMPLE
    LTD --> TYPES
    
    LOAD --> NATIVE
    INIT --> NATIVE
    BATCH --> NATIVE
    DECODE --> NATIVE
    SAMPLE --> NATIVE
    TYPES --> NATIVE
```

**Two-Layer Architecture**

The architecture separates concerns into two distinct layers:

1. **Internal Wrappers Layer** ([llama_cpp/_internals.py:28-857]()): Python classes that provide resource management, Pythonic interfaces, and automatic cleanup via `ExitStack`. These wrappers handle object lifecycles and expose methods that correspond to logical operations like decoding a batch or sampling a token.

2. **C Bindings Layer** ([llama_cpp/llama_cpp.py:1-46]()): Raw ctypes bindings generated from `llama.h` and `ggml.h` header files. This layer provides direct access to every C function, structure, and constant defined in llama.cpp, with minimal Python abstraction. The library is loaded via `load_shared_library` [llama_cpp/llama_cpp.py:43]().

Sources: [llama_cpp/_internals.py:28-243](), [llama_cpp/llama_cpp.py:33-46]()

## Component Mapping

The following table maps high-level concepts to their implementations across both layers:

| Concept | Internal Wrapper | C Binding Functions | Purpose |
|---------|------------------|---------------------|---------|
| Model Loading | `LlamaModel` | `llama_model_load_from_file()`<br/>`llama_model_free()` | Load GGUF files, manage model lifecycle |
| Vocabulary | `LlamaModel` methods | `llama_vocab_*()`<br/>`llama_tokenize()` | Tokenization and detokenization |
| Inference Context | `LlamaContext` | `llama_init_from_model()`<br/>`llama_free()` | Manage KV cache and decode tokens |
| Batch Processing | `LlamaBatch` | `llama_batch_init()`<br/>`llama_decode()`<br/>`llama_encode()` | Structure multiple tokens/sequences for processing |
| Sampling | `LlamaSampler` | `llama_sampler_init_*()`<br/>`llama_sampler_sample()` | Configure and execute token sampling chains |
| Logits | `LlamaTokenDataArray` | `llama_get_logits()`<br/>`llama_token_data_array` | Store and manipulate token probabilities |

Sources: [llama_cpp/_internals.py:31-856](), [llama_cpp/llama_cpp.py:173-206]()

## Layer 1: Internal Wrappers

The internal wrappers provide Pythonic interfaces with automatic resource management. Each class corresponds to a major subsystem in llama.cpp:

**Internal Wrapper Class Relationships**

```mermaid
graph LR
    subgraph "LlamaModel"
        M1["model: llama_model_p"]
        M2["vocab: llama_vocab_p"]
        M3["tokenize()"]
        M4["detokenize()"]
        M5["metadata()"]
    end
    
    subgraph "LlamaContext"
        C1["ctx: llama_context_p"]
        C2["memory: llama_memory_t"]
        C3["decode()"]
        C4["encode()"]
        C5["get_logits()"]
        C6["kv_cache_*()"]
    end
    
    subgraph "LlamaBatch"
        B1["batch: llama_batch"]
        B2["set_batch()"]
        B3["add_sequence()"]
        B4["reset()"]
    end
    
    subgraph "LlamaSampler"
        S1["sampler: llama_sampler_p"]
        S2["add_top_k()"]
        S3["add_temperature()"]
        S4["add_penalties()"]
        S5["sample()"]
        S6["accept()"]
    end
    
    M1 --> M3
    M2 --> M3
    M1 --> M5
    
    C1 --> C3
    C1 --> C5
    C2 --> C6
    
    B1 --> B2
    B1 --> B3
    
    S1 --> S5
```

**Resource Management Pattern**

All wrapper classes use `contextlib.ExitStack` to ensure native resources are properly freed when the Python objects are destroyed. For example, `LlamaModel` defines a cleanup callback during initialization [llama_cpp/_internals.py:72-78]():

```python
def free_model():
    if self.model is None:
        return
    llama_cpp.llama_model_free(self.model)
    self.model = None

self._exit_stack.callback(free_model)
```

**Key Classes:**

- **`LlamaModel`** ([llama_cpp/_internals.py:32-242]()): Wraps `llama_model` pointer, provides vocabulary operations and model metadata access.
- **`LlamaContext`** ([llama_cpp/_internals.py:244-434]()): Wraps `llama_context` pointer, manages KV cache and inference execution.
- **`LlamaBatch`** ([llama_cpp/_internals.py:436-497]()): Wraps `llama_batch` structure, simplifies batch preparation.
- **`LlamaSampler`** ([llama_cpp/_internals.py:644-856]()): Wraps `llama_sampler` chain, provides fluent API for configuring samplers.
- **`LlamaTokenDataArray`** ([llama_cpp/_internals.py:499-523]()): Wraps `llama_token_data_array`, manages logits in NumPy format.

For detailed documentation of each class, see [Internal Wrappers](#8.1).

Sources: [llama_cpp/_internals.py:31-856]()

## Layer 2: C Bindings

The C bindings layer provides direct ctypes access to llama.cpp functions. This layer is auto-generated and includes:

**Function Categories:**

| Category | Description | Source Range |
|----------|-------------|--------------|
| Vocabulary | Accessing token text, scores, and attributes | [llama_cpp/llama_cpp.py:174-230]() |
| Tokenization | Direct access to BPE/SPM tokenizers | [llama_cpp/llama_cpp.py:168-184]() |
| Logging | Native logging callbacks and levels | [llama_cpp/_logger.py:7-46]() |

For complete function documentation, see [C Bindings Layer](#8.2).

Sources: [llama_cpp/llama_cpp.py:33-230](), [llama_cpp/_logger.py:7-46]()

## Layer 3: Type Definitions

The type definitions layer includes ctypes structures, enums, and type aliases that mirror the C API.

**Major Enumerations:**

- **Vocabulary Types** ([llama_cpp/llama_cpp.py:208-230]()): `LLAMA_VOCAB_TYPE_SPM`, `LLAMA_VOCAB_TYPE_BPE`, etc.
- **GGML Types** ([llama_cpp/llama_cpp.py:58-127]()): `GGML_TYPE_F32`, `GGML_TYPE_Q4_0`, etc.
- **Model Magic Numbers** ([llama_cpp/llama_cpp.py:154-171]()): `LLAMA_FILE_MAGIC_GGLA`, `LLAMA_SESSION_MAGIC`.

**Type Aliases:**

- **Pointers**: `llama_model_p`, `llama_context_p`, `llama_vocab_p` [llama_cpp/llama_cpp.py:174-183]().
- **Primitives**: `llama_pos`, `llama_token`, `llama_seq_id` [llama_cpp/llama_cpp.py:198-203]().

For complete type documentation, see [Type Definitions](#8.3).

Sources: [llama_cpp/llama_cpp.py:50-230]()

## Usage Patterns and Data Flow

The following diagram illustrates how data flows through the low-level APIs during inference:

**Inference Sequence Diagram**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Model as "LlamaModel"
    participant Context as "LlamaContext"
    participant Batch as "LlamaBatch"
    participant Sampler as "LlamaSampler"
    participant Native as "llama.cpp"
    
    User->>Model: LlamaModel(path_model, params)
    Model->>Native: llama_model_load_from_file()
    Native-->>Model: llama_model_p
    
    User->>Context: LlamaContext(model, params)
    Context->>Native: llama_init_from_model()
    Native-->>Context: llama_context_p
    
    User->>Sampler: LlamaSampler()
    Sampler->>Native: llama_sampler_chain_init()
    
    User->>Model: tokenize(text, add_bos, special)
    Model->>Native: llama_tokenize()
    Native-->>Model: tokens[]
    Model-->>User: tokens[]
    
    User->>Batch: set_batch(tokens, n_past, logits_all)
    
    User->>Context: decode(batch)
    Context->>Native: llama_decode()
    Native-->>Context: return_code
    
    User->>Context: get_logits_ith(idx)
    Context->>Native: llama_get_logits_ith()
    Native-->>Context: float* logits
    Context-->>User: logits array
    
    User->>Sampler: sample(context, idx)
    Sampler->>Native: llama_sampler_sample()
    Native-->>Sampler: token_id
    Sampler-->>User: token_id
    
    User->>Sampler: accept(token_id)
    Sampler->>Native: llama_sampler_accept()
    
    User->>Model: token_to_piece(token_id)
    Model->>Native: llama_token_to_piece()
    Native-->>Model: bytes
    Model-->>User: bytes
```

Sources: [llama_cpp/_internals.py:31-856](), [llama_cpp/llama_cpp.py:168-230]()

---

