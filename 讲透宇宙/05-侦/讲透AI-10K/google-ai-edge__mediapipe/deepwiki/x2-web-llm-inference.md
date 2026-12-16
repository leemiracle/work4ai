<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · extra page Web LLM Inference · fetched 2026-11-19 -->

# Web LLM Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/gpu/webgpu/BUILD](mediapipe/gpu/webgpu/BUILD)
- [mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc](mediapipe/gpu/webgpu/image_to_tensor_converter_webgpu_texture.cc)
- [mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc](mediapipe/gpu/webgpu/tensor_webgpu_texture_view.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.cc](mediapipe/gpu/webgpu/webgpu_device_registration.cc)
- [mediapipe/gpu/webgpu/webgpu_device_registration.h](mediapipe/gpu/webgpu/webgpu_device_registration.h)
- [mediapipe/gpu/webgpu/webgpu_service.cc](mediapipe/gpu/webgpu/webgpu_service.cc)
- [mediapipe/gpu/webgpu/webgpu_service.h](mediapipe/gpu/webgpu/webgpu_service.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.cc](mediapipe/gpu/webgpu/webgpu_shader_calculator.cc)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.h](mediapipe/gpu/webgpu/webgpu_shader_calculator.h)
- [mediapipe/gpu/webgpu/webgpu_shader_calculator.proto](mediapipe/gpu/webgpu/webgpu_shader_calculator.proto)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.cc](mediapipe/gpu/webgpu/webgpu_texture_buffer.cc)
- [mediapipe/gpu/webgpu/webgpu_texture_buffer.h](mediapipe/gpu/webgpu/webgpu_texture_buffer.h)
- [mediapipe/gpu/webgpu/webgpu_texture_view.h](mediapipe/gpu/webgpu/webgpu_texture_view.h)
- [mediapipe/gpu/webgpu/webgpu_utils.cc](mediapipe/gpu/webgpu/webgpu_utils.cc)
- [mediapipe/gpu/webgpu/webgpu_utils.h](mediapipe/gpu/webgpu/webgpu_utils.h)
- [mediapipe/tasks/web/core/task_runner_options.d.ts](mediapipe/tasks/web/core/task_runner_options.d.ts)
- [mediapipe/tasks/web/core/task_runner_test_utils.ts](mediapipe/tasks/web/core/task_runner_test_utils.ts)
- [mediapipe/tasks/web/genai/index.ts](mediapipe/tasks/web/genai/index.ts)
- [mediapipe/tasks/web/genai/llm_inference/BUILD](mediapipe/tasks/web/genai/llm_inference/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts)
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts](mediapipe/tasks/web/genai/llm_inference/llm_inference_test.ts)
- [mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts](mediapipe/tasks/web/genai/llm_inference/model_loading_utils.ts)
- [mediapipe/tasks/web/genai/llm_inference/proto/BUILD](mediapipe/tasks/web/genai/llm_inference/proto/BUILD)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_gpu_calculator.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/llm_params.proto)
- [mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto](mediapipe/tasks/web/genai/llm_inference/proto/transformer_params.proto)
- [mediapipe/web/graph_runner/BUILD](mediapipe/web/graph_runner/BUILD)
- [mediapipe/web/graph_runner/graph_runner.ts](mediapipe/web/graph_runner/graph_runner.ts)
- [mediapipe/web/graph_runner/graph_runner_api.d.ts](mediapipe/web/graph_runner/graph_runner_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_factory_api.d.ts](mediapipe/web/graph_runner/graph_runner_factory_api.d.ts)
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts](mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts)
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts](mediapipe/web/graph_runner/graph_runner_streaming_reader.ts)
- [mediapipe/web/graph_runner/listener_types.d.ts](mediapipe/web/graph_runner/listener_types.d.ts)
- [mediapipe/web/graph_runner/platform_utils.test.ts](mediapipe/web/graph_runner/platform_utils.test.ts)
- [mediapipe/web/graph_runner/platform_utils.ts](mediapipe/web/graph_runner/platform_utils.ts)
- [mediapipe/web/graph_runner/run_script_helper.ts.template](mediapipe/web/graph_runner/run_script_helper.ts.template)
- [mediapipe/web/graph_runner/wasm_module.d.ts](mediapipe/web/graph_runner/wasm_module.d.ts)

</details>



## Purpose and Scope

This document details the Web LLM Inference implementation in MediaPipe (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:1-187]()`), enabling Large Language Models (LLMs) to execute directly inside web browsers leveraging WebAssembly (Wasm) and WebGPU. It covers the core `LlmInference` class, `StreamingReader` model loading utility, model format detection, WebGPU resource configuration, and multi-modal support for text, vision, and audio.

---

## Architecture Overview

Web LLM Inference combines the MediaPipe framework with specialized browser execution components:
- **WebAssembly**: Manages cross-platform native bindings (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:118-159]()`).
- **WebGPU**: Accelerates tensor computations via hardware-backed GPU contexts (`[mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:25-39]()`).
- **StreamingReader**: Provides memory-efficient incremental streaming of model weights directly into the WASM heap (`[mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()`).
- **Multi-modal Support**: Handles text, images, and audio prompts (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:18-87]()`).

### Bridging Conceptual Blocks to Code Entities

```mermaid
flowchart TD
    subgraph "Application_Layer"
        App["Web Application"]
    end
    
    subgraph "MediaPipe_Tasks_Layer"
        LlmInference["LlmInference Class\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
    end
    
    subgraph "Core_Implementation_Layer"
        LlmGraphRunner["LlmGraphRunner\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
        TaskRunner["TaskRunner\n(tasks/web/core/task_runner.ts)"]
        WebGpuSupport["SupportWebGpu Mixin\n(web/graph_runner/graph_runner_webgpu.ts)"]
        StreamingReader["SupportStreamingReader Mixin\n(web/graph_runner/graph_runner_streaming_reader.ts)"]
        WasmFileReference["SupportWasmFileReference Mixin\n(web/graph_runner/graph_runner_wasm_file_reference.ts)"]
    end
    
    subgraph "Execution_and_Model_Resources_Layer"
        WebGpuDevice["GPUDevice (WebGPU API)"]
        ModelLoader["StreamingReader\n(web/graph_runner/graph_runner_streaming_reader.ts)"]
        Tokenizer["TokenizerCalculator\n(proto/tokenizer_calculator_pb.ts)"]
        InferenceModule["WasmLlmInferenceModule\n(web/graph_runner/graph_runner_llm_inference_lib.ts)"]
        Detokenizer["DetokenizerCalculator\n(proto/detokenizer_calculator_pb.ts)"]
    end

    App -->|"invokes"| LlmInference
    LlmInference -->|extends| TaskRunner
    LlmInference -->|has-a| LlmGraphRunner
    LlmGraphRunner -->|inherits mixins| WebGpuSupport
    WebGpuSupport --> StreamingReader
    StreamingReader --> WasmFileReference
    LlmGraphRunner -->|manages| WebGpuDevice
    LlmGraphRunner -->|loads via| ModelLoader
    LlmInference -->|interfaces| Tokenizer
    InferenceModule -->|generates tokens| Detokenizer
    Detokenizer -->|results| LlmInference
    LlmInference -->|return output| App
```

*This diagram maps high-level conceptual subsystems to specific files and classes within the MediaPipe codebase.*

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:85-95]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:168-169]()  
- [mediapipe/tasks/web/core/task_runner.ts:90-112]()

---

## Class Hierarchy and Data Flow

The architecture composes TypeScript mixins over base graph runners (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:90-95]()`) to modularly extend capability.

```mermaid
classDiagram
    class TaskRunner {
        +createInstance()
        +setOptions()
        +applyOptions()
    }
    
    class CachedGraphRunner {
    }
    
    class SupportWasmFileReference {
        +addWasmFileReferenceToStream()
    }
    
    class SupportStreamingReader {
        +loadFromReader()
    }
    
    class SupportWebGpu {
        +requestWebGpuDevice()
        +initializeForWebGpu()
    }
    
    class SupportLlmInference {
        +createLlmInferenceEngine()
        +generateResponse()
    }
    
    class LlmGraphRunner {
    }
    
    class LlmInference {
        +createFromOptions()
        +createWebGpuDevice()
        +generateResponse()
        +generateResponses()
        +sizeInTokens()
    }

    TaskRunner <|-- LlmInference
    CachedGraphRunner <|-- SupportWasmFileReference
    SupportWasmFileReference <|-- SupportStreamingReader
    SupportStreamingReader <|-- SupportWebGpu
    SupportWebGpu <|-- SupportLlmInference
    SupportLlmInference <|-- LlmGraphRunner
    LlmInference *-- LlmGraphRunner
```

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:85-95]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:168-180]()  
- [mediapipe/tasks/web/core/task_runner.ts:90-112]()

---

## Implementation Details

### LlmInference Class

The `LlmInference` class (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()`) exposes the public API for LLM inference. It manages `LlmInferenceGraphOptions` (`[mediapipe/tasks/web/genai/llm_inference/proto/llm_inference_graph_options.proto:26-57]()`) and `SamplerParameters`.

- **Model Formats**: Detects model structures (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:57-62]()`) for raw `.llm` or converted `.task` files.
- **StreamingReader**: Feeds model binary chunks directly into the WASM runtime memory (`[mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()`).
- **WebGPU Buffer Limits**: Recommends `524,550,144` bytes for maximum storage buffer bindings to support models like Gemma 2B or Falcon with int8 quantization (`[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:116-120]()`).

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:49-116]()

---

### StreamingReader for Model Loading

Large models are ingested via `ReadableStreamDefaultReader` (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:205-211]()`), writing directly into WASM heap buffers without duplicating the entire payload in JavaScript memory space.

Sources:  
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts:20-50]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:200-220]()

---

### Multi-Modal Support

Prompts support mixing text, images, and audio (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:59-66]()`). Each image is budgeted at approximately 260 tokens (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:16]()`). Type guards `instanceOfImage()` and `instanceOfAudio()` validate payload structures at runtime (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:28-46]()`).

```typescript
export type PromptPart = string | Image | Audio;
export type Prompt = PromptPart | PromptPart[];
```

Sources:  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:18-66]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-190]()

---

## API Reference

### LlmInference Methods and Options

| Method / Option | Description |
| --- | --- |
| `createFromOptions(wasmFileset, options)` | Asynchronously initializes the inference task. |
| `generateResponse(prompt, listener)` | Generates a single text response with optional streaming callback tokens. |
| `generateResponses(prompt, numResponses, listener)` | Generates multiple candidate responses in parallel. |
| `sizeInTokens(text)` | Computes token count via the embedded tokenizer (`[mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:122]()`). |
| `createWebGpuDevice()` | Requests a performance-optimized `GPUDevice` instance (`[mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:25-31]()`). |

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-187]()  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference_options.d.ts:44-116]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts:118-159]()

---

## Summary of Data Flow for LLM Inference on Web

```mermaid
sequenceDiagram
    participant App as "Web Application"
    participant LlmInference as "LlmInference (JS API)"
    participant LlmGraphRunner as "LlmGraphRunner (Graph Runner)"
    participant StreamingReader as "StreamingReader (Model Loader)"
    participant WasmModule as "WasmLlmInferenceModule"
    participant Tokenizer as "Tokenizer Calculator"
    participant Detokenizer as "Detokenizer Calculator"
    participant WebGPU as "GPUDevice (WebGPU API)"

    App->>LlmInference: "createFromOptions(wasmFileset, options)"
    LlmInference->>LlmGraphRunner: "initialize and load model"
    LlmGraphRunner->>StreamingReader: "stream model from network/file"
    StreamingReader->>WasmModule: "write model bytes in WASM heap"
    LlmInference->>LlmInference: "configure sampler and params"

    App->>LlmInference: "generateResponse(prompt)"
    LlmInference->>Tokenizer: "tokenize input text and modalities"
    LlmInference->>WasmModule: "run inference with tokens (uses WebGPU)"
    WasmModule-->>Detokenizer: "generate text tokens"
    Detokenizer-->>LlmInference: "detokenized string output"
    LlmInference-->>App: "return generated text response"
```

Sources:  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]()  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts]()  
- [mediapipe/web/graph_runner/graph_runner_streaming_reader.ts]()

---

