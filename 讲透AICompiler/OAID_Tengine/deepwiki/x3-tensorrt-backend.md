<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · extra page TensorRT Backend · fetched 2026-11-17 -->

# TensorRT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/device/tensorrt/op/trt_eltwise.cc](source/device/tensorrt/op/trt_eltwise.cc)
- [source/device/tensorrt/op/trt_fc.cc](source/device/tensorrt/op/trt_fc.cc)
- [source/device/tensorrt/op/trt_reduction.cc](source/device/tensorrt/op/trt_reduction.cc)
- [source/device/tensorrt/op/trt_resize.cc](source/device/tensorrt/op/trt_resize.cc)
- [source/device/tensorrt/op/trt_squeeze.cc](source/device/tensorrt/op/trt_squeeze.cc)
- [source/device/tensorrt/op/trt_tanh.cc](source/device/tensorrt/op/trt_tanh.cc)
- [source/device/tensorrt/trt_define.h](source/device/tensorrt/trt_define.h)
- [source/device/tensorrt/trt_dump.cc](source/device/tensorrt/trt_dump.cc)
- [source/device/tensorrt/trt_dump.hpp](source/device/tensorrt/trt_dump.hpp)
- [source/device/tensorrt/trt_executor.cc](source/device/tensorrt/trt_executor.cc)
- [source/device/tensorrt/trt_executor.hpp](source/device/tensorrt/trt_executor.hpp)
- [source/device/tensorrt/trt_limit.hpp](source/device/tensorrt/trt_limit.hpp)

</details>



This page documents the TensorRT backend for the Tengine framework. The TensorRT backend enables Tengine to leverage NVIDIA's TensorRT engine for optimized deep learning inference on NVIDIA GPUs. This backend translates Tengine's internal representation (IR) graph to TensorRT's optimized execution engine, enabling accelerated inference with various precision modes including FP32, FP16, and INT8.

## Architecture Overview

The TensorRT backend in Tengine functions as a bridge between Tengine's graph representation and NVIDIA's TensorRT engine. 

```mermaid
graph TD
    subgraph "Tengine Framework"
        A["Tengine API"] --> B["Graph Management"]
        B --> C["Scheduler"]
        C --> D["Device Abstraction"]
        D --> E["TensorRT Backend"]
    end
    
    subgraph "TensorRT Backend Components"
        E --> F["TensorRTEngine"]
        F --> G["TensorRT Builder"]
        F --> H["TensorRT Network"]
        F --> I["TensorRT Config"]
        G & H & I --> J["TensorRT Engine"]
        J --> K["TensorRT Context"]
        
        F --> L["Operator Converters"]
        L --> L1["Conv"] & L2["Pool"] & L3["FC"] & L4["..."]
    end
    
    subgraph "Hardware"
        K --> M["NVIDIA GPU Execution"]
    end
```

The main components of the TensorRT backend are:

1. **TensorRTEngine**: The core class that manages the conversion from Tengine's IR to TensorRT and handles execution
2. **Operator Converters**: Functions that translate each supported Tengine operator to its TensorRT equivalent
3. **Memory Management**: Handles data transfer between host memory and GPU memory

Sources: [source/device/tensorrt/trt_executor.hpp:45-120](), [source/device/tensorrt/trt_executor.cc:80-91]()

## Execution Flow

The TensorRT backend follows this execution flow:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Tengine as "Tengine Core"
    participant TRTEngine as "TensorRTEngine"
    participant TRT as "TensorRT APIs"
    participant GPU as "NVIDIA GPU"
    
    App->>Tengine: Load model
    App->>Tengine: Set device to "TensorRT"
    App->>Tengine: Set options (GPU index, precision)
    Tengine->>TRTEngine: PreRun(subgraph, options)
    
    TRTEngine->>TRTEngine: Build TensorRT network
    Note over TRTEngine: Convert operators to TensorRT layers
    TRTEngine->>TRT: Create builder, network, config
    TRTEngine->>TRT: Set precision mode
    TRTEngine->>TRT: Build TensorRT engine
    TRTEngine->>GPU: Allocate GPU memory
    
    App->>Tengine: Run inference
    Tengine->>TRTEngine: Run(subgraph)
    TRTEngine->>GPU: Copy input data to GPU
    GPU->>GPU: Execute inference
    GPU->>TRTEngine: Copy output data to host
    TRTEngine->>Tengine: Return results
    
    App->>Tengine: Release resources
    Tengine->>TRTEngine: PoseRun(subgraph)
    TRTEngine->>TRT: Destroy TensorRT objects
    TRTEngine->>GPU: Free GPU memory
```

The execution is divided into three main phases:

1. **PreRun**: Builds the TensorRT engine from the Tengine subgraph
2. **Run**: Executes inference using the built TensorRT engine
3. **PoseRun**: Cleans up resources

Sources: [source/device/tensorrt/trt_executor.cc:523-743](), [source/device/tensorrt/trt_executor.cc:746-800](), [source/device/tensorrt/trt_executor.cc:803-815]()

## Code Structure and Data Flow

The TensorRT backend is implemented with a class-based architecture where `TensorRTEngine` serves as the central component:

```mermaid
classDiagram
    class TensorRTEngine {
        -tensor_real_map: map<uint16_t, ITensor*>
        -tensor_swap_map: map<uint16_t, uint16_t>
        -layer_map: map<uint16_t, ILayer*>
        -io_tensors: vector<void*>
        -precision: DataType
        -option: trt_opt_t
        +PreRun(subgraph*, options*): int
        +Run(subgraph*): int
        +PoseRun(subgraph*): int
        +SetOption(options*): void
        -Build(subgraph*): int
        -AddXxxNode(graph*, node*): bool
    }
    
    class trt_option {
        +dev_name: char*
        +gpu_index: int
        +dla_index: int
        +precision: int
    }
    
    TensorRTEngine --> trt_option
```

During the build process, Tengine IR nodes are converted to TensorRT layers:

```mermaid
graph TD
    A["Tengine IR Graph"] --> B["TensorRTEngine::Build"]
    B --> C["Process Input Tensors"]
    C --> D["Convert IR Nodes to TensorRT Layers"]
    D --> E["Mark Output Tensors"]
    E --> F["TensorRT Network"]
    F --> G["TensorRT Engine"]
    
    subgraph "Node Conversion"
        H["IR Node (e.g., CONV)"] --> I["AddConvolutionNode"]
        I --> J["network->addConvolution"]
        J --> K["TensorRT Convolution Layer"]
    end
```

Sources: [source/device/tensorrt/trt_executor.hpp:64-75](), [source/device/tensorrt/trt_executor.hpp:84-112](), [source/device/tensorrt/trt_executor.cc:117-425]()

## Configuration Options

The TensorRT backend can be configured through the `trt_option` structure:

| Option | Type | Description |
|--------|------|-------------|
| dev_name | char* | Device name (always "TensorRT") |
| gpu_index | int | Index of the GPU to use (for multi-GPU systems) |
| dla_index | int | Index of the NVIDIA Deep Learning Accelerator (DLA) to use |
| precision | int | Computation precision (FP32, FP16, INT8) |

The precision can be set to:
- `TENGINE_DT_FP32`: 32-bit floating point (default)
- `TENGINE_DT_FP16`: 16-bit floating point (requires GPU with FP16 support)
- `TENGINE_DT_INT8`: 8-bit integer (requires quantized model)

Sources: [source/device/tensorrt/trt_define.h:35-41](), [source/device/tensorrt/trt_executor.cc:818-871]()

## Supported Operations

The TensorRT backend supports a wide range of operations, with support varying by TensorRT version:

```mermaid
graph TD
    A["TensorRT Backend Operators"] --> B["Core Operators"]
    A --> C["TensorRT 6+ Operators"]
    A --> D["TensorRT 7+ Operators"]
    
    B --> B1["CONV"] & B2["POOL"] & B3["FC"]
    B --> B4["RELU"] & B5["TANH"] & B6["BATCHNORM"]
    B --> B7["CONCAT"] & B8["ELTWISE"] & B9["FLATTEN"]
    
    C --> C1["CLIP"] & C2["RESIZE"] & C3["SLICE"] & C4["RELU1"]
    
    D --> D1["Advanced operators"]
```

The full list of supported operators can be found in `trt_limit.hpp`. The TensorRT backend implements conversion functions for each supported operator, such as:

- AddConvolutionNode
- AddPoolingNode
- AddFullyConnectedNode
- AddReLUNode
- AddConcatNode
- AddEltwiseLayer
- and many more

Sources: [source/device/tensorrt/trt_limit.hpp:49-174](), [source/device/tensorrt/trt_executor.cc:153-402]()

## Advanced Features

### Precision Modes

The TensorRT backend supports different precision modes:

1. **FP32**: Full precision floating point (default)
2. **FP16**: Half precision floating point (requires GPU with FP16 support)
3. **INT8**: 8-bit integer quantization (requires model with quantization parameters)
4. **TF32**: TensorFloat-32 (on Ampere architecture GPUs)

During `PreRun`, the TensorRT backend checks hardware support and sets the appropriate precision flags:

```mermaid
graph TD
    A["TensorRTEngine::PreRun"] --> B["Check hardware support"]
    B --> C{"Selected precision?"}
    
    C -->|"FP32"| D["Check TF32 support"]
    D -->|"Yes"| E["Enable TF32"]
    D -->|"No"| F["Use FP32"]
    
    C -->|"FP16"| G["Check FP16 support"]
    G -->|"Yes"| H["Enable FP16"]
    G -->|"No"| I["Fallback to FP32"]
    
    C -->|"INT8"| J["Check INT8 support"]
    J -->|"Yes"| K["Check quant params"]
    K -->|"Yes"| L["Enable INT8"]
    K -->|"No"| M["Fallback to FP32"]
    J -->|"No"| N["Fallback to FP32"]
```

Sources: [source/device/tensorrt/trt_executor.cc:576-632]()

### DLA Support

The TensorRT backend also supports NVIDIA's Deep Learning Accelerator (DLA), which is available on certain platforms like Jetson Xavier. DLA can be enabled by setting the `dla_index` option to the appropriate DLA core.

Sources: [source/device/tensorrt/trt_executor.cc:637-642]()

## Example Implementation: Eltwise Operation

Let's look at how the TensorRT backend implements the Eltwise operation as an example of operator conversion:

```mermaid
graph TD
    A["Tengine IR Eltwise Node"] --> B["TensorRTEngine::AddEltwiseLayer"]
    B --> C["Get input tensors"]
    C --> D["Map Tengine operation type to TensorRT"]
    D --> E["Create TensorRT ElementWise layer"]
    E --> F["Set layer name and save in layer_map"]
    F --> G["Set output tensor mapping"]
```

For each operation type (SUM, PROD, SUB, etc.), the Tengine operation type is mapped to the corresponding TensorRT operation type:

| Tengine Type | TensorRT Type |
|--------------|---------------|
| ELT_PROD | ElementWiseOperation::kPROD |
| ELT_SUM | ElementWiseOperation::kSUM |
| ELT_SUB | ElementWiseOperation::kSUB |
| ELT_MAX | ElementWiseOperation::kMAX |
| ELT_DIV | ElementWiseOperation::kDIV |
| ELT_POW | ElementWiseOperation::kPOW |

Sources: [source/device/tensorrt/op/trt_eltwise.cc:34-251]()

## Limitations and Considerations

1. **Operation Support**: Not all Tengine operations are supported in TensorRT. Unsupported operations will cause the backend to fail.

2. **Precision Requirements**: 
   - FP16 requires a GPU with FP16 support (e.g., Volta, Turing, or Ampere architecture)
   - INT8 requires a model with quantization parameters

3. **TensorRT Version Compatibility**: Different versions of TensorRT support different operations. The code includes version checks to handle this.

4. **GPU Memory**: TensorRT requires GPU memory for both the model and the input/output tensors. Insufficient memory will cause failures.

## Internal Debugging

The TensorRT backend includes debugging functionality to dump subgraph information during execution:

```cpp
void dump_sub_graph_trt(struct subgraph* sub_graph)
```

This function prints information about the subgraph, including nodes, input tensors, and output tensors.

Sources: [source/device/tensorrt/trt_dump.cc:1-39](), [source/device/tensorrt/trt_dump.hpp:1-9]()

## System Requirements

- NVIDIA GPU with CUDA support
- TensorRT 5.0 or higher (with higher versions providing more operation support)
- For FP16: GPU with FP16 support (Volta, Turing, or Ampere architecture)
- For INT8: Model with quantization parameters

The TensorRT backend checks for TensorRT version compatibility during compilation and will fail if the version is too old:

```cpp
#if NV_TENSORRT_MAJOR < 5
#error "Tengine: The minimum supported version of TensorRT is 5.\n"
#endif
```

Sources: [source/device/tensorrt/trt_limit.hpp:45-47]()

---

