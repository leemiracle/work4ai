<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page byteir-opt Tool · fetched 2026-11-17 -->

# byteir-opt Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/cmake/CMakeLists.txt](compiler/cmake/CMakeLists.txt)
- [compiler/cmake/mhlo.cmake](compiler/cmake/mhlo.cmake)
- [compiler/include/byteir-c/Dialects.h](compiler/include/byteir-c/Dialects.h)
- [compiler/include/byteir/Utils/OpInterfaceUtils.h](compiler/include/byteir/Utils/OpInterfaceUtils.h)
- [compiler/lib/CAPI/Dialects.cpp](compiler/lib/CAPI/Dialects.cpp)
- [compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp](compiler/lib/Dialect/Byre/IR/Serialization/Versioning.cpp)
- [compiler/lib/Utils/OpInterfaceUtils.cpp](compiler/lib/Utils/OpInterfaceUtils.cpp)
- [compiler/python/CMakeLists.txt](compiler/python/CMakeLists.txt)
- [compiler/python/byteir/_mlir_libs/_site_initialize_0.py](compiler/python/byteir/_mlir_libs/_site_initialize_0.py)
- [compiler/python/setup.py](compiler/python/setup.py)
- [compiler/tools/byteir-opt/CMakeLists.txt](compiler/tools/byteir-opt/CMakeLists.txt)
- [compiler/tools/byteir-opt/byteir-opt.cpp](compiler/tools/byteir-opt/byteir-opt.cpp)
- [runtime/cmake/brt_ir.cmake](runtime/cmake/brt_ir.cmake)

</details>



The `byteir-opt` tool is a command-line MLIR optimizer and transformation driver for ByteIR. It serves as the primary interface for applying optimization passes and transformations to MLIR input files, enabling developers to test individual passes, debug transformation pipelines, and inspect intermediate representations during compilation.

This page documents the command-line interface, registered passes, dialect support, and build configuration of `byteir-opt`. For information about using the Python API for compilation, see [Python Bindings](#4.5.1). For details on specific pass implementations, see [Optimization Passes](#4.3) and [Compilation Pipeline](#4.1).

## Tool Overview

`byteir-opt` functions as ByteIR's equivalent to LLVM's `opt` tool and MLIR's `mlir-opt` tool. It loads MLIR files, applies specified passes or pipelines, and outputs the transformed IR. The tool is built on top of MLIR's `MlirOptMain` infrastructure and extends it with ByteIR-specific dialects, passes, and pipelines.

**Architecture of byteir-opt**

```mermaid
graph TB
    Input["Input MLIR File<br/>.mlir"]
    CLI["Command-Line Arguments<br/>--pass-name<br/>--pass-pipeline"]
    
    subgraph "byteir-opt Binary"
        Main["main()<br/>byteir-opt.cpp:109"]
        PassReg["Pass Registration<br/>registerByteIR*Passes()"]
        DialectReg["Dialect Registration<br/>DialectRegistry"]
        PipelineReg["Pipeline Registration<br/>registerAllByteIR*Pipelines()"]
        MlirOptMain["mlir::MlirOptMain<br/>MLIR Infrastructure"]
    end
    
    subgraph "Pass Managers"
        PM["PassManager"]
        PassPipeline["Pass Pipeline<br/>OpPassManager"]
    end
    
    subgraph "Registered Components"
        MLIRPasses["MLIR Passes<br/>registerAllPasses()"]
        MHLOPasses["MHLO Passes<br/>registerAllMhloPasses()"]
        ByteIRPasses["ByteIR Passes<br/>Conversion/Transform/Dialect"]
        ByteIRDialects["ByteIR Dialects<br/>Cat/Ace/Byre/Ccl"]
    end
    
    Output["Output MLIR File<br/>stdout or -o file"]
    
    Input --> MlirOptMain
    CLI --> MlirOptMain
    
    Main --> PassReg
    Main --> DialectReg
    Main --> PipelineReg
    Main --> MlirOptMain
    
    PassReg --> MLIRPasses
    PassReg --> MHLOPasses
    PassReg --> ByteIRPasses
    
    DialectReg --> ByteIRDialects
    
    MlirOptMain --> PM
    PM --> PassPipeline
    PassPipeline --> Output
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:109-164]()

## Command-Line Usage

The basic invocation pattern for `byteir-opt` follows standard MLIR tooling conventions:

```bash
byteir-opt [options] <input-file>
```

### Common Options

| Option | Description |
|--------|-------------|
| `--pass-pipeline='...'` | Specify a textual pass pipeline to execute |
| `--<pass-name>` | Run a specific pass by name |
| `--print-ir-after-all` | Print IR after each pass |
| `--print-ir-before-all` | Print IR before each pass |
| `--mlir-print-op-generic` | Print operations in generic form |
| `-o <file>` | Write output to file (default: stdout) |
| `--verify-diagnostics` | Verify expected diagnostics in input |
| `--split-input-file` | Split input file at `// -----` markers |

### Example Usage

Apply a single pass:
```bash
byteir-opt --canonicalize-ext input.mlir
```

Apply a pipeline:
```bash
byteir-opt --pass-pipeline='builtin.module(func.func(hlo-fusion))' input.mlir
```

Enable diagnostic output:
```bash
byteir-opt --print-ir-after-all --canonicalize-ext input.mlir
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:162-163]()

## Pass Registration

`byteir-opt` registers passes from multiple sources: upstream MLIR, MHLO/StableHLO, and ByteIR-specific implementations. The registration occurs in the `main()` function before invoking `MlirOptMain`.

**Pass Registration Flow**

```mermaid
graph LR
    subgraph "main() Function"
        Start["main()<br/>byteir-opt.cpp:109"]
    end
    
    subgraph "Upstream Passes"
        MLIR["mlir::registerAllPasses()<br/>line 110"]
        MHLO["mhlo::registerAllMhloPasses()<br/>line 111"]
    end
    
    subgraph "ByteIR Conversion Passes"
        Conv["registerByteIRConversionPasses()<br/>line 113"]
    end
    
    subgraph "ByteIR Transform Passes"
        Trans["registerByteIRTransformsPasses()<br/>line 114"]
    end
    
    subgraph "ByteIR Dialect Passes"
        Ace["registerByteIRAcePasses()<br/>line 115"]
        Affine["registerByteIRAffinePasses()<br/>line 116"]
        Byre["registerByteIRByrePasses()<br/>line 117"]
        Ccl["registerByteIRCclPasses()<br/>line 118"]
        GPU["registerByteIRGPUPasses()<br/>line 119"]
        Linalg["registerByteIRLinalgPasses()<br/>line 120"]
        MemRef["registerByteIRMemRefPasses()<br/>line 121"]
        MhloExt["registerByteIRMhloPassesExt()<br/>line 122"]
        SCF["registerByteIRSCFPasses()<br/>line 123"]
        Shape["registerByteIRShapePasses()<br/>line 124"]
        Tensor["registerByteIRTensorPasses()<br/>line 125"]
        Transform["registerByteIRTransformPasses()<br/>line 126"]
        Vector["registerByteIRVectorPasses()<br/>line 127"]
    end
    
    subgraph "Pipelines"
        CommonPipe["registerAllByteIRCommonPipelines()<br/>line 129"]
        GPUPipe["registerAllByteIRGPUPipelines()<br/>line 130"]
        HostPipe["registerAllByteIRHostPipelines()<br/>line 131"]
    end
    
    Start --> MLIR
    Start --> MHLO
    Start --> Conv
    Start --> Trans
    Start --> Ace
    Start --> Affine
    Start --> Byre
    Start --> Ccl
    Start --> GPU
    Start --> Linalg
    Start --> MemRef
    Start --> MhloExt
    Start --> SCF
    Start --> Shape
    Start --> Tensor
    Start --> Transform
    Start --> Vector
    Start --> CommonPipe
    Start --> GPUPipe
    Start --> HostPipe
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:110-132]()

### ByteIR Pass Categories

The following table summarizes the pass registration functions and their corresponding header includes:

| Category | Registration Function | Header Include |
|----------|----------------------|----------------|
| Conversion | `registerByteIRConversionPasses()` | `byteir/Conversion/Passes.h` |
| Transforms | `registerByteIRTransformsPasses()` | `byteir/Transforms/Passes.h` |
| Ace Dialect | `registerByteIRAcePasses()` | `byteir/Dialect/Ace/Passes.h` |
| Affine Dialect | `registerByteIRAffinePasses()` | `byteir/Dialect/Affine/Passes.h` |
| Byre Dialect | `registerByteIRByrePasses()` | `byteir/Dialect/Byre/Passes.h` |
| Ccl Dialect | `registerByteIRCclPasses()` | `byteir/Dialect/Ccl/Passes.h` |
| GPU Dialect | `registerByteIRGPUPasses()` | `byteir/Dialect/GPU/Passes.h` |
| Linalg Extensions | `registerByteIRLinalgPasses()` | `byteir/Dialect/Linalg/Passes.h` |
| MemRef Dialect | `registerByteIRMemRefPasses()` | `byteir/Dialect/MemRef/Passes.h` |
| MHLO Extensions | `registerByteIRMhloPassesExt()` | `byteir/Dialect/mhlo/Passes.h` |
| SCF Dialect | `registerByteIRSCFPasses()` | `byteir/Dialect/SCF/Passes.h` |
| Shape Dialect | `registerByteIRShapePasses()` | `byteir/Dialect/Shape/Passes.h` |
| Tensor Dialect | `registerByteIRTensorPasses()` | `byteir/Dialect/Tensor/Passes.h` |
| Transform Dialect | `registerByteIRTransformPasses()` | `byteir/Dialect/Transform/Passes.h` |
| Vector Dialect | `registerByteIRVectorPasses()` | `byteir/Dialect/Vector/Transforms/Passes.h` |

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:14-43](), [compiler/tools/byteir-opt/byteir-opt.cpp:113-127]()

### Pipeline Registration

ByteIR provides pre-configured pass pipelines for common compilation scenarios:

- **Common Pipelines**: General-purpose optimization pipelines registered by `registerAllByteIRCommonPipelines()`
- **GPU Pipelines**: GPU-specific code generation pipelines registered by `registerAllByteIRGPUPipelines()`
- **Host Pipelines**: CPU host code generation pipelines registered by `registerAllByteIRHostPipelines()`

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:42](), [compiler/tools/byteir-opt/byteir-opt.cpp:129-131]()

## Dialect Registration

`byteir-opt` registers both upstream MLIR dialects and ByteIR-specific dialects through the `DialectRegistry` mechanism.

**Dialect Registration Architecture**

```mermaid
graph TB
    subgraph "Registration Setup"
        Registry["DialectRegistry registry<br/>line 137"]
        RegAllDialects["registerAllDialects(registry)<br/>line 138"]
        RegAllExt["registerAllExtensions(registry)<br/>line 139"]
        RegOpIntf["registerOpInterfaceExtensions(registry)<br/>line 140"]
    end
    
    subgraph "Upstream Dialects"
        UpstreamMLIR["Standard MLIR Dialects<br/>func/arith/tensor/etc"]
        StableHLO["StableHLO Dialect<br/>stablehlo::registerAllDialects<br/>line 143"]
        MHLO["MHLO Dialect<br/>mhlo::MhloDialect<br/>line 149"]
    end
    
    subgraph "ByteIR Dialects"
        Ace["ace::AceDialect<br/>line 144"]
        Byre["byre::ByreDialect<br/>line 145"]
        ByreSerial["byre::serialization::ByreSerialDialect<br/>line 146"]
        Ccl["ccl::CclDialect<br/>line 147"]
        Cat["cat::CatDialect<br/>line 148"]
        Lace["lace::LaceDialect<br/>line 150"]
        Lccl["lccl::LcclDialect<br/>line 151"]
        ShapeExt["shape_ext::ShapeExtDialect<br/>line 152"]
        LinalgExt["linalg_ext::LinalgExtDialect<br/>line 153"]
    end
    
    subgraph "Transform Extensions"
        CclTrans["ccl::registerTransformDialectExtension<br/>line 156"]
        LinalgTrans["linalg_ext::registerTransformDialectExtension<br/>line 157"]
        TransformExt["transform_ext::registerTransformDialectExtension<br/>line 158"]
        TensorTile["tensor_ext::registerTilingInterfaceExternalModels<br/>line 159"]
        GPUTrans["gpu_ext::registerTransformDialectExtension<br/>line 160"]
    end
    
    subgraph "MlirOptMain"
        Main["mlir::MlirOptMain(argc, argv, ..., registry)<br/>line 162-163"]
    end
    
    Registry --> RegAllDialects
    Registry --> RegAllExt
    Registry --> RegOpIntf
    
    RegAllDialects --> UpstreamMLIR
    Registry --> StableHLO
    Registry --> MHLO
    Registry --> Ace
    Registry --> Byre
    Registry --> ByreSerial
    Registry --> Ccl
    Registry --> Cat
    Registry --> Lace
    Registry --> Lccl
    Registry --> ShapeExt
    Registry --> LinalgExt
    
    Registry --> CclTrans
    Registry --> LinalgTrans
    Registry --> TransformExt
    Registry --> TensorTile
    Registry --> GPUTrans
    
    Registry --> Main
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:137-163]()

### ByteIR Dialects

The following ByteIR-specific dialects are registered:

| Dialect | Namespace | Purpose |
|---------|-----------|---------|
| `AceDialect` | `ace::` | ACE (Accelerator Engine) operations |
| `ByreDialect` | `byre::` | ByteIR Runtime executable format |
| `ByreSerialDialect` | `byre::serialization::` | Serialized Byre operations |
| `CclDialect` | `ccl::` | Collective communication operations |
| `CatDialect` | `cat::` | Specialized fused operations (GEMM, Softmax, etc.) |
| `LaceDialect` | `lace::` | Lace-specific operations |
| `LcclDialect` | `lccl::` | Local collective communication operations |
| `ShapeExtDialect` | `shape_ext::` | Shape dialect extensions |
| `LinalgExtDialect` | `linalg_ext::` | Linalg dialect extensions |

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:15-34](), [compiler/tools/byteir-opt/byteir-opt.cpp:144-153]()

### Dialect Extensions and Interfaces

ByteIR registers several dialect extensions that attach additional interfaces to operations:

- **Transform Dialect Extensions**: Enable transform dialect operations for specific dialects
  - `ccl::registerTransformDialectExtension()` - CCL transform operations
  - `linalg_ext::registerTransformDialectExtension()` - Linalg transform operations
  - `transform_ext::registerTransformDialectExtension()` - General transform extensions
  - `gpu_ext::registerTransformDialectExtension()` - GPU transform operations

- **Tiling Interface**: `tensor_ext::registerTilingInterfaceExternalModels()` adds tiling interface support to tensor operations

- **Op Interface Extensions**: `registerOpInterfaceExtensions()` registers custom interface implementations for operations

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:44](), [compiler/tools/byteir-opt/byteir-opt.cpp:156-160](), [compiler/lib/Utils/OpInterfaceUtils.cpp:88-90]()

## Test Passes

When compiled with `BYTEIR_INCLUDE_TESTS` enabled, `byteir-opt` registers additional test passes for development and debugging:

**Test Pass Registration**

```mermaid
graph TB
    CompileFlag["#ifdef BYTEIR_INCLUDE_TESTS<br/>line 89"]
    
    subgraph "Test Pass Registration Function"
        RegTest["registerTestPasses()<br/>line 90-106"]
    end
    
    subgraph "Test Passes"
        Serial["registerTestByreSerialRoundtripPass()<br/>line 91"]
        FuncCall["registerTestConvertFuncToCustomCallPass()<br/>line 92"]
        Insert["registerTestConvertInsertionPass()<br/>line 93"]
        Custom["registerTestCustomConvertPass()<br/>line 94"]
        DType["registerTestDTypeConversionPass()<br/>line 95"]
        Rearrange["registerTestFuncArgRearrangementPass()<br/>line 96"]
        Cluster["registerTestGraphClusteringByDeviceOpNumPass()<br/>line 97"]
        ArgEffect["registerTestPrintArgSideEffectPass()<br/>line 98"]
        Liveness["registerTestPrintLivenessPass()<br/>line 99"]
        UseRange["registerTestPrintUseRangePass()<br/>line 100"]
        SymbolicShape["registerTestPrintSymbolicShapePass()<br/>line 101"]
        ShapeAnalysis["registerTestPrintShapeAnalysisPass()<br/>line 102"]
        ByreInterface["registerTestByreOpInterfacePass()<br/>line 103"]
        Broadcast["registerTestBroadcastDenseElementsAttrPass()<br/>line 104"]
        MergeModules["registerTestMergeTwoModulesPass()<br/>line 105"]
    end
    
    MainFunc["main()<br/>line 109"]
    CallTest["registerTestPasses()<br/>line 134"]
    
    CompileFlag --> RegTest
    RegTest --> Serial
    RegTest --> FuncCall
    RegTest --> Insert
    RegTest --> Custom
    RegTest --> DType
    RegTest --> Rearrange
    RegTest --> Cluster
    RegTest --> ArgEffect
    RegTest --> Liveness
    RegTest --> UseRange
    RegTest --> SymbolicShape
    RegTest --> ShapeAnalysis
    RegTest --> ByreInterface
    RegTest --> Broadcast
    RegTest --> MergeModules
    
    MainFunc --> CallTest
```

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:69-107](), [compiler/tools/byteir-opt/byteir-opt.cpp:133-135]()

### Available Test Passes

| Test Pass | Purpose |
|-----------|---------|
| `TestByreSerialRoundtrip` | Test Byre serialization and deserialization |
| `TestConvertFuncToCustomCall` | Test function-to-custom-call conversion |
| `TestConvertInsertion` | Test insertion point handling in conversions |
| `TestCustomConvert` | Test custom conversion patterns |
| `TestDTypeConversion` | Test data type conversion |
| `TestFuncArgRearrangement` | Test function argument reordering |
| `TestGraphClusteringByDeviceOpNum` | Test device-based graph clustering |
| `TestPrintArgSideEffect` | Print argument side effects for analysis |
| `TestPrintLiveness` | Print liveness analysis information |
| `TestPrintUseRange` | Print use-def range information |
| `TestPrintSymbolicShape` | Print symbolic shape information |
| `TestPrintShapeAnalysis` | Print shape analysis results |
| `TestByreOpInterface` | Test Byre operation interfaces |
| `TestBroadcastDenseElementsAttr` | Test dense element attribute broadcasting |
| `TestMergeTwoModules` | Test module merging functionality |

**Sources:** [compiler/tools/byteir-opt/byteir-opt.cpp:70-86]()

## Build Configuration

The `byteir-opt` tool is built as a standalone executable linked against MLIR, MHLO, and ByteIR libraries.

**Build Dependencies**

```mermaid
graph TB
    subgraph "Source Files"
        SourceCPP["byteir-opt.cpp<br/>tools/byteir-opt/"]
    end
    
    subgraph "Library Dependencies"
        subgraph "MLIR Libraries"
            MLIRCore["MLIR Core<br/>MLIRAnalysis/MLIRIR"]
            MLIRDialects["MLIR Dialects<br/>dialect_libs"]
            MLIRExtensions["MLIR Extensions<br/>extension_libs"]
            MLIRConversions["MLIR Conversions<br/>conversion_libs"]
            MLIROptLib["MLIROptLib<br/>MLIRParser/MLIRPass"]
        end
        
        subgraph "MHLO Libraries"
            MhloDialects["MhloRegisterDialects<br/>line 23"]
            MhloPasses["AllMhloPasses<br/>line 24"]
            StableHLO["StablehloRegister/StablehloOps<br/>line 28-29"]
            Chlo["ChloOps<br/>line 30"]
        end
        
        subgraph "ByteIR Libraries"
            ByteIRDialects["byteir_dialect_libs<br/>line 11"]
            ByteIRPipelines["byteir_pipeline_libs<br/>line 12"]
            ByteIRConversions["byteir_conversion_libs<br/>line 10"]
            ByteIRTransforms["ByteIRTransforms<br/>line 40"]
        end
        
        subgraph "Test Libraries"
            TestLibs["ByteIRTest*<br/>line 2-7"]
        end
    end
    
    subgraph "Executable"
        Binary["byteir-opt<br/>add_executable<br/>line 55"]
    end
    
    SourceCPP --> Binary
    
    MLIRCore --> Binary
    MLIRDialects --> Binary
    MLIRExtensions --> Binary
    MLIRConversions --> Binary
    MLIROptLib --> Binary
    
    MhloDialects --> Binary
    MhloPasses --> Binary
    StableHLO --> Binary
    Chlo --> Binary
    
    ByteIRDialects --> Binary
    ByteIRPipelines --> Binary
    ByteIRConversions --> Binary
    ByteIRTransforms --> Binary
    
    TestLibs -.->|if BYTEIR_INCLUDE_TESTS| Binary
```

**Sources:** [compiler/tools/byteir-opt/CMakeLists.txt:1-62]()

### CMake Configuration

The CMakeLists.txt defines library dependencies categorized as:

**Upstream Dependencies** (lines 13-31):
- Standard MLIR dialects, extensions, and conversions
- MHLO and StableHLO dialects and passes
- LLVM core components (Core, Support, AsmParser)

**ByteIR Dependencies** (lines 10-42):
- Dialect libraries from `BYTEIR_DIALECT_LIBS` property
- Pipeline libraries from `BYTEIR_PIPELINE_LIBS` property  
- Conversion libraries from `BYTEIR_CONVERSION_LIBS` property
- Transform passes from `ByteIRTransforms`

**Test Dependencies** (lines 1-8):
- Conditionally included when `BYTEIR_INCLUDE_TESTS` is enabled
- Test analysis, interface, transformation, and utilities libraries

The final linking (line 59) combines all libraries:
```cmake
target_link_libraries(byteir-opt PRIVATE ${LIBS})
```

**Sources:** [compiler/tools/byteir-opt/CMakeLists.txt:10-59]()

## Integration with Python

While `byteir-opt` is a command-line tool, the same dialect and pass infrastructure is also exposed through Python bindings via the CAPI layer. The C API header [compiler/include/byteir-c/Dialects.h:1-40]() declares functions for registering ByteIR dialects in a Python context:

- `mlirRegister*Dialect()` - Register individual dialects
- `byteirRegisterDialectExtensions()` - Register dialect extensions

These are wrapped in the Python initialization hook [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-18]() which calls:
- `register_cat_dialect()`
- `register_ace_dialect()`
- `register_ccl_dialect()`
- `register_byre_dialect()`
- `register_byre_serial_dialect()`
- `register_dialect_extensions()`
- `register_translation_dialects()`

This ensures that when users import the `byteir` Python module, all dialects and extensions are automatically available for programmatic use.

**Sources:** [compiler/include/byteir-c/Dialects.h:27-33](), [compiler/lib/CAPI/Dialects.cpp:36-53](), [compiler/python/byteir/_mlir_libs/_site_initialize_0.py:1-18]()

---

