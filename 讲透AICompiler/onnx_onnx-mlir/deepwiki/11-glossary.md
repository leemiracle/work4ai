<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [CODING_PRACTICE.md](CODING_PRACTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ConstPropagationPass.md](docs/ConstPropagationPass.md)
- [docs/Dialects/krnl.md](docs/Dialects/krnl.md)
- [docs/Dialects/zhigh.md](docs/Dialects/zhigh.md)
- [docs/Dialects/zlow.md](docs/Dialects/zlow.md)
- [docs/Workflow.md](docs/Workflow.md)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp](src/Conversion/KrnlToAffine/ConvertKrnlToAffine.cpp)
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
- [src/Dialect/ONNX/ONNXOps.hpp](src/Dialect/ONNX/ONNXOps.hpp)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [test/backend/all_test_names.txt](test/backend/all_test_names.txt)
- [utils/install-mlir.sh](utils/install-mlir.sh)
- [utils/mlirAffine2cpp.py](utils/mlirAffine2cpp.py)
- [utils/pre-onnx-mlir.py](utils/pre-onnx-mlir.py)
- [utils/testing/dim_param.py](utils/testing/dim_param.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the `onnx-mlir` repository. It provides technical descriptions, architectural context, and exact code pointers to help developers navigate the compiler pipeline, dialects, runtime structures, and testing utilities.

---

## Core Terms and Definitions

### 1. Canonicalization Pass
A pattern-based optimization phase that simplifies, fuses, and normalizes operations while preserving semantics (e.g., fusing `MatMul` + `Add` into `Gemm`, folding constant subexpressions, and eliminating identity operations).
* **Code Pointers**: `src/Dialect/ONNX/Transforms/`

### 2. Declarative Rule Rewriter (DRR)
An MLIR framework based on TableGen that allows compiler engineers to define transformation and optimization patterns declaratively rather than imperatively in C++.
* **Code Pointers**: `src/Dialect/ONNX/ONNXPatterns.td`

### 3. DisposableElementsAttr
A custom attribute class designed to handle large constant tensor payloads in memory efficiently without triggering heavy duplication during serialization and deserialization.
* **Code Pointers**: `src/Dialect/ONNX/ONNXAttributes.hpp`

### 4. EmissionTargetType
Compiler configuration flags that determine the stage at which the compilation pipeline terminates and what output artifact is emitted (e.g., `--EmitONNXIR`, `--EmitMLIR`, `--EmitLLVMIR`, `--EmitObj`, `--EmitLib`, `--EmitJNI`).
* **Code Pointers**: `README.md` [README.md:100-108]()

### 5. IndexExpr
A unified expression wrapper used throughout the codebase for handling both static and dynamic dimensions, simplifying index arithmetic, and computing loop bounds.
* **Code Pointers**: `src/Dialect/Mlir/IndexExpr.hpp`

### 6. Krnl Dialect (`krnl`)
A lower-level MLIR dialect created by `onnx-mlir` to represent explicit loop nests, memory allocations, prefetching, and kernel invocations (`krnl.define_loops`, `krnl.iterate`, `krnl.call`). It bridges high-level ONNX operations and low-level affine/standard dialects.
* **Code Pointers**: `src/Dialect/Krnl/KrnlOps.cpp` [src/Dialect/Krnl/KrnlOps.cpp:33-42](), `src/Dialect/Krnl/Krnl.td` [src/Dialect/Krnl/Krnl.td:31-45]()

### 7. Lit
The LLVM testing infrastructure (`llvm-lit`) used to execute FileCheck-based test suites verifying shape inference, canonicalization patterns, lowering correctness, and driver behavior.
* **Code Pointers**: `.circleci/config.yml` [__file__:39-61]()

### 8. NNPA (Neural Network Processing Accelerator)
The hardware accelerator integrated into IBM z16 and Telum processors. `onnx-mlir` supports target-specific lowering to exploit NNPA instructions via specialized dialects.
* **Code Pointers**: `README.md` [README.md:25](), `docs/SupportedONNXOps-NNPA.md`

### 9. OMTensor
The core C/C++ neutral runtime data structure representing multi-dimensional arrays, holding pointers to allocated and aligned data buffers, shapes, strides, rank, and data types.
* **Code Pointers**: `src/Runtime/OMTensor.inc` [src/Runtime/OMTensor.inc:72-141](), `include/onnx-mlir/Runtime/OMTensor.h`

### 10. ONNX Dialect (`onnx`)
The primary high-level intermediate representation dialect containing over 400 operations mirroring the ONNX standard specification.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps.hpp` [src/Dialect/ONNX/ONNXOps.hpp:1-36](), `src/Dialect/ONNX/ONNXDialect.hpp`

### 11. OpSet
The version specification level of the ONNX standard supported by the compiler release.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps.hpp` [src/Dialect/ONNX/ONNXOps.hpp:28-32]()

### 12. ShapeHelper / ONNXOpShapeHelper
A hierarchy of C++ helper classes responsible for dynamic shape propagation, dimension analysis, and computing tensor output shapes for ONNX operations prior to code generation.
* **Code Pointers**: `src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp`

### 13. Stickification (Stick / Unstick)
A specialized hardware data layout transformation required by IBM's NNPA accelerator (`zdnn`), where standard row-major multi-dimensional tensors are re-ordered ("stuck") into blocked physical layouts for high-performance matrix operations.
* **Code Pointers**: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`

### 14. ZHigh and ZLow Dialects
IBM Telum accelerator-specific MLIR dialects. `ZHigh` represents high-level NNPA operations operating on `ZTensor` types, while `ZLow` models low-level runtime kernel interfaces and hardware primitives.
* **Code Pointers**: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Concepts to Compiler Code Entities
```mermaid
graph TD
    subgraph NaturalSpace["Natural Language Space"]
        ONNXModel["ONNX Model / Protobuf"]
        LoopDialect["Krnl Loop Nest Dialect"]
        RuntimeTensor["Runtime Tensor Container"]
    end

    subgraph CodeSpace["Code Entity Space"]
        FrontendTransformer["src/Conversion/FrontendDialectTransformer.cpp"]
        KrnlOpsDef["src/Dialect/Krnl/KrnlOps.cpp"]
        OMTensorStruct["struct OMTensor in src/Runtime/OMTensor.inc"]
    end

    ONNXModel --> FrontendTransformer
    LoopDialect --> KrnlOpsDef
    RuntimeTensor --> OMTensorStruct
```
*Sources: `src/Conversion/FrontendDialectTransformer.cpp`, `src/Dialect/Krnl/KrnlOps.cpp`, `src/Runtime/OMTensor.inc` [src/Runtime/OMTensor.inc:72-141]()*

### Diagram 2: Accelerator Concepts to Dialects and Runtime
```mermaid
graph TD
    subgraph AcceleratorDomain["Accelerator Concepts"]
        NNPAHardware["IBM Telum NNPA Hardware"]
        LayoutTransform["Stickification / Layout Padding"]
    end

    subgraph DialectAndRuntimeSpace["Code Implementation Space"]
        ZHighDialect["docs/Dialects/zhigh.md (ZHigh Dialect)"]
        ZLowDialect["docs/Dialects/zlow.md (ZLow Dialect)"]
        ZDNNRuntime["src/Runtime/jni/jniwrapper.c"]
    end

    NNPAHardware --> ZHighDialect
    LayoutTransform --> ZLowDialect
    ZLowDialect --> ZDNNRuntime
```
*Sources: `docs/Dialects/zhigh.md`, `docs/Dialects/zlow.md`, `src/Runtime/jni/jniwrapper.c` [src/Runtime/jni/jniwrapper.c:1-34]*