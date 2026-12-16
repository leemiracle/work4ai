<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 3 Model Implementations · fetched 2026-11-19 -->

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/airllm.py](air_llm/airllm/airllm.py)
- [air_llm/airllm/airllm_baichuan.py](air_llm/airllm/airllm_baichuan.py)
- [air_llm/airllm/airllm_chatglm.py](air_llm/airllm/airllm_chatglm.py)
- [air_llm/airllm/airllm_internlm.py](air_llm/airllm/airllm_internlm.py)
- [air_llm/airllm/airllm_mistral.py](air_llm/airllm/airllm_mistral.py)
- [air_llm/airllm/airllm_qwen.py](air_llm/airllm/airllm_qwen.py)
- [air_llm/tests/test_compression.py](air_llm/tests/test_compression.py)

</details>



This document provides a high-level overview of the various model architecture implementations supported by the AirLLM system. AirLLM enables running large language models (LLMs) on hardware with limited GPU memory through techniques like layer sharding and memory optimization.

For information about the core system architecture and AutoModel interface, see [AirLLM Core System](#2). For details on memory optimization techniques, see [Layer Sharding](#2.2) and [Model Compression](#2.3).

## Model Implementation Architecture

AirLLM uses a consistent inheritance pattern for implementing support for different LLM families. All model implementations inherit from `AirLLMBaseModel` [air_llm/airllm/airllm_base.py]() and customize specific behaviors required for their architecture, such as layer naming and positional embedding logic.

```mermaid
classDiagram
    class AirLLMBaseModel {
        +get_tokenizer()
        +get_use_better_transformer()
        +get_generation_config()
        +set_layer_names_dict()
        +get_pos_emb_args()
        +get_past_key_value_args()
    }
    
    AirLLMBaseModel <|-- AirLLMLlama2
    AirLLMBaseModel <|-- AirLLMChatGLM
    AirLLMBaseModel <|-- AirLLMQWen
    AirLLMBaseModel <|-- AirLLMBaichuan
    AirLLMBaseModel <|-- AirLLMMistral
    AirLLMBaseModel <|-- AirLLMInternLM

    class AirLLMLlama2 {
        [air_llm/airllm/airllm.py:7]
    }
    class AirLLMChatGLM {
        [air_llm/airllm/airllm_chatglm.py:8]
        +get_sequence_len()
        +set_layer_names_dict()
    }
    class AirLLMQWen {
        [air_llm/airllm/airllm_qwen.py:8]
        +get_pos_emb_args()
    }
    class AirLLMBaichuan {
        [air_llm/airllm/airllm_baichuan.py:10]
        +get_tokenizer()
    }
```
Sources: [air_llm/airllm/airllm.py:7-11](), [air_llm/airllm/airllm_chatglm.py:8-52](), [air_llm/airllm/airllm_qwen.py:8-57](), [air_llm/airllm/airllm_baichuan.py:10-28](), [air_llm/airllm/airllm_mistral.py:8-22](), [air_llm/airllm/airllm_internlm.py:8-22]()

## Model-Specific Customizations

Each implementation overrides key methods to map standard AirLLM operations to model-specific internal structures.

### Layer Mapping and Embeddings
Implementations must define how to find specific layers within the HuggingFace model structure using `set_layer_names_dict`. For example, `AirLLMChatGLM` maps `embed` to `transformer.embedding.word_embeddings` [air_llm/airllm/airllm_chatglm.py:31](), while `AirLLMQWen` maps it to `transformer.wte` [air_llm/airllm/airllm_qwen.py:28]().

### KV Cache Handling
The format of past key-value pairs varies. `AirLLMQWen` returns them as `layer_past` [air_llm/airllm/airllm_qwen.py:50](), whereas `AirLLMChatGLM` uses the key `kv_cache` [air_llm/airllm/airllm_chatglm.py:46]().

## Supported Model Architectures

### Llama Models
Llama is the primary supported architecture. The implementation `AirLLMLlama2` [air_llm/airllm/airllm.py:7]() serves as the baseline for many other transformer-based models in the repository.

For details, see [Llama Models](#3.1).

### Other Model Architectures
AirLLM supports a wide variety of architectures by specializing the `AirLLMBaseModel`.

*   **ChatGLM**: Includes custom sequence length logic [air_llm/airllm/airllm_chatglm.py:22-26]() and specific rotary embedding handling [air_llm/airllm/airllm_chatglm.py:37-43]().
*   **QWen**: Implements complex dynamic NTK scaling for rotary positional embeddings [air_llm/airllm/airllm_qwen.py:33-47]().
*   **Baichuan**: Utilizes a custom `BaichuanTokenizer` to work around specific remote code bugs [air_llm/airllm/airllm_baichuan.py:20-22]().
*   **Mistral & InternLM**: Standard implementations providing basic `GenerationConfig` and disabling `better_transformer` [air_llm/airllm/airllm_mistral.py:16-20](), [air_llm/airllm/airllm_internlm.py:16-20]().

For details, see [Other Model Architectures](#3.2).

## Platform-Specific Support

### macOS Support
AirLLM includes specialized support for Apple Silicon via the MLX backend. This allows for high-performance inference on macOS hardware by bypassing standard PyTorch limitations.

```mermaid
flowchart TD
    subgraph "Inference Dispatch"
        A["AutoModel.from_pretrained"] --> B{"Platform?"}
        B -- "macOS" --> C["AirLLMLlamaMlx"]
        B -- "Linux/Windows" --> D["PyTorch Implementations"]
    end

    subgraph "PyTorch Backends"
        D --> D1["AirLLMLlama2"]
        D --> D2["AirLLMQWen"]
        D --> D3["AirLLMChatGLM"]
    end

    subgraph "MLX Backend"
        C --> C1["MLX Layer Loading"]
        C --> C2["Metal Acceleration"]
    end
```
Sources: [air_llm/airllm/airllm.py:7-11](), [air_llm/airllm/airllm_qwen.py:8-14]()

For details, see [macOS Support](#3.3).

## Compression Integration
All implementations benefit from the compression utilities. The system can compress layer state dicts into `4bit` or `8bit` formats [air_llm/tests/test_compression.py:28]() to further reduce the memory footprint during layer sharding.

Sources: [air_llm/tests/test_compression.py:18-43]()

---

