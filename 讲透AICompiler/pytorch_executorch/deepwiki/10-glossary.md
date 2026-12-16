<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [backends/apple/coreml/compiler/torch_ops.py](backends/apple/coreml/compiler/torch_ops.py)
- [backends/apple/coreml/test/test_torch_ops.py](backends/apple/coreml/test/test_torch_ops.py)
- [backends/arm/_passes/__init__.py](backends/arm/_passes/__init__.py)
- [backends/arm/_passes/arm_pass_manager.py](backends/arm/_passes/arm_pass_manager.py)
- [backends/arm/_passes/arm_pass_utils.py](backends/arm/_passes/arm_pass_utils.py)
- [backends/arm/_passes/broadcast_args_pass.py](backends/arm/_passes/broadcast_args_pass.py)
- [backends/arm/_passes/cast_int64_pass.py](backends/arm/_passes/cast_int64_pass.py)
- [backends/arm/_passes/cast_to_int32_pass.py](backends/arm/_passes/cast_to_int32_pass.py)
- [backends/arm/_passes/convert_split_to_slice.py](backends/arm/_passes/convert_split_to_slice.py)
- [backends/arm/_passes/decompose_batch_norm_no_stats.py](backends/arm/_passes/decompose_batch_norm_no_stats.py)
- [backends/arm/_passes/decompose_linear_pass.py](backends/arm/_passes/decompose_linear_pass.py)
- [backends/arm/_passes/decompose_select.py](backends/arm/_passes/decompose_select.py)
- [backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py](backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py)
- [backends/arm/_passes/fuse_batch_norm2d_pass.py](backends/arm/_passes/fuse_batch_norm2d_pass.py)
- [backends/arm/_passes/fuse_constant_ops_pass.py](backends/arm/_passes/fuse_constant_ops_pass.py)
- [backends/arm/_passes/insert_rescales_pass.py](backends/arm/_passes/insert_rescales_pass.py)
- [backends/arm/_passes/insert_table_ops.py](backends/arm/_passes/insert_table_ops.py)
- [backends/arm/_passes/match_arg_ranks_pass.py](backends/arm/_passes/match_arg_ranks_pass.py)
- [backends/arm/_passes/replace_scalar_with_tensor_pass.py](backends/arm/_passes/replace_scalar_with_tensor_pass.py)
- [backends/arm/_passes/scalars_to_attribute_pass.py](backends/arm/_passes/scalars_to_attribute_pass.py)
- [backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py](backends/arm/_passes/unsqueeze_scalar_placeholders_pass.py)
- [backends/arm/operator_support/__init__.py](backends/arm/operator_support/__init__.py)
- [backends/arm/operator_support/clone_dim_order_support.py](backends/arm/operator_support/clone_dim_order_support.py)
- [backends/arm/operator_support/ethos_u55_support.py](backends/arm/operator_support/ethos_u55_support.py)
- [backends/arm/operator_support/tosa_profile_supported_op_lists.py](backends/arm/operator_support/tosa_profile_supported_op_lists.py)
- [backends/arm/operator_support/tosa_supported_operators.py](backends/arm/operator_support/tosa_supported_operators.py)
- [backends/arm/operators/__init__.py](backends/arm/operators/__init__.py)
- [backends/arm/quantizer/quantization_annotator.py](backends/arm/quantizer/quantization_annotator.py)
- [backends/arm/test/misc/test_partition_decomposed_quantized_ops.py](backends/arm/test/misc/test_partition_decomposed_quantized_ops.py)
- [backends/arm/test/ops/test_batch_norm.py](backends/arm/test/ops/test_batch_norm.py)
- [backends/arm/test/ops/test_scalars.py](backends/arm/test/ops/test_scalars.py)
- [backends/arm/test/passes/test_cast_int64_pass.py](backends/arm/test/passes/test_cast_int64_pass.py)
- [backends/arm/test/passes/test_decompose_linear_pass.py](backends/arm/test/passes/test_decompose_linear_pass.py)
- [backends/arm/test/passes/test_decompose_select_pass.py](backends/arm/test/passes/test_decompose_select_pass.py)
- [backends/arm/test/passes/test_fold_qdq_pass.py](backends/arm/test/passes/test_fold_qdq_pass.py)
- [backends/arm/test/passes/test_fuse_batchnorm_pass.py](backends/arm/test/passes/test_fuse_batchnorm_pass.py)
- [backends/arm/test/passes/test_fuse_constant_ops_pass.py](backends/arm/test/passes/test_fuse_constant_ops_pass.py)
- [backends/arm/test/passes/test_insert_rescale_i32_pass.py](backends/arm/test/passes/test_insert_rescale_i32_pass.py)
- [backends/arm/test/passes/test_insert_table_ops_pass.py](backends/arm/test/passes/test_insert_table_ops_pass.py)
- [backends/arm/test/passes/test_ioquantization_pass.py](backends/arm/test/passes/test_ioquantization_pass.py)
- [backends/arm/test/passes/test_remove_clone_pass.py](backends/arm/test/passes/test_remove_clone_pass.py)
- [backends/arm/test/passes/test_rescale_pass.py](backends/arm/test/passes/test_rescale_pass.py)
- [backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py](backends/arm/test/passes/test_unsqueeze_before_repeat_pass.py)
- [backends/arm/tosa/dialect/__init__.py](backends/arm/tosa/dialect/__init__.py)
- [backends/cuda/tests/test_device_placement.py](backends/cuda/tests/test_device_placement.py)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [backends/transforms/replace_scalar_with_tensor.py](backends/transforms/replace_scalar_with_tensor.py)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [docs/source/backends-overview.md](docs/source/backends-overview.md)
- [docs/source/backends/cuda/cuda-overview.md](docs/source/backends/cuda/cuda-overview.md)
- [docs/source/backends/tensorrt/tensorrt-overview.md](docs/source/backends/tensorrt/tensorrt-overview.md)
- [exir/backend/canonical_partitioners/group_partitioner.py](exir/backend/canonical_partitioners/group_partitioner.py)
- [exir/backend/test/test_group_partitioner.py](exir/backend/test/test_group_partitioner.py)
- [exir/capture/_config.py](exir/capture/_config.py)
- [exir/passes/BUCK](exir/passes/BUCK)
- [exir/passes/__init__.py](exir/passes/__init__.py)
- [exir/passes/constant_prop_pass.py](exir/passes/constant_prop_pass.py)
- [exir/passes/convert_constant_dim_order_pass.py](exir/passes/convert_constant_dim_order_pass.py)
- [exir/passes/dim_order_ops_registry.py](exir/passes/dim_order_ops_registry.py)
- [exir/passes/legalize_portable_dim_order_pass.py](exir/passes/legalize_portable_dim_order_pass.py)
- [exir/passes/memory_format_ops_pass.py](exir/passes/memory_format_ops_pass.py)
- [exir/passes/propagate_device_config.py](exir/passes/propagate_device_config.py)
- [exir/passes/propagate_device_pass.py](exir/passes/propagate_device_pass.py)
- [exir/passes/scalar_to_tensor_pass.py](exir/passes/scalar_to_tensor_pass.py)
- [exir/program/_program.py](exir/program/_program.py)
- [exir/tests/targets.bzl](exir/tests/targets.bzl)
- [exir/tests/test_legalize_portable_dim_order_pass.py](exir/tests/test_legalize_portable_dim_order_pass.py)
- [exir/tests/test_memory_format_ops_pass.py](exir/tests/test_memory_format_ops_pass.py)
- [exir/tests/test_memory_format_ops_pass_utils.py](exir/tests/test_memory_format_ops_pass_utils.py)
- [exir/tests/test_passes.py](exir/tests/test_passes.py)
- [exir/tests/test_propagate_device_pass.py](exir/tests/test_propagate_device_pass.py)
- [exir/tracer.py](exir/tracer.py)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the ExecuTorch project. It is intended to help onboarding engineers navigate the transition from high-level PyTorch concepts to low-level on-device execution.

---

## Core Compilation Concepts

### EXIR (ExecuTorch Intermediate Representation)
The intermediate representation used by ExecuTorch, built on top of `torch.export`. It consists of two primary dialects:
*   **ATen Dialect**: A high-level representation using the standard ATen operator set.
*   **Edge Dialect**: A lowered representation where operators are specialized for mobile/embedded execution (e.g., specific dtypes, normalized memory formats).

**Code Entities:**
*   `ExirExportedProgram`: The container for the graph and metadata during the EXIR lifecycle `[exir/program/_program.py:168-168]()`.
*   `to_edge`: The transformation function that converts an `ExportedProgram` to the Edge dialect `[exir/program/_program.py:63-63]()`.
*   `EdgeCompileConfig`: Configuration for the Edge lowering process, such as skipping dim order checks `[exir/capture/_config.py:32-32]()`.
*   `aten_to_edge`: The specific pass that performs dialect conversion `[exir/program/_program.py:70-70]()`.

### .pte (Program Table ExecuTorch)
The serialized format of an ExecuTorch program, based on FlatBuffers. It contains the execution plan, operator registry, and tensor data (or pointers to external data).

**Code Entities:**
*   `serialize_for_executorch`: The core function that converts an `ExirExportedProgram` into a binary blob `[exir/program/_program.py:24-24]()`.
*   `Program`: The root FlatBuffer schema class used for serialization `[exir/program/_program.py:84-84]()`.

### .ptn (Native Runtime Package Format)
A package format used by the engine-independent native runtime (`backends/native`) to bundle execution graphs, weights, and runtime engine configurations (CPU, Vulkan, GGML).

**Code Entities:**
*   `EXECUTORCH_BUILD_NATIVE`: CMake option enabling the native runtime engine infrastructure `[tools/cmake/preset/default.cmake:186-188]()`.
*   Engine Host/Context interfaces supporting `.ptn` container loading and execution `[backends/native/README.md:1-50]()`.

Sources: `[exir/program/_program.py:24-84]`, `[exir/capture/_config.py:32]`, `[tools/cmake/preset/default.cmake:186-188]`, `[backends/native/README.md:1-50]`

---

## Backend Delegation, Partitioning & Formats

### Delegation
The process of offloading a portion of the model graph to a specialized hardware backend (e.g., Arm Ethos-U, Vulkan GPU, Qualcomm QNN, XNNPACK).

### Partitioner
A component that identifies subgraphs within an EXIR graph that can be executed by a specific backend.

**Code Entities:**
*   `Partitioner`: Base class for defining partitioning logic `[exir/program/_program.py:30-30]()`.
*   `CapabilityBasedPartitioner`: A standard utility for partitioning based on operator support `[backends/vulkan/partitioner/vulkan_partitioner.py:44-44]()`.
*   `VulkanPartitioner`: Implementation for Vulkan-specific partitioning `[backends/vulkan/partitioner/vulkan_partitioner.py:16-16]()`.
*   `QnnPartitioner`: Implementation for Qualcomm QNN partitioning `[backends/qualcomm/utils/utils.py:30-30]()`.

### OpFeatures
A metadata structure used by backends (specifically Vulkan) to define the constraints of an operator implementation, such as supported dtypes, storage types (Buffer vs. Texture), and dimensionality.

**Code Entities:**
*   `OpFeatures`: Class defining backend operator capabilities `[backends/vulkan/op_registry.py:27-27]()`.
*   `vulkan_supported_ops`: Registry of operators compatible with the Vulkan backend `[backends/vulkan/op_registry.py:129-129]()`.

### VGF (Vulkan Graph Format / VGF Runtime)
A graph representation and runtime execution structure used for zero-copy execution and performance tracking in Vulkan/accelerator flows.

**Code Entities:**
*   `VGFBackend`: Backend runtime implementation for processing VGF representations `[backends/arm/operators/__init__.py:1-82]()`.
*   `VgfRepr`: Graph representation structure for Vulkan/Arm runtimes `[backends/arm/operators/__init__.py:1-82]()`.

### LPBQ & Q4GSW (Low-Precision Block Quantization & Group-wise 4-bit Weights)
Advanced quantization formats used for large language models (LLMs) and efficient tensor core execution, where weights are grouped into blocks or channels with shared scales and zero-points (e.g., 4-bit block-scaled quantization).

**Code Entities:**
*   `op_tosa_cast_to_block_scaled`: Operator visitor handling block-scaled low-precision casts `[backends/arm/operators/__init__.py:24-24]()`.
*   `op_tosa_conv2d_block_scaled`: Operator visitor for block-scaled convolutions `[backends/arm/operators/__init__.py:30-30]()`.
*   `op_tosa_matmul_t_block_scaled`: Operator visitor for block-scaled matrix multiplications `[backends/arm/operators/__init__.py:47-47]()`.

### Diagram: Natural Language Space to Code Entity Space (Delegation & Partitioning)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Export & Partitioning"] --> B["Backend Delegation"]
        B --> C["Block-Scaled Quantization (LPBQ/Q4GSW)"]
    end

    subgraph "CodeEntitySpace"
        D["Partitioner (exir/backend/partitioner.py)"] --> E["CapabilityBasedPartitioner"]
        E --> F["VulkanPartitioner / QnnPartitioner"]
        F --> G["op_tosa_cast_to_block_scaled / op_tosa_matmul_t_block_scaled"]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: `[exir/program/_program.py:27-31]`, `[backends/vulkan/partitioner/vulkan_partitioner.py:16-44]`, `[backends/arm/operators/__init__.py:24-47]`, `[backends/vulkan/op_registry.py:27-129]`

---

## Pass System & Transformations

### Pass
A transformation applied to the FX graph. Passes are used for optimization (constant folding), decomposition (breaking complex ops into simpler ones), or backend-specific lowering.

**Code Entities:**
*   `PassManager`: Orchestrates the execution of multiple passes `[exir/program/_program.py:41-41]()`.
*   `ExportPass` / `PassBase`: Base classes for implementing graph transformations `[exir/program/_program.py:40-42]()`.
*   `ArmPassManager`: A specialized manager for Arm-specific transformations `[backends/arm/_passes/arm_pass_manager.py:213-213]()`.
*   `QnnPassManager`: Manages passes for the Qualcomm QNN backend `[backends/qualcomm/_passes/qnn_pass_manager.py:20-20]()`.

### Common Passes:
*   **Constant Folding**: Pre-calculating operations with constant inputs at compile time `[backends/arm/_passes/arm_pass_manager.py:23-23]()`.
*   **Decomposition**: Replacing high-level ops (like `LayerNorm`) with a sequence of primitive ops `[backends/arm/_passes/arm_pass_manager.py:78-78]()`.
*   **Memory Planning**: Assigning offsets in a shared memory pool to reduce peak memory usage `[exir/tests/test_passes.py:50-50]()`.
*   **DCE (Dead Code Elimination)**: Removing nodes whose results are never used `[exir/program/_program.py:49-49]()`.

Sources: `[exir/program/_program.py:41-49]`, `[backends/arm/_passes/arm_pass_manager.py:23-78]`, `[exir/tests/test_passes.py:50]`

---

## Quantization Vocabulary

### QDQ (Quantize - Dequantize)
A pattern in the graph where a high-precision tensor is converted to low-precision (Quantize) and then back to high-precision (Dequantize).

**Code Entities:**
*   `Q_OPS` / `DQ_OPS`: Sets of quantization and dequantization operator targets `[backends/arm/constants.py:52-52]()`.
*   `DecomposeQuantNodesPass`: A pass that breaks down complex quantization nodes into primitives `[backends/arm/_passes/arm_pass_manager.py:96-96]()`.
*   `FoldAndAnnotateQParamsPass`: A pass that folds and annotates quantization parameters `[backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98-98]()`.

### QSpec (Quantization Specification)
A description of how a tensor should be quantized, including the `dtype`, `scale`, `zero_point`, and `qscheme`.

**Code Entities:**
*   `QuantizationSpec`: Class defining quantization parameters `[backends/arm/quantizer/quantization_annotator.py:38-38]()`.
*   `FixedQParamsQuantizationSpec`: Used when quantization parameters are known at compile time `[backends/arm/quantizer/quantization_annotator.py:37-37]()`.
*   `prepare_pt2e` / `convert_pt2e`: TorchAO PyTorch 2 Export quantization APIs `[exir/tests/test_passes.py:105-105]()`.

Sources: `[backends/arm/constants.py:52]`, `[backends/arm/_passes/arm_pass_manager.py:96]`, `[backends/arm/_passes/fold_qdq_with_annotated_qparams_pass.py:98]`, `[backends/arm/quantizer/quantization_annotator.py:37-38]`, `[exir/tests/test_passes.py:105]`

---

## Runtime & Serialization Entities

### ETDump
A debug format used to capture performance profiles and execution traces from the device.

**Code Entities:**
*   `etdump_flatcc.cpp`: C++ implementation for trace serialization `[devtools/etdump/etdump_flatcc.cpp:1-20]()` (referenced via `EXECUTORCH_BUILD_DEVTOOLS` in `[tools/cmake/preset/default.cmake:164-165]()`).

### EValue
The core data type used in the ExecuTorch runtime to represent any value (Tensor, Int, Float, Bool, etc.).

**Code Entities:**
*   `EValue`: The runtime value union/variant class `[runtime/executor/method.cpp:148-148]()`.

### Method
A single executable function within an ExecuTorch `Program` (e.g., the `forward` method).

**Code Entities:**
*   `Method`: The runtime class responsible for executing a plan `[runtime/executor/method.cpp:9-9]()`.
*   `BackendDelegate`: Runtime state for a backend delegate during method execution `[runtime/executor/method.cpp:61-61]()`.

### Diagram: Natural Language Space to Code Entity Space (Runtime & Execution)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Runtime Program Execution"] --> B["Value Management"]
        B --> C["Performance Profiling & Tracing"]
    end

    subgraph "CodeEntitySpace"
        D["Method (runtime/executor/method.cpp)"] --> E["EValue"]
        E --> F["BackendDelegate"]
        D --> G["ETDump (devtools/etdump/etdump_flatcc.cpp)"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Sources: `[runtime/executor/method.cpp:9-148]`, `[tools/cmake/preset/default.cmake:164-165]`

---

## Backend-Specific Jargon

### TOSA (Tensor Operator Set Architecture)
An open-standard operator set from Arm. The Arm backend often lowers EXIR graphs to TOSA.
*   `TosaSpecification`: Defines the version and profile of TOSA being targeted `[backends/arm/tosa/specification.py:206-206]`.
*   `TosaLoweringContext`: Context for lowering EXIR ops to TOSA `[backends/arm/tosa/specification.py:205-205]`.

### NodeVisitor
A pattern used in backends (like Arm and Qualcomm) to traverse the FX graph and convert nodes into backend-specific representations.
*   `NodeVisitor`: Base implementation for converting nodes to backend ops `[backends/arm/operators/node_visitor.py:1-30]()`.

### HTP (Hexagon Tensor Processor)
The AI accelerator hardware in Qualcomm Snapdragon chips, targeted by the QNN backend.
*   `generate_htp_compiler_spec`: Utility to create HTP-specific options `[backends/qualcomm/utils/utils.py:64-64]()`.

Sources: `[backends/arm/tosa/specification.py:205-206]`, `[backends/arm/operators/node_visitor.py:1-30]`, `[backends/qualcomm/utils/utils.py:64]`