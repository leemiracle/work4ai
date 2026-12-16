<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 2 ONNX Dialect · fetched 2026-11-17 -->

# ONNX Dialect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Dialects/onnx.md](docs/Dialects/onnx.md)
- [docs/SupportedONNXOps-cpu.md](docs/SupportedONNXOps-cpu.md)
- [src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt](src/Accelerators/NNPA/Dialect/ZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td](src/Accelerators/NNPA/Dialect/ZHigh/ZHigh.td)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps.hpp)
- [src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp](src/Accelerators/NNPA/Dialect/ZHigh/ZHighOps/ShapeHelper.hpp)
- [src/Accelerators/NNPA/Dialect/ZLow/ZLow.td](src/Accelerators/NNPA/Dialect/ZLow/ZLow.td)
- [src/Builder/OpBuildTable.inc](src/Builder/OpBuildTable.inc)
- [src/Conversion/ONNXToKrnl/CMakeLists.txt](src/Conversion/ONNXToKrnl/CMakeLists.txt)
- [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp](src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp)
- [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp](src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp)
- [src/Dialect/ONNX/AdditionalONNXOps.td](src/Dialect/ONNX/AdditionalONNXOps.td)
- [src/Dialect/ONNX/CMakeLists.txt](src/Dialect/ONNX/CMakeLists.txt)
- [src/Dialect/ONNX/ONNX.td](src/Dialect/ONNX/ONNX.td)
- [src/Dialect/ONNX/ONNXOps.cpp](src/Dialect/ONNX/ONNXOps.cpp)
- [src/Dialect/ONNX/ONNXOps.td.inc](src/Dialect/ONNX/ONNXOps.td.inc)
- [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp](src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp)
- [src/Dialect/ONNX/ONNXUnsupportedOps.hpp](src/Dialect/ONNX/ONNXUnsupportedOps.hpp)
- [test/backend/inference_backend.py](test/backend/inference_backend.py)
- [test/backend/test.py](test/backend/test.py)
- [test/mlir/onnx/invalid.mlir](test/mlir/onnx/invalid.mlir)
- [test/mlir/onnx/onnx_shape_inference.mlir](test/mlir/onnx/onnx_shape_inference.mlir)
- [utils/gen_onnx_mlir.py](utils/gen_onnx_mlir.py)

</details>



The ONNX Dialect is the core intermediate representation in ONNX-MLIR, containing 400+ operations that directly mirror the ONNX standard [utils/gen_onnx_mlir.py:1-298](). It serves as the primary abstraction layer after importing ONNX models and before lowering to executable code [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32](). All ONNX operations are represented in this dialect with full type information, shape inference capabilities, and optimization support [src/Dialect/ONNX/ONNXOps.td.inc:1-46]().

For information about importing ONNX models into this dialect, see [ONNX Model Import](#3.1). For details on optimization passes that transform ONNX operations, see [Optimization Passes](#4).

Sources: [utils/gen_onnx_mlir.py:1-298](), [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46]()

## Role in Compilation Pipeline

```mermaid
graph TB
    IMPORT["FrontendDialectTransformer"]
    ONNX["ONNXDialect"]
    SHAPE_INF["ShapeInferencePass"]
    CANON["CanonicalizationPass"]
    LOWER["ONNXToKrnlConversion"]
    KRNL["KrnlDialect"]
    
    IMPORT --> ONNX
    ONNX --> SHAPE_INF
    SHAPE_INF --> CANON
    CANON --> LOWER
    LOWER --> KRNL
```

Sources: [src/Conversion/ONNXToKrnl/ConvertONNXToKrnl.cpp:1-32]()

## 2.1. Operation Generation

ONNX operations are automatically generated from the ONNX specification using a Python-based code generation script (`utils/gen_onnx_mlir.py`) and MLIR TableGen definitions (`src/Dialect/ONNX/ONNXOps.td.inc`) [utils/gen_onnx_mlir.py:1-70](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46](). The script maintains a `version_dict` tracking which opset version is implemented for each operation, generating appropriate TableGen records.

For detailed information on how operations are generated from TableGen definitions, the code generation pipeline, and operation versioning, see [Operation Generation](#2.1).

Sources: [utils/gen_onnx_mlir.py:1-239](), [src/Dialect/ONNX/ONNXOps.td.inc:1-46]()

## 2.2. Shape Inference and Helpers

Every ONNX operation implements shape inference interfaces (`ShapeInferenceOpInterface` and `ShapeHelperOpInterface`) [src/Dialect/ONNX/ONNXOps.td.inc:7-46](). Shape computation is driven by the `ONNXOpShapeHelper` class hierarchy and utilizes the `IndexExpr` system to unify static and dynamic dimension handling [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp:1-54](), [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:35-52]().

For details on the shape inference system, `ONNXOpShapeHelper` classes, `IndexExpr` for symbolic shapes, and how dynamic dimensions are handled, see [Shape Inference and Helpers](#2.2).

Sources: [src/Dialect/ONNX/ONNXOps.td.inc:7-46](), [src/Dialect/ONNX/ONNXOps/ShapeHelper.hpp:1-54](), [src/Conversion/ONNXToKrnl/ONNXToKrnlCommon.hpp:35-52]()

## 2.3. Type System and Broadcasting

The ONNX dialect supports the complete ONNX type system including tensors, sequences, and optionals, mapping them into MLIR types [src/Dialect/ONNX/ONNXOps.cpp:38-68](). Internal attributes like `ElementsAttr` and `DisposableElementsAttr` manage memory for constants, while broadcasting helpers implement NumPy-style broadcasting rules for binary operations [src/Dialect/ONNX/ONNXOps.cpp:18-93](), [src/Dialect/ONNX/ONNXOps.td.inc:106-138]().

For detailed documentation on the ONNX type system, attributes, type conversions to MLIR types, and broadcasting semantics, see [Type System and Broadcasting](#2.3).

Sources: [src/Dialect/ONNX/ONNXOps.cpp:18-93](), [src/Dialect/ONNX/ONNXOps.td.inc:106-138]()

---

