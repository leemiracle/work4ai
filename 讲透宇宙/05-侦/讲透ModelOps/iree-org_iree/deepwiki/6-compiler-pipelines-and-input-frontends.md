<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 6 Compiler Pipelines and Input Frontends · fetched 2026-11-28 -->

# Compiler Pipelines and Input Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp](compiler/plugins/input/StableHLO/Conversion/ConvertCollectives.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeControlFlow.cpp)
- [compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp](compiler/plugins/input/StableHLO/Conversion/LegalizeShapeComputations.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Passes.h](compiler/plugins/input/StableHLO/Conversion/Passes.h)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel](compiler/plugins/input/StableHLO/Conversion/Preprocessing/BUILD.bazel)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt](compiler/plugins/input/StableHLO/Conversion/Preprocessing/CMakeLists.txt)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/DotGeneralToDot.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/GatherToTorchIndexSelect.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/StableHLOToStableHLO.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp](compiler/plugins/input/StableHLO/Conversion/Preprocessing/UnfuseBatchNorm.cpp)
- [compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir](compiler/plugins/input/StableHLO/Conversion/Preprocessing/test/stablehlo_to_stablehlo.mlir)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToIREEInputDialects.cpp)
- [compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp](compiler/plugins/input/StableHLO/Conversion/StableHLOToLinalgExt.cpp)
- [compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir](compiler/plugins/input/StableHLO/Conversion/test/stablehlo_to_linalg_ext.mlir)
- [compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp](compiler/plugins/input/TOSA/InputConversion/Converti48Toi64.cpp)
- [compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp](compiler/plugins/input/TOSA/InputConversion/StripSignedness.cpp)
- [compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp](compiler/plugins/input/TOSA/InputConversion/TosaToLinalgExt.cpp)
- [compiler/plugins/input/TOSA/PluginRegistration.cpp](compiler/plugins/input/TOSA/PluginRegistration.cpp)
- [compiler/plugins/input/Torch/CMakeLists.txt](compiler/plugins/input/Torch/CMakeLists.txt)
- [compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp](compiler/plugins/input/Torch/InputConversion/BindSymbolicShapes.cpp)
- [compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp](compiler/plugins/input/Torch/InputConversion/ConvertTorchUnstructuredToLinalgExt.cpp)
- [compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir](compiler/plugins/input/Torch/InputConversion/test/bind_symbolic_shapes.mlir)
- [compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir](compiler/plugins/input/Torch/InputConversion/test/unstructured_linalg_ext.mlir)
- [compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir-dialects/CMakeLists.txt)
- [compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt](compiler/plugins/input/Torch/torch-mlir/CMakeLists.txt)
- [compiler/plugins/iree_compiler_plugin.cmake](compiler/plugins/iree_compiler_plugin.cmake)
- [compiler/plugins/target/Local/BUILD.bazel](compiler/plugins/target/Local/BUILD.bazel)
- [compiler/plugins/target/Local/CMakeLists.txt](compiler/plugins/target/Local/CMakeLists.txt)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/RewriteFft.cpp)
- [compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir](compiler/src/iree/compiler/Dialect/Util/Transforms/test/integer_divisibility.mlir)
- [compiler/src/iree/compiler/Pipelines/BUILD.bazel](compiler/src/iree/compiler/Pipelines/BUILD.bazel)
- [compiler/src/iree/compiler/Pipelines/CMakeLists.txt](compiler/src/iree/compiler/Pipelines/CMakeLists.txt)
- [compiler/src/iree/compiler/Pipelines/Options.cpp](compiler/src/iree/compiler/Pipelines/Options.cpp)
- [compiler/src/iree/compiler/Pipelines/Options.h](compiler/src/iree/compiler/Pipelines/Options.h)
- [compiler/src/iree/compiler/Pipelines/Pipelines.cpp](compiler/src/iree/compiler/Pipelines/Pipelines.cpp)
- [compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel](compiler/src/iree/compiler/PluginAPI/Config/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp](compiler/src/iree/compiler/Preprocessing/Common/MakeSingleDispatchForFunction.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.h](compiler/src/iree/compiler/Preprocessing/Common/Passes.h)
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.td](compiler/src/iree/compiler/Preprocessing/Common/Passes.td)
- [compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp](compiler/src/iree/compiler/Preprocessing/Common/TransposeMatmul.cpp)
- [compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel](compiler/src/iree/compiler/Preprocessing/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Preprocessing/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/attr_based_pipeline.mlir)
- [compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir](compiler/src/iree/compiler/Preprocessing/Common/test/transpose_matmul.mlir)
- [compiler/src/iree/compiler/Preprocessing/Passes.cpp](compiler/src/iree/compiler/Preprocessing/Passes.cpp)
- [compiler/src/iree/compiler/Tools/BUILD.bazel](compiler/src/iree/compiler/Tools/BUILD.bazel)
- [compiler/src/iree/compiler/Tools/CMakeLists.txt](compiler/src/iree/compiler/Tools/CMakeLists.txt)
- [compiler/src/iree/compiler/Tools/init_compiler_modules.h](compiler/src/iree/compiler/Tools/init_compiler_modules.h)
- [compiler/src/iree/compiler/Tools/init_dialects.h](compiler/src/iree/compiler/Tools/init_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_dialects.h](compiler/src/iree/compiler/Tools/init_iree_dialects.h)
- [compiler/src/iree/compiler/Tools/init_iree_passes.h](compiler/src/iree/compiler/Tools/init_iree_passes.h)
- [compiler/src/iree/compiler/Tools/init_llvmir_translations.h](compiler/src/iree/compiler/Tools/init_llvmir_translations.h)
- [compiler/src/iree/compiler/Tools/init_mlir_dialects.h](compiler/src/iree/compiler/Tools/init_mlir_dialects.h)
- [compiler/src/iree/compiler/Tools/init_mlir_passes.h](compiler/src/iree/compiler/Tools/init_mlir_passes.h)
- [compiler/src/iree/compiler/Tools/init_passes.h](compiler/src/iree/compiler/Tools/init_passes.h)

</details>



The IREE compiler is designed as a staged compilation pipeline that transforms high-level machine learning models, represented in various input dialects, into efficient, executable artifacts for a wide range of hardware backends. The pipeline spans input conversion, global optimizations, dispatch region formation, and lowering to the Hardware Abstraction Layer (HAL) dialect, which is then compiled to device-specific executables.

This page provides a high-level overview of this compiler pipeline flow and the key input frontends, connecting the beginning stages of model ingestion through to final executable emission. For detailed descriptions of each stage and their individual passes, please refer to the child pages listed below.

## High-Level Compilation Flow

The overall compilation flow is orchestrated primarily in the file `Pipelines.cpp`, which coordinates phases in sequence:

- **Input Frontends:** Conversion of input dialects like StableHLO, Torch (tm_tensor), and TOSA into IREE’s internal dialects.
- **ABI Wrapping:** Generation of runtime ABI wrappers around entry points.
- **Global Optimization:** Program-wide optimizations including constant expression hoisting and transpose propagation.
- **Dispatch Creation:** Partitioning optimized IR into dispatch regions representing kernels.
- **HAL Lowering and Executable Compilation:** Lowering dispatch regions to the HAL dialect and compiling HAL executables into hardware-specific binaries.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Input Source Dialects"
        SHLO["StableHLO"]
        TOSA["TOSA"]
        TORCH["Torch (tm_tensor)"]
    end

    subgraph "IREE Compiler Pipeline (compiler/src/iree/compiler/Pipelines/Pipelines.cpp)"
        InputConv["InputConversion::buildCommonInputConversionPassPipeline"]
        ABIWrap["IREE::ABI::buildTransformPassPipeline"]
        GlobalOpt["GlobalOptimization::buildGlobalOptimizationPassPipeline"]
        DispatchCreate["DispatchCreation::buildDispatchCreationPassPipeline"]
        HALLower["IREE::HAL::buildHALTransformPassPipeline"]
    end

    subgraph "Executable Artifacts"
        VMBytecode["VM Bytecode (.vmfb)"]
    end

    SHLO --> InputConv
    TOSA --> InputConv
    TORCH --> InputConv

    InputConv --> ABIWrap
    ABIWrap --> GlobalOpt
    GlobalOpt --> DispatchCreate
    DispatchCreate --> HALLower
    HALLower --> VMBytecode

    style InputConv stroke-dasharray: 5 5
    style GlobalOpt stroke-dasharray: 5 5
```

*Note:* Dashed edges indicate that the pass pipelines at these stages have configurable or optional paths.

**Sources:** [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:77-180]()

## Input Frontends and Legalization

IREE's input system supports multiple MLIR dialects as frontends. These frontends ingest models from popular ML frameworks and convert them to the internal IREE dialects for subsequent compiler processing.

- **Supported Dialects:** StableHLO, TOSA, and Torch input dialects (including `tm_tensor`) are supported either statically or via plugins.
- **InputDialectOptions:** This struct contains the command-line options and flags controlling which input dialect pipeline to activate. It supports `"none"`, `"auto"` (auto-detect), and plugin variants.
- **Type Demotion and Promotion:** Early passes can demote types such as `i64` to `i32`, `f64` to `f32`, or promote `f16`/`bf16` to `f32` before major optimization phases to improve compatibility and efficiency on targets.

Input conversion is primarily driven by calls such as `InputConversion::createAutoInputConversionPipelinePass` for auto-detect scenarios or plugin-specific extensions.

**Sources:** [compiler/src/iree/compiler/Pipelines/Options.cpp:73-127](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:92-142]()

## Global Optimization and Preprocessing

Before partitioning into dispatches, the compiler applies global optimization passes to simplify and optimize tensor computations across the entire module.

- **Preprocessing Passes:** Include various transforms such as padding for hardware intrinsics, convolution layout conversions, folding transpose operations, and converting certain ops into more efficient forms.
- **Optimization Pipeline:** Implements passes for constant expression hoisting (moving latent constants into globals), transpose propagation for efficient layout transformations, numeric precision reductions, aggressive simplifications, and fusion opportunities.
- **Materialize Homogeneous Encodings:** When targeting a single device, logical tensor encodings are converted into concrete physical layouts for hardware efficiency.

The preprocessing pipeline can be customized via options, supporting textual pipeline specifications, Transform dialect specs, or PDL pattern files.

For in-depth coverage, see the child page [Global Optimization and Preprocessing](#6.1).

**Sources:** [compiler/src/iree/compiler/Preprocessing/Passes.cpp:97-115](), [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:11-175]()

## Dispatch Creation and Flow-to-Stream Lowering

Following global optimizations, IREE breaks down the model into dispatch regions:

- **Flow Dialect:** Represents dispatch regions as dataflow graphs with tensor transfer semantics.
- **Stream Dialect:** Extends Flow by introducing explicit asynchronous control and resource management, supporting overlapped execution and scheduling constraints.
- **Single Dispatch:** For simple or testing scenarios, entire functions can be wrapped into a single dispatch to simplify execution.

This stage is crucial for mapping the computation onto the runtime execution model and preparing it for device lowering.

**Sources:** [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:111-112](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:140-172]()

## HAL Lowering and Executable Compilation

The final lowering stage converts the Stream IR into the Hardware Abstraction Layer (HAL) dialect, which abstracts over diverse hardware targets.

- **Materialize Interfaces:** Defines the ABI between generated dispatches and the runtime.
- **Target Backends:** Include specialized pipelines and plugins for GPU (e.g., ROCm, CUDA), CPU (LLVM CPU), and other accelerators.
- **Executable Generation:** Translates HAL executables into physical binaries like PTX (CUDA), SPIR-V (Vulkan), or LLVM object files, packaged into VM bytecode archives.

For detailed information, see the child page [HAL Executable Compilation and Target Plugins](#6.2).

**Sources:** [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:26-38]()

## Compiler CLI Tools

IREE ships with a set of command-line tools that implement or interact with the compiler pipeline:

- **`iree-compile`:** The primary tool driving the multiple pipeline phases from input to executable output.
- **`iree-opt`:** A utility to run individual or combined MLIR passes for testing and debugging.
- **Other Utilities:** Including module dumping, checking, benchmarking, and runtime wrappers.

The `iree-compile` tool links closely to the global pipeline options and the internal compilation driver.

For more details, see the child page [Compiler CLI Tools](#6.4).

### CLI to Pipeline Mapping Diagram

```mermaid
graph LR
    subgraph "CLI Layer"
        IREECompile["iree-compile"]
        GlobalOpts["GlobalPipelineOptions"]
    end

    subgraph "Driver and Option Binding"
        CompilerDriver["CompilerDriver.cpp"]
        OptionsBinder["OptionsBinder"]
    end

    subgraph "Pipeline Construction"
        PipelineMain["buildIREEPrecompileTransformPassPipeline"]
        GlobalOptimizationPipe["buildGlobalOptimizationPassPipeline"]
    end

    IREECompile --> CompilerDriver
    GlobalOpts --> OptionsBinder
    OptionsBinder --> CompilerDriver
    CompilerDriver --> PipelineMain
    PipelineMain --> GlobalOptimizationPipe
```

**Sources:** [compiler/src/iree/compiler/Pipelines/Options.cpp:22-56](), [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:77-87]()

---

This high-level overview should complement the detailed descriptions of individual compiler stages and passes. Refer to the following child pages for comprehensive insights:

- [Global Optimization and Preprocessing](#6.1)
- [HAL Executable Compilation and Target Plugins](#6.2)
- [SPIRV Backend](#6.3)
- [Compiler CLI Tools](#6.4)

**Sources Summary:**

- [compiler/src/iree/compiler/Pipelines/Pipelines.cpp:7-180]()
- [compiler/src/iree/compiler/Pipelines/Options.cpp:7-150]()
- [compiler/src/iree/compiler/Pipelines/Options.h:7-171]()
- [compiler/src/iree/compiler/Preprocessing/Passes.cpp:6-115]()
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.td:1-175]()
- [compiler/src/iree/compiler/Preprocessing/Common/Passes.cpp:18]()

---

