<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page MPS Operations and Metal Kernels · fetched 2026-11-17 -->

# MPS Operations and Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/native/BatchLinearAlgebra.cpp](aten/src/ATen/native/BatchLinearAlgebra.cpp)
- [aten/src/ATen/native/DilatedConvolutionUtils.h](aten/src/ATen/native/DilatedConvolutionUtils.h)
- [aten/src/ATen/native/Distributions.h](aten/src/ATen/native/Distributions.h)
- [aten/src/ATen/native/IndexingUtils.h](aten/src/ATen/native/IndexingUtils.h)
- [aten/src/ATen/native/ReduceOpsUtils.h](aten/src/ATen/native/ReduceOpsUtils.h)
- [aten/src/ATen/native/TensorConversions.cpp](aten/src/ATen/native/TensorConversions.cpp)
- [aten/src/ATen/native/mps/kernels/ActivationKernel.metal](aten/src/ATen/native/mps/kernels/ActivationKernel.metal)
- [aten/src/ATen/native/mps/kernels/Attention.metal](aten/src/ATen/native/mps/kernels/Attention.metal)
- [aten/src/ATen/native/mps/kernels/BinaryKernel.metal](aten/src/ATen/native/mps/kernels/BinaryKernel.metal)
- [aten/src/ATen/native/mps/kernels/Convolution.h](aten/src/ATen/native/mps/kernels/Convolution.h)
- [aten/src/ATen/native/mps/kernels/Convolution.metal](aten/src/ATen/native/mps/kernels/Convolution.metal)
- [aten/src/ATen/native/mps/kernels/DecodeAttention.h](aten/src/ATen/native/mps/kernels/DecodeAttention.h)
- [aten/src/ATen/native/mps/kernels/Distributions.metal](aten/src/ATen/native/mps/kernels/Distributions.metal)
- [aten/src/ATen/native/mps/kernels/GroupedMM.h](aten/src/ATen/native/mps/kernels/GroupedMM.h)
- [aten/src/ATen/native/mps/kernels/GroupedMM.metal](aten/src/ATen/native/mps/kernels/GroupedMM.metal)
- [aten/src/ATen/native/mps/kernels/Indexing.h](aten/src/ATen/native/mps/kernels/Indexing.h)
- [aten/src/ATen/native/mps/kernels/Indexing.metal](aten/src/ATen/native/mps/kernels/Indexing.metal)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.h](aten/src/ATen/native/mps/kernels/LinearAlgebra.h)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal](aten/src/ATen/native/mps/kernels/LinearAlgebra.metal)
- [aten/src/ATen/native/mps/kernels/MppAttention.h](aten/src/ATen/native/mps/kernels/MppAttention.h)
- [aten/src/ATen/native/mps/kernels/PrefillAttention.h](aten/src/ATen/native/mps/kernels/PrefillAttention.h)
- [aten/src/ATen/native/mps/kernels/ReduceOps.h](aten/src/ATen/native/mps/kernels/ReduceOps.h)
- [aten/src/ATen/native/mps/kernels/ReduceOps.metal](aten/src/ATen/native/mps/kernels/ReduceOps.metal)
- [aten/src/ATen/native/mps/kernels/SoftMax.h](aten/src/ATen/native/mps/kernels/SoftMax.h)
- [aten/src/ATen/native/mps/kernels/SoftMax.metal](aten/src/ATen/native/mps/kernels/SoftMax.metal)
- [aten/src/ATen/native/mps/kernels/UnaryKernel.metal](aten/src/ATen/native/mps/kernels/UnaryKernel.metal)
- [aten/src/ATen/native/mps/operations/Activation.mm](aten/src/ATen/native/mps/operations/Activation.mm)
- [aten/src/ATen/native/mps/operations/ActivationKernel.mm](aten/src/ATen/native/mps/operations/ActivationKernel.mm)
- [aten/src/ATen/native/mps/operations/Attention.mm](aten/src/ATen/native/mps/operations/Attention.mm)
- [aten/src/ATen/native/mps/operations/BinaryKernel.mm](aten/src/ATen/native/mps/operations/BinaryKernel.mm)
- [aten/src/ATen/native/mps/operations/BinaryOps.mm](aten/src/ATen/native/mps/operations/BinaryOps.mm)
- [aten/src/ATen/native/mps/operations/Convolution.mm](aten/src/ATen/native/mps/operations/Convolution.mm)
- [aten/src/ATen/native/mps/operations/ConvolutionHeuristics.cpp](aten/src/ATen/native/mps/operations/ConvolutionHeuristics.cpp)
- [aten/src/ATen/native/mps/operations/ConvolutionHeuristics.h](aten/src/ATen/native/mps/operations/ConvolutionHeuristics.h)
- [aten/src/ATen/native/mps/operations/Distributions.mm](aten/src/ATen/native/mps/operations/Distributions.mm)
- [aten/src/ATen/native/mps/operations/GroupedMM.mm](aten/src/ATen/native/mps/operations/GroupedMM.mm)
- [aten/src/ATen/native/mps/operations/Indexing.mm](aten/src/ATen/native/mps/operations/Indexing.mm)
- [aten/src/ATen/native/mps/operations/LinearAlgebra.mm](aten/src/ATen/native/mps/operations/LinearAlgebra.mm)
- [aten/src/ATen/native/mps/operations/Quantized.mm](aten/src/ATen/native/mps/operations/Quantized.mm)
- [aten/src/ATen/native/mps/operations/ReduceOps.mm](aten/src/ATen/native/mps/operations/ReduceOps.mm)
- [aten/src/ATen/native/mps/operations/ScatterGather.mm](aten/src/ATen/native/mps/operations/ScatterGather.mm)
- [aten/src/ATen/native/mps/operations/SoftMax.mm](aten/src/ATen/native/mps/operations/SoftMax.mm)
- [aten/src/ATen/native/mps/operations/UnaryKernel.mm](aten/src/ATen/native/mps/operations/UnaryKernel.mm)
- [aten/src/ATen/native/mps/operations/UnaryOps.mm](aten/src/ATen/native/mps/operations/UnaryOps.mm)
- [aten/src/ATen/native/native_functions.yaml](aten/src/ATen/native/native_functions.yaml)
- [aten/src/ATen/native/vulkan/ops/Stack.cpp](aten/src/ATen/native/vulkan/ops/Stack.cpp)
- [c10/metal/common.h](c10/metal/common.h)
- [c10/metal/error.h](c10/metal/error.h)
- [c10/metal/random.h](c10/metal/random.h)
- [test/distributions/test_distributions.py](test/distributions/test_distributions.py)
- [test/functorch/functorch_additional_op_db.py](test/functorch/functorch_additional_op_db.py)
- [test/test_mps.py](test/test_mps.py)
- [test/test_ops_fwd_gradients.py](test/test_ops_fwd_gradients.py)
- [test/test_ops_gradients.py](test/test_ops_gradients.py)
- [torch/_dynamo/polyfills/__init__.py](torch/_dynamo/polyfills/__init__.py)
- [torch/testing/_internal/common_methods_invocations.py](torch/testing/_internal/common_methods_invocations.py)
- [torch/testing/_internal/common_mps.py](torch/testing/_internal/common_mps.py)
- [torch/testing/_internal/opinfo/definitions/_masked.py](torch/testing/_internal/opinfo/definitions/_masked.py)
- [torch/testing/_internal/opinfo/definitions/linalg.py](torch/testing/_internal/opinfo/definitions/linalg.py)

</details>



## Purpose and Scope

This document details the specific implementation of MPS (Metal Performance Shaders) backend operators within PyTorch for Apple Silicon GPUs. It provides in-depth coverage of major operation groups including Linear Algebra, Indexing, Reductions, Scan, Distributions, Attention Mechanisms, Activations, Convolutions, and Unary operations. It explains how Objective-C++ dispatch logic interfaces with Metal Shading Language (MSL) kernel files and how Metal kernels are compiled, cached (via `MetalShaderLibrary` and Pipeline State Objects - PSO), and invoked.

For broader device management and caching allocator details, refer to section 3.3. For operator registration and dispatch, refer to section 3.1.1.

---

## Architecture Overview

The MPS backend utilizes two primary execution paths:

1.  **MPSGraph Path**: Constructs and executes high-level computational graphs using Apple’s `MPSGraph` framework. Execution is managed by `runMPSGraph`, which invokes `executeMPSGraph` on the current `MPSStream` [aten/src/ATen/native/mps/OperationUtils.mm:45-47]().
2.  **Direct Metal Path**: Deploys hand-optimized Metal Shading Language (MSL) kernels through `MetalShaderLibrary`. This path handles performance-critical elementwise ops, custom indexing, reductions, random distributions, and specialized attention/activation kernels [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:73-77]().

### System-to-Code Entity Mapping

The following diagram maps high-level MPS operation groups to their corresponding implementation source files and key C++/Metal code entities:

```mermaid
graph TB
    subgraph "ATen Native Dispatch"
        NF["native_functions.yaml"]
        MPS_KEY["DispatchKey::MPS"]
    end

    subgraph "Objective-C++ Dispatch Layer"
        LinAlg_MM["LinearAlgebra.mm"]
        Reduce_MM["ReduceOps.mm"]
        Index_MM["Indexing.mm"]
        Attn_MM["Attention.mm"]
        Dist_MM["Distributions.mm"]
    end

    subgraph "Metal Kernel Space"
        LinAlg_MSL["LinearAlgebra.metal"]
        Reduce_MSL["ReduceOps.metal"]
        Index_MSL["Indexing.metal"]
        Dist_MSL["Distributions.metal"]
        MetalLib["MetalShaderLibrary::getBundledLibrary()"]
    end

    NF --> MPS_KEY
    MPS_KEY --> LinAlg_MM
    MPS_KEY --> Reduce_MM
    MPS_KEY --> Index_MM
    MPS_KEY --> Attn_MM
    MPS_KEY --> Dist_MM

    LinAlg_MM -- "gemv_kernel_name" --> LinAlg_MSL
    Reduce_MM -- "reduction_out_mps" --> Reduce_MSL
    Index_MM -- "dispatch_index_kernel" --> Index_MSL
    Dist_MM -- "cauchy/normal/exponential" --> Dist_MSL
    MetalLib --> Index_MSL
```

*Note:* `native_functions.yaml` routes operation dispatch through `DispatchKey::MPS`, invoking Objective-C++ files that either construct `MPSGraph` subgraphs or compile/dispatch MSL kernels via `MetalShaderLibrary`.

Sources:
[aten/src/ATen/native/mps/operations/LinearAlgebra.mm:73-184](),
[aten/src/ATen/native/mps/operations/ReduceOps.mm:147-184](),
[aten/src/ATen/native/mps/operations/Indexing.mm:113-149](),
[aten/src/ATen/native/mps/operations/Attention.mm:44-93](),
[aten/src/ATen/native/mps/kernels/Distributions.metal:21-160]()

---

## Linear Algebra and Matrix Operations

Linear algebra operations (such as `matmul`, `addmm`, `bmm`, and vector norms) are implemented via hand-optimized tile-based MSL compute kernels and specialized GEMV/GEMM policies [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:100-184](), [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal:14-203]().

*   **Tile-Based Matmul**: `matmul_inner` and `batched_matmul_inner` utilize threadgroup shared memory tiles (`A_tile` and `B_tile`) of dimension `TILE_DIM` (16) to load and multiply block sub-matrices, improving cache locality [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal:12-103]().
*   **Epilogue Handling**: Kernels like `addmm` combine matrix multiplication results with bias tensors and scaling factors (`alpha_beta`) directly within the compute kernel [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal:145-176]().
*   **Matrix Resolution**: `resolve_matrix` inspects strides and orientation (row-major vs column-major) to configure leading strides (`ld`) for Metal dispatch [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:102-121]().

Sources:
[aten/src/ATen/native/mps/operations/LinearAlgebra.mm:100-184](),
[aten/src/ATen/native/mps/kernels/LinearAlgebra.metal:14-203]()

---

## Attention Mechanisms and Transformers

Scaled Dot-Product Attention (SDPA) and related transformer building blocks are implemented via a combination of `MPSGraph` routines and direct Metal vector/decode kernels (`DecodeAttention.h`) [aten/src/ATen/native/mps/operations/Attention.mm:44-136](), [aten/src/ATen/native/mps/kernels/DecodeAttention.h:1-26]().

*   **Grouped-Query Attention (GQA)**: `sdpa_general_mps` inspects key/value head counts against query heads. If key heads differ from query heads, it validates divisibility and broadcasts key/value tensors using `.repeat_interleave()` [aten/src/ATen/native/mps/operations/Attention.mm:60-70]().
*   **Decode Kernels**: Short-sequence Q decode operations utilize specialized templates like `sdpa_vector` defined in `DecodeAttention.h`, managing threadgroup memory (`outputs`, `max_scores`, `sum_exp_scores`) and SIMD-group reductions (`simd_sum`, `simd_max`) [aten/src/ATen/native/mps/kernels/DecodeAttention.h:10-165]().

```mermaid
graph LR
    subgraph "Host: Attention.mm"
        SDPA_Gen["sdpa_general_mps()"]
        CheckGQA["GQA Head Check & Repeat"]
    end

    subgraph "GPU Kernel: DecodeAttention.h"
        SDPA_Vec["sdpa_vector kernel"]
        SimdRed["SIMD Group Reductions"]
    end

    SDPA_Gen --> CheckGQA
    CheckGQA -- "Cached MPSGraph / Metal Dispatch" --> SDPA_Vec
    SDPA_Vec --> SimdRed
```

Sources:
[aten/src/ATen/native/mps/operations/Attention.mm:44-136](),
[aten/src/ATen/native/mps/kernels/DecodeAttention.h:10-173]()

---

## Indexing and Scatter-Gather Operations

Indexing operations (`index.Tensor_out`, `index_put_impl`, `masked_select`) route through dedicated Objective-C++ handlers in `Indexing.mm` and dispatch 1D/ND Metal indexing kernels [aten/src/ATen/native/mps/operations/Indexing.mm:66-149]().

*   **Index Validation**: `validateInputData` enforces that index tensors do not exceed the 16-index limit and verifies that index dtypes are `int64` [aten/src/ATen/native/mps/operations/Indexing.mm:66-75](), [aten/src/ATen/native/mps/operations/Indexing.mm:126]().
*   **Kernel Dispatch**: `dispatch_index_kernel` retrieves pipeline state objects via `lib.getPipelineStateForFunc(kernel_name)`, sets argument buffers for index addresses, and dispatches compute jobs via `mtl_dispatch1DJob` [aten/src/ATen/native/mps/operations/Indexing.mm:112-141]().
*   **Atomic Accumulation**: `index_put_accumulate` leverages `AtomicType<T>::atomic_add` inside Metal kernels to perform atomic updates, while noting that floating-point atomic adds are non-associative [aten/src/ATen/native/mps/kernels/Indexing.metal:200-235]().

Sources:
[aten/src/ATen/native/mps/operations/Indexing.mm:66-149](),
[aten/src/ATen/native/mps/kernels/Indexing.metal:30-235]()

---

## Reduction and Normalization Operations

Reductions (`sum`, `mean`, `max`, `min`, `prod`, `norm`) combine `MPSGraph` routines with hand-written MSL compute kernels like `norm` in `ReduceOps.metal` [aten/src/ATen/native/mps/operations/ReduceOps.mm:147-184](), [aten/src/ATen/native/mps/kernels/ReduceOps.metal:58-165]().

*   **Axes and Shapes**: `set_axes_and_shapes` computes reduction axes and apparent input/output shapes, flattening dimensions if `num_reduce_dims` is zero [aten/src/ATen/native/mps/operations/ReduceOps.mm:119-145]().
*   **Threadgroup Reductions**: MSL kernels such as `norm` distribute input reduction elements across threads within a threadgroup, perform partial reductions, and execute SIMD-group reductions (`simd_sum`, `simd_max`, `simd_min`) combined with threadgroup barriers [aten/src/ATen/native/mps/kernels/ReduceOps.metal:79-142]().

Sources:
[aten/src/ATen/native/mps/operations/ReduceOps.mm:56-184](),
[aten/src/ATen/native/mps/kernels/ReduceOps.metal:58-165]()

---

## Distribution Operations and Stateless RNG

Random distribution samplers (`cauchy`, `log_normal`, `geometric`, `exponential`, `uniform_dist`, `normal`) are implemented via `Distributions.metal` using parallel Philox-4x32-10 random generation routines [aten/src/ATen/native/mps/kernels/Distributions.metal:21-160]().

*   **Philox-4x32-10 Integration**: Each thread consumes a Philox round (`c10::metal::philox4::rand`) yielding 4 `uint32` values [aten/src/ATen/native/mps/kernels/Distributions.metal:28-30](). This batches 4 samples per thread to eliminate bit-level waste and advances generator offsets by `ceil(N/4)` [aten/src/ATen/native/mps/kernels/Distributions.metal:14-19]().
*   **Box-Muller Transform**: Normal and log-normal distributions transform uniform random pairs into standard normal values using `c10::metal::box_muller_from_philox` [aten/src/ATen/native/mps/kernels/Distributions.metal:55-56]().

Sources:
[aten/src/ATen/native/mps/kernels/Distributions.metal:21-160]()

---

## Activation and Unary Operations

Activation functions and elementwise unary/binary operators are implemented via MSL functors and dispatched using `TensorIterator` helpers [aten/src/ATen/native/mps/operations/ActivationKernel.mm:38-162](), [aten/src/ATen/native/mps/kernels/ActivationKernel.metal:8-140]().

*   **Functor Architecture**: `ActivationKernel.metal` defines struct functors (e.g., `hardshrink_functor`, `softshrink_functor`, `elu_functor`, `softplus_functor`) templated over types like `float`, `half`, and `bfloat16` [aten/src/ATen/native/mps/kernels/ActivationKernel.metal:8-140]().
*   **Registration Macros**: Operations are bound to host dispatch through macros like `REGISTER_UNARY_ALPHA_OP`, `REGISTER_BINARY_ALPHA_OP`, and `REGISTER_UNARY_OP` [aten/src/ATen/native/mps/kernels/ActivationKernel.metal:36-46]().
*   **Graph Fallbacks**: Complex-number activations or advanced ops (such as `log_softmax_backward_mps_out`) construct dedicated `MPSGraph` nodes [aten/src/ATen/native/mps/operations/Activation.mm:28-61](), [aten/src/ATen/native/mps/operations/ActivationKernel.mm:103-124]().

Sources:
[aten/src/ATen/native/mps/operations/ActivationKernel.mm:38-162](),
[aten/src/ATen/native/mps/kernels/ActivationKernel.metal:8-140](),
[aten/src/ATen/native/mps/operations/Activation.mm:28-71]()

---

## Convolution Operations

Convolution operators (`_mps_convolution`, `_mps_convolution_transpose`) are implemented in `Convolution.mm` and leverage `MPSGraphConvolution3DOpDescriptor` for multi-dimensional convolutions [aten/src/ATen/native/mps/operations/Convolution.mm:8-65]().

*   **Layout Management**: The backend handles memory formats such as `MemoryFormat::ChannelsLast3d` and `MemoryFormat::ChannelsLast` [aten/src/ATen/native/mps/operations/Convolution.mm:60-77]().
*   **Weight Layouts**: Supports `DHWIO` vs `OIDHW` weight layouts via `conv3d_dhwio_is_beneficial` heuristics, inserting in-graph weight transpositions when advantageous [aten/src/ATen/native/mps/operations/Convolution.mm:89-94]().
*   **Explicit Tensor Materialization**: `materialize_for_conv` ensures proper tensor stride alignment before passing them to MPSGraph placeholder bindings [aten/src/ATen/native/mps/operations/Convolution.mm:98-109]().

Sources:
[aten/src/ATen/native/mps/operations/Convolution.mm:1-147]()

---

## Metal Kernel Compilation, Caching, and Invocation

The MPS backend manages Metal kernels through a structured library and caching system.

*   **Shader Library**: Kernels are either JIT-compiled or retrieved from a bundled library via `MetalShaderLibrary::getBundledLibrary()` [aten/src/ATen/native/mps/operations/LinearAlgebra.mm:73-77]().
*   **Pipeline State Object (PSO) Caching**: Kernels are fetched via `lib.getPipelineStateForFunc(kernel_name)`, caching compiled PSOs for subsequent dispatches [aten/src/ATen/native/mps/operations/Indexing.mm:115]().
*   **Command Encoding**: Dispatches utilize `MTLComputeEncoder` objects (`mpsStream->commandEncoder()`) to configure pipeline states, bind parameter buffers, and launch execution grids [aten/src/ATen/native/mps/operations/Indexing.mm:116-141]().

Sources:
[aten/src/ATen/native/mps/operations/LinearAlgebra.mm:73-77](),
[aten/src/ATen/native/mps/operations/Indexing.mm:113-141]()

---

## Operation Utilities and Type Mapping

`OperationUtils` provides the translation layer between ATen and the MPS/Metal ecosystem [aten/src/ATen/native/mps/OperationUtils.h:39-82]().

*   **Type Mapping**: `getMPSDataType` maps `ScalarType` to `MPSDataType`, explicitly checking for `Double` and throwing an error since MPS lacks native float64 support [aten/src/ATen/native/mps/OperationUtils.mm:49-72]().
*   **Placeholder System**: The `Placeholder` class manages `MPSGraphTensor` and `MPSGraphTensorData` lifetimes, bridging eager Tensors with graph execution [aten/src/ATen/native/mps/OperationUtils.h:127-152]().

**Type Mapping Reference Table**

| PyTorch ScalarType | MPSDataType | Metal Type String |
| :--- | :--- | :--- |
| `Float` | `MPSDataTypeFloat32` | `"float"` |
| `Half` | `MPSDataTypeFloat16` | `"half"` |
| `BFloat16` | `MPSDataTypeBFloat16` | `"bfloat"` |
| `Long` | `MPSDataTypeInt64` | `"long"` |
| `Bool` | `MPSDataTypeBool` | `"bool"` |
| `ComplexFloat` | `MPSDataTypeComplexFloat32` | `"float2"` |

Sources:
[aten/src/ATen/native/mps/OperationUtils.mm:49-206](),
[aten/src/ATen/native/mps/OperationUtils.h:41-125]()

---

