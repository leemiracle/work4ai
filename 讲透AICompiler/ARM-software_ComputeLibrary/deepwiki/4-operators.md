<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 4 Operators · fetched 2026-11-17 -->

# Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [REUSE.toml](REUSE.toml)
- [arm_compute/runtime/NEON/functions/NEReorderLayer.h](arm_compute/runtime/NEON/functions/NEReorderLayer.h)
- [docs/user_guide/operator_list.dox](docs/user_guide/operator_list.dox)
- [src/runtime/NEON/functions/NEReorderLayer.cpp](src/runtime/NEON/functions/NEReorderLayer.cpp)

</details>



The Operators component of the ARM Compute Library provides the core computational building blocks for neural network inference and other computational tasks. This page gives an overview of the different types of operators available in the library, their organization, and how they integrate with the rest of the architecture. For specific details about individual operator implementations like convolution or GEMM, see [Convolution](#4.1), [GEMM Operations](#4.2), and [Specialized Operators](#4.3).

## Operator Classification and Organization

Arm Compute Library provides a comprehensive set of operators that can be broadly categorized into groups based on their functionality:

1. **Basic Arithmetic Operators**: Addition, Subtraction, Multiplication, Division
2. **Neural Network Layer Operators**: Convolution, Pooling, Activation, Normalization
3. **Tensor Manipulation Operators**: Reshape, Transpose, Resize, Concatenate
4. **Advanced Mathematical Operators**: Reduction, Transformation, Statistics

The operators are implemented across different backends to provide optimized performance on various hardware platforms.

```mermaid
graph TD
    subgraph "Operator Classification"
        OpInterface["IOperator Interface"]
        
        OpInterface --> ArithmeticOp["Arithmetic Operators"]
        OpInterface --> NNOp["Neural Network Operators"]
        OpInterface --> TensorOp["Tensor Manipulation Operators"]
        OpInterface --> MathOp["Mathematical Operators"]
        
        ArithmeticOp --> Add["Addition/Subtraction"]
        ArithmeticOp --> Mul["Multiplication/Division"]
        ArithmeticOp --> Comp["Comparison/Logical"]
        
        NNOp --> Conv["Convolution"]
        NNOp --> Pool["Pooling"]
        NNOp --> Act["Activation"]
        NNOp --> FC["Fully Connected"]
        
        TensorOp --> Reshape["Reshape/Flatten"]
        TensorOp --> Trans["Transpose/Permute"]
        TensorOp --> Conc["Concatenate/Split"]
        
        MathOp --> Red["Reduction"]
        MathOp --> Elem["Elementwise"]
        MathOp --> Norm["Normalization"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Backend-Specific Implementations

Each operator in the ARM Compute Library has implementations for different backends, primarily:

1. **NE (NEON)**: CPU implementations optimized with ARM NEON instructions
2. **CL (OpenCL)**: GPU implementations for ARM Mali GPUs

The naming convention follows this pattern:
- `NEOperatorName` for CPU/NEON implementations
- `CLOperatorName` for GPU/OpenCL implementations

```mermaid
graph LR
    subgraph "Operator Implementation Architecture"
        genericOp["Generic Operator Interface"]
        
        genericOp --> cpuOp["NEOperator Implementation"]
        genericOp --> gpuOp["CLOperator Implementation"]
        
        cpuOp --> neonKernel["NEON Kernels"]
        cpuOp --> sveKernel["SVE Kernels"]
        cpuOp --> sve2Kernel["SVE2 Kernels"]
        
        gpuOp --> openclKernel["OpenCL Kernels"]
        
        neonKernel --> neonImpl["Architecture-Specific\nOptimizations"]
        sveKernel --> sveImpl["Architecture-Specific\nOptimizations"]
        sve2Kernel --> sve2Impl["Architecture-Specific\nOptimizations"]
        openclKernel --> gpuImpl["OpenCL Optimizations"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312](), [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104]()

## Operator Interface and Integration

Operators in the ARM Compute Library follow a common pattern where they:

1. Take inputs as tensors
2. Process the data using optimized kernels
3. Write results to output tensors

The integration between operators and the runtime system follows these main steps:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Operator as "Operator"
    participant Kernel as "Kernel"
    participant Tensor as "Tensor Data"
    participant Scheduler as "Scheduler"
    
    Client->>Operator: 1. Configure(input, output, ...)
    Note over Operator: Validates inputs and<br/>prepares execution
    Operator->>Kernel: 2. Configure kernels
    Client->>Operator: 3. Run()
    Operator->>Scheduler: 4. Schedule kernels
    Scheduler->>Kernel: 5. Execute
    Kernel->>Tensor: 6. Read/Write data
    Kernel-->>Client: 7. Completion
```

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

## Common Operator Properties

Most operators in the library share common properties and characteristics:

| Property | Description |
|----------|-------------|
| Backend Support | Whether the operator is available on CPU (NE), GPU (CL), or both |
| Data Types | Supported data types (F32, F16, QASYMM8, etc.) |
| Data Layouts | Supported data layouts (NHWC, NCHW, NDHWC) |
| NNAPI Equivalent | Corresponding Android Neural Networks API operation |
| Validation | Input validation logic to ensure correct operation |
| Scheduling | How the operator is scheduled for execution |

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Supported Data Types and Layouts

The operators in ARM Compute Library support a wide range of data types to accommodate various precision requirements:

| Data Type | Description |
|-----------|-------------|
| BFLOAT16 | 16-bit brain floating point |
| QASYMM8 | 8-bit unsigned asymmetric quantized |
| QASYMM8_SIGNED | 8-bit signed asymmetric quantized |
| QSYMM8_PER_CHANNEL | 8-bit signed symmetric quantized (for weights) |
| QSYMM8 | 8-bit unsigned symmetric quantized |
| QSYMM16 | 16-bit unsigned symmetric quantized |
| F32 | 32-bit single precision floating point |
| F16 | 16-bit half precision floating point |
| S32 | 32-bit signed integer |
| U8 | 8-bit unsigned char |

The library also supports various data layouts:

| Layout | Description | Usage |
|--------|-------------|-------|
| NHWC | Batch, Height, Width, Channels | Primary layout, best performance |
| NCHW | Batch, Channels, Height, Width | Legacy layout |
| NDHWC | Batch, Depth, Height, Width, Channels | For 3D operators |

Sources: [docs/user_guide/operator_list.dox:35-59]()

## Operator Implementation Example: ReorderLayer

To illustrate the typical structure of an operator implementation, let's examine the `NEReorderLayer` operator:

1. **Interface definition**: Defines input/output parameters and validation logic
   - [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104]()

2. **Implementation**: Provides the concrete implementation of the operator
   - [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

3. **Key methods**:
   - `configure()`: Sets up the operator with inputs, outputs, and parameters
   - `validate()`: Validates that input and output tensors are compatible
   - `run()`: Executes the operator

The typical pattern for operators includes:
- Creating appropriate kernels to perform the computation
- Validating input/output tensors for correctness
- Scheduling the work using the appropriate scheduler

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

## Operator List Summary

ARM Compute Library provides a comprehensive set of operators to support various neural network architectures and computational needs. Here's a summary of some key categories with example operators:

| Category | Example Operators |
|----------|-------------------|
| Activation | ActivationLayer, PReluLayer |
| Convolution | ConvolutionLayer, DirectConvolutionLayer, DepthwiseConvolutionLayer |
| Pooling | PoolingLayer, MaxUnpoolingLayer |
| Normalization | BatchNormalizationLayer, L2NormalizeLayer, InstanceNormalizationLayer |
| Matrix Operations | GEMM, MatMul, FullyConnectedLayer |
| Element-wise | ArithmeticAddition, PixelWiseMultiplication, ElementwiseOperations |
| Tensor Manipulation | ConcatenateLayer, ReshapeLayer, TransposeLayer |
| Reduction | ReduceMean, ReductionOperation |
| RNN/LSTM | LSTMLayer, RNNLayer, QLSTMLayer |
| Quantization | QuantizationLayer, DequantizationLayer |

Sources: [docs/user_guide/operator_list.dox:61-3309]()

## Integration with Core Architecture

Operators are a key component of the ARM Compute Library architecture, working in conjunction with the Tensor, Scheduler, and Memory Management systems.

```mermaid
graph TD
    subgraph "ARM Compute Library Architecture"
        Runtime["Runtime"]
        Core["Core Library"]
        Graph["Graph API"]
        
        Client["Client Application"]
        
        Client -->|"Uses"| Runtime
        Client -->|"Directly Uses"| Core
        Client -->|"Uses"| Graph
        
        Graph -->|"Constructs"| GraphNode["Graph Nodes"]
        GraphNode -->|"Contains"| Operator["Operators"]
        
        Runtime -->|"Schedules"| Operator
        
        Operator -->|"Uses"| Core
        Operator -->|"Processes"| Tensor["Tensors"]
        
        Operator -->|"Contains"| Kernel["Kernels"]
        Kernel -->|"Optimized for"| HW["Hardware\n(NEON/SVE/OpenCL)"]
    end
```

Sources: [docs/user_guide/operator_list.dox:25-3312]()

## Extending with New Operators

To extend the ARM Compute Library with new operators, developers typically need to:

1. Define the operator interface in a header file
2. Implement the backend-specific versions (NE for CPU, CL for GPU)
3. Create the necessary kernels for the computational work
4. Add validation logic to ensure correct inputs/outputs
5. Implement the configuration and execution logic

The standard pattern involves:
- Deriving from `IFunction` interface
- Implementing the required `configure()`, `validate()`, and `run()` methods
- Creating appropriate kernels for the specific computation

Sources: [arm_compute/runtime/NEON/functions/NEReorderLayer.h:25-104](), [src/runtime/NEON/functions/NEReorderLayer.cpp:1-70]()

---

