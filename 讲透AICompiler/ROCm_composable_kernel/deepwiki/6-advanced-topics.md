<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 6 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dispatcher/bindings/ctypes/gemm_ctypes_lib.cpp](dispatcher/bindings/ctypes/gemm_ctypes_lib.cpp)
- [dispatcher/codegen/arch_filter.py](dispatcher/codegen/arch_filter.py)
- [dispatcher/codegen/arch_specs.json](dispatcher/codegen/arch_specs.json)
- [dispatcher/codegen/arch_specs_generated.py](dispatcher/codegen/arch_specs_generated.py)
- [dispatcher/codegen/codegen_common.py](dispatcher/codegen/codegen_common.py)
- [dispatcher/codegen/generate_arch_specs.py](dispatcher/codegen/generate_arch_specs.py)
- [dispatcher/codegen/unified_gemm_codegen.py](dispatcher/codegen/unified_gemm_codegen.py)
- [dispatcher/codegen/unified_grouped_conv_codegen.py](dispatcher/codegen/unified_grouped_conv_codegen.py)
- [dispatcher/examples/gemm/python/tile_engine_dispatcher_bridge.py](dispatcher/examples/gemm/python/tile_engine_dispatcher_bridge.py)
- [dispatcher/include/ck_tile/dispatcher/arch_filter.hpp](dispatcher/include/ck_tile/dispatcher/arch_filter.hpp)
- [dispatcher/include/ck_tile/dispatcher/arch_specs_generated.hpp](dispatcher/include/ck_tile/dispatcher/arch_specs_generated.hpp)
- [dispatcher/include/ck_tile/dispatcher/backends/generated_tile_backend.hpp](dispatcher/include/ck_tile/dispatcher/backends/generated_tile_backend.hpp)
- [dispatcher/include/ck_tile/dispatcher/backends/tile_backend.hpp](dispatcher/include/ck_tile/dispatcher/backends/tile_backend.hpp)
- [dispatcher/include/ck_tile/dispatcher/kernel_config.hpp](dispatcher/include/ck_tile/dispatcher/kernel_config.hpp)
- [dispatcher/include/ck_tile/dispatcher/kernel_key.hpp](dispatcher/include/ck_tile/dispatcher/kernel_key.hpp)
- [dispatcher/include/ck_tile/dispatcher/utils.hpp](dispatcher/include/ck_tile/dispatcher/utils.hpp)
- [dispatcher/python/ctypes_utils.py](dispatcher/python/ctypes_utils.py)
- [dispatcher/python/gemm_utils.py](dispatcher/python/gemm_utils.py)
- [dispatcher/tests/CMakeLists.txt](dispatcher/tests/CMakeLists.txt)
- [dispatcher/tests/test_gemm_parity.py](dispatcher/tests/test_gemm_parity.py)
- [dispatcher/tests/test_gemm_utils.py](dispatcher/tests/test_gemm_utils.py)
- [library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp](library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/contraction_bilinear.hpp](library/include/ck/library/tensor_operation_instance/gpu/contraction_bilinear.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/contraction_scale.hpp](library/include/ck/library/tensor_operation_instance/gpu/contraction_scale.hpp)
- [library/src/tensor_operation_instance/gpu/contraction_bilinear/CMakeLists.txt](library/src/tensor_operation_instance/gpu/contraction_bilinear/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/contraction_scale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/contraction_scale/CMakeLists.txt)
- [tile_engine/ops/gemm/gemm_full_benchmark.py](tile_engine/ops/gemm/gemm_full_benchmark.py)
- [tile_engine/ops/gemm/gemm_universal/CMakeLists.txt](tile_engine/ops/gemm/gemm_universal/CMakeLists.txt)

</details>



This section covers advanced concepts in the Composable Kernel (CK) library that enable high-performance GPU kernel development. Topics include the instance library and code generation system that produce thousands of optimized kernel instances; hardware-specific optimizations leveraging AMD GPU instructions; low-level memory access patterns with instruction scheduling strategies; the unified CK tile dispatcher infrastructure; tunable per-operation instance builders; and the experimental reflection and builder API.

For foundational concepts and core data structures, see [Core Infrastructure](#3). For details on computational operations such as GEMM and FMHA, see [Computational Operations](#4).

---

## Purpose and Scope

This page provides a high-level overview of the advanced systems enabling CK's flexibility, extensibility, and performance. It serves as a parent page linking to detailed child topics:

- Instance libraries & code generation (`unified_gemm_codegen.py`, `device_operation_instance_factory.hpp`)
- Hardware-specific optimizations on AMD GPUs (`arch_filter.py`, `arch_specs.json`)
- Memory access patterns & instruction scheduling (`gemm_utils.py`)
- CK Tile Dispatcher unified kernel dispatch framework (`ctypes_utils.py`, `kernel_key.hpp`)
- Tile engine: per-operation instance builders and benchmarking (`gemm_full_benchmark.py`)
- Experimental builder and reflection API

Each sub-topic is summarized below, with links to child pages for full technical depth.

---

## Instance Library and Code Generation

CK organizes kernel implementations as *instance libraries* — curated collections of device operation instances for different problem types (e.g., GEMM, Convolution, FMHA) and data types. These instances embody kernel template instantiations with fixed tile sizes, data layouts, and pipeline configurations.

The central component is the *device operation instance factory* system (`library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp`), which defines common data types (`F16`, `BF16`, `F32`, `F8`), layouts (`Row`, `Col`), element-wise operators (`PassThrough`, `Relu`), and template aliases used extensively across instance definitions [library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp:16-174]().

To avoid manual management of thousands of combinations, CK uses a *Python-based code generation engine* (`dispatcher/codegen/unified_gemm_codegen.py`) [dispatcher/codegen/unified_gemm_codegen.py:1-16](). This system encodes problem sizes, data types, pipelines (`GemmVariant.STANDARD`, `GemmVariant.PRESHUFFLE`, `GemmVariant.MULTI_D`), and architecture constraints into unified headers and runtime dispatchers.

For comprehensive details, see [Instance Library and Code Generation](#6.1).

Sources:  
[library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp:16-174]()  
[dispatcher/codegen/unified_gemm_codegen.py:1-45]()  
[dispatcher/codegen/codegen_common.py:60-128]()

---

## Hardware-Specific Optimizations

CK exposes hardware-level features via architecture-aware abstractions and specialized kernel code paths. It leverages AMD GPU matrix instructions such as MFMA (GFX9) and WMMA (GFX11/12) for warp-level GEMM computations.

The architecture filtering module (`dispatcher/codegen/arch_filter.py`) validates kernel configurations against hardware capabilities defined in `dispatcher/codegen/arch_specs.json`. It verifies warp configurations, warp tile combinations (`WARP_TILE_SUPPORTED_COMBINATIONS`), LDS capacities, and data type compatibility across supported architectures (`gfx908`, `gfx90a`, `gfx942`, `gfx950`, `gfx1250`) [dispatcher/codegen/arch_filter.py:7-37](), [dispatcher/codegen/arch_specs.json:7-190]().

See [Hardware-Specific Optimizations](#6.2) for detailed coverage.

Sources:  
[dispatcher/codegen/arch_filter.py:7-52]()  
[dispatcher/codegen/arch_specs.json:7-190]()  
[dispatcher/codegen/arch_specs_generated.py:22-118]()

---

## Memory Access Patterns and Instruction Scheduling

High-performance GPU kernels depend critically on well-tuned memory access patterns, vector load alignments, and instruction scheduling.

The bridge utility layer (`dispatcher/python/gemm_utils.py`) handles host-side data packing, quantization formats (FNUZ vs OCP for `fp8`/`bf8` via `_fp8_uses_ocp`), and memory layout transformations [dispatcher/python/gemm_utils.py:1-88](). Validation functions like `is_preshuffle_config_valid()` enforce strict divisibility and vector load alignment rules (`_validate_preshuffle_vector_load`, `_validate_preshuffle_m0_m1_m2`) for weight-preshuffled memory paths [dispatcher/codegen/unified_gemm_codegen.py:82-204]().

Refer to [Memory Access Patterns and Instruction Scheduling](#6.3) for an in-exact explanation.

Sources:  
[dispatcher/python/gemm_utils.py:52-88]()  
[dispatcher/codegen/unified_gemm_codegen.py:82-204]()

---

## CK Tile Dispatcher

Composable Kernel features the *CK Tile Dispatcher*, a unified kernel dispatch framework designed to seamlessly compile, load, and execute kernel instances based on runtime parameters (`dispatcher/python/ctypes_utils.py`) [dispatcher/python/ctypes_utils.py:1-27]().

The dispatcher framework includes:  
- Ctypes ABI bindings (`dispatcher/bindings/ctypes/gemm_ctypes_lib.cpp`) and runner classes (`GpuGemmRunner`) for device memory management [dispatcher/python/gemm_utils.py:17-21]()  
- Architecture auto-detection (`detect_gpu_arch`) querying `amd-smi` and `rocminfo` [dispatcher/python/ctypes_utils.py:51-88]()  
- Integration test suites (`dispatcher/tests/CMakeLists.txt`) verifying on-device GPU correctness across multiple data types and layouts [dispatcher/tests/CMakeLists.txt:14-106]()

See [CK Tile Dispatcher](#6.4) for detailed design and usage.

Sources:  
[dispatcher/python/ctypes_utils.py:1-88]()  
[dispatcher/tests/CMakeLists.txt:14-106]()

---

## Tile Engine: Instance Builders and Benchmarking

CK's *Tile Engine* provides flexible per-operation instance building mechanisms and full benchmark sweeps (`tile_engine/ops/gemm/gemm_full_benchmark.py`) [tile_engine/ops/gemm/gemm_full_benchmark.py:1-37]().

It features:  
- Multi-phase execution decoupling compilation (`setup_multiple_gemm_dispatchers`) from parallel, fault-isolated device benchmarking across visible GPUs [tile_engine/ops/gemm/gemm_full_benchmark.py:6-22]()  
- Variant configuration mappings (`VARIANT_CONFIGS`, `CODEGEN_VARIANT`) linking abstract operation variants (`gemm_universal`, `gemm_preshuffle`, `gemm_multi_d`) to concrete codegen specs [tile_engine/ops/gemm/gemm_full_benchmark.py:73-107]()

Details are available in [Tile Engine: Instance Builders and Benchmarking](#6.5).

Sources:  
[tile_engine/ops/gemm/gemm_full_benchmark.py:1-66]()

---

## Experimental Builder and Reflection API

CK includes experimental builder utilities and reflection interfaces that inspect kernel traits, conv traits/descriptions, algorithm concepts, and factories. These facilitate programmatic generation of experimental kernels and simplify integration into high-level compiler toolchains.

Further information is provided in [Experimental Builder and Reflection API](#6.6).

---

## Summary Diagram: Advanced Topics and Code Entities

```mermaid
graph LR
    subgraph "Instance Library & Codegen"
        A["unified_gemm_codegen.py"] --> B["DeviceOperationInstanceFactory"]
        B --> C["library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp"]
    end

    subgraph "Hardware Optimization & Filtering"
        D["arch_filter.py"] --> E["ArchFilter"]
        E --> F["dispatcher/codegen/arch_specs.json"]
    end

    subgraph "Memory Access & Bridge"
        G["gemm_utils.py"] --> H["is_preshuffle_config_valid"]
        H --> I["WeightPreshufflePipelineAGmemBGmemCRegV2"]
    end

    subgraph "Dispatcher & Ctypes"
        J["ctypes_utils.py"] --> K["DispatcherLib"]
        K --> L["dispatcher/bindings/ctypes/gemm_ctypes_lib.cpp"]
    end

    subgraph "Tile Engine Benchmarking"
        M["gemm_full_benchmark.py"] --> N["setup_multiple_gemm_dispatchers"]
        N --> O["GpuGemmRunner"]
    end

    style A fill:none,stroke:#333,stroke-width:1px
    style D fill:none,stroke:#333,stroke-width:1px
    style G fill:none,stroke:#333,stroke-width:1px
    style J fill:none,stroke:#333,stroke-width:1px
    style M fill:none,stroke:#333,stroke-width:1px
```

Sources:  
[library/include/ck/library/tensor_operation_instance/device_operation_instance_factory.hpp:1-174]()  
[dispatcher/codegen/unified_gemm_codegen.py:1-45]()  
[dispatcher/codegen/arch_filter.py:7-52]()  
[dispatcher/codegen/arch_specs.json:7-50]()  
[dispatcher/python/gemm_utils.py:1-88]()  
[dispatcher/python/ctypes_utils.py:1-88]()  
[tile_engine/ops/gemm/gemm_full_benchmark.py:1-66]()

---

For detailed documentation on any advanced topic, please follow the links below:

- [Instance Library and Code Generation](#6.1)  
- [Hardware-Specific Optimizations](#6.2)  
- [Memory Access Patterns and Instruction Scheduling](#6.3)  
- [CK Tile Dispatcher](#6.4)  
- [Tile Engine: Instance Builders and Benchmarking](#6.5)  
- [Experimental Builder and Reflection API](#6.6)

---

