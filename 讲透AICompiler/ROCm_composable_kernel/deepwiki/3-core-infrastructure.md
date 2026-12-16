<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 3 Core Infrastructure · fetched 2026-11-17 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ck/ck.hpp](include/ck/ck.hpp)
- [include/ck/host_utility/device_prop.hpp](include/ck/host_utility/device_prop.hpp)
- [include/ck/tensor_operation/gpu/element/binary_element_wise_operation.hpp](include/ck/tensor_operation/gpu/element/binary_element_wise_operation.hpp)
- [include/ck/tensor_operation/gpu/element/unary_element_wise_operation.hpp](include/ck/tensor_operation/gpu/element/unary_element_wise_operation.hpp)
- [include/ck/utility/amd_buffer_addressing.hpp](include/ck/utility/amd_buffer_addressing.hpp)
- [include/ck/utility/amd_buffer_addressing_builtins.hpp](include/ck/utility/amd_buffer_addressing_builtins.hpp)
- [include/ck/utility/amd_ck_fp8.hpp](include/ck/utility/amd_ck_fp8.hpp)
- [include/ck/utility/amd_cluster_load.hpp](include/ck/utility/amd_cluster_load.hpp)
- [include/ck/utility/amd_inline_asm.hpp](include/ck/utility/amd_inline_asm.hpp)
- [include/ck/utility/amd_smfmac.hpp](include/ck/utility/amd_smfmac.hpp)
- [include/ck/utility/amd_transpose_load.hpp](include/ck/utility/amd_transpose_load.hpp)
- [include/ck/utility/amd_wmma.hpp](include/ck/utility/amd_wmma.hpp)
- [include/ck/utility/data_type.hpp](include/ck/utility/data_type.hpp)
- [include/ck/utility/dynamic_buffer.hpp](include/ck/utility/dynamic_buffer.hpp)
- [include/ck/utility/mxf4_utils.hpp](include/ck/utility/mxf4_utils.hpp)
- [include/ck/utility/mxf6_utils.hpp](include/ck/utility/mxf6_utils.hpp)
- [include/ck/utility/mxf8_utils.hpp](include/ck/utility/mxf8_utils.hpp)
- [include/ck/utility/mxfp_utils.hpp](include/ck/utility/mxfp_utils.hpp)
- [include/ck/utility/scaled_type_convert.hpp](include/ck/utility/scaled_type_convert.hpp)
- [include/ck/utility/type_convert.hpp](include/ck/utility/type_convert.hpp)
- [include/ck_tile/core.hpp](include/ck_tile/core.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing.hpp](include/ck_tile/core/arch/amd_buffer_addressing.hpp)
- [include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp](include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp)
- [include/ck_tile/core/arch/arch.hpp](include/ck_tile/core/arch/arch.hpp)
- [include/ck_tile/core/arch/utility.hpp](include/ck_tile/core/arch/utility.hpp)
- [include/ck_tile/core/config.hpp](include/ck_tile/core/config.hpp)
- [include/ck_tile/core/numeric/pk_int4.hpp](include/ck_tile/core/numeric/pk_int4.hpp)
- [include/ck_tile/core/numeric/vector_type.hpp](include/ck_tile/core/numeric/vector_type.hpp)
- [include/ck_tile/core/tensor/buffer_view.hpp](include/ck_tile/core/tensor/buffer_view.hpp)
- [test/ck_tile/gemm_mx/CMakeLists.txt](test/ck_tile/gemm_mx/CMakeLists.txt)
- [test/data_type/CMakeLists.txt](test/data_type/CMakeLists.txt)
- [test/data_type/test_custom_type.cpp](test/data_type/test_custom_type.cpp)
- [test/data_type/test_mx_fp4.cpp](test/data_type/test_mx_fp4.cpp)
- [test/s_prefetch_op/CMakeLists.txt](test/s_prefetch_op/CMakeLists.txt)
- [test/s_prefetch_op/s_prefetch_op.cpp](test/s_prefetch_op/s_prefetch_op.cpp)
- [test/s_prefetch_op/s_prefetch_op_util.hpp](test/s_prefetch_op/s_prefetch_op_util.hpp)

</details>





## Purpose and Scope

The Core Infrastructure provides the foundational abstractions and low-level primitives that power all tensor operations in composable_kernel. This layer sits between hardware-specific intrinsics and high-level computational operations, handling data type representations, memory access patterns, and tile-based programming abstractions `[include/ck_tile/core.hpp:1-118]()`, `[include/ck/ck.hpp:1-305]()`.

As a parent page, this section offers a high-level architectural overview of the core infrastructure components. Detailed technical specifications, implementations, and tutorials for each subsystem are documented in their respective child pages:

- **[Data Types and Type Conversion System](#3.1)**: Custom data types (`fp4`, `fp6`, `fp8`, `bf16`, `pk_int4`), type conversion utilities, numeric traits, and microscaling (MX) systems `[include/ck_tile/core/numeric/pk_int4.hpp:1-208]()`, `[include/ck_tile/core/numeric/vector_type.hpp:1-169]()`.
- **[Memory Access and Buffer Addressing](#3.2)**: Buffer addressing abstractions, AMD-specific memory access intrinsics, dynamic buffers, threadwise tensor slice transfers, and the dual-path (builtin vs inline ASM) system `[include/ck_tile/core/arch/amd_buffer_addressing.hpp:1-183]()`, `[include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp:1-183]()`.
- **[Tile Abstractions and Tensor Views](#3.3)**: `buffer_view`, `tensor_view`, `tile_window`, tile distribution encodings, containers, and coordinate transformations `[include/ck_tile/core/tensor/buffer_view.hpp:1-175]()`, `[include/ck_tile/core.hpp:5-122]()`.
- **[Architecture Abstraction Layer](#3.4)**: GPU architecture detection, feature support matrices (`GFX9`, `GFX10`, `GFX11`, `GFX12`, `GFX1250`), MMA abstraction layers, and hardware-specific macros `[include/ck_tile/core/config.hpp:1-202]()`, `[include/ck_tile/core/arch/arch.hpp:1-204]()`.
- **[Host-Side Utilities and Reference Implementations](#3.5)**: Host tensors, device memory management, verification helpers, timers, and CPU/GPU reference implementations `[include/ck_tile/core.hpp:120-144]()`.

Sources: `[include/ck_tile/core.hpp:1-118]()`, `[include/ck/ck.hpp:1-305]()`

---

## Architecture Overview

The core infrastructure is organized into hierarchical layers connecting high-level computational kernels down to native hardware instructions and target architectures.

### Core Infrastructure System to Code Entity Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Domain Names"]
        HighLevelOps["Computational Operations"]
        TileAbstractions["Tile Abstractions & Views"]
        MemoryAccess["Memory Access & Buffers"]
        DataTypes["Custom & Native Data Types"]
        ArchLayer["Target Architecture Layer"]
    end

    subgraph CodeEntitySpace["Code Entities & Classes"]
        GEMM["device_gemm_*_instance"]
        TILE_WIN["tile_window_with_static_distribution"]
        BUFFER_VIEW["buffer_view<AddressSpace, T>"]
        PK_INT4["pk_int4_t / vector_traits<T>"]
        AMDGCN_TARGET["amdgcn_target_id / __gfx942__"]
    end

    HighLevelOps --> GEMM
    TileAbstractions --> TILE_WIN
    MemoryAccess --> BUFFER_VIEW
    DataTypes --> PK_INT4
    ArchLayer --> AMDGCN_TARGET
```

Sources: `[include/ck_tile/core.hpp:1-118]()`, `[include/ck/ck.hpp:4-305]()`, `[include/ck_tile/core/config.hpp:1-202]()`

---

## 3.1 Data Types and Type Conversion System

The library implements an extensive numerical type system that supports standard floating-point types (`float`, `_Float16`, `bhalf_t`), integer types, narrow precision OCP-compliant 8-bit formats (`e4m3`, `e5m2`), and microscaling (MX) formats such as `fp4`, `fp6`, and packed types like `pk_int4_t` `[include/ck_tile/core/numeric/pk_int4.hpp:17-41]()`, `[include/ck_tile/core/numeric/vector_type.hpp:1-169]()`. Type conversions, traits (`vector_traits`, `numeric`), and quantization scales are handled via specialized templates and conversion utilities `[include/ck/utility/type_convert.hpp:87-206]()`.

The system facilitates efficient data storage and computation, essential for high-performance GPU kernels targeting AMD architectures. It also incorporates custom type converters with rounding and stochastic options, tailored to hardware capabilities.

For detailed information on custom data types, conversion mechanisms, and microscaling integrations, see **[Data Types and Type Conversion System](#3.1)**.

Sources: `[include/ck_tile/core/numeric/pk_int4.hpp:1-208]()`, `[include/ck_tile/core/numeric/vector_type.hpp:1-169]()`, `[include/ck/utility/type_convert.hpp:87-206]()` 

---

## 3.2 Memory Access and Buffer Addressing

Memory access in `ck_tile` relies on AMD buffer resource descriptors (`buffer_resource`) containing base addresses, allocation ranges, and configuration flags that govern memory coherence and addressing modes `[include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp:55-97]()`, `[include/ck_tile/core/arch/amd_buffer_addressing.hpp:52-88]()`. Both the legacy manual buffer addressing approach and the builtin-based path coexist in the codebase for compatibility and performance.

The library provides a dual-path memory access engine; it can leverage compiler builtins such as `__builtin_amdgcn_raw_buffer_load_b128` for optimized raw buffer loads or fall back to inline assembly instructions when necessary `[include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp:130-183]()`, `[include/ck_tile/core/arch/amd_buffer_addressing.hpp:144-176]()`. This design enhances portability across different ROCm compilers and AMD GPU architectures.

Dynamic buffers abstract global and local data pointers with size metadata and provide safe load/store operations with bounds and coherence considerations `[include/ck/utility/dynamic_buffer.hpp:29-180]()`. These utilities are critical for threadwise tensor slice transfers and efficient memory handling in kernels.

### Buffer Access Dual-Path Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Memory Access Abstraction"]
        BufferResource["Buffer Resource Descriptor"]
        LoadStoreOps["Threadwise Load and Store"]
        DualPath["Dual Implementation Engine"]
    end

    subgraph CodeEntitySpace["Underlying Code Structures"]
        BUF_RES_UNION["buffer_resource (int32x4_t)"]
        MAKE_RES["make_wave_buffer_resource()"]
        BUILTIN_LOAD["__builtin_amdgcn_raw_buffer_load_b128"]
        ASM_LOAD["struct buffer_load<16, pre_nop>"]
    end

    BufferResource --> BUF_RES_UNION
    BufferResource --> MAKE_RES
    LoadStoreOps --> BUILTIN_LOAD
    LoadStoreOps --> ASM_LOAD
    DualPath -.-> BUILTIN_LOAD
    DualPath -.-> ASM_LOAD
```

For comprehensive details on buffer addressing abstractions, coherence options, and dynamic buffers, see **[Memory Access and Buffer Addressing](#3.2)**.

Sources: `[include/ck_tile/core/arch/amd_buffer_addressing.hpp:1-183]()`, `[include/ck_tile/core/arch/amd_buffer_addressing_builtins.hpp:1-183]()`, `[include/ck/utility/dynamic_buffer.hpp:29-180]()`

---

## 3.3 Tile Abstractions and Tensor Views

Tile abstractions enable structured multi-dimensional windowing and mapping over linear memory buffers, essential for GPU threadgroup and wavefront data parallelism `[include/ck_tile/core/tensor/buffer_view.hpp:37-65]()`. The foundational class `buffer_view` provides typed access to buffer memory within a specific address space.

Above this, `tensor_view` adds coordinate transformations, dimension management, and indexing logic for multi-dimensional arrays, supporting tiled kernel computations `[include/ck_tile/core.hpp:98-122]()`. The `tile_window` abstraction handles the slicing and distribution of tensors across threads and warps with static distribution encoding.

Additional container abstractions such as `sequence`, `array`, and `tuple` provide composable data structures for efficient data packing and iteration within tiles and thread-local storage.

For full documentation on container structures, coordinate transforms, and distribution encodings, see **[Tile Abstractions and Tensor Views](#3.3)**.

Sources: `[include/ck_tile/core/tensor/buffer_view.hpp:1-175]()`, `[include/ck_tile/core.hpp:98-122]()`

---

## 3.4 Architecture Abstraction Layer

The architecture abstraction layer identifies the targeted AMD GPU architectures via compile-time macros such as `__gfx942__`, `__gfx950__`, `__gfx1100__`, and `__gfx1250__` in the configuration headers `[include/ck_tile/core/config.hpp:1-45]()`. These macros define architecture families and specific target IDs mapped to known AMD GPU hardware codename numbers (`GFX9`, `GFX10.3`, `GFX11`, `GFX12`, `GFX1250` etc.) `[include/ck_tile/core/arch/arch.hpp:97-126]()`. 

This layer manages feature flags for architecture-specific hardware instructions, including support for matrix-multiply-accumulate (MMA) variants like MFMA, WMMA, and sparse MMA pipelines. It also encompasses definitions of memory address spaces, barrier instructions, and coherence models tailored to the AMDGCN ISA.

By abstracting architecture details, CK enables seamless kernel dispatch and tuning across multiple generations of AMD GPUs.

For details on GPU target detection, architecture enums, and hardware macros, see **[Architecture Abstraction Layer](#3.4)**.

Sources: `[include/ck_tile/core/config.hpp:1-202]()`, `[include/ck_tile/core/arch/arch.hpp:1-204]()`

---

## 3.5 Host-Side Utilities and Reference Implementations

Supporting the device-side core is a comprehensive set of host-side utilities that simplify tensor memory management, verification, and kernel dispatch control `[include/ck_tile/core.hpp:120-144]()`. These include allocation helpers for host and device memory, tensor initialization routines, error checking functions (`check_err`), timers for profiling kernel execution, and stream management utilities.

Additionally, reference implementations on CPU and GPU provide correctness validation baselines and examples that are crucial during development and testing phases.

For information on host tensors, device memory helpers, and verification pipelines, see **[Host-Side Utilities and Reference Implementations](#3.5)**.

Sources: `[include/ck_tile/core.hpp:120-144]()`

---

