<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CH.md](README_CH.md)
- [doc/benchmark_data.md](doc/benchmark_data.md)
- [doc/cn/development/architecture.md](doc/cn/development/architecture.md)
- [doc/cn/development/profiling.md](doc/cn/development/profiling.md)
- [doc/cn/faq.md](doc/cn/faq.md)
- [doc/cn/front_page.md](doc/cn/front_page.md)
- [doc/cn/get_started.md](doc/cn/get_started.md)
- [doc/cn/user/tech_solution.md](doc/cn/user/tech_solution.md)
- [doc/en/development/architecture_en.md](doc/en/development/architecture_en.md)
- [doc/en/development/profiling_en.md](doc/en/development/profiling_en.md)
- [doc/en/faq_en.md](doc/en/faq_en.md)
- [doc/en/front_page_en.md](doc/en/front_page_en.md)
- [doc/en/get_started_en.md](doc/en/get_started_en.md)
- [doc/en/user/tech_solution_en.md](doc/en/user/tech_solution_en.md)
- [include/tnn/core/instance.h](include/tnn/core/instance.h)
- [source/tnn/core/abstract_layer_acc.cc](source/tnn/core/abstract_layer_acc.cc)
- [source/tnn/core/abstract_layer_acc.h](source/tnn/core/abstract_layer_acc.h)
- [source/tnn/core/default_network.cc](source/tnn/core/default_network.cc)
- [source/tnn/core/instance.cc](source/tnn/core/instance.cc)
- [source/tnn/device/arm/acc/arm_roialign_layer_acc.cc](source/tnn/device/arm/acc/arm_roialign_layer_acc.cc)
- [source/tnn/device/cpu/acc/cpu_layer_acc.cc](source/tnn/device/cpu/acc/cpu_layer_acc.cc)
- [source/tnn/interpreter/layer_resource_generator.cc](source/tnn/interpreter/layer_resource_generator.cc)
- [source/tnn/layer/base_layer.cc](source/tnn/layer/base_layer.cc)
- [source/tnn/layer/base_layer.h](source/tnn/layer/base_layer.h)
- [source/tnn/layer/constantofshape_layer.cc](source/tnn/layer/constantofshape_layer.cc)
- [source/tnn/layer/multidir_broadcast_layer.cc](source/tnn/layer/multidir_broadcast_layer.cc)
- [source/tnn/layer/nonzero_layer.cc](source/tnn/layer/nonzero_layer.cc)
- [source/tnn/layer/reshape_layer.cc](source/tnn/layer/reshape_layer.cc)
- [source/tnn/layer/squeeze_layer.cc](source/tnn/layer/squeeze_layer.cc)
- [source/tnn/layer/stride_slice_v2_layer.cc](source/tnn/layer/stride_slice_v2_layer.cc)
- [source/tnn/layer/unsqueeze_layer.cc](source/tnn/layer/unsqueeze_layer.cc)
- [source/tnn/layer/upsample_layer.cc](source/tnn/layer/upsample_layer.cc)
- [source/tnn/utils/dims_function_utils.cc](source/tnn/utils/dims_function_utils.cc)
- [source/tnn/utils/dims_function_utils.h](source/tnn/utils/dims_function_utils.h)
- [test/unit_test/layer_test/layer_test.cc](test/unit_test/layer_test/layer_test.cc)
- [test/unit_test/layer_test/layer_test.h](test/unit_test/layer_test/layer_test.h)
- [test/unit_test/layer_test/test_group_norm_layer.cc](test/unit_test/layer_test/test_group_norm_layer.cc)
- [test/unit_test/layer_test/test_lstm_layer.cc](test/unit_test/layer_test/test_lstm_layer.cc)
- [test/unit_test/layer_test/test_roialign_layer.cc](test/unit_test/layer_test/test_roialign_layer.cc)
- [test/unit_test/layer_test/test_unary_layer.cc](test/unit_test/layer_test/test_unary_layer.cc)
- [test/unit_test/unit_test_common.cc](test/unit_test/unit_test_common.cc)
- [test/unit_test/unit_test_common.h](test/unit_test/unit_test_common.h)
- [tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_fuse_shuffle_channel.cc](tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_fuse_shuffle_channel.cc)

</details>



This document provides a comprehensive overview of TNN's architectural design, highlighting the main components and their interactions within the framework. It explains how TNN is organized to achieve high-performance neural network inference across multiple platforms and hardware backends.

## Overview

TNN is designed as a high-performance, lightweight neural network inference framework with a modular architecture that enables cross-platform operation, hardware acceleration, and efficient memory management. The architecture follows a layered approach with clear separation of concerns between model representation, execution logic, and hardware-specific implementations.

```mermaid
graph TB
    subgraph "TNN Framework Overview"
        ModelImport["Model Import/Conversion"] --> ModelInterpreter["Model Interpreter"]
        ModelInterpreter --> Instance["Instance"]
        Instance --> Network["Network"]
        Network --> LayerSystem["Layer System"]
        LayerSystem --> Accelerators["Hardware Accelerators"]
        
        BlobManager["Blob Manager"] --- Network
        BlobManager --- LayerSystem
    end

    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class ModelImport,ModelInterpreter,Instance,Network,LayerSystem,Accelerators,BlobManager core;
```

Sources: [README.md:72-82](README.md:72-82), [source/tnn/core/instance.cc:15-46](source/tnn/core/instance.cc:15-46)

## Core Components

### Instance

The `Instance` class serves as the primary interface for applications using TNN. It encapsulates the entire inference process and provides a clean API for model initialization, input/output handling, and execution control.

Key responsibilities:
- Manages the initialization of a model with specific network configurations
- Holds references to the model interpreter and network implementation
- Provides methods for reshaping inputs, memory allocation, and forward execution
- Offers Mat conversion utilities for easy integration with other frameworks

```mermaid
classDiagram
    class Instance {
        -NetworkConfig net_config_
        -ModelConfig model_config_
        -AbstractModelInterpreter* interpreter_
        -AbstractNetwork* network_
        -AbstractNetwork* const_folder_
        +Init(interpreter, inputs_shape)
        +Reshape(inputs)
        +Forward()
        +GetAllInputBlobs(blobs)
        +GetAllOutputBlobs(blobs)
        +SetInputMat(mat, param, input_name)
        +GetOutputMat(mat, param, output_name)
    }
    
    class AbstractNetwork {
        <<interface>>
        +Forward()
        +GetForwardMemorySize()
        +Reshape()
    }
    
    Instance --> AbstractNetwork : contains
    Instance --> AbstractModelInterpreter : contains
```

Sources: [source/tnn/core/instance.cc:35-68](source/tnn/core/instance.cc:35-68), [include/tnn/core/instance.h:42-144](include/tnn/core/instance.h:42-144)

### Network Implementation

The `DefaultNetwork` implements the `AbstractNetwork` interface and orchestrates the execution of the neural network. It manages the computational graph, performs inference, and interacts with hardware-specific backends through layer accelerators.

Key responsibilities:
- Initialize layer structures based on model information
- Manage memory allocation for blobs (tensors)
- Execute the forward pass through all layers in topological order
- Support different precision modes (FP32, FP16, INT8)
- Handle constant folding and optimization

```mermaid
classDiagram
    class AbstractNetwork {
        <<interface>>
        +Init()
        +Forward()
        +Reshape()
        +GetForwardMemorySize()
        +GetAllInputBlobs()
        +GetAllOutputBlobs()
    }
    
    class DefaultNetwork {
        -device_
        -context_
        -blob_manager_
        -layers_
        -net_structure_
        -net_resource_
        +Init()
        +Forward()
        +Reshape()
        +InitLayers()
        +ReshapeLayers()
        +AllocateBlobMemory()
    }
    
    AbstractNetwork <|-- DefaultNetwork
    DefaultNetwork --> "1" BlobManager
    DefaultNetwork --> "*" BaseLayer
    DefaultNetwork --> "1" Context
```

Sources: [source/tnn/core/default_network.cc:44-136](source/tnn/core/default_network.cc:44-136), [source/tnn/core/default_network.cc:558-635](source/tnn/core/default_network.cc:558-635)

### Layer System

The layer system is the backbone of TNN's computational model. It provides abstractions for different types of neural network operations and their hardware-specific implementations.

#### BaseLayer and Layer Hierarchy

`BaseLayer` is the base class for all layer types, providing common functionality and interfaces. Each specific layer type (Convolution, Pooling, etc.) inherits from `BaseLayer` and implements the specific operation logic.

```mermaid
classDiagram
    class BaseLayer {
        #LayerType type_
        #LayerParam* param_
        #LayerResource* resource_
        #AbstractLayerAcc* layer_acc_
        #vector~Blob*~ input_blobs_
        #vector~Blob*~ output_blobs_
        +Init()
        +Reshape()
        +Forward()
        +InferOutputShape()
        +InferOutputDataType()
    }
    
    class ConvolutionLayer {
        +InferOutputShape()
    }
    
    class PoolingLayer {
        +InferOutputShape()
    }
    
    class ReshapeLayer {
        +InferOutputShape()
        +FillLayerParamWithConstantResource()
    }
    
    BaseLayer <|-- ConvolutionLayer
    BaseLayer <|-- PoolingLayer
    BaseLayer <|-- ReshapeLayer
    BaseLayer <|-- "..." OtherLayers
```

Sources: [source/tnn/layer/base_layer.cc:25-43](source/tnn/layer/base_layer.cc:25-43), [source/tnn/layer/base_layer.h:34-107](source/tnn/layer/base_layer.h:34-107)

#### Layer Accelerators

Layer accelerators implement hardware-specific optimizations for different layer types. The `AbstractLayerAcc` class defines the interface that all hardware-specific layer implementations must follow.

```mermaid
classDiagram
    class AbstractLayerAcc {
        #LayerParam* param_
        #LayerResource* resource_
        #RuntimeMode runtime_model_
        +Init()
        +Reshape()
        +Forward()
        +BeforeForward()
        +AfterForward()
    }
    
    class CpuLayerAcc {
        +Init()
        +Reshape()
        +Forward()
        +ReloadConstantBlobs()
    }
    
    class GpuLayerAcc {
        +Init()
        +Reshape()
        +Forward()
    }
    
    AbstractLayerAcc <|-- CpuLayerAcc
    AbstractLayerAcc <|-- GpuLayerAcc
    AbstractLayerAcc <|-- "..." OtherAccelerators
```

Sources: [source/tnn/core/abstract_layer_acc.cc:23-44](source/tnn/core/abstract_layer_acc.cc:23-44), [source/tnn/device/cpu/acc/cpu_layer_acc.cc:20-36](source/tnn/device/cpu/acc/cpu_layer_acc.cc:20-36)

### Memory Management - Blob System

TNN employs a sophisticated memory management system through the `BlobManager` to efficiently handle tensors (referred to as "blobs"). This system is crucial for minimizing memory usage and optimizing performance.

Key features:
- Memory pooling to reduce allocations
- Support for different data types (FP32, FP16, INT8, BFP16)
- Memory sharing between non-dependent operations
- Cross-model memory reuse

```mermaid
classDiagram
    class Blob {
        -BlobDesc desc_
        -BlobHandle handle_
        -int flag_
        +GetBlobDesc()
        +SetBlobDesc()
        +GetHandle()
        +SetHandle()
        +GetFlag()
        +SetFlag()
    }
    
    class BlobManager {
        -Device* device_
        -map blob_map_
        -BlobMemoryPool* blob_memory_pool_
        +Init()
        +AllocateBlobMemory()
        +GetBlob()
        +CheckBlobMemoryState()
    }
    
    class BlobMemoryPool {
        +BorrowBlobMemory()
        +ReturnBlobMemory()
        +ClearBlobMemoryPool()
    }
    
    BlobManager --> "*" Blob : manages
    BlobManager --> "1" BlobMemoryPool : uses
```

Sources: [source/tnn/core/default_network.cc:116-127](source/tnn/core/default_network.cc:116-127), [source/tnn/core/abstract_layer_acc.cc:62-79](source/tnn/core/abstract_layer_acc.cc:62-79)

## Execution Flow

The following sequence diagram illustrates the typical execution flow for inference in TNN:

```mermaid
sequenceDiagram
    participant App as Application
    participant Inst as Instance
    participant Net as DefaultNetwork
    participant Layers as Layers
    participant Acc as Layer Accelerators

    App->>Inst: Init(interpreter, input_shapes)
    Inst->>Net: Init(net_config, model_config, interpreter)
    Net->>Net: InitLayers()
    Net->>Net: AllocateBlobMemory()
    Net->>Layers: Init() for each layer
    Layers->>Acc: Init()
    Inst-->>App: Return status

    App->>Inst: SetInputMat(mat)
    Inst->>Net: GetAllInputBlobs()
    Inst->>Inst: Convert Mat to Blob
    
    App->>Inst: Forward()
    Inst->>Net: Forward()
    Net->>Net: CheckBlobMemoryState()
    Net->>Layers: Forward() for each layer
    Layers->>Acc: Forward()
    Net-->>Inst: Return status
    Inst-->>App: Return status

    App->>Inst: GetOutputMat()
    Inst->>Net: GetAllOutputBlobs()
    Inst->>Inst: Convert Blob to Mat
    Inst-->>App: Return output Mat
```

Sources: [source/tnn/core/instance.cc:558-635](source/tnn/core/instance.cc:558-635), [source/tnn/core/default_network.cc:558-635](source/tnn/core/default_network.cc:558-635), [source/tnn/layer/base_layer.cc:190-225](source/tnn/layer/base_layer.cc:190-225)

## Network Initialization Process

When creating a TNN model for inference, the initialization process consists of several key steps:

1. **Model Interpretation**: Converting the model file into internal structures
2. **Network Optimization**: Fusing operations, optimizing memory usage
3. **Layer Creation**: Creating the appropriate layer objects for each operation
4. **Memory Allocation**: Setting up the blob memory system

```mermaid
graph TD
    subgraph "Network Initialization Flow"
        A["Instance::Init()"] --> B["Network::Init()"]
        B --> C["Network Optimizer"]
        C --> D["BlobManager::Init()"]
        D --> E["InitLayers()"]
        E --> F["AllocateBlobMemory()"]
        F --> G["ReshapeLayers()"]
    end
```

Sources: [source/tnn/core/instance.cc:44-136](source/tnn/core/instance.cc:44-136), [source/tnn/core/default_network.cc:62-137](source/tnn/core/default_network.cc:62-137)

## Cross-Platform Design

TNN achieves cross-platform operation through a layered abstraction approach that separates platform-independent logic from hardware-specific implementations.

```mermaid
graph TB
    subgraph "Cross-Platform Architecture"
        API["TNN API Layer"]
        Core["Core Runtime Layer"]
        Accel["Hardware Acceleration Layer"]
        
        API --> Core
        Core --> Accel
        
        subgraph "Hardware Platforms"
            ARM["ARM CPU"]
            X86["X86 CPU"]
            Mali["Mali GPU"]
            Adreno["Adreno GPU"]
            Apple["Apple GPU"]
            NVIDIA["NVIDIA GPU"]
            HuaweiNPU["Huawei NPU"]
            AppleNPU["Apple NPU"]
        end
        
        Accel --> ARM
        Accel --> X86
        Accel --> Mali
        Accel --> Adreno
        Accel --> Apple
        Accel --> NVIDIA
        Accel --> HuaweiNPU
        Accel --> AppleNPU
    end
```

Key aspects of the cross-platform design:
- **Device Abstraction**: Abstracts hardware-specific details through device interfaces
- **Context Management**: Each device type has its own context for managing resources
- **Layer Accelerators**: Layer implementations specific to each hardware platform
- **Factory Pattern**: Dynamically selects the appropriate implementation for the target platform

Sources: [README.md:72-82](README.md:72-82), [source/tnn/core/default_network.cc:77-82](source/tnn/core/default_network.cc:77-82)

## Memory Optimization

TNN employs several memory optimization techniques to minimize memory usage and improve performance:

1. **Memory Pooling**: Reusing memory buffers for different operations when possible
2. **Shape Analysis**: Analyzing tensor shapes to optimize memory allocation
3. **Constant Folding**: Pre-computing constant parts of the network
4. **Precision Control**: Supporting different precision modes (FP32, FP16, INT8, BFP16)

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        A["Network Analysis"] --> B["DAG Construction"]
        B --> C["Dependency Analysis"]
        C --> D["Memory Pool Creation"]
        D --> E["Memory Allocation"]
        E --> F["Memory Reuse During Inference"]
    end
```

Sources: [source/tnn/core/default_network.cc:333-336](source/tnn/core/default_network.cc:333-336), [source/tnn/core/abstract_layer_acc.cc:62-79](source/tnn/core/abstract_layer_acc.cc:62-79)

## Layer Types and Functionality

TNN supports a wide range of layer types to handle various neural network operations. Each layer implements specific functionality and shape inference logic.

| Layer Type | Purpose | Example |
|------------|---------|---------|
| Convolution | Performs convolution operations | Conv2D, DepthwiseConv |
| Pooling | Performs pooling operations | MaxPool, AvgPool |
| Activation | Applies activation functions | ReLU, Sigmoid, TanH |
| Normalization | Normalizes activation values | BatchNorm, InstanceNorm, GroupNorm |
| Reshape | Changes tensor dimensions | Reshape, Flatten, Squeeze |
| ElementWise | Element-wise operations | Add, Mul, Sub, Div |
| Reduction | Reduces dimensions | ReduceMean, ReduceMax |
| Transpose | Rearranges dimensions | Transpose, Permute |

Each layer type follows the BaseLayer interface and implements:
- Shape inference through `InferOutputShape()`
- Data type determination via `InferOutputDataType()`
- Forward computation with `Forward()`

Sources: [source/tnn/layer/reshape_layer.cc:34-58](source/tnn/layer/reshape_layer.cc:34-58), [source/tnn/layer/upsample_layer.cc:40-75](source/tnn/layer/upsample_layer.cc:40-75), [source/tnn/layer/multidir_broadcast_layer.cc:105-221](source/tnn/layer/multidir_broadcast_layer.cc:105-221)

## Summary

The TNN architecture is designed around modular components with clear separation of concerns:

- **Instance**: The user-facing interface for model inference
- **Network**: Manages the computational graph and executes inference
- **Layer System**: Provides abstractions for different neural network operations
- **Hardware Acceleration**: Implements platform-specific optimizations
- **Memory Management**: Optimizes memory usage through pooling and reuse

This architecture enables TNN to achieve high performance across various platforms while maintaining a clean and extensible codebase. The modular design also facilitates adding support for new hardware backends and model formats.

---

