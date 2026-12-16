<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Code Generation: Triton, CUTLASS, Pallas, C++ · fetched 2026-11-19 -->

# Code Generation: Triton, CUTLASS, Pallas, C++

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/dynamo/pr_time_benchmarks/expected_results.csv](benchmarks/dynamo/pr_time_benchmarks/expected_results.csv)
- [cmake/Modules_CUDA_fix/upstream/FindCUDA/select_compute_arch.cmake](cmake/Modules_CUDA_fix/upstream/FindCUDA/select_compute_arch.cmake)
- [docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md](docs/source/user_guide/torch_compiler/compile/programming_model.fullgraph_true.md)
- [pytest.ini](pytest.ini)
- [test/conftest.py](test/conftest.py)
- [test/distributed/_tools/test_sac_ilp.py](test/distributed/_tools/test_sac_ilp.py)
- [test/distributed/launcher/test_run.py](test/distributed/launcher/test_run.py)
- [test/dynamo/test_lazy_constant.py](test/dynamo/test_lazy_constant.py)
- [test/dynamo/test_subgraphs.py](test/dynamo/test_subgraphs.py)
- [test/dynamo_expected_failures/TestAutogradForwardMode.test_detach_view_tracking](test/dynamo_expected_failures/TestAutogradForwardMode.test_detach_view_tracking)
- [test/inductor/cpp/test_cpp_prefix.cpp](test/inductor/cpp/test_cpp_prefix.cpp)
- [test/inductor/test_autoheuristic.py](test/inductor/test_autoheuristic.py)
- [test/inductor/test_compile.py](test/inductor/test_compile.py)
- [test/inductor/test_compiled_optimizers.py](test/inductor/test_compiled_optimizers.py)
- [test/inductor/test_cpp_builder.py](test/inductor/test_cpp_builder.py)
- [test/inductor/test_cpu_repro.py](test/inductor/test_cpu_repro.py)
- [test/inductor/test_cpu_select_algorithm.py](test/inductor/test_cpu_select_algorithm.py)
- [test/inductor/test_cutlass_backend.py](test/inductor/test_cutlass_backend.py)
- [test/inductor/test_cutlass_evt.py](test/inductor/test_cutlass_evt.py)
- [test/inductor/test_fxir_backend.py](test/inductor/test_fxir_backend.py)
- [test/inductor/test_gpu_cpp_wrapper.py](test/inductor/test_gpu_cpp_wrapper.py)
- [test/inductor/test_native_matmul.py](test/inductor/test_native_matmul.py)
- [test/inductor/test_pad_mm.py](test/inductor/test_pad_mm.py)
- [test/inductor/test_perf.py](test/inductor/test_perf.py)
- [test/inductor/test_torchinductor_opinfo.py](test/inductor/test_torchinductor_opinfo.py)
- [test/inductor/test_triton_kernels.py](test/inductor/test_triton_kernels.py)
- [test/inductor_expected_failures/TestTorch.test_storage_cycle_via_slots](test/inductor_expected_failures/TestTorch.test_storage_cycle_via_slots)
- [test/profiler/test_memory_profiler.py](test/profiler/test_memory_profiler.py)
- [test/run_test.py](test/run_test.py)
- [tools/test/test_test_selections.py](tools/test/test_test_selections.py)
- [tools/testing/test_selections.py](tools/testing/test_selections.py)
- [torch/_C/_dynamo/utils.pyi](torch/_C/_dynamo/utils.pyi)
- [torch/_dynamo/codegen.py](torch/_dynamo/codegen.py)
- [torch/_dynamo/resume_execution.py](torch/_dynamo/resume_execution.py)
- [torch/_dynamo/variables/lazy.py](torch/_dynamo/variables/lazy.py)
- [torch/_higher_order_ops/triton_kernel_wrap.py](torch/_higher_order_ops/triton_kernel_wrap.py)
- [torch/_inductor/autoheuristic/autoheuristic.py](torch/_inductor/autoheuristic/autoheuristic.py)
- [torch/_inductor/autoheuristic/autoheuristic_utils.py](torch/_inductor/autoheuristic/autoheuristic_utils.py)
- [torch/_inductor/codegen/cpp.py](torch/_inductor/codegen/cpp.py)
- [torch/_inductor/codegen/cpp_wrapper_gpu.py](torch/_inductor/codegen/cpp_wrapper_gpu.py)
- [torch/_inductor/codegen/cuda/compile_utils.py](torch/_inductor/codegen/cuda/compile_utils.py)
- [torch/_inductor/codegen/cutlass/cache.py](torch/_inductor/codegen/cutlass/cache.py)
- [torch/_inductor/codegen/cutlass/gemm_template.py](torch/_inductor/codegen/cutlass/gemm_template.py)
- [torch/_inductor/codegen/cutlass/kernel.py](torch/_inductor/codegen/cutlass/kernel.py)
- [torch/_inductor/codegen/cutlass/lib_extensions/evt_extensions.py](torch/_inductor/codegen/cutlass/lib_extensions/evt_extensions.py)
- [torch/_inductor/codegen/cutlass/python_evt.py](torch/_inductor/codegen/cutlass/python_evt.py)
- [torch/_inductor/codegen/cutlass/scheduling.py](torch/_inductor/codegen/cutlass/scheduling.py)
- [torch/_inductor/codegen/cutlass/template.py](torch/_inductor/codegen/cutlass/template.py)
- [torch/_inductor/codegen/cutlass/utils.py](torch/_inductor/codegen/cutlass/utils.py)
- [torch/_inductor/codegen/wrapper_fxir.py](torch/_inductor/codegen/wrapper_fxir.py)
- [torch/_inductor/cpp_builder.py](torch/_inductor/cpp_builder.py)
- [torch/_inductor/fuzzer.py](torch/_inductor/fuzzer.py)
- [torch/_inductor/fx_passes/pad_mm.py](torch/_inductor/fx_passes/pad_mm.py)
- [torch/_inductor/kernel/custom_op.py](torch/_inductor/kernel/custom_op.py)
- [torch/_inductor/runtime/triton_helpers.py](torch/_inductor/runtime/triton_helpers.py)
- [torch/_inductor/runtime/triton_lazy_compile.py](torch/_inductor/runtime/triton_lazy_compile.py)
- [torch/csrc/dynamo/utils.cpp](torch/csrc/dynamo/utils.cpp)
- [torch/csrc/inductor/aoti_include/cuda.h](torch/csrc/inductor/aoti_include/cuda.h)
- [torch/csrc/inductor/aoti_include/kernel_compile_result.h](torch/csrc/inductor/aoti_include/kernel_compile_result.h)
- [torch/csrc/inductor/cpp_prefix.h](torch/csrc/inductor/cpp_prefix.h)
- [torch/csrc/inductor/cpp_wrapper/lazy_triton_compile.h](torch/csrc/inductor/cpp_wrapper/lazy_triton_compile.h)
- [torch/distributed/_tools/sac_ilp.py](torch/distributed/_tools/sac_ilp.py)
- [torchgen/_autoheuristic/README.md](torchgen/_autoheuristic/README.md)

</details>



## Purpose and Scope

This document describes the code generation backends in TorchInductor that transform its intermediate representation (IR) into executable code optimized for various hardware platforms. Code generation is the final stage of the compilation pipeline, producing device-specific kernels and the wrapper code responsible for launching these kernels at runtime.

We cover the main backends:
- **Triton**: Inductor's primary GPU backend, generating Triton kernels for CUDA, ROCm, and XPU targets.
- **C++**: CPU backend generating vectorized C++ code with optional OpenMP parallelization and CPU wrappers.
- **CUTLASS / CuteDSL**: High-performance GEMM kernels and extensions on NVIDIA GPUs leveraging CUTLASS templates and cuteDSL.
- **Pallas, Halide, and MPS Metal**: Alternative backend targets including TPU/JAX-oriented Pallas, Halide, and Apple silicon MPS Metal backends.
- **FX-IR and C++ / Python Wrappers**: How wrapper codegen bridges compiled kernels and launches them at runtime.

---

## Code Generation Architecture

The code generation backends in Inductor operate under scheduler direction (`torch/_inductor/scheduler.py`), which partitions and schedules IR nodes for execution and delegates code generation to the proper backend based on device type and configuration (`torch/_inductor/codegen/common.py`).

### System Mapping: Concepts to Code Entities

```mermaid
graph TB
    subgraph "InductorScheduler[torch/_inductor/scheduler.py]"
        SN["BaseSchedulerNode"]
        FSN["FusedSchedulerNode"]
        S["Scheduler"]
    end
    
    subgraph "CodeGenDispatch[torch/_inductor/codegen/common.py]"
        GSFD["get_scheduling_for_device"]
    end
    
    subgraph "Backends[torch/_inductor/codegen/]"
        TritonK["TritonKernel<br/>(torch/_inductor/codegen/triton.py)"]
        CppK["CppKernel<br/>(torch/_inductor/codegen/cpp.py)"]
        PallasK["PallasKernel<br/>(torch/_inductor/codegen/pallas.py)"]
        MpsK["MPSKernel<br/>(torch/_inductor/codegen/mps.py)"]
        CutlassK["CUTLASSTemplate<br/>(torch/_inductor/codegen/cutlass/gemm_template.py)"]
    end
    
    SN --> GSFD
    FSN --> GSFD
    
    GSFD -- "is_gpu()" --> TritonK
    GSFD -- "is_cpu()" --> CppK
    GSFD -- "is_pallas" --> PallasK
    GSFD -- "is_mps" --> MpsK
    GSFD -- "gemm_backend==CUTLASS" --> CutlassK
    
    subgraph "OutputArtifacts[torch/_inductor/codegen/]"
        PyCode["PythonWrapperCodegen<br/>(torch/_inductor/codegen/wrapper.py)"]
        FxWrap["WrapperFxIR<br/>(torch/_inductor/codegen/wrapper_fxir.py)"]
        CppWrap["CppWrapperCpu / CppWrapperGpu<br/>(torch/_inductor/codegen/cpp_wrapper_gpu.py)"]
    end
    
    TritonK --> PyCode
    CppK --> PyCode
    CutlassK --> CppWrap
    PallasK --> PyCode
    MpsK --> PyCode
    
    PyCode --> FxWrap
```

Sources: [torch/_inductor/scheduler.py:31-38](), [torch/_inductor/codegen/common.py:55-68](), [torch/_inductor/codegen/triton.py:1-130](), [torch/_inductor/codegen/cpp.py:23-31](), [torch/_inductor/codegen/pallas.py:1-20](), [torch/_inductor/codegen/mps.py:1-20](), [torch/_inductor/codegen/wrapper_fxir.py:1-30]().

---

## Triton Code Generation

The Triton backend is Inductor's primary GPU code generation backend, producing Triton kernels that compile to CUDA, ROCm, or XPU binary formats.

### `TritonKernel` and `SIMDKernel`

- **`TritonKernel`** (`torch/_inductor/codegen/triton.py`) extends `SIMDKernel`, managing generic SIMD iteration and memory access patterns.
- It translates Inductor IR into Python source code utilizing `triton.language` operations such as `tl.load`, `tl.store`, and `tl.constexpr`.
- Kernel generation respects hardware constraints, such as maximum block sizes and warp configurations.

### Combo Kernels and Fusion

- Inductor supports *Combo Kernels* which fuse multiple horizontal or vertical operations into a single Triton kernel to minimize kernel launch overhead on accelerators.
- The combo kernel infrastructure manages sub-kernel dispatch, temporary scratch memory workspace allocation (`TritonScratchWorkspace`), and block size selection.

Sources: [torch/_inductor/codegen/triton.py:1-130](), [torch/_inductor/codegen/common.py:51-51]()

---

## C++ and CPU Code Generation

Inductor generates high-performance vectorized C++ code for CPU backends (`torch/_inductor/codegen/cpp.py`), supporting OpenMP multi-threading and SIMD vectorization extensions.

### CppKernel and Vectorization

- Leverages vectorization primitives via `at::vec::Vectorized` abstractions and CPU ISA feature checks (`cpu_vec_isa`).
- Vectorized reduction types (`VECTORIZABLE_RTYPES`) and overrides are defined in `CppVecOverrides` and `CppVecKernel` (`torch/_inductor/codegen/cpp.py:23-31`).
- Parallel loops are emitted using OpenMP directives (`#pragma omp parallel for`) coordinated by `parallel_num_threads`.

### C++ Wrappers and AOTInductor

- Enabled via `config.cpp_wrapper`, Inductor emits a standalone C++ wrapper (`CppWrapperCpu` or `CppWrapperGpu` in `torch/_inductor/codegen/cpp_wrapper_gpu.py:18`) instead of a Python wrapper.
- Handles ahead-of-time (AOT) compiled binaries, lazy kernel compilation (`CudaKernelParamCache`), and device synchronization (`generate_debug_sync`).

Sources: [torch/_inductor/codegen/cpp.py:23-55](), [torch/_inductor/codegen/cpp_wrapper_gpu.py:1-189](), [test/inductor/test_cpu_repro.py:23-31]()

---

## CUTLASS and GEMM Templates

Inductor integrates with NVIDIA CUTLASS (`torch/_inductor/codegen/cutlass/`) to emit highly optimized GEMM and epilogue fusion kernels.

- **`CUTLASSTemplate`** and related template callers (`CUTLASSTemplateCaller` in `torch/_inductor/codegen/cutlass/kernel.py:65`) instantiate parameterized CUTLASS C++ source files.
- The system supports Epilogue Vectorization Templates (EVT) for fusing elementwise operations (such as `relu`, `add`, `mul`) directly into the GEMM epilogue without intermediate global memory roundtrips (`torch/_inductor/codegen/cutlass/python_evt.py`).
- Autotuning profiles multiple CUTLASS configurations and tile sizes to select the optimal kernel variant.

Sources: [test/inductor/test_cutlass_backend.py:44-70](), [torch/_inductor/codegen/cutlass/kernel.py:65-70](), [torch/_inductor/codegen/cutlass/python_evt.py:1-20]()

---

## Pallas, Halide, and MPS Metal Backends

Inductor includes alternative backends targeting non-CUDA accelerators and domain-specific compilers.

### Pallas Backend

- Located in `torch/_inductor/codegen/pallas.py`, this backend translates Inductor IR into Pallas/JAX kernels suitable for TPU execution or specialized JAX interoperability workflows.

### MPS Metal Backend

- Targets Apple silicon via Metal Performance Shaders (MPS) and custom Metal shader compilation (`torch/_inductor/codegen/mps.py`).
- Coordinates with ATen MPS operator implementations.

### Halide Integration

- Certain tensor pipelines can leverage Halide code generation for loop transformations and scheduling decoupling.

Sources: [torch/_inductor/codegen/pallas.py:1-20](), [torch/_inductor/codegen/mps.py:1-20]()

---

## FX-IR Wrapper Codegen and Kernel Launching

Generated kernels and wrapper code coordinate execution via wrapper generators.

### PythonWrapperCodegen and WrapperFxIR

- **`PythonWrapperCodegen`** (`torch/_inductor/codegen/wrapper.py`) emits Python source code to allocate buffers, manage workspace memory, and invoke compiled kernels.
- **`WrapperFxIR`** (`torch/_inductor/codegen/wrapper_fxir.py`) represents wrapper logic as an FX graph rather than raw text string buffers, enabling downstream graph passes on wrapper operations, device placement, and fusion of buffer allocations.

### Kernel Launch Mechanisms

- Wrapper code manages argument marshalling, checking buffer contiguity, unspecifying scalar arguments (`should_unwrap_unspec_arg`), and dispatching to Triton (`DeferredTritonCallWrapper`), C++, or custom CUDA kernels.
- Memory management relies on buffer reuse keys to minimize peak memory consumption across successive kernel invocations.

Sources: [torch/_inductor/codegen/wrapper.py:56-184](), [torch/_inductor/codegen/wrapper_fxir.py:1-30](), [torch/_inductor/codegen/cpp_wrapper_gpu.py:15-20]()

---

## Compilation Cache and Code Storage

Inductor employs layered caching for compiled kernels and autotuning results.

### Cache Subsystem Mapping

```mermaid
graph LR
    subgraph "AutotuneCache[torch/_inductor/runtime/triton_heuristics.py]"
        AC["AutotuneCache"]
        LC["lookup_autotune_config"]
    end

    subgraph "CodeCache[torch/_inductor/codecache.py]"
        PC["PyCodeCache"]
        AS["AsyncCompile"]
    end

    subgraph "Configuration[torch/_inductor/config.py]"
        FGC["fx_graph_cache"]
        ARC["autotune_remote_cache"]
    end

    AC --> PC
    LC --> PC
    PC --> FGC
```

- **AutotuneCache** (`torch/_inductor/runtime/triton_heuristics.py`) stores empirical benchmark results for kernel configurations.
- **`fx_graph_cache`** (`torch/_inductor/config.py`) controls caching of generated wrapper modules and kernel associations.
- **`AsyncCompile`** (`torch/_inductor/codecache.py`) handles parallel compilation of generated C++ and CUDA source files via background workers.

Sources: [torch/_inductor/runtime/triton_heuristics.py:55-192](), [torch/_inductor/config.py:109-151]()

---

## Key Classes and Functions Summary

| Entity | Role | File |
|:-------|:-----|:-----|
| `TritonKernel` | GPU kernel generator for Triton backend | [torch/_inductor/codegen/triton.py:128]() |
| `CppKernel` | C++ kernel code generator for CPU backend | [torch/_inductor/codegen/cpp.py:23]() |
| `CppWrapperCpu` | C++ wrapper generator for CPU/AOT targets | [torch/_inductor/codegen/cpp_wrapper_cpu.py:1-60]() |
| `CppWrapperGpu` | C++ wrapper generator for GPU AOT targets | [torch/_inductor/codegen/cpp_wrapper_gpu.py:18]() |
| `CUTLASSTemplate` | Template manager for CUTLASS GEMM kernels | [torch/_inductor/codegen/cutlass/gemm_template.py:1-20]() |
| `PallasKernel` | Code generator for Pallas/TPU backend | [torch/_inductor/codegen/pallas.py:1-20]() |
| `MPSKernel` | Code generator for Apple MPS backend | [torch/_inductor/codegen/mps.py:1-20]() |
| `WrapperFxIR` | FX graph-based wrapper code generator | [torch/_inductor/codegen/wrapper_fxir.py:1-30]() |
| `PythonWrapperCodegen` | Generates Python kernel execution wrappers | [torch/_inductor/codegen/wrapper.py:56]() |

Sources: [torch/_inductor/codegen/triton.py:128](), [torch/_inductor/codegen/cpp.py:23](), [torch/_inductor/codegen/cpp_wrapper_cpu.py:1-60](), [torch/_inductor/codegen/cpp_wrapper_gpu.py:18](), [torch/_inductor/codegen/cutlass/gemm_template.py:1-20](), [torch/_inductor/codegen/pallas.py:1-20](), [torch/_inductor/codegen/mps.py:1-20](), [torch/_inductor/codegen/wrapper_fxir.py:1-30](), [torch/_inductor/codegen/wrapper.py:56]()

---

