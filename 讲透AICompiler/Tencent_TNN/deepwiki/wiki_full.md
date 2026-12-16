# Page: Overview

# Overview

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

</details>



TNN is a high-performance, lightweight neural network inference framework open-sourced by Tencent Youtu Lab. It provides cross-platform deployment capabilities with optimizations for mobile and embedded devices while maintaining high performance across different hardware architectures.

This document provides a comprehensive introduction to the TNN framework, its architecture, key features, and capabilities. For detailed model conversion instructions, see [Model Conversion](#4), for hardware acceleration specifics, see [Hardware Acceleration](#3), and for deployment guidance, see [Deployment](#5).

## Purpose and Scope

TNN serves as an inference engine for deploying trained deep learning models across multiple platforms and hardware architectures. The framework focuses on:

1. **High Performance**: Optimized operations for ARM, X86, GPU, and NPU architectures
2. **Cross-Platform Compatibility**: Support for iOS, Android, Linux, and Windows
3. **Model Compression**: INT8/FP16 quantization support to reduce model size and memory consumption
4. **Memory Optimization**: Efficient memory management to reduce resource consumption

Sources: [README.md:6-6](). [README_CH.md:6-6]()

## Framework Architecture

### Overall Architecture

```mermaid
flowchart TD
    subgraph "Model Import"
        ModelConverter["Model Converter"]
        ONNX["ONNX Interface"]
        TF["TensorFlow"]
        Pytorch["PyTorch"]
        Caffe["Caffe"]
        MXNet["MXNet"]
    end

    subgraph "TNN Core Runtime"
        Instance["Instance"]
        AbstractNetwork["AbstractNetwork"]
        DefaultNetwork["DefaultNetwork"]
        BlobManager["Blob Manager"]
        MemoryManager["Memory Manager"]
    end

    subgraph "Graph Optimization"
        Optimizer["Network Optimizer"]
        PatternRecognizer["Pattern Recognizer"]
        FusionStrategy["Fusion Strategy"]
    end

    subgraph "Layer Implementation"
        BaseLayer["BaseLayer"]
        AbstractLayerAcc["AbstractLayerAcc"]
    end

    subgraph "Device Abstraction"
        AbstractDevice["AbstractDevice"]
        CPUDevice["CPU Device"]
        ARMDevice["ARM Device"]
        X86Device["X86 Device"]
        OpenCLDevice["OpenCL Device"]
        MetalDevice["Metal Device"]
        NPUDevice["NPU Device"]
        CUDADevice["CUDA Device"]
    end

    TF --> ONNX
    Pytorch --> ONNX
    Caffe --> ONNX
    MXNet --> ONNX
    ONNX --> ModelConverter
    ModelConverter --> Instance
    
    Instance --> AbstractNetwork
    AbstractNetwork --> DefaultNetwork
    DefaultNetwork --> BlobManager
    DefaultNetwork --> MemoryManager
    DefaultNetwork --> BaseLayer
    
    BaseLayer --> AbstractLayerAcc
    AbstractLayerAcc --> AbstractDevice
    
    AbstractDevice --> CPUDevice
    AbstractDevice --> ARMDevice
    AbstractDevice --> X86Device
    AbstractDevice --> OpenCLDevice
    AbstractDevice --> MetalDevice
    AbstractDevice --> NPUDevice
    AbstractDevice --> CUDADevice
    
    DefaultNetwork --> Optimizer
    Optimizer --> PatternRecognizer
    Optimizer --> FusionStrategy
```

Sources: [README.md:73-74](). [README_CH.md:73-74](). [doc/cn/development/architecture.md:90-91]()

### Model Conversion Process

```mermaid
flowchart LR
    subgraph "External Models"
        TensorFlowModel["TensorFlow Model"]
        PyTorchModel["PyTorch Model"]
        CaffeModel["Caffe Model"]
        MXNetModel["MXNet Model"]
        ONNXModel["ONNX Model"]
        TFLiteModel["TFLite Model"]
    end

    subgraph "Conversion Process"
        TF2ONNX["TensorFlow to ONNX"]
        Pytorch2ONNX["PyTorch to ONNX"]
        Caffe2ONNX["Caffe to ONNX"]
        MXNet2ONNX["MXNet to ONNX"]
        
        ONNX2TNN["ONNX to TNN"]
        TFLite2TNN["TFLite to TNN"]
    end

    subgraph "TNN Model Format"
        TNNProto[".tnnproto (Model Structure)"]
        TNNModel[".tnnmodel (Model Weights)"]
    end

    TensorFlowModel --> TF2ONNX
    PyTorchModel --> Pytorch2ONNX
    CaffeModel --> Caffe2ONNX
    MXNetModel --> MXNet2ONNX
    
    TF2ONNX --> ONNXModel
    Pytorch2ONNX --> ONNXModel
    Caffe2ONNX --> ONNXModel
    MXNet2ONNX --> ONNXModel
    
    ONNXModel --> ONNX2TNN
    TFLiteModel --> TFLite2TNN
    
    ONNX2TNN --> TNNProto
    ONNX2TNN --> TNNModel
    TFLite2TNN --> TNNProto
    TFLite2TNN --> TNNModel
```

Sources: [README.md:39-41](). [README_CH.md:39-41]()

## Key Features

### Performance Optimization

TNN implements several performance optimization strategies:

1. **Hardware-specific optimizations** for instruction issue, throughput, latency, cache bandwidth, and register usage
2. **Convolution algorithms** including Winograd, Tile-GEMM, and Direct Conv to ensure efficiency under different parameters
3. **Operator fusion** through offline network graph analysis, combining small operations to reduce memory access and kernel startup overhead

Sources: [README.md:55-59](). [README_CH.md:56-60]()

### Precision Optimization

TNN provides precision optimizations to balance performance and accuracy:

1. **INT8/FP16 support** to reduce model size and memory consumption while leveraging hardware-specific low-precision instructions
2. **INT8 Winograd algorithm** (with 6-bit input) to further reduce computation complexity while maintaining accuracy
3. **Mixed-precision computation** within a single model, balancing performance and accuracy requirements

Sources: [README.md:61-64](). [README_CH.md:62-65]()

### Memory Optimization

TNN implements efficient memory management strategies:

1. **Memory pooling** based on DAG analysis of the network, reusing memory between non-dependent nodes to reduce consumption by up to 90%
2. **Cross-model memory sharing** supporting external specification of network memory, enabling multiple models to share the same memory allocation

Sources: [README.md:66-68](). [README_CH.md:69-70]()

## Runtime Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Instance as TNN Instance
    participant Network as Network
    participant Layers as Layers
    participant Acc as Layer Accelerators
    participant Memory as Memory Manager

    App->>Instance: 1. Create Instance
    App->>Instance: 2. Init(modelPath, networkConfig)
    Instance->>Network: 3. CreateNetwork()
    Network->>Memory: 4. Init memory
    Note over Network,Memory: Memory optimization occurs here
    
    App->>Instance: 5. GetInputBlobNames()
    App->>Instance: 6. GetOutputBlobNames()
    
    App->>Instance: 7. SetInputMat(inputMat)
    Instance->>Network: 8. Forward input
    Network->>Layers: 9. Process through layers
    Layers->>Acc: 10. Execute accelerated implementation
    
    App->>Instance: 11. GetOutputMat(outputMat)
    Instance->>Network: 12. Retrieve output
    Network->>App: 13. Return results
```

Sources: [README.md:39-47](). [README_CH.md:39-50]()

## Platform and Device Support

TNN supports a wide range of platforms and hardware accelerators:

| Operating System | CPU Support | GPU Support | NPU Support |
|------------------|-------------|-------------|-------------|
| iOS/macOS | ARM CPU | Metal | Apple NPU |
| Android | ARM CPU | OpenCL/Adreno/Mali | Huawei NPU, RK NPU |
| Linux | ARM/X86 CPU | OpenCL, CUDA | Huawei NPU, RK NPU |
| Windows | X86 CPU | CUDA | - |

TNN's modular design separates the model parsing, graph construction, optimization, and hardware adaptation components, making it easy to add support for new hardware platforms.

Sources: [README.md:78-80](). [README_CH.md:77-80]()

## Abstract Device and Layer Implementation

```mermaid
classDiagram
    class AbstractDevice {
        +Calculate(BlobDesc) BlobMemorySizeInfo
        +Allocate(void**, MatType, DimsVector) Status
        +Free(void*) Status
        +CopyToDevice(BlobHandle*, BlobHandle*, BlobDesc, void*) Status
        +CopyFromDevice(BlobHandle*, BlobHandle*, BlobDesc, void*) Status
        +CreateLayerAcc(LayerType) AbstractLayerAcc*
        +CreateContext(int) Context*
    }
    
    class CPUDevice {
        +Calculate(BlobDesc) BlobMemorySizeInfo
        +Allocate(void**, MatType, DimsVector) Status
        +Free(void*) Status
        +CopyToDevice(BlobHandle*, BlobHandle*, BlobDesc, void*) Status
        +CopyFromDevice(BlobHandle*, BlobHandle*, BlobDesc, void*) Status
        +CreateLayerAcc(LayerType) AbstractLayerAcc*
        +CreateContext(int) Context*
    }
    
    class AbstractLayerAcc {
        +Init(Context*, LayerParam*, LayerResource*, vector<Blob*>&, vector<Blob*>&) Status
        +Forward(vector<Blob*>&, vector<Blob*>&) Status
    }
    
    class BaseLayer {
        +Init(Context*, LayerParam*, LayerResource*, vector<Blob*>&, vector<Blob*>&, AbstractDevice*) Status
        +Forward() Status
    }
    
    AbstractDevice <|-- CPUDevice
    AbstractDevice <|-- X86Device
    AbstractDevice <|-- OpenCLDevice
    AbstractDevice <|-- MetalDevice
    AbstractDevice <|-- CUDADevice
    AbstractDevice <|-- NPUDevice
    
    BaseLayer --> AbstractLayerAcc
    AbstractLayerAcc --> AbstractDevice
```

Sources: [doc/cn/development/architecture.md:92-118](). [doc/en/development/architecture_en.md:82-86]()

## Performance Benchmarks

TNN has been optimized for performance on various platforms. Below are benchmarks for some common models:

| Model | Kirin 970 CPU (ms) | Kirin 970 GPU (ms) | Snapdragon 835 CPU (ms) | Snapdragon 835 GPU (ms) | Snapdragon 845 CPU (ms) | Snapdragon 845 GPU (ms) |
|-------|-------------------|-------------------|------------------------|------------------------|------------------------|------------------------|
| MobileNet v1 | 88 | 12 | 94 | 16 | 60 | 10 |
| MobileNet v1 (INT8) | 55 | - | 62 | - | 37 | - |
| MobileNet v2 | 58 | 11 | 61 | 14 | 39 | 8 |
| MobileNet v2 (INT8) | 41 | - | 47 | - | 28 | - |
| SqueezeNet v1.0 | 127 | 20 | 122 | 28 | 74 | 14 |
| SqueezeNet v1.0 (INT8) | 82 | - | 93 | - | 56 | - |

Note: All CPU benchmarks are single-threaded.

Sources: [doc/benchmark_data.md:87-119](). [README.md:70-70]()

## Conclusion

TNN provides a powerful and flexible framework for deploying neural network models across a wide range of platforms and hardware configurations. Its modular design, coupled with extensive optimization techniques, makes it suitable for resource-constrained environments like mobile devices while maintaining high performance.

The framework's support for model conversion from various training frameworks, coupled with its runtime optimizations and hardware acceleration capabilities, makes it a valuable tool for deploying AI applications in production environments.

---

# Page: Architecture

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

# Page: Core Runtime

# Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Core Runtime in TNN is the engine responsible for executing neural network inference. It manages model instances, networks, layers, blobs (tensors), and orchestrates computation across various hardware devices. This page explains the components and execution flow of the Core Runtime system.

For information about model conversion and import, see [Model Conversion](#4). For details on hardware acceleration, see [Hardware Acceleration](#3).

## Architecture Overview

The Core Runtime has a layered architecture that separates model execution from device-specific implementations. This design enables TNN to run efficiently on various hardware platforms while providing a consistent API.

```mermaid
graph TD
    subgraph "User Application"
        Instance["Instance"]
    end

    subgraph "Core Runtime"
        AbstractNetwork["AbstractNetwork (Interface)"]
        DefaultNetwork["DefaultNetwork (Implementation)"]
        BlobManager["BlobManager"]
        subgraph "Layers"
            BaseLayer["BaseLayer (Base class)"]
            ConvLayer["ConvLayer"]
            PoolingLayer["PoolingLayer"]
            OtherLayers["..."]
        end
        subgraph "Layer Accelerators"
            AbstractLayerAcc["AbstractLayerAcc (Interface)"]
            CpuAcc["CPU Accelerators"]
            GpuAcc["GPU Accelerators"]
            NpuAcc["NPU Accelerators"]
        end
    end

    subgraph "Device Abstraction"
        Context["Context"]
        AbstractDevice["AbstractDevice"]
    end

    Instance --"1. Creates"---> AbstractNetwork
    AbstractNetwork --"Implemented by"---> DefaultNetwork
    DefaultNetwork --"2. Manages"---> BlobManager
    DefaultNetwork --"3. Contains"---> BaseLayer
    BaseLayer --"Uses"---> AbstractLayerAcc
    AbstractLayerAcc --"4. Executes on"---> Context
    Context --"Abstracts"---> AbstractDevice
```

Sources: [source/tnn/core/instance.cc:31-45](). [source/tnn/core/default_network.cc:36-45](). [source/tnn/layer/base_layer.cc:24-37]()

## Key Components

### Instance

`Instance` is the primary user-facing class for interacting with TNN. It wraps the network object and provides high-level methods for:

- Initializing models with specific configurations
- Running inference
- Reshaping input dimensions
- Getting and setting input/output data
- Profile and tune performance

```mermaid
classDiagram
    class Instance {
        -network_: AbstractNetwork
        -interpreter_: AbstractModelInterpreter
        -input_converters_: Map~string, BlobConverter~
        -output_converters_: Map~string, BlobConverter~
        +Init(interpreter, inputs_shape): Status
        +Forward(): Status
        +Reshape(inputs): Status
        +GetAllInputBlobs(blobs): Status
        +GetAllOutputBlobs(blobs): Status
        +SetInputMat(mat, param, input_name): Status
        +GetOutputMat(mat, param, output_name): Status
    }
```

Sources: [source/tnn/core/instance.cc:36-46](). [source/tnn/core/instance.h:42-144]()

### Network

The `AbstractNetwork` interface defines the operations a network should implement, while `DefaultNetwork` provides the standard implementation used by TNN. Key responsibilities include:

- Initializing the network structure from a model interpreter
- Managing layers and their connections
- Allocating memory for blobs through the `BlobManager`
- Executing layer operations in the correct order
- Handling device-specific contexts

`DefaultNetwork` is registered as the default implementation of `AbstractNetwork` through the factory pattern.

```mermaid
classDiagram
    class AbstractNetwork {
        <<interface>>
        +Init(config, model, interpreter, min_inputs, max_inputs, const_folder): Status
        +GetForwardMemorySize(memory_size): Status
        +SetForwardMemory(memory): Status
        +GetAllInputBlobs(blobs): Status
        +GetAllOutputBlobs(blobs): Status
        +Forward(): Status
        +Reshape(inputs): Status
    }
    
    class DefaultNetwork {
        -device_: AbstractDevice
        -context_: Context
        -blob_manager_: BlobManager
        -layers_: vector~BaseLayer*~
        -net_structure_: NetStructure
        -net_resource_: NetResource
        +Init(config, model, interpreter, min_inputs, max_inputs, const_folder): Status
        +Forward(): Status
        -InitLayers(net_structure, net_resource): Status
        -AllocateBlobMemory(): Status
        -ReshapeLayers(): Status
    }
    
    AbstractNetwork <|.. DefaultNetwork
```

Sources: [source/tnn/core/default_network.cc:39-45](). [source/tnn/core/default_network.cc:58-138]()

### BlobManager

The `BlobManager` is responsible for:

- Creating and managing blobs based on the network structure
- Allocating and deallocating memory for blobs
- Tracking blob memory usage and dependencies
- Providing access to input and output blobs

Sources: [source/tnn/core/default_network.cc:116](). [source/tnn/core/default_network.cc:333-335]()

### Layers and Layer Accelerators

Layers represent the basic computational units in a neural network. The Core Runtime manages layers through two main class hierarchies:

1. **BaseLayer**: The base class for all layer types, responsible for:
   - Initializing layer parameters and resources
   - Inferring output shapes based on input shapes
   - Orchestrating forward execution

2. **AbstractLayerAcc**: The abstract interface for hardware-specific layer implementations, responsible for:
   - Executing layer operations on specific hardware devices
   - Managing device-specific optimizations
   - Handling data format conversions

This separation of concerns allows TNN to support various layer types and hardware devices while maintaining a consistent architecture.

```mermaid
classDiagram
    class BaseLayer {
        -type_: LayerType
        -input_blobs_: vector~Blob*~
        -output_blobs_: vector~Blob*~
        -layer_acc_: AbstractLayerAcc*
        +Init(context, param, resource, inputs, outputs, device): Status
        +Forward(): Status
        +Reshape(): Status
        #InferOutputShape(): Status
        #InferOutputDataType(): Status
    }
    
    class AbstractLayerAcc {
        <<interface>>
        +Init(context, param, resource, inputs, outputs): Status
        +Forward(inputs, outputs): Status
        +Reshape(inputs, outputs): Status
        +BeforeForward(inputs, outputs): Status
        +AfterForward(inputs, outputs): Status
    }
    
    BaseLayer --> AbstractLayerAcc: uses
```

Sources: [source/tnn/layer/base_layer.cc:25-34](). [source/tnn/layer/base_layer.cc:39-89](). [source/tnn/core/abstract_layer_acc.cc:22-56]()

## Execution Flow

The Core Runtime follows a specific execution flow during model initialization and inference:

### Initialization

1. User creates an `Instance` with network and model configurations
2. `Instance::Init` is called with a model interpreter and input shapes
3. `Instance` creates a network (typically `DefaultNetwork`)
4. `DefaultNetwork::Init` is called, which:
   - Creates a device and context
   - Optimizes the network structure (optional)
   - Creates a `BlobManager`
   - Initializes layers
   - Allocates memory for blobs
   - Reshapes the network based on input shapes

### Inference

```mermaid
sequenceDiagram
    participant User
    participant Instance
    participant DefaultNetwork
    participant BlobManager
    participant Layers as "Layers (BaseLayer)"
    participant Accelerators as "Layer Accelerators"
    participant Context

    User->>Instance: Forward()
    Instance->>DefaultNetwork: Forward()
    DefaultNetwork->>BlobManager: CheckBlobMemoryState()
    
    loop For each layer
        DefaultNetwork->>Layers: Forward()
        Layers->>Accelerators: BeforeForward()
        Layers->>Accelerators: Forward()
        Accelerators->>Context: Execute device-specific operations
        Layers->>Accelerators: AfterForward()
    end
    
    DefaultNetwork->>Context: Synchronize()
    DefaultNetwork-->>Instance: Return status
    Instance-->>User: Return status
```

Sources: [source/tnn/core/instance.cc:166-169](). [source/tnn/core/default_network.cc:558-635](). [source/tnn/layer/base_layer.cc:190-225]()

### Reshaping

Reshaping is an important operation that allows re-using a network with different input dimensions:

1. User calls `Instance::Reshape` with new input shapes
2. `Instance` calls `Network::Reshape`
3. `DefaultNetwork::Reshape` updates input blob dimensions
4. If dimensions have changed, `DefaultNetwork::DoReshape` is called:
   - Context is notified of reshape beginning
   - All layers are reshaped to accommodate new dimensions
   - Context is notified of reshape ending

Sources: [source/tnn/core/instance.cc:143-152](). [source/tnn/core/default_network.cc:456-500]()

## Memory Management

The Core Runtime implements sophisticated memory management to optimize resource usage:

1. **Blob Memory Allocation**:
   - `BlobManager` calculates total memory requirements
   - Memory can be allocated internally or provided externally
   - Memory is shared between blobs when possible to reduce usage

2. **Layer Memory Management**:
   - Constant blobs (weights) are usually allocated once during initialization
   - Runtime blobs (activations) are allocated before inference
   - Some temporary layer-specific buffers may be allocated during execution

3. **Memory Flags**:
   - `DATA_FLAG_CHANGE_NEVER`: Blob content never changes (constants)
   - `DATA_FLAG_CHANGE_IF_SHAPE_DIFFER`: Blob content changes only if shape changes
   - `DATA_FLAG_CHANGE_ALWAYS`: Blob content always changes during inference
   - `DATA_FLAG_ALLOCATE_IN_FORWARD`: Blob memory should be allocated during forward pass

Sources: [source/tnn/core/default_network.cc:333-335](). [source/tnn/layer/base_layer.cc:95-117]()

## Device Abstraction

The Core Runtime uses a device abstraction layer to support different hardware platforms:

1. **AbstractDevice**: Base interface for device implementations (CPU, GPU, NPU, etc.)
2. **Context**: Encapsulates device-specific context and operations
3. **Command Queue**: Abstract representation of execution commands for asynchronous operations

This abstraction allows TNN to run on various platforms while maintaining the same high-level API.

```mermaid
graph TD
    subgraph "Device Types"
        CPU["DEVICE_NAIVE/ARM/X86"]
        GPU["DEVICE_OPENCL/METAL/CUDA"]
        NPU["DEVICE_HUAWEI_NPU/APPLE_NPU"]
    end
    
    subgraph "Device Abstraction"
        AbstractDevice["AbstractDevice"]
        Context["Context"]
        CommandQueue["Command Queue"]
    end
    
    AbstractDevice -- "Creates" --> Context
    Context -- "Provides" --> CommandQueue
    CPU -- "Implemented by" --> AbstractDevice
    GPU -- "Implemented by" --> AbstractDevice
    NPU -- "Implemented by" --> AbstractDevice
```

Sources: [source/tnn/core/default_network.cc:535-540](). [source/tnn/core/default_network.cc:77-81]()

## Layer Type System

TNN uses a registration-based system for layer types and implementations:

1. Layers are defined using macros like `DECLARE_LAYER` and `REGISTER_LAYER`
2. Layer accelerators are registered for specific device types
3. During initialization, the appropriate layer and accelerator are created based on the layer type and device

```mermaid
graph TD
    subgraph "Layer Registration"
        LayerCreatorMap["Global Layer Creator Map"]
        LayerCreator["Layer Creator"]
        BaseLayer["Base Layer"]
        ConvLayer["Conv Layer"]
        PoolLayer["Pool Layer"]
    end
    
    subgraph "Accelerator Registration"
        AccCreatorMap["Device Acc Creator Map"]
        AccCreator["Accelerator Creator"]
        AbstractLayerAcc["Abstract Layer Acc"]
        CpuConvAcc["CPU Conv Acc"]
        GpuConvAcc["GPU Conv Acc"]
    end
    
    LayerCreatorMap -- "Contains" --> LayerCreator
    LayerCreator -- "Creates" --> BaseLayer
    BaseLayer -- "Derived by" --> ConvLayer
    BaseLayer -- "Derived by" --> PoolLayer
    
    AccCreatorMap -- "Contains" --> AccCreator
    AccCreator -- "Creates" --> AbstractLayerAcc
    AbstractLayerAcc -- "Derived by" --> CpuConvAcc
    AbstractLayerAcc -- "Derived by" --> GpuConvAcc
```

Sources: [source/tnn/layer/base_layer.cc:296-311](). [source/tnn/core/abstract_layer_acc.h:129-143]()

## Runtime Modes

TNN supports different runtime modes for model execution:

1. **RUNTIME_MODE_NORMAL**: Standard inference mode
2. **RUNTIME_MODE_CONST_FOLD**: Constant folding optimization mode

Constant folding is a process that pre-computes parts of the network that depend only on constant inputs, improving inference performance.

Sources: [source/tnn/core/default_network.cc:109-114](). [source/tnn/layer/base_layer.cc:196-217]()

## Summary

The Core Runtime is the central execution engine of TNN, providing:

1. A layered architecture that separates model execution from device-specific implementations
2. Efficient memory management for optimal resource usage
3. Device abstraction for cross-platform compatibility
4. A comprehensive layer type system for supporting various neural network operations
5. Multiple runtime modes to optimize performance for different use cases

Understanding the Core Runtime is essential for effectively using TNN and potentially extending it with new features or optimizations.

---

# Page: Layer System

# Layer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/tnn/core/layer_type.cc](source/tnn/core/layer_type.cc)
- [source/tnn/core/layer_type.h](source/tnn/core/layer_type.h)
- [source/tnn/interpreter/layer_param.h](source/tnn/interpreter/layer_param.h)
- [tools/onnx2tnn/src/core/onnx2tnn.cc](tools/onnx2tnn/src/core/onnx2tnn.cc)
- [tools/onnx2tnn/src/core/onnx2tnn.h](tools/onnx2tnn/src/core/onnx2tnn.h)
- [tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_fuse_relu6.cc](tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_fuse_relu6.cc)

</details>



The Layer System in TNN forms the foundation of neural network operations by defining the various layer types, their parameters, and how they interact in the network architecture. This document explains the structure and organization of layers in TNN, how layer parameters are defined, and the extensive array of layer types supported by the framework.

For information about how layers are processed during runtime execution, see [Core Runtime](#2.1). For details about layer pattern matching and optimization, see [Graph Optimization](#2.3).

## Layer System Overview

The Layer System in TNN provides the building blocks for constructing neural networks. Each layer represents a specific operation (like convolution, pooling, or activation) and is defined by its type and parameters.

```mermaid
flowchart TB
    subgraph "TNN Layer System"
        LT["LayerType Enum"]
        LP["LayerParam Base Class"]
        SLP["Specialized Layer Params"]
        ONNX["ONNX Layer Conversion"]
        
        LP --> SLP
        LT --> ONNX
        SLP --> ONNX
    end
    
    subgraph "Network Construction"
        ModelImport["Model Import/Conversion"]
        NetworkDef["Network Definition"]
        LayerExec["Layer Execution"]
        
        ModelImport --> |"Creates"|NetworkDef
        NetworkDef --> |"Contains Layers"|LayerExec
    end
    
    ONNX --> ModelImport
    SLP --> NetworkDef
    LT --> NetworkDef
```

Sources: [source/tnn/interpreter/layer_param.h](), [source/tnn/core/layer_type.h](), [tools/onnx2tnn/src/core/onnx2tnn.cc]()

## Layer Parameters

The heart of the Layer System is the parameter structure hierarchy. All layer parameters inherit from the base `LayerParam` class, which provides common attributes and functionality.

### Base LayerParam Structure

The `LayerParam` struct defines the common attributes shared by all layers:

```mermaid
classDiagram
    class LayerParam {
        +string type
        +string name
        +bool quantized
        +bool dynamic_range_quantized
        +size_t weight_data_size
        +set<string> extra_config
        +Copy() shared_ptr<LayerParam>
    }
```

Sources: [source/tnn/interpreter/layer_param.h:43-58]()

The base `LayerParam` structure includes:
- `type`: The layer type string identifier
- `name`: The layer name
- `quantized`: Flag indicating if the layer is quantized
- `dynamic_range_quantized`: Flag for dynamic range quantization
- `weight_data_size`: Size of weight data (used for NCNN parameter format)
- `extra_config`: A set of additional configuration options

### PARAM_COPY Mechanism

TNN implements a standardized parameter copying mechanism using the `PARAM_COPY` macro. This macro defines a `Copy()` method for each layer parameter class, ensuring consistent parameter handling across all layer types:

```
#define PARAM_COPY(param_type)                                                
public:                                                                      
    virtual std::shared_ptr<LayerParam> Copy() {                             
        std::shared_ptr<LayerParam> param(new param_type());                 
        param_type* param_ptr = dynamic_cast<param_type*>(param.get());      
        if (nullptr == param_ptr) {                                          
            LOGE("dynamic cast to %s failed\n", #param_type);                
            return nullptr;                                                  
        }                                                                    
        *param_ptr = *this;                                                  
        return param;                                                        
    }
```

Sources: [source/tnn/interpreter/layer_param.h:30-41]()

### Specialized Layer Parameters

TNN defines specialized parameter structures for each type of layer. Each structure inherits from `LayerParam` and adds specific parameters relevant to its operation. For example:

```mermaid
classDiagram
    LayerParam <|-- ConvLayerParam
    LayerParam <|-- PoolingLayerParam
    LayerParam <|-- BatchNormLayerParam
    LayerParam <|-- ActivationParams
    
    class ConvLayerParam {
        +int pad_type
        +int input_channel
        +int output_channel
        +vector<int> pads
        +vector<int> kernels
        +vector<int> strides
        +vector<int> dialations
        +int group
        +int bias
        +int activation_type
        +int fusion_type
    }
    
    class PoolingLayerParam {
        +int pool_type
        +int pad_type
        +int ceil_mode
        +vector<int> pads
        +vector<int> kernels
        +vector<int> strides
        +int is_adaptive_pool
        +int is_global_pool
    }
    
    class BatchNormLayerParam {
        +int channels
        +float eps
        +int is_instance_norm
    }
    
    class ActivationParams {
        <<Interface>>
        Various activation parameters
    }
```

Sources: [source/tnn/interpreter/layer_param.h:73-208](), [source/tnn/interpreter/layer_param.h:120-140](), [source/tnn/interpreter/layer_param.h:153-176]()

## Layer Types

TNN supports a wide range of layer types, categorized by their functional purpose. The `LayerType` enumeration in `layer_type.h` defines all supported layer types.

### Layer Type Categories

```mermaid
flowchart TB
    subgraph "TNN Layer Types"
        direction TB
        
        Conv["Convolution Layers
        - LAYER_CONVOLUTION
        - LAYER_CONVOLUTION_1D
        - LAYER_CONVOLUTION_3D
        - LAYER_DECONVOLUTION"]
        
        Pool["Pooling Layers
        - LAYER_POOLING
        - LAYER_POOLING_1D
        - LAYER_POOLING_3D
        - LAYER_ROIPOOLING"]
        
        Norm["Normalization Layers
        - LAYER_BATCH_NORM
        - LAYER_LAYER_NORM
        - LAYER_GROUP_NORM
        - LAYER_INSTANCE_NORM"]
        
        Act["Activation Layers
        - LAYER_RELU
        - LAYER_RELU6
        - LAYER_SIGMOID
        - LAYER_TANH
        - LAYER_PRELU"]
        
        Reshape["Shape Manipulation
        - LAYER_RESHAPE
        - LAYER_FLATTEN
        - LAYER_SQUEEZE
        - LAYER_UNSQUEEZE
        - LAYER_PERMUTE"]
    end
```

Sources: [source/tnn/core/layer_type.h:29-244]()

### Layer Type Mapping

TNN uses a global map to convert between string representations of layer types and their corresponding enum values. This mapping is critical for model loading and conversion.

```cpp
static std::map<std::string, LayerType> global_layer_type_map = {
    {"Convolution", LAYER_CONVOLUTION},
    {"BatchNormalization", LAYER_BATCH_NORM},
    {"Softmax", LAYER_SOFTMAX},
    {"Pooling", LAYER_POOLING},
    {"ReLU", LAYER_RELU},
    // ... many more mappings
};

LayerType GlobalConvertLayerType(std::string layer_type_str) {
    if (global_layer_type_map.count(layer_type_str) > 0) {
        return global_layer_type_map[layer_type_str];
    } else {
        return LAYER_NOT_SUPPORT;
    }
}
```

Sources: [source/tnn/core/layer_type.cc:24-270](), [source/tnn/core/layer_type.cc:272-278]()

## Layer Definitions and Attributes

### Activation Types

The Layer System defines several activation types that can be integrated with other layers (such as convolution):

| Activation Type | Value | Description |
|-----------------|-------|-------------|
| ActivationType_None | 0x0000 | No activation |
| ActivationType_ReLU | 0x0001 | ReLU activation |
| ActivationType_ReLU6 | 0x0002 | ReLU6 activation (min(max(x, 0), 6)) |
| ActivationType_SIGMOID_MUL | 0x0100 | Sigmoid multiplication |

Sources: [source/tnn/interpreter/layer_param.h:60-65]()

### Fusion Types

Fusion types define how layers can be combined for optimized execution:

| Fusion Type | Value | Description |
|-------------|-------|-------------|
| FusionType_None | 0x0000 | No fusion |
| FusionType_Conv_Add_Activation | 0x0001 | Fused Conv + Add + Activation |
| FusionType_Conv_Activation_Add | 0x0002 | Fused Conv + Activation + Add |

Sources: [source/tnn/interpreter/layer_param.h:67-71]()

### Broadcast Types

For element-wise operations, TNN defines broadcast types to handle tensors of different shapes:

```mermaid
classDiagram
    class BroadcastType {
        <<enumeration>>
        BroadcastTypeUnknown = -1
        BroadcastTypeNormal = 0
        BroadcastTypeSingle = 1
        BroadcastTypeChannel = 2
        BroadcastTypeElement = 3
        BroadcastTypeHeightWidth = 4
        BroadcastTypeWidth = 5
        BroadcastTypeGeneral = 6
        BroadcastTypeChannelHeight = 7
        BroadcastTypeChannelWidth = 8
    }
```

Sources: [source/tnn/interpreter/layer_param.h:401-422]()

## Layer Parameter Implementation Patterns

The Layer System uses consistent patterns for implementing layer parameters. Most specialized parameter structures follow this pattern:

1. Inherit from `LayerParam` or another intermediate parameter class
2. Define layer-specific parameters
3. Include the `PARAM_COPY` macro to enable parameter copying

Example from `ConvLayerParam`:

```cpp
struct ConvLayerParam : public LayerParam {
    int pad_type = -1;
    // input channels of blob, devide by group
    int input_channel = 0;
    // the total output channels of blob, not devide by group
    int output_channel = 0;
    //[w_begin w_end h_begin h_end d_begin d_end]
    std::vector<int> pads;
    // order [w h d]
    std::vector<int> kernels;
    // order [w h d]
    std::vector<int> strides;
    // order [w h d]
    std::vector<int> dialations;
    int group           = 1;
    int bias            = 0;
    int activation_type = ActivationType_None;
    int fusion_type     = FusionType_None;

    PARAM_COPY(ConvLayerParam)
};
```

Sources: [source/tnn/interpreter/layer_param.h:120-140]()

## Model Conversion and Layer Parameter Population

When converting models from other frameworks like ONNX to TNN, the Layer System plays a crucial role in parameter mapping and transformation.

```mermaid
flowchart LR
    subgraph "ONNX to TNN Conversion"
        ONNX["ONNX Model"] --> |"Extract Blobs & Weights"| Extract["Extract Layer Info"]
        Extract --> |"Map Layers"| TNNLayers["TNN Layer Parameters"]
        TNNLayers --> |"Write Proto"| TNNProto["TNN Proto File"]
        TNNLayers --> |"Write Model"| TNNModel["TNN Model File"]
    end
    
    subgraph "Layer Optimization"
        TNNLayers --> |"Before Writing"| Fuse["Fuse Layers"]
        Fuse --> |"Optimize"| OptLayers["Optimized Layer Structure"]
        OptLayers --> TNNProto
    end
```

Sources: [tools/onnx2tnn/src/core/onnx2tnn.cc:120-162](), [tools/onnx2tnn/src/core/onnx2tnn.cc:530-563]()

### Layer Fusion Example

The Layer System enables optimization through layer fusion. For example, converting a sequence of operations into a more efficient ReLU6 layer:

```cpp
// Convert sequence: Relu - Affine - Affine - Clip - Affine to a single Clip (ReLU6)
node_affine_2->set_op_type("Clip");
auto attr_min = node_affine_2->add_attribute();
attr_min->set_name("min");
attr_min->set_f(0);
auto attr_max = node_affine_2->add_attribute();
attr_max->set_name("max");
attr_max->set_f(6);
node_affine_2->set_input(0, node_relu->input(0));
```

Sources: [tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_fuse_relu6.cc:103-110]()

## Relationship with Other TNN Components

The Layer System interfaces with several other components in the TNN framework:

1. **Core Runtime System**: Uses layer parameters to instantiate and execute actual layer operations
2. **Graph Optimization System**: Analyzes and optimizes networks based on layer types and parameters
3. **Model Conversion Pipeline**: Maps layers from other frameworks to TNN's layer system
4. **Hardware Acceleration Backends**: Implements layer operations for different hardware platforms

Sources: [tools/onnx2tnn/src/core/onnx2tnn.cc](), [source/tnn/core/layer_type.h]()

## Summary

The Layer System in TNN provides a comprehensive and extensible foundation for neural network operations. Through its well-defined parameter structures, extensive layer type support, and consistent implementation patterns, it enables efficient model representation, conversion, and optimization. This system is central to TNN's ability to support a wide range of neural network architectures and operations.

---

# Page: Graph Optimization

# Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/tnn/optimizer/graph_matcher/README.MD](source/tnn/optimizer/graph_matcher/README.MD)
- [source/tnn/optimizer/graph_matcher/common.cc](source/tnn/optimizer/graph_matcher/common.cc)
- [source/tnn/optimizer/graph_matcher/common.h](source/tnn/optimizer/graph_matcher/common.h)
- [source/tnn/optimizer/graph_matcher/graph_matcher.cc](source/tnn/optimizer/graph_matcher/graph_matcher.cc)
- [source/tnn/optimizer/graph_matcher/graph_matcher.h](source/tnn/optimizer/graph_matcher/graph_matcher.h)
- [source/tnn/optimizer/graph_matcher/graph_parser.cc](source/tnn/optimizer/graph_matcher/graph_parser.cc)
- [source/tnn/optimizer/graph_matcher/graph_parser.h](source/tnn/optimizer/graph_matcher/graph_parser.h)
- [source/tnn/optimizer/graph_matcher/ir.cc](source/tnn/optimizer/graph_matcher/ir.cc)
- [source/tnn/optimizer/graph_matcher/ir.h](source/tnn/optimizer/graph_matcher/ir.h)
- [source/tnn/optimizer/graph_matcher/lexer.cc](source/tnn/optimizer/graph_matcher/lexer.cc)
- [source/tnn/optimizer/graph_matcher/lexer.h](source/tnn/optimizer/graph_matcher/lexer.h)
- [source/tnn/optimizer/graph_matcher/logger.cc](source/tnn/optimizer/graph_matcher/logger.cc)
- [source/tnn/optimizer/graph_matcher/logger.h](source/tnn/optimizer/graph_matcher/logger.h)
- [source/tnn/optimizer/graph_matcher/text_graph_parser.cc](source/tnn/optimizer/graph_matcher/text_graph_parser.cc)
- [source/tnn/optimizer/graph_matcher/text_graph_parser.h](source/tnn/optimizer/graph_matcher/text_graph_parser.h)
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc](source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc)
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.h](source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.h)
- [source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc](source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc)
- [test/matcher_test/main.cc](test/matcher_test/main.cc)

</details>



The Graph Optimization system in TNN provides mechanisms for analyzing, transforming, and optimizing neural network computation graphs. This page describes the architecture and components of the graph optimization framework, which allows for pattern matching and replacement within model graphs to improve inference performance.

## 1. Graph Optimization Architecture

The graph optimization system is built around several key components that work together to enable pattern-based graph transformations.

```mermaid
flowchart TD
    subgraph "Graph Representation"
        IR["Intermediate Representation (IR)"]
        Graph["Graph"]
        Node["Node"]
        Edge["Edge"]
        Tensor["Tensor"]
    end

    subgraph "Pattern Matching"
        GraphMatcher["GraphMatcher"]
        AnchorGraph["AnchorGraph"]
        Clustering["Clustering"]
    end

    subgraph "Graph Transformation"
        Rewrite["Graph::rewrite()"]
        Generator["Graph Generator"]
    end

    subgraph "Parsing"
        TextParser["TextGraphParser"]
        GraphParser["GraphParser"]
    end

    subgraph "Optimizers"
        MatMulToConv["NetOptimizerConvertMatMulToConv"]
        FuseConvAct["NetOptimizerFuseConvActivation"]
        OtherOpts["Other Optimizers"]
    end

    IR --> Graph
    Graph --> Node
    Graph --> Edge
    Graph --> Tensor
    
    GraphMatcher --> AnchorGraph
    GraphMatcher --> Clustering
    
    TextParser --> Graph
    GraphParser --> Graph
    
    Graph --> Rewrite
    AnchorGraph --> Rewrite
    Generator --> Rewrite
    
    MatMulToConv --> GraphMatcher
    FuseConvAct --> GraphMatcher
    OtherOpts --> GraphMatcher
```

Sources:
- [source/tnn/optimizer/graph_matcher/ir.h]()
- [source/tnn/optimizer/graph_matcher/graph_matcher.h]()
- [source/tnn/optimizer/graph_matcher/graph_parser.h]()
- [source/tnn/optimizer/graph_matcher/text_graph_parser.h]()
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.h]()

## 2. Intermediate Representation

The foundation of the graph optimization system is the Intermediate Representation (IR), which provides data structures for representing computation graphs.

### 2.1 Core Components

```mermaid
classDiagram
    class Graph {
        +nodes: vector~Node~
        +edges: vector~Edge~
        +placeholders: vector~Node~
        +tensors: vector~Tensor~
        +fromInterpreted()
        +rewrite()
        +reBuildTensorIndex()
        +topologicalSort()
        +sanityCheck()
    }
    
    class Node {
        +info: LayerInfo
        +output_edges: vector~Edge~
        +input_edges: vector~Edge~
        +graph: weak_ptr~Graph~
        +sanityCheck()
        +addInput()
        +addOutputEdge()
        +addInputEdge()
    }
    
    class Edge {
        +src: Node*
        +dst: Node*
        +tensor_name: string
    }
    
    class Tensor {
        +name: string
        +data_type: DataType
        +format: DataFormat
        +dims: DimsVector
    }
    
    Graph "1" --> "*" Node
    Graph "1" --> "*" Edge
    Graph "1" --> "*" Tensor
    Node "1" --> "*" Edge
    Edge "1" --> "1" Node : src
    Edge "1" --> "1" Node : dst
```

Sources:
- [source/tnn/optimizer/graph_matcher/ir.h:35-288]()
- [source/tnn/optimizer/graph_matcher/ir.cc:30-924]()

### 2.2 Main Data Structures

1. **Graph**: Represents a computation graph with nodes, edges, and tensors.
   - Maintains indices for fast lookups: `tensor_2_node`, `tensor_2_edge`, `tensor_map`
   - Supports operations like `topologicalSort()`, `sanityCheck()`, and `rewrite()`

2. **Node**: Represents an operation or placeholder in the graph.
   - Contains a `LayerInfo` with type, name, inputs, outputs, and parameters
   - Tracks input and output edges

3. **Edge**: Represents a data flow from one node to another.
   - Contains source node, destination node, and tensor name

4. **Tensor**: Represents a tensor with name, data type, format, and dimensions.

Sources:
- [source/tnn/optimizer/graph_matcher/ir.h:46-135]()
- [source/tnn/optimizer/graph_matcher/ir.cc:60-135]()

## 3. Graph Matching and Transformation

The graph optimization system uses pattern matching to identify subgraphs that can be optimized and transforms them into more efficient implementations.

### 3.1 Matching Process

```mermaid
sequenceDiagram
    participant G as Graph
    participant M as GraphMatcher
    participant A as AnchorGraph
    participant C as Clustering
    
    G->>G: rewrite(pattern, generator)
    G->>M: match(graph, pattern, results)
    loop For each node in graph
        M->>A: matchUp(node, pattern)
        A->>A: backTrace(recursion)
        A->>A: allStructualMatchedNodes()
    end
    M->>C: clustering(matches)
    loop For each cluster
        G->>A: formalize()
        G->>G: generator(anchor_graph)
        G->>G: embed(heir_graph, anchor_graph)
    end
```

Sources:
- [source/tnn/optimizer/graph_matcher/graph_matcher.cc:352-416]()
- [source/tnn/optimizer/graph_matcher/ir.cc:702-761]()

### 3.2 Key Components

1. **GraphMatcher**: Core matching engine that identifies subgraph patterns.

2. **AnchorGraph**: Represents a matched subgraph within the original graph.
   - Records matched nodes and their correspondence to pattern nodes
   - Provides access to inputs and outputs of the subgraph

3. **Clustering**: Groups matched subgraphs that share nodes to avoid conflicts.

4. **Graph Generator**: A user-provided function that creates a replacement graph for each matched subgraph.

Sources:
- [source/tnn/optimizer/graph_matcher/graph_matcher.h:34-147]()
- [source/tnn/optimizer/graph_matcher/graph_matcher.cc:38-133]()

### 3.3 Transformation Process

The transformation process involves:

1. Matching a pattern graph against the original graph
2. Clustering matched subgraphs to avoid conflicts
3. Generating replacement graphs for each matched subgraph
4. Embedding the replacement graphs into the original graph

This is implemented in the `Graph::rewrite()` method, which is the main entry point for graph optimization.

Sources:
- [source/tnn/optimizer/graph_matcher/ir.cc:702-761]()
- [source/tnn/optimizer/graph_matcher/ir.cc:926-1124]()

## 4. Pattern Definition

TNN supports multiple ways to define patterns for graph matching.

### 4.1 Text-Based Pattern Definition

TNN provides a text-based format for defining graph patterns, which is easier to write and understand than code-based patterns.

Example:
```
Convolution@conv
AnyType@act
```

This pattern matches a Convolution node followed by any activation function, with the Convolution node labeled as "conv" and the activation node labeled as "act".

The TextGraphParser parses these patterns into a Graph representation for matching.

Sources:
- [source/tnn/optimizer/graph_matcher/text_graph_parser.h:30-122]()
- [source/tnn/optimizer/graph_matcher/text_graph_parser.cc:28-385]()
- [source/tnn/optimizer/graph_matcher/README.MD:95-147]()

### 4.2 SSA-Style Pattern Definition

TNN also supports a more formal SSA (Static Single Assignment) style pattern definition:

Example:
```
graph(%in):
    %matmul_out = MatMul(%in)
    %out = Add(%matmul_out)
    return (%out)
```

This pattern matches a MatMul operation followed by an Add operation.

The GraphParser parses these patterns into a Graph representation for matching.

Sources:
- [source/tnn/optimizer/graph_matcher/graph_parser.h:15-91]()
- [source/tnn/optimizer/graph_matcher/graph_parser.cc:18-378]()
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc:81-87]()

## 5. Built-in Optimizations

TNN includes several built-in optimizations that use the graph optimization framework.

### 5.1 MatMul to Conv Conversion

```mermaid
flowchart LR
    subgraph "Original Pattern"
        InA["Input"]
        MM["MatMul"]
        AddA["Add"]
        InA --> MM
        MM --> AddA
    end
    
    subgraph "Optimized Pattern"
        InB["Input"]
        Reshape1["Reshape"]
        Permute1["Permute"]
        Conv["Conv1x1"]
        Permute2["Permute"]
        Shape["Shape"]
        Slice["Slice"]
        Concat["Concat"]
        Reshape2["Reshape"]
        
        InB --> Reshape1
        InB --> Shape
        Reshape1 --> Permute1
        Permute1 --> Conv
        Conv --> Permute2
        Shape --> Slice
        Slice --> Concat
        Permute2 --> Reshape2
        Concat --> Reshape2
    end
```

This optimization converts MatMul operations to 1x1 Convolutions, which can be more efficiently executed on ARM devices.

Sources:
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc:15-253]()
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc:47-166]()

### 5.2 Conv-Activation Fusion

```mermaid
flowchart LR
    subgraph "Original Pattern"
        InA["Input"]
        ConvA["Convolution"]
        ActA["Activation (ReLU, ReLU6, Sigmoid, etc.)"]
        InA --> ConvA
        ConvA --> ActA
    end
    
    subgraph "Optimized Pattern"
        InB["Input"]
        ConvB["Convolution with fused activation"]
        InB --> ConvB
    end
```

This optimization fuses Convolution operations with subsequent activation functions, reducing memory bandwidth and improving performance.

Sources:
- [source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc:15-141]()
- [source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc:60-137]()

## 6. Using the Graph Optimization Framework

### 6.1 Creating a Custom Optimizer

To create a custom optimizer using the graph optimization framework:

1. Define a pattern graph using TextGraphParser or GraphParser
2. Implement a graph generator function that creates a replacement graph for matched subgraphs
3. Call `graph->rewrite(pattern, generator)` to perform the optimization

Example pattern matching and rewriting code:

```cpp
// Define pattern
std::vector<std::string> text_graph_pattern = {
    "Convolution@conv",
    "AnyType@act",
};

TextGraphParser parser;
std::shared_ptr<Graph> pattern = nullptr;
if (parser.parseFromString(text_graph_pattern)) {
    pattern = parser.getGraph();
}

// Define generator function
auto gen = [&](std::shared_ptr<AnchorGraph> in) -> std::shared_ptr<Graph> {
    // Create replacement graph
    auto g = std::make_shared<Graph>();
    auto in_name = "input_1";
    auto in1 = g->getNodeOrCreatePlaceHolder(in_name);
    
    // Create optimized node
    g->createNode(LAYER_CONVOLUTION, {in_name}, {"optimized_node"});
    
    return g;
};

// Apply optimization
graph->rewrite(pattern, gen);
```

Sources:
- [source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc:73-136]()
- [test/matcher_test/main.cc:102-140]()

### 6.2 Debug Support

The graph optimization framework includes comprehensive logging and debugging support:

1. Set the logger verbosity level:
   ```cpp
   TNN_NS::Logger::instance().set_verbose_level("D");
   ```

2. Dump graphs to proto files:
   ```cpp
   std::ofstream f("graph.tnnproto");
   graph->dump(f);
   ```

3. Check graph validity:
   ```cpp
   Status status = graph->sanityCheck();
   ```

Sources:
- [source/tnn/optimizer/graph_matcher/logger.h:36-232]()
- [source/tnn/optimizer/graph_matcher/logger.cc:35-156]()
- [source/tnn/optimizer/graph_matcher/README.MD:150-161]()

## 7. Integration with TNN Framework

The graph optimization system integrates with the broader TNN framework as part of the model conversion and optimization pipeline.

```mermaid
flowchart TD
    subgraph "Model Import"
        ONNX["ONNX Model"]
        TF["TensorFlow Model"]
        TFLite["TFLite Model"]
        Caffe["Caffe Model"]
    end
    
    subgraph "TNN Model Representation"
        NetStructure["NetStructure"]
        NetResource["NetResource"]
        Graph["Graph IR"]
    end
    
    subgraph "Graph Optimization"
        Patterns["Pattern Graphs"]
        Optimizers["Network Optimizers"]
        Transforms["Graph Transformations"]
    end
    
    subgraph "Runtime Execution"
        Instance["TNN Instance"]
        Backends["Hardware Backends"]
    end
    
    ONNX --> NetStructure
    TF --> NetStructure
    TFLite --> NetStructure
    Caffe --> NetStructure
    
    NetStructure --> Graph
    NetResource --> Graph
    
    Graph --> Optimizers
    Patterns --> Optimizers
    Optimizers --> Transforms
    Transforms --> Graph
    
    Graph --> NetStructure
    Graph --> NetResource
    
    NetStructure --> Instance
    NetResource --> Instance
    Instance --> Backends
```

Sources:
- [source/tnn/optimizer/net_optimizer_convert_matmul_to_conv.cc:68-247]()
- [source/tnn/optimizer/net_optimizer_fuse_conv_activation.cc:61-136]()

## 8. Summary

The Graph Optimization system in TNN is a powerful framework for pattern-based graph transformations. It enables optimizations that can significantly improve model performance across different hardware platforms. Key features include:

- Flexible pattern definition through text-based and SSA-style formats
- Comprehensive graph matching and transformation capabilities
- Built-in optimizations like MatMul to Conv conversion and Conv-Activation fusion
- Extensible architecture for implementing custom optimizations

By leveraging these capabilities, TNN can efficiently run neural networks on a variety of hardware platforms with optimized performance.

Sources:
- [source/tnn/optimizer/graph_matcher/README.MD:1-161]()
- [source/tnn/optimizer/graph_matcher/ir.h:15-288]()
- [source/tnn/optimizer/graph_matcher/graph_matcher.h:15-154]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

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
- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu](source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.h](source/tnn/device/cuda/acc/cuda_conv_layer_acc.h)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h)
- [source/tnn/device/x86/acc/Float4.h](source/tnn/device/x86/acc/Float4.h)
- [source/tnn/device/x86/acc/Float8.h](source/tnn/device/x86/acc/Float8.h)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc](source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.h](source/tnn/device/x86/acc/compute/jit/conv_data_packing.h)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h)
- [source/tnn/device/x86/acc/compute/x86_compute.cc](source/tnn/device/x86/acc/compute/x86_compute.cc)
- [source/tnn/device/x86/acc/compute/x86_compute.h](source/tnn/device/x86/acc/compute/x86_compute.h)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc)
- [source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc](source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.cc](source/tnn/device/x86/acc/x86_pool_layer_acc.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.h](source/tnn/device/x86/acc/x86_pool_layer_acc.h)
- [source/tnn/device/x86/acc/x86_prelu_layer_acc.cc](source/tnn/device/x86/acc/x86_prelu_layer_acc.cc)
- [source/tnn/device/x86/x86_util.cc](source/tnn/device/x86/x86_util.cc)
- [source/tnn/device/x86/x86_util.h](source/tnn/device/x86/x86_util.h)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h)
- [source/tnn/network/tensorrt/tensorrt_blob_manager.cc](source/tnn/network/tensorrt/tensorrt_blob_manager.cc)
- [source/tnn/network/tensorrt/tensorrt_network.cc](source/tnn/network/tensorrt/tensorrt_network.cc)
- [source/tnn/network/tensorrt/tensorrt_network.h](source/tnn/network/tensorrt/tensorrt_network.h)
- [source/tnn/network/tensorrt/tensorrt_tensor.h](source/tnn/network/tensorrt/tensorrt_tensor.h)
- [source/tnn/network/tensorrt/utils.cc](source/tnn/network/tensorrt/utils.cc)
- [source/tnn/network/tensorrt/utils.h](source/tnn/network/tensorrt/utils.h)

</details>



This page describes the hardware acceleration capabilities within TNN, including the supported hardware architectures, implementation details, and optimization techniques. TNN offers a rich framework for accelerating neural network inference across diverse hardware platforms through specialized backends and computation optimizations.

## Overview

TNN provides multiple hardware acceleration options to ensure optimal performance across different platforms. The framework abstracts hardware-specific code, allowing developers to deploy the same model across various devices while taking advantage of hardware-specific optimizations.

```mermaid
graph TD
    subgraph "TNN Hardware Acceleration Structure"
        App["Application"] --> TNNInterface["TNN API"]
        
        TNNInterface --> DeviceSelector["Device Selector"]
        
        DeviceSelector --> CPUAcc["CPU Acceleration"]
        DeviceSelector --> GPUAcc["GPU Acceleration"]
        DeviceSelector --> NPUAcc["NPU Acceleration"]
        
        CPUAcc --> ARMOpt["ARM NEON Optimizations"]
        CPUAcc --> X86Opt["X86 SIMD Optimizations"]
        
        GPUAcc --> OpenCLOpt["OpenCL (Mali/Adreno)"]
        GPUAcc --> MetalOpt["Metal (Apple GPU)"]
        GPUAcc --> CUDAOpt["CUDA (NVIDIA GPU)"]
        GPUAcc --> TensorRTOpt["TensorRT (NVIDIA GPU)"]
        
        NPUAcc --> HuaweiNPU["Huawei NPU"]
        NPUAcc --> AppleNPU["Apple Neural Engine"]
    end
```

Sources: [README.md:70-80](), [source/tnn/network/tensorrt/tensorrt_network.cc:76-145]()

## Supported Hardware Platforms

TNN supports a wide range of hardware acceleration platforms:

| Platform | Acceleration Mechanism | Supported Precision |
|----------|------------------------|---------------------|
| ARM CPU | NEON SIMD instructions | FP32, FP16, INT8 |
| X86 CPU | SSE/AVX SIMD instructions | FP32, INT8 |
| Mali GPU | OpenCL | FP32, FP16 |
| Adreno GPU | OpenCL | FP32, FP16 |
| Apple GPU | Metal | FP32, FP16 |
| NVIDIA GPU | CUDA/TensorRT | FP32, FP16, INT8 |
| Huawei NPU | Dedicated NPU API | - |
| Apple NPU | Core ML | - |

Sources: [README.md:52-81]()

## X86 SIMD Acceleration

For X86 platforms, TNN leverages SIMD (Single Instruction, Multiple Data) capabilities through optimized implementations:

```mermaid
graph TD
    subgraph "X86 SIMD Architecture"
        X86Compute["X86 Compute Functions"]
        
        X86Compute --> SIMD["SIMD Data Types"]
        X86Compute --> CoreOps["Core Operations"]
        
        SIMD --> Float4["Float4 (SSE - 128-bit)"]
        SIMD --> Float8["Float8 (AVX - 256-bit)"]
        
        CoreOps --> PoolingOps["Pooling Operations"]
        CoreOps --> MatrixOps["Matrix Operations"]
        CoreOps --> ConvOps["Convolution Operations"]
        CoreOps --> ElementwiseOps["Elementwise Operations"]
        
        PoolingOps --> MaxPool["X86_MAX_POOLING/X86MaxPooling"]
        PoolingOps --> AvgPool["X86_AVERAGE_POOLING/X86AvgPooling"]
        
        MatrixOps --> MatMul["X86_matrixMul"]
        MatrixOps --> Im2Col["X86_IM2COL/X86_COL2IM"]
        
        ConvOps --> Conv1x1["1x1 Convolution"]
        ConvOps --> ConvDepthwise["Depthwise Convolution"]
        ConvOps --> ConvCommon["General Convolution"]
        
        ElementwiseOps --> FMA["X86_FMA (Fused Multiply-Add)"]
        ElementwiseOps --> Reduce["X86_REDUCE_CALCULATE"]
    end
```

The Float4 and Float8 classes provide vector operations using SSE and AVX instructions respectively. These SIMD-optimized operations handle parallel computations on multiple data elements simultaneously.

### Key SIMD Optimizations:

- **Float4**: Implements 128-bit SIMD operations using SSE instructions
- **Float8**: Implements 256-bit SIMD operations using AVX instructions
- **Vectorized Operation Support**: Includes add, subtract, multiply, divide, max, min, and fused operations
- **Specialized Pool Operations**: Optimized implementations for max and average pooling

Sources: [source/tnn/device/x86/acc/Float4.h:80-307](), [source/tnn/device/x86/acc/Float8.h:30-232](), [source/tnn/device/x86/acc/compute/x86_compute.cc:31-355]()

## CUDA Acceleration

TNN leverages CUDA for NVIDIA GPU acceleration, providing optimized implementations of neural network operations:

```mermaid
graph TD
    subgraph "CUDA Acceleration Structure"
        CudaContext["CudaContext"]
        CudaDevice["CudaDevice"]
        
        CudaLayerAcc["CudaLayerAcc (Base Class)"]
        
        CudaLayerAcc --> CudaConvAcc["CudaConvLayerAcc"]
        CudaLayerAcc --> CudaPoolAcc["CudaPoolingLayerAcc"]
        CudaLayerAcc --> OtherCudaLayers["Other CUDA Layer Implementations"]
        
        CudaConvAcc --> cuDNN["cuDNN Convolution"]
        CudaPoolAcc --> PoolingKernels["CUDA Kernels"]
        CudaPoolAcc --> cuDNNPool["cuDNN Pooling"]
    end
```

CUDA acceleration in TNN uses both:
- Custom CUDA kernels for specific operations
- cuDNN library for highly optimized implementations of common deep learning operations

Sources: [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu:28-147](), [source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu:22-143]()

## TensorRT Integration

For maximum performance on NVIDIA GPUs, TNN integrates with TensorRT, which provides highly optimized implementations with graph-level optimizations:

```mermaid
flowchart TD
    subgraph "TensorRT Integration Flow"
        ModelConversion["Model Conversion"]
        --> TensorRTNetwork["TensorRTNetwork_"]
        --> SerializedModel["Serialized TensorRT Engine"]
        
        TensorRTNetwork --> BuilderConfig["TensorRT Builder Config"]
        TensorRTNetwork --> Layers["Network Layers"]
        
        BuilderConfig --> PrecisionMode["Precision Mode (FP32/FP16/INT8)"]
        BuilderConfig --> Workspace["Workspace Memory"]
        BuilderConfig --> Optimization["Optimization Profiles"]
        
        Layers --> StandardOps["Standard TensorRT Layers"]
        Layers --> PluginOps["Custom Plugin Layers"]
        
        StandardOps --> ConvLayer["Convolution"]
        StandardOps --> PoolLayer["Pooling"]
        StandardOps --> ElementwiseLayer["Elementwise Operations"]
        
        PluginOps --> TensorRTPluginLayerBuilder["TensorRTPluginLayerBuilder"]
        
        SerializedModel --> EngineCache["Engine Cache"]
        SerializedModel --> Context["TensorRT Execution Context"]
        Context --> Forward["Forward Execution"]
    end
```

### TensorRT Implementation Details:

- **TensorRTNetwork**: Implements the TNN network interface using TensorRT backend
- **Layer Builders**: Convert TNN layers to TensorRT layers
  - Standard layer builders for operations directly supported by TensorRT
  - Plugin layer builders for custom operations
- **Execution Context**: Manages memory and performs inference
- **Engine Serialization**: Caches optimized models to disk for faster loading
- **Precision Control**: Supports FP32, FP16, and INT8 precision
- **Dynamic Shapes**: Supports models with variable input dimensions

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:33-145](), [source/tnn/network/tensorrt/tensorrt_network.cc:207-475](), [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc:15-187]()

## Advanced Optimization Techniques

TNN employs several optimization techniques across hardware backends:

### 1. Low Precision Computation

TNN supports different precision modes to accelerate computation:

- **FP16 Mode**: Half-precision floating-point reduces memory bandwidth and storage requirements
- **INT8 Mode**: 8-bit integer quantization significantly improves performance with minimal accuracy loss
- **Mixed Precision**: Uses different precision for different parts of the network

```mermaid
graph TD
    subgraph "INT8 Quantization Flow in TensorRT Backend"
        Input["Input Data (FP32)"]
        --> InputQuant["Input Quantization Layer"]
        --> INT8Operations["INT8 Accelerated Operations"]
        --> OutputDequant["Output Dequantization Layer"]
        --> Output["Output Data (FP32)"]
        
        ScaleValues["Quantization Scale Values"]
        --> InputQuant
        ScaleValues --> OutputDequant
    end
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:400-573](), [README.md:60-65]()

### 2. Memory Optimization

TNN optimizes memory usage to minimize footprint:

- **Memory Pool**: Reuses memory between non-dependent operations
- **Cross-Model Memory**: Allows multiple models to share memory
- **Shared Memory Mode**: Different sharing strategies for different scenarios

```mermaid
graph TD
    subgraph "Memory Management"
        BlobManager["TensorRTBlobManager"]
        --> MemoryMode["Memory Sharing Mode"]
        
        MemoryMode --> DefaultMode["DEFAULT_SHARE_MEMORY_MODE"]
        MemoryMode --> ShareOneThread["SHARE_MEMORY_MODE_SHARE_ONE_THREAD"]
        MemoryMode --> ShareFromExternal["SHARE_MEMORY_MODE_SET_FROM_EXTERNAL"]
        
        BlobManager --> MemoryAllocation["Memory Allocation"]
        BlobManager --> ContextMemory["TensorRT Context Memory"]
    end
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:464-494](), [README.md:66-69]()

### 3. Operation Fusion

TNN can combine multiple small operations into a single optimized operation, reducing memory access and kernel launch overhead.

### 4. Convolution Algorithm Selection

Different convolution algorithms are selected based on kernel size, input size, and hardware characteristics:

- **Winograd**: For small filter sizes
- **Direct Convolution**: For certain filter shapes
- **GEMM-based**: For others

Sources: [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc:15-72](), [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc:15-61](), [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc:15-50]()

## Execution Flow with Hardware Acceleration

The following diagram shows how a model is executed with hardware acceleration:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant TNN as "TNN Framework"
    participant Device as "Hardware Device"
    participant BlobMgr as "Blob Manager"
    participant Accel as "Hardware Accelerator"
    
    App->>TNN: Create Instance
    App->>TNN: Init(NetworkConfig, ModelConfig)
    TNN->>Device: Select Device (CPU/GPU/NPU)
    TNN->>BlobMgr: Initialize Memory
    App->>TNN: SetInputMat(input_data)
    TNN->>BlobMgr: Convert Mat to Blob
    App->>TNN: Forward()
    TNN->>Accel: Execute Layer Operations
    Accel->>BlobMgr: Read/Write Intermediate Results
    TNN->>App: GetOutputMat()
    TNN->>BlobMgr: Convert Blob to Mat
    App->>TNN: Deinit()
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-206](), [source/tnn/network/tensorrt/tensorrt_network.cc:208-236]()

## Choosing a Hardware Acceleration Backend

To specify the hardware acceleration backend, configure the `NetworkConfig` during initialization:

```cpp
NetworkConfig config;

// For CPU (ARM/X86)
config.device_type = DEVICE_ARM; // or DEVICE_X86

// For GPU (OpenCL/Metal)
config.device_type = DEVICE_OPENCL; // or DEVICE_METAL

// For TensorRT
config.device_type = DEVICE_CUDA;
config.network_type = NETWORK_TYPE_TENSORRT;
```

For TensorRT, additional configuration options are available:

```cpp
// Enable FP16 mode
config.precision = PRECISION_LOW;

// Memory sharing modes
config.share_memory_mode = SHARE_MEMORY_MODE_DEFAULT;
// OR
config.share_memory_mode = SHARE_MEMORY_MODE_SHARE_ONE_THREAD;
// OR
config.share_memory_mode = SHARE_MEMORY_MODE_SET_FROM_EXTERNAL;
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-126]()

## Performance Considerations

When using hardware acceleration in TNN, consider these performance tips:

1. **Model Caching**: TensorRT models can be cached to speed up subsequent loading
2. **Batch Size**: Larger batch sizes generally improve throughput on GPUs
3. **Precision Selection**: Lower precision (FP16/INT8) can significantly improve performance
4. **Memory Management**: Proper memory sharing can reduce memory usage
5. **Input Shapes**: Fixed input shapes allow for better optimization than dynamic shapes

## Common Issues

- **CUDA Version Compatibility**: Ensure CUDA drivers are compatible with TNN requirements
- **Memory Limitations**: Large models may require adjustments to memory configuration
- **First-Run Latency**: Some backends (like TensorRT) have higher first-run latency for optimization

Sources: [doc/en/faq_en.md:18-24](), [doc/cn/faq.md:18-22]()

---

# Page: TensorRT Backend

# TensorRT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu](source/tnn/device/cuda/acc/cuda_conv_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_conv_layer_acc.h](source/tnn/device/cuda/acc/cuda_conv_layer_acc.h)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.cu)
- [source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h](source/tnn/device/cuda/acc/cuda_pooling_layer_acc.h)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h](source/tnn/network/tensorrt/layer_builder/activation_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/binary_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/clip_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/mat_mul_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/prelu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/relu_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.cc)
- [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h](source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h)
- [source/tnn/network/tensorrt/tensorrt_blob_manager.cc](source/tnn/network/tensorrt/tensorrt_blob_manager.cc)
- [source/tnn/network/tensorrt/tensorrt_network.cc](source/tnn/network/tensorrt/tensorrt_network.cc)
- [source/tnn/network/tensorrt/tensorrt_network.h](source/tnn/network/tensorrt/tensorrt_network.h)
- [source/tnn/network/tensorrt/tensorrt_tensor.h](source/tnn/network/tensorrt/tensorrt_tensor.h)
- [source/tnn/network/tensorrt/utils.cc](source/tnn/network/tensorrt/utils.cc)
- [source/tnn/network/tensorrt/utils.h](source/tnn/network/tensorrt/utils.h)

</details>



This document describes the TensorRT backend in TNN, which enables model acceleration on NVIDIA GPUs by leveraging NVIDIA's TensorRT inference optimization library. The TensorRT backend converts TNN models into TensorRT engines, optimizes them, and executes them on NVIDIA GPUs.

For general hardware acceleration information, see [Hardware Acceleration](#3), and for other backend implementations, refer to [X86 Acceleration](#3.2).

## Overview

The TensorRT backend integrates NVIDIA's TensorRT acceleration library with TNN to provide high-performance inference on NVIDIA GPUs. It converts TNN's computational graph into a TensorRT engine that is optimized for the specific GPU hardware.

```mermaid
graph TD
    subgraph "TNN Framework"
        Models[Model Import] --> Optimizer[Graph Optimizer]
        Optimizer --> BackendSelector[Backend Selector]
        BackendSelector -->|GPU Available| TRTBackend[TensorRT Backend]
        BackendSelector -->|Other Hardware| OtherBackends[Other Backends]
        
        TRTBackend --> TRTNetwork["TensorRTNetwork_"]
        TRTNetwork --> LayerBuilders["Layer Builders"]
        TRTNetwork --> BlobManager["TensorRTBlobManager"]
        
        LayerBuilders --> StandardLayers["Standard TensorRT Layers"]
        LayerBuilders --> PluginLayers["TensorRT Plugin Layers"]
        
        TRTNetwork --> TRTEngine["TensorRT Engine"]
        TRTEngine --> ExecutionContext["TensorRT Execution Context"]
    end
    
    subgraph "NVIDIA Libraries"
        CUDARuntime["CUDA Runtime"]
        TensorRTLib["TensorRT Library"]
        CUDNNLib["cuDNN Library"]
    end
    
    TRTBackend --> TensorRTLib
    TRTBackend --> CUDARuntime
    TRTBackend --> CUDNNLib
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.h](), [source/tnn/network/tensorrt/tensorrt_network.cc]()

## Network Implementation

The `TensorRTNetwork_` class is the main implementation of the TensorRT backend. It inherits from `DefaultNetwork` and implements the necessary interfaces required for network execution.

### Key Components

1. **TensorRTNetwork_**: Core class that manages the TensorRT engine and execution context
2. **TensorRTBlobManager**: Manages memory for TensorRT tensors and blobs
3. **TensorRTTensor**: Wrapper class for TensorRT ITensor objects
4. **Layer Builders**: Convert TNN layers to TensorRT layers

```mermaid
classDiagram
    class DefaultNetwork {
        +Init()
        +Forward()
        +Reshape()
        +GetForwardMemorySize()
        +SetForwardMemory()
    }
    
    class TensorRTNetwork_ {
        -ICudaEngine* m_trt_engine
        -IExecutionContext* m_trt_context
        -void** m_trt_bindings
        -bool int8_mode
        -TRTLogger m_trt_logger
        +Init()
        +Forward()
        +Reshape()
        +ForwardAsync()
        +GetCacheFileName()
        -InitLayers()
        -CreateExecuteContext()
        -InitWithoutCache()
        -CheckConstBlobs()
    }
    
    class ISharedMemoryChangeListener {
        +OnSharedForwardMemoryChanged()
    }
    
    DefaultNetwork <|-- TensorRTNetwork_
    ISharedMemoryChangeListener <|-- TensorRTNetwork_
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.h:65-147](), [source/tnn/network/tensorrt/tensorrt_network.cc:44-70]()

## Initialization Process

The initialization process includes several key steps:

1. Network configuration and device setup
2. Network optimization
3. Layer initialization
4. Engine creation/loading from cache
5. Execution context setup
6. Memory allocation

```mermaid
sequenceDiagram
    participant User
    participant TNN as TNN Framework
    participant TRTNetwork as TensorRTNetwork_
    participant BlobManager as TensorRTBlobManager
    participant LayerBuilder as Layer Builders
    participant TRT as TensorRT Library
    
    User->>TNN: Create Instance with NETWORK_TYPE_TENSORRT
    TNN->>TRTNetwork: Init()
    
    TRTNetwork->>TRTNetwork: Set device ID and CUDA device
    TRTNetwork->>TNN: Get model structure & resources
    TRTNetwork->>TNN: Optimize network graph
    
    TRTNetwork->>BlobManager: Create and initialize
    
    TRTNetwork->>TRTNetwork: InitLayers()
    loop For each layer
        TRTNetwork->>LayerBuilder: Create layer builder
        TRTNetwork->>LayerBuilder: Init layer
        LayerBuilder->>TRTNetwork: Return layer builder
    end
    
    TRTNetwork->>TRTNetwork: Check constant blobs
    
    alt Cache exists and not in test mode
        TRTNetwork->>TRT: Load engine from cache
    else No cache or test mode
        TRTNetwork->>TRTNetwork: InitWithoutCache()
        TRTNetwork->>TRT: Create network definition
        TRTNetwork->>TRT: Add inputs
        TRTNetwork->>TRT: Add constant weights
        
        loop For each layer
            TRTNetwork->>LayerBuilder: AddToNetwork()
            LayerBuilder->>TRT: Add layer to TRT network
        end
        
        TRTNetwork->>TRT: Mark outputs
        TRTNetwork->>TRT: Build engine
        TRTNetwork->>TRTNetwork: Serialize engine to cache
    end
    
    TRTNetwork->>TRTNetwork: CreateExecuteContext()
    TRTNetwork->>TRTNetwork: Reshape layers
    TRTNetwork->>BlobManager: Allocate blob memory
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-205](), [source/tnn/network/tensorrt/tensorrt_network.cc:364-458]()

### Engine Caching

TensorRT backend optimizes startup time by caching compiled engines to disk:

```cpp
std::string cache_file_name = "." +  md5(md5_source) + precision
    + TENSORRT_SERIALIZE_VERSION + "-" + GetGpuType(device_id)
    + "-" + GetTrtVersion() + GetCudaVersion()
    + "-" + const_folder + ".cache";
```

The cache filename includes:
- MD5 of model parameters
- Input and output shapes
- Precision mode (INT8, FP16)
- TensorRT version
- CUDA version
- GPU type
- Constant folding mode

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:732-776]()

## Execution Flow

The execution flow of the TensorRT backend is straightforward:

1. Set input blob data
2. Bind input and output tensors to TensorRT engine
3. Execute TensorRT engine
4. Synchronize the CUDA stream
5. Output data is ready in output blobs

```mermaid
sequenceDiagram
    participant User
    participant TNN as TNN Framework
    participant TRTNetwork as TensorRTNetwork_
    participant TRT as TensorRT Engine
    participant CUDA as CUDA Runtime
    
    User->>TNN: Set input data
    User->>TNN: Forward()
    TNN->>TRTNetwork: Forward()
    
    TRTNetwork->>TRTNetwork: Get all input blobs
    
    loop For each input
        TRTNetwork->>TRT: Get binding index
        TRTNetwork->>TRTNetwork: Set binding pointer
    end
    
    TRTNetwork->>TRT: enqueueV2()
    TRT->>CUDA: Execute on GPU
    TRTNetwork->>CUDA: Synchronize()
    
    TNN->>User: Return output data
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:208-236](), [source/tnn/network/tensorrt/tensorrt_network.cc:329-357]()

## Layer Builder System

The layer builder system is responsible for converting TNN layers to TensorRT layers. It consists of three main classes:

1. **TensorRTBaseLayerBuilder**: Abstract base class for all layer builders
2. **TensorRTLayerBuilder**: For standard TensorRT layers
3. **TensorRTPluginLayerBuilder**: For custom TensorRT plugins

```mermaid
classDiagram
    class BaseLayerBuilder {
        +Init()
        +Forward()
        +GetLayerName()
        +SetLayerName()
    }
    
    class TensorRTBaseLayerBuilder {
        +Init()
        +Forward()
        +AddToNetwork()
        +IsPluginLayer()
        #m_layer
        #m_network
    }
    
    class TensorRTLayerBuilder {
        +Init()
        +Forward()
        +AddToNetwork()
    }
    
    class TensorRTPluginLayerBuilder {
        +Init()
        +Forward()
        +AddToNetwork()
        +getPluginType()
        +clone()
        +enqueue()
        +getOutputDimensions()
        #m_plugin_namespace
    }
    
    class IPluginV2DynamicExt {
        +getPluginType()
        +getPluginVersion()
        +serialize()
        +enqueue()
    }
    
    BaseLayerBuilder <|-- TensorRTBaseLayerBuilder
    TensorRTBaseLayerBuilder <|-- TensorRTLayerBuilder
    TensorRTBaseLayerBuilder <|-- TensorRTPluginLayerBuilder
    IPluginV2DynamicExt <|-- TensorRTPluginLayerBuilder
    
    class ConvTRTLayerBuilder {
    }
    
    class PoolingTRTPluginLayerBuilder {
    }
    
    TensorRTLayerBuilder <|-- ConvTRTLayerBuilder
    TensorRTPluginLayerBuilder <|-- PoolingTRTPluginLayerBuilder
```

Sources: [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.h:49-101](), [source/tnn/network/tensorrt/layer_builder/tensorrt_layer_builder.h:23-41](), [source/tnn/network/tensorrt/layer_builder/tensorrt_plugin_layer_builder.h:26-96]()

### Layer Creation Process

The layer creation process begins in the `InitLayers` method:

1. Create layer builder based on layer type
2. Set input and output blobs
3. Initialize layer with parameters and resources
4. If it's a plugin layer, register it in the plugin map

The layer builders are registered using macros:
- `REGISTER_TENSORRT_LAYER_BUILDER` for standard TensorRT layers
- `REGISTER_TENSORRT_PLUGIN_LAYER_BUILDER` for custom TensorRT plugins

Sources: [source/tnn/network/tensorrt/layer_builder/tensorrt_base_layer_builder.cc:76-88](), [source/tnn/network/tensorrt/tensorrt_network.cc:364-458]()

### Common Layer Types

TNN provides optimized TensorRT layer implementations for many common operations:

| Layer Type | Implementation Approach | Notes |
|------------|------------------------|-------|
| Convolution | Standard TensorRT | Uses TensorRT's native convolution operation with optimized algorithms |
| Pooling | Plugin or Standard | Uses TensorRT's native pooling when possible, plugin for adaptive pooling |
| Activation (ReLU, Clip) | Standard TensorRT | Directly maps to TensorRT activation layers |
| MatMul | Plugin or Standard | Uses plugin for complex cases, standard for simple ones |
| Binary Ops (Add, Mul) | Standard TensorRT | Maps to TensorRT's ElementWise operations |
| PReLU | Plugin or Standard | Standard for channel-shared, plugin for per-channel |

Sources: [source/tnn/network/tensorrt/layer_builder/conv_layer_builder.cc](), [source/tnn/network/tensorrt/layer_builder/pooling_layer_builder.cc](), [source/tnn/network/tensorrt/layer_builder/activation_layer_builder.cc]()

## Precision Modes

TensorRT backend supports multiple precision modes:

### FP32 (Default)
Standard 32-bit floating point precision.

### FP16
16-bit floating point precision, enabled with:
```cpp
if (config_.precision == PRECISION_LOW && !this->int8_mode) {
    m_trt_config->setFlag(BuilderFlag::kFP16);
}
```

### INT8
8-bit integer precision, requires calibration data:
```cpp
if (this->int8_mode) {
    m_trt_config->setFlag(BuilderFlag::kINT8);
}
```

INT8 mode is automatically enabled when quantization resources are detected:
```cpp
if (is_int8_blob) {
    auto foreign_tensor = dynamic_cast<ForeignBlob*>(blob)->GetForeignTensor();
    auto tensorrt_tensor = std::dynamic_pointer_cast<TensorRTTensor>(foreign_tensor);
    if (!tensorrt_tensor->GetInt8Mode()) {
        std::string blob_scale_name = name + "_scale_data_";
        tensorrt_tensor->SetIntResource(
            reinterpret_cast<IntScaleResource *>(net_resource->resource_map[blob_scale_name].get()));
        tensorrt_tensor->SetInt8Mode(true);
    }
    this->int8_mode = true;
}
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:690-696](), [source/tnn/network/tensorrt/tensorrt_network.cc:405-416]()

## Memory Management

TensorRT backend uses a specialized blob manager `TensorRTBlobManager` to manage memory:

1. **Blob Creation**: Each tensor in the network gets wrapped in a `ForeignBlob` with a `TensorRTTensor` as the foreign tensor.
2. **Memory Allocation**: Memory is allocated for all input and output blobs.
3. **Memory Strategy**: Uses separate memory for each blob (doesn't share memory between blobs).

```cpp
Status TensorRTBlobManager::MemAlloc(void **ptr, size_t size) {
    Status ret = dynamic_cast<CudaDevice*>(device_)->Allocate(ptr, size);
    return ret;
}

Status TensorRTBlobManager::MemFree(void* ptr) {
    Status ret = dynamic_cast<CudaDevice*>(device_)->Free(ptr);
    return ret;
}
```

Sources: [source/tnn/network/tensorrt/tensorrt_blob_manager.cc:113-150](), [source/tnn/network/tensorrt/tensorrt_blob_manager.cc:152-160]()

## Dynamic Shape Support

TensorRT backend supports dynamic input shapes through TensorRT's optimization profiles:

1. Define minimum and maximum shapes for each input
2. Create an optimization profile with these shapes
3. Set binding dimensions during reshape

```mermaid
graph TD
    subgraph "Dynamic Shape Handling"
        InputShapes["Input Shapes Definition"]
        MinShapes["Min Input Shapes"]
        MaxShapes["Max Input Shapes"]
        
        InputShapes --> CreateProfile["Create Optimization Profile"]
        MinShapes --> CreateProfile
        MaxShapes --> CreateProfile
        
        CreateProfile --> BuildEngine["Build TensorRT Engine"]
        BuildEngine --> SaveCache["Serialize Engine to Cache"]
        
        Runtime["Runtime Reshape"]
        Runtime --> SetBindingDims["Set Binding Dimensions"]
        SetBindingDims --> Execute["Execute Engine"]
    end
```

During initialization:
```cpp
auto profile = m_trt_builder->createOptimizationProfile();
profile->setDimensions(desc.name.c_str(), OptProfileSelector::kMIN, min_dims);
profile->setDimensions(desc.name.c_str(), OptProfileSelector::kOPT, opt_dims);
profile->setDimensions(desc.name.c_str(), OptProfileSelector::kMAX, max_dims);
```

During reshape:
```cpp
int index = m_trt_engine->getBindingIndex(iter.first.c_str());
if (index < 0) continue;
auto dims = blob_manager_->GetBlob(iter.first)->GetBlobDesc().dims;
nvinfer1::Dims inputDims = ConvertToTRTDims(dims);
m_trt_context->setBindingDimensions(index, inputDims);
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:517-519](), [source/tnn/network/tensorrt/tensorrt_network.cc:253-260]()

## Limitations and Considerations

1. **Device Support**: Only works on NVIDIA GPUs with CUDA support.
2. **TensorRT Version Compatibility**: Cached engines are version-specific; upgrading TensorRT may require rebuilding models.
3. **Layer Support**: Some TNN layers may not have direct TensorRT equivalents and require custom plugins.
4. **Memory Usage**: TensorRT optimization can use significant memory during engine building.

## Example Usage

To use the TensorRT backend in TNN, specify `NETWORK_TYPE_TENSORRT` in the network config:

```cpp
NetworkConfig config;
config.device_type = DEVICE_CUDA;  // Must be CUDA device
config.device_id = 0;  // GPU ID
config.network_type = NETWORK_TYPE_TENSORRT;  // Specify TensorRT backend

// Optional: Set precision mode
config.precision = PRECISION_NORMAL;  // FP32
// config.precision = PRECISION_LOW;  // FP16

// Create TNN instance with TensorRT backend
auto tnn = std::make_shared<TNN>();
auto status = tnn->Init(model_config, config);
```

Sources: [source/tnn/network/tensorrt/tensorrt_network.cc:77-81]()

---

# Page: X86 Acceleration

# X86 Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/tnn/device/x86/acc/Float4.h](source/tnn/device/x86/acc/Float4.h)
- [source/tnn/device/x86/acc/Float8.h](source/tnn/device/x86/acc/Float8.h)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc](source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_data_packing.h](source/tnn/device/x86/acc/compute/jit/conv_data_packing.h)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc)
- [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h](source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.h)
- [source/tnn/device/x86/acc/compute/x86_compute.cc](source/tnn/device/x86/acc/compute/x86_compute.cc)
- [source/tnn/device/x86/acc/compute/x86_compute.h](source/tnn/device/x86/acc/compute/x86_compute.h)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc)
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc](source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc)
- [source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc](source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.cc](source/tnn/device/x86/acc/x86_pool_layer_acc.cc)
- [source/tnn/device/x86/acc/x86_pool_layer_acc.h](source/tnn/device/x86/acc/x86_pool_layer_acc.h)
- [source/tnn/device/x86/acc/x86_prelu_layer_acc.cc](source/tnn/device/x86/acc/x86_prelu_layer_acc.cc)
- [source/tnn/device/x86/x86_util.cc](source/tnn/device/x86/x86_util.cc)
- [source/tnn/device/x86/x86_util.h](source/tnn/device/x86/x86_util.h)

</details>



This document describes the X86-specific optimizations implemented in TNN to achieve efficient execution of neural network operations on x86 CPU architectures. These optimizations leverage Single Instruction Multiple Data (SIMD) instructions and memory layout transformations to significantly accelerate computation.

For information about other hardware acceleration backends, see [Hardware Acceleration](#3).

## SIMD Vector Abstraction

TNN provides vector class abstractions to enable efficient SIMD operations across different x86 instruction sets.

```mermaid
graph TD
    X86CompOps["X86 Compute Operations"]
    SIMD["SIMD Vector Classes"]
    Float4["Float4 (SSE)"]
    Float8["Float8 (AVX)"]
    
    Ops1["Operations:
    - load/store
    - arithmetic
    - comparisons
    - reductions"]
    
    Ops2["Operations:
    - load/store
    - arithmetic
    - comparisons
    - reductions"]
    
    X86CompOps --> SIMD
    SIMD --> Float4
    SIMD --> Float8
    Float4 --> Ops1
    Float8 --> Ops2
```

### Float4 (SSE Vectorization)

Float4 encapsulates 4-wide float vectors using SSE instructions. It provides a comprehensive set of vector operations including loading/storing, arithmetic, comparison, and reduction functions.

Key methods include:

- `load`/`loadu`: Load aligned/unaligned memory into vector
- `save`/`saveu`: Store vector to aligned/unaligned memory
- `max`/`min`: Element-wise maximum/minimum
- `add`/`sub`/`mul`/`div`: Arithmetic operations
- `mla`: Fused multiply-add operations
- `reduce_add`: Sum reduction of vector elements

Sources: [source/tnn/device/x86/acc/Float4.h:81-265]()

### Float8 (AVX Vectorization)

Float8 implements 8-wide float vectors using AVX instructions. It mirrors the Float4 interface but operates on twice as much data, leveraging 256-bit AVX registers.

The implementation uses AVX2 instructions when available, falling back to AVX for platforms without AVX2 support:

```cpp
static void mla(Float8& v1, const Float8& v2, const Float8& v3) {
#ifdef __AVX2__
    v1.value = _mm256_fmadd_ps(v2.value, v3.value, v1.value);
#else
    v1.value = _mm256_add_ps(_mm256_mul_ps(v2.value, v3.value), v1.value);
#endif
}
```

Sources: [source/tnn/device/x86/acc/Float8.h:30-231]()

## Memory Layout Transformations

TNN implements specialized memory layout transformations to optimize data for SIMD processing. These transformations optimize tensor memory layouts for vectorized operations.

```mermaid
graph LR
    NativeLayout["Native Layout
    NCHW"]
    
    VectorizedLayout["Vectorized Layout
    NC8HW / NC4HW"]
    
    NativeLayout -- "Pack" --> VectorizedLayout
    VectorizedLayout -- "Unpack" --> NativeLayout
    
    subgraph "Pack Functions"
        PackC4["PackC4"]
        PackC8["PackC8"]
    end
    
    subgraph "Unpack Functions"
        UnpackC4["UnpackC4"]
        UnpackC8["UnpackC8"]
    end
```

### Packing Operations

The packing operations transform data from the standard NCHW layout to channel-vectorized layouts (NC4HW or NC8HW):

- `PackC4`: Packs 4 channels together for SSE vectorization
- `PackC8`: Packs 8 channels together for AVX vectorization

These operations include special handling for edge cases where the number of channels is not a multiple of 4 or 8.

Sources: [source/tnn/device/x86/x86_util.cc:38-300]()

### Unpacking Operations

The unpacking operations transform data back from channel-vectorized layouts to the standard NCHW layout:

- `UnpackC4`: Unpacks from NC4HW back to NCHW
- `UnpackC8`: Unpacks from NC8HW back to NCHW

Sources: [source/tnn/device/x86/x86_util.cc:302-470]()

## Core Computational Operations

TNN's X86 acceleration implements optimized versions of key computational operations required for neural network execution.

```mermaid
graph TD
    X86Compute["X86 Compute"]
    
    subgraph "Matrix Operations"
        MatMul["Matrix Multiplication"]
        IM2COL["IM2COL Transformation"]
        COL2IM["COL2IM Transformation"]
    end
    
    subgraph "Element-wise Operations"
        FMA["Fused Multiply-Add"]
        Pooling["Pooling Operations"]
        Normalize["Normalization"]
        Reduce["Reduction Operations"]
    end
    
    subgraph "Specialized Convolution"
        DepthwiseConv["Depthwise Convolution"]
    end
    
    X86Compute --> MatMul
    X86Compute --> IM2COL
    X86Compute --> COL2IM
    X86Compute --> FMA
    X86Compute --> Pooling
    X86Compute --> Normalize
    X86Compute --> Reduce
    X86Compute --> DepthwiseConv
```

### Matrix Multiplication

The `X86_matrixMul` function implements optimized matrix multiplication, leveraging either CBLAS for non-activation cases or a custom implementation for cases with activation functions:

```cpp
Status X86_matrixMul(int m, int n, int k, const float *A, const float *B, float *C,
                     int has_bias, const float *bias, int activation_type) {
    if (ActivationType_None == activation_type) {
        // Use optimized CBLAS implementation
        float alpha = 1.0;
        float beta = has_bias ? 1.0 : 0.0;
        if (has_bias) {
            // Initialize C with bias
            // ...
        } 
        cblas_sgemm(CblasColMajor, CblasNoTrans, CblasNoTrans, 
                    n, m, k, alpha, B, n, A, k, beta, C, n);
    } else {
        // Custom implementation for activation cases
        // ...
    }
    return TNN_OK;
}
```

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:110-142]()

### IM2COL/COL2IM Transformations

TNN implements the IM2COL and COL2IM operations to transform convolution operations into matrix multiplications:

- `X86_IM2COL`: Transforms input tensor and convolution kernel into matrices suitable for GEMM operations
- `X86_COL2IM`: Transforms the GEMM result back to the output tensor format

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:31-108]()

### Pooling Operations

TNN provides vectorized implementations for max pooling and average pooling:

- Max pooling: `X86MaxPooling` templates using Float4 or Float8
- Average pooling: `X86AvgPooling` templates using Float4 or Float8

These implementations include specialized optimizations for common pooling patterns, like 3x3 max pooling with stride 2.

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:144-355]()

### FMA and Normalization Operations

The `X86_FMA` and `X86_GroupNorm_FMA` functions implement optimized fused multiply-add operations and group normalization using SIMD vectorization:

```cpp
template <class T, int pack_c>
Status X86_FMA(float *input_data, float *output_data, float *scale_data, float *bias_data,
               bool shared_channel, bool has_bias, DimsVector output_dim) {
    // Optimized implementation using T vector type (Float4 or Float8)
    // ...
}
```

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:357-510]()

### Reduction Operations

TNN implements various reduction operations (sum, mean, L1/L2 norm, min, max, etc.) with vectorized implementations:

```cpp
template<X86ReduceOpType type>
void reduce_kernel(float * input, float * output, size_t outer_size, size_t inner_size, size_t reduce_size) {
    // Parallel reduction using OpenMP
    for(long outer_idx = 0; outer_idx < outer_size; outer_idx++) {
        OMP_PARALLEL_FOR_GUIDED_
        for(long inner_idx = 0; inner_idx < inner_size; inner_idx++) {
            // Reduce operation implementation
            // ...
        }
    }
}
```

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:512-724]()

### Depthwise Convolution

Optimized depthwise convolution implementations are provided for different activation types:

```cpp
template <int activation_type, typename VEC, int pack>
void DepthwiseConv(float* dst, const float* src, const float* weight, const float* bias, 
                   long width, long src_w_step, long fw, long fh,
                   long dilate_x_step, long dilate_y_step, long height, 
                   long srcHStep, long dstHStep) {
    // Vectorized implementation using VEC type (Float4 or Float8)
    // ...
}
```

Sources: [source/tnn/device/x86/acc/compute/x86_compute.cc:726-823]()

## Optimized Layer Implementations

TNN implements optimized X86-specific layer accelerators for various neural network operations.

```mermaid
graph TD
    X86Acc["X86 Layer Accelerators"]
    
    subgraph "Convolution"
        ConvCommon["X86ConvLayerCommon"]
        ConvDepthwise["X86ConvLayerDepthwise"]
        Conv1x1["X86ConvLayer1x1"]
    end
    
    subgraph "Other Layers"
        Pool["X86PoolLayerAcc"]
        PReLU["X86PReluLayerAcc"]
        Deconv["X86DeconvLayerCommon"]
    end
    
    X86Acc --> ConvCommon
    X86Acc --> ConvDepthwise
    X86Acc --> Conv1x1
    X86Acc --> Pool
    X86Acc --> PReLU
    X86Acc --> Deconv
    
    ConvCommon --> SGEMM["SGEMM"]
    ConvDepthwise --> DWConv["Depthwise Convolution"]
    Conv1x1 --> MatMul["Matrix Multiplication"]
    Pool --> PoolingOps["Pooling Operations"]
    PReLU --> SIMDOps["SIMD Operations"]
    Deconv --> GEMM["GEMM Operations"]
```

### Convolution Implementations

TNN provides three specialized convolution implementations for X86:

1. **X86ConvLayerCommon**: General convolution implementation
   - Uses IM2COL + GEMM strategy
   - Handles groups, dilations, different padding and strides

2. **X86ConvLayerDepthwise**: Optimized depthwise convolution
   - Specialized for the case where input channels = output channels = groups
   - Uses vectorized depthwise convolution kernels

3. **X86ConvLayer1x1**: Specialized 1x1 convolution
   - Optimized for 1×1 kernels with stride=1, dilation=1, and no padding
   - Directly uses matrix multiplication without IM2COL

Sources: 
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_common.cc:25-179]()
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_depthwise.cc:28-194]()
- [source/tnn/device/x86/acc/convolution/x86_conv_layer_1x1.cc:26-98]()

### Pooling Layer

The `X86PoolLayerAcc` implements optimized pooling operations:

```cpp
Status X86PoolLayerAcc::DoForward(const std::vector<Blob *> &inputs, const std::vector<Blob *> &outputs) {
    // Dynamic selection of implementation based on architecture (AVX/SSE)
    auto X86MaxPoolingAcc = X86MaxPooling<Float4, 4>;
    auto X86AvgPoolingAcc = X86AvgPooling<Float4, 4>;
    if (arch_ == avx2) {
        X86MaxPoolingAcc = X86MaxPooling<Float8, 8>;
        X86AvgPoolingAcc = X86AvgPooling<Float8, 8>;
    }
    
    // Pooling implementation with parallelization
    // ...
}
```

The implementation dynamically selects between Float4 (SSE) and Float8 (AVX) based on the available instruction set.

Sources: [source/tnn/device/x86/acc/x86_pool_layer_acc.cc:31-147]()

### PReLU Layer

The `X86PReluLayerAcc` implements the Parametric ReLU activation function:

```cpp
template <typename VEC, int pack>
static void prelu_func(float *input, float *output, const float *slope, DimsVector dims, bool is_channel_shared) {
    // Vectorized PReLU implementation using SIMD types
    // ...
    VEC v_zero(0.f);
    VEC v_slope(coef);
    VEC v_data = VEC::loadu(input_c + i);
    VEC v_res  = VEC::bsl_clt(v_data, v_zero, v_data * v_slope, v_data);
    VEC::saveu(output_c + i, v_res);
    // ...
}
```

Sources: [source/tnn/device/x86/acc/x86_prelu_layer_acc.cc:25-128]()

### Deconvolution Layer

The `X86DeconvLayerCommon` provides a transpose convolution implementation:

```cpp
Status X86DeconvLayerCommon::DoForward(const std::vector<Blob *> &inputs, const std::vector<Blob *> &outputs) {
    // Implementation using GEMM and COL2IM
    // ...
    conv_sgemm_nn_col_major_prepack_b(N, M, K, input_data + (b * param->group + g) * input_offset_, N,
                            weights_data + weight_offset_per_group * g, K,
                            im2col_workspace + col_offset_ * g, N, fake_bias.force_to<float *>(), 0,
                            src_trans_workspace, conv_gemm_conf_);
                            
    X86_COL2IM(im2col_workspace, output_dims[1], input_dims[2], input_dims[3], param->kernels[1],
               param->kernels[0], param->pads[2], param->pads[0], param->strides[1], param->strides[0],
               param->dialations[1], param->dialations[0], output_dims[2], output_dims[3],
               output_data + b * conv_out_offset_);
    // ...
}
```

Sources: [source/tnn/device/x86/acc/deconvolution/x86_deconv_layer_common.cc:27-204]()

## SGEMM JIT Optimization

TNN incorporates a Just-In-Time (JIT) compilation system for optimizing SGEMM operations, which are crucial for convolution performance.

```mermaid
graph TD
    SGEMM["SGEMM Operations"]
    
    Layout["Optimized Memory Layout"]
    DataPacking["Data Packing Routines"]
    Kernels["Specialized Kernels"]
    
    Drivers["SGEMM Drivers"]
    NNColMajor["conv_sgemm_nn_col_major"]
    NNPrepackB["conv_sgemm_nn_col_major_prepack_b"]
    TNPrepackB["conv_sgemm_tn_col_major_prepack_b"]
    
    SGEMM --> Layout
    SGEMM --> Drivers
    SGEMM --> Kernels
    
    Layout --> DataPacking
    Drivers --> NNColMajor
    Drivers --> NNPrepackB
    Drivers --> TNPrepackB
```

### Memory Layout Optimization

TNN implements specialized data packing routines to optimize memory layouts for GEMM operations:

- `pack_col_b_n`: Packs a matrix B for efficient vectorized multiplication
- `pack_col_a_n`: Packs a matrix A (no transpose)
- `pack_col_a_t`: Packs a matrix A (with transpose)

Sources: [source/tnn/device/x86/acc/compute/jit/conv_data_packing.cc:32-205]()

### SGEMM Drivers

TNN provides specialized SGEMM drivers for different matrix configurations:

- `conv_sgemm_nn_col_major`: Standard SGEMM, both matrices not transposed
- `conv_sgemm_nn_col_major_prepack_b`: SGEMM with pre-packed B matrix
- `conv_sgemm_tn_col_major_prepack_b`: SGEMM with transposed A and pre-packed B matrix
- `conv_sgemm_tn_col_major_prepack_a`: SGEMM with pre-packed transposed A matrix

The SGEMM implementation includes automatic block size adjustment for multi-threading:

```cpp
void conv_ajust_m_blk_size(
    int max_num_threads,
    dim_t m_all,
    dim_t &m_blk) {
    // Adjust block size based on thread count for better parallelization
    // ...
}
```

Sources: [source/tnn/device/x86/acc/compute/jit/conv_sgemm_driver.cc:30-401]()

## Conclusion

TNN's X86 acceleration system provides optimized implementations of neural network operations leveraging SIMD vectorization (SSE and AVX), memory layout transformations, and various algorithmic optimizations. The system dynamically selects between different implementations based on the available instruction set and computational requirements, ensuring optimal performance across different x86 architectures.

Key optimization techniques include:
- Vectorized computation using Float4 (SSE) and Float8 (AVX) abstractions
- Optimized memory layouts for efficient SIMD processing
- Specialized implementations for common layer types
- Just-In-Time compilation for GEMM operations
- Multi-threading with OpenMP

Through these optimizations, TNN achieves significant acceleration of neural network inference on x86 platforms.

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [doc/cn/user/caffe2tnn.md](doc/cn/user/caffe2tnn.md)
- [doc/cn/user/convert.md](doc/cn/user/convert.md)
- [doc/cn/user/onnx2tnn.md](doc/cn/user/onnx2tnn.md)
- [doc/cn/user/support_tflite_mode.md](doc/cn/user/support_tflite_mode.md)
- [doc/cn/user/tf2tnn.md](doc/cn/user/tf2tnn.md)
- [doc/cn/user/tflite2tnn.md](doc/cn/user/tflite2tnn.md)
- [doc/en/user/caffe2tnn_en.md](doc/en/user/caffe2tnn_en.md)
- [doc/en/user/convert_en.md](doc/en/user/convert_en.md)
- [doc/en/user/onnx2tnn_en.md](doc/en/user/onnx2tnn_en.md)
- [doc/en/user/support_tflite_mode_en.md](doc/en/user/support_tflite_mode_en.md)
- [doc/en/user/tflite2tnn_en.md](doc/en/user/tflite2tnn_en.md)
- [tools/convert2tnn/caffe_converter/caffe2tnn.py](tools/convert2tnn/caffe_converter/caffe2tnn.py)
- [tools/convert2tnn/converter.py](tools/convert2tnn/converter.py)
- [tools/convert2tnn/onnx_converter/onnx2tnn.py](tools/convert2tnn/onnx_converter/onnx2tnn.py)
- [tools/convert2tnn/tf_converter/tf2tnn.py](tools/convert2tnn/tf_converter/tf2tnn.py)
- [tools/convert2tnn/tflite_converter/tflite2tnn.py](tools/convert2tnn/tflite_converter/tflite2tnn.py)
- [tools/convert2tnn/utils/args_parser.py](tools/convert2tnn/utils/args_parser.py)
- [tools/convert2tnn/utils/checker.py](tools/convert2tnn/utils/checker.py)
- [tools/convert2tnn/utils/cmd.py](tools/convert2tnn/utils/cmd.py)
- [tools/convert2tnn/utils/parse_path.py](tools/convert2tnn/utils/parse_path.py)
- [tools/convert2tnn/utils/return_code.py](tools/convert2tnn/utils/return_code.py)
- [tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_transfer_input_name.cc](tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_transfer_input_name.cc)

</details>



## Purpose and Scope

This document explains how to convert deep learning models from various formats like ONNX, PyTorch, TensorFlow, TensorFlow-Lite, and Caffe into TNN's native format. The model conversion process is a critical first step before deploying models using the TNN inference framework.

For information about hardware acceleration of converted models, see [Hardware Acceleration](#3). For deployment of converted models, see [Deployment](#5).

## Overview of Model Conversion in TNN

TNN uses a hub-and-spoke architecture for model conversion where ONNX serves as the intermediate format for most source frameworks. This design leverages the widespread support for ONNX in the deep learning community while providing a unified pathway to TNN models.

```mermaid
flowchart TD
    subgraph ExternalModels["External Model Formats"]
        PyTorch["PyTorch Model"]
        TensorFlow["TensorFlow Model"]
        Caffe["Caffe Model"]
        ONNX["ONNX Model"]
        TFLite["TensorFlow-Lite Model"]
    end
    
    subgraph Conversion["Conversion Process"]
        direction LR
        PytorchExport["PyTorch Export"]
        TF2ONNX["TensorFlow-ONNX"]
        Caffe2ONNX["Caffe2ONNX"]
        ONNX2TNN["ONNX2TNN"]
        TFLite2TNN["TFLite2TNN"]
    end
    
    subgraph TNNModel["TNN Model Format"]
        TNNProto[".tnnproto"]
        TNNData[".tnnmodel"]
    end
    
    PyTorch --> PytorchExport
    TensorFlow --> TF2ONNX
    Caffe --> Caffe2ONNX
    
    PytorchExport --> ONNX
    TF2ONNX --> ONNX
    Caffe2ONNX --> ONNX
    
    ONNX --> ONNX2TNN
    TFLite --> TFLite2TNN
    
    ONNX2TNN --> TNNProto
    ONNX2TNN --> TNNData
    TFLite2TNN --> TNNProto
    TFLite2TNN --> TNNData
```

Sources: [doc/cn/user/convert.md:5-15](). [doc/en/user/convert_en.md:5-19]().

## Convert2TNN Tool

The `convert2tnn` tool simplifies the model conversion process by integrating multiple converters into a single command-line utility. This tool can handle various source formats and provides options for model optimization, precision control, and model verification.

```mermaid
flowchart TD
    subgraph Convert2TNN["Convert2TNN Tool"]
        CLI["Command Line Interface"]
        Dispatcher["Format Dispatcher"]
    end
    
    subgraph Converters["Format-Specific Converters"]
        ONNX2TNN["ONNX2TNN"]
        TF2TNN["TF2TNN"]
        Caffe2TNN["Caffe2TNN"]
        TFLite2TNN["TFLite2TNN"]
    end
    
    subgraph Utilities["Conversion Utilities"]
        ModelOptimizer["Model Optimizer"]
        HalfPrecision["FP16 Conversion"]
        ModelAlign["Model Alignment"]
        int8Quantizer["INT8 Quantization"]
    end
    
    CLI --> Dispatcher
    Dispatcher --> ONNX2TNN
    Dispatcher --> TF2TNN
    Dispatcher --> Caffe2TNN
    Dispatcher --> TFLite2TNN
    
    ONNX2TNN --> ModelOptimizer
    ONNX2TNN --> HalfPrecision
    ONNX2TNN --> ModelAlign
    ONNX2TNN --> int8Quantizer
    
    TF2TNN --> ModelOptimizer
    TF2TNN --> HalfPrecision
    TF2TNN --> ModelAlign
    TF2TNN --> int8Quantizer
```

Sources: [tools/convert2tnn/converter.py:26-40](). [tools/convert2tnn/onnx_converter/onnx2tnn.py:58-90]().

## Installation Options

### Docker-based Installation (Recommended)

Using the Docker image is the simplest way to access the conversion tools without dealing with dependencies:

1. Pull the pre-built image:
   ```bash
   docker pull ccr.ccs.tencentyun.com/qcloud/tnn-convert
   ```

2. Optionally rename the image for convenience:
   ```bash
   docker tag ccr.ccs.tencentyun.com/qcloud/tnn-convert tnn-convert:latest
   docker rmi ccr.ccs.tencentyun.com/qcloud/tnn-convert
   ```

3. Run the converter with volume mounting to access local files:
   ```bash
   docker run --volume=$(pwd):/workspace -it tnn-convert:latest python3 ./converter.py [command]
   ```

Sources: [doc/cn/user/convert.md:31-43](). [doc/en/user/convert_en.md:36-44]().

### Manual Installation

For those who prefer not to use Docker, manual installation of the required dependencies is possible:

1. Core dependencies (for all conversions):
   - Python 3.6+
   - protobuf 3.4.0+
   - ONNX 1.6.0
   - onnxruntime 1.1.0+
   - numpy 1.17.0+

2. Additional dependencies for TensorFlow conversion:
   - TensorFlow 1.15.0
   - tf2onnx 1.5.5+

3. Build the conversion tools:
   ```bash
   cd <path-to-tnn>/tools/convert2tnn
   ./build.sh
   ```

Sources: [doc/cn/user/convert.md:222-270](). [doc/en/user/convert_en.md:213-255]().

## Model Conversion Process

### Converting ONNX Models

ONNX is the primary intermediate format used in TNN's conversion pipeline. The ONNX converter is the most direct path to TNN models:

```bash
python3 converter.py onnx2tnn model.onnx -optimize -v=v1.0 -o output_dir/
```

Common options:
- `-optimize`: Enable model optimization for models with fixed input shapes
- `-half`: Save model using FP16 precision to reduce size
- `-v`: Specify a version string for the model
- `-align`: Validate model conversion by comparing outputs with the original model

Sources: [tools/convert2tnn/onnx_converter/onnx2tnn.py:58-90](). [doc/en/user/convert_en.md:347-386]().

### Converting TensorFlow Models

TensorFlow models are first converted to ONNX and then to TNN format:

```bash
python3 converter.py tf2tnn -tp model.pb -in input_name:1,224,224,3 -on output_name -optimize -v=v1.0
```

Key parameters:
- `-tp`: Path to the TensorFlow model file (GraphDef format)
- `-in`: Input tensor names and shapes
- `-on`: Output tensor names
- `-optimize`: Enable model optimization
- `-half`: Use half-precision floating point

Note: Only GraphDef (.pb) models are directly supported. Checkpoint or SavedModel formats require additional conversion steps.

Sources: [tools/convert2tnn/tf_converter/tf2tnn.py:51-64](). [doc/en/user/convert_en.md:468-505]().

### Converting Caffe Models

Caffe models follow a similar two-step process - first to ONNX, then to TNN:

```bash
python3 converter.py caffe2tnn model.prototxt model.caffemodel -optimize -v=v1.0
```

Important notes:
- Only the latest Caffe format is supported
- For older Caffe models, use Caffe's `upgrade_net_proto_text` and `upgrade_net_proto_binary` tools first

Sources: [tools/convert2tnn/caffe_converter/caffe2tnn.py:28-36](). [doc/en/user/convert_en.md:421-455]().

### Converting TensorFlow-Lite Models

TensorFlow-Lite models can be directly converted to TNN:

```bash
python3 converter.py tflite2tnn model.tflite -v=v1.0
```

Sources: [tools/convert2tnn/tflite_converter/tflite2tnn.py:26-44](). [doc/en/user/convert_en.md:517-544]().

### Converting PyTorch Models

PyTorch models must first be exported to ONNX format using PyTorch's native export functionality:

```python
import torch
import torch.onnx

# Load your model
model = YourModel()
model.load_state_dict(torch.load("model_weights.pth"))
model.eval()

# Example input for tracing
dummy_input = torch.randn(1, 3, 224, 224)

# Export to ONNX
torch.onnx.export(model, 
                  dummy_input,
                  "model.onnx",
                  export_params=True,
                  opset_version=11,
                  do_constant_folding=True,
                  input_names=["input"],
                  output_names=["output"])
```

Once exported to ONNX, use the onnx2tnn converter to create the TNN model.

Sources: [doc/cn/user/onnx2tnn.md:161-190](). [doc/en/user/onnx2tnn_en.md:168-197]().

## Model Verification

The conversion tools include options for verifying model correctness through input-output alignment:

```mermaid
sequenceDiagram
    participant OriginalModel as "Original Model"
    participant TNNModel as "TNN Model"
    participant Verifier as "Alignment Verifier"
    
    Note over OriginalModel,TNNModel: Same input data
    
    OriginalModel->>OriginalModel: Inference
    OriginalModel->>Verifier: Reference outputs
    TNNModel->>TNNModel: Inference
    TNNModel->>Verifier: TNN outputs
    
    Verifier->>Verifier: Compare outputs
    
    alt Outputs Match
        Verifier->>Verifier: Verification Success
    else Outputs Differ
        Verifier->>Verifier: Identify mismatched layer
    end
```

To enable verification, use the `-align` option with input and reference files:

```bash
python3 converter.py onnx2tnn model.onnx -align -input_file in.txt -ref_file ref.txt
```

Alignment levels:
- `-align` or `-align output`: Verify only the final output
- `-align all`: Full layer-by-layer verification to locate issues

Sources: [doc/cn/user/convert.md:157-169](). [doc/en/user/convert_en.md:160-167]().

## Input and Output File Formats

### Input File Format

```
<number_of_inputs>
<input_name> <shape_dimension_count> <shape_dimensions> <data_type>
<input_data>
...
```

Example:
```
2
input1 4 1 3 224 224 0
[data values...]
input2 4 1 3 112 112 0
[data values...]
```

### Output File Format

```
<number_of_outputs>
<output_name> <shape_dimension_count> <shape_dimensions> <data_type>
<output_data>
...
```

Data type codes:
- 0: float32
- 3: int32

Sources: [doc/cn/user/convert.md:571-628](). [doc/en/user/convert_en.md:550-607]().

## Common Conversion Parameters

| Parameter | Description |
|-----------|-------------|
| `-optimize` | Optimize model for speed (for fixed input shapes only) |
| `-half` | Save model using FP16 precision to reduce size |
| `-v` | Set model version string for tracking |
| `-align` | Enable model output verification |
| `-input_file` | Specify input data file for verification |
| `-ref_file` | Specify reference output data file for verification |
| `-int8` | Quantize model to INT8 (for Conv, LSTM, MatMul layers) |
| `-o` | Specify output directory for TNN model files |

Sources: [tools/convert2tnn/utils/args_parser.py:22-330](). [doc/en/user/convert_en.md:132-147]().

## Output TNN Model Format

Conversion produces two files:
1. `.tnnproto`: Contains the network structure definition
2. `.tnnmodel`: Contains the model weights and parameters

If optimization is enabled, files will be named with an `.opt` suffix (e.g., `model.opt.tnnproto`).

Sources: [tools/convert2tnn/onnx_converter/onnx2tnn.py:93-135](). [tools/convert2tnn/tf_converter/tf2tnn.py:97-104]().

## Model Conversion Limitations

1. Dynamic input shapes: Use caution with the `-optimize` flag, as it may cause errors if model has dynamic input dimensions
2. TensorFlow model formats: Only GraphDef (.pb) format is directly supported
3. Caffe models: Only the latest Caffe format is supported
4. PyTorch models: Must first be exported to ONNX
5. Tensor dimensions: Generally designed for 4D tensors (NCHW format)
6. Batch size: Recommended to use batch size of 1
7. Operator support: Limited to common CNN-based networks; RNN, GAN and other architectures have limited support

Sources: [doc/cn/user/convert.md:159-166](). [doc/en/user/convert_en.md:162-166]().

## Troubleshooting Conversion Issues

If conversion fails or the model doesn't produce correct results:

1. Try disabling optimization by removing the `-optimize` flag
2. Use `-align all` to identify the first layer where outputs diverge
3. Check if your model uses operations not supported by TNN
4. For TensorFlow models, ensure you're using the correct input and output names (use tools like Netron to visualize)
5. Check the model input dimensions and make sure they're properly specified
6. When alignment fails, look at the error messages for specific shape or value mismatch details

Sources: [doc/cn/user/convert.md:143-169](). [doc/en/user/convert_en.md:142-173]().

---

# Page: ONNX Conversion

# ONNX Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [doc/cn/user/caffe2tnn.md](doc/cn/user/caffe2tnn.md)
- [doc/cn/user/convert.md](doc/cn/user/convert.md)
- [doc/cn/user/onnx2tnn.md](doc/cn/user/onnx2tnn.md)
- [doc/cn/user/support_tflite_mode.md](doc/cn/user/support_tflite_mode.md)
- [doc/cn/user/tf2tnn.md](doc/cn/user/tf2tnn.md)
- [doc/cn/user/tflite2tnn.md](doc/cn/user/tflite2tnn.md)
- [doc/en/user/caffe2tnn_en.md](doc/en/user/caffe2tnn_en.md)
- [doc/en/user/convert_en.md](doc/en/user/convert_en.md)
- [doc/en/user/onnx2tnn_en.md](doc/en/user/onnx2tnn_en.md)
- [doc/en/user/support_tflite_mode_en.md](doc/en/user/support_tflite_mode_en.md)
- [doc/en/user/tflite2tnn_en.md](doc/en/user/tflite2tnn_en.md)
- [source/tnn/device/cpu/acc/cpu_scatter_nd_layer_acc.cc](source/tnn/device/cpu/acc/cpu_scatter_nd_layer_acc.cc)
- [source/tnn/interpreter/raw_buffer.cc](source/tnn/interpreter/raw_buffer.cc)
- [source/tnn/interpreter/raw_buffer.h](source/tnn/interpreter/raw_buffer.h)
- [source/tnn/interpreter/tnn/layer_interpreter/expand_layer_interpreter.cc](source/tnn/interpreter/tnn/layer_interpreter/expand_layer_interpreter.cc)
- [source/tnn/interpreter/tnn/layer_interpreter/reformat_layer_interpreter.cc](source/tnn/interpreter/tnn/layer_interpreter/reformat_layer_interpreter.cc)
- [source/tnn/interpreter/tnn/layer_interpreter/scatter_nd_layer_interpreter.cc](source/tnn/interpreter/tnn/layer_interpreter/scatter_nd_layer_interpreter.cc)
- [source/tnn/interpreter/tnn/objseri.h](source/tnn/interpreter/tnn/objseri.h)
- [source/tnn/layer/scatter_nd_layer.cc](source/tnn/layer/scatter_nd_layer.cc)
- [source/tnn/utils/blob_transfer_utils.cc](source/tnn/utils/blob_transfer_utils.cc)
- [tools/onnx2tnn/src/core/layer/onnx_converter_scatter_nd.cc](tools/onnx2tnn/src/core/layer/onnx_converter_scatter_nd.cc)
- [tools/onnx2tnn/src/core/layer/onnx_op_converter.cc](tools/onnx2tnn/src/core/layer/onnx_op_converter.cc)
- [tools/onnx2tnn/src/core/layer/onnx_op_converter.h](tools/onnx2tnn/src/core/layer/onnx_op_converter.h)
- [tools/onnx2tnn/src/core/onnx_utility.cc](tools/onnx2tnn/src/core/onnx_utility.cc)
- [tools/onnx2tnn/src/core/onnx_utility.h](tools/onnx2tnn/src/core/onnx_utility.h)

</details>



ONNX (Open Neural Network Exchange) is a standardized format for representing machine learning models. This page explains how TNN uses ONNX as a bridge to convert models from various frameworks (PyTorch, TensorFlow, Caffe) to TNN's native format, which is optimized for mobile and edge deployment.

For information about converting models from other frameworks to TNN through ONNX, see [Model Conversion](#4).

## Model Conversion Architecture

TNN uses ONNX as an intermediate format in its conversion pipeline. Models from various frameworks are first converted to ONNX, and then from ONNX to TNN using specialized tools.

```mermaid
graph LR
    subgraph "Source Frameworks"
        PyTorch["PyTorch (.pth)"]
        TF["TensorFlow (.pb)"]
        Caffe["Caffe (.caffemodel + .prototxt)"]
        TFLite["TensorFlow-Lite (.tflite)"]
        ONNX["ONNX (.onnx)"]
    end
    
    subgraph "Framework-to-ONNX Converters"
        PyTorchExport["pytorch export"]
        TF2ONNX["tensorflow-onnx"]
        Caffe2ONNX["caffe2onnx"]
        TFLite2TNN["tflite2tnn"]
    end
    
    subgraph "ONNX-to-TNN"
        ONNX2TNN["onnx2tnn"]
    end
    
    subgraph "TNN Model Format"
        TNNProto[".tnnproto (Structure)"]
        TNNModel[".tnnmodel (Weights)"]
    end
    
    PyTorch --> PyTorchExport
    TF --> TF2ONNX
    Caffe --> Caffe2ONNX
    TFLite --> TFLite2TNN --> TNN["TNN Model"]
    
    PyTorchExport --> ONNX_Model["ONNX Model"]
    TF2ONNX --> ONNX_Model
    Caffe2ONNX --> ONNX_Model
    ONNX --> ONNX_Model
    
    ONNX_Model --> ONNX2TNN
    ONNX2TNN --> TNNProto
    ONNX2TNN --> TNNModel
    
    TNNProto --> TNN
    TNNModel --> TNN
```

Sources: [doc/cn/user/convert.md:1-28](), [doc/en/user/convert_en.md:1-31]()

## Core Components of ONNX Conversion

The ONNX conversion system in TNN involves several key software components that work together to transform ONNX models into TNN format:

```mermaid
classDiagram
    class OnnxOpConverter {
        +string TNNOpType(NodeProto& node)
        +string TNNLayerParam(NodeProto& node)
        +bool HasLayerResource()
        +int WriteTNNModel()
        +GetValidInputNames()
        +GetValidOutputNames()
    }
    
    class OnnxOpConverterManager {
        -map converter_map_
        +Shared()
        +GetOnnxOpConverter()
        +SetOnnxOpConverter()
    }
    
    class Serializer {
        +PutInt()
        +PutString()
        +PutRaw()
    }
    
    class RawBuffer {
        -shared_ptr<char> buff_
        -DataType data_type_
        -DimsVector dims_
        +SetDataType()
        +GetDataType()
        +GetBytesSize()
    }
    
    OnnxOpConverterManager --> OnnxOpConverter : manages
    OnnxOpConverter --> Serializer : uses
    OnnxOpConverter --> RawBuffer : processes
```

### 1. OnnxOpConverter

This is the base class for all ONNX operator converters. Each specific operator (like Conv, Pool, etc.) has a dedicated converter that inherits from this base class.

Key methods:
- `TNNOpType`: Maps ONNX operator type to TNN operator type
- `TNNLayerParam`: Converts operator parameters to TNN format
- `WriteTNNModel`: Serializes weights and other resources

Source: [tools/onnx2tnn/src/core/layer/onnx_op_converter.h:54-102]()

### 2. OnnxOpConverterManager

A singleton class that manages all operator converters. When converting an ONNX model, this manager looks up the appropriate converter for each ONNX operator.

Key methods:
- `GetOnnxOpConverter`: Retrieves converter for a specific ONNX operator
- `SetOnnxOpConverter`: Registers a new converter

Source: [tools/onnx2tnn/src/core/layer/onnx_op_converter.h:104-115](), [tools/onnx2tnn/src/core/layer/onnx_op_converter.cc:341-372]()

### 3. RawBuffer

Represents a data buffer for storing tensor data. Handles various data types (float, half-precision, int8, etc.).

Key methods:
- `SetDataType`: Specifies the buffer's data type
- `GetBytesSize`: Returns the buffer size in bytes
- `GetBufferDims`: Returns tensor dimensions

Source: [source/tnn/interpreter/raw_buffer.h:30-70](), [source/tnn/interpreter/raw_buffer.cc:27-253]()

### 4. Serializer/Deserializer

These classes handle reading and writing TNN model files.

Key methods:
- `PutRaw`: Writes tensor data to model file
- `GetRaw`: Reads tensor data from model file

Source: [source/tnn/interpreter/tnn/objseri.h:32-206]()

## Detailed Conversion Process

The ONNX-to-TNN conversion follows this process:

```mermaid
graph TD
    A["ONNX Model (.onnx)"] --> B["Parse ONNX Model"]
    B --> C["Extract Weights & Network Structure"]
    C --> D["For each ONNX operator"]
    D --> E["Find corresponding TNN operator converter"]
    E --> F["Convert operator parameters"]
    F --> G["Convert operator weights"]
    G --> H["Generate TNN operator representation"]
    H --> I{"More operators?"}
    I -->|"Yes"| D
    I -->|"No"| J["Serialize to .tnnproto (structure)"]
    J --> K["Serialize to .tnnmodel (weights)"]
    K --> L["TNN Model"]
```

For each ONNX operator (e.g., Conv, Pool), the system:
1. Identifies the corresponding TNN operator type
2. Converts the operator's parameters
3. Converts any weights or resources
4. Serializes the operator to TNN format

Source: [tools/onnx2tnn/src/core/layer/onnx_op_converter.cc:93-123](), [tools/onnx2tnn/src/core/layer/onnx_converter_scatter_nd.cc:16-99]()

## Using the ONNX Conversion Tools

TNN provides two main tools for ONNX conversion:

### 1. convert2tnn

This integrated tool can convert models from various formats (ONNX, TensorFlow, Caffe, TFLite) to TNN.

```shell
# Convert ONNX model
python3 converter.py onnx2tnn model.onnx -optimize -v=v1.0 -o output_dir/
```

Source: [doc/en/user/convert_en.md:83-109]()

### 2. onnx2tnn

This specialized tool converts ONNX models to TNN.

```shell
python3 onnx2tnn.py model.onnx -optimize -v=v1.0 -o output_dir/
```

Source: [doc/cn/user/onnx2tnn.md:102-151](), [doc/en/user/onnx2tnn_en.md:103-158]()

### Command-line Options

Both tools support similar options:

| Option | Description |
|--------|-------------|
| `-optimize` | Enable lossless operator fusion optimization. Recommended for models with fixed input shapes. |
| `-v` | Specify model version (e.g., v1.0). Helps with tracking. |
| `-half` | Save model in FP16 format to reduce size. |
| `-o` | Specify output directory. |
| `-align` | Verify the converted model by comparing outputs with original model. |
| `-input_file` | Specify input data file for verification. |
| `-ref_file` | Specify reference output file for verification. |
| `-input_shape` | Manually set static input shape (useful for dynamic shapes). |

Source: [doc/en/user/convert_en.md:119-147](), [doc/cn/user/onnx2tnn.md:113-151]()

## Model Verification

The `-align` option verifies that the converted TNN model produces the same outputs as the original model. This is essential for ensuring conversion correctness.

Alignment options:
- `-align` or `-align output`: Compare only final outputs
- `-align all`: Compare all intermediate outputs to find first mismatch

To use alignment, you need input and reference data files in a specific format.

### Input File Format Example

```
2                  # Number of inputs
in0 4 1 3 1 1 3    # Name, dimension count, dimensions, data type (3=float)
2                  # Data values
4
3
in1 4 1 2 2 1 0    
0.1                
0.2                
0.3                
0.4
```

### Output File Format Example

```
2                  # Number of outputs
out0 2 1 3 0       # Name, dimension count, dimensions, data type (0=float)
0.1                # Data values
0.2
0.3
out1 4 1 2 2 1 0
0.1
0.2
0.3
0.4
```

Source: [doc/en/user/convert_en.md:572-628](), [doc/cn/user/convert.md:574-628]()

## Supported Operators and Limitations

TNN supports numerous ONNX operators, but with some constraints:

- Only 4D (NCHW) data types are fully supported
- Batch size should preferably be set to 1
- Asymmetric padding in pool operations is not supported
- There may be inconsistencies between onnxruntime and PyTorch for upsample operations with align_corners=0

For a complete list of supported operators, see [Model Support](#4.3).

Sources: [doc/en/user/onnx2tnn_en.md:162-166](), [doc/cn/user/onnx2tnn.md:155-159]()

## Docker Usage (Recommended)

To simplify the installation and setup process, TNN provides a Docker image with all necessary dependencies pre-installed.

```shell
# Pull the Docker image
docker pull ccr.ccs.tencentyun.com/qcloud/tnn-convert

# Rename for convenience
docker tag ccr.ccs.tencentyun.com/qcloud/tnn-convert tnn-convert:latest
docker rmi ccr.ccs.tencentyun.com/qcloud/tnn-convert

# Convert model (mount current directory to /workspace in the container)
docker run --volume=$(pwd):/workspace -it tnn-convert:latest python3 ./converter.py onnx2tnn \
    /workspace/model.onnx \
    -optimize \
    -v v1.0 \
    -align \
    -input_file /workspace/in.txt \
    -ref_file /workspace/ref.txt
```

Source: [doc/en/user/convert_en.md:32-89](), [doc/cn/user/convert.md:28-89]()

## Converting from Other Frameworks

For specific instructions on converting from other frameworks:

- **PyTorch to TNN**: PyTorch can export directly to ONNX, which can then be converted to TNN using onnx2tnn
- **TensorFlow to TNN**: Convert TensorFlow to ONNX using tf2onnx, then convert to TNN
- **Caffe to TNN**: Convert Caffe to ONNX using caffe2onnx, then convert to TNN
- **TensorFlow-Lite to TNN**: Convert directly using tflite2tnn

Sources: [doc/en/user/onnx2tnn_en.md:168-197](), [doc/cn/user/caffe2tnn.md:1-139](), [doc/cn/user/tf2tnn.md:1-39](), [doc/cn/user/tflite2tnn.md:1-95]()

---

# Page: TFLite Conversion

# TFLite Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [doc/cn/user/caffe2tnn.md](doc/cn/user/caffe2tnn.md)
- [doc/cn/user/convert.md](doc/cn/user/convert.md)
- [doc/cn/user/onnx2tnn.md](doc/cn/user/onnx2tnn.md)
- [doc/cn/user/support_tflite_mode.md](doc/cn/user/support_tflite_mode.md)
- [doc/cn/user/tf2tnn.md](doc/cn/user/tf2tnn.md)
- [doc/cn/user/tflite2tnn.md](doc/cn/user/tflite2tnn.md)
- [doc/en/user/caffe2tnn_en.md](doc/en/user/caffe2tnn_en.md)
- [doc/en/user/convert_en.md](doc/en/user/convert_en.md)
- [doc/en/user/onnx2tnn_en.md](doc/en/user/onnx2tnn_en.md)
- [doc/en/user/support_tflite_mode_en.md](doc/en/user/support_tflite_mode_en.md)
- [doc/en/user/tflite2tnn_en.md](doc/en/user/tflite2tnn_en.md)
- [tools/converter/source/onnx/onnx_base_converter.cc](tools/converter/source/onnx/onnx_base_converter.cc)
- [tools/converter/source/tflite/tflite_binary_converter.cc](tools/converter/source/tflite/tflite_binary_converter.cc)
- [tools/converter/source/tflite/tflite_concate_converter.cc](tools/converter/source/tflite/tflite_concate_converter.cc)
- [tools/converter/source/tflite/tflite_conv2d_converter.cc](tools/converter/source/tflite/tflite_conv2d_converter.cc)
- [tools/converter/source/tflite/tflite_converter.cc](tools/converter/source/tflite/tflite_converter.cc)
- [tools/converter/source/tflite/tflite_converter.h](tools/converter/source/tflite/tflite_converter.h)
- [tools/converter/source/tflite/tflite_custom_converter.cc](tools/converter/source/tflite/tflite_custom_converter.cc)
- [tools/converter/source/tflite/tflite_fully_connected_converter.cc](tools/converter/source/tflite/tflite_fully_connected_converter.cc)
- [tools/converter/source/tflite/tflite_op_converter.cc](tools/converter/source/tflite/tflite_op_converter.cc)
- [tools/converter/source/tflite/tflite_op_converter.h](tools/converter/source/tflite/tflite_op_converter.h)
- [tools/converter/source/tflite/tflite_pad_converter.cc](tools/converter/source/tflite/tflite_pad_converter.cc)
- [tools/converter/source/tflite/tflite_pool2d_converter.cc](tools/converter/source/tflite/tflite_pool2d_converter.cc)
- [tools/converter/source/tflite/tflite_prelu_converter.cc](tools/converter/source/tflite/tflite_prelu_converter.cc)
- [tools/converter/source/tflite/tflite_reduce_converter.cc](tools/converter/source/tflite/tflite_reduce_converter.cc)
- [tools/converter/source/tflite/tflite_reshape_converter.cc](tools/converter/source/tflite/tflite_reshape_converter.cc)
- [tools/converter/source/tflite/tflite_softmax_converter.cc](tools/converter/source/tflite/tflite_softmax_converter.cc)
- [tools/converter/source/tflite/tflite_squeeze_converter.cc](tools/converter/source/tflite/tflite_squeeze_converter.cc)
- [tools/converter/source/tflite/tflite_utils.cc](tools/converter/source/tflite/tflite_utils.cc)
- [tools/converter/source/tflite/tflite_utils.h](tools/converter/source/tflite/tflite_utils.h)

</details>



This document describes how to convert TensorFlow Lite (TFLite) models to TNN format. Unlike other model formats (PyTorch, TensorFlow, Caffe) which require conversion through ONNX as an intermediate format, TFLite models can be converted directly to TNN.

## Overview of TFLite Conversion

TNN provides a dedicated conversion tool to transform TFLite models into TNN's native format. This allows deployment on various platforms supported by TNN, including mobile devices, embedded systems, and more.

```mermaid
graph TD
    subgraph "Model Conversion Pipeline"
        TFLiteModel["TensorFlow Lite Model (.tflite)"]
        TFLiteConverter["tflite2tnn Converter"]
        TNNModel["TNN Model (.tnnproto/.tnnmodel)"]
    end
    
    TFLiteModel --> TFLiteConverter
    TFLiteConverter --> TNNModel
```

Sources: [doc/cn/user/convert.md:525-547](doc/cn/user/convert.md:525-547), [doc/en/user/convert_en.md:199-204](doc/en/user/convert_en.md:199-204)

## Conversion Architecture

The TFLite conversion system in TNN follows a layered architecture that transforms the input TFLite model into TNN's native format:

```mermaid
graph TD
    subgraph "TFLite Model Components"
        TFLiteOps["TFLite Operators"]
        TFLiteTensors["TFLite Tensors"]
        TFLiteBuffer["TFLite Buffers"]
    end
    
    subgraph "TFLite Converter Components"
        TFLite2Tnn["TFLite2Tnn Class"]
        ConverterManager["TFLiteOpConverterManager"]
        OpConverters["Operator Converters"]
        Utils["TFLite Utils"]
    end
    
    subgraph "TNN Model Components"
        TNNStruct["NetStructure"]
        TNNResource["NetResource"]
    end
    
    TFLiteOps --> TFLite2Tnn
    TFLiteTensors --> TFLite2Tnn
    TFLiteBuffer --> TFLite2Tnn
    
    TFLite2Tnn -- "1. Search converter" --> ConverterManager
    ConverterManager -- "2. Return converter" --> TFLite2Tnn
    TFLite2Tnn -- "3. Execute conversion" --> OpConverters
    OpConverters -- "4. Use utilities" --> Utils
    
    OpConverters -- "5. Construct layers" --> TNNStruct
    OpConverters -- "6. Generate resources" --> TNNResource
```

Sources: [tools/converter/source/tflite/tflite_converter.cc:54-153](tools/converter/source/tflite/tflite_converter.cc:54-153), [tools/converter/source/tflite/tflite_op_converter.h:18-88](tools/converter/source/tflite/tflite_op_converter.h:18-88)

### Core Components

1. **TFLite2Tnn Class**: The main class responsible for managing the conversion process. It reads the TFLite model, extracts model information, and orchestrates the conversion.

2. **TFLiteOpConverterManager**: Manages the registration and retrieval of operator converters.

3. **Operator Converters**: Implementation of specific TFLite operator to TNN layer conversions. Each converter handles a specific type of operator.

4. **Utility Functions**: Helper functions for common conversion tasks like tensor shape conversion, data type conversion, etc.

Sources: [tools/converter/source/tflite/tflite_converter.h:16-44](tools/converter/source/tflite/tflite_converter.h:16-44), [tools/converter/source/tflite/tflite_op_converter.cc:17-95](tools/converter/source/tflite/tflite_op_converter.cc:17-95)

## Using the TFLite Converter

### Method 1: Using Docker (Recommended)

Using the Docker image is the simplest way to convert models:

```bash
docker pull ccr.ccs.tencentyun.com/qcloud/tnn-convert
docker run --volume=$(pwd):/workspace -it tnn-convert:latest python3 ./converter.py tflite2tnn \
    /workspace/mobilenet_v1_1.0_224.tflite \
    -v v1.0 \
    -align \
    -input_file /workspace/in.txt \
    -ref_file /workspace/ref.txt
```

Sources: [doc/cn/user/convert.md:36-55](doc/cn/user/convert.md:36-55), [doc/en/user/convert_en.md:36-59](doc/en/user/convert_en.md:36-59)

### Method 2: Manual Installation

If you prefer not to use Docker:

1. **Install dependencies**:
   ```bash
   # Install protobuf, python, and other dependencies
   pip3 install numpy protobuf onnxruntime onnx
   ```

2. **Compile the converter**:
   ```bash
   cd <path-to-tnn>/tools/convert2tnn
   ./build.sh
   ```

3. **Run the converter**:
   ```bash
   python3 converter.py tflite2tnn path_to_model.tflite -o output_dir -v v1.0
   ```

Sources: [doc/cn/user/tflite2tnn.md:8-59](doc/cn/user/tflite2tnn.md:8-59), [doc/en/user/tflite2tnn_en.md:9-60](doc/en/user/tflite2tnn_en.md:9-60)

## Command Line Arguments

The TFLite converter supports these key command-line arguments:

| Argument | Description |
|----------|-------------|
| `-v VERSION` | Model version string (e.g., v1.0) |
| `-o OUTPUT_DIR` | Output directory for the TNN model |
| `-half` | Save model using FP16 (half precision) |
| `-align` | Align the converted model with the original TFLite model |
| `-input_file PATH` | Input file for model alignment verification |
| `-ref_file PATH` | Reference file for model alignment verification |
| `-debug` | Enable debug logs during conversion |
| `-int8` | Save model using 8-bit quantization |

Sources: [doc/en/user/convert_en.md:111-148](doc/en/user/convert_en.md:111-148), [doc/cn/user/convert.md:110-144](doc/cn/user/convert.md:110-144)

## Implementation Details

### Conversion Process

The conversion from TFLite to TNN includes these key steps:

1. **Model Loading**: Read and parse the TFLite model file using FlatBuffers
2. **Input/Output Detection**: Identify model inputs and outputs
3. **Operator Conversion**: Convert each TFLite operator to the equivalent TNN layer
4. **Resource Generation**: Create TNN resources (weights, biases, etc.)
5. **Model Output**: Write the converted model to TNN format files (.tnnproto and .tnnmodel)

Sources: [tools/converter/source/tflite/tflite_converter.cc:54-153](tools/converter/source/tflite/tflite_converter.cc:54-153), [tools/converter/source/tflite/tflite_converter.cc:154-195](tools/converter/source/tflite/tflite_converter.cc:154-195)

### Operator Converters

Each TFLite operator type has a dedicated converter that implements the `TFLiteOpConverter` interface:

```mermaid
classDiagram
    class TFLiteOpConverter {
        <<interface>>
        +exec(NetStructure&, NetResource&, ...) Status
        +TNNOpType(op_code, quantized_model) string
        +ActivationType(tf_lite_operator, op_code) ActivationFunctionType
        +SeparateActivation(NetStructure&, activation_type) Status
        +InsertBlobs(NetStructure&) void
    }
    
    class TFLiteConv2DConverter {
        +exec(NetStructure&, NetResource&, ...) Status
        +TNNOpType(op_code, quantized_model) string
        +ActivationType(tf_lite_operator, op_code) ActivationFunctionType
    }
    
    class TFLitePoolConverter {
        +exec(NetStructure&, NetResource&, ...) Status
        +TNNOpType(op_code, quantized_model) string
        +ActivationType(tf_lite_operator, op_code) ActivationFunctionType
    }
    
    class TFLiteSoftmaxConverter {
        +exec(NetStructure&, NetResource&, ...) Status
        +TNNOpType(op_code, quantized_model) string
        +ActivationType(tf_lite_operator, op_code) ActivationFunctionType
    }
    
    TFLiteOpConverter <|-- TFLiteConv2DConverter
    TFLiteOpConverter <|-- TFLitePoolConverter
    TFLiteOpConverter <|-- TFLiteSoftmaxConverter
```

Sources: [tools/converter/source/tflite/tflite_op_converter.h:24-45](tools/converter/source/tflite/tflite_op_converter.h:24-45), [tools/converter/source/tflite/tflite_conv2d_converter.cc:22-168](tools/converter/source/tflite/tflite_conv2d_converter.cc:22-168), [tools/converter/source/tflite/tflite_pool2d_converter.cc:19-104](tools/converter/source/tflite/tflite_pool2d_converter.cc:19-104)

### Layout and Data Type Conversion

TFLite uses NHWC tensor layout (batch, height, width, channels), while TNN uses NCHW (batch, channels, height, width). The converter includes utility functions to handle these conversions:

```cpp
// Shape format conversion NHWC -> NCHW
bool ConvertShapeFormatTFLite(std::vector<int32_t>& shape) {
    if (shape.size() == 4) {
        // shape [n, h, w, c] -> shape [n, c, h, w]
        auto h = shape[1];
        auto w = shape[2];
        auto c = shape[3];
        shape[1] = c;
        shape[2] = h;
        shape[3] = w;
    }
    // ...
}
```

Sources: [tools/converter/source/tflite/tflite_utils.cc:65-90](tools/converter/source/tflite/tflite_utils.cc:65-90), [tools/converter/source/tflite/tflite_utils.cc:245-266](tools/converter/source/tflite/tflite_utils.cc:245-266)

## Supported Operators and Models

The converter supports a wide range of TFLite operators:

| TFLite Operator | TNN Operator | Support |
|-----------------|--------------|---------|
| Add | Add | Yes |
| Average_Pool_2d | Pooling | Yes |
| Conv_2d | Convolution | Yes |
| Depthwise_Conv_2d | Convolution | Yes |
| Full_Connected | InnerProduct | Yes |
| Softmax | Softmax | Yes |
| Reshape | Reshape | Yes |
| Squeeze | Squeeze | Yes |
| Pad | Pad | Yes |
| PReLU | PReLU | Yes |

Many models have been tested for successful conversion, including:
- MobileNet v1/v2
- InceptionV3/V4
- ResNet
- VGG16
- SSD
- YOLO Tiny

Sources: [doc/cn/user/support_tflite_mode.md:6-41](doc/cn/user/support_tflite_mode.md:6-41), [doc/cn/user/support_tflite_mode.md:46-63](doc/cn/user/support_tflite_mode.md:46-63)

## Model Verification and Alignment

To ensure the converted model produces correct results, the converter provides model alignment functionality:

1. Input example data is provided via `-input_file`
2. Reference output data is provided via `-ref_file`
3. The converter runs inference on both models and compares the outputs
4. If differences are detected, a report is generated

This helps verify that the converted model behaves identically to the original.

Sources: [doc/en/user/convert_en.md:135-142](doc/en/user/convert_en.md:135-142), [doc/cn/user/convert.md:160-172](doc/cn/user/convert.md:160-172)

## Quantization Support

The TFLite converter supports both floating-point and quantized models:

1. **FP32**: Standard 32-bit floating-point model (default)
2. **FP16**: 16-bit floating-point model (use `-half` flag)
3. **INT8**: 8-bit quantized model (use `-int8` flag)

For quantized models, the converter maintains the quantization parameters and creates appropriate scale resources in the TNN model.

Sources: [tools/converter/source/tflite/tflite_converter.cc:172-195](tools/converter/source/tflite/tflite_converter.cc:172-195), [tools/converter/source/tflite/tflite_utils.cc:207-242](tools/converter/source/tflite/tflite_utils.cc:207-242)

## Common Issues and Troubleshooting

1. **Unsupported Operators**: If your model contains unsupported operators, you'll see an error message. Consider using a supported alternative operator.

2. **Input Shape Issues**: If your model has dynamic input shapes, avoid using the `-optimize` flag which assumes fixed shapes.

3. **Alignment Failures**: If model alignment fails, check your input and reference data formats. Alignment can fail due to minor numerical differences that don't affect practical usage.

4. **Quantization Errors**: When converting quantized models, ensure the TFLite model uses supported quantization schemes (per-tensor or per-channel).

Sources: [doc/cn/user/convert.md:134-144](doc/cn/user/convert.md:134-144), [doc/en/user/convert_en.md:128-143](doc/en/user/convert_en.md:128-143)

---

# Page: Model Verification

# Model Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [platforms/android/model_check_android.sh](platforms/android/model_check_android.sh)
- [platforms/windows/build_model_check.bat](platforms/windows/build_model_check.bat)
- [source/tnn/device/cpu/acc/cpu_gathernd_layer_acc.cc](source/tnn/device/cpu/acc/cpu_gathernd_layer_acc.cc)
- [source/tnn/device/metal/CMakeLists.txt](source/tnn/device/metal/CMakeLists.txt)
- [source/tnn/utils/mat_converter_utils.cc](source/tnn/utils/mat_converter_utils.cc)
- [source/tnn/utils/mat_converter_utils.h](source/tnn/utils/mat_converter_utils.h)
- [source/tnn/utils/split_utils.cc](source/tnn/utils/split_utils.cc)
- [tools/common/file_reader.cc](tools/common/file_reader.cc)
- [tools/common/file_reader.h](tools/common/file_reader.h)
- [tools/convert2tnn/utils/align_model.py](tools/convert2tnn/utils/align_model.py)
- [tools/convert2tnn/utils/data.py](tools/convert2tnn/utils/data.py)
- [tools/convert2tnn/utils/fix_tnn_output.py](tools/convert2tnn/utils/fix_tnn_output.py)
- [tools/convert2tnn/utils/run_onnx_model.py](tools/convert2tnn/utils/run_onnx_model.py)
- [tools/convert2tnn/utils/run_src_model.py](tools/convert2tnn/utils/run_src_model.py)
- [tools/converter/source/tflite/tflite_argmax_or_argmin_converter.cc](tools/converter/source/tflite/tflite_argmax_or_argmin_converter.cc)
- [tools/converter/source/tflite/tflite_cast_converter.cc](tools/converter/source/tflite/tflite_cast_converter.cc)
- [tools/model_check/CMakeLists.txt](tools/model_check/CMakeLists.txt)
- [tools/model_check/flags.cc](tools/model_check/flags.cc)
- [tools/model_check/flags.h](tools/model_check/flags.h)
- [tools/model_check/main.cc](tools/model_check/main.cc)
- [tools/model_check/model_checker.cc](tools/model_check/model_checker.cc)
- [tools/model_check/model_checker.h](tools/model_check/model_checker.h)
- [tools/onnx2tnn/src/core/layer/onnx_converter_gather.cc](tools/onnx2tnn/src/core/layer/onnx_converter_gather.cc)
- [tools/onnx2tnn/src/core/layer/onnx_converter_onehot.cc](tools/onnx2tnn/src/core/layer/onnx_converter_onehot.cc)
- [tools/quantization/CMakeLists.txt](tools/quantization/CMakeLists.txt)

</details>



Model Verification is a critical component in the TNN framework that ensures converted models produce the same outputs as their original formats. It provides tools to validate that models converted from ONNX, TensorFlow, TensorFlow Lite, and other formats to TNN format maintain their accuracy and correctness.

## Overview

The TNN Model Verification system enables users to:

1. Compare outputs between original models (ONNX, TFLite, etc.) and converted TNN models
2. Verify layer-by-layer computation accuracy
3. Identify and debug discrepancies in model behavior
4. Test models across different hardware backends (CPU, GPU, NPU, etc.)

## Model Verification Architecture

The Model Verification system consists of core components that work together to validate model conversions:

```mermaid
flowchart TD
    subgraph Input["Input Sources"]
        RandData["Random Data Generator"]
        UserFile["User Input Files"]
        ImgData["Image Data"]
    end

    subgraph VerificationTools["Verification Tools"]
        ModelCheck["model_check Tool"]
        AlignModel["align_model.py"]
        RunOnnx["run_onnx_model.py"]
    end

    subgraph CoreEngine["Core Verification Engine"]
        ModelChecker["ModelChecker Class"]
        BlobComp["Blob Data Comparison"]
        MatConverter["Mat Converter Utils"]
        FileReader["File Reader"]
    end

    subgraph Backends["TNN Backends"]
        CPUInst["CPU Instance"]
        DeviceInst["Device Instance\n(ARM/GPU/NPU)"]
    end

    Input --> VerificationTools
    VerificationTools --> CoreEngine
    CoreEngine --> Backends
    Backends --> CoreEngine
```

Sources: [tools/model_check/model_checker.cc:38-104](), [tools/convert2tnn/utils/align_model.py:35-90]()

### Key Components

1. **ModelChecker**: Core C++ class that handles model verification logic
2. **align_model.py**: Python utility that aligns and verifies TNN models against original formats
3. **File Reader**: Handles input/output data in various formats (TEXT, NPY, IMAGE)
4. **Model Check Tool**: Command-line interface for model verification

## Verification Process

The verification process compares the outputs of TNN models against reference outputs:

```mermaid
sequenceDiagram
    participant User
    participant ModelCheck as "Model Check Tool"
    participant TNN as "TNN Runtime"
    participant Ref as "Reference Model"
    
    User->>ModelCheck: Provide model and input data
    ModelCheck->>TNN: Initialize TNN instances (CPU & Device)
    ModelCheck->>TNN: Feed input data
    
    alt Reference file provided
        ModelCheck->>Ref: Get reference outputs
    else No reference file
        ModelCheck->>TNN: Run CPU instance as reference
    end
    
    ModelCheck->>TNN: Run device instance
    TNN-->>ModelCheck: Return device outputs
    
    ModelCheck->>ModelCheck: Compare outputs
    ModelCheck-->>User: Report verification results
```

Sources: [tools/model_check/model_checker.cc:111-125](), [tools/model_check/model_checker.cc:258-383]()

## Verification Modes

The Model Verification system supports three primary modes of operation:

### 1. Output-Only Verification

Compares only the final outputs of the model, useful for quick checks:

```mermaid
flowchart LR
    InputData["Input Data"] --> TNNModel["TNN Model"]
    InputData --> RefModel["Reference Model"]
    TNNModel --> TNNOutput["TNN Output"]
    RefModel --> RefOutput["Reference Output"]
    TNNOutput --> Compare["Compare\nOutputs"]
    RefOutput --> Compare
    Compare --> Result["Verification\nResult"]
```

Sources: [tools/model_check/model_checker.cc:258-383]()

### 2. Layer-by-Layer Verification

Verifies each layer's output against reference implementation:

```mermaid
flowchart LR
    subgraph Layers["Layer-by-Layer Checking"]
        direction TB
        L1["Layer 1"] --> L2["Layer 2"]
        L2 --> L3["Layer 3"]
        L3 --> LN["Layer N"]
    end
    
    CPUInst["CPU Instance"] --> Layers
    DeviceInst["Device Instance"] --> Layers
    Layers --> Results["Verification Results"]
```

Sources: [tools/model_check/model_checker.cc:148-197]()

### 3. Verification from Dump Files

Uses pre-dumped layer outputs to verify model behavior:

```mermaid
flowchart LR
    Input["Input Data"] --> TNNModel["TNN Model"]
    DumpFiles["Dumped Layer\nOutputs"] --> Compare["Compare Outputs"]
    TNNModel --> Compare
    Compare --> Results["Verification Results"]
```

Sources: [tools/model_check/model_checker.cc:199-256]()

## Data Preparation and Comparison

### Input Data Handling

The system supports multiple ways to provide input data:

1. **User-provided input files**: Text, NumPy arrays, or images
2. **Random generated data**: Automatically generated for testing
3. **Image preprocessing**: Special handling for image inputs

```mermaid
flowchart TD
    subgraph InputSources["Input Sources"]
        TextFile["TEXT Files"]
        ImageFile["IMAGE Files"]
        RandomGen["Random Generator"]
    end
    
    subgraph DataProcessing["Data Processing"]
        FileReader["FileReader"]
        MatConverter["MatConverter"]
    end
    
    subgraph ModelInput["Model Input"]
        InputBlob["Input Blobs"]
    end
    
    InputSources --> DataProcessing
    DataProcessing --> ModelInput
```

Sources: [tools/common/file_reader.cc:60-186](), [tools/model_check/model_checker.cc:462-546]()

### Output Comparison

The system uses sophisticated comparison methods to verify model outputs:

1. **Direct comparison**: Element-wise comparison within error tolerance
2. **Cosine similarity**: For comparing floating-point outputs with potential numerical differences

```mermaid
flowchart TD
    TNNOutput["TNN Output Data"] --> CompMethod
    RefOutput["Reference Output Data"] --> CompMethod
    
    subgraph CompMethod["Comparison Methods"]
        direction LR
        Direct["Direct Comparison"]
        Cosine["Cosine Similarity"]
    end
    
    CompMethod --> Result["Verification Result"]
```

Sources: [tools/model_check/model_checker.cc:731-810]()

## Command Line Usage

The model_check tool provides a command-line interface for model verification:

```
./model_check [-h] [-p] <tnnproto> [-m] <tnnmodel> [-d] <device> [-i] <input> [-f] <reference> [-e] [-b] [-do] <output_path>
```

Key options:
- `-p`: TNN proto file path
- `-m`: TNN model file path
- `-d`: Device type (ARM/OPENCL/HUAWEI_NPU/etc.)
- `-i`: Input file path
- `-f`: Reference output file path
- `-e`: Only check final outputs
- `-b`: Check result with multiple batches
- `-do`: Dump output path for debugging

Sources: [tools/model_check/main.cc:149-167](), [tools/model_check/main.cc:185-323]()

## Platform Support

The Model Verification system supports multiple platforms:

| Platform | Script/Tool | Features |
|----------|-------------|----------|
| Android | model_check_android.sh | Supports ARM, OpenCL, Huawei NPU backends |
| Windows | build_model_check.bat | Supports x86, OpenCL backends |
| Linux/macOS | model_check | Supports all backends |

Sources: [platforms/android/model_check_android.sh:26-47](), [platforms/windows/build_model_check.bat:27-36]()

## Python Integration

For automated testing and model conversion workflows, TNN provides Python utilities:

```mermaid
flowchart TD
    SourceModel["Source Model\n(ONNX/TFLite)"] --> Convert2TNN["convert2tnn.py"]
    Convert2TNN --> TNNModel["TNN Model"]
    TNNModel --> AlignModel["align_model.py"]
    SourceModel --> AlignModel
    AlignModel --> VerificationResult["Verification Result"]
```

The `align_model.py` utility provides a high-level API for model verification:

```python
align_model(original_model_path, tnn_proto_path, tnn_model_path, 
            input_file_path=None, refer_path=None, 
            specify_input_args=None, is_tflite=False)
```

Sources: [tools/convert2tnn/utils/align_model.py:457-523]()

## Debugging Failed Verifications

When verification fails, the system provides several debugging options:

1. **Dump layer outputs**: Save intermediate layer outputs for comparison
2. **Unaligned layer detection**: Identify which specific layers are causing issues
3. **Detailed comparison**: Show exact numerical differences between outputs

```mermaid
flowchart TD
    FailedVerification["Failed Verification"] --> DebugOptions
    
    subgraph DebugOptions["Debugging Options"]
        DumpOutput["Dump Layer Outputs\n(-do option)"]
        UnalignedLayers["Dump Unaligned Layers\n(-du option)"]
        DetailedComp["Detailed Comparison"]
    end
    
    DebugOptions --> FixIssues["Fix Model Issues"]
```

Sources: [tools/model_check/model_checker.cc:697-724]()

## Conclusion

The Model Verification system is an essential tool in the TNN framework that ensures model conversion accuracy. By providing multiple verification methods and debugging options, it helps users identify and resolve issues in converted models, ensuring consistent behavior across different hardware backends.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This document explains how to deploy TNN models on various platforms including iOS, Android, Linux, Windows, and macOS. It covers the deployment process, platform-specific configurations, and optimization options. For specific details about building TNN from source, see [Build System](#6).

## Deployment Process Overview

The general process for deploying TNN models involves these key steps:

```mermaid
graph TD
    A["Convert Model"] --> B["Compile TNN for Target Platform"]
    B --> C["Integrate TNN into Application"]
    C --> D["Load and Run Model"]
    
    subgraph "Model Preparation"
        A
    end
    
    subgraph "Platform Integration"
        B
        C
    end
    
    subgraph "Runtime Execution"
        D
    end
```

Sources: [doc/en/user/compile_en.md:1-37](), [doc/en/user/demo_en.md:1-22]()

## Platform-Specific Deployment

### iOS & macOS Deployment

#### Integration Steps

1. After compilation, integrate the generated `tnn.framework` and `tnn.bundle` into your iOS app:
   - Add both files to the root directory of your iOS app project
   - In Xcode project settings, find `Build Setting -> Linking-> Other Linker Flags`
   - Add `-force_load "$(SRCROOT)/tnn.framework"` to the flags

#### Limitations

Currently, the compiled `tnn.framework` supports running on both CPU and GPU of iOS devices, but only supports GPU acceleration on macOS. Support for macOS CPU will be added in future updates.

Sources: [doc/en/user/compile_en.md:5-32]()

### Android Deployment

#### Integration Steps

1. Add the compiled TNN libraries to your Android project
2. If using TNN as a static library, add `-Wl,--whole-archive tnn -Wl,--no-whole-archive` to the linker flags

#### CMake Configuration

For Android deployment, the CMake configuration controls which hardware features are enabled:

```cmake
set(TNN_OPENCL_ENABLE ON)     # Enable OpenCL GPU acceleration
set(TNN_ARM_ENABLE ON)        # Enable ARM CPU optimization
set(TNN_ARM82_ENABLE ON)      # Enable ARMv8.2 features (for arm64-v8a)
set(TNN_HUAWEI_NPU_ENABLE ON) # Enable Huawei NPU acceleration
```

These settings can be configured in your project's `CMakeLists.txt` file.

#### Huawei NPU Support

To enable Huawei NPU support:
1. Download the NPU DDK and place it in the specified directory
2. Set `TNN_HUAWEI_NPU_ENABLE` to `ON` in your `CMakeLists.txt` file
3. Only phones with ROM version ≥ 100.320.xxx.xxxx support the NPU features

Sources: [doc/en/user/compile_en.md:34-73](), [examples/android/demo/CMakeLists.txt:1-38](), [doc/en/user/demo_en.md:133-158]()

### Linux Deployment

TNN supports deployment on various Linux platforms with different hardware configurations:

#### x86 Linux

Two deployment options are available:
- Native CPU acceleration: `./build_linux_native.sh`
- Intel OpenVINO acceleration: `./build_x86_linux.sh`

#### ARM Linux

For embedded or ARM-based Linux systems:
- Use `build_aarch64_linux.sh` (64-bit) or `build_armhf_linux.sh` (32-bit)
- Configure cross-compilation toolchain appropriately

#### CUDA Linux

For NVIDIA GPU acceleration:
- Set environment variables: `TENSORRT_ROOT_DIR` and `CUDNN_ROOT_DIR`
- Use `build_cuda_linux.sh` to compile

Sources: [doc/en/user/compile_en.md:116-161]()

### Windows Deployment

Similar to Linux, Windows has multiple deployment options:

#### x86 Windows

Two deployment options:
- Native CPU acceleration: `.\build_msvc_native.bat`
- Intel OpenVINO acceleration: `.\build_msvc.bat`

#### CUDA Windows

For NVIDIA GPU acceleration:
- Set CUDA paths in `build_cuda_msvc.bat`:
  ```
  set TENSORRT_ROOT_DIR=<TensorRT_path>
  set CUDNN_ROOT_DIR=<CuDNN_path>
  ```
- Execute `.\build_cuda_msvc.bat`

Sources: [doc/en/user/compile_en.md:162-209](), [scripts/build_cuda_msvc.bat:1-88]()

## Deployment Architecture

The following diagram illustrates the architecture of a TNN deployment:

```mermaid
graph TD
    App["User Application"] --> TNN["TNN_NS::Instance"]
    TNN --> Network["TNN_NS::AbstractNetwork"]
    Network --> DefaultNet["TNN_NS::DefaultNetwork"]
    DefaultNet --> Layers["TNN_NS::Layer System"]
    
    Layers --> BackendA["CPU Backend<br>TNN_NS::CpuDevice"]
    Layers --> BackendB["ARM Backend<br>TNN_NS::ArmDevice"]
    Layers --> BackendC["GPU Backend<br>TNN_NS::OpenCLDevice/MetalDevice"]
    Layers --> BackendD["NPU Backend<br>TNN_NS::HuaweiNpuDevice"]
    Layers --> BackendE["TensorRT Backend<br>TNN_NS::TensorRTDevice"]
    
    subgraph "Hardware Acceleration"
        BackendA
        BackendB
        BackendC
        BackendD
        BackendE
    end
```

Sources: [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc:1-110](), [platforms/windows/CMakeLists.txt:1-55]()

## Runtime Execution Flow

This sequence diagram shows how an application interacts with TNN during runtime:

```mermaid
sequenceDiagram
    participant App as Application
    participant Instance as TNN_NS::Instance
    participant Network as Network
    participant Layers as Layers
    participant Backend as Hardware Backend

    App->>Instance: CreateInstance()
    App->>Instance: Init(proto_path, model_path, options)
    Instance->>Network: CreateNetwork()
    App->>Instance: SetInputMat(input_mat)
    App->>Instance: Forward()
    Instance->>Network: Forward()
    Network->>Layers: Forward()
    Layers->>Backend: Execute on device
    Backend-->>Layers: Return results
    Layers-->>Network: Complete execution
    Network-->>Instance: Forward complete
    App->>Instance: GetOutputMat()
    Instance-->>App: Return output data
```

Sources: [doc/en/user/demo_en.md:558-587]()

## Configuration Options

TNN provides various options to configure deployment for specific requirements:

| Option | Default | Description |
|--------|:-------:|-------------|
| TNN_CPU_ENABLE | ON | C++ implementation for CPU execution |
| TNN_X86_ENABLE | OFF | x86 acceleration (OpenVINO integration) |
| TNN_ARM_ENABLE | OFF | ARM acceleration with NEON instructions |
| TNN_ARM82_ENABLE | OFF | ARMv8.2-A FP16 acceleration |
| TNN_METAL_ENABLE | OFF | Metal GPU acceleration (iOS/macOS) |
| TNN_OPENCL_ENABLE | OFF | OpenCL GPU acceleration |
| TNN_CUDA_ENABLE | OFF | CUDA acceleration |
| TNN_HUAWEI_NPU_ENABLE | OFF | Huawei NPU acceleration |
| TNN_RK_NPU_ENABLE | OFF | RKNPU acceleration |
| TNN_OPENMP_ENABLE | OFF | OpenMP multi-threading |
| TNN_BUILD_SHARED | ON | Build shared libraries (OFF for static) |
| TNN_QUANTIZATION_ENABLE | OFF | Enable quantization tools |
| TNN_BENCHMARK_MODE | OFF | Enable benchmark mode (auto-generated data) |

Sources: [doc/en/user/compile_en.md:264-288]()

## Demo Applications

TNN provides several demo applications that demonstrate deployment across different platforms:

### iOS Demo
- Face detection 
- Image classification
- OCR (with OpenCV dependency)

### Android Demo
- Face detection (image and video)
- Image classification
- OCR (with OpenCV dependency)
- Huawei NPU acceleration examples

### Linux/Mac/Windows/ARM Linux/CUDA Linux Demos
- Image classification
- Face detection
- Object detection
- Reading comprehension
- Pose detection
- Text recognition
- Webcam-based face alignment

Sources: [doc/en/user/demo_en.md:5-541]()

## Function Flow Example

Here's how the code flow typically works in a TNN deployment:

```mermaid
graph TD
    A["Create Predictor<br>ImageClassifier/UltraFaceDetector"] --> B["Initialize Predictor<br>predictor->Init(option)"]
    B --> C["Create Input Mat<br>std::make_shared<TNN_NS::Mat>()"]
    C --> D["Execute Model<br>predictor->Predict(input, output)"]
    D --> E["Process Results"]
    
    subgraph "Device Selection"
        B1["CPU: option->compute_units = TNN_NS::TNNComputeUnitsCPU"]
        B2["GPU: option->compute_units = TNN_NS::TNNComputeUnitsGPU"]
    end
    
    B --> B1
    B --> B2
```

Sources: [doc/en/user/demo_en.md:559-621]()

## Summary

Deploying TNN models involves compiling the framework for your target platform, integrating it into your application, and using the TNN API to load and execute models. TNN provides extensive support for various platforms (iOS, Android, Linux, Windows, macOS) and hardware acceleration options (CPU, GPU, NPU), allowing developers to optimize model performance across different devices.

---

# Page: iOS & macOS Deployment

# iOS & macOS Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/ios/tnn.xcodeproj/project.pbxproj](platforms/ios/tnn.xcodeproj/project.pbxproj)
- [platforms/ios/tnn.xcodeproj/xcshareddata/xcschemes/tnn.xcscheme](platforms/ios/tnn.xcodeproj/xcshareddata/xcschemes/tnn.xcscheme)
- [platforms/ios/tnn.xcodeproj/xcshareddata/xcschemes/tnn_x86.xcscheme](platforms/ios/tnn.xcodeproj/xcshareddata/xcschemes/tnn_x86.xcscheme)
- [platforms/ios/tnn_x86/tnn.h](platforms/ios/tnn_x86/tnn.h)
- [platforms/mac/tnn.framework/Resources/Info.plist](platforms/mac/tnn.framework/Resources/Info.plist)
- [platforms/mac/tnn_x86/tnn.h](platforms/mac/tnn_x86/tnn.h)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [scripts/build_framework_ios.sh](scripts/build_framework_ios.sh)
- [scripts/build_framework_macos.sh](scripts/build_framework_macos.sh)
- [source/tnn/core/abstract_network.cc](source/tnn/core/abstract_network.cc)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/device/metal/metal_command_queue.h](source/tnn/device/metal/metal_command_queue.h)
- [source/tnn/device/metal/metal_command_queue.mm](source/tnn/device/metal/metal_command_queue.mm)
- [source/tnn/device/x86/acc/compute/jit/conv_gemm_config.cc](source/tnn/device/x86/acc/compute/jit/conv_gemm_config.cc)
- [source/tnn/device/x86/acc/compute/jit/gemm_config.cc](source/tnn/device/x86/acc/compute/jit/gemm_config.cc)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This document provides detailed instructions for deploying TNN on iOS and macOS platforms. It covers the process of building the TNN framework, integrating it into your projects, and basic usage patterns. For information about Android deployment, see [Android Deployment](#5.2).

## Overview of TNN on Apple Platforms

```mermaid
flowchart TD
    subgraph TNNFramework["TNN Framework for Apple Platforms"]
        ioslib["iOS Library (.framework)"]
        maclib["macOS Library (.framework)"]
        metallib["Metal Compute Library (.metallib)"]
    end
    
    subgraph iOSApp["iOS Application"]
        iosUI["UI Layer"]
        iosLogic["Business Logic"]
        iosInt["TNN Integration Layer"]
        iosInt --> ioslib
        iosInt --> metallib
    end
    
    subgraph macApp["macOS Application"]
        macUI["UI Layer"]
        macLogic["Business Logic"]
        macInt["TNN Integration Layer"]
        macInt --> maclib
        macInt --> metallib
    end
    
    Developer --> TNNFramework
    TNNFramework --> iOSApp
    TNNFramework --> macApp
```

Sources: [scripts/build_framework_ios.sh:1-151](), [scripts/build_framework_macos.sh:1-151]()

## 1. Build Requirements

### 1.1 Environment Requirements

- macOS operating system
- Xcode IDE
- CMake (version 3.1 or higher)
- Command-line tools: 
  - xcrun
  - metal
  - metallib

For issues with command-line tools, run:
```bash
sudo xcode-select -s /Applications/Xcode.app/Contents/Developer/
```

Sources: [doc/en/user/compile_en.md:6-9](), [doc/en/user/compile_en.md:19-22]()

## 2. Building TNN Framework

### 2.1 Build Process

```mermaid
flowchart LR
    srccode["TNN Source Code"]
    
    subgraph BuildProcess["Build Process"]
        direction TB
        updateVersion["Update Version Info"]
        compileCPU["Compile CPU Code"]
        compileMetal["Compile Metal Code"]
        generateMetallib["Generate .metallib"]
        packageFramework["Package Framework"]
    end
    
    artifacts["Build Artifacts"]
    
    srccode --> BuildProcess
    BuildProcess --> artifacts
    
    artifacts --> |iOS| iosFW["tnn.framework\n(iOS Library)"]
    artifacts --> |iOS| iosBundle["tnn.bundle\n(Metal Resources)"]
    
    artifacts --> |macOS| macFW["tnn.framework\n(macOS Library)"]
    artifacts --> |macOS| macBundle["tnn.bundle\n(Metal Resources)"]
```

Sources: [scripts/build_framework_ios.sh:29-104](), [scripts/build_framework_macos.sh:29-104]()

### 2.2 Building for iOS

1. Navigate to the scripts directory:
   ```bash
   cd <path_to_tnn>/scripts
   ```

2. Run the build script:
   ```bash
   ./build_framework_ios.sh
   ```

3. After compilation, the following files are generated in the `platforms/ios` directory:
   - `tnn.framework`: The TNN library
   - `tnn.bundle`: Resources including Metal compute shaders

Sources: [doc/en/user/compile_en.md:10-14](), [scripts/build_framework_ios.sh:11-13]()

### 2.3 Building for macOS

1. Navigate to the scripts directory:
   ```bash
   cd <path_to_tnn>/scripts
   ```

2. Run the build script:
   ```bash
   ./build_framework_macos.sh
   ```

3. After compilation, the following files are generated in the `platforms/mac` directory:
   - `tnn.framework`: The TNN library
   - `tnn.bundle`: Resources including Metal compute shaders

Sources: [doc/en/user/compile_en.md:32](), [scripts/build_framework_macos.sh:13-15]()

### 2.4 Considerations and Limitations

- The built `tnn.framework` for iOS supports running on both CPU and GPU
- For macOS, the library supports running on GPU by default, with CPU support coming in future updates
- macOS builds include both arm64 and x86_64 architectures for Apple Silicon and Intel Macs

Sources: [doc/en/user/compile_en.md:30-32](), [scripts/build_framework_macos.sh:67-77]()

## 3. Integrating TNN into Your Project

### 3.1 Integration Flow

```mermaid
flowchart TD
    subgraph Prerequisites["Prerequisites"]
        tnnfw["tnn.framework"]
        tnnbundle["tnn.bundle"]
    end
    
    subgraph IntegrationSteps["Integration Steps"]
        addFiles["Add Framework & Bundle"]
        configLinker["Configure Linker Flags"]
        importHeaders["Import TNN Headers"]
        initTNN["Initialize TNN"]
    end
    
    subgraph Usage["Basic Usage"]
        createInstance["Create Instance"]
        initNetwork["Initialize Network"]
        prepareInputs["Prepare Inputs"]
        forward["Forward Inference"]
        getOutputs["Get Outputs"]
    end
    
    Prerequisites --> IntegrationSteps
    IntegrationSteps --> Usage
```

Sources: [doc/en/user/compile_en.md:24-28]()

### 3.2 iOS Integration Steps

1. Add the `tnn.framework` library and `tnn.bundle` resource to the root directory of your iOS app project

2. Find the `Build Setting -> Linking-> Other Linker Flags` option in your Xcode project settings

3. Add the following to the linker flags:
   ```
   -force_load "$(SRCROOT)/tnn.framework"
   ```

Sources: [doc/en/user/compile_en.md:24-28]()

### 3.3 macOS Integration Steps

Follow the same steps as for iOS integration, adjusting paths as needed for your macOS project structure.

## 4. Basic Usage

### 4.1 Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant TNN as TNN Instance
    participant Net as Network
    participant GPU as Metal GPU

    App->>TNN: Create TNN Instance
    App->>TNN: Initialize with Model
    
    App->>TNN: Create Input Mat
    App->>TNN: Set Input Mat
    
    TNN->>Net: Forward
    Net->>GPU: Execute Layers
    GPU-->>Net: Computation Results
    
    App->>TNN: Get Output Mat
    TNN-->>App: Return Results
```

Sources: [source/tnn/core/abstract_network.cc:16-72]()

### 4.2 Code Examples

#### Initialization

```objective-c
// Create TNN instance
auto tnn = std::make_shared<TNN_NS::TNN>();

// Options for initialization
TNN_NS::ModelConfig config;
config.model_type = TNN_NS::MODEL_TYPE_TNN;
config.params.push_back("<path_to_model>");  // .tnnmodel path
config.params.push_back("<path_to_proto>");  // .tnnproto path

// Initialize TNN instance
auto status = tnn->Init(config);
if (status != TNN_NS::TNN_OK) {
    // Handle error
}

// Create instance
TNN_NS::NetworkConfig network_config;
network_config.device_type = TNN_NS::DEVICE_METAL;  // or DEVICE_ARM for CPU
auto instance = tnn->CreateInst(network_config, status);
if (status != TNN_NS::TNN_OK) {
    // Handle error
}
```

#### Input/Output

```objective-c
// Prepare input data
void* input_data = /* your input data */;
TNN_NS::DimsVector input_dims = {1, 3, 224, 224};  // Example dimensions
auto input_mat = std::make_shared<TNN_NS::Mat>(TNN_NS::DEVICE_ARM, TNN_NS::N8UC3, input_dims, input_data);

// Convert and set input
TNN_NS::MatConvertParam param;
instance->SetInputMat(input_mat, param);

// Forward inference
instance->Forward();

// Get output
TNN_NS::DimsVector output_dims;
instance->GetOutputMat(output_mat, param);
```

Sources: [doc/en/user/demo_en.md:571-584]()

## 5. Advanced Configuration

### 5.1 Metal GPU Acceleration

TNN on iOS and macOS supports Metal-based GPU acceleration, which is enabled by default when you select `DEVICE_METAL` for your network configuration.

The Metal compute kernels are packaged in the `.metallib` file within the `tnn.bundle` resource. This is automatically accessed by TNN at runtime.

### 5.2. Performance Optimization

For optimal performance:

| Option | Description |
|--------|-------------|
| Device Selection | Choose between CPU (`DEVICE_ARM`) and GPU (`DEVICE_METAL`) based on your model and requirements |
| Thread Configuration | Use `SetCpuNumThreads()` to control thread count for CPU computation |
| Precision Mode | Choose between FP32 and FP16 precision modes where supported |
| Batch Processing | Process multiple inputs in batches where possible |

## 6. Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| "Library not loaded" error | Ensure the framework and bundle are correctly added to your project and copied to the app bundle |
| Metal shader compilation failure | Check if `tnn.bundle` is properly included in your app bundle |
| Poor performance | Try switching between CPU and GPU, or adjusting thread count |
| Linker errors | Verify you've added the `-force_load` flag correctly in your project settings |
| Incompatible architecture | Ensure you're using the correct build for your target device (arm64 for devices, x86_64 for simulator) |

Sources: [doc/en/user/demo_en.md:82-87]()

## 7. Demo Application

For a complete example of TNN deployed in an iOS application, refer to the TNNExamples project in the repository:

1. Download demo models:
   ```bash
   cd <path_to_tnn>/model
   sh download_model.sh
   ```

2. Open the TNNExamples project located at `<path_to_tnn>/examples/ios/`

3. Configure your Apple Developer account in the project settings

4. Build and run the project on your device

The demo includes examples of face detection, image classification, and other computer vision tasks, demonstrating real-world usage of TNN on iOS devices.

Sources: [doc/en/user/demo_en.md:5-105]()

---

# Page: Android Deployment

# Android Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This document provides a comprehensive guide for deploying TNN models on Android devices. It covers building the TNN library for Android, integrating it into Android applications, and optimizing performance with various hardware acceleration options. For iOS deployment information, please see [iOS & macOS Deployment](#5.1).

## 1. Environment Requirements

To deploy TNN on Android, you need the following environment setup:

- Android Studio 3.5 or above
- NDK version >= 18, <= 21 (NDK 22 and 23 may cause linking errors with third-party libraries like OpenCV and HiAI)
- CMake (version 3.6 or higher)
- An Android device or emulator for testing

### Hardware Support

TNN supports the following hardware acceleration options on Android:
- ARM CPU (32-bit and 64-bit)
- ARM Mali GPU (via OpenCL)
- Huawei NPU (via HiAI DDK)
- Memory sharing with OpenGL (optional)

Sources: [doc/en/user/demo_en.md:109-113](), [doc/en/user/compile_en.md:35-42]()

## 2. Building TNN for Android

### 2.1 Setup Environment

First, download and configure the Android NDK:

1. Download NDK (version>=15c) from the Android developer website
   - For ARMv8.2 support, use NDK version r18b or higher
2. Configure the NDK path in your environment:
   ```
   export ANDROID_NDK=<ndk_path>
   ```

Sources: [doc/en/user/compile_en.md:38-42]()

### 2.2. Configure Build Options

TNN provides a build script for Android in the `scripts` directory. You can customize the build options in the `build_android.sh` script:

```
ABIA32="armeabi-v7a with NEON"  # 32-bit ARM with NEON
ABIA64="arm64-v8a"              # 64-bit ARM
STL="c++_static"                # C++ STL library to use
SHARED_LIB="ON"                 # ON for dynamic library, OFF for static library
ARM="ON"                        # Enable ARM CPU optimizations
OPENMP="ON"                     # Enable OpenMP for multi-threading
OPENCL="ON"                     # Enable GPU acceleration via OpenCL
HUAWEI_NPU="ON"                 # Enable Huawei NPU acceleration
SHARING_MEM_WITH_OPENGL=0       # 1 to enable sharing OpenGL texture with OpenCL
```

Sources: [doc/en/user/compile_en.md:49-60]()

### 2.3. Build Process Diagram

```mermaid
flowchart TD
    subgraph "Setup"
        A["Download NDK"]
        B["Set NDK Environment"]
        C["Configure build_android.sh"]
    end

    subgraph "Build Process"
        D["Run build_android.sh script"]
        E["Compile TNN library"]
        F["Generate libraries for ARM architectures"]
    end

    subgraph "Output Artifacts"
        G["libtnn.so or libtnn.a (dynamic/static)"]
        H["include/ (header files)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H

    subgraph "Optional Dependencies"
        NPU["Huawei NPU DDK (if enabled)"]
        OCV["OpenCV (for certain demos)"]
    end

    NPU -.-> E
    OCV -.-> E
```

Sources: [doc/en/user/compile_en.md:44-73](), [doc/cn/user/compile.md:52-78]()

### 2.4. Build Instructions

1. Navigate to the scripts directory:
   ```
   cd <path_to_tnn>/scripts
   ```

2. Edit `build_android.sh` to configure your build options (see section 2.2)

3. Execute the build script:
   ```
   ./build_android.sh
   ```

4. After compilation, the libraries will be generated in the `release` directory:
   - `armeabi-v7a/` - contains 32-bit ARM libraries
   - `arm64-v8a/` - contains 64-bit ARM libraries
   - `include/` - contains header files

**Note**: If you compile a static library (`SHARED_LIB="OFF"`), you need to add `-Wl,--whole-archive tnn -Wl,--no-whole-archive` to your linking flags when integrating with your application.

Sources: [doc/en/user/compile_en.md:69-73](), [doc/cn/user/compile.md:74-78]()

## 3. Integration with Android Application

### 3.1. Project Structure

Here's how to structure your Android project to use TNN:

```mermaid
flowchart TD
    subgraph "Android App Project"
        APP["Application Code"]
        JNI["JNI Wrapper"]
        LIBS["Libraries"]
        ASSETS["Assets"]
    end

    subgraph "TNN Components"
        TNNLib["libtnn.so"]
        TNNHeaders["TNN Headers"]
        Models["TNN Models (.tnnproto, .tnnmodel)"]
    end

    JNI --> TNNLib
    JNI --> TNNHeaders
    LIBS --> TNNLib
    ASSETS --> Models
    APP --> JNI
```

Sources: [examples/android/demo/build.gradle:37-43]()

### 3.2. CMake Configuration

Create a `CMakeLists.txt` file that includes TNN as follows:

```cmake
# Set TNN paths and dependencies
set(TNN_ROOT path/to/tnn)
include_directories(${TNN_ROOT}/include)
include_directories(${TNN_ROOT}/third_party/opencl/include)

# Set TNN options
set(TNN_OPENCL_ENABLE ON CACHE BOOL "" FORCE)
set(TNN_ARM_ENABLE ON CACHE BOOL "" FORCE)
set(TNN_ARM82_ENABLE ON CACHE BOOL "" FORCE)  # For arm64-v8a only
set(TNN_BUILD_SHARED OFF CACHE BOOL "" FORCE)
set(TNN_HUAWEI_NPU_ENABLE OFF CACHE BOOL "" FORCE)  # Set to ON to use Huawei NPU
set(TNN_OPENCV_ENABLE OFF CACHE BOOL "" FORCE)  # Set to ON to use OpenCV

# Add TNN as a subdirectory
add_subdirectory(${TNN_ROOT} build)

# Create your JNI library
add_library(your_library SHARED your_source_files.cc)
target_link_libraries(your_library -Wl,--whole-archive TNN -Wl,--no-whole-archive ${log-lib})
```

Sources: [examples/android/demo/CMakeLists.txt:1-123]()

### 3.3. Gradle Configuration

Configure your `build.gradle` file to include the required NDK settings:

```gradle
android {
    defaultConfig {
        externalNativeBuild {
            cmake {
                cppFlags "-std=c++11 -frtti -fexceptions -lz -DANDROID_ARM_NEON=ON -mfpu=neon"
                arguments "-DANDROID_STL=c++_shared"
            }
        }
        ndk {
            abiFilters "arm64-v8a", "armeabi-v7a"  # Specify the ABIs you want to support
        }
    }

    externalNativeBuild {
        cmake {
            path "CMakeLists.txt"
        }
    }

    // Define source sets for JNI, libraries, and assets
    sourceSets {
        main {
            jniLibs.srcDirs = ['libs']
            jni.srcDirs = ['src/main/jni']
            assets.srcDirs = ['src/main/assets', 'path/to/models']
        }
    }
}
```

Sources: [examples/android/demo/build.gradle:1-71]()

## 4. Using Hardware Acceleration

TNN supports multiple hardware acceleration options on Android. Here's how to use them:

### 4.1. ARM CPU Acceleration

ARM CPU acceleration is enabled by default with the `TNN_ARM_ENABLE` option. For ARMv8.2 devices, you can also enable half-precision (FP16) acceleration:

```cmake
set(TNN_ARM_ENABLE ON CACHE BOOL "" FORCE)
# For ARMv8.2 devices
if(ANDROID_ABI STREQUAL "arm64-v8a")
    set(TNN_ARM82_ENABLE ON CACHE BOOL "" FORCE)
endif()
```

Sources: [examples/android/demo/CMakeLists.txt:30-33]()

### 4.2. GPU Acceleration (OpenCL)

Enable OpenCL support to use GPU acceleration:

```cmake
set(TNN_OPENCL_ENABLE ON CACHE BOOL "" FORCE)
```

You can also enable memory sharing between OpenCL and OpenGL for better performance in certain scenarios:

```cmake
set(SHARING_MEM_WITH_OPENGL ON CACHE BOOL "" FORCE)
```

If you enable OpenGL memory sharing, you need to add the following definitions and link against OpenGL libraries:

```cmake
add_definitions(-DSHARING_MEM_WITH_OPENGL)
add_definitions(-DEGL_EGLEXT_PROTOTYPES)
add_definitions(-DGL_GLEXT_PROTOTYPES)
target_link_libraries(your_library -lEGL -lGLESv2 -lGLESv3)
```

Sources: [examples/android/demo/CMakeLists.txt:29-38](), [examples/android/demo/CMakeLists.txt:101-114]()

### 4.3. Huawei NPU Acceleration

To use Huawei NPU acceleration, you need to:

1. Download the Huawei DDK and place it in the correct directory
2. Enable NPU support in your CMake configuration:

```cmake
set(TNN_HUAWEI_NPU_ENABLE ON CACHE BOOL "" FORCE)
```

3. Link against the Huawei libraries:

```cmake
add_library(hiai SHARED IMPORTED)
add_library(hiai_ir SHARED IMPORTED)
add_library(hiai_ir_build SHARED IMPORTED)

set_target_properties(hiai PROPERTIES IMPORTED_LOCATION ${PATH_TO_HIAI_LIB}/libhiai.so)
set_target_properties(hiai_ir PROPERTIES IMPORTED_LOCATION ${PATH_TO_HIAI_LIB}/libhiai_ir.so)
set_target_properties(hiai_ir_build PROPERTIES IMPORTED_LOCATION ${PATH_TO_HIAI_LIB}/libhiai_ir_build.so)

target_link_libraries(your_library hiai hiai_ir hiai_ir_build)
```

**Note**: Only Huawei phones with ROM version >= 100.320.xxx.xxxx support building the example TNN models with NPU.

Sources: [examples/android/demo/CMakeLists.txt:63-87](), [examples/android/demo/CMakeLists.txt:130-132](), [doc/en/user/demo_en.md:146-157]()

## 5. TNN Android SDK Usage Pattern

The recommended pattern for using TNN in your Android application is:

```mermaid
sequenceDiagram
    participant Java as "Java/Kotlin Code"
    participant JNI as "JNI Wrapper"
    participant TNN as "TNN C++ API"
    participant Device as "Hardware (CPU/GPU/NPU)"
    
    Java->>JNI: Initialize TNN
    JNI->>TNN: Create TNN Instance
    TNN->>TNN: Load model from file/assets
    JNI-->>Java: Return success/failure
    
    Java->>JNI: Process input (bitmap/byte array)
    JNI->>TNN: Convert input to Mat format
    TNN->>Device: Forward computation
    Device-->>TNN: Computation result
    TNN-->>JNI: Output Blob
    JNI-->>Java: Return processed result
    
    Java->>JNI: Deinitialize
    JNI->>TNN: Release resources
    TNN-->>JNI: Resources released
    JNI-->>Java: Complete
```

Sources: [doc/en/user/demo_en.md:558-587]()

## 6. Example Android Demo

TNN provides a comprehensive demo application that shows how to use the framework on Android:

### 6.1. Demo Structure

The demo includes several computer vision examples:
- Face Detection (image and video)
- Image Classification
- Object Detection
- And more, depending on the configuration

### 6.2. Running the Demo

1. Download the demo models:
   ```
   cd <path_to_tnn>/model
   sh download_model.sh
   ```

2. Optional: If running OCR demo, download OpenCV:
   ```
   cd <path_to_tnn>/scripts
   sh download_opencv.sh android
   ```

3. Open the TNNExamples project in Android Studio:
   ```
   cd <path_to_tnn>/examples/android/
   ```

4. Connect your Android device and run the demo app.

### 6.3. Demo Configuration

You can customize the demo by modifying the CMake settings in `<path_to_tnn>/examples/android/demo/CMakeList.txt`:

For enabling Huawei NPU:
```cmake
set(TNN_HUAWEI_NPU_ENABLE ON CACHE BOOL "" FORCE)
```

For enabling OpenCV (required for OCR demo):
```cmake
set(TNN_OPENCV_ENABLE ON CACHE BOOL "" FORCE)
```

Sources: [doc/en/user/demo_en.md:116-169]()

## 7. Performance Considerations

### 7.1. Select Optimal Hardware

TNN can run on different hardware backends. Choose the appropriate one based on your device and requirements:

| Hardware | Pros | Cons |
|----------|------|------|
| ARM CPU  | Available on all devices | May be slower for large models |
| GPU (OpenCL) | Fast for large models | Higher power consumption |
| Huawei NPU | Very fast, power efficient | Only available on Huawei devices with specific ROM versions |

### 7.2. Model Optimization

Consider the following optimization techniques:
- Using quantized models for better performance
- Enabling ARMv8.2 half-precision (FP16) operations for compatible devices
- Memory sharing with OpenGL when appropriate

### 7.3. Benchmark Examples

Based on the provided demo, here are some performance benchmarks:

| Model | Device | Backend | Time |
|-------|--------|---------|------|
| Face Detection | Huawei P40 | ARM CPU (single thread) | 32.2ms |
| Face Detection | Huawei P40 | NPU (ROM 100.320.010.022) | 9.04ms |
| Image Classification | Huawei P40 | ARM CPU (single thread) | 81.4ms |
| Image Classification | Huawei P40 | NPU (ROM 100.320.010.022) | 2.48ms |

Sources: [doc/en/user/demo_en.md:172-209]()

## 8. Troubleshooting

### 8.1. NDK Version Issues

If you encounter linking errors with third-party libraries, check your NDK version. NDK 22 and 23 may cause issues with OpenCV or HiAI. It's recommended to use NDK version between 18 and 21.

### 8.2. Huawei NPU Setup

For NPU acceleration on Huawei devices:
- Ensure your ROM version is >= 100.320.xxx.xxxx
- Properly download and set up the Huawei DDK
- Configure the appropriate permissions in your AndroidManifest.xml

### 8.3. Build System Issues

When compiling with static libraries (`SHARED_LIB="OFF"`), remember to add `-Wl,--whole-archive tnn -Wl,--no-whole-archive` to your linking flags to ensure all symbols are properly included.

Sources: [doc/en/user/demo_en.md:112-113](), [doc/en/user/demo_en.md:154-157](), [doc/en/user/compile_en.md:73]()

## 9. Summary

TNN provides a flexible and efficient solution for deploying machine learning models on Android devices, with support for various hardware acceleration options. By following this guide, you can build the TNN library for Android, integrate it into your applications, and leverage the appropriate hardware backends for optimal performance.

To get started quickly, refer to the provided demo application as a reference implementation, and adapt it to your specific needs.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [platforms/android/CMakeLists.txt](platforms/android/CMakeLists.txt)
- [scripts/build_aarch64_linux.sh](scripts/build_aarch64_linux.sh)
- [scripts/build_android.sh](scripts/build_android.sh)
- [scripts/build_armhf_linux.sh](scripts/build_armhf_linux.sh)
- [scripts/build_macos.sh](scripts/build_macos.sh)
- [scripts/build_test.sh](scripts/build_test.sh)
- [test/unit_test/CMakeLists.txt](test/unit_test/CMakeLists.txt)

</details>



This document explains how to build TNN for different platforms and with various configurations. The TNN framework uses CMake as its primary build system and provides platform-specific build scripts for common targets. For information about deployment after building, see [Deployment](#5).

## 1. Overview of TNN Build System

TNN's build system is designed to be flexible and support multiple platforms, hardware acceleration backends, and build configurations. It consists of a centralized CMake configuration with platform-specific scripts that streamline the build process.

```mermaid
graph TD
    subgraph "Build System Components"
        CMakeMain["CMakeLists.txt (Main Configuration)"]
        PlatformScripts["Platform-Specific Scripts (.sh/.bat)"]
        DeviceCMake["Device-Specific CMake Configs"]
        PlatformCMake["Platform-Specific CMake Configs"]
        CI["CI Configuration (.travis.yml)"]
    end

    CMakeMain --> DeviceCMake
    CMakeMain --> PlatformCMake
    PlatformScripts --> CMakeMain
    CI --> PlatformScripts
```

Sources: [CMakeLists.txt:1-507](), [.travis.yml:1-73]()

## 2. Prerequisites

Before building TNN, ensure you have the following prerequisites installed:

| Platform | Required Tools and Dependencies |
|----------|--------------------------------|
| All platforms | CMake 3.11 or higher |
| Android | Android NDK, C++ compiler |
| iOS/macOS | Xcode, Objective-C++ compiler |
| Linux | GCC/Clang compiler |
| Windows | Visual Studio, MSVC compiler |

For hardware acceleration support, additional requirements apply:
- CUDA/TensorRT: NVIDIA CUDA Toolkit, TensorRT
- OpenCL: OpenCL headers and libraries
- OpenVINO: Intel OpenVINO toolkit
- Huawei NPU: Huawei HiAI DDK
- Rockchip NPU: RKNPU DDK

Sources: [scripts/build_macos.sh:19-35]()

## 3. Build Configuration Options

TNN provides numerous build options to customize the build according to your needs. These options are defined in the root CMakeLists.txt file.

### 3.1 Core Options

```mermaid
graph TD
    subgraph "Core Build Options"
        A["TNN_BUILD_SHARED (ON/OFF)"] --> |Controls| B["Build as shared or static library"]
        C["DEBUG (ON/OFF)"] --> |Controls| D["Debug or Release build"]
        E["TNN_SYMBOL_HIDE (ON/OFF)"] --> |Controls| F["Symbol visibility"]
        G["TNN_OPENMP_ENABLE (ON/OFF)"] --> |Controls| H["OpenMP support for multithreading"]
    end
```

Sources: [CMakeLists.txt:22-49]()

### 3.2 Hardware Acceleration Options

TNN supports multiple hardware acceleration backends that can be enabled or disabled during the build:

| Option | Description | Default |
|--------|-------------|---------|
| TNN_CPU_ENABLE | Enable CPU backend | ON |
| TNN_X86_ENABLE | Enable X86 optimizations | OFF |
| TNN_ARM_ENABLE | Enable ARM NEON optimizations | OFF |
| TNN_ARM82_ENABLE | Enable ARMv8.2 optimizations | OFF |
| TNN_METAL_ENABLE | Enable Metal for Apple GPU | OFF |
| TNN_OPENCL_ENABLE | Enable OpenCL for cross-platform GPU | OFF |
| TNN_CUDA_ENABLE | Enable CUDA for NVIDIA GPU | OFF |
| TNN_TENSORRT_ENABLE | Enable TensorRT for NVIDIA GPU | OFF |
| TNN_HUAWEI_NPU_ENABLE | Enable Huawei NPU | OFF |
| TNN_RK_NPU_ENABLE | Enable Rockchip NPU | OFF |
| TNN_APPLE_NPU_ENABLE | Enable Apple Neural Engine | OFF |

Sources: [CMakeLists.txt:22-37]()

### 3.3 Development and Testing Options

```mermaid
graph TD
    subgraph "Development Options"
        Test["TNN_TEST_ENABLE"] --> |Enables| UnitTest["TNN_UNIT_TEST_ENABLE"]
        Profiler["TNN_PROFILER_ENABLE"] --> |Disables| SymbolHide["TNN_SYMBOL_HIDE"]
        ModelCheck["TNN_MODEL_CHECK_ENABLE"] --> |Enables| ModelFloat["TNN_METAL_FLOAT32"]
        Converter["TNN_CONVERTER_ENABLE"] --> |Enables| ONNX2TNN["TNN_ONNX2TNN_ENABLE"]
    end
```

Sources: [CMakeLists.txt:38-57](), [CMakeLists.txt:120-141]()

## 4. Building for Different Platforms

### 4.1 Building for Android

TNN provides a build script for Android that supports both ARM32 and ARM64 architectures. The script handles the entire build process, including version management and packaging.

```mermaid
flowchart TD
    subgraph "Android Build Process"
        Start["Start build_android.sh"]
        SetEnv["Set environment variables and build options"]
        UpdateVersion["Update version information"]
        BuildARM32["Build for ARM32 (armeabi-v7a)"]
        BuildARM64["Build for ARM64 (arm64-v8a)"]
        AddVersionAttr["Add version attributes"]
        Package["Package libraries and headers"]
    end

    Start --> SetEnv
    SetEnv --> UpdateVersion
    UpdateVersion --> BuildARM32
    BuildARM32 --> BuildARM64
    BuildARM64 --> AddVersionAttr
    AddVersionAttr --> Package
```

To build for Android:

1. Set the `ANDROID_NDK` environment variable to your NDK path
2. Run the build script:
   ```bash
   ./scripts/build_android.sh
   ```

Key build options for Android:
- ARM NEON optimization is enabled by default
- OpenCL is enabled by default
- Options for Huawei NPU support

Sources: [scripts/build_android.sh:1-193](), [platforms/android/CMakeLists.txt:1-41]()

### 4.2 Building for Linux (ARM)

TNN supports building for both 32-bit and 64-bit ARM Linux systems through dedicated build scripts.

For ARM64 (aarch64):
```bash
./scripts/build_aarch64_linux.sh
```

For ARM32 (armhf):
```bash
./scripts/build_armhf_linux.sh
```

These scripts configure CMake with appropriate cross-compilation settings and build TNN with ARM optimizations enabled.

Sources: [scripts/build_aarch64_linux.sh:1-36](), [scripts/build_armhf_linux.sh:1-36]()

### 4.3 Building for macOS

The macOS build script focuses on x86 builds with OpenVINO support:

```bash
./scripts/build_macos.sh
```

This script performs the following steps:
1. Checks for CMake version compatibility
2. Clones and builds OpenVINO (if enabled)
3. Configures and builds TNN with x86 optimizations
4. Packages the library and headers

Sources: [scripts/build_macos.sh:1-196]()

### 4.4 Building for Windows

TNN can be built on Windows using:
1. Visual Studio with the provided solution files
2. CMake command-line build
3. The `build_msvc_native.bat` script (used in CI)

Sources: [.travis.yml:43-73]()

## 5. Advanced Build Configurations

### 5.1 Cross-Compilation

TNN supports cross-compilation for various platforms. The key steps are:
1. Set appropriate compiler and toolchain
2. Use CMake's system configuration options
3. Set target architecture and optimization flags

Example for ARM Linux:
```cmake
cmake ${TNN_ROOT_PATH}
    -DCMAKE_SYSTEM_NAME=Linux
    -DCMAKE_C_COMPILER=aarch64-linux-gnu-gcc
    -DCMAKE_CXX_COMPILER=aarch64-linux-gnu-g++
    -DCMAKE_SYSTEM_PROCESSOR=aarch64
    -DTNN_ARM_ENABLE=ON
```

Sources: [scripts/build_aarch64_linux.sh:20-32]()

### 5.2 Building with Custom Hardware Backends

To build TNN with custom hardware acceleration backends:
1. Enable the desired backend option (e.g., `-DTNN_OPENCL_ENABLE=ON`)
2. Ensure backend-specific dependencies are available
3. For NPU backends, ensure the corresponding SDK is properly installed

Example for building with OpenCL:
```cmake
cmake -DTNN_OPENCL_ENABLE=ON
```

Sources: [CMakeLists.txt:349-366]()

### 5.3 Building for Testing and Development

For development builds with testing enabled:
```cmake
cmake -DTNN_TEST_ENABLE=ON -DTNN_UNIT_TEST_ENABLE=ON
```

This will:
1. Enable building of test binaries
2. Enable CPU backend (required for tests)
3. Disable symbol hiding for debugging
4. Configure Google Test integration

Sources: [CMakeLists.txt:121-132](), [test/unit_test/CMakeLists.txt:1-29]()

## 6. Build Artifacts and Deployment

### 6.1 Output Directory Structure

After building, TNN produces the following artifacts:

| Platform | Output Location | Content |
|----------|----------------|---------|
| Android | `release/arm64-v8a/` <br> `release/armeabi-v7a/` | libTNN.so or libTNN.a |
| macOS | `scripts/macos_release/lib/` | libTNN.dylib and dependencies |
| Linux | `build_aarch64_linux/` | libTNN.so or libTNN.a |

All builds include the header files from the `include` directory.

Sources: [scripts/build_android.sh:170-188](), [scripts/build_macos.sh:147-157]()

### 6.2 Linking Considerations

When linking against the TNN library:
- For shared libraries, simply link against libTNN
- For static libraries, use link flags: `-Wl,--whole-archive libTNN.a -Wl,--no-whole-archive`
- Include dependency libraries for hardware backends (OpenCL, CUDA, etc.)

Sources: [platforms/android/CMakeLists.txt:23-28](), [scripts/build_android.sh:191-193]()

## 7. Continuous Integration

TNN uses Travis CI for automated builds across multiple platforms:
- Linux ARM64 and ARM32 builds
- Windows x64 and x86 builds
- Test builds with coverage

The CI configuration ensures that TNN builds correctly across all supported platforms and architectures.

Sources: [.travis.yml:1-73]()

---

# Page: Examples and Demos

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cn/user/compile.md](doc/cn/user/compile.md)
- [doc/cn/user/demo.md](doc/cn/user/demo.md)
- [doc/en/user/compile_en.md](doc/en/user/compile_en.md)
- [doc/en/user/demo_en.md](doc/en/user/demo_en.md)
- [examples/android/demo/CMakeLists.txt](examples/android/demo/CMakeLists.txt)
- [examples/android/demo/build.gradle](examples/android/demo/build.gradle)
- [platforms/windows/CMakeLists.txt](platforms/windows/CMakeLists.txt)
- [scripts/build_cuda_msvc.bat](scripts/build_cuda_msvc.bat)
- [source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu](source/tnn/device/cuda/acc/cuda_detection_output_layer_acc_kernel.cu)
- [source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc](source/tnn/network/tensorrt/layer_builder/upsample_layer_builder.cc)

</details>



This page provides a comprehensive guide to the examples and demos included in the TNN framework. These demos showcase TNN's capabilities across various platforms and serve as reference implementations for common computer vision and AI tasks. For information about model conversion, see [Model Conversion](#4), and for deployment details, see [Deployment](#5).

## Overview of TNN Demos

TNN provides pre-built demos across multiple platforms:

1. **iOS** - Face detection and image classification demos
2. **Android** - Face detection (image/video) and image classification with optional NPU acceleration
3. **Linux/macOS/Windows** - Various demos including image classification, face detection, object detection, etc.
4. **Cross-platform** - Specialized demos for ARM Linux and CUDA-enabled environments

These demos demonstrate how to use TNN for real-world AI applications and can serve as templates for your own projects.

## Demo Architecture

The TNN demos follow a consistent architecture pattern across platforms:

```mermaid
graph TD
    subgraph "Demo Application Layer"
        iOSDemo["iOS Demo<br>(TNNExamples)"]
        AndroidDemo["Android Demo<br>(tnn_wrapper.so)"]
        LinuxDemo["Linux/Mac/Windows Demo<br>(demo_x86_*)"]
        ArmLinuxDemo["ARM Linux Demo<br>(demo_arm_linux_*)"]
        CudaDemo["CUDA Demo<br>(demo_cuda_*)"]
    end
    
    subgraph "TNN SDK Layer"
        TNNSDKSample["TNNSDKSample<br>Base Class"]
        ImageClassifier["ImageClassifier"]
        UltraFaceDetector["UltraFaceDetector"]
        ObjectDetector["ObjectDetector"]
        PoseDetector["PoseDetector"]
        OCRDetector["OCRDetector"]
    end
    
    subgraph "TNN Core Layer"
        TNNInstance["TNN::Instance"]
        NetworkExec["Network Execution"]
        BlobManager["Blob Management"]
        MatConverter["Mat Conversion"]
    end
    
    subgraph "Hardware Acceleration"
        CPU["CPU Backend"]
        ARM["ARM NEON"]
        GPU["GPU/Metal/OpenCL"]
        NPU["Huawei NPU"]
        TensorRT["TensorRT"]
        OpenVINO["OpenVINO"]
    end
    
    iOSDemo --> TNNSDKSample
    AndroidDemo --> TNNSDKSample
    LinuxDemo --> TNNSDKSample
    ArmLinuxDemo --> TNNSDKSample
    CudaDemo --> TNNSDKSample
    
    TNNSDKSample --> ImageClassifier
    TNNSDKSample --> UltraFaceDetector
    TNNSDKSample --> ObjectDetector
    TNNSDKSample --> PoseDetector
    TNNSDKSample --> OCRDetector
    
    TNNSDKSample --> TNNInstance
    TNNInstance --> NetworkExec
    NetworkExec --> BlobManager
    TNNInstance --> MatConverter
    
    NetworkExec --> CPU
    NetworkExec --> ARM
    NetworkExec --> GPU
    NetworkExec --> NPU
    NetworkExec --> TensorRT
    NetworkExec --> OpenVINO
```

Sources: [doc/en/user/demo_en.md:557-621](), [examples/android/demo/CMakeLists.txt:1-132]()

## Demo Execution Flow

The typical execution flow across all demos follows this pattern:

```mermaid
sequenceDiagram
    participant App as "Demo App"
    participant SDK as "TNNSDKSample"
    participant TNN as "TNN::Instance"
    participant Network as "Network"
    participant Backend as "Hardware Backend"
    
    App->>SDK: Create predictor (e.g., ImageClassifier)
    SDK->>TNN: Init(protoPath, modelPath, computeUnits)
    TNN->>Network: Create Network
    Network->>Backend: Select Backend (CPU/GPU/NPU)
    
    App->>SDK: Create input Mat
    App->>SDK: Predict(input, output)
    SDK->>TNN: Forward()
    TNN->>Network: Execute Network
    Network->>Backend: Execute Layers
    Backend-->>Network: Return Results
    Network-->>TNN: Return Output
    TNN-->>SDK: Convert to Output Mat
    SDK-->>App: Return Processed Results
    
    App->>App: Visualize Results
```

Sources: [doc/en/user/demo_en.md:557-621]()

## iOS Demos

The iOS demos showcase TNN running on Apple mobile devices.

### Features
- Face detection - Using Ultra-Light-Fast-Generic-Face-Detector-1MB model
- Image classification - Using SqueezeNet model
- Support for both CPU and GPU (Metal) backends

### Running the iOS Demo
1. Download demo models:
   ```
   cd <path_to_tnn>/model
   sh download_model.sh
   ```
   
2. Open the TNNExamples project in Xcode (located at `examples/ios/`)

3. Set up your developer account and run on a real device

### Sample Results
- Face detection: ~6.3ms on iPhone 7 with ARM single thread
- Image classification: ~13.8ms on iPhone 7 with ARM single thread

Sources: [doc/en/user/demo_en.md:5-105]()

## Android Demos

The Android demos demonstrate TNN's capabilities on Android devices, with special support for Huawei NPU acceleration.

### Features
- Face detection (images) - Using Ultra-Light-Fast-Generic-Face-Detector-1MB model
- Face detection (video streams) - Real-time camera feed processing
- Image classification - Using SqueezeNet model
- Optional Huawei NPU acceleration (for supported devices)
- Optional OpenCL GPU acceleration

### Setup Requirements
- Android Studio 3.5 or above
- NDK version >= 18, <= 21 (NDK 22/23 may cause linking errors with third-party libraries)

### Running the Android Demo
1. Download demo models:
   ```
   cd <path_to_tnn>/model
   sh download_model.sh
   ```
   
2. For Huawei NPU support, modify `examples/android/demo/CMakeLists.txt`:
   ```
   set(TNN_HUAWEI_NPU_ENABLE ON CACHE BOOL "" FORCE)
   ```

3. Open the project in Android Studio and run on a connected device

### Performance Examples
- Face detection: ~32ms on Huawei P40 with ARM, ~9ms with NPU
- Face detection (video): ~122ms on Huawei P40 with ARM, ~28ms with NPU
- Image classification: ~81ms on Huawei P40 with ARM, ~2.5ms with NPU

Sources: [doc/en/user/demo_en.md:107-210](), [examples/android/demo/build.gradle:1-72](), [examples/android/demo/CMakeLists.txt:1-132]()

## Linux/macOS/Windows Demos

The desktop platform demos provide a variety of examples running on standard computing platforms.

### Available Demos
- **Image classification** (`demo_x86_imageclassify`) - Classifies objects in images
- **Face detection** (`demo_x86_facedetector`) - Detects faces in images
- **Object detection** (`demo_x86_objectdetector`) - Detects objects using models like YOLOv5
- **Reading comprehension** (`demo_x86_readingcomprehension`) - NLP demo for question answering
- **Pose detection** (`demo_x86_posedetector`) - Human pose estimation
- **Blazepose** (`demo_x86_blazepose`) - Google's BlazePose implementation
- **OCR detector** (`demo_x86_ocrdetector`) - Text detection and recognition
- **Webcam** (`demo_x86_webcam`) - Real-time face alignment using webcam feed

### Backend Options
- Native CPU execution
- OpenVINO acceleration (Intel platforms)
- CUDA/TensorRT acceleration (NVIDIA GPUs)

### Running the Desktop Demos
1. Install dependencies (OpenCV 3 for webcam-based demos)

2. Build the demos:
   - Linux: `cd examples/linux/x86 && ./build_linux_native.sh`
   - macOS: `cd examples/mac/x86 && ./build_macos_native.sh`
   - Windows: `cd examples\windows\x86 && .\build_msvc_native.bat`

3. Run a demo (example for image classification):
   ```
   ./demo_x86_imageclassify -p ../../../../model/SqueezeNet/squeezenet_v1.1.tnnproto -m ../../../../model/SqueezeNet/squeezenet_v1.1.tnnmodel -i ../../../assets/tiger_cat.jpg
   ```

Sources: [doc/en/user/demo_en.md:212-432]()

## Cross-Platform Demos

TNN includes specialized demos for ARM Linux and CUDA Linux environments.

### ARM Linux Demos
- Similar to the desktop demos but optimized for ARM architecture
- Suitable for embedded systems and edge devices
- Supports ARM NEON acceleration

### CUDA Linux Demos
- Optimized for NVIDIA GPUs using CUDA and TensorRT
- Provides high-performance inference
- Requires CUDA 10.2+ and TensorRT 7.1+

### Building Cross-Platform Demos
- ARM Linux: Configure toolchain in `build_aarch64_linux.sh` or `build_armhf_linux.sh`
- CUDA Linux: Configure CUDA and TensorRT paths in environment variables

Sources: [doc/en/user/demo_en.md:432-541](), [scripts/build_cuda_msvc.bat:1-88](), [platforms/windows/CMakeLists.txt:1-54]()

## Demo Code Structure

The demo code follows a consistent pattern across platforms:

### Demo Class Hierarchy
```mermaid
graph TD
    TNNSDKSample["TNNSDKSample<br>Base class for all demos"]
    
    ImageClassifier["ImageClassifier<br>Image classification demo"]
    UltraFaceDetector["UltraFaceDetector<br>Face detection demo"]
    ObjectDetector["ObjectDetector<br>Object detection demo"]
    ReadingComp["ReadingComprehension<br>NLP demo"]
    PoseDetector["PoseDetector<br>Pose estimation demo"]
    OCRDetector["OCRDetector<br>Text recognition demo"]
    
    TNNSDKInput["TNNSDKInput<br>Input wrapper"]
    TNNSDKOutput["TNNSDKOutput<br>Output wrapper"]
    
    TNNSDKSample --> ImageClassifier
    TNNSDKSample --> UltraFaceDetector
    TNNSDKSample --> ObjectDetector
    TNNSDKSample --> ReadingComp
    TNNSDKSample --> PoseDetector
    TNNSDKSample --> OCRDetector
    
    TNNSDKSample --> TNNSDKInput
    TNNSDKSample --> TNNSDKOutput
```

Sources: [doc/en/user/demo_en.md:557-621]()

### Common Code Pattern
All demos follow a similar coding pattern:

1. **Create a predictor**:
   ```cpp
   auto predictor = std::make_shared<ImageClassifier>();
   ```

2. **Initialize the predictor**:
   ```cpp
   option->compute_units = TNN_NS::TNNComputeUnitsCPU; // or GPU/NPU
   CHECK_TNN_STATUS(predictor->Init(option));
   ```

3. **Create input Mat**:
   ```cpp
   auto image_mat = std::make_shared<TNN_NS::Mat>(TNN_NS::DEVICE_NAIVE, TNN_NS::N8UC3, nchw, data);
   ```

4. **Run prediction**:
   ```cpp
   CHECK_TNN_STATUS(predictor->Predict(std::make_shared<TNNSDKInput>(image_mat), sdk_output));
   ```

5. **Process output** (example for face detection):
   ```cpp
   TNN_NS::Rectangle((void *)ifm_buf, image_height, image_width, face.x1, face.y1, face.x2, face.y2, scale_x, scale_y);
   ```

Sources: [doc/en/user/demo_en.md:557-621]()

## Models Used in Demos

The demos use a variety of pre-trained models:

| Demo Type | Model | Source |
|-----------|-------|--------|
| Face Detection | Ultra-Light-Fast-Generic-Face-Detector-1MB | https://github.com/Linzaer/Ultra-Light-Fast-Generic-Face-Detector-1MB |
| Image Classification | SqueezeNet v1.1 | https://github.com/forresti/SqueezeNet |
| Object Detection | YOLOv5s, MobileNetV2-SSD | Various sources |
| Reading Comprehension | BERT Squad | BERT model fine-tuned on SQuAD dataset |
| Pose Detection | Skeleton, BlazePose | Tencent's skeleton model and Google's BlazePose |

Sources: [doc/en/user/demo_en.md:90-207]()

## Common Issues and Solutions

### iOS Issues
- **Command CodeSign failed**: Check your Apple developer certificate and provisioning profile
- **Unable to install...**: Delete the existing app on the device before reinstalling

### Android Issues
- **Permission Denied errors**: Run Clean Project and retry
- **NPU support issues**: Ensure your Huawei phone has ROM version >= 100.320.xxx.xxxx
- **OpenCV errors**: Check that TNN_OPENCV_ENABLE is properly set and OpenCV path is correct

### Desktop Issues
- **Open file failed**: Check input image path is correct
- **Open label file failed**: Check the path to synset.txt is correct
- **CUDA/TensorRT errors**: Verify environment variables CUDNN_ROOT_DIR and TENSORRT_ROOT_DIR are set correctly

Sources: [doc/en/user/demo_en.md:542-555]()

## Getting Started with Your Own Demo

To create your own demo based on TNN examples:

1. Choose the most relevant existing demo as a starting point
2. Understand the demo architecture and code pattern
3. Prepare your model in TNN format (using tools described in [Model Conversion](#4))
4. Modify the demo code to handle your model's specific inputs and outputs
5. Compile and test your custom demo

Note that the demos are designed to work with specific model structures, so you may need to adapt the pre-processing and post-processing code for your own models.

Sources: [doc/en/user/demo_en.md:212-214]()