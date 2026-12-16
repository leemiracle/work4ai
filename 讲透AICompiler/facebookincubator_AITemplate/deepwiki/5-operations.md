<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 5 Operations · fetched 2026-11-17 -->

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py](python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py)
- [python/aitemplate/backend/cuda/gemm_special/__init__.py](python/aitemplate/backend/cuda/gemm_special/__init__.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py](python/aitemplate/backend/cuda/gemm_universal/bmm_common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py](python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py)
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py](python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py)
- [python/aitemplate/backend/cuda/softmax/softmax.cuh](python/aitemplate/backend/cuda/softmax/softmax.cuh)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/compiler/ops/gemm_special/__init__.py](python/aitemplate/compiler/ops/gemm_special/__init__.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/testing/jagged_utils.py](python/aitemplate/testing/jagged_utils.py)
- [tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py](tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py)
- [tests/unittest/ops/test_gemm_bias_broadcast.py](tests/unittest/ops/test_gemm_bias_broadcast.py)
- [tests/unittest/ops/test_gemm_no_tf32.py](tests/unittest/ops/test_gemm_no_tf32.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)
- [tests/unittest/ops/test_softmax.py](tests/unittest/ops/test_softmax.py)

</details>



This page provides an overview of the core operations available in AITemplate, their implementations, and the mechanisms for operation specialization and optimization. Operations (or "ops") are the computational building blocks in AITemplate that transform input tensors into output tensors according to specific mathematical functions.

## Core Operation Types

AITemplate supports a variety of operations commonly found in deep learning models. These are implemented with highly optimized backend-specific code to deliver excellent performance on target hardware.

```mermaid
flowchart TD
    subgraph "AITemplate Operations"
        Matrix["Matrix Operations"]
        Elementwise["Elementwise Operations"]
        Reduction["Reduction Operations"]
        View["View Operations"]
        Special["Specialized Operations"]
    end

    Matrix --> GEMM["GEMM (Matrix Multiplication)"]
    Matrix --> BMM["Batched Matrix Multiplication"]
    Matrix --> GEMMBias["GEMM with Bias"]

    Elementwise --> Binary["Binary Operations\n(add, mul, div, etc)"]
    Elementwise --> Unary["Unary Operations\n(sigmoid, relu, tanh, etc)"]
    Elementwise --> Fused["Fused Elementwise Operations"]

    Reduction --> Softmax["Softmax"]
    Reduction --> Sum["Sum/Mean Reduction"]

    View --> Reshape["Reshape/Flatten"]
    View --> JaggedTensor["Jagged Tensor Operations"]

    Special --> Attention["Attention Mechanisms"]
    Special --> TransformerBlocks["Transformer Blocks"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)

## Operation Implementation Structure

AITemplate's operations are implemented through a multi-layered architecture that allows for hardware-specific optimizations while maintaining a consistent API.

```mermaid
classDiagram
    class Operator {
        +_attrs: Dict
        +__call__()
        +_set_depth()
        +_infer_shapes()
    }

    class softmax {
        +__init__()
        +_infer_shapes()
        +__call__(x, dim)
        +profile()
    }

    class elementwise {
        +func_enum: FuncEnum
        +__call__()
    }

    class fused_elementwise {
        +elementwise_ops: List[elementwise]
        +__call__()
    }

    class make_jagged {
        +__call__()
        +batch_dim
        +jagged_dims
    }

    Operator <|-- softmax
    Operator <|-- elementwise
    Operator <|-- fused_elementwise
    Operator <|-- make_jagged

    softmax --> "Backend\nImplementation"
    elementwise --> "Backend\nImplementation"
    fused_elementwise --> "Backend\nImplementation"
    make_jagged --> "Backend\nImplementation"

    class "Backend\nImplementation" {
        +gen_function()
        +func_decl()
        +func_call()
    }
```

Sources:
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)

## Matrix Multiplication (GEMM)

General Matrix Multiplication (GEMM) is one of the most fundamental operations in deep learning. AITemplate implements highly optimized GEMM operations for different matrix layouts and provides specialized versions for common use cases.

### GEMM Variants

- **gemm_rrr**: GEMM with row-major inputs and row-major output
- **gemm_rcr**: GEMM with row-major first input, column-major second input, and row-major output
- **gemm_rcr_bias**: GEMM with bias addition
- **gemm_rcr_bias_relu**: GEMM with bias addition followed by ReLU
- **gemm_rcr_bias_sigmoid_mul**: GEMM with bias, followed by sigmoid and multiplication
- **bmm_xxx**: Batched variants of the above operations

AITemplate's GEMM implementation leverages CUTLASS (CUDA Templates for Linear Algebra Subroutines) for high performance on NVIDIA GPUs.

```mermaid
flowchart TD
    Input1["Input Tensor A"] --> LayoutTransform1["Layout\nTransformation"]
    Input2["Input Tensor B"] --> LayoutTransform2["Layout\nTransformation"]
    LayoutTransform1 --> GEMM["GEMM Kernel"]
    LayoutTransform2 --> GEMM
    GEMM --> Output["Base Output"]
    
    subgraph "Optional Epilogue Operations"
        BiasAdd["Bias Addition"]
        Activation["Activation\n(ReLU, Sigmoid, etc.)"]
        ElementwiseOp["Elementwise Operation\n(+, *, etc)"]
    end
    
    Output --> BiasAdd
    BiasAdd --> Activation
    Activation --> ElementwiseOp
    ElementwiseOp --> FinalOutput["Final Output"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py](python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py)
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py](python/aitemplate/backend/cuda/gemm_universal/bmm_common.py)
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py](python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py)

## Elementwise Operations

Elementwise operations apply a function to each element of a tensor independently. AITemplate supports a variety of elementwise operations and can fuse multiple operations for better performance.

### Supported Elementwise Operations

- **Unary operations**: `relu`, `sigmoid`, `tanh`, etc.
- **Binary operations**: `add`, `mul`, `div`, `sub`, etc.
- **Fused operations**: Combinations of the above

```mermaid
flowchart TD
    Input["Input Tensor(s)"] --> FusedKernel["Fused Elementwise Kernel"]
    FusedKernel --> |"Single GPU Kernel Call"| Output["Output Tensor"]
    
    subgraph "Internal Kernel Fusion"
        Op1["Operation 1\n(e.g., add)"]
        Op2["Operation 2\n(e.g., sigmoid)"]
        Op3["Operation 3\n(e.g., mul)"]
        
        Op1 --> Op2 --> Op3
    end
```

AITemplate can fuse multiple elementwise operations into a single GPU kernel, which reduces memory bandwidth usage and improves performance.

Sources:
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [tests/unittest/ops/test_gemm_bias_broadcast.py](tests/unittest/ops/test_gemm_bias_broadcast.py)

## Softmax Operation

Softmax is a crucial operation that converts a vector of values into a probability distribution. AITemplate implements several optimized versions of softmax for different input shapes and sizes.

### Softmax Implementation

The softmax implementation in AITemplate chooses between different kernel implementations based on the size of the input tensor:

1. **Small K**: For small dimensions, uses vectorized load/store for better memory throughput
2. **Medium K**: Uses a hybrid approach with warp-level parallelism
3. **Large K**: Uses block-level reduction algorithms to handle large dimensions

```mermaid
flowchart TD
    Input["Input Tensor"] --> DimCheck{"Check Dimension Size"}
    DimCheck -->|"Small (K <= 32)"| SmallK["Small K Kernel\nVectorized Load/Store"]
    DimCheck -->|"Medium (K <= 1408)"| MediumK["Medium K Kernel\nWarp Reduction"]
    DimCheck -->|"Large (K > 1408)"| LargeK["Large K Kernel\nBlock Reduction"]
    
    SmallK --> MaxReduce1["Find Max Value"]
    MediumK --> MaxReduce2["Find Max Value"]
    LargeK --> MaxReduce3["Find Max Value"]
    
    MaxReduce1 --> ExpSubtract1["Exp(x - max)"]
    MaxReduce2 --> ExpSubtract2["Exp(x - max)"]
    MaxReduce3 --> ExpSubtract3["Exp(x - max)"]
    
    ExpSubtract1 --> SumReduce1["Sum Reduction"]
    ExpSubtract2 --> SumReduce2["Sum Reduction"]
    ExpSubtract3 --> SumReduce3["Sum Reduction"]
    
    SumReduce1 --> Normalize1["Normalize by Sum"]
    SumReduce2 --> Normalize2["Normalize by Sum"]
    SumReduce3 --> Normalize3["Normalize by Sum"]
    
    Normalize1 --> Output["Output Tensor"]
    Normalize2 --> Output
    Normalize3 --> Output
```

The softmax implementation also includes optimizations for different hardware capabilities, ensuring the best performance on each platform.

Sources:
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.cuh](python/aitemplate/backend/cuda/softmax/softmax.cuh)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [tests/unittest/ops/test_softmax.py](tests/unittest/ops/test_softmax.py)

## Jagged Tensor Operations

AITemplate supports operations on jagged tensors, which are tensors with non-uniform dimensions along specific axes. These are useful for efficiently processing variable-length sequences.

### Make Jagged Operation

The `make_jagged` operation converts a dense tensor into a jagged tensor by using offset tensors to define the irregular dimensions.

```mermaid
flowchart LR
    Dense["Dense Tensor\n[total_length, D1, D2...]"] --> MakeJagged["make_jagged\nOperation"]
    Offsets1["Offsets Tensor 1\n[batch_size+1]"] --> MakeJagged
    Offsets2["Offsets Tensor 2\n[total_length_1+1]"] --> MakeJagged
    
    MakeJagged --> Jagged["Jagged Tensor\nWith shape[0] = JaggedIntVar"]
    
    subgraph "Jagged Tensor Index Space"
        BatchDim["Batch Dimension"]
        JaggedDim1["Jagged Dimension 1"]
        JaggedDim2["Jagged Dimension 2"]
        InnerDims["Inner Dense Dimensions"]
        
        BatchDim --> JaggedDim1 --> JaggedDim2 --> InnerDims
    end
```

AITemplate also provides operations that can work directly on jagged tensors, such as:

- **Elementwise operations**: Performing operations between jagged tensors or between jagged and dense tensors
- **Specialized GEMM operations**: Matrix multiplication involving jagged tensors

Sources:
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)

## Operation Specialization and Optimization

AITemplate employs various strategies to optimize operations for different hardware and input configurations.

### Profiling-Based Selection

For operations with multiple potential implementations, AITemplate includes a profiler that measures the performance of each implementation and selects the fastest one for a given input configuration.

```mermaid
flowchart TD
    Model["AITemplate Model"] --> Graph["Computational Graph"]
    Graph --> OpProfiles["Operation Profiling"]
    
    OpProfiles --> KernelA["Kernel Implementation A"]
    OpProfiles --> KernelB["Kernel Implementation B"]
    OpProfiles --> KernelC["Kernel Implementation C"]
    
    KernelA --> |"Runtime: 1.2ms"| Selection
    KernelB --> |"Runtime: 0.8ms"| Selection
    KernelC --> |"Runtime: 1.5ms"| Selection
    
    Selection["Select Fastest Implementation"] --> CachedResult["Cache Result for Future Use"]
    CachedResult --> CompiledModel["Optimized Compiled Model"]
```

### Operation Fusion

AITemplate can fuse multiple operations together to reduce memory bandwidth usage and improve performance. Common fusion patterns include:

- GEMM + Bias + Activation
- Multiple elementwise operations
- Specialized operations for common patterns in deep learning models

## Adding New Operations

To extend AITemplate with new operations, you need to implement both the frontend operation class and the backend-specific implementation.

1. **Create a new operation class**: Extend the `Operator` class and implement methods like `__call__` and `_infer_shapes`
2. **Register backend implementations**: Implement and register functions for each target backend
3. **Add profiling support**: Implement profiling capabilities for performance optimization
4. **Add tests**: Create unit tests to verify the operation's correctness

Sources:
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)

## Operation Registration and Execution Flow

```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> FX["FX Graph Tracer"]
    FX --> FX2AIT["FX2AIT Converter"]
    
    FX2AIT --> |"Creates"| AITOps["AITemplate Operations"]
    AITOps --> |"Build"| CompGraph["Computational Graph"]
    
    CompGraph --> GraphOpt["Graph Optimization\n(Fusion, etc.)"]
    GraphOpt --> Profiling["Operation Profiling"]
    
    Profiling --> BackendImpl["Backend-specific\nImplementation"]
    BackendImpl --> CodeGen["Code Generation"]
    CodeGen --> Compile["Compile to Shared Library"]
    
    Compile --> Runtime["AIT Runtime"]
    Runtime --> ModelExecution["Model Execution"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)

## Advanced Operation Types

In addition to the core operations, AITemplate also supports specialized operations for specific use cases.

### Specialized GEMM Operations

- **batched_dense_vec_jagged_2d_mul**: Multiplies a batched dense vector with a batched jagged matrix
- **bmm_rcr_n1**: Specialized batched matrix multiplication where the second dimension is 1
- **gemm_rrr_small_nk**: Optimized GEMM for small N and K dimensions

### View Operations

- **reshape**: Reshapes a tensor to a new shape
- **flatten**: Flattens a tensor to a 2D shape
- **make_jagged**: Converts a dense tensor to a jagged tensor

Sources:
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)

## Data Types and Hardware Support

AITemplate's operations support various data types, with optimizations specific to each hardware target:

| Data Type | CUDA Support | ROCm Support |
|-----------|--------------|--------------|
| float16   | Full         | Full         |
| float32   | Full         | Full         |
| bfloat16  | SM80+        | Limited      |
| int32     | Limited      | Limited      |

For NVIDIA GPUs, TF32 acceleration is available for float32 operations on Ampere (SM80+) architectures, but can be disabled for higher precision using the `no_tf32` flag.

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:226-235](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [tests/unittest/ops/test_gemm_no_tf32.py](tests/unittest/ops/test_gemm_no_tf32.py)
- [tests/unittest/ops/test_softmax.py:50-53](tests/unittest/ops/test_softmax.py)

---

