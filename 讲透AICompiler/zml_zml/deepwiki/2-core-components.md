<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 2 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zml/meta.zig](zml/meta.zig)
- [zml/nn.zig](zml/nn.zig)
- [zml/ops.zig](zml/ops.zig)
- [zml/quantization.zig](zml/quantization.zig)
- [zml/shape.zig](zml/shape.zig)
- [zml/tensor.zig](zml/tensor.zig)
- [zml/testing.zig](zml/testing.zig)

</details>



This page provides an overview of the fundamental building blocks that make up ZML's architecture. These components form the foundation for representing tensors, executing neural network layers, compiling code via MLIR, managing shapes, and applying advanced quantization schemes.

For detailed information, refer to the child pages linked throughout this document.

## Tensor System

The `Tensor` struct defined in `zml/tensor.zig` is the cornerstone of ZML's computation abstraction. Tensors represent nodes in a computation graph during compilation rather than immediate concrete memory buffers. 

A `Tensor` encapsulates:
*   `id`: A unique identifier (`Tensor.Id`) generated via atomic increments [zml/tensor.zig:26-42]().
*   `_shape`: Comprehensive metadata wrapping a `Shape` instance [zml/tensor.zig:31]().
*   `_value`: An optional pointer to an `mlir.Value` representing the tensor within the MLIR IR [zml/tensor.zig:32]().

Operations on tensors allow shape inspection (`shape`, `dtype`, `rank`, `count`, `byteSize`) [zml/tensor.zig:53-75](), axis tagging, and sharding specification through methods like `withPartitioning` [zml/tensor.zig:156-187]().

For details, see [Tensor System](#2.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TensorAbstraction[""Tensor Abstraction""]
        ShapeMetadata[""Shape and Dtype Metadata""]
    end
    
    subgraph "Code Entity Space"
        TensorStruct[""Tensor struct<br/>zml/tensor.zig:25""]
        InitFn[""Tensor.init / fromShape<br/>zml/tensor.zig:36-44""]
        ResultFn[""Tensor._result / fromMlirValue<br/>zml/tensor.zig:80-97""]
        ShapeObj[""Shape struct<br/>zml/shape.zig:13""]
    end
    
    TensorAbstraction --> TensorStruct
    TensorStruct --> InitFn
    TensorStruct --> ResultFn
    TensorStruct --> ShapeObj
    ShapeMetadata --> ShapeObj
```
Sources: [zml/tensor.zig:25-112](), [zml/shape.zig:13-162]()

## Neural Network Layers

The neural network subsystem in `zml/nn.zig` defines common building blocks such as `Linear`, token embeddings, normalization layers, and attention mechanisms. Layers are typically implemented as structs that hold weights and biases as `Tensor` instances and provide a `forward` method [zml/nn.zig:20-73]().

For example, the `Linear` layer supports standard matrix multiplication with bias addition, as well as specialized quantized forward passes (`forwardQuantized` and `scaledDot`) which interface directly with hardware-accelerated instructions [zml/nn.zig:46-72]().

For details, see [Neural Network Layers](#2.2).

Sources: [zml/nn.zig:20-73]()

## Compilation System

ZML's compilation system translates high-level Zig tensor operations into optimized executables using MLIR and PJRT. The compilation context traces operations, builds MLIR blocks, and applies transformations via stable dialects (such as StableHLO and Shardy/GSPMD partitioners).

Functions are compiled using compiler entry points that capture typed arguments, lower them into MLIR IR modules, and compile them down to backend-specific executables (`zml.Exe`).

For details, see [Compilation System](#2.3).

Sources: [zml/tensor.zig:156-187](), [zml/ops.zig:25-174]()

## Operations and Control Flow

ZML provides a comprehensive suite of mathematical operations, reductions, and multi-device collectives in `zml/ops.zig`. 

For instance, `zml.ops.allReduce` handles distributed reduction across multiple compute replicas by building a custom reduction block and emitting a StableHLO collective operation [zml/ops.zig:25-174](). Control flow primitives (such as conditional execution and loops) and custom FFI integrations are managed through similar MLIR-lowering mechanisms.

For details, see [Operations and Control Flow](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        DistributedReduction[""Distributed All-Reduce Operation""]
        CustomReductionLogic[""Reducer Block Logic""]
    end
    
    subgraph "Code Entity Space"
        AllReduceFn[""zml.ops.allReduce<br/>zml/ops.zig:25""]
        StablehloAllReduce[""dialects.stablehlo.allReduce<br/>zml/ops.zig:143""]
        ReducerBlock[""MLIR Block for Reducer<br/>zml/ops.zig:87""]
    end
    
    DistributedReduction --> AllReduceFn
    AllReduceFn --> ReducerBlock
    AllReduceFn --> StablehloAllReduce
    CustomReductionLogic --> ReducerBlock
```
Sources: [zml/ops.zig:25-174]()

## Shape System and Metadata

The shape system (`zml/shape.zig`) manages tensor dimensions, ranks, data types, and semantic axis tags (`Shape.Tag`) [zml/shape.zig:13-155](). It enables compile-time safety and automatic broadcasting during tracing.

Additionally, `zml/meta.zig` provides metaprogramming utilities like `MapType`, which enables recursive type transformation (e.g., mapping model structures from `Tensor` to `Buffer` definitions during compilation stages) [zml/meta.zig:9-110]().

For details, see [Shape System and Metadata](#2.5).

Sources: [zml/shape.zig:13-162](), [zml/meta.zig:9-110]()

## Quantization

ZML includes a quantization framework (`zml/quantization.zig`) supporting advanced low-precision schemes such as `nvfp4`, `mxfp4`, `mxfp8`, and block-scaled FP8 variants (`fp8_block32`, `fp8_block128`) [zml/quantization.zig:15-106](). 

The `Quantization` struct tracks weight scaling factors and global scales, while helper functions like `quantizeInput` prepare activation tensors for mixed-precision hardware kernels like `scaledDot` [zml/quantization.zig:15-136]().

For details, see [Quantization](#2.6).

Sources: [zml/quantization.zig:15-136](), [zml/nn.zig:64-72]()

---

