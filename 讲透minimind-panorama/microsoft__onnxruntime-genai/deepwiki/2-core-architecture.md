<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 2 Core Architecture · fetched 2026-11-26 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.cpp](src/config.cpp)
- [src/config.h](src/config.h)
- [src/models/model.cpp](src/models/model.cpp)
- [src/models/model.h](src/models/model.h)
- [src/models/onnxruntime_api.h](src/models/onnxruntime_api.h)
- [src/models/onnxruntime_inline.h](src/models/onnxruntime_inline.h)

</details>



This page describes the high-level architecture of the ONNX Runtime GenAI system, explaining the core components and their interactions. For details about specific implementations of model types, see [Model Types](#2.4). For build instructions, see [Build System](#3).

## Overview of the Architecture

ONNX Runtime GenAI is designed with a layered architecture optimized for efficient large language model inference. The system provides a C++ implementation at its core with C API bindings that enable language-specific interfaces for Python, C#, and other languages.

```mermaid
graph TD
    subgraph "Core_Components"
        config["Config"] --> model["Model"]
        model --> state["State"]
        model --> tokenizer["Tokenizer"]
        model --> multimodal["MultiModalProcessor"]
        
        generatorParams["GeneratorParams"] --> generator["Generator"]
        model --> generator
        
        generator --> search["Search"]
        search --> greedy["GreedySearch_Cpu"]
        search --> beam["BeamSearch_Cpu"]
        
        state --> inputIds["DefaultInputIDs"]
        state --> posInputs["PositionInputs"]
        state --> kvCache["KeyValueCache"]
        state --> logits["Logits"]
    end
    
    subgraph "Device_Abstraction"
        deviceInterface["DeviceInterface"]
        deviceInterface --> cpuDevice["CPU"]
        deviceInterface --> cudaDevice["CUDA"]
        deviceInterface --> dmlDevice["DirectML"]
        deviceInterface --> webgpuDevice["WebGPU"]
        deviceInterface --> qnnDevice["QNN"]
        deviceInterface --> openvinoDevice["OpenVINO"]
    end
    
    subgraph "API_Layer"
        generator --> capi["C_API"]
        capi --> pythonBinding["Python"]
        capi --> csharpBinding["C#"]
    end
    
    config --> deviceInterface
    search --> deviceInterface
    state --> deviceInterface
```

Sources:
- [src/models/model.h:131-136]()
- [src/models/model.h:153-178]()
- [src/models/model.cpp:26-46]()
- [src/config.h:16-18]()
- [src/config.cpp:1-157]()
- [src/models/onnxruntime_api.h:143-149]()
- [src/models/onnxruntime_inline.h:134-141]()

## Execution Flow

The following diagram illustrates the typical flow of text generation, bridging high-level concepts to specific code entities.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant M as "Model"
    participant T as "Tokenizer"
    participant GP as "GeneratorParams"
    participant G as "Generator"
    participant S as "Search"
    participant St as "State"
    participant KV as "CombinedKeyValueCache"
    
    App->>M: CreateModel(config_path)
    App->>T: CreateTokenizer()
    App->>GP: GeneratorParams(model)
    App->>GP: SetSearchOption()
    App->>G: Generator(model, params)
    
    App->>T: tokens = Encode(prompt)
    App->>G: AppendTokens(tokens)
    G->>S: AppendNextTokensToSequences()
    S->>St: Update input_ids and positions
    
    loop Until Generator.IsDone()
        App->>G: GenerateNextToken()
        G->>St: Run(total_length, next_tokens)
        St->>KV: Update(beam_indices, total_length)
        St->>M: Run(session)
        M-->>St: outputs_ (logits)
        St-->>G: GetLogits()
        G->>S: SetLogits(logits)
        G->>S: SelectTop()
        S-->>G: next_tokens
    end
    
    App->>G: GetSequence(index)
    G-->>App: TokenSequences
    App->>T: Decode(tokens)
    T-->>App: string
```

Sources:
- [src/models/model.cpp:84-181]()
- [src/models/model.h:25-29]()

## Core Components

### Configuration System
The configuration system manages model and generation parameters via `genai_config.json`. For details, see [Configuration System](#2.2).
- **`Config`**: Loads model types, tokenizer directories, and default search parameters [src/config.h:16-18](). It also handles JSON overlay mechanisms and path resolution for model packages [src/config.h:112-120]().
- **`SessionOptions`**: Maps configuration to `OrtSessionOptions` [src/config.cpp:72-86]().

Sources:
- [src/config.h:16-18]()
- [src/config.h:112-120]()
- [src/config.cpp:72-86]()

### Model and State Management
The `Model` class is the central component that manages ONNX sessions and creates execution states. For details, see [Model and State Management](#2.1).
- **`Model`**: Abstract base class for different architectures (LLaMA, Phi, GPT) [src/models/model.h:131-136](). It manages the ONNX Runtime sessions and shared initializers [src/models/model.h:149-152]().
- **`State`**: Manages the IO binding and session execution for a single generation run [src/models/model.h:27-73](). It handles input/output tensors, run options, and graph capture [src/models/model.cpp:84-181]().
- **`SessionInfo`**: Introspects the ONNX model to determine input/output types and shapes [src/models/model.h:108-129]().

Sources:
- [src/models/model.h:27-73]()
- [src/models/model.h:108-129]()
- [src/models/model.h:131-136]()
- [src/models/model.h:149-152]()
- [src/models/model.cpp:84-181]()

### Generator System
The `Generator` class coordinates the iterative generation process.
- **`Generator`**: Orchestrates `State` and `Search` [src/generator/generators.h]().
- **`GeneratorParams`**: Holds runtime settings like `max_length`, `top_k`, and `batch_size` [src/generator/generators.h]().

Sources:
- [src/generator/generators.h]()

### Search Algorithms
The `Search` classes implement token selection strategies. For details, see [Search Algorithms](#2.3).
- **`GreedySearch_Cpu`**: Implements greedy token selection and sampling (Top-K/Top-P) [src/search.h]().
- **`BeamSearch_Cpu`**: Implements beam search using a `BeamSearchScorer` [src/search.h]().

Sources:
- [src/search.h]()

### KV Cache and Tensor State
Efficient inference relies on managing the Key-Value cache across iterations. For details, see [KV Cache and Tensor State](#2.5).
- **`DefaultKeyValueCache`**: Standard KV cache management [src/models/kv_cache.h]().
- **`CombinedKeyValueCache`**: Optimized for models with combined KV tensors [src/models/kv_cache.h]().
- **`Logits`**: Manages slicing and casting of model output logits [src/models/logits.h]().

Sources:
- [src/models/kv_cache.h]()
- [src/models/logits.h]()

### Multi-Modal Processing
For vision and audio models, the `MultiModalProcessor` handles non-text inputs. For details, see [Multi-Modal Processing](#2.6).
- **`MultiModalProcessor`**: Coordinates image/audio processors and tokenizers [src/models/model.h:137-139]().

Sources:
- [src/models/model.h:137-139]()

### Engine and Batch Scheduling
The `Engine` subsystem handles concurrent requests and dynamic batching. For details, see [Engine and Batch Scheduling](#2.7).
- **`Engine`**: High-level interface for request scheduling and execution [src/engine/engine.h]().

Sources:
- [src/engine/engine.h]()

## Device Abstraction

The system supports multiple hardware backends through the `DeviceInterface`. The `Model` class holds pointers to `DeviceInterface` instances for managing device-specific operations [src/models/model.h:153-155]().

| Device Type | Implementation Reference |
|---|---|
| **CPU** | Default |
| **CUDA** | [src/ep/cuda/interface.h]() |
| **DirectML** | [src/ep/dml/interface.h]() |
| **QNN** | [src/ep/qnn/interface.h]() |
| **OpenVINO** | [src/ep/openvino/interface.h]() |
| **WebGPU** | [src/ep/webgpu/interface.h]() |
| **RyzenAI** | [src/ep/ryzenai/interface.h]() |

Sources:
- [src/models/model.h:153-155]()
- [src/models/model.cpp:42-45]()

## Summary

The ONNX Runtime GenAI architecture is a high-performance framework that bridges the gap between raw ONNX models and generative AI applications. By abstracting model state, search logic, and device-specific optimizations, it provides a consistent API for state-of-the-art LLM inference across platforms.

---

