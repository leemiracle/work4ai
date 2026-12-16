<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/calculators/tensor/BUILD](mediapipe/calculators/tensor/BUILD)
- [mediapipe/calculators/tensor/inference_calculator.cc](mediapipe/calculators/tensor/inference_calculator.cc)
- [mediapipe/calculators/tensor/inference_calculator.h](mediapipe/calculators/tensor/inference_calculator.h)
- [mediapipe/calculators/tensor/inference_calculator.proto](mediapipe/calculators/tensor/inference_calculator.proto)
- [mediapipe/calculators/tensor/inference_calculator_cpu.cc](mediapipe/calculators/tensor/inference_calculator_cpu.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl.cc](mediapipe/calculators/tensor/inference_calculator_gl.cc)
- [mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc](mediapipe/calculators/tensor/inference_calculator_gl_advanced.cc)
- [mediapipe/calculators/tensor/inference_calculator_litert.cc](mediapipe/calculators/tensor/inference_calculator_litert.cc)
- [mediapipe/calculators/tensor/inference_calculator_metal.cc](mediapipe/calculators/tensor/inference_calculator_metal.cc)
- [mediapipe/calculators/tensor/inference_calculator_test.cc](mediapipe/calculators/tensor/inference_calculator_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.cc](mediapipe/calculators/tensor/inference_calculator_utils.cc)
- [mediapipe/calculators/tensor/inference_calculator_utils.h](mediapipe/calculators/tensor/inference_calculator_utils.h)
- [mediapipe/calculators/tensor/inference_calculator_utils_test.cc](mediapipe/calculators/tensor/inference_calculator_utils_test.cc)
- [mediapipe/calculators/tensor/inference_calculator_xnnpack.cc](mediapipe/calculators/tensor/inference_calculator_xnnpack.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.cc)
- [mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h](mediapipe/calculators/tensor/inference_interpreter_delegate_runner.h)
- [mediapipe/calculators/tensor/inference_runner.h](mediapipe/calculators/tensor/inference_runner.h)
- [mediapipe/calculators/tensor/inference_runner_litert.cc](mediapipe/calculators/tensor/inference_runner_litert.cc)
- [mediapipe/calculators/tensor/inference_runner_litert.h](mediapipe/calculators/tensor/inference_runner_litert.h)
- [mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc](mediapipe/calculators/tensor/text_to_tensor_calculator_test.cc)
- [mediapipe/calculators/tensor/tflite_delegate_ptr.h](mediapipe/calculators/tensor/tflite_delegate_ptr.h)
- [mediapipe/framework/BUILD](mediapipe/framework/BUILD)
- [mediapipe/framework/calculator_base_test.cc](mediapipe/framework/calculator_base_test.cc)
- [mediapipe/framework/calculator_context_manager.cc](mediapipe/framework/calculator_context_manager.cc)
- [mediapipe/framework/calculator_contract.cc](mediapipe/framework/calculator_contract.cc)
- [mediapipe/framework/calculator_graph.cc](mediapipe/framework/calculator_graph.cc)
- [mediapipe/framework/calculator_graph.h](mediapipe/framework/calculator_graph.h)
- [mediapipe/framework/calculator_graph_bounds_test.cc](mediapipe/framework/calculator_graph_bounds_test.cc)
- [mediapipe/framework/calculator_graph_error_callback_test.cc](mediapipe/framework/calculator_graph_error_callback_test.cc)
- [mediapipe/framework/calculator_graph_event_loop_test.cc](mediapipe/framework/calculator_graph_event_loop_test.cc)
- [mediapipe/framework/calculator_graph_side_packet_test.cc](mediapipe/framework/calculator_graph_side_packet_test.cc)
- [mediapipe/framework/calculator_graph_test.cc](mediapipe/framework/calculator_graph_test.cc)
- [mediapipe/framework/calculator_node.cc](mediapipe/framework/calculator_node.cc)
- [mediapipe/framework/calculator_node.h](mediapipe/framework/calculator_node.h)
- [mediapipe/framework/calculator_parallel_execution_test.cc](mediapipe/framework/calculator_parallel_execution_test.cc)
- [mediapipe/framework/calculator_runner.cc](mediapipe/framework/calculator_runner.cc)
- [mediapipe/framework/calculator_runner_test.cc](mediapipe/framework/calculator_runner_test.cc)
- [mediapipe/framework/counter_factory.cc](mediapipe/framework/counter_factory.cc)
- [mediapipe/framework/formats/BUILD](mediapipe/framework/formats/BUILD)
- [mediapipe/framework/formats/ahwb_gpu_releaser.cc](mediapipe/framework/formats/ahwb_gpu_releaser.cc)
- [mediapipe/framework/formats/ahwb_gpu_releaser.h](mediapipe/framework/formats/ahwb_gpu_releaser.h)
- [mediapipe/framework/formats/hardware_buffer.h](mediapipe/framework/formats/hardware_buffer.h)
- [mediapipe/framework/formats/hardware_buffer_android.cc](mediapipe/framework/formats/hardware_buffer_android.cc)
- [mediapipe/framework/formats/tensor.cc](mediapipe/framework/formats/tensor.cc)
- [mediapipe/framework/formats/tensor.h](mediapipe/framework/formats/tensor.h)
- [mediapipe/framework/formats/tensor_ahwb.cc](mediapipe/framework/formats/tensor_ahwb.cc)
- [mediapipe/framework/formats/tensor_ahwb_gpu_test.cc](mediapipe/framework/formats/tensor_ahwb_gpu_test.cc)
- [mediapipe/framework/formats/tensor_ahwb_test.cc](mediapipe/framework/formats/tensor_ahwb_test.cc)
- [mediapipe/framework/formats/tensor_test.cc](mediapipe/framework/formats/tensor_test.cc)
- [mediapipe/framework/memory_manager.h](mediapipe/framework/memory_manager.h)
- [mediapipe/framework/subgraph_test.cc](mediapipe/framework/subgraph_test.cc)
- [mediapipe/framework/tool/subgraph_expansion.cc](mediapipe/framework/tool/subgraph_expansion.cc)
- [mediapipe/framework/tool/subgraph_expansion_test.cc](mediapipe/framework/tool/subgraph_expansion_test.cc)
- [mediapipe/framework/validated_graph_config.cc](mediapipe/framework/validated_graph_config.cc)
- [mediapipe/framework/validated_graph_config.h](mediapipe/framework/validated_graph_config.h)
- [mediapipe/framework/validated_graph_config_test.cc](mediapipe/framework/validated_graph_config_test.cc)
- [mediapipe/gpu/BUILD](mediapipe/gpu/BUILD)
- [mediapipe/gpu/gl_context.cc](mediapipe/gpu/gl_context.cc)
- [mediapipe/gpu/gl_context.h](mediapipe/gpu/gl_context.h)
- [mediapipe/gpu/gl_context_eagl.cc](mediapipe/gpu/gl_context_eagl.cc)
- [mediapipe/gpu/gl_context_egl.cc](mediapipe/gpu/gl_context_egl.cc)
- [mediapipe/gpu/gl_context_nsgl.cc](mediapipe/gpu/gl_context_nsgl.cc)
- [mediapipe/gpu/gl_context_webgl.cc](mediapipe/gpu/gl_context_webgl.cc)
- [mediapipe/gpu/gpu_service.cc](mediapipe/gpu/gpu_service.cc)
- [mediapipe/gpu/gpu_shared_data_internal.cc](mediapipe/gpu/gpu_shared_data_internal.cc)
- [mediapipe/gpu/gpu_shared_data_internal.h](mediapipe/gpu/gpu_shared_data_internal.h)
- [mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc](mediapipe/tasks/cc/audio/utils/audio_tensor_specs_test.cc)
- [mediapipe/util/packet_test_util.h](mediapipe/util/packet_test_util.h)

</details>



This glossary provides definitions and details for key terms, jargon, abbreviations, and domain concepts specific to the MediaPipe codebase. It is intended to help onboarding engineers quickly understand important components of the system, their roles, interactions, and code locations for further exploration.

---

## Calculator

**Definition:**  
A Calculator is the fundamental processing unit in a MediaPipe graph. It performs a specific computation or transformation on the data packets it receives on its input streams and emits results on output streams.

**Details:**  
- Implements the `CalculatorBase` interface defined in [mediapipe/framework/calculator_base.h:187-201]().  
- Has a lifecycle with key methods: `GetContract()`, `Open()`, `Process()`, and `Close()`.  
- Registered to the framework for dynamic creation via registration macros defined in [mediapipe/framework/deps/registration.h]().  
- Can be composed into subgraphs for modularity and code reuse [mediapipe/framework/calculator.proto:72-85]().

**Key Files:**  
- [mediapipe/framework/calculator_base.h:187-201]() (CalculatorBase interface)  
- [mediapipe/framework/calculator_base.cc:36]() (base behavior)  
- [mediapipe/framework/calculator_graph.cc:99-110]() (scheduling logic for calculators)  
- Examples: [mediapipe/calculators/tensor/inference_calculator.cc]() (primary ML inference calculator)

**Sources:**  
[mediapipe/framework/calculator_base.h:187-201](), [mediapipe/framework/calculator_base.cc:36](), [mediapipe/framework/calculator.proto:72-85]()

---

## CalculatorGraph

**Definition:**  
The `CalculatorGraph` is the graph execution engine responsible for orchestrating the flow of data packets through calculators.

**Details:**  
- Loads and initializes a graph from a `CalculatorGraphConfig` protobuf [mediapipe/framework/calculator_graph.cc:173-177]().  
- Manages graph execution lifecycle, scheduling calculators, managing timestamps, and stream boundaries [mediapipe/framework/calculator_graph.cc:99-132]().  
- Handles asynchronous execution with a scheduler and thread pool executors [mediapipe/framework/calculator_graph.cc:62-66]().  
- Supports service management within the graph, including adopting services from parent graphs [mediapipe/framework/calculator_graph.cc:137-171]().

**Key Classes and Functions:**  
- `CalculatorGraph` class in [mediapipe/framework/calculator_graph.h]() and [mediapipe/framework/calculator_graph.cc:134-182]().  
- `ScheduleAllOpenableNodes()` schedules calculators ready for initialization [mediapipe/framework/calculator_graph.cc:99-110]().  
- Uses `Scheduler` class internally to manage node execution order [mediapipe/framework/calculator_graph.cc:62-62]().

**Sources:**  
[mediapipe/framework/calculator_graph.cc:62-182](), [mediapipe/framework/calculator_graph.h]()

---

## Packet

**Definition:**  
A Packet is the opaque container that holds a unit of data flowing through the edges of a MediaPipe graph between calculators.

**Details:**  
- Typed container that encapsulates data types with timestamping for synchronization [mediapipe/framework/packet.h]().  
- API2 provides a modern, type-safe `Packet` interface [mediapipe/framework/api2/packet.h]().  
- Packets are immutable after creation and passed by value/reference.  
- Manages resource lifetime via reference counting.

**Key Files:**  
- [mediapipe/framework/packet.h]() (core packet class)  
- [mediapipe/framework/api2/packet.h]() (modern API2 packet interface)

**Sources:**  
[mediapipe/framework/packet.h](), [mediapipe/framework/api2/packet.h]()

---

## Tensor

**Definition:**  
`Tensor` is a multi-dimensional data container used typically to represent numerical data for ML models.

**Details:**  
- Supports multiple backend storage types: CPU memory, OpenGL buffer, Metal buffer, WebGPU buffer, and Android Hardware Buffer (AHWB) [mediapipe/framework/formats/tensor.h:82-105]().  
- Provides synchronized view abstractions: CPU read/write, GPU buffer views [mediapipe/framework/formats/tensor.h:195-205]().  
- Supports quantized types with `zero_point` and `scale` for TFLite models [mediapipe/framework/formats/tensor.h:155-161]().  
- Implemented to be thread-safe with locking for view acquisition/release [mediapipe/framework/formats/tensor.h:108-118]().

**Key Classes:**  
- `mediapipe::Tensor` class in [mediapipe/framework/formats/tensor.h:107-180]() and [mediapipe/framework/formats/tensor.cc:15-50]().  
- `Tensor::ElementType` represents types like `kFloat32`, `kInt32`, `kUInt8` [mediapipe/framework/formats/tensor.h:122-132]().  
- `Tensor::Shape` represents dimensions [mediapipe/framework/formats/tensor.h:136-152]().  

**Diagram: Tensor View Acquisition and Backend Flow**  
```mermaid
flowchart TB
    subgraph "Tensor"
        TensorObj["Tensor Instance"]
    end

    subgraph "Backend Storage"
        CPU["CPU Memory (Aligned Malloc)"]
        OpenGL["OpenGL SSBO / Texture"]
        Metal["Metal MTLBuffer"]
        WebGPU["WebGPU Buffer"]
        AHWB["Android Hardware Buffer (AHWB)"]
    end

    subgraph "Tensor Views"
        CpuView["CpuView (Read/Write)"]
        MtlView["MtlBufferView (Metal)"]
        GLView["OpenGlTexture2dView"]
        WebGPUView["WebGPU Buffer View"]
        AhwbView["AHardwareBufferView"]
    end

    TensorObj -->|"GetCpuReadView()"| CpuView
    TensorObj -->|"GetOpenGlTexture2dReadView()"| GLView
    TensorObj -->|"GetMtlBufferReadView()"| MtlView
    TensorObj -->|"GetWebGpuBufferView()"| WebGPUView
    TensorObj -->|"GetAHardwareBufferReadView()"| AhwbView

    CpuView --> CPU
    GLView --> OpenGL
    MtlView --> Metal
    WebGPUView --> WebGPU
    AhwbView --> AHWB
```

**Sources:**  
[mediapipe/framework/formats/tensor.h:107-205](), [mediapipe/framework/formats/tensor.cc:15-180](), [mediapipe/framework/formats/tensor_ahwb.cc:118-141]()

---

## InferenceCalculator

**Definition:**  
A calculator responsible for running ML model inference using engines like TensorFlow Lite or XNNPACK.

**Details:**  
- Wraps model loading, inference execution, and output retrieval [mediapipe/calculators/tensor/inference_calculator.cc]().  
- Supports multiple backend runners (CPU, GPU, XNNPACK, LiteRT) through polymorphic selection [mediapipe/calculators/tensor/inference_calculator_cpu.cc](), [mediapipe/calculators/tensor/inference_calculator_gl.cc](), [mediapipe/calculators/tensor/inference_runner_litert.cc]().  
- Integrates with `MemoryManager` for efficient tensor I/O [mediapipe/calculators/tensor/inference_calculator.h]().

**Key Files:**  
- [mediapipe/calculators/tensor/inference_calculator.cc]() (base implementation)  
- [mediapipe/calculators/tensor/inference_calculator_utils.cc]() (common inference helpers)  
- [mediapipe/calculators/tensor/inference_calculator_gl.cc]() (OpenGL GPU backend)
- [mediapipe/calculators/tensor/inference_runner_litert.cc]() (LiteRT backend)

**Sources:**  
[mediapipe/calculators/tensor/inference_calculator.cc](), [mediapipe/calculators/tensor/inference_calculator_gl.cc](), [mediapipe/calculators/tensor/inference_calculator_utils.cc](), [mediapipe/calculators/tensor/inference_runner_litert.cc]()

---

## Android Hardware Buffer (AHWB)

**Definition:**  
A specialized buffer mechanism on Android used to share GPU memory buffers efficiently across different hardware APIs.

**Details:**  
- Supported in `Tensor` via `AHardwareBufferView` [mediapipe/framework/formats/tensor_ahwb.cc:118-141]().  
- Uses EGL extensions like `eglGetNativeClientBufferANDROID` and `glBufferStorageExternalEXT` for GPU mapping [mediapipe/framework/formats/tensor_ahwb.cc:29-58]().  
- Implements synchronization using native fence FDs (`UniqueFd`) [mediapipe/framework/formats/tensor_ahwb.cc:143-166]().

**Key Files:**  
- [mediapipe/framework/formats/tensor_ahwb.cc]() (AHWB support logic)  
- [mediapipe/framework/formats/hardware_buffer.h]() (abstraction for AHardwareBuffer)  
- [mediapipe/framework/formats/ahwb_gpu_releaser.h]() (lifecycle management for AHWB GPU resources)

**Sources:**  
[mediapipe/framework/formats/tensor_ahwb.cc:29-166](), [mediapipe/framework/formats/hardware_buffer.h](), [mediapipe/framework/formats/ahwb_gpu_releaser.h]()

---

## API2 Builder

**Definition:**  
A modern, type-safe C++ DSL for constructing MediaPipe graphs.

**Details:**  
- Uses a `Graph` builder object to define nodes and connections [mediapipe/framework/api2/builder.h:37-38]().  
- Provides `Source` and `Destination` abstractions for type-safe stream linking [mediapipe/framework/api2/builder.h:171-207]().  
- Supports `MultiPort` for handling repeated input/output streams [mediapipe/framework/api2/builder.h:50-71]().

**Key Files:**  
- [mediapipe/framework/api2/builder.h]() (core builder DSL)  
- [mediapipe/framework/api2/node.h]() (API2 node definitions)

**Sources:**  
[mediapipe/framework/api2/builder.h:37-207]()

---

## LlmInference (Web)

**Definition:**  
A high-level task runner for Large Language Model (LLM) inference in web environments using WebAssembly and WebGPU.

**Details:**  
- Orchestrates the generation of text responses from prompts [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-193]().  
- Manages WebGPU resources and buffers for GPU-accelerated inference [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:116-120]().  
- Supports streaming responses via `StreamingReader` [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:39-41]().  
- Integrates with `LoraModel` for Low-Rank Adaptation [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:125-132]().

**Key Files:**  
- [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]() (Web LLM API)  
- [mediapipe/web/graph_runner/graph_runner_llm_inference_lib.ts]() (Underlying LLM logic)

**Sources:**  
[mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:170-193](), [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts:125-132]()

---

## LiteRT

**Definition:**
LiteRT is a lightweight runtime for machine learning models, used as an inference backend in MediaPipe.

**Details:**
- Provides an alternative to the standard TensorFlow Lite interpreter for model execution [mediapipe/calculators/tensor/inference_runner_litert.cc:1-2]().
- Supports various delegates and buffer types, including WebGPU, AHWB, HostMemory, MetalBuffer, and GlBuffer [mediapipe/calculators/tensor/inference_runner_litert.cc:93-110]().
- Configurable with options for CPU, GPU, and NPU (Qualcomm HTP) performance modes [mediapipe/calculators/tensor/inference_runner_litert.cc:124-158]().
- Manages tensor buffer requirements and data transfer between MediaPipe `Tensor` objects and LiteRT's internal buffers [mediapipe/calculators/tensor/inference_runner_litert.cc:33-48]().

**Key Files:**
- [mediapipe/calculators/tensor/inference_runner_litert.h]() (LiteRT runner interface)
- [mediapipe/calculators/tensor/inference_runner_litert.cc]() (LiteRT runner implementation)
- [mediapipe/calculators/tensor/inference_calculator.proto:179-200]() (LiteRT delegate options in `InferenceCalculatorOptions`)

**Sources:**
[mediapipe/calculators/tensor/inference_runner_litert.cc:1-158](), [mediapipe/calculators/tensor/inference_calculator.proto:179-200]()

---

## GL Context

**Definition:**
An OpenGL ES rendering context, which manages all OpenGL state and resources for a specific thread.

**Details:**
- Encapsulated by the `mediapipe::GlContext` class [mediapipe/gpu/gl_context.h]().
- Provides a dedicated thread for OpenGL operations to ensure thread safety and proper context management [mediapipe/gpu/gl_context.cc:98-110]().
- Supports various GL backends (EGL, EAGL, WebGL, NSGL) depending on the platform [mediapipe/gpu/BUILD:201-214]().
- Manages GL extensions and versioning [mediapipe/gpu/gl_context.cc:217-219]().
- Essential for GPU-accelerated calculators and `Tensor` operations that involve OpenGL textures or buffers.

**Key Files:**
- [mediapipe/gpu/gl_context.h]() (GlContext class definition)
- [mediapipe/gpu/gl_context.cc]() (GlContext implementation, thread management)
- [mediapipe/gpu/gl_context_egl.cc]() (EGL-specific context creation)
- [mediapipe/gpu/gl_context_webgl.cc]() (WebGL-specific context creation)

**Sources:**
[mediapipe/gpu/gl_context.h](), [mediapipe/gpu/gl_context.cc:98-219](), [mediapipe/gpu/BUILD:201-214]()

---

## Terminology Mapping: Natural Language to Code Entities

The following diagram maps common system concepts to their primary implementation entities in the codebase.

```mermaid
graph TD
  NL_Graph["MediaPipe Graph"]
  NL_Calculator["Calculator"]
  NL_Tensor["Tensor"]
  NL_Packet["Packet"]
  NL_Inference["ML Inference"]
  NL_GPU["GPU Support"]
  NL_Builder["Graph Builder"]
  NL_LLM["LLM Inference (Web)"]
  NL_LiteRT["LiteRT Runtime"]
  NL_GLContext["OpenGL Context"]

  CE_Graph["mediapipe::CalculatorGraph\n(mediapipe/framework/calculator_graph.cc)"]
  CE_CalculatorBase["CalculatorBase\n(mediapipe/framework/calculator_base.h)"]
  CE_Tensor["mediapipe::Tensor\n(mediapipe/framework/formats/tensor.h)"]
  CE_Packet["mediapipe::Packet\n(mediapipe/framework/packet.h)"]
  CE_InferenceCalc["InferenceCalculator\n(mediapipe/calculators/tensor/inference_calculator.cc)"]
  CE_GPUService["GpuResources\n(mediapipe/gpu/gpu_service.cc)"]
  CE_Builder["api2::builder::Graph\n(mediapipe/framework/api2/builder.h)"]
  CE_LLM["LlmInference\n(mediapipe/tasks/web/genai/llm_inference/llm_inference.ts)"]
  CE_LiteRTRunner["InferenceRunnerLiteRt\n(mediapipe/calculators/tensor/inference_runner_litert.cc)"]
  CE_GLContext["mediapipe::GlContext\n(mediapipe/gpu/gl_context.cc)"]

  NL_Graph --> CE_Graph
  NL_Calculator --> CE_CalculatorBase
  NL_Tensor --> CE_Tensor
  NL_Packet --> CE_Packet
  NL_Inference --> CE_InferenceCalc
  NL_GPU --> CE_GPUService
  NL_Builder --> CE_Builder
  NL_LLM --> CE_LLM
  NL_LiteRT --> CE_LiteRTRunner
  NL_GLContext --> CE_GLContext
```

---

## Summary Table of Common Terms

| Term | Description | Key Code Location |
| :--- | :--- | :--- |
| **Calculator** | The atomic unit of computation in a graph. | [mediapipe/framework/calculator_base.h]() |
| **CalculatorGraph** | The engine that runs and manages the pipeline. | [mediapipe/framework/calculator_graph.h]() |
| **Packet** | The container for data flowing between nodes. | [mediapipe/framework/packet.h]() |
| **Tensor** | Multi-dimensional numerical data container. | [mediapipe/framework/formats/tensor.h]() |
| **InferenceCalculator** | Calculator for running TFLite/XNNPACK/LiteRT models. | [mediapipe/calculators/tensor/inference_calculator.cc]() |
| **AHWB** | Android Hardware Buffer for cross-API GPU sharing. | [mediapipe/framework/formats/tensor_ahwb.cc]() |
| **API2 Builder** | Type-safe C++ DSL for graph construction. | [mediapipe/framework/api2/builder.h]() |
| **GpuResources** | Shared GPU state (GL context, etc.) for a graph. | [mediapipe/gpu/gpu_service.h]() |
| **LlmInference** | High-level API for running LLMs on the web. | [mediapipe/tasks/web/genai/llm_inference/llm_inference.ts]() |
| **LiteRT** | Lightweight ML model inference runtime. | [mediapipe/calculators/tensor/inference_runner_litert.cc]() |
| **GL Context** | Manages OpenGL ES state and resources. | [mediapipe/gpu/gl_context.h]() |

---

## Data Flow Overview: Natural Concepts to Core Code

```mermaid
sequenceDiagram
    participant User as Developer (API2 Builder)
    participant Graph as CalculatorGraph
    participant Calc as Calculator Node
    participant Tensor as Tensor (Data)
    participant AHWB as AHWB (Android GPU)
    participant GLContext as GlContext (GPU)
    participant LiteRT as LiteRT Runner

    User->>Graph: Build graph via api2::builder::Graph
    Graph->>Calc: Initialize via CalculatorBase::Open()
    Calc->>Tensor: Request CpuReadView() or OpenGlTexture2dReadView()
    Note over Tensor, AHWB: If on Android, AHWB might back the Tensor
    Tensor->>AHWB: GetAHardwareBufferReadView()
    AHWB-->>Tensor: Returns AHardwareBuffer* + Fence FD
    Tensor->>GLContext: If OpenGL view, ensures context is active
    GLContext-->>Tensor: Confirms GL context is ready
    Tensor-->>Calc: Provides raw data pointer or GL ID
    Calc->>LiteRT: If inference, pass Tensors to LiteRT for execution
    LiteRT-->>Calc: Returns inference results
    Calc->>Graph: Output results as Packets
```

**Sources:**  
[mediapipe/framework/api2/builder.h:37-71](), [mediapipe/framework/calculator_graph.cc:134-182](), [mediapipe/framework/calculator_base.h:187-201](), [mediapipe/framework/formats/tensor.h:195-205](), [mediapipe/framework/formats/tensor_ahwb.cc:118-141](), [mediapipe/gpu/gl_context.h](), [mediapipe/calculators/tensor/inference_runner_litert.cc]()