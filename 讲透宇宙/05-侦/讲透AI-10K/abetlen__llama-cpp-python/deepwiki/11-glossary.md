<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE.md](LICENSE.md)
- [llama_cpp/__init__.py](llama_cpp/__init__.py)
- [llama_cpp/llama.py](llama_cpp/llama.py)
- [llama_cpp/llama_cpp.py](llama_cpp/llama_cpp.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within `llama-cpp-python`. It serves as a technical reference for onboarding engineers to understand the relationship between the Python high-level abstractions and the underlying `llama.cpp` C++ implementation.

## Core Concepts

### GGUF (GPT-Generated Unified Format)
The primary binary file format used for distributing LLM models in the `llama.cpp` ecosystem. It is designed for fast loading and reading of model tensors and metadata [llama_cpp/llama_cpp.py:154-172]().

### KV Cache (Key-Value Cache)
A memory structure that stores the "Key" and "Value" vectors of previously processed tokens. This prevents the model from re-calculating hidden states for the entire prompt during every generation step.
*   **Implementation**: Managed via `llama_kv_cache` structures in the low-level API [llama_cpp/llama_cpp.py:189-191]().
*   **Python Wrapper**: Handled internally by the `Llama` class to maintain conversation state and support state saving/loading [llama_cpp/llama.py:55-122]().

### Offloading
The process of moving neural network layers or operations from the CPU (System RAM) to the GPU (VRAM).
*   **`n_gpu_layers`**: Controls how many layers are sent to the GPU. Setting to `-1` offloads all layers [llama_cpp/llama.py:151-151]().
*   **`split_mode`**: Defines how layers are distributed across multiple GPUs (e.g., `LLAMA_SPLIT_MODE_LAYER`) [llama_cpp/llama.py:152-153]().

### Sampler Chain
A sequence of algorithms applied to the model's raw output (logits) to select the next token. Common samplers include Temperature, Top-P, and Mirostat.
*   **Implementation**: Recent updates aligned the Python sampling parameters with the native `llama_sampler` architecture [CHANGELOG.md:98-98]().

## Code Entity Mapping

The following diagram bridges the gap between high-level Python concepts and the specific code entities that implement them.

### From User Request to C-API
This diagram shows the data flow from a high-level `Llama` class call down to the `ctypes` bindings.

```mermaid
graph TD
    subgraph "High-Level API (Python Space)"
        A["Llama Class (llama_cpp/llama.py)"] --> B["create_completion()"]
        B --> C["LlamaModel / LlamaContext (_internals.py)"]
    end

    subgraph "Binding Layer (Ctypes Space)"
        C --> D["llama_cpp.py (Bindings)"]
        D --> E["_lib (Shared Library Handle)"]
    end

    subgraph "Native Space (C++ Space)"
        E --> F["llama.cpp (C API)"]
        F --> G["GGML (Tensor Library)"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
    style F stroke-width:2px
```
Sources: [llama_cpp/llama.py:55-122](), [llama_cpp/llama_cpp.py:43-45](), [llama_cpp/llama_cpp.py:173-206]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS / EOS** | Beginning of Stream / End of Stream tokens. Used to mark the start and end of sequences. | [llama_cpp/llama_cpp.py:230-231]() |
| **GBNF** | GGML BNF. A grammar format used to constrain model output to specific formats (like JSON). | [llama_cpp/llama_grammar.py:1-35]() |
| **Logits** | The raw, unnormalized vector of scores output by the model before softmax/sampling. | [llama_cpp/llama.py:175-175]() |
| **MTMD** | Multi-Task Multi-Domain. A subsystem for handling batch encoding and multimodal inputs. | [CHANGELOG.md:47-47]() |
| **MTP** | Multi-Token Prediction. A technique where the model predicts multiple future tokens in a single pass. | [CHANGELOG.md:32-32]() |
| **RoPE** | Rotary Positional Embedding. A method for encoding token positions in the context. | [llama_cpp/llama.py:165-165]() |
| **SWA** | Sliding Window Attention. A technique to handle long contexts with fixed-size caches. | [llama_cpp/llama.py:180-180]() |
| **YaRN** | Yet another RoPE extensioN. A method for extending the context window of models. | [llama_cpp/llama.py:170-174]()

Sources: [llama_cpp/llama.py:150-185](), [llama_cpp/llama_cpp.py:230-231](), [CHANGELOG.md:32-47]()

## System Architecture: Chat Handling

The chat system translates structured messages (User/Assistant/System) into a single string prompt formatted for a specific model using handlers and templates.

```mermaid
graph LR
    subgraph "Input"
        M["List[ChatCompletionRequestMessage]"]
    end

    subgraph "Logic (llama_cpp/llama_chat_format.py)"
        R["LlamaChatCompletionHandlerRegistry"]
        H["LlamaChatCompletionHandler (Protocol)"]
        T["Jinja2 Template (ImmutableSandboxedEnvironment)"]
    end

    subgraph "Output"
        P["ChatFormatterResponse (Prompt + Stop Tokens)"]
    end

    M --> R
    R --> H
    H --> T
    T --> P
    P -->|"Passed to"| L["Llama.create_completion()"]

```
Sources: [llama_cpp/llama_chat_format.py:62-110](), [llama_cpp/llama_chat_format.py:117-149](), [llama_cpp/llama_chat_format.py:168-176]()

## Build & Environment Variables

*   **`CMAKE_ARGS`**: Used during `pip install` to pass flags to the native build system (e.g., `-DGGML_CUDA=on` or `-DGGML_METAL=on`) [Makefile:33-55]().
*   **`LLAMA_CPP_LIB_PATH`**: Environment variable to override the location of the compiled `libllama` shared library [llama_cpp/llama_cpp.py:36-41]().
*   **`SKBUILD_PLATLIB_DIR`**: A variable used in the CMake build process to specify the installation destination for shared libraries [CMakeLists.txt:31-36]().

Sources: [llama_cpp/llama_cpp.py:35-43](), [CMakeLists.txt:8-54](), [Makefile:1-60]()