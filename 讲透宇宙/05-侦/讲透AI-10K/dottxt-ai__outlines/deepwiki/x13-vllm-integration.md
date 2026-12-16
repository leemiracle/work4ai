<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page vLLM Integration · fetched 2026-11-19 -->

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/features/models/sglang.md](docs/features/models/sglang.md)
- [docs/features/models/tgi.md](docs/features/models/tgi.md)
- [docs/features/models/vllm.md](docs/features/models/vllm.md)
- [docs/features/models/vllm_offline.md](docs/features/models/vllm_offline.md)
- [outlines/models/vllm.py](outlines/models/vllm.py)
- [outlines/models/vllm_offline.py](outlines/models/vllm_offline.py)
- [tests/models/test_llamacpp_type_adapter.py](tests/models/test_llamacpp_type_adapter.py)
- [tests/models/test_mlxlm_type_adapter.py](tests/models/test_mlxlm_type_adapter.py)
- [tests/models/test_transformers_type_adapter.py](tests/models/test_transformers_type_adapter.py)
- [tests/models/test_vllm.py](tests/models/test_vllm.py)
- [tests/models/test_vllm_offline.py](tests/models/test_vllm_offline.py)
- [tests/models/test_vllm_offline_type_adapter.py](tests/models/test_vllm_offline_type_adapter.py)
- [tests/models/test_vllm_type_adapter.py](tests/models/test_vllm_type_adapter.py)

</details>



This document describes how to deploy and use Outlines with vLLM. vLLM is a high-throughput inference server that provides an OpenAI-compatible API with server-side structured generation capabilities. This integration allows you to leverage vLLM's optimized inference while using Outlines' unified interface for structured generation.

Outlines supports vLLM in two distinct modes:
1. **Server Mode**: Communicating with a remote or local vLLM server via the OpenAI-compatible API using the `VLLM` or `AsyncVLLM` classes.
2. **Offline Mode**: Running vLLM directly within the same Python process as a library using the `VLLMOffline` class.

---

## Overview

The vLLM integration acts as a bridge between Outlines' constraint system and vLLM's internal guided decoding mechanisms. In server mode, Outlines translates constraint specifications into API parameters. In offline mode, it interacts directly with vLLM's `SamplingParams` and `LLM` engine.

**Sources**: [outlines/models/vllm.py:1-14](), [outlines/models/vllm_offline.py:1-16](), [docs/features/models/vllm.md:1-23]()

---

## System Architecture

### Component Data Flow

```mermaid
graph TB
    subgraph "Outlines Client Space"
        UserCode["User Code"]
        VLLMModel["VLLM / AsyncVLLM"]
        OfflineModel["VLLMOffline"]
        TypeAdapter["VLLMTypeAdapter /<br/>VLLMOfflineTypeAdapter"]
    end
    
    subgraph "vLLM Entity Space"
        VLLMServer["vLLM Server<br/>(OpenAI API)"]
        VLLMLibrary["vLLM Library<br/>(vllm.LLM)"]
        SamplingParams["vllm.SamplingParams"]
        StructuredParams["StructuredOutputsParams"]
    end
    
    UserCode --> VLLMModel
    UserCode --> OfflineModel
    
    VLLMModel --> TypeAdapter
    OfflineModel --> TypeAdapter
    
    TypeAdapter -- "extra_body" --> VLLMServer
    TypeAdapter -- "guided_decoding" --> SamplingParams
    SamplingParams --> StructuredParams
    StructuredParams --> VLLMLibrary
```

**Sources**: [outlines/models/vllm.py:17-66](), [outlines/models/vllm_offline.py:19-98](), [outlines/models/vllm_offline.py:120-140]()

### Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    class VLLM {
        -OpenAI client
        -VLLMTypeAdapter type_adapter
        +generate()
        +generate_stream()
    }
    
    class AsyncVLLM {
        -AsyncOpenAI client
        +generate()
        +generate_stream()
    }
    
    class VLLMOffline {
        -vllm.LLM model
        -VLLMOfflineTypeAdapter type_adapter
        +generate()
        +generate_batch()
        +generate_stream()
    }
    
    Model <|-- VLLM
    Model <|-- VLLMOffline
    AsyncModel <|-- AsyncVLLM
```

**Sources**: [outlines/models/vllm.py:68-207](), [outlines/models/vllm.py:209-346](), [outlines/models/vllm_offline.py:99-236]()

---

## vLLM Server Mode (VLLM / AsyncVLLM)

In server mode, Outlines wraps the `openai.OpenAI` or `openai.AsyncOpenAI` client. It maps Outlines terms to vLLM's `extra_body` parameters.

### Request Parameter Mapping

The `VLLMTypeAdapter.format_output_type` method performs the following mapping:

| Outlines Type | vLLM API Parameter | File:Line |
| :--- | :--- | :--- |
| `CFG` | `guided_grammar` | [outlines/models/vllm.py:58]() |
| `JsonSchema` | `guided_json` | [outlines/models/vllm.py:60]() |
| `Regex` | `guided_regex` | [outlines/models/vllm.py:65]() |
| `whitespace_pattern` | `whitespace_pattern` | [outlines/models/vllm.py:62]() |

### Implementation Details
- **Input Formatting**: Delegates to `OpenAITypeAdapter` to ensure compatibility with OpenAI message formats [outlines/models/vllm.py:20-37]().
- **Refusal Handling**: The `generate` method explicitly checks the `message.refusal` field from the server response and raises a `ValueError` if the model refuses the request [outlines/models/vllm.py:126-132]().
- **Streaming**: Implemented via `chat.completions.create(stream=True)` [outlines/models/vllm.py:176-178]().

**Sources**: [outlines/models/vllm.py:17-66](), [outlines/models/vllm.py:93-137]()

---

## vLLM Offline Mode (VLLMOffline)

The `VLLMOffline` class allows running vLLM without a separate server. It requires the `vllm` library to be installed locally.

### Data Flow for Offline Generation

```mermaid
sequenceDiagram
    participant User
    participant Model as VLLMOffline
    participant Adapter as VLLMOfflineTypeAdapter
    participant vLLM as vllm.LLM
    
    User->>Model: generate(input, output_type, sampling_params)
    Model->>Adapter: format_output_type(output_type)
    Adapter-->>Model: guided_decoding_dict
    Model->>Model: _build_generation_args()
    Note over Model: Creates vllm.SamplingParams<br/>with StructuredOutputsParams
    Model->>vLLM: chat() or generate()
    vLLM-->>Model: RequestOutput
    Model-->>User: generated text
```

**Sources**: [outlines/models/vllm_offline.py:120-140](), [outlines/models/vllm_offline.py:142-191]()

### Offline Input Handling
The `VLLMOfflineTypeAdapter` uses a `singledispatchmethod` for `format_input` [outlines/models/vllm_offline.py:25-26]():
- **`str`**: If the model has a chat template, it wraps the string in a user message; otherwise, it returns the raw string [outlines/models/vllm_offline.py:41-48]().
- **`Chat`**: Converts the `Chat` object to a list of messages. Note that multi-modal assets are currently **not supported** in offline mode [outlines/models/vllm_offline.py:50-62]().

### Batching and Streaming
- **Batching**: Supported via `generate_batch`. It takes a list of prompts and returns a list of completions [outlines/models/vllm_offline.py:193-231]().
- **Streaming**: Currently **not implemented** in offline mode and will raise a `NotImplementedError` [outlines/models/vllm_offline.py:233-236]().

**Sources**: [outlines/models/vllm_offline.py:19-62](), [outlines/models/vllm_offline.py:193-236]()

---

## Structured Generation Parameters

Both modes support passing additional inference parameters to vLLM.

### Server Mode Kwargs
In server mode, any keyword arguments passed to `generate` or `stream` are forwarded to the OpenAI client's `create` method [outlines/models/vllm.py:124](). Common parameters include `max_tokens`, `temperature`, and `top_p`.

### Offline SamplingParams
In offline mode, you can pass a `vllm.SamplingParams` object. Outlines will automatically inject the structured generation constraints into this object [outlines/models/vllm_offline.py:129-140]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `sampling_params` | `vllm.SamplingParams` | Standard vLLM sampling settings |
| `output_type` | `Any` | Outlines type or Term for structured output |
| `use_tqdm` | `bool` | Whether to show progress bar (offline only) |

**Sources**: [outlines/models/vllm.py:184-206](), [outlines/models/vllm_offline.py:120-140](), [docs/features/models/vllm_offline.md:133-210]()

---

## Guided Decoding Backends

vLLM supports multiple backends for structured generation. When using Outlines with vLLM, you can specify the backend in the server configuration or via `extra_body`.

- **Outlines**: The default backend for many vLLM versions.
- **XGrammar**: Optimized for high-speed JSON and grammar-based decoding.
- **LM-Format-Enforcer**: Alternative regex and JSON backend.

To select a backend in server mode:
```python
model.generate(prompt, output_type=MySchema, extra_body={"guided_decoding_backend": "outlines"})
```

**Sources**: [docs/features/models/vllm.md:369-373](), [docs/features/models/vllm_offline.md:35-38]()

---

