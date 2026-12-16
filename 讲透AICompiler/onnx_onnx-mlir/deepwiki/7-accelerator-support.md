<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 7 Accelerator Support · fetched 2026-11-17 -->

# Accelerator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Accelerators/Accelerator.cpp](src/Accelerators/Accelerator.cpp)
- [src/Accelerators/Accelerator.hpp](src/Accelerators/Accelerator.hpp)
- [src/Accelerators/CMakeLists.txt](src/Accelerators/CMakeLists.txt)
- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.cpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp](src/Accelerators/NNPA/Compiler/NNPACompilerOptions.hpp)
- [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp](src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt](src/Accelerators/NNPA/Conversion/ONNXToZHigh/CMakeLists.txt)
- [src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp](src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp)
- [src/Accelerators/NNPA/NNPAAccelerator.cpp](src/Accelerators/NNPA/NNPAAccelerator.cpp)
- [src/Accelerators/NNPA/NNPAAccelerator.hpp](src/Accelerators/NNPA/NNPAAccelerator.hpp)
- [src/Accelerators/NNPA/Pass/NNPAPasses.hpp](src/Accelerators/NNPA/Pass/NNPAPasses.hpp)
- [src/Compiler/CMakeLists.txt](src/Compiler/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/CMakeLists.txt](src/Tools/onnx-mlir-opt/CMakeLists.txt)
- [src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp](src/Tools/onnx-mlir-opt/onnx-mlir-opt.cpp)
- [src/Tools/onnx-mlir-reduce/CMakeLists.txt](src/Tools/onnx-mlir-reduce/CMakeLists.txt)
- [src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp](src/Tools/onnx-mlir-reduce/onnx-mlir-reduce.cpp)
- [src/onnx-mlir.cpp](src/onnx-mlir.cpp)
- [test/mlir/driver/compile_phases.mlir](test/mlir/driver/compile_phases.mlir)
- [test/mlir/driver/static_quantization.mlir](test/mlir/driver/static_quantization.mlir)

</details>



This document describes the accelerator plugin architecture in ONNX-MLIR, which enables specialized hardware accelerators to integrate into the compilation pipeline. The architecture provides a clean abstraction layer for accelerators to register custom dialects, optimization passes, and code generation strategies while maintaining compatibility with the standard ONNX-MLIR compilation flow.

Sources: [src/Accelerators/Accelerator.hpp:62-170](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:1-50]()

## Accelerator Plugin Architecture

The accelerator system is built around a plugin architecture where each accelerator implementation extends the `Accelerator` base class and registers itself with the compiler (`[src/Accelerators/Accelerator.hpp:62-170]()`). This design allows multiple accelerator types to coexist and enables clean separation between core compiler functionality and accelerator-specific code.

```mermaid
graph TB
    subgraph "Accelerator Interface"
        BASE["Accelerator<br/>base class"]
        FACTORY["createNNPA()<br/>factory"]
    end
    
    subgraph "NNPA Implementation"
        SINGLETON["NNPAAccelerator<br/>singleton"]
        INSTANCE["getInstance()"]
        VERSION["getVersionNumber()"]
    end
    
    subgraph "Registration Points"
        REG_DIAL["registerDialects()<br/>ZHigh/ZLow"]
        REG_PASS["registerPasses()<br/>DevicePlacement"]
        CONFIG["configurePasses()<br/>configurePassesNNPA()"]
    end
    
    subgraph "Integration Hooks"
        ADD_PASSES["addPasses()<br/>addPassesNNPA()"]
        CONV_TARGET["conversionTargetONNXToKrnl()"]
        REWRITE["rewritePatternONNXToKrnl()"]
        TYPE_CONV["convertTensorTypeToMemRefType()"]
    end
    
    FACTORY --> SINGLETON
    SINGLETON --> INSTANCE
    SINGLETON --> VERSION
    
    SINGLETON --> REG_DIAL
    SINGLETON --> REG_PASS
    SINGLETON --> CONFIG
    
    SINGLETON --> ADD_PASSES
    SINGLETON --> CONV_TARGET
    SINGLETON --> REWRITE
    SINGLETON --> TYPE_CONV
```

**Accelerator Lifecycle and Hook Points**

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:46-189](), [src/Accelerators/Accelerator.hpp:62-170]()

---

## 7.1. NNPA Accelerator Overview

The reference implementation of this architecture supports the IBM Telum Neural Network Processing Assist (NNPA) accelerator (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:11-32]()`). The NNPA accelerator architecture detects hardware generation levels (such as M14/z16 or M15/z16+) to configure saturation handling, hardware features, and runtime library dependencies (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:51-92]`, [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:53-58]() ).

For detailed information about the NNPA accelerator architecture, compiler options, and the compilation pipeline, see [NNPA Accelerator Overview](#7.1).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:11-92](), [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:51-109]()

---

## 7.2. ZHigh and ZLow Dialects

To represent workloads at different abstraction levels, the NNPA integration introduces two custom MLIR dialects: **ZHigh** for high-level machine learning operations and **ZLow** for low-level hardware instructions (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:111-115]()`). These dialects use specialized `ZTensor` and `ZMemRef` types with layout attributes (such as stickified formats) to manage data transformations (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:184-189]`).

For detailed documentation on the ZHigh and ZLow dialects, layout attributes, stick/unstick data transformations, and quantization support, see [ZHigh and ZLow Dialects](#7.2).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:111-115](), [src/Accelerators/NNPA/NNPAAccelerator.cpp:170-189]()

---

## 7.3. Device Placement and Optimization

Optimizing workloads for NNPA requires determining whether operations execute on the CPU or the accelerator (`[src/Accelerators/NNPA/Conversion/ONNXToZHigh/DevicePlacement.cpp:5-25]()`). The compiler provides heuristic-based device placement passes, cost models, quantization selection passes, and layout propagation optimizations (`[src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-168]`, [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:25-99]() ).

For details on device placement heuristics, quantization selection, and NNPA-specific optimizations like stick/unstick fusion, see [Device Placement and Optimization](#7.3).

Sources: [src/Accelerators/NNPA/Compiler/NNPACompilerUtils.cpp:111-168](), [src/Accelerators/NNPA/Pass/NNPAPasses.hpp:25-99]()

---

## 7.4. NNPA Runtime (`zdnnx`)

The runtime layer bridges generated compiled artifacts with the underlying IBM `zdnn` library (`[src/Accelerators/NNPA/NNPAAccelerator.cpp:61-82]()`). It manages operation wrappers, memory initialization, stickification helpers, and sequential or OpenMP-split execution modes.

For documentation on the NNPA runtime layer, operation wrappers, and `OMRuntimeNNPA` initialization, see [NNPA Runtime (zdnnx)](#7.4).

Sources: [src/Accelerators/NNPA/NNPAAccelerator.cpp:61-82]()

---

