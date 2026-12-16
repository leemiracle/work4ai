<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 4 Intel CPU Plugin · fetched 2026-11-17 -->

# Intel CPU Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/transformations/include/ov_ops/type_relaxed.hpp](src/common/transformations/include/ov_ops/type_relaxed.hpp)
- [src/inference/src/dev/threading/cpu_message.cpp](src/inference/src/dev/threading/cpu_message.cpp)
- [src/plugins/intel_cpu/src/.clang-tidy](src/plugins/intel_cpu/src/.clang-tidy)
- [src/plugins/intel_cpu/src/async_infer_request.cpp](src/plugins/intel_cpu/src/async_infer_request.cpp)
- [src/plugins/intel_cpu/src/async_infer_request.h](src/plugins/intel_cpu/src/async_infer_request.h)
- [src/plugins/intel_cpu/src/compiled_model.cpp](src/plugins/intel_cpu/src/compiled_model.cpp)
- [src/plugins/intel_cpu/src/compiled_model.h](src/plugins/intel_cpu/src/compiled_model.h)
- [src/plugins/intel_cpu/src/config.cpp](src/plugins/intel_cpu/src/config.cpp)
- [src/plugins/intel_cpu/src/config.h](src/plugins/intel_cpu/src/config.h)
- [src/plugins/intel_cpu/src/cpu_memory.cpp](src/plugins/intel_cpu/src/cpu_memory.cpp)
- [src/plugins/intel_cpu/src/cpu_memory.h](src/plugins/intel_cpu/src/cpu_memory.h)
- [src/plugins/intel_cpu/src/cpu_types.cpp](src/plugins/intel_cpu/src/cpu_types.cpp)
- [src/plugins/intel_cpu/src/cpu_types.h](src/plugins/intel_cpu/src/cpu_types.h)
- [src/plugins/intel_cpu/src/dnnl_scratch_pad.h](src/plugins/intel_cpu/src/dnnl_scratch_pad.h)
- [src/plugins/intel_cpu/src/emitters/plugin/x64/utils.cpp](src/plugins/intel_cpu/src/emitters/plugin/x64/utils.cpp)
- [src/plugins/intel_cpu/src/emitters/plugin/x64/utils.hpp](src/plugins/intel_cpu/src/emitters/plugin/x64/utils.hpp)
- [src/plugins/intel_cpu/src/extension.cpp](src/plugins/intel_cpu/src/extension.cpp)
- [src/plugins/intel_cpu/src/graph_context.cpp](src/plugins/intel_cpu/src/graph_context.cpp)
- [src/plugins/intel_cpu/src/graph_context.h](src/plugins/intel_cpu/src/graph_context.h)
- [src/plugins/intel_cpu/src/memory_control.cpp](src/plugins/intel_cpu/src/memory_control.cpp)
- [src/plugins/intel_cpu/src/memory_control.hpp](src/plugins/intel_cpu/src/memory_control.hpp)
- [src/plugins/intel_cpu/src/nodes/input.cpp](src/plugins/intel_cpu/src/nodes/input.cpp)
- [src/plugins/intel_cpu/src/nodes/kernels/aarch64/sve_utils.hpp](src/plugins/intel_cpu/src/nodes/kernels/aarch64/sve_utils.hpp)
- [src/plugins/intel_cpu/src/nodes/kernels/scaled_attn/paged_attn_kernel.hpp](src/plugins/intel_cpu/src/nodes/kernels/scaled_attn/paged_attn_kernel.hpp)
- [src/plugins/intel_cpu/src/nodes/kernels/x64/jit_kernel.hpp](src/plugins/intel_cpu/src/nodes/kernels/x64/jit_kernel.hpp)
- [src/plugins/intel_cpu/src/nodes/matrix_nms.cpp](src/plugins/intel_cpu/src/nodes/matrix_nms.cpp)
- [src/plugins/intel_cpu/src/nodes/multiclass_nms.cpp](src/plugins/intel_cpu/src/nodes/multiclass_nms.cpp)
- [src/plugins/intel_cpu/src/nodes/non_max_suppression.cpp](src/plugins/intel_cpu/src/nodes/non_max_suppression.cpp)
- [src/plugins/intel_cpu/src/nodes/non_zero.cpp](src/plugins/intel_cpu/src/nodes/non_zero.cpp)
- [src/plugins/intel_cpu/src/nodes_factory.cpp](src/plugins/intel_cpu/src/nodes_factory.cpp)
- [src/plugins/intel_cpu/src/plugin.cpp](src/plugins/intel_cpu/src/plugin.cpp)
- [src/plugins/intel_cpu/src/plugin.h](src/plugins/intel_cpu/src/plugin.h)
- [src/plugins/intel_cpu/src/shape_inference/shape_inference.cpp](src/plugins/intel_cpu/src/shape_inference/shape_inference.cpp)
- [src/plugins/intel_cpu/src/shape_inference/static_shape.cpp](src/plugins/intel_cpu/src/shape_inference/static_shape.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/behavior/ov_executable_network/properties.cpp](src/plugins/intel_cpu/tests/functional/custom/behavior/ov_executable_network/properties.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/behavior/ov_plugin/properties.cpp](src/plugins/intel_cpu/tests/functional/custom/behavior/ov_plugin/properties.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/extension/extension.cpp](src/plugins/intel_cpu/tests/functional/custom/extension/extension.cpp)
- [src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/common/matrix_nms_zero_boxes.cpp](src/plugins/intel_cpu/tests/functional/custom/subgraph_tests/src/common/matrix_nms_zero_boxes.cpp)
- [src/plugins/intel_cpu/tests/functional/shared_tests_instances/behavior/compiled_model/cpu_reservation_test.cpp](src/plugins/intel_cpu/tests/functional/shared_tests_instances/behavior/compiled_model/cpu_reservation_test.cpp)
- [src/plugins/intel_cpu/tests/functional/shared_tests_instances/behavior/compiled_model/import_export.cpp](src/plugins/intel_cpu/tests/functional/shared_tests_instances/behavior/compiled_model/import_export.cpp)

</details>



This page provides an overview of the Intel CPU plugin (`src/plugins/intel_cpu/`), which is responsible for compiling and executing OpenVINO models on general-purpose CPUs [src/plugins/intel_cpu/src/plugin.cpp:1-50](). It covers plugin entry points, core subsystems (configuration, graph lifecycle, node execution, transformation pipeline, JIT emitters, and threading), and the supported CPU ISA families [src/plugins/intel_cpu/src/plugin.cpp:71-114]().

For details on individual subsystems, see the child pages:
- [CPU Plugin Configuration and Compilation](#4.1) — Document the `Plugin` class entry points (`compile_model`, `import_model`, `query_model`, `set`/`get_property`), the `Config` structure and `readProperties`, CPU topology detection on Linux/Windows/macOS, stream and thread calculation (`get_streams_info_table`), `IStreamsExecutor` configuration, and `CompiledModel` creation [src/plugins/intel_cpu/src/plugin.cpp:234-450](), [src/plugins/intel_cpu/src/config.cpp:37-208]().
- [CPU Graph and Node Execution](#4.2) — Document the `Graph` class lifecycle: `Replicate`, `Configure` (`GraphOptimizer`, descriptor selection, `ResolveEdgeConflicts`), `Activate` (memory allocation, `CreatePrimitivesAndExecConstants`), and `Infer` modes [src/plugins/intel_cpu/src/graph.cpp:112-204](), [src/plugins/intel_cpu/src/graph_optimizer.cpp:88-195](). Cover the `Node` base class, primitive descriptor selection, `ExecutorFactory`, oneDNN/ACL/KleidiAI executors, `DnnlPostOpsComposer` fusion, and graph dumping/debug capabilities [src/plugins/intel_cpu/src/node.h:94-177](), [src/plugins/intel_cpu/src/node.cpp:76-134]().
- [CPU Transformation Pipeline](#4.3) — Document the `Transformations` class and its phases: `UpToLpt`, `Lpt`, `PostLpt`, `CpuSpecificOpSet`, and `Snippets` [src/plugins/intel_cpu/src/plugin.cpp:61-62](). Explain the `CPUTargetMachine`, `CPUGenerator`, `brgemm` kernel executors, and how snippets JIT compilation works across x64, AArch64, and RISC-V64, plus the `snippets_mark_skipped` pass.
- [CPU JIT Emitters and Eltwise Execution](#4.4) — Document the JIT emitter architecture for element-wise operations: `jit_emitter` base class, operation-specific emitters for AArch64 and RISC-V64, the `jit_uni_eltwise_generic` kernel generator, `EltwiseJitExecutor`, and how `EltwiseData` maps OpenVINO op types to emitters. Also covers other kernel-heavy nodes (interpolate, reduce, MVN, fake_quantize).
- [CPU Scaled Attention and LLM Optimizations](#4.5) — Document the `ScaledAttn` node and its kernels (`mha_single_token`, `softmax_kernel`, `attn_quant`), the `PagedAttention` executor (`executor_pa.cpp`), the SDPA-to-PagedAttention transformation pipeline, stateful SDPA fusion, causal mask preprocessing, RoPE fusion, and CPU KV-cache optimizations for LLM inference [src/plugins/intel_cpu/src/graph_optimizer.cpp:50-60]().

---

## Role in OpenVINO

The CPU plugin implements the `ov::IPlugin` interface and is loaded by the OpenVINO core runtime when a model is compiled for the `"CPU"` device [src/plugins/intel_cpu/src/plugin.cpp:48-52](). Its responsibilities are:

1. **Transform** an input `ov::Model` through a multi-phase optimization and lowering pipeline [src/plugins/intel_cpu/src/plugin.cpp:61-62]().
2. **Compile** the transformed model into a CPU `Graph`: a graph of CPU-specific `Node` objects connected by `Edge` objects [src/plugins/intel_cpu/src/graph.cpp:113-147]().
3. **Execute** the compiled graph, dispatching each node to either an oneDNN primitive, a JIT-compiled kernel, or a vendor-specific library (ACL, KleidiAI) [src/plugins/intel_cpu/src/compiled_model.cpp:137-151]().

The plugin registers itself under the device name `"CPU"` during dynamic library loading and plugin initialization [src/plugins/intel_cpu/src/plugin.cpp:234-243]().

Title: Plugin Compilation and Execution Flow
```mermaid
flowchart TD
    A["ov::IPlugin::compile_model()"] --> B["ov::intel_cpu::Plugin::compile_model()"]
    B --> C["ov::intel_cpu::Config::readProperties()"]
    C --> D["Transformations Pipeline"]
    D --> E["ov::intel_cpu::CompiledModel::CompiledModel()"]
    E --> F["ov::intel_cpu::Graph::CreateGraph()"]
    F --> G["ov::intel_cpu::Graph::Replicate()"]
    G --> H["ov::intel_cpu::Graph::Configure()"]
    H --> I["ov::intel_cpu::Graph::Activate()"]
    I --> J["ov::intel_cpu::SyncInferRequest::infer()"]
```
Sources: [src/plugins/intel_cpu/src/plugin.cpp:332-416](), [src/plugins/intel_cpu/src/graph.cpp:112-119](), [src/plugins/intel_cpu/src/compiled_model.cpp:77-151]()

---

## Supported CPU Architectures

The CPU plugin targets four major instruction set architecture (ISA) families, with architecture-specific execution paths guarded by preprocessor macros:

| Architecture | Preprocessor Define | JIT Backend | Notable ISA Extensions |
|---|---|---|---|
| x86-64 | `OPENVINO_ARCH_X86_64` | xbyak | SSE4.1, AVX, AVX2, AVX-512, BF16, AMX [src/plugins/intel_cpu/src/plugin.cpp:71-74]() |
| AArch64 | `OPENVINO_ARCH_ARM64` | xbyak_aarch64 | ASIMD, SVE, SVE2, FP16 [src/plugins/intel_cpu/src/plugin.cpp:91-95]() |
| ARM (32-bit) | `OPENVINO_ARCH_ARM` | xbyak_aarch64 | ASIMD (limited) [src/plugins/intel_cpu/src/plugin.cpp:91-95]() |
| RISC-V64 | `OPENVINO_ARCH_RISCV64` | xbyak_riscv | RVV (vector extension) [src/plugins/intel_cpu/src/plugin.cpp:88-90]() |

Architecture and brand detection at runtime uses oneDNN's `cpu_isa_traits` and system queries such as `sysctlbyname` on macOS or `/proc/cpuinfo` parsing on Linux [src/plugins/intel_cpu/src/plugin.cpp:84-185]().

Sources: [src/plugins/intel_cpu/src/plugin.cpp:71-185]()

---

## High-Level Architecture and Subsystems

The CPU plugin decomposes model execution across several cooperating C++ subsystems, mapping high-level OpenVINO abstractions down to optimized hardware kernels and runtime execution streams.

Title: CPU Plugin Code Entity Architecture
```mermaid
flowchart TD
    subgraph PluginCore ["Plugin & Configuration"]
        P["ov::intel_cpu::Plugin"] --> C["ov::intel_cpu::Config"]
        C --> S["ov::threading::IStreamsExecutor"]
    end

    subgraph CompilationPipeline ["Compilation & Optimization"]
        C --> T["ov::intel_cpu::Transformations"]
        T --> G["ov::intel_cpu::Graph"]
        G --> GO["GraphOptimizer"]
    end

    subgraph ExecutionSubsystems ["Execution & Runtime Nodes"]
        G --> CM["ov::intel_cpu::CompiledModel"]
        CM --> N["ov::intel_cpu::Node"]
        N --> JE["jit_emitter"]
        N --> SA["ScaledAttn"]
    end
```
Sources: [src/plugins/intel_cpu/src/plugin.cpp:48-62](), [src/plugins/intel_cpu/src/graph.cpp:112-147](), [src/plugins/intel_cpu/src/compiled_model.cpp:77-151]()

---

## Key Subsystems Overview

### 1. Plugin Configuration and Compilation
The `Plugin` class manages properties and handles model compilation requests [src/plugins/intel_cpu/src/plugin.cpp:234-331](). The `Config` structure parses user properties via `readProperties()` and determines whether the workload is LLM-intensive or CNN-intensive, selecting appropriate threading and stream options [src/plugins/intel_cpu/src/config.cpp:37-208](). For details, see [CPU Plugin Configuration and Compilation](#4.1).

Sources: [src/plugins/intel_cpu/src/plugin.cpp:234-331](), [src/plugins/intel_cpu/src/config.cpp:37-208]()

### 2. Graph Lifecycle and Node Execution
The `Graph` class manages topological sorting, edge configuration, node activation, and inference execution [src/plugins/intel_cpu/src/graph.cpp:112-147](). Individual operations are represented by subclasses derived from the `Node` base class, configured via `NodeDesc` and executed using backends like oneDNN, ACL, or KleidiAI [src/plugins/intel_cpu/src/node.h:94-177](), [src/plugins/intel_cpu/src/node.cpp:76-134](). For details, see [CPU Graph and Node Execution](#4.2).

Sources: [src/plugins/intel_cpu/src/graph.cpp:112-147](), [src/plugins/intel_cpu/src/node.h:94-177](), [src/plugins/intel_cpu/src/node.cpp:76-134]()

### 3. Transformation Pipeline
Before graph construction, models undergo a multi-phase transformation pipeline managed by `Transformations`, covering Pre-LPT, Low Precision Transformations (LPT), Post-LPT, CPU-specific opset lowering, and snippets tokenization [src/plugins/intel_cpu/src/plugin.cpp:61-62](). For details, see [CPU Transformation Pipeline](#4.3).

Sources: [src/plugins/intel_cpu/src/plugin.cpp:61-62]()

### 4. JIT Emitters and Eltwise Execution
Element-wise and kernel-heavy operations utilize JIT emitters derived from `jit_emitter` that generate architecture-specific assembly instructions (`xbyak`, `xbyak_aarch64`, `xbyak_riscv`). For details, see [CPU JIT Emitters and Eltwise Execution](#4.4).

Sources: [src/plugins/intel_cpu/src/graph.cpp:1-50]()

### 5. Scaled Attention and LLM Optimizations
For large language models, the plugin provides specialized nodes like `ScaledAttn`, paged attention executors (`executor_pa`), RoPE fusions, and KV-cache memory optimizations [src/plugins/intel_cpu/src/graph_optimizer.cpp:50-60](). For details, see [CPU Scaled Attention and LLM Optimizations](#4.5).

Sources: [src/plugins/intel_cpu/src/graph_optimizer.cpp:50-60]()

---

## Third-Party Dependencies

The CPU plugin relies on several tightly integrated third-party math and JIT libraries:

| Library | Purpose | Architecture |
|---|---|---|
| oneDNN | High-performance neural network primitives (convolutions, matmuls) | All [src/plugins/intel_cpu/src/graph.cpp:7-26]() |
| xbyak | JIT assembler for x86-64 | x86-64 [src/plugins/intel_cpu/src/plugin.cpp:71-74]() |
| xbyak_aarch64 | JIT assembler for AArch64 | AArch64 [src/plugins/intel_cpu/src/plugin.cpp:91-95]() |
| xbyak_riscv | JIT assembler for RISC-V | RISC-V64 [src/plugins/intel_cpu/src/plugin.cpp:88-90]() |
| ACL (Arm Compute Library) | Accelerated compute kernels | AArch64 [src/plugins/intel_cpu/src/compiled_model.cpp:46-51]() |

Sources: [src/plugins/intel_cpu/src/graph.cpp:7-26](), [src/plugins/intel_cpu/src/plugin.cpp:71-95](), [src/plugins/intel_cpu/src/compiled_model.cpp:46-51]()

---

