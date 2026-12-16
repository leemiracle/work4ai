<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page CPU Optimizations · fetched 2026-11-19 -->

# CPU Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/src/ggml-cpu/amx/amx.cpp](ggml/src/ggml-cpu/amx/amx.cpp)
- [ggml/src/ggml-cpu/amx/mmq.cpp](ggml/src/ggml-cpu/amx/mmq.cpp)
- [ggml/src/ggml-cpu/arch-fallback.h](ggml/src/ggml-cpu/arch-fallback.h)
- [ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp](ggml/src/ggml-cpu/arch/arm/cpu-feats.cpp)
- [ggml/src/ggml-cpu/arch/arm/repack.cpp](ggml/src/ggml-cpu/arch/arm/repack.cpp)
- [ggml/src/ggml-cpu/arch/loongarch/quants.c](ggml/src/ggml-cpu/arch/loongarch/quants.c)
- [ggml/src/ggml-cpu/arch/powerpc/quants.c](ggml/src/ggml-cpu/arch/powerpc/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/quants.c](ggml/src/ggml-cpu/arch/riscv/quants.c)
- [ggml/src/ggml-cpu/arch/riscv/repack.cpp](ggml/src/ggml-cpu/arch/riscv/repack.cpp)
- [ggml/src/ggml-cpu/arch/s390/quants.c](ggml/src/ggml-cpu/arch/s390/quants.c)
- [ggml/src/ggml-cpu/arch/s390/repack.cpp](ggml/src/ggml-cpu/arch/s390/repack.cpp)
- [ggml/src/ggml-cpu/arch/wasm/quants.c](ggml/src/ggml-cpu/arch/wasm/quants.c)
- [ggml/src/ggml-cpu/arch/x86/repack.cpp](ggml/src/ggml-cpu/arch/x86/repack.cpp)
- [ggml/src/ggml-cpu/binary-ops.cpp](ggml/src/ggml-cpu/binary-ops.cpp)
- [ggml/src/ggml-cpu/binary-ops.h](ggml/src/ggml-cpu/binary-ops.h)
- [ggml/src/ggml-cpu/cmake/FindSMTIME.cmake](ggml/src/ggml-cpu/cmake/FindSMTIME.cmake)
- [ggml/src/ggml-cpu/common.h](ggml/src/ggml-cpu/common.h)
- [ggml/src/ggml-cpu/ggml-cpu-impl.h](ggml/src/ggml-cpu/ggml-cpu-impl.h)
- [ggml/src/ggml-cpu/hbm.cpp](ggml/src/ggml-cpu/hbm.cpp)
- [ggml/src/ggml-cpu/kleidiai/CMakeLists.txt](ggml/src/ggml-cpu/kleidiai/CMakeLists.txt)
- [ggml/src/ggml-cpu/kleidiai/kernels.cpp](ggml/src/ggml-cpu/kleidiai/kernels.cpp)
- [ggml/src/ggml-cpu/kleidiai/kernels.h](ggml/src/ggml-cpu/kleidiai/kernels.h)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp](ggml/src/ggml-cpu/kleidiai/kleidiai.cpp)
- [ggml/src/ggml-cpu/kleidiai/kleidiai.h](ggml/src/ggml-cpu/kleidiai/kleidiai.h)
- [ggml/src/ggml-cpu/repack.cpp](ggml/src/ggml-cpu/repack.cpp)
- [ggml/src/ggml-cpu/repack.h](ggml/src/ggml-cpu/repack.h)
- [ggml/src/ggml-cpu/simd-gemm.h](ggml/src/ggml-cpu/simd-gemm.h)
- [ggml/src/ggml-cpu/simd-mappings.h](ggml/src/ggml-cpu/simd-mappings.h)
- [ggml/src/ggml-cpu/spacemit/ime.cpp](ggml/src/ggml-cpu/spacemit/ime.cpp)
- [ggml/src/ggml-cpu/spacemit/ime.h](ggml/src/ggml-cpu/spacemit/ime.h)
- [ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp](ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp](ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp)
- [ggml/src/ggml-cpu/spacemit/ime_env.cpp](ggml/src/ggml-cpu/spacemit/ime_env.cpp)
- [ggml/src/ggml-cpu/spacemit/ime_env.h](ggml/src/ggml-cpu/spacemit/ime_env.h)
- [ggml/src/ggml-cpu/spacemit/ime_kernels.h](ggml/src/ggml-cpu/spacemit/ime_kernels.h)
- [ggml/src/ggml-cpu/spacemit/repack.cpp](ggml/src/ggml-cpu/spacemit/repack.cpp)
- [ggml/src/ggml-cpu/vec.cpp](ggml/src/ggml-cpu/vec.cpp)
- [ggml/src/ggml-cpu/vec.h](ggml/src/ggml-cpu/vec.h)
- [ggml/src/ggml-cuda/binbcast.cu](ggml/src/ggml-cuda/binbcast.cu)
- [ggml/src/ggml-cuda/binbcast.cuh](ggml/src/ggml-cuda/binbcast.cuh)
- [ggml/src/ggml-cuda/cross-entropy-loss.cu](ggml/src/ggml-cuda/cross-entropy-loss.cu)
- [ggml/src/ggml-cuda/norm.cu](ggml/src/ggml-cuda/norm.cu)
- [ggml/src/ggml-cuda/norm.cuh](ggml/src/ggml-cuda/norm.cuh)
- [ggml/src/ggml-cuda/out-prod.cu](ggml/src/ggml-cuda/out-prod.cu)
- [ggml/src/ggml-cuda/scale.cu](ggml/src/ggml-cuda/scale.cu)
- [ggml/src/ggml-cuda/softmax.cu](ggml/src/ggml-cuda/softmax.cu)
- [ggml/src/ggml-cuda/unary.cu](ggml/src/ggml-cuda/unary.cu)
- [ggml/src/ggml-cuda/unary.cuh](ggml/src/ggml-cuda/unary.cuh)
- [ggml/src/ggml-feats.h](ggml/src/ggml-feats.h)

</details>



## Purpose and Scope

This page documents the CPU backend (`ggml-cpu`) optimizations in whisper.cpp, covering SIMD instruction set mappings (AVX2, NEON, SVE, RVV, VSX), runtime variant dispatch, weight repacking, the Llamafile SGEMM matrix multiplication engine, Intel AMX, Arm KleidiAI, and SpacemiT IME extensions. CPU optimizations provide high-performance baseline inference across x86, ARM, RISC-V, PowerPC, and other architectures.

For overall backend coordination, see [Backend System](#2.3). For GPU acceleration alternatives, see [Vulkan Backend](#2.4.1), [Metal Backend](#2.4.3), and other accelerator pages.

---

## Runtime Variant Dispatch and Feature Detection

The CPU backend can be built with multiple architecture-specific variants (e.g., AVX2, AVX512, Arm SVE) that are dynamically or statically dispatched at runtime. Feature detection code is compiled as separate object targets without Link Time Optimization (LTO) to ensure that architecture-specific probes do not cause illegal instructions (`SIGILL`) on mismatched hardware.

```mermaid
graph TD
    subgraph "Build System Configuration"
        CMake["ggml/src/ggml-cpu/CMakeLists.txt"] --> FeatsObj["ggml_add_cpu_backend_features<br/>-fno-lto"]
        FeatsObj --> ArchFeats["cpu-feats.cpp"]
    end

    subgraph "Runtime Dispatch"
        Reg["ggml_backend_registry<br/>ggml-backend-reg.cpp"] --> Score["ggml_backend_score()"]
        Score --> FeatCheck["cpu_feature detection"]
        FeatCheck --> LoadVar["Load optimal ggml-cpu variant"]
    end
```

**Sources:** `ggml/src/ggml-cpu/CMakeLists.txt:1-18]`, `ggml/src/ggml-backend-reg.cpp:171-173`

---

## SIMD Instruction Set Mappings

The CPU backend abstracts architecture-specific SIMD intrinsics through `simd-mappings.h` and `vec.h`. Operations are mapped via uniform macros (`GGML_F32xt`, `GGML_F32xt_LOAD`, `GGML_F32xt_FMA`) across supported architectures.

### Architectural Mapping Table

| Architecture | SIMD Extension | Key Code Symbols & Files |
| :--- | :--- | :--- |
| **x86 / x86_64** | AVX2, AVX512, FMA, F16C | `__AVX2__`, `__AVX512F__`, `__FMA__`, `_mm256_fmadd_ps` [ggml/src/ggml-cpu/llamafile/sgemm.cpp:87-103]() |
| **ARM / AArch64** | NEON, DotProd, SVE, SME | `__ARM_NEON`, `__ARM_FEATURE_DOTPROD`, `__ARM_FEATURE_SVE` [ggml/src/ggml-cpu/simd-mappings.h:5-15](), [ggml/src/ggml-cpu/vec.h:17-44]() |
| **RISC-V** | Vector Extension (RVV) | `__riscv_v_intrinsic`, `<riscv_vector.h>`, `vfloat32m1_t` [ggml/src/ggml-cpu/simd-mappings.h:17-19](), [ggml/src/ggml-cpu/llamafile/sgemm.cpp:183-189]() |
| **PowerPC** | VSX / Power9 | `__POWER9_VECTOR__`, `xscvhpdp`, `mtfprd` [ggml/src/ggml-cpu/simd-mappings.h:66-96]() |
| **s390x** | VXE / VXE2 | `__VXE__`, `__VXE2__`, `vec_add` [ggml/src/ggml-cpu/ggml-cpu-impl.h:65-72]() |

```mermaid
graph TB
    subgraph "Generic Operation Layer"
        VecOps["ggml_vec_* functions<br/>vec.h / vec.cpp"]
    end

    subgraph "SIMD Abstraction (simd-mappings.h)"
        Macro["GGML_F32xt_FMA"]
    end

    subgraph "Hardware Intrinsics"
        AVX2["_mm256_fmadd_ps<br/>(x86)"]
        NEON["vfmaq_f32<br/>(ARM)"]
        SVE["svmad_f32_m<br/>(ARM SVE)"]
        RVV["__riscv_vfmacc<br/>(RISC-V)"]
    end

    VecOps --> Macro
    Macro --> AVX2
    Macro --> NEON
    Macro --> SVE
    Macro --> RVV
```

**Sources:** `ggml/src/ggml-cpu/simd-mappings.h:1-200]`, `ggml/src/ggml-cpu/vec.h:1-100]`, `ggml/src/ggml-cpu/ggml-cpu-impl.h:45-72]`

---

## Weight Repacking and Quantization Layouts

To eliminate unpacking overhead during matrix multiplication, whisper.cpp supports runtime weight conversion and interleaving (controlled by `GGML_CPU_REPACK`). Quantized blocks such as `Q4_0`, `Q8_0`, and `Q8_K` are repacked into multi-row interleaved layouts (`block_q8_0x4`, etc.) in `repack.cpp` and architecture-specific subdirectories.

```mermaid
graph LR
    RawWeights["Standard Quantized Weights<br/>(Q4_0, Q8_0, QK_K)"] --> RepackFn["ggml_quantize_mat_*<br/>repack.cpp"]
    RepackFn --> Interleaved["Interleaved Block Layout<br/>(block_q8_0x4, block_q8_Kx4)"]
    Interleaved --> GEMV["Optimized GEMV / GEMM Kernels"]
```

- **Generic Repack Functions**: Implemented in `ggml/src/ggml-cpu/repack.cpp` (e.g., `ggml_quantize_mat_q8_0_4x4_generic`, `ggml_quantize_mat_q8_0_4x8_generic`) [ggml/src/ggml-cpu/repack.cpp:135-204]().
- **Architecture Fallbacks**: Selected via `ggml/src/ggml-cpu/arch-fallback.h` to hook native assembly routines where available [ggml/src/ggml-cpu/arch-fallback.h:1-119]().
- **ARM Vector Repack**: Optimized NEON/DotProd repack variants in `ggml/src/ggml-cpu/arch/arm/repack.cpp` [ggml/src/ggml-cpu/arch/arm/repack.cpp:51-178]().

**Sources:** `ggml/src/ggml-cpu/repack.cpp:1-204]`, `ggml/src/ggml-cpu/arch-fallback.h:1-119]`, `ggml/src/ggml-cpu/arch/arm/repack.cpp:51-178]`

---

## Llamafile SGEMM

Multithreaded CPU matrix multiplication for contiguous tensors ($C = A^T \cdot B$) is implemented using the Llamafile SGEMM engine located in `ggml/src/ggml-cpu/llamafile/sgemm.cpp`. 

- **Design**: Optimized for matrix blocks fitting within CPU caches without invoking dynamic memory allocation (`malloc`) during execution [ggml/src/ggml-cpu/llamafile/sgemm.cpp:33-36]().
- **Template Dispatch**: The `madd` template function specializes across SSE, AVX, AVX2, AVX-512, ARM NEON, SVE, and RISC-V vector intrinsics [ggml/src/ggml-cpu/llamafile/sgemm.cpp:130-189]().

```mermaid
graph TD
    SGEMM["ggml_row_gemm / sgemm.cpp"] --> Template["madd<T, U>(a, b, c)"]
    Template --> AVX512["_mm512_fmadd_ps"]
    Template --> FMA["_mm256_fmadd_ps"]
    Template --> NEON["vfmaq_f32"]
    Template --> RISCV["__riscv_vfmacc_vv_f32m1"]
```

**Sources:** `ggml/src/ggml-cpu/llamafile/sgemm.cpp:1-196]`, `ggml/src/ggml-cpu/llamafile/sgemm.h:1-50]`

---

## Advanced Hardware Acceleration Modules

### Intel AMX (Advanced Matrix Extensions)
Intel AMX support provides high-throughput matrix multiplication using tile registers (`AMX-TILE`, `AMX-INT8`, `AMX-BF16`).
- **Files**: `ggml/src/ggml-cpu/amx/amx.cpp`, `ggml/src/ggml-cpu/amx/mmq.cpp`
- **Capabilities**: Directly offloads quantized and bfloat16 matrix multiplication blocks to AMX tiles.

### Arm KleidiAI
KleidiAI provides Arm-optimized micro-kernels for matrix multiplication and dot products, leveraging SVE and SME (Scalable Matrix Extension) capabilities.
- **File**: `ggml/src/ggml-cpu/kleidiai/kleidiai.cpp`
- **Implementation**: Dynamically inspects runtime CPU features (such as `has_sme` and Streaming Mode Compute Units via `SMIDR_EL1`) to select specialized micro-kernels for Q4, Q8, and FP32 operations [ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:151-221]().

### SpacemiT IME (Instruction Matrix Extensions)
SpacemiT custom vector extensions for RISC-V platforms are supported via dedicated kernels.
- **Files**: `ggml/src/ggml-cpu/spacemit/ime.cpp`, `ggml/src/ggml-cpu/spacemit/ime1_kernels.cpp`, `ggml/src/ggml-cpu/spacemit/ime2_kernels.cpp`
- **Capabilities**: Provides accelerated vector operations tailored for SpacemiT X60 processors.

```mermaid
graph TB
    subgraph "Advanced CPU Accelerator Modules"
        AMX["Intel AMX<br/>amx.cpp / mmq.cpp"]
        KLAI["Arm KleidiAI<br/>kleidiai.cpp"]
        IME["SpacemiT IME<br/>ime.cpp"]
    end

    subgraph "Dispatch & Execution"
        CPUCore["ggml-cpu Engine"]
    end

    CPUCore --> AMX
    CPUCore --> KLAI
    CPUCore --> IME
```

**Sources:** `ggml/src/ggml-cpu/amx/amx.cpp:1-50]`, `ggml/src/ggml-cpu/kleidiai/kleidiai.cpp:1-221]`, `ggml/src/ggml-cpu/spacemit/ime.cpp:1-50]`

---

