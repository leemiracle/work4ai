<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.gitignore](.gitignore)
- [docs/gptq.md](docs/gptq.md)
- [fastchat/model/compression.py](fastchat/model/compression.py)
- [fastchat/model/model_adapter.py](fastchat/model/model_adapter.py)
- [fastchat/modules/gptq.py](fastchat/modules/gptq.py)
- [fastchat/protocol/api_protocol.py](fastchat/protocol/api_protocol.py)
- [fastchat/protocol/openai_api_protocol.py](fastchat/protocol/openai_api_protocol.py)
- [fastchat/serve/openai_api_server.py](fastchat/serve/openai_api_server.py)
- [fastchat/serve/vllm_worker.py](fastchat/serve/vllm_worker.py)

</details>



This page documents the advanced features and optimizations available in FastChat that allow users to achieve better performance, support specialized model architectures, and leverage optimized inference engines. For basic setup information, see [Installation & Setup](#1.2), and for information about training models, see [Training System](#6).

## Model Compression

FastChat includes built-in model compression capabilities that allow you to reduce the memory footprint of large language models while maintaining reasonable performance.

### Group-wise Quantization

Group-wise quantization is implemented in FastChat as a technique to reduce model memory usage. It works by quantizing weights in groups, allowing for efficient storage and computation.

```mermaid
flowchart TD
    subgraph "CompressionProcess"
        A["Original Model\n(FP16/FP32)"] --> B["Group Weights"]
        B --> C["Calculate Scale Factors"]
        C --> D["Quantize to Lower Precision\n(8-bit/INT8)"]
        D --> E["Compressed Model"]
    end
    
    subgraph "InferenceFlow"
        E --> F["Decompress weights on-the-fly\n(decompress function)"]
        F --> G["Model Inference"]
        G --> H["Generation Result"]
    end
```

The compression system in FastChat consists of these key components:

- `CompressionConfig`: Configuration class defining quantization parameters [fastchat/model/compression.py:23-31]().
- `CLinear`: A compressed linear layer that replaces standard `torch.nn.Linear` layers [fastchat/model/compression.py:39-56]().
- `compress`/`decompress`: Functions for quantizing and dequantizing weights [fastchat/model/compression.py:226-276]().

The default compression configuration uses 8-bit quantization with a group size of 256 [fastchat/model/compression.py:34-36]().

Sources: [fastchat/model/compression.py:22-56](), [fastchat/model/compression.py:226-276]()

### Loading Compressed Models

FastChat provides a specialized function `load_compress_model` for loading models with on-the-fly weight compression.

```mermaid
sequenceDiagram
    participant User
    participant LCM as "load_compress_model()"
    participant AC as "AutoConfig"
    participant EM as "init_empty_weights()"
    participant D as "Weight Files (.bin/.safetensors)"
    
    User->>LCM: Call with model_path, device, dtype
    LCM->>AC: Load model config
    AC-->>LCM: Return config
    LCM->>EM: Initialize empty model skeleton
    LCM->>LCM: get_compressed_list() identifies linear layers
    LCM->>D: Load weights from disk
    D-->>LCM: Return weight tensors
    LCM->>LCM: compress() weights to 8-bit
    LCM->>LCM: apply_compressed_weight() to model
    LCM-->>User: Return compressed model
```

This approach ensures memory efficiency by never loading the full uncompressed model into memory. The function handles different weight storage formats and supports various model architectures including `AutoModelForCausalLM` and `AutoModelForSeq2SeqLM` [fastchat/model/compression.py:109-140]().

For details, see [Model Compression](#7.1).

Sources: [fastchat/model/compression.py:59-106](), [fastchat/model/compression.py:109-223]()

## Integration with Inference Engines

FastChat integrates with specialized inference engines to improve performance and efficiency through optimized workers.

### Inference Engine Worker Mapping

The following diagram bridges the high-level inference engines to their specific implementation classes in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        vLLM["vLLM Engine"]
        GPTQ["GPTQ 4-bit"]
        XFT["xFasterTransformer"]
        CLLM["Consistency LLM"]
    end

    subgraph "Code Entity Space"
        VWorker["VLLMWorker"]
        GConfig["GptqConfig"]
        XFunc["generate_stream_xft"]
        CFunc["generate_stream_cllm"]
    end

    vLLM --> VWorker
    GPTQ --> GConfig
    XFT --> XFunc
    CLLM --> CFunc
```

### Supported Engines
*   **vLLM**: Integrated via `VLLMWorker`, utilizing `AsyncLLMEngine` for high-throughput serving [fastchat/serve/vllm_worker.py:15-31]().
*   **GPTQ**: Supports 4-bit inference via `GptqConfig` and `load_gptq_quantized`, which interfaces with the `GPTQ-for-LLaMa` repository [fastchat/modules/gptq.py:11-29]().
*   **xFasterTransformer (XFT)**: Optimized for CPU inference using `XftConfig` and `generate_stream_xft` [fastchat/model/model_adapter.py:37-45]().
*   **SGLang / LightLLM / DashInfer**: Supported through specialized worker implementations.

For details, see [Integration with Inference Engines](#7.2).

Sources: [fastchat/serve/vllm_worker.py:1-66](), [fastchat/modules/gptq.py:10-65](), [fastchat/model/model_adapter.py:30-47](), [docs/gptq.md:1-51]()

## Special Model Types

FastChat supports various specialized model architectures beyond standard decoder-only language models through its adapter system.

### Architecture Support Registry
The `model_adapters` registry allows FastChat to handle unique generation logic for different architectures [fastchat/model/model_adapter.py:149-154]().

| Model Type | Specialized Logic / Function | Code Reference |
| :--- | :--- | :--- |
| **ChatGLM** | `generate_stream_chatglm` | [fastchat/model/model_adapter.py:32]() |
| **Falcon** | `generate_stream_falcon` | [fastchat/model/model_adapter.py:34]() |
| **CodeT5+** | `generate_stream_codet5p` | [fastchat/model/model_adapter.py:33]() |
| **Yuan2** | `generate_stream_yuan2` | [fastchat/model/model_adapter.py:35]() |
| **CLLM** | `generate_stream_cllm` | [fastchat/model/model_adapter.py:38]() |

### Long Context and Consistency Models
*   **Long Context**: Support for models like LongChat is enabled via RoPE scaling monkey patches, such as `replace_llama_with_condense` [fastchat/model/model_adapter.py:31]().
*   **Consistency LLMs (CLLM)**: FastChat supports specialized generation streams for consistency models to speed up inference [fastchat/model/model_adapter.py:38]().

For details, see [Special Model Types](#7.3).

Sources: [fastchat/model/model_adapter.py:1-47](), [fastchat/model/model_adapter.py:149-172]()

---

