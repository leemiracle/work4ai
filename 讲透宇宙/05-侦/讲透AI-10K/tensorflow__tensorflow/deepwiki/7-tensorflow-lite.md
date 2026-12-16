<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 7 TensorFlow Lite · fetched 2026-11-19 -->

# TensorFlow Lite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [tensorflow/compiler/mlir/lite/ir/tfl_ops.cc](tensorflow/compiler/mlir/lite/ir/tfl_ops.cc)
- [tensorflow/compiler/mlir/lite/ir/tfl_ops.td](tensorflow/compiler/mlir/lite/ir/tfl_ops.td)
- [tensorflow/compiler/mlir/lite/tests/canonicalize.mlir](tensorflow/compiler/mlir/lite/tests/canonicalize.mlir)
- [tensorflow/compiler/mlir/lite/tests/const-fold.mlir](tensorflow/compiler/mlir/lite/tests/const-fold.mlir)
- [tensorflow/compiler/mlir/lite/tests/legalize-tf.mlir](tensorflow/compiler/mlir/lite/tests/legalize-tf.mlir)
- [tensorflow/compiler/mlir/lite/tests/ops.mlir](tensorflow/compiler/mlir/lite/tests/ops.mlir)
- [tensorflow/compiler/mlir/lite/tools/versioning/op_version.cc](tensorflow/compiler/mlir/lite/tools/versioning/op_version.cc)
- [tensorflow/compiler/mlir/lite/tools/versioning/op_version_test.cc](tensorflow/compiler/mlir/lite/tools/versioning/op_version_test.cc)
- [tensorflow/compiler/mlir/lite/tools/versioning/runtime_version.cc](tensorflow/compiler/mlir/lite/tools/versioning/runtime_version.cc)
- [tensorflow/compiler/mlir/lite/transforms/legalize_patterns.td](tensorflow/compiler/mlir/lite/transforms/legalize_patterns.td)
- [tensorflow/compiler/mlir/lite/transforms/legalize_tf.cc](tensorflow/compiler/mlir/lite/transforms/legalize_tf.cc)
- [tensorflow/compiler/mlir/lite/transforms/tf_legalizations/while_loop_outline_pass.cc](tensorflow/compiler/mlir/lite/transforms/tf_legalizations/while_loop_outline_pass.cc)
- [tensorflow/lite/BUILD](tensorflow/lite/BUILD)
- [tensorflow/lite/build_def.bzl](tensorflow/lite/build_def.bzl)
- [tensorflow/lite/builtin_ops.h](tensorflow/lite/builtin_ops.h)
- [tensorflow/lite/c/BUILD](tensorflow/lite/c/BUILD)
- [tensorflow/lite/c/c_api.h](tensorflow/lite/c/c_api.h)
- [tensorflow/lite/c/c_api_experimental.h](tensorflow/lite/c/c_api_experimental.h)
- [tensorflow/lite/c/c_api_internal.h](tensorflow/lite/c/c_api_internal.h)
- [tensorflow/lite/c/c_api_opaque.h](tensorflow/lite/c/c_api_opaque.h)
- [tensorflow/lite/c/c_api_types.h](tensorflow/lite/c/c_api_types.h)
- [tensorflow/lite/c/common.h](tensorflow/lite/c/common.h)
- [tensorflow/lite/core/BUILD](tensorflow/lite/core/BUILD)
- [tensorflow/lite/core/acceleration/configuration/c/delegate_plugin.h](tensorflow/lite/core/acceleration/configuration/c/delegate_plugin.h)
- [tensorflow/lite/core/acceleration/configuration/c/gpu_plugin.h](tensorflow/lite/core/acceleration/configuration/c/gpu_plugin.h)
- [tensorflow/lite/core/acceleration/configuration/c/xnnpack_plugin.h](tensorflow/lite/core/acceleration/configuration/c/xnnpack_plugin.h)
- [tensorflow/lite/core/api/flatbuffer_conversions.cc](tensorflow/lite/core/api/flatbuffer_conversions.cc)
- [tensorflow/lite/core/api/flatbuffer_conversions.h](tensorflow/lite/core/api/flatbuffer_conversions.h)
- [tensorflow/lite/core/c/BUILD](tensorflow/lite/core/c/BUILD)
- [tensorflow/lite/core/c/builtin_op_data.h](tensorflow/lite/core/c/builtin_op_data.h)
- [tensorflow/lite/core/c/c_api.cc](tensorflow/lite/core/c/c_api.cc)
- [tensorflow/lite/core/c/c_api.h](tensorflow/lite/core/c/c_api.h)
- [tensorflow/lite/core/c/c_api_experimental.cc](tensorflow/lite/core/c/c_api_experimental.cc)
- [tensorflow/lite/core/c/c_api_experimental.h](tensorflow/lite/core/c/c_api_experimental.h)
- [tensorflow/lite/core/c/c_api_experimental_test.cc](tensorflow/lite/core/c/c_api_experimental_test.cc)
- [tensorflow/lite/core/c/c_api_opaque.cc](tensorflow/lite/core/c/c_api_opaque.cc)
- [tensorflow/lite/core/c/c_api_opaque.h](tensorflow/lite/core/c/c_api_opaque.h)
- [tensorflow/lite/core/c/c_api_opaque_test.cc](tensorflow/lite/core/c/c_api_opaque_test.cc)
- [tensorflow/lite/core/c/c_api_test.cc](tensorflow/lite/core/c/c_api_test.cc)
- [tensorflow/lite/core/c/c_api_types.h](tensorflow/lite/core/c/c_api_types.h)
- [tensorflow/lite/core/c/common.cc](tensorflow/lite/core/c/common.cc)
- [tensorflow/lite/core/c/common.h](tensorflow/lite/core/c/common.h)
- [tensorflow/lite/core/c/common_test.cc](tensorflow/lite/core/c/common_test.cc)
- [tensorflow/lite/core/c/operator.cc](tensorflow/lite/core/c/operator.cc)
- [tensorflow/lite/core/c/operator.h](tensorflow/lite/core/c/operator.h)
- [tensorflow/lite/core/interpreter.cc](tensorflow/lite/core/interpreter.cc)
- [tensorflow/lite/core/interpreter.h](tensorflow/lite/core/interpreter.h)
- [tensorflow/lite/core/interpreter_builder.cc](tensorflow/lite/core/interpreter_builder.cc)
- [tensorflow/lite/core/interpreter_builder.h](tensorflow/lite/core/interpreter_builder.h)
- [tensorflow/lite/core/interpreter_experimental.cc](tensorflow/lite/core/interpreter_experimental.cc)
- [tensorflow/lite/core/kernels/register.cc](tensorflow/lite/core/kernels/register.cc)
- [tensorflow/lite/core/signature_runner.cc](tensorflow/lite/core/signature_runner.cc)
- [tensorflow/lite/core/signature_runner.h](tensorflow/lite/core/signature_runner.h)
- [tensorflow/lite/core/signature_runner_test.cc](tensorflow/lite/core/signature_runner_test.cc)
- [tensorflow/lite/core/subgraph.cc](tensorflow/lite/core/subgraph.cc)
- [tensorflow/lite/core/subgraph.h](tensorflow/lite/core/subgraph.h)
- [tensorflow/lite/core/subgraph_test.cc](tensorflow/lite/core/subgraph_test.cc)
- [tensorflow/lite/delegates/BUILD](tensorflow/lite/delegates/BUILD)
- [tensorflow/lite/delegates/delegate_test.cc](tensorflow/lite/delegates/delegate_test.cc)
- [tensorflow/lite/delegates/delegate_test_util.cc](tensorflow/lite/delegates/delegate_test_util.cc)
- [tensorflow/lite/delegates/delegate_test_util.h](tensorflow/lite/delegates/delegate_test_util.h)
- [tensorflow/lite/delegates/interpreter_utils.cc](tensorflow/lite/delegates/interpreter_utils.cc)
- [tensorflow/lite/delegates/interpreter_utils_test.cc](tensorflow/lite/delegates/interpreter_utils_test.cc)
- [tensorflow/lite/delegates/opaque_delegate_test.cc](tensorflow/lite/delegates/opaque_delegate_test.cc)
- [tensorflow/lite/internal/BUILD](tensorflow/lite/internal/BUILD)
- [tensorflow/lite/internal/signature_def.h](tensorflow/lite/internal/signature_def.h)
- [tensorflow/lite/interpreter.h](tensorflow/lite/interpreter.h)
- [tensorflow/lite/interpreter_options.h](tensorflow/lite/interpreter_options.h)
- [tensorflow/lite/interpreter_test.cc](tensorflow/lite/interpreter_test.cc)
- [tensorflow/lite/interpreter_test_util.h](tensorflow/lite/interpreter_test_util.h)
- [tensorflow/lite/kernels/BUILD](tensorflow/lite/kernels/BUILD)
- [tensorflow/lite/kernels/builtin_op_kernels.h](tensorflow/lite/kernels/builtin_op_kernels.h)
- [tensorflow/lite/kernels/cast.cc](tensorflow/lite/kernels/cast.cc)
- [tensorflow/lite/kernels/cast_test.cc](tensorflow/lite/kernels/cast_test.cc)
- [tensorflow/lite/kernels/cast_test_common.h](tensorflow/lite/kernels/cast_test_common.h)
- [tensorflow/lite/kernels/register_ref.cc](tensorflow/lite/kernels/register_ref.cc)
- [tensorflow/lite/kernels/test_util.h](tensorflow/lite/kernels/test_util.h)
- [tensorflow/lite/kernels/test_util_test.cc](tensorflow/lite/kernels/test_util_test.cc)
- [tensorflow/lite/profiling/telemetry/BUILD](tensorflow/lite/profiling/telemetry/BUILD)
- [tensorflow/lite/profiling/telemetry/c/BUILD](tensorflow/lite/profiling/telemetry/c/BUILD)
- [tensorflow/lite/profiling/telemetry/c/profiler.h](tensorflow/lite/profiling/telemetry/c/profiler.h)
- [tensorflow/lite/profiling/telemetry/c/telemetry_setting.h](tensorflow/lite/profiling/telemetry/c/telemetry_setting.h)
- [tensorflow/lite/profiling/telemetry/c/telemetry_setting_internal.cc](tensorflow/lite/profiling/telemetry/c/telemetry_setting_internal.cc)
- [tensorflow/lite/profiling/telemetry/c/telemetry_setting_internal.h](tensorflow/lite/profiling/telemetry/c/telemetry_setting_internal.h)
- [tensorflow/lite/profiling/telemetry/profiler.cc](tensorflow/lite/profiling/telemetry/profiler.cc)
- [tensorflow/lite/profiling/telemetry/profiler.h](tensorflow/lite/profiling/telemetry/profiler.h)
- [tensorflow/lite/profiling/telemetry/profiler_test.cc](tensorflow/lite/profiling/telemetry/profiler_test.cc)
- [tensorflow/lite/profiling/telemetry/telemetry.cc](tensorflow/lite/profiling/telemetry/telemetry.cc)
- [tensorflow/lite/profiling/telemetry/telemetry.h](tensorflow/lite/profiling/telemetry/telemetry.h)
- [tensorflow/lite/profiling/telemetry/telemetry_status.h](tensorflow/lite/profiling/telemetry/telemetry_status.h)
- [tensorflow/lite/profiling/telemetry/telemetry_test.cc](tensorflow/lite/profiling/telemetry/telemetry_test.cc)
- [tensorflow/lite/schema/schema_generated.h](tensorflow/lite/schema/schema_generated.h)
- [tensorflow/lite/test_util.h](tensorflow/lite/test_util.h)
- [tensorflow/lite/testdata/no_signatures_no_tensor_names.bin](tensorflow/lite/testdata/no_signatures_no_tensor_names.bin)
- [tensorflow/lite/testing/build_def.bzl](tensorflow/lite/testing/build_def.bzl)
- [tensorflow/lite/testing/generate_examples.py](tensorflow/lite/testing/generate_examples.py)
- [tensorflow/lite/testing/generate_examples_lib.py](tensorflow/lite/testing/generate_examples_lib.py)
- [tensorflow/lite/testing/mlir_convert.py](tensorflow/lite/testing/mlir_convert.py)
- [tensorflow/lite/testing/op_tests/cast.py](tensorflow/lite/testing/op_tests/cast.py)
- [tensorflow/lite/testing/zip_test_utils.py](tensorflow/lite/testing/zip_test_utils.py)
- [tensorflow/lite/tools/serialization/option_writer_generator.cc](tensorflow/lite/tools/serialization/option_writer_generator.cc)

</details>



TensorFlow Lite (TFLite) is TensorFlow's mobile-optimized inference engine designed for efficient on-device machine learning on mobile and edge devices. This high-level documentation provides an overview of TensorFlow Lite’s architecture, including its MLIR-based compiler and converter, model representation, runtime, kernel infrastructure, and hardware acceleration delegates.

## System Architecture

TensorFlow Lite offers a complete pipeline that converts TensorFlow models into optimized formats for mobile and edge inference, executes them efficiently, and supports hardware acceleration.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph Model_Conversion_MLIR["Model Conversion (MLIR)"]
        TFModel["TensorFlow Model<br/>(SavedModel/GraphDef)"]
        PrepareTF["tfl-prepare-tf Pass"]
        LegalizeTF["tfl-legalize-tf Pass"]
        TFLDialect["TFL MLIR Dialect<br/>(defined in tfl_ops.td)"]
    end

    subgraph Model_Serialization["Model Serialization"]
        FlatBufferExport["mlir::TFL::FlatBufferExport Pass"]
        TFLiteFlatBuffer["TFLite FlatBuffer Model<br/>(.tflite file)"]
        SchemaDef["FlatBuffers schema<br/>(schema_generated.h)"]
    end

    subgraph Runtime_Execution["Runtime Execution"]
        Interpreter["tflite::Interpreter"]
        OpResolver["tflite::BuiltinOpResolver"]
        KernelRegistry["Kernel Registry<br/>(kernels/register.cc)"]
        Kernels["TFLite Kernels<br/>(tensorflow/lite/kernels/)"]
    end

    subgraph Acceleration_Delegates["Acceleration Delegates"]
        XNNPack["XNNPACK Delegate (CPU)"]
        GPUDelegate["GPU Delegate (OpenCL/Metal)"]
        NNAPIDelegate["NNAPI Delegate"]
        CoreMLDelegate["CoreML Delegate"]
        TOSA["TOSA Dialect and Lowering"]
    end

    TFModel --> PrepareTF
    PrepareTF --> LegalizeTF
    LegalizeTF --> TFLDialect
    TFLDialect --> FlatBufferExport
    FlatBufferExport --> TFLiteFlatBuffer
    SchemaDef --> FlatBufferExport

    TFLiteFlatBuffer --> Interpreter
    Interpreter --> OpResolver
    OpResolver --> KernelRegistry
    KernelRegistry --> Kernels

    Interpreter --> XNNPack
    Interpreter --> GPUDelegate
    Interpreter --> NNAPIDelegate
    Interpreter --> CoreMLDelegate
    Interpreter --> TOSA
```

This pipeline flow connects TensorFlow models through the MLIR compiler passes for preparing and legalizing ops, progressing to the TFLite dialect, serialized to FlatBuffer format, then executed by the runtime, optionally using delegates for acceleration.

Sources: [tensorflow/compiler/mlir/lite/ir/tfl_ops.td:17-50](), [tensorflow/lite/core/subgraph.cc:34-54](), [tensorflow/compiler/mlir/lite/transforms/legalize_tf.cc:29-30]()

## Model Representation and Conversion

- **MLIR-Based Compiler Pipeline:** TensorFlow Lite employs MLIR passes to convert TensorFlow SavedModels/GraphDefs into the TFLite dialect. This includes passes like `tfl-prepare-tf` (normalization), `tfl-legalize-tf` (legalizing TF ops to TFL ops), constant folding, quantization, and shape refinement. The lowered model in the TFL dialect is then serialized into the FlatBuffer format. For an in-depth look, see [TFLite MLIR Compiler and Converter](#7.1).

- **FlatBuffer Model Format:** TFLite models are structured in a schema-defined FlatBuffer format (.tflite files) for zero-copy and lightweight runtime loading. The schema is defined in `schema_generated.h`. This format encapsulates operators, tensors, buffers, and subgraphs.

- **TOSA Lowering:** TOSA (Tensor Operator Set Architecture) offers a hardware-agnostic intermediate representation. TFLite supports lowering models into TOSA dialect for portable and efficient hardware backend targeting. For details, see [TOSA Dialect and Lowering](#7.5).

Sources: [tensorflow/lite/schema/schema_generated.h:1-20](), [tensorflow/compiler/mlir/lite/ir/tfl_ops.td:1-148](), [tensorflow/compiler/mlir/lite/transforms/legalize_tf.cc:20-50]()

## Operation Definitions and MLIR Dialect

TensorFlow Lite defines its operators using TableGen in MLIR (`tfl_ops.td`), enabling formal operation specifications with inputs, outputs, attributes, and traits.

### TFL MLIR Dialect Overview

```mermaid
graph TB
    subgraph TFL_Dialect_Def["TFL Dialect Definition"]
        tfl_ops_td["tfl_ops.td (TableGen)"]
        tfl_ops_cc["tfl_ops.cc (Verification & Folding)"]
    end

    subgraph Type_System["Data Types Supported"]
        TFL_Str["TFL_Str (String Type)"]
        TFL_Quint8["TFL_Quint8 (Quantized UInt8)"]
        TFL_I2["TFL_I2 (2-bit Integer)"]
        TFL_I4["TFL_I4 (4-bit Integer)"]
        TFL_Fp8["FLOAT8_E4M3FN and FLOAT8_E5M2 Types"]
    end

    subgraph Traits["Operation Traits & Verification"]
        TFL_RuntimeTrait["TFLRuntimeOpTrait"]
        OperandShapeCheck["TFL_OperandsHaveSameShapesOrBroadcastableShape"]
        TFL_RuntimeTypePred["Runtime Type Predicates"]
    end

    tfl_ops_td --> tfl_ops_cc
    tfl_ops_td --> TFL_Str
    tfl_ops_td --> TFL_Quint8
    tfl_ops_td --> TFL_I2
    tfl_ops_td --> TFL_I4
    tfl_ops_td --> TFL_Fp8
    tfl_ops_td --> TFL_RuntimeTrait
    TFL_RuntimeTrait --> OperandShapeCheck
    OperandShapeCheck --> TFL_RuntimeTypePred
```

Key Features:
- The dialect supports a variety of efficient data types, including new low-bitwidth formats like INT2, INT4, and FLOAT8 for optimized inference.
- Ops have runtime verification traits to confirm shape compatibility and type correctness before execution.
- Types and op definitions are designed to be consistent with the TFLite runtime expectations.

Sources: [tensorflow/compiler/mlir/lite/ir/tfl_ops.td:16-125](), [tensorflow/compiler/mlir/lite/ir/tfl_ops.cc:110-160](), [RELEASE.md:54-64]()

## Runtime and Execution Model

The TensorFlow Lite runtime is written in portable C++ tailored for resource-constrained environments.

- **Interpreter and Subgraphs:** The central runtime class is `tflite::Interpreter`, which runs one or multiple `Subgraph` instances. Each Subgraph holds a directed acyclic graph of nodes (operators) and tensors. Node execution order, tensor allocations, and subgraph management are handled here. The Subgraph interface is defined in `subgraph.h` and implemented in `subgraph.cc`.

- **Kernel Registration:** The `BuiltinOpResolver` maps operator codes from the FlatBuffer model to TFLite kernel implementations. Kernel registration is centralized in files like `kernels/register.cc`.

- **Memory Management:** Memory planners such as `ArenaPlanner` or a simpler planner (`SimplePlanner`) minimize the memory footprint of tensors during inference. The planner choice can be toggled at build time via the macro `TFLITE_USE_SIMPLE_MEMORY_PLANNER`.

Sources: [tensorflow/lite/core/subgraph.cc:15-185](), [tensorflow/lite/core/subgraph.h:74-150](), [tensorflow/lite/kernels/BUILD:30-50](), [tensorflow/lite/BUILD:60-75]()

## Hardware Acceleration Delegates

Delegates in TFLite allow offloading portions of computation to specialized hardware or optimized execution libraries.

### Key Delegates:

- **XNNPACK Delegate:** High-performance CPU delegate supporting floating-point and quantized inference optimized for ARM, x86, and WebAssembly targets. It leverages efficient kernels and supports features like weight caching. See [XNNPACK Delegate](#7.2) for details.

- **GPU Delegate:** Provides OpenCL (Android) and Metal (iOS/macOS) backends to accelerate inference on GPUs. Includes model builder utilities and operation selectors. See [TFLite GPU and Hardware Delegates](#7.4).

- **NNAPI Delegate:** Integrates TensorFlow Lite with Android’s NNAPI for hardware acceleration.

- **CoreML Delegate:** Leverages Apple's CoreML framework on Apple devices for acceleration.

- **TOSA Lowering:** Enables execution on TOSA-compatible hardware backends by lowering TFLite ops into the TOSA dialect. See [TOSA Dialect and Lowering](#7.5).

### Delegate Integration Workflow

```mermaid
graph LR
    LoadFlatBuffer["Load FlatBuffer Model<br/>(tflite::FlatBufferModel)"]
    BuildInterpreter["Initialize Interpreter<br/>(tflite::InterpreterBuilder)"]
    CreateDelegate["Create TfLiteDelegate (e.g., TfLiteXNNPackDelegateCreate)"]
    ApplyDelegate["Interpreter::ModifyGraphWithDelegate<br/>(Subgraph::ModifyGraphWithDelegate)"]
    PartitionNodes["Partition Graph for Delegate"]
    Invoke["Interpreter::Invoke()"]
    DelegateExecution["Delegate Kernel Execution"]

    LoadFlatBuffer --> BuildInterpreter
    BuildInterpreter --> CreateDelegate
    CreateDelegate --> ApplyDelegate
    ApplyDelegate --> PartitionNodes
    PartitionNodes --> Invoke
    Invoke --> DelegateExecution
```

Sources: [tensorflow/lite/core/interpreter.h:100-130](), [tensorflow/lite/core/interpreter_builder.cc:95-120](), [tensorflow/lite/core/subgraph.cc:110-144]()

## Build Infrastructure

TensorFlow Lite provides well-structured Bazel build files to compile its runtime, kernels, and delegations.

- Build configurations define compiler flags, warnings, and platform-specific options in `build_def.bzl`.
- Various libraries and tests are declared in `tensorflow/lite/BUILD` and `tensorflow/lite/kernels/BUILD`.
- The runtime and C API are kept minimal and portable for diverse deployment scenarios.

## Python API and Tooling

- The TFLite Python API supports model conversion (`TFLiteConverter`) and running inference via a Python `Interpreter`.
- Optimizations such as post-training quantization and hardware delegate configurations are accessible from Python.
- The converter supports SavedModel and Keras input and outputs optimized `.tflite` files.

## Related Sub-pages

For detailed technical documentation on each major TensorFlow Lite component, refer to the following child pages:

- [TFLite MLIR Compiler and Converter](#7.1) — Details the MLIR-based compilation pipeline, including Python converter internals, legalization and optimization passes, TFL dialect ops, op versioning, and FlatBuffer serialization.

- [XNNPACK Delegate](#7.2) — Explores the XNNPACK delegate’s design and implementation for accelerated CPU inference, focusing on delegate creation, weight caching, file I/O abstraction, and kernel support.

- [TFLite Runtime, Kernels and Build](#7.3) — Documents the Interpreter, subgraph execution model, kernel registration, reference and optimized kernels, FlatBuffer model loading, C API, Java/JNI bindings, CMake build, and benchmarking tools.

- [TFLite GPU and Hardware Delegates](#7.4) — Covers GPU delegates using OpenCL and Metal, the NNAPI delegate, CoreML delegate, GPU model builder, operation selectors, and hardware compatibility.

- [TOSA Dialect and Lowering](#7.5) — Explains the TOSA dialect, passes for TFLite-to-TOSA and TF-to-TOSA legalization, legalization utilities, and TOSA’s role in portable model representation.

---

This overview contextualizes TensorFlow Lite within the TensorFlow stack and outlines its main components, providing a structured roadmap to explore its diverse modules and backend support.

Sources:  
- [tensorflow/compiler/mlir/lite/ir/tfl_ops.td:16-148]()  
- [tensorflow/compiler/mlir/lite/ir/tfl_ops.cc:100-160]()  
- [tensorflow/lite/core/subgraph.cc:1-185]()  
- [tensorflow/lite/core/subgraph.h:1-160]()  
- [tensorflow/lite/schema/schema_generated.h:1-20]()  
- [tensorflow/lite/BUILD:1-194]()  
- [tensorflow/lite/kernels/BUILD:1-198]()  
- [tensorflow/lite/core/interpreter_builder.cc:85-120]()

---

