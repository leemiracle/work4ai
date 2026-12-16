<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 5 Intel GPU Plugin · fetched 2026-11-17 -->

# Intel GPU Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/inference/include/openvino/runtime/intel_gpu/properties.hpp](src/inference/include/openvino/runtime/intel_gpu/properties.hpp)
- [src/plugins/intel_gpu/docs/gpu_debug_utils.md](src/plugins/intel_gpu/docs/gpu_debug_utils.md)
- [src/plugins/intel_gpu/docs/gpu_plugin_unit_test.md](src/plugins/intel_gpu/docs/gpu_plugin_unit_test.md)
- [src/plugins/intel_gpu/include/intel_gpu/graph/program.hpp](src/plugins/intel_gpu/include/intel_gpu/graph/program.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/compiled_model.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/compiled_model.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/graph.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/graph.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/plugin.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/plugin.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/primitives_list.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/primitives_list.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/program_builder.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/program_builder.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/execution_config.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/execution_config.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/internal_properties.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/internal_properties.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/options.inl](src/plugins/intel_gpu/include/intel_gpu/runtime/options.inl)
- [src/plugins/intel_gpu/sources.cmake](src/plugins/intel_gpu/sources.cmake)
- [src/plugins/intel_gpu/src/graph/debug_helper.cpp](src/plugins/intel_gpu/src/graph/debug_helper.cpp)
- [src/plugins/intel_gpu/src/graph/program.cpp](src/plugins/intel_gpu/src/graph/program.cpp)
- [src/plugins/intel_gpu/src/graph/registry/registry.hpp](src/plugins/intel_gpu/src/graph/registry/registry.hpp)
- [src/plugins/intel_gpu/src/graph/sources.cmake](src/plugins/intel_gpu/src/graph/sources.cmake)
- [src/plugins/intel_gpu/src/kernel_selector/common_types.h](src/plugins/intel_gpu/src/kernel_selector/common_types.h)
- [src/plugins/intel_gpu/src/plugin/compiled_model.cpp](src/plugins/intel_gpu/src/plugin/compiled_model.cpp)
- [src/plugins/intel_gpu/src/plugin/graph.cpp](src/plugins/intel_gpu/src/plugin/graph.cpp)
- [src/plugins/intel_gpu/src/plugin/plugin.cpp](src/plugins/intel_gpu/src/plugin/plugin.cpp)
- [src/plugins/intel_gpu/src/plugin/program_builder.cpp](src/plugins/intel_gpu/src/plugin/program_builder.cpp)
- [src/plugins/intel_gpu/src/plugin/transformations/force_fp32_selective.cpp](src/plugins/intel_gpu/src/plugin/transformations/force_fp32_selective.cpp)
- [src/plugins/intel_gpu/src/plugin/transformations/force_fp32_selective.hpp](src/plugins/intel_gpu/src/plugin/transformations/force_fp32_selective.hpp)
- [src/plugins/intel_gpu/src/plugin/transformations/l2_norm_to_rms.cpp](src/plugins/intel_gpu/src/plugin/transformations/l2_norm_to_rms.cpp)
- [src/plugins/intel_gpu/src/plugin/transformations/l2_norm_to_rms.hpp](src/plugins/intel_gpu/src/plugin/transformations/l2_norm_to_rms.hpp)
- [src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp](src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp)
- [src/plugins/intel_gpu/src/runtime/execution_config.cpp](src/plugins/intel_gpu/src/runtime/execution_config.cpp)
- [src/plugins/intel_gpu/tests/functional/behavior/compatibility_string.cpp](src/plugins/intel_gpu/tests/functional/behavior/compatibility_string.cpp)
- [src/plugins/intel_gpu/tests/functional/behavior/properties.cpp](src/plugins/intel_gpu/tests/functional/behavior/properties.cpp)
- [src/plugins/intel_gpu/tests/functional/behavior/weight_context.cpp](src/plugins/intel_gpu/tests/functional/behavior/weight_context.cpp)
- [src/plugins/intel_gpu/tests/functional/subgraph_tests/l2_norm_to_rms.cpp](src/plugins/intel_gpu/tests/functional/subgraph_tests/l2_norm_to_rms.cpp)
- [src/plugins/intel_gpu/tests/unit/module_tests/execution_config_test.cpp](src/plugins/intel_gpu/tests/unit/module_tests/execution_config_test.cpp)
- [src/plugins/intel_gpu/tests/unit/sources.cmake](src/plugins/intel_gpu/tests/unit/sources.cmake)
- [src/plugins/intel_gpu/tests/unit/transformations/force_fp32_selective_test.cpp](src/plugins/intel_gpu/tests/unit/transformations/force_fp32_selective_test.cpp)
- [src/plugins/intel_gpu/tests/unit/transformations/l2_norm_to_rms_test.cpp](src/plugins/intel_gpu/tests/unit/transformations/l2_norm_to_rms_test.cpp)
- [src/plugins/intel_gpu/tests/unit/transformations/xattention_kv_cache_transform_test.cpp](src/plugins/intel_gpu/tests/unit/transformations/xattention_kv_cache_transform_test.cpp)

</details>



## Purpose and Scope

This page provides an architectural overview of the Intel GPU plugin for OpenVINO, located at `src/plugins/intel_gpu/` [src/plugins/intel_gpu/src/graph/program.cpp:157-184](). The plugin targets Intel GPU hardware and is built on the `cldnn` (Compute Library for Deep Neural Networks) internal framework. It covers how an OpenVINO model travels from the plugin API through program compilation, graph optimization, and network execution down to OpenCL kernel dispatch and oneDNN primitive calls.

As a parent architectural page, it summarizes the major subsystems, which are fully detailed in the corresponding child pages:
- [GPU Plugin and Execution Configuration](#5.1) — Plugin entry points, `ExecutionConfig`, `RemoteContextImpl`, debugging flags, and weightless caching.
- [GPU Program Compilation and Network Execution](#5.2) — `cldnn::program` build passes, `cldnn::network` lifecycle, `primitive_inst` runtime execution, and stateful/KV-cache flows.
- [GPU Layout Optimization and Primitive Fusing](#5.3) — `layout_optimizer` format heuristics, `program_node` structures, fusing passes, and oneDNN base integration.
- [GPU Transformation Pipeline](#5.4) — `TransformationsPipeline::apply`, LPT, GPU-specific transformations, and `primitives_list.hpp` factory registration.
- [GPU Buffer and Memory Management](#5.5) — `prepare_buffer_fusing`, `memory_pool`, USM allocation layers, and dynamic shape memory handling.
- [GPU Kernel Implementations](#5.6) — `kernel_selector` code generation, tiled GEMM/fully_connected kernels, attention kernels, and oneDNN GPU integration.

Sources: [src/plugins/intel_gpu/src/graph/program.cpp:157-184](), [src/plugins/intel_gpu/src/plugin/plugin.cpp:135-162]()

---

## Layered Architecture and Code Entities

The plugin has a clear layered structure mapping high-level OpenVINO API objects to `cldnn` execution entities and backend runtimes.

**Diagram: GPU Plugin Layered Architecture and Code Mapping**
```mermaid
graph TD
    subgraph OpenVINO API
        A["ov::Core"]
        B["ov::IPlugin"]
    end
    subgraph GPU Plugin Space
        C["ov::intel_gpu::Plugin\n(plugin.cpp)"]
        D["ov::intel_gpu::CompiledModel\n(compiled_model.cpp)"]
        E["ov::intel_gpu::TransformationsPipeline\n(transformations_pipeline.cpp)"]
    end
    subgraph CLDNN Core Framework
        F["cldnn::program\n(program.cpp)"]
        G["cldnn::network\n(network.cpp)"]
        H["cldnn::primitive_inst\n(primitive_inst.h)"]
        I["cldnn::kernels_cache\n(kernels_cache.hpp)"]
    end
    subgraph Hardware Runtime
        J["OpenCL / oneDNN Runtime"]
    end

    A --> B
    B --> C
    C --> E
    C --> D
    E --> F
    D --> G
    F --> G
    G --> H
    H --> I
    I --> J
```
Sources: [src/plugins/intel_gpu/src/graph/program.cpp:146-184](), [src/plugins/intel_gpu/src/plugin/plugin.cpp:164-171](), [src/plugins/intel_gpu/src/plugin/compiled_model.cpp:56-78]()

---

## Major Components

The table below maps the main named components to their source files and roles.

| Component | Class / Namespace | File | Role |
|---|---|---|---|
| Plugin entry point | `ov::intel_gpu::Plugin` | [src/plugins/intel_gpu/src/plugin/plugin.cpp:96-100]() | `compile_model`, `import_model`, `create_context`, property management |
| Compiled model holder | `ov::intel_gpu::CompiledModel` | [src/plugins/intel_gpu/src/plugin/compiled_model.cpp:56-78]() | Owns `cldnn::network` instances per stream, exports model |
| Execution config | `ov::intel_gpu::ExecutionConfig` | [src/plugins/intel_gpu/src/runtime/execution_config.cpp:148-176]() | All tunable options; finalized before compilation |
| Graph transformations | `ov::intel_gpu::TransformationsPipeline` | [src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp:5-170]() | Converts OpenVINO ops to GPU-friendly form before cldnn build |
| Remote context | `ov::intel_gpu::RemoteContextImpl` | [src/plugins/intel_gpu/src/runtime/execution_config.cpp:173-176]() | Wraps an OpenCL context; manages USM memory |
| cldnn program | `cldnn::program` | [src/plugins/intel_gpu/src/graph/program.cpp:157-184]() | Runs all optimization passes; compiles kernels |
| cldnn network | `cldnn::network` | [src/plugins/intel_gpu/src/graph/network.cpp:83-99]() | Allocates memory; drives per-inference execution |
| Kernels cache | `cldnn::kernels_cache` | [src/plugins/intel_gpu/src/graph/program.cpp:94-94]() | Batches and compiles OpenCL kernels; cache on disk |

Sources: [src/plugins/intel_gpu/src/plugin/plugin.cpp:96-100](), [src/plugins/intel_gpu/src/plugin/compiled_model.cpp:56-78](), [src/plugins/intel_gpu/src/runtime/execution_config.cpp:148-176](), [src/plugins/intel_gpu/src/graph/program.cpp:94-184](), [src/plugins/intel_gpu/src/graph/network.cpp:83-99]()

---

## Compile-Time vs. Run-Time Split

The GPU plugin separates model compilation from inference execution clearly.

**Diagram: compile_model and infer Data Flow**
```mermaid
sequenceDiagram
    participant Core as "ov::Core"
    participant Plugin as "Plugin::compile_model()"
    participant TP as "TransformationsPipeline::apply()"
    participant Prog as "cldnn::program::build_program()"
    participant Net as "Graph::Graph()"
    participant NetExec as "cldnn::network::execute()"

    Core->>Plugin: compile_model(model, config)
    Plugin->>TP: apply(cloned_model)
    TP-->>Plugin: transformed model
    Plugin->>Prog: build_program()
    Prog-->>Plugin: program::ptr
    Plugin->>Net: Graph(model, context, config)
    Net-->>Plugin: CompiledModel
    Core->>NetExec: execute()
```
Sources: [src/plugins/intel_gpu/src/graph/program.cpp:157-184](), [src/plugins/intel_gpu/src/plugin/plugin.cpp:164-171](), [src/plugins/intel_gpu/src/plugin/compiled_model.cpp:56-78]()

---

## Major Subsystems Overview

### GPU Plugin and Execution Configuration (#5.1)
Covers the `Plugin` public interface methods (`compile_model`, `import_model`, `create_context`, properties) and the `ExecutionConfig` mechanism defined via macros in `options.inl` [src/plugins/intel_gpu/include/intel_gpu/runtime/options.inl:20-64](). It manages hint applications, fallback behaviors, properties serialization, and weightless caching attributes via `ov::WeightlessCacheAttribute` [src/plugins/intel_gpu/src/plugin/plugin.cpp:118-147]().
Sources: [src/plugins/intel_gpu/src/plugin/plugin.cpp:102-162](), [src/plugins/intel_gpu/include/intel_gpu/runtime/options.inl:20-64]()

### GPU Program Compilation and Network Execution (#5.2)
Details `cldnn::program` construction and its optimization pass pipelines, `cldnn::network` stream management, memory pool allocation, and runtime primitive instances [src/plugins/intel_gpu/src/graph/program.cpp:157-184](). Also handles stateful execution models such as `read_value`, `assign`, loop primitives, and KV-cache updates.
Sources: [src/plugins/intel_gpu/src/graph/program.cpp:157-184](), [src/plugins/intel_gpu/src/plugin/graph.cpp:83-100]()

### GPU Layout Optimization and Primitive Fusing (#5.3)
Describes layout optimizer format selection heuristics for convolutions and fully-connected layers, program node graph topologies, and core optimization passes including primitive fusing, reorder insertions/removal, and oneDNN interop integration.
Sources: [src/plugins/intel_gpu/src/graph/program.cpp:173-184](), [src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp:1-45]()

### GPU Transformation Pipeline (#5.4)
Documents `TransformationsPipeline::apply` execution flows covering pre-LPT transformations, low-precision quantization passes, graph optimizations, and GPU-specific transformations (such as `SDPAToVLSDPA`, MOE fusion, and FC conversions) alongside the `primitives_list.hpp` factory registration macro mechanism [src/plugins/intel_gpu/src/plugin/plugin.cpp:86-100]().
Sources: [src/plugins/intel_gpu/src/plugin/plugin.cpp:86-100](), [src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp:1-45]()

### GPU Buffer and Memory Management (#5.5)
Covers in-place buffer optimizations via buffer fusing, memory dependency tracking, memory pool allocation strategies, and the OpenCL / Level Zero USM runtime layer supporting dynamic reshape/crop/reorder operations.
Sources: [src/plugins/intel_gpu/src/runtime/execution_config.cpp:173-176](), [src/plugins/intel_gpu/src/plugin/program_builder.cpp:65-131]()

### GPU Kernel Implementations (#5.6)
Explains the kernel selector framework and JIT code generation, specialized primitive implementations like fully connected tiled kernels, attention kernels (SDPA, PagedAttention OCL/CM), and oneDNN GPU integration.
Sources: [src/plugins/intel_gpu/src/graph/program.cpp:94-98](), [src/plugins/intel_gpu/src/plugin/transformations_pipeline.cpp:21-25]()

---

## Directory Structure

```
src/plugins/intel_gpu/
├── include/intel_gpu/
│   ├── primitives/         # Primitive descriptor headers
│   ├── graph/              # program.hpp, network.hpp
│   └── runtime/            # engine.hpp, memory.hpp, execution_config.hpp, options.inl
├── src/
│   ├── plugin/             # Plugin, CompiledModel, TransformationsPipeline
│   │   └── transformations/  # GPU-specific OV passes
│   ├── graph/
│   │   ├── program.cpp     # cldnn::program build pipeline
│   │   ├── network.cpp     # cldnn::network execution
│   │   └── impls/          # OpenCL, oneDNN, CPU, and common implementations
│   └── runtime/
│       ├── execution_config.cpp
│       └── memory_pool.cpp
```

Sources: [src/plugins/intel_gpu/src/graph/program.cpp:157-184]()

---

