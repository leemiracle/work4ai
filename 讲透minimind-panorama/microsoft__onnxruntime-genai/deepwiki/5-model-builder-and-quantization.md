<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 5 Model Builder and Quantization · fetched 2026-11-26 -->

# Model Builder and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/py/models/README.md](src/python/py/models/README.md)
- [src/python/py/models/builder.py](src/python/py/models/builder.py)
- [src/python/py/models/builders/base.py](src/python/py/models/builders/base.py)
- [src/python/py/models/builders/gptoss.py](src/python/py/models/builders/gptoss.py)
- [src/python/py/models/builders/qwen.py](src/python/py/models/builders/qwen.py)
- [test/python/builder/test_mixed_precision_config.py](test/python/builder/test_mixed_precision_config.py)
- [test/python/builder/test_precision.py](test/python/builder/test_precision.py)

</details>



The Model Builder is a core component of ONNX Runtime GenAI that enables quick creation of optimized and quantized ONNX models ready for inference. This document explains how to use the Model Builder to convert models from various formats (PyTorch, GGUF) to ONNX, apply quantization techniques, and produce deployment-ready models with all necessary configuration files.

## Introduction

The Model Builder significantly accelerates the traditional pipeline of converting models to ONNX format, optimizing them, and applying quantization. It aims to produce production-ready ONNX models within minutes that work seamlessly with ONNX Runtime GenAI.

### Model Builder in ONNX Runtime GenAI Architecture

The Model Builder acts as the bridge between the "Natural Language Space" (Hugging Face models, PyTorch weights) and the "Code Entity Space" (ONNX graphs, `genai_config.json`).

Title: Model Builder Architecture Overview
```mermaid
graph TD
    subgraph "Model Loading & Creation"
        model_builder["builder.py CLI"]
        onnx_models["ONNX IR Graph"]
        quantization["Quantization (MatMulNBitsQuantizer)"]
    end

    subgraph "Core Engine (C++)"
        model["Generators::Model"]
        search["Generators::Search"]
        kv_cache["Generators::KeyValueCache"]
        config["Generators::Config"]
    end

    subgraph "Language Bindings"
        python["Python (onnxruntime_genai)"]
        csharp["C# (Microsoft.ML.OnnxRuntimeGenAI)"]
        c_api["C API (ort_genai_c.h)"]
    end

    model_builder --> quantization
    model_builder --> onnx_models
    quantization --> onnx_models
    onnx_models --> model
    model --> search
    model --> kv_cache
    config --> model
    model --> c_api
    c_api --> python
    c_api --> csharp
```

Sources: [src/python/py/models/README.md:1-20](), [src/python/py/models/builder.py:9-54]()

## Model Builder Core Components

The Model Builder is implemented as a set of Python classes that handle different aspects of model conversion and optimization. The core logic resides in `src/python/py/models/builders/base.py` and is extended by model-specific subclasses.

Title: Model Builder Class Hierarchy
```mermaid
classDiagram
    class Model {
        +__init__(config, io_dtype, onnx_dtype, ep, cache_dir, extra_options)
        +make_genai_config()
        +save_model(out_dir)
        +to_nbits(model)
        +make_inputs_and_outputs()
        +make_layer(layer_id, layer)
        +make_attention(layer_id, attention, root_input)
    }

    class QuantizedModel {
        +__init__(quant_type, input_path, ...)
        +unpack(module)
        +repack(module)
        +dequant_weight(module)
        +pack_ort_format(module, intweight)
    }

    class GGUFModel {
        +__init__(input_path, ...)
        +from_pretrained(model_type, input_path)
    }

    Model <|-- LlamaModel
    Model <|-- PhiModel
    Model <|-- QwenModel
    Model <|-- WhisperModel
    QuantizedModel <|-- AWQModel
    QuantizedModel <|-- GPTQModel
```

Sources: [src/python/py/models/builders/base.py:44-156](), [src/python/py/models/quantization.py:10-15](), [src/python/py/models/builders/qwen.py:22-25]()

### Model Builder Workflow

The `create_model` function in `builder.py` orchestrates the conversion process.

Title: Model Conversion Sequence
```mermaid
sequenceDiagram
    participant User as User (CLI)
    participant Script as builder.py:create_model
    participant ModelClass as builders/base.py:Model
    participant Quantizer as onnxruntime.quantization.matmul_nbits_quantizer.MatMulNBitsQuantizer
    participant OutputDir as Output Directory

    User->>Script: Run with -m, -p, -e args
    Script->>ModelClass: __init__(config, io_dtype, ...)
    ModelClass->>ModelClass: make_inputs_and_outputs()
    ModelClass->>ModelClass: make_layer() (Iterate num_layers)

    alt precision == "int4" or "int8"
        ModelClass->>Quantizer: MatMulNBitsQuantizer.quantize()
        Quantizer->>ModelClass: Return Quantized Graph
    end

    ModelClass->>OutputDir: save_model() (model.onnx)
    ModelClass->>OutputDir: make_genai_config() (genai_config.json)
    ModelClass->>OutputDir: save_processing() (tokenizer.json)
    Script->>User: Success
```

Sources: [src/python/py/models/builder.py:178-198](), [src/python/py/models/builders/base.py:20-26]()

## Supported Model Architectures

The Model Builder supports a wide range of architectures, each handled by a specialized subclass that overrides methods like `make_layer`, `make_attention`, or `make_moe` to match the original PyTorch implementation.

For details, see [Supported Model Architectures](#5.1).

| Architecture | Class Name | Notable Features |
|--------------|------------|------------------|
| LLaMA | `LlamaModel` | Standard decoder-only transformer |
| Phi-3 | `Phi3MiniModel` | Support for LongRoPE and Vision (`Phi3VModel`) |
| Qwen | `QwenModel`, `Qwen35Model` | Support for 3D MRoPE in `Qwen25VLTextModel`, linear attention, MTP |
| Whisper | `WhisperModel` | Encoder-decoder for speech-to-text |
| HunYuan | `HunyuanDenseV1Model` | QK norm applied after RoPE |
| InternLM2 | `InternLM2Model` | Supports various attention types |
| GPT-OSS | `GPTOSSModel` | Supports MoE with decomposed subgraphs |
| Granite | `GraniteModel`, `GraniteMoEHybridModel` | Supports MoE and hybrid architectures |

Sources: [src/python/py/models/builder.py:20-53](), [src/python/py/models/builders/qwen.py:117-142](), [src/python/py/models/builders/gptoss.py:51-56]()

## Using the Model Builder

The Model Builder is primarily used via the command line. It can download models directly from Hugging Face or process local directories.

### Basic Usage

```bash
# Convert Phi-3 to INT4 for CPU
python -m onnxruntime_genai.models.builder -m microsoft/Phi-3-mini-4k-instruct -o ./phi3-int4 -p int4 -e cpu
```

### Configuration Options (`--extra_options`)

The builder supports fine-grained control over the export via `extra_options`. These options can influence quantization, graph optimizations, and model behavior.

| Option | File Reference | Description |
|--------|----------------|-------------|
| `filename` | [src/python/py/models/builders/base.py:124]() | Custom ONNX filename (default: `model.onnx`) |
| `num_hidden_layers` | [src/python/py/models/builders/base.py:88-93]() | Truncate model for testing |
| `adapter_path` | [src/python/py/models/builder.py:106-115]() | Path to LoRA adapters to merge |
| `use_qdq` | [src/python/py/models/builder.py:147]() | Enable Quantize-Dequantize patterns (for TensorRT) |
| `state_window` | [src/python/py/models/builder.py:168-175]() | Recurrent state window size for models like Qwen3.5 |
| `state_update_capacity` | [src/python/py/models/builder.py:177-191]() | Per-token state transitions for compact state updates |
| `mtp_quant_config` | [src/python/py/models/builder.py:193-198]() | Quantization configuration for MTP models |
| `matmul_mixed_precision` | [test/python/builder/test_mixed_precision_config.py:6-7]() | Decouples MatMul groups from quant types for mixed precision |

Sources: [src/python/py/models/builder.py:134-198](), [src/python/py/models/builders/base.py:123-126]()

## Quantization Techniques

The Model Builder provides built-in support for various quantization formats to reduce model size and improve performance on target hardware.

For details, see [Quantization Techniques](#5.2).

### Quantization Workflow
1.  **Direct Quantization**: Converting a floating-point model to `int4` or `int8` using `RTN` (Round-to-Nearest) or `K-Quant` algorithms. This is handled by `onnxruntime.quantization.matmul_nbits_quantizer.MatMulNBitsQuantizer` [src/python/py/models/builders/base.py:20-26]().
2.  **Quantized Input Support**: Unpacking existing `AWQ` or `GPTQ` models and repacking them into the ONNX Runtime `MatMulNBits` format.
3.  **GGUF Support**: Loading `GGUF` files and converting them to ONNX while preserving quantization where possible.

The `QuantConfig` class [src/python/py/models/quantization.py:10-15]() and `KV_CACHE_QUANT_SCHEMES` [src/python/py/models/builder.py:55]() define the available quantization schemes and configurations.

Sources: [src/python/py/models/quantization.py:10-15](), [src/python/py/models/builder.py:55](), [src/python/py/models/builders/base.py:20-26]()

## Output Format: `genai_config.json`

The Model Builder produces a `genai_config.json` file that is required by the ONNX Runtime GenAI engine to load the model. This file includes:
-   **Model Metadata**: Architecture type, vocab size, and hidden dimensions.
-   **Search Parameters**: Default `top_k`, `top_p`, and `temperature`.
-   **EP Configuration**: Execution provider-specific options (e.g., CUDA graph settings).

Sources: [src/python/py/models/builders/base.py:105-117](), [src/python/py/models/README.md:18-24]()

---

