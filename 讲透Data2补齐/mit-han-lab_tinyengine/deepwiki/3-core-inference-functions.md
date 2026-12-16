<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 3 Core Inference Functions · fetched 2026-11-22 -->

# Core Inference Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [TinyEngine/include/genNN.h](TinyEngine/include/genNN.h)
- [TinyEngine/include/tinyengine_function.h](TinyEngine/include/tinyengine_function.h)
- [TinyEngine/src/yoloOutput.c](TinyEngine/src/yoloOutput.c)

</details>



The Core Inference Functions in TinyEngine provide the fundamental building blocks for running neural network inference on resource-constrained microcontrollers. These functions implement optimized versions of common deep learning operations with a focus on memory efficiency and performance on ARM Cortex-M processors.

For information about the code generation pipeline that generates optimized code using these functions, see [Code Generation Pipeline](#2).

## Inference Flow

TinyEngine's inference process follows a streamlined execution path designed for minimal memory usage and efficient computation.

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "Model API" as API
    participant "Memory Manager" as Mem
    participant "Core Operators" as Ops
    
    App->>API: invoke() or invoke_inf()
    API->>Mem: setupBuffer()
    Note over Mem: Allocate memory buffers
    
    loop For each layer
        API->>Ops: Call appropriate operator
        Ops->>Mem: Get input/output pointers
        Ops->>Ops: Perform computation
        Note over Ops: Optimized for MCUs
        Ops->>Mem: Reuse memory when possible
    end
    
    API->>App: Return results (getOutput())
```

Sources: [TinyEngine/include/genNN.h:35-37](), [TinyEngine/include/tinyengine_function.h:61-141]()

The main entry points for inference are the `invoke()` and `invoke_inf()` functions, which set up memory buffers and execute the neural network layer by layer. The `getInput()` and `getOutput()` functions provide access to input and output tensors.

## Core Operator Types

TinyEngine provides a variety of optimized operators for different types of neural network layers:

```mermaid
graph TD
    subgraph "TinyEngine Core Operators"
        Conv["Convolution Operators"]
        DWConv["Depthwise Convolution Operators"]
        Pool["Pooling Operators"]
        Elem["Element-wise Operators"]
        Matrix["Matrix Operations"]
        Act["Activation Functions"]
    end
    
    Conv -->|"Types"| Conv1x1["convolve_1x1_s8
    (channel variants: ch8, ch16, ch24, ch48)"]
    Conv -->|"Types"| Conv3x3["convolve_s8_kernel3_inputch3_stride2_pad1"]
    Conv -->|"Types"| PatchConv["patchpadding_convolve_s8_kernel3_inputch3_stride2"]
    
    DWConv -->|"Types"| DWConv1["patchpadding_depthwise_kernel3x3_stride1_inplace_CHW"]
    DWConv -->|"Types"| DWConv2["patchpadding_depthwise_kernel3x3_stride2_inplace_CHW"]
    
    Pool -->|"Types"| AvgPool["avg_pooling"]
    
    Elem -->|"Types"| Add["add (multiple variants)"]
    Elem -->|"Types"| Mult["element_mult_nx1"]
    
    Matrix -->|"Types"| FC["fully_connected_fp"]
    Matrix -->|"Types"| MatMul["mat_mul_fp"]
    
    Act -->|"Types"| Softmax["statble_softmax_inplace"]
```

Sources: [TinyEngine/include/tinyengine_function.h:61-141]()

## Data Types and Quantization

TinyEngine uses fixed-point quantization to represent neural network weights and activations efficiently. The framework defines several data types for quantized values:

| Data Type | Description | Bit Width |
|-----------|-------------|-----------|
| `q7_t` | Signed 8-bit integer | 8 |
| `q8_t` | Unsigned 8-bit integer | 8 |
| `q15_t` | Signed 16-bit integer | 16 |
| `q16_t` | Unsigned 16-bit integer | 16 |
| `q31_t` | Signed 32-bit integer | 32 |
| `q32_t` | Unsigned 32-bit integer | 32 |

Sources: [TinyEngine/include/tinyengine_function.h:25-30]()

## Convolution Operations

TinyEngine provides highly optimized convolution operations, which are the most computationally intensive operations in most neural networks. These functions are specialized for different kernel sizes, input channels, and stride configurations.

### 1x1 Convolutions

The 1x1 convolution operators are optimized for different output channel counts:

```mermaid
graph LR
    subgraph "1x1 Convolution Variants"
        Conv1x1["convolve_1x1_s8"]
        Ch8["convolve_1x1_s8_ch8"]
        Ch16["convolve_1x1_s8_ch16"]
        Ch24["convolve_1x1_s8_ch24"]
        Ch48["convolve_1x1_s8_ch48"]
    end
    
    Conv1x1 -->|"General purpose"| GeneralCase["Any channel count"]
    Ch8 -->|"Optimized for"| Opt8["8 output channels"]
    Ch16 -->|"Optimized for"| Opt16["16 output channels"]
    Ch24 -->|"Optimized for"| Opt24["24 output channels"]
    Ch48 -->|"Optimized for"| Opt48["48 output channels"]
```

Sources: [TinyEngine/include/tinyengine_function.h:61-97]()

These functions take quantized 8-bit input and weights, apply the convolution operation, and produce quantized 8-bit output. Key parameters include:

- Input dimensions (input_x, input_y, input_ch)
- Kernel weights
- Bias values
- Quantization parameters (output_shift, output_mult, offset values)
- Activation bounds (out_activation_min, out_activation_max)
- Output dimensions
- Runtime buffer for intermediate calculations

### 3x3 Convolutions

For 3x3 convolutions, TinyEngine provides specialized functions for common configurations:

- `convolve_s8_kernel3_inputch3_stride2_pad1`: Optimized for 3x3 kernels with 3 input channels, stride 2, and padding 1
- `patchpadding_convolve_s8_kernel3_inputch3_stride2`: Patch-based version with configurable padding

Sources: [TinyEngine/include/tinyengine_function.h:99-104](), [TinyEngine/include/tinyengine_function.h:150-155]()

## Depthwise Convolutions

TinyEngine provides in-place depthwise convolutions that operate directly on the input buffer to save memory:

```mermaid
graph TD
    subgraph "Depthwise Convolution Operations"
        DW1["patchpadding_depthwise_kernel3x3_stride1_inplace_CHW"]
        DW2["patchpadding_depthwise_kernel3x3_stride2_inplace_CHW"]
    end
    
    DW1 -->|"Features"| F1["Stride 1
    In-place operation
    CHW memory format
    Patch-based padding"]
    
    DW2 -->|"Features"| F2["Stride 2
    In-place operation
    CHW memory format
    Patch-based padding"]
```

Sources: [TinyEngine/include/tinyengine_function.h:157-171]()

The in-place operations directly modify the input buffer to store the output, which significantly reduces memory requirements - a critical optimization for microcontrollers with limited RAM.

## Element-wise Operations

TinyEngine includes various element-wise operations for combining tensors:

### Addition Operations

- `add`: Basic quantized addition with parameterized quantization
- `add_fpreq`: Addition with floating-point requantization
- `add_fpreq_mask`: Addition with requantization and output masking
- `add_fpreq_bitmask`: Addition with requantization and bitmask output

Sources: [TinyEngine/include/tinyengine_function.h:106-141]()

### Multiplication Operations

- `element_mult_nx1`: Element-wise multiplication between tensors

Sources: [TinyEngine/include/tinyengine_function.h:173-177]()

## Matrix Operations

For fully-connected layers and general matrix multiplication, TinyEngine provides floating-point implementations:

- `fully_connected_fp`: Implements fully connected (dense) layers
- `mat_mul_fp`: General matrix multiplication operation
- `statble_softmax_inplace`: In-place softmax activation function

Sources: [TinyEngine/include/tinyengine_function.h:114-121]()

## Floating-Point Requantization

TinyEngine supports floating-point requantization to maintain accuracy while using quantized operations:

```mermaid
graph TD
    subgraph "FP Requantization Flow"
        Int8In["int8 Input"]
        FPConvert["Convert to Floating-point"]
        Compute["Compute in FP"]
        Requant["Requantize to int8"]
        Int8Out["int8 Output"]
    end
    
    Int8In --> FPConvert
    FPConvert --> Compute
    Compute --> Requant
    Requant --> Int8Out
```

Sources: [TinyEngine/include/tinyengine_function.h:123-141](), [TinyEngine/src/yoloOutput.c:71-77]()

Floating-point requantization is used in several operations:
- `convolve_s8_kernel3_inputch3_stride2_pad1_fpreq`: Convolution with FP requantization
- `add_fpreq` variants: Addition with FP requantization
- `data_requantize`: Utility function to convert int8 to float

## Memory Management

TinyEngine uses several techniques to minimize memory usage:

1. **In-place operations**: Operations like depthwise convolutions operate directly on input buffers
2. **Buffer reuse**: The runtime buffer is reused across operations
3. **Memory scheduling**: Optimal memory allocation determined during code generation
4. **Patch-based inference**: Processing images in patches to reduce memory footprint

The `setupBuffer()` function allocates the required memory buffers before inference begins.

Sources: [TinyEngine/include/genNN.h:34](), [TinyEngine/include/tinyengine_function.h:157-171]()

## YOLO Detection Post-Processing

TinyEngine includes functions specifically for YOLO object detection post-processing:

```mermaid
graph TD
    subgraph "YOLO Post-Processing"
        Requant["data_requantize"]
        Process["postprocess_single"]
        NMS["nms_impl"]
        Final["postprocessing"]
    end
    
    Requant -->|"Convert int8 to float"| Process
    Process -->|"Extract boxes and scores"| NMS
    NMS -->|"Non-maximum suppression"| Final
    Final -->|"Return detection results"| Results["Final detections"]
```

Sources: [TinyEngine/src/yoloOutput.c:18-171](), [TinyEngine/include/genNN.h:40]()

These functions handle:
1. Converting quantized outputs to floating-point
2. Extracting bounding boxes and confidence scores
3. Applying non-maximum suppression (NMS) to remove overlapping detections
4. Returning the final detection results

## Function Return Status

TinyEngine functions return a status code to indicate success or failure:

| Status Value | Meaning |
|--------------|---------|
| `STATE_SUCCESS` | Operation completed successfully |
| `PARAM_NO_SUPPORT` | Operation failed due to unsupported parameters |

Sources: [TinyEngine/include/tinyengine_function.h:32-35]()

This status system enables error handling during inference execution.

---

