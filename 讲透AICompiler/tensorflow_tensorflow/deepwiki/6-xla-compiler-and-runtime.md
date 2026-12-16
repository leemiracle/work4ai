<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 6 XLA Compiler and Runtime · fetched 2026-11-17 -->

# XLA Compiler and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/xla/xla/BUILD](third_party/xla/xla/BUILD)
- [third_party/xla/xla/codegen/intrinsic/accuracy/BUILD](third_party/xla/xla/codegen/intrinsic/accuracy/BUILD)
- [third_party/xla/xla/codegen/intrinsic/accuracy/README.md](third_party/xla/xla/codegen/intrinsic/accuracy/README.md)
- [third_party/xla/xla/codegen/intrinsic/accuracy/generate_golden_baselines.py](third_party/xla/xla/codegen/intrinsic/accuracy/generate_golden_baselines.py)
- [third_party/xla/xla/codegen/intrinsic/accuracy/golden_baselines.cc](third_party/xla/xla/codegen/intrinsic/accuracy/golden_baselines.cc)
- [third_party/xla/xla/codegen/intrinsic/accuracy/golden_baselines.h](third_party/xla/xla/codegen/intrinsic/accuracy/golden_baselines.h)
- [third_party/xla/xla/comparison_util.cc](third_party/xla/xla/comparison_util.cc)
- [third_party/xla/xla/comparison_util.h](third_party/xla/xla/comparison_util.h)
- [third_party/xla/xla/error_spec.h](third_party/xla/xla/error_spec.h)
- [third_party/xla/xla/fp_util.h](third_party/xla/xla/fp_util.h)
- [third_party/xla/xla/fp_util_test.cc](third_party/xla/xla/fp_util_test.cc)
- [third_party/xla/xla/index_util.cc](third_party/xla/xla/index_util.cc)
- [third_party/xla/xla/index_util.h](third_party/xla/xla/index_util.h)
- [third_party/xla/xla/index_util_test.cc](third_party/xla/xla/index_util_test.cc)
- [third_party/xla/xla/layout.cc](third_party/xla/xla/layout.cc)
- [third_party/xla/xla/layout.h](third_party/xla/xla/layout.h)
- [third_party/xla/xla/layout_test.cc](third_party/xla/xla/layout_test.cc)
- [third_party/xla/xla/layout_util.cc](third_party/xla/xla/layout_util.cc)
- [third_party/xla/xla/layout_util.h](third_party/xla/xla/layout_util.h)
- [third_party/xla/xla/layout_util_test.cc](third_party/xla/xla/layout_util_test.cc)
- [third_party/xla/xla/literal.cc](third_party/xla/xla/literal.cc)
- [third_party/xla/xla/literal.h](third_party/xla/xla/literal.h)
- [third_party/xla/xla/literal_comparison.cc](third_party/xla/xla/literal_comparison.cc)
- [third_party/xla/xla/literal_comparison_test.cc](third_party/xla/xla/literal_comparison_test.cc)
- [third_party/xla/xla/literal_test.cc](third_party/xla/xla/literal_test.cc)
- [third_party/xla/xla/metric_table_report.cc](third_party/xla/xla/metric_table_report.cc)
- [third_party/xla/xla/mlir/utils/BUILD](third_party/xla/xla/mlir/utils/BUILD)
- [third_party/xla/xla/mlir/utils/error_util.cc](third_party/xla/xla/mlir/utils/error_util.cc)
- [third_party/xla/xla/mlir/utils/error_util_test.cc](third_party/xla/xla/mlir/utils/error_util_test.cc)
- [third_party/xla/xla/mlir/utils/type_util.cc](third_party/xla/xla/mlir/utils/type_util.cc)
- [third_party/xla/xla/mlir/utils/type_util_test.cc](third_party/xla/xla/mlir/utils/type_util_test.cc)
- [third_party/xla/xla/primitive_util.cc](third_party/xla/xla/primitive_util.cc)
- [third_party/xla/xla/primitive_util.h](third_party/xla/xla/primitive_util.h)
- [third_party/xla/xla/primitive_util_test.cc](third_party/xla/xla/primitive_util_test.cc)
- [third_party/xla/xla/service/BUILD](third_party/xla/xla/service/BUILD)
- [third_party/xla/xla/service/cpu/BUILD](third_party/xla/xla/service/cpu/BUILD)
- [third_party/xla/xla/service/cpu/cpu_compiler.cc](third_party/xla/xla/service/cpu/cpu_compiler.cc)
- [third_party/xla/xla/service/cpu/cpu_compiler.h](third_party/xla/xla/service/cpu/cpu_compiler.h)
- [third_party/xla/xla/service/cpu/cpu_executable.cc](third_party/xla/xla/service/cpu/cpu_executable.cc)
- [third_party/xla/xla/service/cpu/cpu_executable.h](third_party/xla/xla/service/cpu/cpu_executable.h)
- [third_party/xla/xla/service/cpu/cpu_layout_assignment.cc](third_party/xla/xla/service/cpu/cpu_layout_assignment.cc)
- [third_party/xla/xla/service/cpu/cpu_runtime.cc](third_party/xla/xla/service/cpu/cpu_runtime.cc)
- [third_party/xla/xla/service/cpu/cpu_runtime.h](third_party/xla/xla/service/cpu/cpu_runtime.h)
- [third_party/xla/xla/service/cpu/executable.proto](third_party/xla/xla/service/cpu/executable.proto)
- [third_party/xla/xla/service/cpu/ir_emitter.cc](third_party/xla/xla/service/cpu/ir_emitter.cc)
- [third_party/xla/xla/service/cpu/ir_emitter.h](third_party/xla/xla/service/cpu/ir_emitter.h)
- [third_party/xla/xla/service/cpu/ir_emitter2.cc](third_party/xla/xla/service/cpu/ir_emitter2.cc)
- [third_party/xla/xla/service/cpu/ir_emitter2.h](third_party/xla/xla/service/cpu/ir_emitter2.h)
- [third_party/xla/xla/service/cpu/thunk_emitter.cc](third_party/xla/xla/service/cpu/thunk_emitter.cc)
- [third_party/xla/xla/service/cpu/thunk_emitter.h](third_party/xla/xla/service/cpu/thunk_emitter.h)
- [third_party/xla/xla/service/gpu/gpu_hlo_schedule.cc](third_party/xla/xla/service/gpu/gpu_hlo_schedule.cc)
- [third_party/xla/xla/service/gpu/gpu_hlo_schedule.h](third_party/xla/xla/service/gpu/gpu_hlo_schedule.h)
- [third_party/xla/xla/service/gpu/gpu_hlo_schedule_test.cc](third_party/xla/xla/service/gpu/gpu_hlo_schedule_test.cc)
- [third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler.cc](third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler.cc)
- [third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler.h](third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler.h)
- [third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler_test.cc](third_party/xla/xla/service/gpu/gpu_latency_hiding_scheduler_test.cc)
- [third_party/xla/xla/service/hlo_cycle_detection.h](third_party/xla/xla/service/hlo_cycle_detection.h)
- [third_party/xla/xla/service/hlo_runner.cc](third_party/xla/xla/service/hlo_runner.cc)
- [third_party/xla/xla/service/hlo_runner.h](third_party/xla/xla/service/hlo_runner.h)
- [third_party/xla/xla/service/hlo_runner_interface.cc](third_party/xla/xla/service/hlo_runner_interface.cc)
- [third_party/xla/xla/service/hlo_runner_interface.h](third_party/xla/xla/service/hlo_runner_interface.h)
- [third_party/xla/xla/service/hlo_runner_pjrt.h](third_party/xla/xla/service/hlo_runner_pjrt.h)
- [third_party/xla/xla/service/latency_hiding_scheduler.cc](third_party/xla/xla/service/latency_hiding_scheduler.cc)
- [third_party/xla/xla/service/latency_hiding_scheduler.h](third_party/xla/xla/service/latency_hiding_scheduler.h)
- [third_party/xla/xla/service/latency_hiding_scheduler_test.cc](third_party/xla/xla/service/latency_hiding_scheduler_test.cc)
- [third_party/xla/xla/service/legalize_scheduling_annotations.cc](third_party/xla/xla/service/legalize_scheduling_annotations.cc)
- [third_party/xla/xla/service/legalize_scheduling_annotations.h](third_party/xla/xla/service/legalize_scheduling_annotations.h)
- [third_party/xla/xla/service/legalize_scheduling_annotations_test.cc](third_party/xla/xla/service/legalize_scheduling_annotations_test.cc)
- [third_party/xla/xla/service/scheduling_annotations_util.cc](third_party/xla/xla/service/scheduling_annotations_util.cc)
- [third_party/xla/xla/service/scheduling_annotations_util.h](third_party/xla/xla/service/scheduling_annotations_util.h)
- [third_party/xla/xla/service/shape_inference.cc](third_party/xla/xla/service/shape_inference.cc)
- [third_party/xla/xla/service/shape_inference.h](third_party/xla/xla/service/shape_inference.h)
- [third_party/xla/xla/service/shape_inference_test.cc](third_party/xla/xla/service/shape_inference_test.cc)
- [third_party/xla/xla/shape.cc](third_party/xla/xla/shape.cc)
- [third_party/xla/xla/shape.h](third_party/xla/xla/shape.h)
- [third_party/xla/xla/shape_layout.cc](third_party/xla/xla/shape_layout.cc)
- [third_party/xla/xla/shape_layout.h](third_party/xla/xla/shape_layout.h)
- [third_party/xla/xla/shape_test.cc](third_party/xla/xla/shape_test.cc)
- [third_party/xla/xla/shape_util.cc](third_party/xla/xla/shape_util.cc)
- [third_party/xla/xla/shape_util.h](third_party/xla/xla/shape_util.h)
- [third_party/xla/xla/shape_util_test.cc](third_party/xla/xla/shape_util_test.cc)
- [third_party/xla/xla/sharding_op_util.cc](third_party/xla/xla/sharding_op_util.cc)
- [third_party/xla/xla/sharding_op_util.h](third_party/xla/xla/sharding_op_util.h)
- [third_party/xla/xla/side_effect_util.cc](third_party/xla/xla/side_effect_util.cc)
- [third_party/xla/xla/side_effect_util.h](third_party/xla/xla/side_effect_util.h)
- [third_party/xla/xla/status_macros.cc](third_party/xla/xla/status_macros.cc)
- [third_party/xla/xla/status_macros.h](third_party/xla/xla/status_macros.h)
- [third_party/xla/xla/status_macros_test.cc](third_party/xla/xla/status_macros_test.cc)
- [third_party/xla/xla/tests/BUILD](third_party/xla/xla/tests/BUILD)
- [third_party/xla/xla/tests/collective_ops_test.cc](third_party/xla/xla/tests/collective_ops_test.cc)
- [third_party/xla/xla/tests/hlo_pjrt_test_base.h](third_party/xla/xla/tests/hlo_pjrt_test_base.h)
- [third_party/xla/xla/tests/hlo_runner_agnostic_test_base.cc](third_party/xla/xla/tests/hlo_runner_agnostic_test_base.cc)
- [third_party/xla/xla/tests/hlo_runner_agnostic_test_base.h](third_party/xla/xla/tests/hlo_runner_agnostic_test_base.h)
- [third_party/xla/xla/tests/hlo_test_base.cc](third_party/xla/xla/tests/hlo_test_base.cc)
- [third_party/xla/xla/tests/hlo_test_base.h](third_party/xla/xla/tests/hlo_test_base.h)
- [third_party/xla/xla/tools/driver.cc](third_party/xla/xla/tools/driver.cc)
- [third_party/xla/xla/types.h](third_party/xla/xla/types.h)
- [third_party/xla/xla/util.cc](third_party/xla/xla/util.cc)
- [third_party/xla/xla/util.h](third_party/xla/xla/util.h)
- [third_party/xla/xla/util_test.cc](third_party/xla/xla/util_test.cc)

</details>





## Purpose and Scope

XLA (Accelerated Linear Algebra) is TensorFlow's domain-specific optimizing compiler that transforms high-level operations (HLO - High Level Operations) into efficient machine code targeting GPUs and CPUs. XLA applies platform-independent and platform-specific optimizations, including operation fusion, memory optimization, and autotuning, to maximize hardware performance and resource utilization.

This page provides a high-level overview of the XLA compilation and execution infrastructure. It serves as the entry point for understanding how HLO modules undergo optimization and code generation, ultimately producing executables managed and run via the PJRT runtime.

Detailed technical documentation is available in the following child pages:
- [XLA GPU Compilation Pipeline](#6.1) — GPU-specific compilation, NVPTX/AMDGPU backends, HLO pass pipeline, IR and thunk emission.
- [XLA CPU Backend](#6.2) — CPU compilation stages including IR emission, JIT compilation, and execution via ThunkExecutor.
- [HLO Testing and Tooling Infrastructure](#6.3) — Testing APIs, evaluators, and tooling for HLO modules.
- [HLO IR and Optimization Passes](#6.4) — Description of HLO IR and various optimization passes.
- [PJRT Client and StreamExecutor](#6.5) — The runtime interface and platform abstraction layers.
- [GPU Collectives and Multi-Device Execution](#6.6) — Multi-GPU execution coordination and collective primitives.
- [Memory Management and Autotuning](#6.7) — Buffer assignment, heap simulation, performance modeling, and autotuner framework.



---

## Architecture Overview

XLA's architecture consists of two major components: the **Compiler**, which transforms TensorFlow's intermediate HLO graphs into optimized machine code, and the **Runtime** (primarily PJRT), which manages device interaction, memory, and execution orchestration.

The compilation process involves multiple specialized compilers and passes, and execution is performed on devices abstracted by the StreamExecutor interface.

### High-Level System Diagram

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        HloModule["HloModule<br/>xla::HloModule"]
        HloModuleConfig["HloModuleConfig<br/>DebugOptions proto"]
    end
    
    subgraph CompilerLayer["Compiler Layer"]
        GpuCompiler["GpuCompiler<br/>xla::gpu::GpuCompiler"]
        CpuCompiler["CpuCompiler<br/>xla::cpu::CpuCompiler"]
        NvptxCompiler["NvptxCompiler<br/>xla::gpu::NvptxCompiler"]
        AmdgpuCompiler["AmdgpuCompiler<br/>xla::gpu::AmdgpuCompiler"]
    end
    
    subgraph OptimizationPipeline["HLO Optimization Pipeline"]
        HloPasses["HLO Passes<br/>AlgebraicSimplifier<br/>FusionPipeline<br/>SPMDPartitioner"]
        Autotuning["Autotuning Layer<br/>GemmFusionAutotuner<br/>ConvAlgorithmPicker"]
    end
    
    subgraph CodeGen["Code Generation"]
        IrEmitter["IrEmitter / IrEmitter2<br/>xla::cpu::IrEmitter<br/>xla::cpu::IrEmitter2"]
        TargetGen["Target Gen<br/>LLVM IR / PTX / HSACO / Object Code"]
    end
    
    subgraph ExecutableLayer["Executable Layer"]
        GpuExecutable["GpuExecutable<br/>xla::gpu::GpuExecutable<br/>ThunkSequence"]
        CpuExecutable["CpuExecutable<br/>xla::cpu::CpuExecutable<br/>ThunkExecutor"]
    end
    
    subgraph RuntimeLayer["Runtime Layer (PJRT)"]
        PjRtClient["PjRtClient<br/>Buffer Management<br/>Execution Control"]
        StreamExecutor["StreamExecutor<br/>Hardware Abstraction Layer"]
    end
    
    HloModule --> GpuCompiler
    HloModule --> CpuCompiler
    HloModuleConfig --> GpuCompiler
    HloModuleConfig --> CpuCompiler
    
    GpuCompiler --> HloPasses
    CpuCompiler --> HloPasses
    
    HloPasses --> Autotuning
    Autotuning --> IrEmitter
    
    IrEmitter --> TargetGen
    TargetGen --> GpuExecutable
    TargetGen --> CpuExecutable
    
    GpuCompiler --> NvptxCompiler
    GpuCompiler --> AmdgpuCompiler
    
    GpuExecutable --> PjRtClient
    CpuExecutable --> PjRtClient
    PjRtClient --> StreamExecutor
```

**Explanation:**

- The **HloModule** together with **HloModuleConfig** is the input representation of the TensorFlow computation after initial lowering.
- The **GpuCompiler** and **CpuCompiler** accept this input and apply a sequence of HLO passes and autotuning.
- Platform-specific backends like `NvptxCompiler` for NVIDIA GPUs and `AmdgpuCompiler` for AMD GPUs generate low-level IR/code.
- The **IrEmitter** (for CPU) translates HLO into LLVM IR. Both CPU and GPU pipelines produce executables represented as a sequence of "thunks" — encapsulated units of work.
- Executables are executed by the **Runtime Layer**, primarily managed by the **PjRtClient**, which interfaces with the hardware via the **StreamExecutor** abstraction.

**Sources:**
- [third_party/xla/xla/service/gpu/gpu_compiler.cc:16-17]()
- [third_party/xla/xla/service/cpu/cpu_compiler.cc:16-17]()
- [third_party/xla/xla/service/gpu/nvptx_compiler.cc:16-17]()
- [third_party/xla/xla/service/gpu/amdgpu_compiler.h:16-17]()
- [third_party/xla/xla/service/cpu/ir_emitter.h:16-17]()
- [third_party/xla/xla/service/cpu/ir_emitter2.h:16-17]()
- [third_party/xla/xla/service/gpu/gpu_executable.h:16-17]()
- [third_party/xla/xla/service/cpu/cpu_executable.h:16-17]()



---

## XLA Compiler Pipeline

The XLA compiler transforms an `HloModule` (TensorFlow's high-level computation graph) into an executable ready for deployment on GPUs or CPUs. The process splits broadly into optimization passes and backend-specific code generation.

### Key Compilation Phases

1. **HLO Optimization**  
   XLA applies canonical optimization passes such as `AlgebraicSimplifier`, dead code elimination (`HloDCE`), and fusion pipeline construction. Both GPU (`GpuCompiler`) and CPU (`CpuCompiler`) define and orchestrate these passes in their respective compilation code [gpu_compiler.cc:730-1050](), [cpu_compiler.cc:230-500]().

2. **Single-Program Multiple-Data (SPMD) Partitioning**  
   For multi-device execution, the `SPMDPartitioner` alters HLO modules for parallel execution with collective communication operations like `AllReduce`.

3. **Operation Fusion**  
   The compiler detects patterns amenable to fusion — combining multiple operations into a single kernel to minimize memory traffic. The GPU side specifically leverages `GemmFusion`, which fuses matrix multiplies efficiently [gpu_compiler.cc:121]().  

4. **Autotuning**  
   XLA runs platform-specific autotuners (e.g., `GemmFusionAutotuner`) during compilation, empirically benchmarking fused kernels to select optimal implementations and parameters.

5. **Intermediate Representation Emission**  
   The CPU backend uses `IrEmitter` and `IrEmitter2` to translate HLO to LLVM IR. The `ThunkEmitter` produces "thunks" — runtime units encapsulating kernel launches and other operations [cpu_thunk_emitter.cc]().

6. **Backend Code Generation**  
   LLVM compiles the IR into machine code suitable for each target: PTX for NVIDIA GPUs (`NvptxCompiler`), HSACO for AMD GPUs (`AmdgpuCompiler`), and localized object code for CPUs.

For detailed GPU specifics, refer to [XLA GPU Compilation Pipeline](#6.1). For CPU backend details, see [XLA CPU Backend](#6.2). For in-depth HLO internals and passes, see [HLO IR and Optimization Passes](#6.4).

**Sources:**
- [third_party/xla/xla/service/gpu/gpu_compiler.cc:730-1050]()
- [third_party/xla/xla/service/cpu/cpu_compiler.cc:230-500]()
- [third_party/xla/xla/service/gpu/gpu_compiler.cc:121]()
- [third_party/xla/xla/service/cpu/ir_emitter.h]()
- [third_party/xla/xla/service/cpu/ir_emitter2.h]()
- [third_party/xla/xla/service/cpu/thunk_emitter.cc]()


---

## XLA Runtime (PJRT)

The XLA runtime layer is responsible for managing compiled executable lifecycles, device memory, execution control, and synchronization. The core interface is the **PJRT (Platform Independent Runtime)** client API, which abstracts away hardware-specific details.

### Core Runtime Components

| Component           | Description                                                                                                  | Representative Code Entity                          |
|---------------------|--------------------------------------------------------------------------------------------------------------|----------------------------------------------------|
| **PjRtClient**      | Device enumeration, memory allocation management, and execution control on devices.                          | `xla::PjRtClient`                                  |
| **PjRtBuffer**      | Device memory buffer representation; handles asynchronous host-device data transfers.                        | `xla::PjRtBuffer`                                  |
| **PjRtExecutable**  | Interface for compiled programs ready for execution; wraps GPU or CPU-specific executable implementations.  | `xla::gpu::GpuExecutable` / `xla::cpu::CpuExecutable` |
| **StreamExecutor**  | Hardware abstraction layer enabling kernel launching and device queries across platforms (CUDA, ROCm, CPU). | `xla::stream_executor::StreamExecutor`             |

For GPU executables, `GpuExecutable` maintains a sequence of runtime `Thunk` objects representing device kernels and associated operations [gpu_executable.h](). CPU executables use a `ThunkExecutor` to similarly execute compiled kernels and operations [cpu_executable.h]().

PJRT facilitates asynchronous execution, cross-device transfers, and efficient buffer reuse, critical for scaling TensorFlow computations on diverse hardware platforms.

For implementation details and architecture, see [PJRT Client and StreamExecutor](#6.5). For collective operations and device coordination, see [GPU Collectives and Multi-Device Execution](#6.6).

**Sources:**
- [third_party/xla/xla/service/gpu/gpu_executable.h:16-17]()
- [third_party/xla/xla/service/cpu/cpu_executable.h:16-17]()

---

## Memory and Performance Optimization

XLA employs advanced memory management strategies to optimize buffer usage and reduce fragmentation. The **BufferAssignment** pass statically determines tensor lifetimes and assigns their buffers to fixed offsets in a shared memory heap.

On GPUs, **GpuMemorySpaceAssignment** further optimizes memory layout using specialized algorithms for GPU local memory spaces.

### Performance Modeling and Autotuning

- **Analytical Modeling:**  
  The XLA GPU performance model estimates kernel latencies based on memory access patterns and device characteristics. This guides scheduling and fusion decisions.

- **Empirical Autotuning:**  
  Autotuner frameworks run micro-benchmarks during compilation to empirically select the fastest kernel implementations for critical operations such as matrix multiplication and convolution.

These approaches ensure that generated code is tuned to the target hardware for maximal throughput and minimal latency.

For comprehensive coverage, see [Memory Management and Autotuning](#6.7).

**Sources:**
- [third_party/xla/xla/service/gpu/gpu_memory_space_assignment.h:16-17]()
- [third_party/xla/xla/service/gpu/gpu_memory_space_assignment.cc:1-100]()


---

## Configuration and Debugging

XLA's behavior and optimization levels are extensively configurable via the `DebugOptions` protobuf, allowing fine-grained control over compilation and execution phases.

| Configuration Area | Example Debug Option Flag                     | Purpose                                         |
|--------------------|----------------------------------------------|-------------------------------------------------|
| **HLO Dumping**    | `xla_dump_to`, `xla_dump_hlo_as_text`         | Control HLO representation dumping for debugging |
| **Autotuning**     | `xla_gpu_autotune_level`                       | Adjust autotuning aggressiveness                 |
| **Optimization**   | `xla_backend_optimization_level`               | Set overall optimization levels                  |
| **Collective Ops** | `xla_gpu_enable_highest_priority_async_stream` | Enable asynchronous stream prioritization        |

These options are parsed and applied broadly within the compiler, enabling developers to tailor XLA's internal pipeline for different use cases, hardware, and debugging needs.

**Sources:**
- [third_party/xla/xla/xla.proto:64-150]()
- [third_party/xla/xla/debug_options_flags.cc:16-17]()

---

# Summary

This page outlined the high-level infrastructure of the XLA compiler and runtime within the TensorFlow codebase, highlighting key components, compilation phases, runtime abstractions, and configuration interfaces.

For detailed, backend-specific technical explanations, users are encouraged to explore the child pages on GPU and CPU compilation pipelines, HLO IR and passes, and runtime integration.

---

*End of page 6: XLA Compiler and Runtime*

---

