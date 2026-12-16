<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 11 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/developer_package/frontends/frontends.cmake](cmake/developer_package/frontends/frontends.cmake)
- [src/frontends/onnx/frontend/CMakeLists.txt](src/frontends/onnx/frontend/CMakeLists.txt)
- [src/frontends/onnx/onnx_common/CMakeLists.txt](src/frontends/onnx/onnx_common/CMakeLists.txt)
- [src/frontends/onnx/tests/models/dequantize_linear_21.prototxt](src/frontends/onnx/tests/models/dequantize_linear_21.prototxt)
- [src/plugins/intel_cpu/src/emitters/plugin/aarch64/jit_eltwise_emitters.cpp](src/plugins/intel_cpu/src/emitters/plugin/aarch64/jit_eltwise_emitters.cpp)
- [src/plugins/intel_cpu/src/emitters/plugin/aarch64/jit_eltwise_emitters.hpp](src/plugins/intel_cpu/src/emitters/plugin/aarch64/jit_eltwise_emitters.hpp)
- [src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_eltwise_emitters.cpp](src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_eltwise_emitters.cpp)
- [src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_eltwise_emitters.hpp](src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_eltwise_emitters.hpp)
- [src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_emitter.cpp](src/plugins/intel_cpu/src/emitters/plugin/riscv64/jit_emitter.cpp)
- [src/plugins/intel_cpu/src/emitters/snippets/aarch64/cpu_generator.cpp](src/plugins/intel_cpu/src/emitters/snippets/aarch64/cpu_generator.cpp)
- [src/plugins/intel_cpu/src/emitters/snippets/riscv64/cpu_generator.cpp](src/plugins/intel_cpu/src/emitters/snippets/riscv64/cpu_generator.cpp)
- [src/plugins/intel_cpu/src/nodes/eltwise.cpp](src/plugins/intel_cpu/src/nodes/eltwise.cpp)
- [src/plugins/intel_cpu/src/nodes/executors/jit/eltwise.cpp](src/plugins/intel_cpu/src/nodes/executors/jit/eltwise.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/aarch64/jit_uni_eltwise_generic.cpp](src/plugins/intel_cpu/src/nodes/kernels/aarch64/jit_uni_eltwise_generic.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/aarch64/jit_uni_eltwise_generic.hpp](src/plugins/intel_cpu/src/nodes/kernels/aarch64/jit_uni_eltwise_generic.hpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/cpu_isa_traits.cpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/cpu_isa_traits.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/cpu_isa_traits.hpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/cpu_isa_traits.hpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_generator.cpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_generator.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_generator.hpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_generator.hpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_uni_eltwise_generic.cpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_uni_eltwise_generic.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_uni_eltwise_generic.hpp](src/plugins/intel_cpu/src/nodes/kernels/riscv64/jit_uni_eltwise_generic.hpp)
- [src/plugins/intel_cpu/src/transformations/transformation_pipeline.cpp](src/plugins/intel_cpu/src/transformations/transformation_pipeline.cpp)
- [src/plugins/intel_cpu/src/utils/graph_serializer/deserializer.cpp](src/plugins/intel_cpu/src/utils/graph_serializer/deserializer.cpp)
- [src/plugins/intel_cpu/src/utils/graph_serializer/deserializer.hpp](src/plugins/intel_cpu/src/utils/graph_serializer/deserializer.hpp)
- [src/plugins/intel_cpu/src/utils/graph_serializer/serializer.cpp](src/plugins/intel_cpu/src/utils/graph_serializer/serializer.cpp)
- [src/plugins/intel_cpu/src/utils/graph_serializer/serializer.hpp](src/plugins/intel_cpu/src/utils/graph_serializer/serializer.hpp)
- [src/plugins/intel_cpu/tests/functional/custom/behavior/compatibility_string.cpp](src/plugins/intel_cpu/tests/functional/custom/behavior/compatibility_string.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.hpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.hpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/eltwise.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/eltwise.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/eltwise.hpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/eltwise.hpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/common/eltwise.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/common/eltwise.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/riscv64/eltwise.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/riscv64/eltwise.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/x64/activation.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/x64/activation.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/x64/eltwise.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/instances/x64/eltwise.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/select.cpp](src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/select.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/arm/fuse_eltwise_convert.cpp](src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/arm/fuse_eltwise_convert.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/common/eltwise_chain.cpp](src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/common/eltwise_chain.cpp)
- [src/plugins/intel_cpu/tests/functional/shared_tests_instances/single_layer_tests/activation.cpp](src/plugins/intel_cpu/tests/functional/shared_tests_instances/single_layer_tests/activation.cpp)
- [src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp](src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp)
- [src/plugins/intel_gpu/src/plugin/ops/unary.cpp](src/plugins/intel_gpu/src/plugin/ops/unary.cpp)
- [src/plugins/intel_gpu/tests/functional/shared_tests_instances/behavior/ov_plugin/properties_tests.cpp](src/plugins/intel_gpu/tests/functional/shared_tests_instances/behavior/ov_plugin/properties_tests.cpp)
- [src/plugins/intel_gpu/tests/functional/shared_tests_instances/single_layer_tests/activation.cpp](src/plugins/intel_gpu/tests/functional/shared_tests_instances/single_layer_tests/activation.cpp)
- [src/plugins/intel_gpu/tests/functional/shared_tests_instances/skip_tests_config.cpp](src/plugins/intel_gpu/tests/functional/shared_tests_instances/skip_tests_config.cpp)
- [src/plugins/intel_npu/CMakeLists.txt](src/plugins/intel_npu/CMakeLists.txt)
- [src/plugins/intel_npu/cmake/features.cmake](src/plugins/intel_npu/cmake/features.cmake)
- [src/plugins/intel_npu/src/al/include/intel_npu/config/config.hpp](src/plugins/intel_npu/src/al/include/intel_npu/config/config.hpp)
- [src/plugins/intel_npu/src/al/src/config/config.cpp](src/plugins/intel_npu/src/al/src/config/config.cpp)
- [src/plugins/intel_npu/tests/functional/README.md](src/plugins/intel_npu/tests/functional/README.md)
- [src/plugins/intel_npu/tests/functional/behavior/ov_plugin/core_integration.cpp](src/plugins/intel_npu/tests/functional/behavior/ov_plugin/core_integration.cpp)
- [src/plugins/intel_npu/tests/functional/behavior/ov_plugin/internal_properties_tests.cpp](src/plugins/intel_npu/tests/functional/behavior/ov_plugin/internal_properties_tests.cpp)
- [src/plugins/intel_npu/tests/functional/common/functions.cpp](src/plugins/intel_npu/tests/functional/common/functions.cpp)
- [src/plugins/intel_npu/tests/functional/common/npu_test_env_cfg.cpp](src/plugins/intel_npu/tests/functional/common/npu_test_env_cfg.cpp)
- [src/plugins/intel_npu/tests/functional/common/npu_test_env_cfg.hpp](src/plugins/intel_npu/tests/functional/common/npu_test_env_cfg.hpp)
- [src/plugins/intel_npu/tests/functional/internal/backend/zero_device_tests.cpp](src/plugins/intel_npu/tests/functional/internal/backend/zero_device_tests.cpp)
- [src/plugins/intel_npu/tests/functional/main.cpp](src/plugins/intel_npu/tests/functional/main.cpp)
- [src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/compiled_model/properties.cpp](src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/compiled_model/properties.cpp)
- [src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/ov_plugin/core_integration.cpp](src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/ov_plugin/core_integration.cpp)
- [src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/ov_plugin/properties_tests.cpp](src/plugins/intel_npu/tests/functional/shared_tests_instances/behavior/ov_plugin/properties_tests.cpp)
- [src/plugins/intel_npu/tests/functional/shared_tests_instances/skip_tests_config.cpp](src/plugins/intel_npu/tests/functional/shared_tests_instances/skip_tests_config.cpp)
- [src/tests/functional/base_func_tests/include/shared_test_classes/base/ov_behavior_test_utils.hpp](src/tests/functional/base_func_tests/include/shared_test_classes/base/ov_behavior_test_utils.hpp)
- [src/tests/functional/base_func_tests/src/behavior/compiled_model/import_export.cpp](src/tests/functional/base_func_tests/src/behavior/compiled_model/import_export.cpp)
- [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/include/op_impl_check/op_impl_check.hpp](src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/include/op_impl_check/op_impl_check.hpp)
- [src/tests/test_utils/common_test_utils/CMakeLists.txt](src/tests/test_utils/common_test_utils/CMakeLists.txt)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/ov_plugin_cache.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/ov_plugin_cache.hpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/test_enums.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/test_enums.hpp)
- [src/tests/test_utils/common_test_utils/src/node_builders/activation.cpp](src/tests/test_utils/common_test_utils/src/node_builders/activation.cpp)
- [src/tests/test_utils/common_test_utils/src/node_builders/eltwise.cpp](src/tests/test_utils/common_test_utils/src/node_builders/eltwise.cpp)
- [src/tests/test_utils/common_test_utils/src/ov_plugin_cache.cpp](src/tests/test_utils/common_test_utils/src/ov_plugin_cache.cpp)
- [src/tests/test_utils/common_test_utils/src/test_enums.cpp](src/tests/test_utils/common_test_utils/src/test_enums.cpp)
- [src/tests/test_utils/functional_test_utils/include/functional_test_utils/ov_plugin_cache.hpp](src/tests/test_utils/functional_test_utils/include/functional_test_utils/ov_plugin_cache.hpp)

</details>



The OpenVINO testing infrastructure is a multi-layered ecosystem designed to ensure the correctness, performance, and stability of the toolkit across a wide variety of hardware plugins and model formats. It ranges from low-level unit tests to large-scale model hub validation using thousands of real-world deep learning models.

Sources: [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp:20-48]()

---

## Overview of Test Types

OpenVINO categorizes its testing into several distinct domains:

*   **Functional Tests**: Validate the correctness of operation implementations and graph transformations across different plugins. These often utilize shared test classes like `ActivationLayerCPUTest` [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp:20-48]() to ensure consistent behavior across CPU, GPU, and NPU.
*   **Unit Tests**: Low-level tests targeting specific C++ classes or functions.
*   **Conformance Tests**: A specialized suite used to measure the "completeness" of a plugin's implementation against the OpenVINO operation set (opset) and API standards.
*   **Layer Tests**: Focus on individual operations (layers) to verify numerical accuracy and support for various data types and shapes, implemented via frameworks like `PytorchLayerTest` [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:149-160]() and `CommonTFLayerTest` [tests/layer_tests/tensorflow_tests/test_tf_RandomUniform.py:9-17]().
*   **Model Hub Tests**: High-level integration tests that pull models from sources like HuggingFace, TIMM, and TorchVision to ensure end-to-end inference works correctly.
*   **Performance and Stress Tests**: Measure inference latency, throughput, and system stability under sustained load.

Sources: [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp:20-48](), [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:149-160](), [tests/layer_tests/tensorflow_tests/test_tf_RandomUniform.py:9-17]()

---

## Test Organization and Execution

The infrastructure relies on a mix of C++ (GoogleTest) and Python (Pytest) to cover the entire stack.

### Shared Test Infrastructure
To avoid code duplication, functional tests use shared base classes. For example, `ReadIRTest` provides a common foundation for testing models by reading IR files and comparing results against reference tensors [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:31-119](). Reference tests for operations use `CommonReferenceTest` to load networks, fill inputs, and validate blobs [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30](). Helper utilities like `ov::test::utils::create_and_fill_tensor` [src/tests/test_utils/common_test_utils/src/ov_tensor_utils.cpp:24-95]() are used to generate test data for various element types, while python layer tests leverage `SeededRandom` for reproducible test data generation [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:22-34]().

Sources: [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:31-119](), [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30](), [src/tests/test_utils/common_test_utils/src/ov_tensor_utils.cpp:24-95](), [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:22-34]()

### Parallel Execution and Reporting
Due to the massive number of tests, OpenVINO employs a parallel execution runner, `run_parallel.py`. This script manages worker processes using a `TaskManager`, handles timeouts, and aggregates logs [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-241]().

The results are summarized into XML reports using `OpSummary` and `ApiSummary`, which track pass rates, crashes, and hangs for every operation and API entity [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:51-95](), [src/tests/test_utils/functional_test_utils/src/summary/api_summary.cpp:47-107]().

Sources: [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-241](), [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:51-95](), [src/tests/test_utils/functional_test_utils/src/summary/api_summary.cpp:47-107]()

### Managing Known Failures
Known issues and platform-specific limitations are managed via `skip_tests_config.cpp` files. These files use `disabled_test_patterns()` which return a vector of regular expressions to disable tests that are expected to fail due to missing features or bugs. For example, the CPU plugin disables specific `BF16` tests on platforms lacking support [src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:20-25](), while the GPU plugin manages its own set of exclusions for operations like `LSTM`, `Proposal`, or low-precision transformations [src/plugins/intel_gpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:30-85]().

Sources: [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:31-119](), [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30](), [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-241](), [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:51-95](), [src/tests/test_utils/functional_test_utils/src/summary/api_summary.cpp:47-107](), [src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:20-25](), [src/plugins/intel_gpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:30-85]()

---

## Code-to-System Mapping

The following diagram illustrates how the high-level test categories map to specific code entities and execution scripts.

### Test Category to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A[FunctionalAndConformance]
        B[SharedValidationLogic]
        C[ExecutionInfrastructure]
        D[ModelHubTests]
    end

    subgraph CodeEntitySpace
        A --> E[ReadIRTest]
        A --> F[ov_op_conformance_tests]
        A --> G[ov_api_conformance_tests]
        
        B --> H[CommonReferenceTest]
        B --> I[create_and_fill_tensor]
        B --> J[PytorchLayerTest]
        
        C --> K[run_parallel.py]
        C --> L[OpSummary]
        C --> M[TaskManager]

        D --> N[TestTorchConvertModel]
        D --> O[test_hf_transformers.py]
        D --> P[test_timm.py]
        D --> Q[test_torchvision_models.py]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
Sources: [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:31-119](), [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30](), [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-241](), [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:35-95](), [src/tests/test_utils/common_test_utils/src/ov_tensor_utils.cpp:24-95](), [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:149-160]()

---

## Functional and Conformance Tests

The conformance suite is the primary tool for plugin developers to validate their implementation against the OpenVINO specification. It includes OP conformance, API conformance, and subgraph extraction tools.

For details, see [Functional and Conformance Tests](#11.1).

Sources: [src/tests/functional/plugin/conformance/test_runner/README.md:5-23]()

---

## Model Hub and Layer Tests

These tests ensure that OpenVINO can handle the breadth of the deep learning ecosystem through automated model pulling from public hubs and detailed single-layer isolation frameworks. This includes testing models from HuggingFace Transformers, TIMM, TorchVision, Detectron2, JAX, and GGUF models. Specific LLM accuracy conformance tests and validation for SDPA/PagedAttention and stateful transformations are also covered.

For details, see [Model Hub and Layer Tests](#11.2).

Sources: [src/plugins/intel_cpu/tests/functional/custom/single_layer_tests/classes/activation.cpp:50-135](), [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:1-624]()

---

## Test Infrastructure Components

The following table summarizes key utility classes and scripts used across the testing infrastructure:

| Component | File Path | Role |
| :--- | :--- | :--- |
| `TaskManager` | `run_parallel.py` | Manages the lifecycle of parallel test processes [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-200]() |
| `OpSummary` | `op_summary.cpp` | Collects and serializes operation pass/fail statistics [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:35-60]() |
| `ApiSummary` | `api_summary.cpp` | Collects and serializes API entity pass/fail statistics [src/tests/test_utils/functional_test_utils/src/summary/api_summary.cpp:35-60]() |
| `ReadIRTest` | `read_ir.cpp` | C++ class for executing OpenVINO IR models in conformance [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:125-150]() |
| `CommonReferenceTest` | `base_reference_test.cpp` | Base class for reference operation validation [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30]() |
| `disabled_test_patterns` | `skip_tests_config.cpp` | Mechanism to filter out known failing tests [src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:20-30]() |
| `create_and_fill_tensor` | `ov_tensor_utils.cpp` | Utility to create and fill `ov::Tensor` with various data types and ranges [src/tests/test_utils/common_test_utils/src/ov_tensor_utils.cpp:24-50]() |
| `PytorchLayerTest` | `pytorch_layer_test_class.py` | Base class for PyTorch layer tests, handling model execution and comparison [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:149-180]() |

Sources: [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:175-241](), [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:35-95](), [src/tests/test_utils/functional_test_utils/src/summary/api_summary.cpp:35-107](), [src/tests/functional/plugin/conformance/test_runner/op_conformance_runner/src/read_ir/read_ir.cpp:125-150](), [src/plugins/template/tests/functional/op_reference/base_reference_test.cpp:15-30](), [src/plugins/intel_cpu/tests/functional/shared_tests_instances/skip_tests_config.cpp:20-25](), [src/tests/test_utils/common_test_utils/src/ov_tensor_utils.cpp:24-95](), [tests/layer_tests/pytorch_tests/pytorch_layer_test_class.py:149-180]()

### Conformance Execution Flow
```mermaid
sequenceDiagram
    participant User as "run_conformance.py"
    participant Runner as "run_parallel.py"
    participant Bin as "ov_op_conformance_tests"
    participant Summary as "OpSummary"

    User->>Runner: "Start parallel execution"
    Runner->>Bin: "Spawn worker process via TaskManager"
    Bin->>Summary: "getInstance().updateOPsStats(status)"
    Bin-->>Runner: "Process exit"
    Runner->>User: "Aggregate XML results and merge"
```
Sources: [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_conformance.py:89-120](), [src/tests/test_utils/functional_test_utils/layer_tests_summary/run_parallel.py:207-241](), [src/tests/test_utils/functional_test_utils/src/summary/op_summary.cpp:51-95]()

---

