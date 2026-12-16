<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 2 AirLLM Core System · fetched 2026-11-19 -->

# AirLLM Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [air_llm/airllm/__init__.py](air_llm/airllm/__init__.py)
- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/auto_model.py](air_llm/airllm/auto_model.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)

</details>



This document explains the core architecture of AirLLM, the primary system that enables large language models to run on limited hardware resources. It covers the fundamental components, memory optimization techniques, and the general execution flow of the framework. For specific model implementations, see [Model Implementations](#3), and for advanced memory management details, see [Memory Management](#5.1).

## System Overview

AirLLM's core system is designed to solve a critical challenge: running large language models (70B+ parameters) on consumer-grade hardware with limited GPU memory (as little as 4GB VRAM). It achieves this through innovative memory optimization techniques rather than model compression methods like quantization, distillation, or pruning that can degrade model quality.

```mermaid
graph TD
    User("User Application") --> AutoModel["AutoModel"]
    
    subgraph "Core System Components"
        AutoModel --> ModelDetector["AutoModel.get_module_class"]
        ModelDetector --> ModelLoader["AirLLMBaseModel.init_model"]
        ModelLoader --> OptimizationTechniques["Memory Optimization"]
        
        OptimizationTechniques --> LayerSharding["Layer Sharding"]
        OptimizationTechniques --> Prefetching["Layer Prefetching"]
        OptimizationTechniques --> Compression["Optional Quantization"]
    end
    
    ModelLoader --> Generation["GenerationMixin.generate"]
    
    Generation --> Output["Generated Text"]
    
    ModelDetector --> PlatformCheck{"is_on_mac_os"}
    PlatformCheck -->|"macOS"| MLXBackend["AirLLMLlamaMlx"]
    PlatformCheck -->|"Other"| PyTorchBackend["AirLLMBaseModel Implementation"]
```

Sources: [airllm/airllm/auto_model.py:13-56](), [airllm/airllm/airllm_base.py:46-155]()

## Key Components

### AutoModel Interface

`AutoModel` serves as the primary entry point for users to load and use models. It detects the architecture of the requested model and instantiates the appropriate implementation class, providing a unified interface to different model types. For details, see [AutoModel Interface](#2.1).

```mermaid
classDiagram
    class AutoModel {
        +from_pretrained(pretrained_model_name_or_path, *inputs, **kwargs)
        +get_module_class(pretrained_model_name_or_path, *inputs, **kwargs)
    }
    
    AutoModel --> AirLLMLlama2
    AutoModel --> AirLLMChatGLM
    AutoModel --> AirLLMQWen
    AutoModel --> AirLLMBaichuan
    AutoModel --> AirLLMMistral
    AutoModel --> AirLLMMixtral
    AutoModel --> AirLLMInternLM
    AutoModel --> AirLLMLlamaMlx
    
    note for AutoModel "Platform-aware factory pattern\nReturns AirLLMLlamaMlx on macOS"
```

Sources: [airllm/airllm/auto_model.py:13-56](), [airllm/airllm/__init__.py:1-24]()

### AirLLMBaseModel

`AirLLMBaseModel` is the foundational class that implements the core logic for layer-wise model loading and inference. It inherits from `GenerationMixin` to provide text generation capabilities compatible with the Hugging Face Transformers API [airllm/airllm/airllm_base.py:46]().

Key attributes and parameters:
- `model_local_path_or_repo_id`: Path to local model or Hugging Face repo ID [airllm/airllm/airllm_base.py:67]().
- `device`: Device for running inference (default: "cuda:0") [airllm/airllm/airllm_base.py:114]().
- `dtype`: Data type for model weights (default: `torch.float16`) [airllm/airllm/airllm_base.py:117]().
- `max_seq_len`: Maximum sequence length (default: 512) [airllm/airllm/airllm_base.py:145]().
- `layer_shards_saving_path`: Path to save/load sharded model files [airllm/airllm/airllm_base.py:108]().
- `compression`: Optional '4bit' or '8bit' compression [airllm/airllm/airllm_base.py:100]().
- `prefetching`: Whether to enable prefetching optimization [airllm/airllm/airllm_base.py:150]().

Sources: [airllm/airllm/airllm_base.py:46-155]()

## Memory Optimization Techniques

AirLLM employs several key techniques to dramatically reduce memory usage:

### Layer Sharding

Instead of loading the entire model into GPU memory at once, AirLLM splits models into individual layers that are loaded into memory only when needed for computation. For details, see [Layer Sharding](#2.2).

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AutoModel as "AutoModel"
    participant BaseModel as "AirLLMBaseModel"
    participant Utils as "utils.py"
    participant GPU as "GPU Memory"
    
    User->>AutoModel: from_pretrained()
    AutoModel->>BaseModel: __init__()
    BaseModel->>Utils: find_or_create_local_splitted_path()
    Note over Utils: Models are stored as layer-wise shards
    
    User->>BaseModel: forward()
    loop For each layer in self.layer_names
        BaseModel->>Utils: load_layer()
        Utils->>GPU: set_module_tensor_to_device()
        GPU->>GPU: Process inputs through layer
        Note over GPU: clean_memory() after layer
    end
    BaseModel->>User: Return final output
```

Sources: [airllm/airllm/airllm_base.py:108-143](), [airllm/airllm/airllm_base.py:396-643]()

### Layer Prefetching

To overlap I/O and computation, AirLLM prefetches the next layer while the current layer is being processed. This optimization is implemented using a `ThreadPoolExecutor` [airllm/airllm/airllm_base.py:6]() to load layers asynchronously.

```mermaid
sequenceDiagram
    participant Model as "AirLLMBaseModel"
    participant Executor as "ThreadPoolExecutor"
    participant Utils as "utils.load_layer"
    participant GPU as "GPU Memory"
    
    Model->>Executor: Submit load_layer(layer_i)
    
    loop For each layer i
        Executor-->>Model: Return layer_i state_dict
        Model->>GPU: Move layer_i to device
        Model->>Executor: Submit load_layer(layer_i+1)
        GPU->>GPU: Process inputs through layer_i
        Note over GPU: Free layer_i from memory
        Note over Model, Executor: Layer i+1 loads while layer i processes
    end
```

Sources: [airllm/airllm/airllm_base.py:446-487]()

### Model Compression

For further memory reduction, AirLLM supports optional 4-bit and 8-bit quantization via `bitsandbytes` [airllm/airllm/airllm_base.py:24](), which can reduce memory usage by 4x or 2x respectively. For details, see [Model Compression](#2.3).

```mermaid
flowchart TD
    ModelLoad["Loading Layer State Dict"] --> Check{"self.compression\nenabled?"}
    Check -->|"No"| NormalLoad["Load as fp16/fp32"]
    Check -->|"Yes"| DetectQuantizer["Check for self.hf_quantizer"]
    DetectQuantizer --> QuantizerExists{"quantizer\nexists?"}
    QuantizerExists -->|"Yes"| UseHfQuantizer["Use AutoHfQuantizer\ncreate_quantized_param()"]
    QuantizerExists -->|"No"| UseBitsAndBytes["Use bitsandbytes\nfor 4bit/8bit"]
    UseHfQuantizer --> ReducedMem["Reduced Memory Usage"]
    UseBitsAndBytes --> ReducedMem
    NormalLoad --> StandardMem["Standard Memory Usage"]
```

Sources: [airllm/airllm/airllm_base.py:95-100](), [airllm/airllm/airllm_base.py:304-323]()

## Inference Flow

The core inference flow in AirLLM is implemented in the `forward` method of `AirLLMBaseModel` [airllm/airllm/airllm_base.py:396](). This method processes inputs through each layer sequentially, managing memory by loading and unloading layers as needed.

### Forward Pass Algorithm

1. Clean memory and initialize the model [airllm/airllm/airllm_base.py:406]().
2. Move input tensors to the target device [airllm/airllm/airllm_base.py:414]().
3. Create attention masks and position IDs [airllm/airllm/airllm_base.py:421]().
4. Initialize KV cache if using cached generation [airllm/airllm/airllm_base.py:431]().
5. For each layer in `self.layer_names`:
   - Load layer weights into memory via `load_layer` [airllm/airllm/airllm_base.py:461]().
   - Process input through the layer [airllm/airllm/airllm_base.py:530]().
   - Update input with the layer output.
   - Unload the layer from memory after processing via `clean_memory` [airllm/airllm/airllm_base.py:633]().
6. Return the final output logits and cache [airllm/airllm/airllm_base.py:643]().

Sources: [airllm/airllm/airllm_base.py:396-643]()

## Platform-Specific Optimizations

AirLLM detects the operating system and uses platform-specific optimizations:

- On macOS, it uses the MLX backend (`AirLLMLlamaMlx`) optimized for Apple Silicon [airllm/airllm/auto_model.py:51]().
- On other platforms, it uses PyTorch-based implementations specific to each model architecture.

This detection happens in the `from_pretrained` method of `AutoModel` [airllm/airllm/auto_model.py:48]().

Sources: [airllm/airllm/auto_model.py:5-56](), [airllm/airllm/__init__.py:1-24]()

## Profiling Support

AirLLM includes built-in profiling capabilities through the `LayeredProfiler` class [airllm/airllm/profiler.py:5](), which can be enabled by setting `profiling_mode=True` when initializing a model. This helps users understand performance bottlenecks in their specific hardware setup.

The profiler tracks various timing metrics including:
- Layer loading time from disk [airllm/airllm/airllm_base.py:89]().
- GPU weight loading time [airllm/airllm/airllm_base.py:90]().
- Compression overhead time [airllm/airllm/airllm_base.py:91]().

Sources: [airllm/airllm/profiler.py:1-32](), [airllm/airllm/airllm_base.py:85-91]()

## Integration with Transformers API

AirLLM is designed to be compatible with the Hugging Face Transformers API, implementing the necessary methods to work with the generation pipeline:

- `prepare_inputs_for_generation`: Prepares inputs for text generation [airllm/airllm/airllm_base.py:325]().
- `can_generate`: Indicates model can generate text [airllm/airllm/airllm_base.py:368]().
- `GenerationMixin` inheritance for text generation capabilities [airllm/airllm/airllm_base.py:46]().

Sources: [airllm/airllm/airllm_base.py:46-368]()

---

