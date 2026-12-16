<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 4 High-Level API (Llama Class) · fetched 2026-11-19 -->

# High-Level API (Llama Class)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llama_cpp/llama.py](llama_cpp/llama.py)

</details>



The high-level API centers around the `Llama` class, which provides a user-friendly Pythonic interface for interacting with GGUF models [llama_cpp/llama.py:55-57](). It abstracts the complexities of the underlying C++ library, managing memory, batching, and sampling through a simplified set of methods for text generation, chat, and embeddings.

For details about the low-level C++ bindings, see [Low-Level APIs](#8).

## Overview of the Llama Class

The `Llama` class serves as the primary entry point for the library. It encapsulates the model weights, the inference context, and the sampling chain required to generate text.

```mermaid
graph TD
    subgraph "User Code"
        UserApp["Python Application"]
    end

    subgraph "High-Level API [llama_cpp/llama.py]"
        Llama["class Llama"]
        
        TextGen["Text Generation
        create_completion()
        __call__()"]
        
        ChatGen["Chat Generation
        create_chat_completion()"]
        
        EmbedGen["Embeddings
        create_embedding()
        embed()"]
        
        TokenOps["Token Operations
        tokenize()
        detokenize()"]
        
        StateManage["State Management
        save_state()
        load_state()"]
    end

    subgraph "Internal Components [llama_cpp/_internals.py]"
        LlamaModel["LlamaModel"]
        LlamaContext["LlamaContext"]
        LlamaBatch["LlamaBatch"]
        LlamaSampler["LlamaSampler"]
    end

    subgraph "Low-Level API [llama_cpp/llama_cpp.py]"
        llama_cpp_c["C Bindings Layer"]
    end

    UserApp --> Llama
    Llama --> TextGen
    Llama --> ChatGen
    Llama --> EmbedGen
    Llama --> TokenOps
    Llama --> StateManage
    
    TextGen --> LlamaModel
    TextGen --> LlamaContext
    TextGen --> LlamaBatch
    TextGen --> LlamaSampler
    
    ChatGen --> TextGen
    EmbedGen --> LlamaContext
    TokenOps --> LlamaModel
    StateManage --> LlamaContext
    
    LlamaModel --> llama_cpp_c
    LlamaContext --> llama_cpp_c
    LlamaBatch --> llama_cpp_c
    LlamaSampler --> llama_cpp_c
```

Sources: [llama_cpp/llama.py:55-57](), [llama_cpp/_internals.py:1-100]()

## Initialization and Configuration

The `Llama` constructor is used to load a model and configure the inference environment [llama_cpp/llama.py:60-122](). It supports parameters for GPU offloading (`n_gpu_layers`), context size (`n_ctx`), and threading. It also allows for specialized configurations like `flash_attn` and `kv_overrides`.

For a full list of parameters and their effects, see [Initialization and Configuration](#4.1).

```python
from llama_cpp import Llama

llm = Llama(
    model_path="path/to/model.gguf",
    n_gpu_layers=-1,         # Offload all layers to GPU
    n_ctx=2048,              # Context window size
    flash_attn=True,         # Enable Flash Attention
    verbose=False            # Disable logging to stderr
)
```

Sources: [llama_cpp/llama.py:60-122]()

## Text Completion

The `create_completion` method and the `__call__` shorthand provide an OpenAI-compatible interface for raw text generation. This includes support for streaming responses via generators and logit returns for probability analysis.

For details on generation modes and streaming, see [Text Completion](#4.2).

```python
# Non-streaming
response = llm("Question: What is 2+2? Answer:", max_tokens=32)

# Streaming
for chunk in llm("The story begins...", stream=True):
    print(chunk['choices'][0]['text'])
```

Sources: [llama_cpp/llama.py:1-2520]()

## Chat Completion

The `create_chat_completion` method manages structured conversations using a list of message objects. It automatically applies the correct template (e.g., Llama-2, ChatML) based on the model's metadata or a provided `chat_format` or `chat_handler` [llama_cpp/llama.py:108-109]().

For more on chat formats and vision model support, see [Chat Completion](#4.3).

```python
response = llm.create_chat_completion(
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain quantum physics."}
    ]
)
```

Sources: [llama_cpp/llama.py:108-109](), [llama_cpp/llama.py:1-2520]()

## Embeddings Generation

The `Llama` class can generate vector embeddings for input text via `create_embedding` or the batched `embed` method, provided the model was initialized with `embedding=True` [llama_cpp/llama.py:93-93](). This is essential for semantic search and retrieval tasks.

For details on embedding dimensions and normalization, see [Embeddings Generation](#4.4).

Sources: [llama_cpp/llama.py:93-93](), [llama_cpp/llama.py:1-2520]()

## Sampling and Generation Parameters

Generation behavior is controlled by a variety of sampling parameters including `temperature`, `top_p`, `top_k`, and `repeat_penalty`. The library uses a sophisticated sampling chain architecture, represented internally by `LlamaSampler`, to apply these constraints [_internals.py]().

For a deep dive into the sampling logic, see [Sampling and Generation Parameters](#4.5).

```mermaid
flowchart TD
    start["Input Logits"] --> temp["Temperature Scaling"]
    temp --> topk["Top-K Filtering"]
    topk --> topp["Top-P (Nucleus)"]
    topp --> minp["Min-P Filtering"]
    minp --> grammar["Grammar Constraint (GBNF)"]
    grammar --> sample["Final Token Sample"]
```

Sources: [llama_cpp/llama.py:1-2520](), [llama_cpp/_internals.py:1-100]()

## State Management and Caching

The `Llama` class provides methods to save and load the internal state of the KV cache and RNG. It supports multiple caching backends including `LlamaRAMCache` and `LlamaDiskCache` to optimize repeated prompts [llama_cpp/llama.py:35-40]().

For details on persistent and RAM-based caching, see [State Management and Caching](#4.6).

```python
# Save the current state of the model
state = llm.save_state()

# Restore the state later to skip prompt processing
llm.load_state(state)
```

Sources: [llama_cpp/llama.py:35-40](), [llama_cpp/llama.py:1-2520]()

## Llama Class Entity Map

This diagram maps high-level methods to the internal code entities they manipulate.

```mermaid
graph LR
    subgraph "Public API [Llama]"
        init["__init__"]
        comp["create_completion"]
        chat["create_chat_completion"]
        emb["create_embedding"]
    end

    subgraph "Internal State [_internals]"
        model["LlamaModel"]
        ctx["LlamaContext"]
        batch["LlamaBatch"]
        sampler["LlamaSampler"]
    end

    subgraph "External Logic"
        handler["LlamaChatCompletionHandler"]
        cache["BaseLlamaCache"]
        grammar["LlamaGrammar"]
    end

    init --> model
    init --> ctx
    comp --> batch
    comp --> ctx
    comp --> sampler
    chat --> handler
    emb --> ctx
    ctx --> cache
    comp --> grammar
```

Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama.py:109-109](), [llama_cpp/llama.py:35-40](), [llama_cpp/_internals.py:1-100]()

---

