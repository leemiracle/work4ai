<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 4 Operations Library · fetched 2026-11-17 -->

# Operations Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mace/core/bfloat16.h](mace/core/bfloat16.h)
- [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h)
- [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)
- [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)
- [mace/ops/eltwise.cc](mace/ops/eltwise.cc)
- [mace/ops/eltwise.h](mace/ops/eltwise.h)
- [mace/ops/opencl/cl/eltwise.cl](mace/ops/opencl/cl/eltwise.cl)
- [mace/ops/opencl/image/eltwise.h](mace/ops/opencl/image/eltwise.h)
- [test/ccunit/mace/ops/eltwise_test.cc](test/ccunit/mace/ops/eltwise_test.cc)

</details>



The Operations Library in MACE (Mobile AI Compute Engine) provides the fundamental building blocks for neural network inference. It implements various mathematical operations required for deep learning model execution across different hardware backends (CPU, GPU, DSP, APU). This page covers the structure, types, and implementation details of operations supported in MACE.

For information about how these operations fit into the execution flow, see [Core Runtime System](#3).

## Overview of Operations Architecture

The Operations Library is organized around a central `Operation` base class that defines the interface for all operation implementations. Each specific operation type (such as convolution, pooling, or element-wise operations) inherits from this base class and implements hardware-specific versions.

```mermaid
classDiagram
    class Operation {
        +Run(OpContext* context): MaceStatus
        +GetOptionalArg<T>(name, default_value): T
        +GetRepeatedArgs<T>(name): vector<T>
    }
    
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
    }
    
    class EltwiseOp {
        -type_: EltwiseType
        -coeff_: vector<float>
        -scalar_input_: float
        -scalar_input_index_: int32_t
        +Run(OpContext* context): MaceStatus
    }
    
    class Conv2dOp {
        -activation_delegator_: unique_ptr<delegator::Activation>
        -bias_add_delegator_: unique_ptr<delegator::BiasAdd>
        -conv2d_delegator_: unique_ptr<delegator::Conv2d>
        +Run(OpContext* context): MaceStatus
    }
    
    Operation <|-- ConvPool2dOpBase
    Operation <|-- EltwiseOp
    ConvPool2dOpBase <|-- Conv2dOp
```

Sources: [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc), [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h)

## Operation Types

MACE supports a wide range of operation types essential for deep learning models:

```mermaid
graph TD
    subgraph "Operations Library"
        Element["Element-wise Operations"]
        Conv["Convolution Operations"]
        Pool["Pooling Operations"]
        Act["Activation Operations"]
        Norm["Normalization Operations"]
        Other["Other Operations"]
    end
    
    Element --> Sum["SUM"]
    Element --> Sub["SUB"]
    Element --> Prod["PROD"]
    Element --> Div["DIV"]
    Element --> Min["MIN"]
    Element --> Max["MAX"]
    Element --> Neg["NEG"]
    Element --> Abs["ABS"]
    Element --> SqrDiff["SQR_DIFF"]
    Element --> Pow["POW"]
    Element --> Equal["EQUAL"]
    Element --> NotEqual["NOT_EQUAL"]
    Element --> FloorDiv["FLOOR_DIV"]
    Element --> Clip["CLIP"]
    Element --> Sign["SIGN"]
    
    Conv --> Conv2d["Conv2D"]
    Conv --> DepthwiseConv2d["DepthwiseConv2D"]
    Conv --> Deconv2d["Deconv2D"]
    
    Pool --> MaxPool["Max Pooling"]
    Pool --> AvgPool["Average Pooling"]
```

Sources: [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h), [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc)

## Runtime Specialization

Operations in MACE are specialized for different hardware backends using C++ templates with the `RuntimeType` parameter:

```mermaid
classDiagram
    class Operation {
        +Run(OpContext* context): MaceStatus
    }
    
    class EltwiseOp~D,T~ {
        +RuntimeType D
        +class T
        +Run(OpContext* context): MaceStatus
    }
    
    class Conv2dOp~D,T~ {
        +RuntimeType D
        +class T
        +Run(OpContext* context): MaceStatus
    }
    
    Operation <|-- EltwiseOp~D,T~
    Operation <|-- Conv2dOp~D,T~
    
    EltwiseOp~D,T~ --> EltwiseOpCPUFloat["EltwiseOp<RT_CPU, float>"]
    EltwiseOp~D,T~ --> EltwiseOpCPUUInt8["EltwiseOp<RT_CPU, uint8_t>"]
    EltwiseOp~D,T~ --> EltwiseOpGPU["EltwiseOp<RT_OPENCL, float>"]
    
    Conv2dOp~D,T~ --> Conv2dOpCPUFloat["Conv2dOp<RT_CPU, float>"]
    Conv2dOp~D,T~ --> Conv2dOpCPUUInt8["Conv2dOp<RT_CPU, uint8_t>"]
    Conv2dOp~D,T~ --> Conv2dOpGPU["Conv2dOp<RT_OPENCL, float>"]
```

Sources: [mace/ops/eltwise.cc:949-964](mace/ops/eltwise.cc:949-964), [mace/ops/conv_2d.cc:55-59](mace/ops/conv_2d.cc:55-59)

## Element-wise Operations

Element-wise operations in MACE are implemented in the `EltwiseOp` class and support a variety of mathematical functions that operate on tensors element by element.

### Element-wise Operation Types

The element-wise operation types are defined in the `EltwiseType` enumeration:

| Operation Type | Description |
|----------------|-------------|
| SUM            | Addition of two tensors |
| SUB            | Subtraction between tensors |
| PROD           | Element-wise multiplication |
| DIV            | Element-wise division |
| MIN            | Element-wise minimum |
| MAX            | Element-wise maximum |
| NEG            | Negation of a tensor |
| ABS            | Absolute value of a tensor |
| SQR_DIFF       | Squared difference between tensors |
| POW            | Element-wise power operation |
| EQUAL          | Element-wise equality comparison |
| FLOOR_DIV      | Floor division |
| CLIP           | Clipping values to a specified range |
| SIGN           | Returns the sign of each element |
| NOT_EQUAL      | Element-wise inequality comparison |

Sources: [mace/ops/common/eltwise_type.h:21-38](mace/ops/common/eltwise_type.h:21-38)

### Element-wise Operation Implementation

The `EltwiseOp` class handles various tensor operation scenarios:

```mermaid
graph TD
    subgraph "EltwiseOp Execution Path"
        Input0["Input Tensor 0"]
        Input1["Input Tensor 1 (or Scalar)"]
        CheckShape["Check Tensor Shapes"]
        
        Input0 --> CheckShape
        Input1 --> CheckShape
        
        CheckShape --> SameShape["Same Shape?"]
        
        SameShape -->|"Yes"| TensorEltwise["TensorEltwise()"]
        SameShape -->|"No"| CheckScalar["Is Scalar?"]
        
        CheckScalar -->|"Yes"| TensorScalarEltwise["TensorScalarEltwise()"]
        CheckScalar -->|"No"| CheckBroadcast["Simple Broadcast?"]
        
        CheckBroadcast -->|"Yes"| TensorBroadcastEltwise["TensorBroadcastEltwise()"]
        CheckBroadcast -->|"No"| TensorGeneralBroadcastEltwise["TensorGeneralBroadcastEltwise()"]
        
        TensorEltwise --> Output["Output Tensor"]
        TensorScalarEltwise --> Output
        TensorBroadcastEltwise --> Output
        TensorGeneralBroadcastEltwise --> Output
    end
```

Key implementation aspects:

1. **Shape handling**: The operation handles tensors of the same shape, scalar operations, and various broadcasting scenarios
2. **Multi-threading**: Uses thread pools for parallel execution on CPU
3. **Type-specific handling**: Special handling for logical operations (EQUAL, NOT_EQUAL)
4. **Coefficient support**: Optional coefficient parameters for operations like SUM
5. **OpenCL support**: GPU-accelerated implementations for OpenCL-enabled devices

Sources: [mace/ops/eltwise.cc:66-224](mace/ops/eltwise.cc:66-224), [mace/ops/eltwise.cc:226-415](mace/ops/eltwise.cc:226-415), [mace/ops/eltwise.cc:418-544](mace/ops/eltwise.cc:418-544)

## Convolution Operations

Convolution is one of the most compute-intensive operations in neural networks. MACE implements highly optimized convolution operations for various hardware backends.

### Convolution Base Class

The `ConvPool2dOpBase` class provides common functionality for convolution and pooling operations:

```mermaid
classDiagram
    class ConvPool2dOpBase {
        #strides_: vector<int>
        #padding_type_: Padding
        #paddings_: vector<int>
        #dilations_: vector<int>
        +ConvPool2dOpBase(OpConstructContext* context)
    }
    
    class Conv2dOp {
        -activation_delegator_: unique_ptr<delegator::Activation>
        -bias_add_delegator_: unique_ptr<delegator::BiasAdd>
        -conv2d_delegator_: unique_ptr<delegator::Conv2d>
        +Run(OpContext* context): MaceStatus
    }
    
    ConvPool2dOpBase <|-- Conv2dOp
```

Sources: [mace/ops/conv_pool_2d_base.h:26-41](mace/ops/conv_pool_2d_base.h:26-41)

### Convolution Operation Specialization

The `Conv2dOp` implements convolution with multiple optimized variants based on filter size and stride:

```mermaid
graph TD
    Conv2dOp["Conv2dOp::Run()"]
    
    Conv2dOp --> CheckDelegator["Delegator exists?"]
    
    CheckDelegator -->|"No"| SelectDelegator["Select appropriate delegator"]
    SelectDelegator --> Filter["Check filter size, stride, dilation"]
    
    Filter -->|"1x1, s1, d1"| K1x1["K1x1 Delegator"]
    Filter -->|"3x3, s1, d1"| Check3x3["Large channels?"]
    Check3x3 -->|"Yes"| K3x3Winograd["K3x3Winograd Delegator"]
    Check3x3 -->|"No"| K3x3S1["K3x3S1 Delegator"]
    Filter -->|"3x3, s2, d1"| K3x3S2["K3x3S2 Delegator"]
    Filter -->|"5x5, s1, d1"| K5x5S1["K5x5S1 Delegator"]
    Filter -->|"7x7, s1, d1"| K7x7S1["K7x7S1 Delegator"]
    Filter -->|"7x7, s2, d1"| K7x7S2["K7x7S2 Delegator"]
    Filter -->|"7x7, s3, d1"| K7x7S3["K7x7S3 Delegator"]
    Filter -->|"1x7, s1, d1"| K1x7S1["K1x7S1 Delegator"]
    Filter -->|"7x1, s1, d1"| K7x1S1["K7x1S1 Delegator"]
    Filter -->|"1x15, s1, d1"| K1x15S1["K1x15S1 Delegator"]
    Filter -->|"15x1, s1, d1"| K15x1S1["K15x1S1 Delegator"]
    Filter -->|"Other"| DefaultConv["Default Delegator"]
    
    CheckDelegator -->|"Yes"| Compute["Compute Convolution"]
    K1x1 --> Compute
    K3x3Winograd --> Compute
    K3x3S1 --> Compute
    K3x3S2 --> Compute
    K5x5S1 --> Compute
    K7x7S1 --> Compute
    K7x7S2 --> Compute
    K7x7S3 --> Compute
    K1x7S1 --> Compute
    K7x1S1 --> Compute
    K1x15S1 --> Compute
    K15x1S1 --> Compute
    DefaultConv --> Compute
    
    Compute --> BiasAdd["Add bias (if present)"]
    BiasAdd --> Activation["Apply activation (if specified)"]
```

Sources: [mace/ops/conv_2d.cc:82-175](mace/ops/conv_2d.cc:82-175)

### Specialized Implementations

Key optimizations in convolution implementation:

1. **Kernel specialization**: Highly optimized implementations for common filter configurations
2. **Winograd algorithm**: Fast convolution for 3x3 filters with sufficient channels
3. **Delegation pattern**: Runtime selection of the most efficient implementation
4. **NEON acceleration**: Optimized assembly for ARM processors
5. **OpenCL support**: GPU-accelerated implementations
6. **Quantization**: Support for 8-bit quantized operations

Sources: [mace/ops/conv_2d.cc:91-169](mace/ops/conv_2d.cc:91-169)

## Data Type Support

The Operations Library supports multiple data types:

| Data Type | Description | Condition |
|-----------|-------------|-----------|
| `float`   | 32-bit floating point | Always supported |
| `uint8_t` | 8-bit quantized integer | When `MACE_ENABLE_QUANTIZE` is defined |
| `BFloat16` | Brain Floating Point (16-bit) | When `MACE_ENABLE_BFLOAT16` is defined |
| `half`    | 16-bit floating point | When supported by hardware |

The implementation includes template specializations for each data type to ensure optimal performance.

Sources: [mace/core/bfloat16.h](mace/core/bfloat16.h), [mace/ops/conv_2d.cc:529-536](mace/ops/conv_2d.cc:529-536)

## Operation Registration

All operations in MACE must be registered with the `OpRegistry` to make them available to the MaceEngine. The registration process associates operation names with their implementations for different runtimes and data types:

```mermaid
graph TD
    OpRegistry["OpRegistry"]
    
    RegisterConv2D["RegisterConv2D()"]
    RegisterEltwise["RegisterEltwise()"]
    
    RegisterConv2D --> OpRegistry
    RegisterEltwise --> OpRegistry
    
    OpRegistry --> RegCPUFloat["REGISTER_OP(Conv2D, RT_CPU, float)"]
    OpRegistry --> RegCPUBF16["REGISTER_BF16_OP(Conv2D, RT_CPU)"]
    OpRegistry --> RegCPUFP16["REGISTER_FP16_OP(Conv2D, RT_CPU)"]
    OpRegistry --> RegCPUUint8["REGISTER_OP(Conv2D, RT_CPU, uint8_t)"]
    OpRegistry --> RegGPU["REGISTER_GPU_OP(Conv2D)"]
```

Sources: [mace/ops/conv_2d.cc:528-550](mace/ops/conv_2d.cc:528-550)

## Operation Execution Flow

The general flow of operation execution in MACE:

```mermaid
sequenceDiagram
    participant ME as MaceEngine
    participant OP as Operation (EltwiseOp/Conv2dOp)
    participant Del as Delegators
    participant RT as Runtime (CPU/GPU)
    
    ME->>OP: Run(context)
    
    alt is EltwiseOp
        OP->>OP: Determine shape relationship
        OP->>OP: Select appropriate compute function
    else is Conv2dOp
        OP->>OP: Create/select appropriate delegator
        OP->>Del: Compute(context, inputs, output)
    end
    
    Del->>RT: Execute operation
    RT-->>Del: Return result
    Del-->>OP: Return result
    OP-->>ME: Return status
```

Sources: [mace/ops/eltwise.cc:965-996](mace/ops/eltwise.cc:965-996), [mace/ops/conv_2d.cc:82-175](mace/ops/conv_2d.cc:82-175)

## Summary

The Operations Library is a core component of MACE that provides:

1. A comprehensive set of neural network operations
2. Optimized implementations for different hardware backends (CPU, GPU, DSP, APU)
3. Support for multiple data types (float, uint8_t, BFloat16, half)
4. Specialized implementations for common operation patterns
5. A flexible architecture based on delegation and template specialization

These operations form the computational foundation for executing deep learning models efficiently on mobile and embedded devices.

Sources: [mace/ops/eltwise.cc](mace/ops/eltwise.cc), [mace/ops/conv_2d.cc](mace/ops/conv_2d.cc), [mace/ops/conv_pool_2d_base.h](mace/ops/conv_pool_2d_base.h), [mace/ops/common/eltwise_type.h](mace/ops/common/eltwise_type.h)

---

