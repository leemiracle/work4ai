<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 9 Performance Tuning and Profiling · fetched 2026-11-28 -->

# Performance Tuning and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/pkgci/README.md](build_tools/pkgci/README.md)
- [build_tools/pkgci/bisect/README.md](build_tools/pkgci/bisect/README.md)
- [build_tools/pkgci/bisect/bisect_example_timestamp.sh](build_tools/pkgci/bisect/bisect_example_timestamp.sh)
- [build_tools/pkgci/bisect/bisect_packages.py](build_tools/pkgci/bisect/bisect_packages.py)
- [build_tools/pkgci/setup_venv.py](build_tools/pkgci/setup_venv.py)
- [build_tools/third_party/tracy/CMakeLists.txt](build_tools/third_party/tracy/CMakeLists.txt)
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir](compiler/plugins/target/ROCM/builtins/tuning/test/spec_gfx942.mlir)
- [compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir](compiler/plugins/target/ROCM/test/default_tuning_specs_amdgpu.mlir)
- [compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir](compiler/plugins/target/ROCM/test/lowering_strategy_from_tuning_spec.mlir)
- [compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir](compiler/plugins/target/ROCM/test/tuning_spec_mmt_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir](compiler/src/iree/compiler/Codegen/Common/GPU/test/transform_gpu_reduce_bank_conflicts.mlir)
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp](compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/external_strategy_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/link_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir](compiler/src/iree/compiler/Codegen/Common/test/lowering_config_interpreter.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_tuning_specs_invalid_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/materialize_user_config_from_tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir](compiler/src/iree/compiler/Codegen/Common/test/tuning_spec_default.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir](compiler/src/iree/compiler/Codegen/Common/test/verify_tuning_specs.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.cpp)
- [compiler/src/iree/compiler/Utils/TracingUtils.h](compiler/src/iree/compiler/Utils/TracingUtils.h)
- [docs/website/docs/developers/debugging/compile-time-regressions.md](docs/website/docs/developers/debugging/compile-time-regressions.md)
- [docs/website/docs/developers/debugging/sanitizers.md](docs/website/docs/developers/debugging/sanitizers.md)
- [docs/website/docs/developers/performance/profiling-with-tracy.md](docs/website/docs/developers/performance/profiling-with-tracy.md)
- [docs/website/docs/reference/tuning.md](docs/website/docs/reference/tuning.md)
- [runtime/src/iree/base/tracing.h](runtime/src/iree/base/tracing.h)
- [runtime/src/iree/base/tracing/BUILD.bazel](runtime/src/iree/base/tracing/BUILD.bazel)
- [runtime/src/iree/base/tracing/CMakeLists.txt](runtime/src/iree/base/tracing/CMakeLists.txt)
- [runtime/src/iree/base/tracing/console.c](runtime/src/iree/base/tracing/console.c)
- [runtime/src/iree/base/tracing/console.h](runtime/src/iree/base/tracing/console.h)
- [runtime/src/iree/base/tracing/tracy.cc](runtime/src/iree/base/tracing/tracy.cc)
- [runtime/src/iree/base/tracing/tracy.h](runtime/src/iree/base/tracing/tracy.h)
- [tests/e2e/rocm_specific/lds_matmul.mlir](tests/e2e/rocm_specific/lds_matmul.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_punet_mi300.mlir)
- [tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir](tests/external/iree-test-suites/test_suite_files/attention_and_matmul_spec_unet_fp16_mi308.mlir)

</details>



This page provides a high-level overview of IREE's infrastructure for performance tuning and profiling. Achieving optimal performance for machine learning models on diverse hardware requires careful optimization. IREE offers several mechanisms to facilitate this, including a robust tuning specification system for GPU-specific optimizations and an integration with the Tracy profiler for detailed runtime analysis.

For detailed information on specific topics, please refer to the linked child pages.

## Tuning Specifications and User Configs

IREE employs a sophisticated tuning specification system to guide the compilation process for optimal performance on target hardware, especially GPUs. This system allows for overriding default heuristics with hand-tuned configurations for specific operations and hardware architectures.

At its core, the system uses MLIR files such as `iree_default_tuning_spec_gfx942.mlir` which define named transform sequences annotated with `compilation_info` and `decomposition_config` attributes for operations like matmul and attention [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:8-115](). These tuning specs are created as MLIR modules with transform dialect annotations that specify precise lowering and codegen parameters tuned for the target GPU architecture.

During compilation, passes such as `MaterializeTuningSpecsPass` and `MaterializeUserConfigsPass` load and apply these tuning specifications, either the defaults embedded in the compiler or user-provided configs, integrating them into the compilation pipeline and overriding default heuristics when applicable [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178](). The framework supports linking multiple tuning specs together (`linkTuningSpecs`) and performs SMT-based constraint insertion and verification to ensure correctness and performance. The ongoing evolution leverages the MLIR Transform Dialect to express tuning strategies declaratively and flexibly.

This system is critical for optimizing kernels on GPUs, where parameters such as tile sizes, workgroup and subgroup sizes, MMA layout attributes, and operand promotion impose significant performance trade-offs.

For details, see [Tuning Specifications and User Configs](#9.1).

---

### Tuning Workflow Overview

```mermaid
graph TD
    A[MLIR Input Module] --> B{MaterializeTuningSpecsPass}
    B --> C{MaterializeUserConfigsPass}
    C --> D[Apply Tuning Specs & User Configs]
    D --> E[Code Generation Pipeline]
    E --> F[Optimized Executable Artifact]

    subgraph Tuning Specs & Configs
        TS1[Default Tuning Spec e.g. iree_default_tuning_spec_gfx942.mlir]
        TS2[User Config Tuning Specs]
    end

    TS1 --> B
    TS2 --> C

    style A fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
*Title: IREE Tuning Specification Workflow*

Sources:  
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:8-115]()  
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178]()  
- [docs/website/docs/reference/tuning.md:10-38]()

## Tracy Profiling and Runtime Tracing

To gain visibility into runtime performance, IREE integrates with the Tracy profiler, a dual instrumentation and sampling based profiler that can record detailed execution timelines, call stacks, GPU events, and resource usage.

Instrumentation macros like `IREE_TRACE_ZONE_BEGIN` and `IREE_TRACE_ZONE_END` are defined in `runtime/src/iree/base/tracing.h` to annotate code regions for profiling, enabling selective and efficient zone marking throughout the runtime and driver code [runtime/src/iree/base/tracing.h:41-87](). The core Tracy client instrumentation is included textually in `runtime/src/iree/base/tracing/tracy.cc`, which manages trace event serialization and communication with the Tracy server [runtime/src/iree/base/tracing/tracy.cc:1-177](). The header `runtime/src/iree/base/tracing/tracy.h` configures Tracy for IREE's specific features such as callstack capturing, fiber support, and integration with GPU timing [runtime/src/iree/base/tracing/tracy.h:1-162]().

Users enable profiling by building IREE with the `IREE_TRACING_PROVIDER` CMake option, which includes the Tracy code and hooks throughout the runtime. The standalone `iree-tracy-capture` tool, built from sources in `build_tools/third_party/tracy/`, is used to receive and store profiling data from instrumented IREE programs [build_tools/third_party/tracy/CMakeLists.txt:148-154]().

GPU tracing support extends into IREE's drivers such as the Vulkan HAL driver, which insert GPU-specific timeline markers and performance events that Tracy can interpret [runtime/src/iree/hal/drivers/vulkan/tracing.cc]. The compiler also features tracing utilities for pass-level instrumentation [compiler/src/iree/compiler/Utils/TracingUtils.h](), facilitating end-to-end profiling including the compilation pipeline.

A comprehensive developer guide is available that explains how to build, run, capture, and analyze Tracy profiles for IREE workloads, emphasizing features like remote profiling support, symbolization, and callstack capture [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]().

For details, see [Tracy Profiling and Runtime Tracing](#9.2).

---

### Tracy Integration Architecture

```mermaid
graph TD
    UserApp[IREE Application (e.g. iree-run-module)] --> Macros[IREE_TRACING_* Macros]
    Macros --> TracingImpl[runtime/src/iree/base/tracing/tracy.cc]
    TracingImpl --> TracyLib[Tracy Profiler Library]
    TracyLib --> CaptureTool[iree-tracy-capture Tool]

    VulkanDriver[Vulkan HAL Driver] --> VulkanTracing[runtime/src/iree/hal/drivers/vulkan/tracing.cc]
    VulkanTracing --> TracingImpl

    Compiler[MLIR Compiler] --> CompilerTracing[compiler/src/iree/compiler/Utils/TracingUtils.h]
    CompilerTracing --> TracingImpl

    style UserApp fill:#ace,stroke:#333,stroke-width:2px
    style CaptureTool fill:#ace,stroke:#333,stroke-width:2px
```
*Title: IREE Tracy Profiling Integration*

Sources:  
- [runtime/src/iree/base/tracing.h:41-87]()  
- [runtime/src/iree/base/tracing/tracy.cc:1-177]()  
- [runtime/src/iree/base/tracing/tracy.h:1-162]()  
- [build_tools/third_party/tracy/CMakeLists.txt:148-154]()  
- [runtime/src/iree/hal/drivers/vulkan/tracing.cc]()  
- [compiler/src/iree/compiler/Utils/TracingUtils.h]()  
- [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]()  

---

## Overview of GPU-Specific Performance Workflows

The tuning specification system is especially vital for GPUs where many hardware-specific parameters influence performance. For AMD ROCm targets, hand-crafted tuning specs like `iree_default_tuning_spec_gfx942.mlir` provide carefully selected tile sizes, MMA layouts, and workgroup sizes based on empirical benchmarks [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir]().

These tuning specs encode configurations for compute shaders such as specialized MMA intrinsic usage (e.g. `MFMA_F32_16x16x16_F16`) and operand promotion strategies to optimize memory bandwidth and compute balance. The tuning workflow matches specific matmul or attention operations based on their dimension sizes and element types, applying tuned lowering configurations that enable usage of efficient hardware instructions and data layouts.

Tuning specs are applied as part of the transform dialect pipeline and materialization passes integrate them with user tuning configs, ensuring overrides are respected and SMT constraints are satisfied. This interplay between tuning specs, transform dialect, and passes allows fine-grained control over GPU kernel generation and performance.

For details on the tuning spec system, usage, and user config workflows, see [Tuning Specifications and User Configs](#9.1).

---

# Summary

IREE’s performance tuning and profiling infrastructure are essential components enabling high-performance execution across diverse hardware. The tuning specification system offers a powerful way to override default compilation heuristics with hardware- and workload-specific configurations, particularly for GPUs. Complementing this, IREE's Tracy integration provides rich runtime tracing and profiling capabilities to identify and address performance bottlenecks through detailed telemetry.

Together, these systems provide a feedback loop for continuous optimization from compilation through execution, empowering developers and integrators to tune their workloads effectively.

---

## Child Pages

- [Tuning Specifications and User Configs](#9.1)  
- [Tracy Profiling and Runtime Tracing](#9.2)  

---

Sources:  
- [compiler/plugins/target/ROCM/builtins/tuning/iree_default_tuning_spec_gfx942.mlir:1-115]()  
- [compiler/src/iree/compiler/Codegen/Common/MaterializeUserConfigs.cpp:156-178]()  
- [docs/website/docs/reference/tuning.md:10-38]()  
- [runtime/src/iree/base/tracing.h:41-87]()  
- [runtime/src/iree/base/tracing/tracy.cc:1-177]()  
- [runtime/src/iree/base/tracing/tracy.h:1-162]()  
- [build_tools/third_party/tracy/CMakeLists.txt:148-154]()  
- [docs/website/docs/developers/performance/profiling-with-tracy.md:1-175]()

---

