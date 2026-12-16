<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 5 Conversion Passes · fetched 2026-11-17 -->

# Conversion Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
- [src/Conversion/ONNXToKrnl/Math/Elementwise.cpp](src/Conversion/ONNXToKrnl/Math/Elementwise.cpp)
- [src/Conversion/ONNXToKrnl/Math/Gemm.cpp](src/Conversion/ONNXToKrnl/Math/Gemm.cpp)
- [src/Conversion/ONNXToKrnl/Math/MatMul.cpp](src/Conversion/ONNXToKrnl/Math/MatMul.cpp)
- [src/Conversion/ONNXToKrnl/Math/Reduction.cpp](src/Conversion/ONNXToKrnl/Math/Reduction.cpp)
- [src/Conversion/ONNXToKrnl/Math/Softmax.cpp](src/Conversion/ONNXToKrnl/Math/Softmax.cpp)
- [src/Conversion/ONNXToKrnl/NN/Conv.cpp](src/Conversion/ONNXToKrnl/NN/Conv.cpp)
- [src/Conversion/ONNXToKrnl/NN/Normalization.cpp](src/Conversion/ONNXToKrnl/NN/Normalization.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Concat.cpp](src/Conversion/ONNXToKrnl/Tensor/Concat.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Gather.cpp](src/Conversion/ONNXToKrnl/Tensor/Gather.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Slice.cpp](src/Conversion/ONNXToKrnl/Tensor/Slice.cpp)
- [src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp](src/Conversion/ONNXToKrnl/Tensor/Transpose.cpp)
- [src/Dialect/Krnl/DialectBuilder.cpp](src/Dialect/Krnl/DialectBuilder.cpp)
- [src/Dialect/Krnl/DialectBuilder.hpp](src/Dialect/Krnl/DialectBuilder.hpp)
- [src/Dialect/Krnl/Krnl.td](src/Dialect/Krnl/Krnl.td)
- [src/Dialect/Krnl/KrnlHelper.cpp](src/Dialect/Krnl/KrnlHelper.cpp)
- [src/Dialect/Krnl/KrnlHelper.hpp](src/Dialect/Krnl/KrnlHelper.hpp)
- [src/Dialect/Krnl/KrnlOps.cpp](src/Dialect/Krnl/KrnlOps.cpp)
- [src/Dialect/Krnl/KrnlOps.hpp](src/Dialect/Krnl/KrnlOps.hpp)
- [src/Dialect/Mlir/DialectBuilder.cpp](src/Dialect/Mlir/DialectBuilder.cpp)
- [src/Dialect/Mlir/DialectBuilder.hpp](src/Dialect/Mlir/DialectBuilder.hpp)
- [src/Dialect/Mlir/DialectBuilder.hpp.inc](src/Dialect/Mlir/DialectBuilder.hpp.inc)

</details>



Conversion passes transform high-level ONNX operations into progressively lower-level representations, culminating in executable code. The primary conversion pipeline lowers the ONNX dialect to the loop-based Krnl dialect [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), which is subsequently lowered to LLVM IR. Additionally, alternative lowering paths target experimental representations such as TOSA, StableHLO, and Linalg.

Conversion Pipeline Overview:

```mermaid
flowchart LR
    ONNX["ONNX Dialect"]
    Krnl["Krnl Dialect"]
    LLVM["LLVM Dialect / IR"]
    TOSA["TOSA / StableHLO / Linalg"]
    
    ONNX -->|"ONNXToKrnl Conversion"| Krnl
    Krnl -->|"KrnlToLLVM Conversion"| LLVM
    ONNX -->|"Alternative Lowering"| TOSA
```

Sources: [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), [src/Conversion/ONNXToKrnl/NN/Conv.cpp:22-35]()

---

## 5.1 ONNX to Krnl Conversion

The `ONNXToKrnl` pass translates high-level ONNX operations into explicit loop nests and memory operations expressed in the Krnl dialect. Operations are categorized into mathematical operators (such as element-wise math, matrix multiplication, and reductions), neural network building blocks (such as convolutions, pooling, and normalizations), and tensor manipulations (such as transpose, concatenation, slice, and gather). 

Lowering patterns utilize shape helper classes [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:50-52]() and multi-dialect builders to analyze input dimensions, plan parallel execution [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:37-41](), apply tiling strategies [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:44](), and generate SIMD-vectorized loops where applicable.

For details, see [ONNX to Krnl Conversion](#5.1).

Sources: [src/Conversion/ONNXToKrnl/Math/MatMul.cpp:31-50](), [src/Conversion/ONNXToKrnl/NN/Conv.cpp:22-35]()

---

## 5.2 Krnl Dialect

The Krnl dialect (`krnl`) serves as a bridge between high-level tensor semantics and low-level loop/memory lowering. It provides dedicated abstractions for defining loops (`krnl.define_loops`) [src/Dialect/Krnl/Krnl.td:112-138](), iterating over them (`krnl.iterate`), blocking (`krnl.block`), permuting (`krnl.permute`), unrolling (`krnl.unroll`), and parallelizing. 

It also defines memory management primitives, global constants (`KrnlGlobalOp`), external function calls (`KrnlCallOp`) [src/Dialect/Krnl/Krnl.td:52-110](), specialized matrix multiplication kernels (`krnl.matmul`), and rules for lowering Krnl constructs down to MLIR Affine and standard dialects.

For details, see [Krnl Dialect](#5.2).

Sources: [src/Dialect/Krnl/Krnl.td:31-138](), [src/Dialect/Krnl/KrnlOps.cpp:36-64]()

---

## 5.3 Krnl to LLVM Conversion

The final lowering stage converts Krnl constructs and standard MLIR dialects into LLVM IR. This step handles entry point generation, signature functions required by the runtime environment, constant externalization, emission of runtime API calls, instrumentation hooks, and memory ownership analysis. It prepares the compiled model to be emitted as a shared library (`.so`, `.dylib`, or `.dll`) or object file that can be invoked via the runtime C API.

For details, see [Krnl to LLVM Conversion](#5.3).

Sources: [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:34-112]()

---

## 5.4 Alternative Lowering Targets (TOSA, StableHLO, Linalg)

In addition to the primary Krnl-to-LLVM pipeline, ONNX-MLIR provides experimental and alternative lowering paths that translate ONNX operations into standard intermediate representations such as TOSA (`ONNXToTOSA`), StableHLO (`ONNXToStablehlo`), and Linalg (`ONNXToLinalg`). These conversion paths leverage pattern-matching rewrites to map ONNX operators into portable representations suitable for integration with other MLIR-based compiler ecosystems.

For details, see [Alternative Lowering Targets (TOSA, StableHLO, Linalg)](#5.4).

Sources: [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.cpp:1-50]()

---

