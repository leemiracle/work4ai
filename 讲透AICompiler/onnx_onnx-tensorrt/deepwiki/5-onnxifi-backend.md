<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 5 ONNXIFI Backend · fetched 2026-11-17 -->

# ONNXIFI Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ModelImporter.cpp](ModelImporter.cpp)
- [common.hpp](common.hpp)
- [getSupportedAPITest.cpp](getSupportedAPITest.cpp)
- [onnx_trt_backend.cpp](onnx_trt_backend.cpp)

</details>



## Purpose and Scope

The ONNXIFI (Open Neural Network Exchange Interface) Backend component provides a standardized interface for deploying ONNX models on NVIDIA TensorRT. It implements the [ONNXIFI specification](https://github.com/onnx/onnx/blob/main/docs/ONNXIFI.md) for hardware acceleration of ONNX models, allowing machine learning frameworks to transparently use TensorRT's optimized execution without needing to directly integrate with TensorRT's native API. This document covers the implementation details of the ONNXIFI backend in ONNX-TensorRT, its architecture, and how it interfaces with both the ONNX models and the TensorRT engine.

For information about the TensorRT model conversion process, see [Model Importer](#2.1). For details about the C++ API, see [C++ API](#4.1).

## Architecture Overview

The ONNXIFI Backend implementation follows a layered architecture that bridges the gap between the ONNXIFI standard interface and TensorRT's engine. The system handles device detection, model parsing, execution context creation, and synchronized inference.

```mermaid
flowchart TD
    subgraph "ONNXIFI Standard Interface"
        onnxGetBackendIDs["onnxGetBackendIDs()"]
        onnxInitBackend["onnxInitBackend()"]
        onnxInitGraph["onnxInitGraph()"]
        onnxSetGraphIO["onnxSetGraphIO()"]
        onnxRunGraph["onnxRunGraph()"]
        onnxEvent["onnxEvent Functions"]
    end

    subgraph "TensorRT ONNXIFI Implementation"
        BackendID["OnnxTensorRTBackendID"]
        BackendRep["OnnxTensorRTBackendRep"]
        GraphRep["GraphRep"]
        EventSystem["OnnxTensorRTEvent"]
    end

    subgraph "TensorRT Core"
        Builder["nvinfer1::IBuilder"]
        Network["nvinfer1::INetworkDefinition"]
        Parser["nvonnxparser::IParser"]
        Engine["nvinfer1::ICudaEngine"]
        Context["nvinfer1::IExecutionContext"]
    end

    onnxGetBackendIDs --> BackendID
    onnxInitBackend --> BackendRep
    onnxInitGraph --> GraphRep
    onnxSetGraphIO --> GraphRep
    onnxRunGraph --> GraphRep
    onnxEvent --> EventSystem
    
    BackendRep --> Builder
    BackendRep --> Network
    BackendRep --> Parser
    GraphRep --> Engine
    GraphRep --> Context
    
    Parser -.-> |"Parses ONNX model"| Network
    Builder -.-> |"Builds engine from network"| Engine
    Engine -.-> |"Creates execution context"| Context
```

Sources: [onnx_trt_backend.cpp:134-252](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:334-380](), [onnx_trt_backend.cpp:143-217]()

## Core Components

### ONNXIFI Backend Classes

```mermaid
classDiagram
    class OnnxTensorRTBackendID {
        +int device_id
        +OnnxTensorRTBackendID(int i)
    }
    
    class OnnxTensorRTBackendRep {
        -TRT_Logger trt_logger
        -cudaStream_t stream
        -std::shared_ptr~nvinfer1::IBuilder~ trt_builder_
        -std::shared_ptr~nvinfer1::INetworkDefinition~ trt_network_
        -std::shared_ptr~nvonnxparser::IParser~ parser_
        -int device_id_
        -size_t max_batch_size_
        -size_t max_workspace_size_
        +OnnxTensorRTBackendRep(const OnnxTensorRTBackendID&)
        +ImportModel(void const*, size_t, uint32_t, onnxTensorDescriptorV1 const*)
        +buildCudaEngine()
        +max_batch_size()
        +device_id()
        +stream()
    }
    
    class OnnxTensorRTEvent {
        -std::mutex mutex_
        -std::atomic<bool> fired_
        -cudaStream_t stream_
        -cudaEvent_t event_
        +OnnxTensorRTEvent(cudaStream_t)
        +Signal()
        +Wait()
        +CheckState(onnxEventState*)
    }
    
    class GraphRep {
        -std::shared_ptr~nvinfer1::ICudaEngine~ trt_engine_
        -std::shared_ptr~nvinfer1::IExecutionContext~ trt_executor_
        -std::vector~void*~ bindings_
        -std::unordered_map~std::string, const onnxTensorDescriptorV1*~ input_map_
        -std::unordered_map~std::string, const onnxTensorDescriptorV1*~ output_map_
        -std::unordered_map~std::string, void*~ device_buffers_
        -int device_id_
        -size_t max_batch_size_
        -size_t batch_size_
        -cudaStream_t stream_
        +GraphRep(OnnxTensorRTBackendRep*)
        +InitIO(uint32_t, const onnxTensorDescriptorV1*, uint32_t, const onnxTensorDescriptorV1*)
        +Run()
        -ClearDeviceBuffers()
        -CheckAndBindTensor(const nvinfer1::Dims&, const onnxTensorDescriptorV1&, bool)
    }
    
    OnnxTensorRTBackendID <-- OnnxTensorRTBackendRep : references
    OnnxTensorRTBackendRep <-- GraphRep : creates and uses
    OnnxTensorRTBackendRep <-- OnnxTensorRTEvent : creates events using stream
```

Sources: [onnx_trt_backend.cpp:134-141](), [onnx_trt_backend.cpp:143-217](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:334-380]()

### Data Flow During Execution

```mermaid
sequenceDiagram
    participant Client
    participant onnxifiAPI as "ONNXIFI API"
    participant BackendRep as "OnnxTensorRTBackendRep"
    participant GraphRep
    participant TensorRT as "TensorRT Engine"
    participant CUDA as "CUDA Runtime"
    
    Client->>onnxifiAPI: onnxGetBackendIDs()
    onnxifiAPI->>Client: backendIDs
    
    Client->>onnxifiAPI: onnxInitBackend(backendID)
    onnxifiAPI->>BackendRep: create
    BackendRep->>CUDA: cudaStreamCreate()
    BackendRep->>onnxifiAPI: backend handle
    
    Client->>onnxifiAPI: onnxInitGraph(backend, onnxModel)
    onnxifiAPI->>BackendRep: ImportModel(onnxModel)
    BackendRep->>TensorRT: parseWithWeightDescriptors()
    onnxifiAPI->>GraphRep: create
    GraphRep->>TensorRT: buildCudaEngine()
    GraphRep->>onnxifiAPI: graph handle
    
    Client->>onnxifiAPI: onnxSetGraphIO(graph, inputs, outputs)
    onnxifiAPI->>GraphRep: InitIO(inputs, outputs)
    GraphRep->>TensorRT: createExecutionContext()
    
    Client->>onnxifiAPI: onnxInitEvent(backend)
    onnxifiAPI->>Client: inputFence
    
    Client->>onnxifiAPI: onnxRunGraph(graph, inputFence, outputFence)
    onnxifiAPI->>GraphRep: Run()
    GraphRep->>CUDA: cudaMemcpyAsync(inputs)
    GraphRep->>TensorRT: enqueue(batch_size, bindings)
    GraphRep->>CUDA: cudaMemcpyAsync(outputs)
    onnxifiAPI->>Client: outputFence
    
    Client->>onnxifiAPI: onnxWaitEvent(outputFence.event)
    onnxifiAPI->>CUDA: cudaEventSynchronize()
    
    Client->>onnxifiAPI: onnxReleaseGraph/Backend/Event
```

Sources: [onnx_trt_backend.cpp:596-628](), [onnx_trt_backend.cpp:919-936](), [onnx_trt_backend.cpp:1027-1070](), [onnx_trt_backend.cpp:1074-1091](), [onnx_trt_backend.cpp:1093-1124]()

## Implementation Details

### Backend Identification and Initialization

The ONNXIFI Backend implementation in ONNX-TensorRT begins with device discovery. The system identifies all available CUDA devices and creates corresponding backend IDs:

1. `onnxGetBackendIDs()`: Discovers CUDA devices and creates `OnnxTensorRTBackendID` objects for each.
2. `onnxInitBackend()`: Creates an `OnnxTensorRTBackendRep` for a specific device, initializing TensorRT components.

Each backend ID is essentially a CUDA device identifier, while the backend representation contains the TensorRT builder, network, and parser objects needed for model conversion and execution.

```cpp
// Backend ID simply wraps a CUDA device ID
struct OnnxTensorRTBackendID {
    OnnxTensorRTBackendID(int i) : device_id(i) {}
    int device_id{0};
};

// Backend representation contains TensorRT components
class OnnxTensorRTBackendRep {
    // TensorRT components
    std::shared_ptr<nvinfer1::IBuilder> trt_builder_{nullptr};
    std::shared_ptr<nvinfer1::INetworkDefinition> trt_network_{nullptr};
    std::shared_ptr<nvonnxparser::IParser> parser_{nullptr};
    // CUDA components
    cudaStream_t stream_;
    int device_id_{0};
    // Configuration
    size_t max_batch_size_{128};
    size_t max_workspace_size_{1024UL * 1024UL * 1024UL * 2UL};
    // ...
};
```

Sources: [onnx_trt_backend.cpp:134-141](), [onnx_trt_backend.cpp:253-332](), [onnx_trt_backend.cpp:596-628](), [onnx_trt_backend.cpp:919-936]()

### Model Parsing and Graph Creation

When a client wants to execute an ONNX model, it follows these steps:

1. Call `onnxInitGraph()` with the ONNX model and backend handle
2. The backend calls `ImportModel()` to parse the ONNX model using TensorRT's parser
3. A `GraphRep` object is created, which builds a TensorRT engine from the network

The `GraphRep` is the core execution component, managing the TensorRT engine, execution context, and memory bindings:

```cpp
class GraphRep {
    // TensorRT execution components
    std::shared_ptr<nvinfer1::ICudaEngine> trt_engine_{nullptr};
    std::shared_ptr<nvinfer1::IExecutionContext> trt_executor_{nullptr};
    // Memory management
    std::vector<void*> bindings_;
    std::unordered_map<std::string, const onnxTensorDescriptorV1*> input_map_;
    std::unordered_map<std::string, const onnxTensorDescriptorV1*> output_map_;
    std::unordered_map<std::string, void*> device_buffers_;
    // ...
};
```

The `ImportModel` method in `OnnxTensorRTBackendRep` uses `nvonnxparser::IParser` to convert the ONNX model to a TensorRT network, handling any conversion errors and translating them to appropriate ONNXIFI status codes.

Sources: [onnx_trt_backend.cpp:282-310](), [onnx_trt_backend.cpp:334-380](), [onnx_trt_backend.cpp:1027-1070]()

### Input/Output Configuration and Memory Management

Once a graph is created, the client configures inputs and outputs using `onnxSetGraphIO()`. This function:

1. Validates input and output tensor descriptors
2. Registers input and output tensors with the graph
3. Allocates device memory for CPU-based tensors
4. Sets up binding points for the TensorRT execution context

The `InitIO` method in `GraphRep` handles this process, checking tensor shapes, data types, and memory types. It supports both CPU memory (`ONNXIFI_MEMORY_TYPE_CPU`) and CUDA memory (`ONNXIFI_MEMORY_TYPE_CUDA_BUFFER`). For CPU memory, it allocates corresponding device buffers for copying data during execution.

```cpp
onnxStatus GraphRep::InitIO(uint32_t inputsCount, 
                            const onnxTensorDescriptorV1* inputDescriptors, 
                            uint32_t outputsCount,
                            const onnxTensorDescriptorV1* outputDescriptors) {
    // Clear existing device buffers
    ClearDeviceBuffers();
    
    // Register inputs
    for (unsigned i = 0; i < inputsCount; ++i) {
        // Validate and register input tensors
        // ...
    }
    
    // Register outputs
    for (unsigned i = 0; i < outputsCount; ++i) {
        // Validate and register output tensors
        // ...
    }
    
    // Check and bind all tensors to TensorRT engine
    for (int b = 0; b < trt_engine_->getNbBindings(); ++b) {
        // Bind input or output tensor
        // ...
    }
    
    // Create execution context
    trt_executor_ = infer_object(trt_engine_->createExecutionContext());
    return ONNXIFI_STATUS_SUCCESS;
}
```

Sources: [onnx_trt_backend.cpp:391-428](), [onnx_trt_backend.cpp:431-531](), [onnx_trt_backend.cpp:1074-1091]()

### Execution and Synchronization

The execution process is handled by `onnxRunGraph()`, which:

1. Waits for the input fence event to signal readiness
2. Calls `GraphRep::Run()` to execute the TensorRT engine
3. Creates and signals an output fence event to indicate completion

The actual execution in `GraphRep::Run()` involves:

1. Copying input data from CPU to GPU (if needed)
2. Executing the TensorRT engine with the provided bindings
3. Copying output data from GPU to CPU (if needed)

```cpp
onnxStatus GraphRep::Run() {
    CudaDeviceGuard guard(device_id_);
    
    // Copy input data to device if necessary
    for (auto kv : device_buffers_) {
        auto it = input_map_.find(kv.first);
        if (it != input_map_.end()) {
            cudaMemcpyAsync(kv.second, (void*)(it->second->buffer),
                           GetTensorFootprint(*it->second),
                           cudaMemcpyHostToDevice, stream_);
        }
        // ...
    }
    
    // Run TensorRT engine
    trt_executor_->enqueue(batch_size_, bindings_.data(), stream_, nullptr);
    
    // Copy output data to host if necessary
    for (auto kv : device_buffers_) {
        auto it = output_map_.find(kv.first);
        if (it != output_map_.end()) {
            cudaMemcpyAsync((void*)(it->second->buffer), kv.second,
                           GetTensorFootprint(*it->second),
                           cudaMemcpyDeviceToHost, stream_);
        }
        // ...
    }
    
    return ONNXIFI_STATUS_SUCCESS;
}
```

The event system is used for synchronization. The `OnnxTensorRTEvent` class wraps CUDA events to provide synchronization primitives for the ONNXIFI interface:

```cpp
class OnnxTensorRTEvent {
    // Synchronization primitives
    std::mutex mutex_;
    std::atomic<bool> fired_{false};
    cudaStream_t stream_{0};
    cudaEvent_t event_;
    
    // Methods for signaling and waiting
    onnxStatus Signal();
    onnxStatus Wait();
    onnxStatus CheckState(onnxEventState* state);
};
```

Sources: [onnx_trt_backend.cpp:143-217](), [onnx_trt_backend.cpp:532-570](), [onnx_trt_backend.cpp:1093-1124]()

## ONNXIFI API Implementation

The ONNX-TensorRT ONNXIFI Backend implements all required functions from the ONNXIFI specification. The following table summarizes these functions and their purposes:

| Function | Purpose |
|----------|---------|
| `onnxGetBackendIDs` | Discover available TensorRT backend IDs (CUDA devices) |
| `onnxReleaseBackendID` | Release resources for a backend ID |
| `onnxGetBackendInfo` | Query capabilities and properties of a backend |
| `onnxGetBackendCompatibility` | Check if an ONNX model is compatible with a backend |
| `onnxInitBackend` | Initialize a backend with configuration properties |
| `onnxReleaseBackend` | Release resources for a backend |
| `onnxInitEvent` | Create a synchronization event |
| `onnxSignalEvent` | Signal an event as completed |
| `onnxWaitEvent` | Wait for an event to be signaled |
| `onnxGetEventState` | Query the state of an event |
| `onnxReleaseEvent` | Release resources for an event |
| `onnxInitGraph` | Create an executable graph from an ONNX model |
| `onnxSetGraphIO` | Configure inputs and outputs for a graph |
| `onnxRunGraph` | Execute a graph with the specified inputs and outputs |
| `onnxReleaseGraph` | Release resources for a graph |

Each function implements error handling using a try-catch mechanism wrapped in the `OnnxifiTryCatch` helper function to convert C++ exceptions to ONNXIFI status codes.

Sources: [onnx_trt_backend.cpp:572-594](), [onnx_trt_backend.cpp:596-1137]()

## Error Handling

The ONNXIFI Backend implementation includes thorough error handling that translates TensorRT and CUDA errors into standardized ONNXIFI status codes. When errors occur during model parsing, tensor validation, or execution, appropriate status codes are returned:

```cpp
onnxStatus OnnxTensorRTBackendRep::ImportModel(...) {
    // ...
    if (!succeeded) {
        const auto num_errors = parser_->getNbErrors();
        if (num_errors > 0) {
            const auto* error = parser_->getError(num_errors - 1);
            // ...
            switch (error->code()) {
                case nvonnxparser::ErrorCode::kMEM_ALLOC_FAILED: 
                    return ONNXIFI_STATUS_NO_SYSTEM_MEMORY;
                case nvonnxparser::ErrorCode::kMODEL_DESERIALIZE_FAILED: 
                    return ONNXIFI_STATUS_INVALID_PROTOBUF;
                case nvonnxparser::ErrorCode::kINVALID_VALUE: 
                    return ONNXIFI_STATUS_UNSUPPORTED_ATTRIBUTE;
                case nvonnxparser::ErrorCode::kINVALID_GRAPH:
                case nvonnxparser::ErrorCode::kINVALID_NODE: 
                    return ONNXIFI_STATUS_INVALID_MODEL;
                case nvonnxparser::ErrorCode::kUNSUPPORTED_NODE:
                case nvonnxparser::ErrorCode::kUNSUPPORTED_GRAPH: 
                    return ONNXIFI_STATUS_UNSUPPORTED_OPERATOR;
                default: 
                    return ONNXIFI_STATUS_INTERNAL_ERROR;
            }
        }
    }
    // ...
}
```

Source: [onnx_trt_backend.cpp:282-310]()

## Usage Flow

The typical usage flow for the ONNXIFI backend follows these steps:

1. **Discover and select a backend**
   - Call `onnxGetBackendIDs()` to get available backends
   - Choose a backend based on its properties via `onnxGetBackendInfo()`

2. **Initialize the backend and create a graph**
   - Call `onnxInitBackend()` to create a backend
   - Call `onnxInitGraph()` with an ONNX model to create a graph

3. **Configure inputs and outputs**
   - Prepare input and output tensor descriptors
   - Call `onnxSetGraphIO()` to configure the graph

4. **Execute the graph**
   - Initialize input and output fences with `onnxInitEvent()`
   - Fill input tensors with data
   - Call `onnxRunGraph()` to execute
   - Wait for completion using `onnxWaitEvent()` on the output fence
   - Process the results from output tensors

5. **Cleanup resources**
   - Release the graph, backend, and events using the respective release functions

Source: [onnx_trt_backend.cpp:596-1137]()

## Integration with ONNX-TensorRT

The ONNXIFI Backend integrates with the core ONNX-TensorRT functionality through the `ModelImporter` and parser components. When a model is imported, it leverages the same parsing functionality used by the C++ and Python APIs, ensuring consistent behavior across all interfaces.

```mermaid
flowchart LR
    subgraph "ONNX-TensorRT APIs"
        CPP["C++ API"]
        Python["Python API"]
        ONNXIFI["ONNXIFI Backend"]
    end
    
    subgraph "Core Components"
        ModelImporter["ModelImporter"]
        Parser["nvonnxparser::IParser"]
        OpImporters["Operator Importers"]
    end
    
    subgraph "TensorRT"
        Network["Network Definition"]
        Engine["CUDA Engine"]
    end
    
    CPP --> ModelImporter
    Python --> CPP
    ONNXIFI --> Parser
    Parser --> ModelImporter
    ModelImporter --> OpImporters
    ModelImporter --> Network
    Network --> Engine
```

The ONNXIFI Backend primarily uses the parser interface rather than directly using the `ModelImporter` class, but both ultimately utilize the same core conversion logic. This ensures that model compatibility and behavior is consistent regardless of which API is used.

Sources: [onnx_trt_backend.cpp:282-310](), [ModelImporter.cpp:479-577]()

## Conclusion

The ONNXIFI Backend in ONNX-TensorRT provides a standard, framework-agnostic way to accelerate ONNX models using TensorRT. It bridges the gap between the ONNXIFI specification and TensorRT's optimized execution capabilities, offering efficient inference with proper memory management and synchronization. The implementation handles device discovery, model parsing, memory management, and execution synchronization, making it suitable for integration into larger machine learning workflows and frameworks.

---

