<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page CPU GEMM Optimization · fetched 2026-11-19 -->

# CPU GEMM Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/iqk_mul_mat_arm82.cpp](llamafile/iqk_mul_mat_arm82.cpp)
- [llamafile/sgemm.cpp](llamafile/sgemm.cpp)
- [llamafile/sgemm.h](llamafile/sgemm.h)
- [llamafile/tinyblas_cpu.h](llamafile/tinyblas_cpu.h)
- [llamafile/tinyblas_cpu_mixmul.inc](llamafile/tinyblas_cpu_mixmul.inc)
- [llamafile/tinyblas_cpu_sgemm.inc](llamafile/tinyblas_cpu_sgemm.inc)
- [llamafile/tinyblas_cpu_sgemm_arm82.cpp](llamafile/tinyblas_cpu_sgemm_arm82.cpp)
- [llamafile/tinyblas_cpu_unsupported.cpp](llamafile/tinyblas_cpu_unsupported.cpp)
- [tests/BUILD.mk](tests/BUILD.mk)

</details>



## Purpose and Scope

This page documents the optimized CPU matrix multiplication kernels used by llamafile for inference. These kernels implement efficient computation of `C = Aᵀ * B` (transposed matrix-matrix multiplication) through architecture-specific SIMD optimizations and register tiling strategies.

The implementation is called "tinyBLAS" and focuses on small-to-medium matrices that fit in CPU cache without requiring explicit blocking or memory allocation [llamafile/tinyblas_cpu_sgemm.inc:32-35](). The kernels achieve performance through:

- Runtime dispatch to microarchitecture-specific implementations [llamafile/sgemm.cpp:47-138]()
- SIMD vectorization (AVX, AVX2, AVX-512, NEON) [llamafile/tinyblas_cpu.h:130-188]()
- Register tiling to maximize data reuse [llamafile/tinyblas_cpu.h:432-530]()
- Logarithmic accumulation using the ruler function to minimize roundoff errors [llamafile/tinyblas_cpu.h:547-569]()
- Support for floating-point (F32, F16, BF16) and quantized (Q8_0, IQK) data types [llamafile/tinyblas_cpu_sgemm.inc:49-218]()

**Sources:** [llamafile/tinyblas_cpu.h:20-41](), [llamafile/sgemm.h:24-57](), [llamafile/tinyblas_cpu_sgemm.inc:32-41]()

## Runtime Kernel Dispatch

The CPU GEMM implementation uses runtime CPU feature detection to select the optimal kernel for the host processor. This dispatch occurs once at initialization via the `GemmFuncs` constructor [llamafile/sgemm.cpp:54-138]().

### Dispatch Mechanism

```mermaid
graph TB
    Entry["llamafile_sgemm()"]
    Funcs["GemmFuncs constructor<br/>(llamafile/sgemm.cpp:54)"]
    
    subgraph "x86_64 Detection"
        CPUID["X86_HAVE() macros<br/>(llamafile/sgemm.cpp:65)"]
        AVX512["AVX512F + VL + BW + DQ + VNNI + BF16"]
        AVX512F["AVX512F only"]
        AVXVNNI["AVXVNNI"]
        AVX2["AVX2 + FMA"]
        FMA["FMA only"]
        AVX["AVX only"]
        NONE_X86["No AVX support"]
    end
    
    subgraph "ARM64 Detection"
        AUXVAL["getauxval(AT_HWCAP)<br/>(llamafile/sgemm.cpp:121)"]
        ARM82["HWCAP_FPHP + ASIMDHP + ASIMDDP"]
        ARM80["ARM64 baseline"]
    end
    
    subgraph "Selected Implementations"
        ZEN4["llamafile_sgemm_amd_zen4<br/>iqk_mul_mat_moe_zen4"]
        AVX512IMPL["llamafile_sgemm_amd_avx512f"]
        AVXVNNIIMPL["llamafile_sgemm_amd_avxvnni"]
        AVX2IMPL["llamafile_sgemm_amd_avx2"]
        FMAIMPL["llamafile_sgemm_amd_fma"]
        AVXIMPL["llamafile_sgemm_amd_avx"]
        ARM82IMPL["llamafile_sgemm_arm82<br/>iqk_mul_mat_moe_arm82"]
        ARM80IMPL["llamafile_sgemm_arm80"]
        UNSUPPORTED["llamafile_sgemm_unsupported"]
    end
    
    Entry --> Funcs
    Funcs --> CPUID
    Funcs --> AUXVAL
    
    CPUID --> AVX512
    AVX512 -->|Yes| ZEN4
    AVX512 -->|No| AVX512F
    AVX512F -->|Yes| AVX512IMPL
    AVX512F -->|No| AVXVNNI
    AVXVNNI -->|Yes| AVXVNNIIMPL
    AVXVNNI -->|No| AVX2
    AVX2 -->|Yes| AVX2IMPL
    AVX2 -->|No| FMA
    FMA -->|Yes| FMAIMPL
    FMA -->|No| AVX
    AVX -->|Yes| AVXIMPL
    AVX -->|No| NONE_X86
    NONE_X86 --> UNSUPPORTED
    
    AUXVAL --> ARM82
    ARM82 -->|Yes| ARM82IMPL
    ARM82 -->|No| ARM80IMPL
```

The `GemmFuncs` struct in [llamafile/sgemm.cpp:47-139]() performs one-time initialization. Subsequent calls to `llamafile_sgemm()` route through these function pointers [llamafile/sgemm.cpp:153-154]().

**Sources:** [llamafile/sgemm.cpp:47-154](), [llamafile/sgemm.h:39-57]()

### CPU Feature Detection Hierarchy

| Architecture | Feature Flags | Target Processors | Vector Width |
|--------------|---------------|-------------------|--------------|
| **AMD Zen4** | AVX512F, VL, BW, DQ, VNNI, BF16 | AMD Ryzen 7000+ (2023+) | 512-bit [llamafile/sgemm.cpp:73-79]() |
| **Intel Xeon Skylake** | AVX512F | Intel Xeon Skylake-SP (2015+) | 512-bit [llamafile/sgemm.cpp:84-87]() |
| **Intel Alderlake** | AVXVNNI | Intel 12th gen (2021+) | 256-bit [llamafile/sgemm.cpp:88-92]() |
| **Intel Haswell** | AVX2, FMA | Intel Haswell, AMD Excavator | 256-bit [llamafile/sgemm.cpp:96-100]() |
| **AMD Piledriver** | FMA | AMD Piledriver (2011-2014) | 256-bit [llamafile/sgemm.cpp:103-107]() |
| **Intel Sandybridge** | AVX | Intel Sandybridge/Ivybridge | 256-bit [llamafile/sgemm.cpp:111-112]() |
| **ARM v8.2-a** | FPHP, ASIMDHP, ASIMDDP | Apple M1, Raspberry Pi 5 | 128-bit [llamafile/sgemm.cpp:122-128]() |
| **ARM v8.0-a** | Baseline NEON | Raspberry Pi 4 | 128-bit [llamafile/sgemm.cpp:131-132]() |

**Sources:** [llamafile/sgemm.cpp:64-137]()

## Multi-Architecture Build System

Each architecture-specific kernel is compiled as a separate object file with appropriate CPU feature flags enabled. The build system creates multiple variants of the same source code, allowing the runtime dispatcher to choose the best available implementation.

### Compilation Strategy

```mermaid
graph LR
    subgraph "Source Templates"
        SGEMM_INC["tinyblas_cpu_sgemm.inc<br/>(llamafile/tinyblas_cpu_sgemm.inc)"]
        MIXMUL_INC["tinyblas_cpu_mixmul.inc<br/>(llamafile/tinyblas_cpu_mixmul.inc)"]
    end
    
    subgraph "Build Targets (x86_64)"
        AVX_O["tinyblas_cpu_sgemm_amd_avx.o"]
        FMA_O["tinyblas_cpu_sgemm_amd_fma.o"]
        AVX2_O["tinyblas_cpu_sgemm_amd_avx2.o"]
        AVXVNNI_O["tinyblas_cpu_sgemm_amd_avxvnni.o"]
        AVX512_O["tinyblas_cpu_sgemm_amd_avx512f.o"]
        ZEN4_O["tinyblas_cpu_sgemm_amd_zen4.o"]
    end
    
    subgraph "Build Targets (ARM64)"
        ARM80_O["tinyblas_cpu_sgemm_arm80.o"]
        ARM82_O["tinyblas_cpu_sgemm_arm82.o"]
    end
    
    subgraph "Final Library"
        LIB["libllamafile.a"]
    end
    
    SGEMM_INC --> AVX_O
    SGEMM_INC --> FMA_O
    SGEMM_INC --> AVX2_O
    SGEMM_INC --> AVXVNNI_O
    SGEMM_INC --> AVX512_O
    SGEMM_INC --> ZEN4_O
    SGEMM_INC --> ARM80_O
    SGEMM_INC --> ARM82_O
    
    AVX_O --> LIB
    ZEN4_O --> LIB
    ARM82_O --> LIB
```

The Makefile in [tests/BUILD.mk:63-89]() lists various architecture-specific object files required for numerical testing. These files, such as `tinyblas_cpu_sgemm_amd_zen4.o`, are generated by compiling architecture-specific wrappers like [llamafile/tinyblas_cpu_sgemm_arm82.cpp:1-5]().

**Sources:** [tests/BUILD.mk:63-89](), [llamafile/tinyblas_cpu_sgemm_arm82.cpp:1-5]()

## tinyBLAS Template Implementation

The core matrix multiplication kernel is implemented as a C++ template class `tinyBLAS` in [llamafile/tinyblas_cpu.h]().

### Template Parameters and Configuration

The `tinyBLAS` template is defined with parameters for memory configuration, vector width, and data types [llamafile/tinyblas_cpu.h:419-425](). Memory layout is controlled via bit flags `NCA`, `NCB`, and `NCC` [llamafile/tinyblas_cpu.h:99-101]().

**Sources:** [llamafile/tinyblas_cpu.h:99-103](), [llamafile/tinyblas_cpu.h:419-425]()

### Register Tiling Strategy

The kernel uses recursive tiling to maximize register reuse. The `mnpack()` function at [llamafile/tinyblas_cpu.h:432-530]() subdivides the output matrix into tiles.

```mermaid
graph TB
    MATMUL["matmul(m, n)<br/>(llamafile/tinyblas_cpu.h:531)"]
    MNPACK["mnpack(m0, m, n0, n)<br/>Recursive tiling"]
    GEMM55["gemm&lt;5,5&gt;()"]
    GEMM22["gemm&lt;2,2&gt;()"]
    GEMM21["gemm&lt;2,1&gt;()"]
    GEMM11["gemm&lt;1,1&gt;()"]
    
    MATMUL --> MNPACK
    MNPACK -->|"(m-m0)≥5 and (n-n0)≥5"| GEMM55
    MNPACK -->|"(m-m0)≥2 and (n-n0)≥2"| GEMM22
    MNPACK -->|"(m-m0)≥2 and (n-n0)≥1"| GEMM21
    MNPACK -->|"(m-m0)≥1 and (n-n0)≥1"| GEMM11
```

The tile size is selected via a switch on dimensions [llamafile/tinyblas_cpu.h:436-484](). For 32-register architectures like AVX-512 and ARM NEON, a 5×5 tile is preferred [llamafile/tinyblas_cpu.h:68-72]().

**Sources:** [llamafile/tinyblas_cpu.h:432-530](), [llamafile/tinyblas_cpu.h:68-72]()

## Vectorization and SIMD Operations

### Vector Type Abstractions

| ISA | Vector Type | Width | Load Function |
|-----|-------------|-------|---------------|
| SSE | `__m128` | 4×F32 | `_mm_loadu_ps()` [llamafile/tinyblas_cpu.h:312]() |
| AVX | `__m256` | 8×F32 | `_mm256_loadu_ps()` [llamafile/tinyblas_cpu.h:322]() |
| AVX-512 | `__m512` | 16×F32 | `_mm512_loadu_ps()` [llamafile/tinyblas_cpu.h:332]() |
| NEON | `float32x4_t` | 4×F32 | `vld1q_f32()` [llamafile/tinyblas_cpu.h:364]() |

**Sources:** [llamafile/tinyblas_cpu.h:308-399]()

### Fused Multiply-Add (FMA)

The `madd()` template function at [llamafile/tinyblas_cpu.h:196-199]() provides hardware-accelerated FMA. tinyBLAS also supports Kahan summation through the `madder()` function to maintain precision [llamafile/tinyblas_cpu.h:209-214]().

**Sources:** [llamafile/tinyblas_cpu.h:196-238](), [llamafile/tinyblas_cpu.h:209-214]()

## Accumulation Strategy: The Ruler Function

To minimize roundoff error without the cost of full Kahan summation in every step, tinyBLAS uses a logarithmic accumulation pattern based on the ruler function [llamafile/tinyblas_cpu.h:547-569]().

```mermaid
graph TB
    subgraph "Accumulation Loop"
        LOOP["for l = 0 to k by KN*CHUNK*4"]
        FMA["Perform KN*CHUNK*4 FMAs"]
        RULER["rule = bsr(step & -step)<br/>(llamafile/tinyblas_cpu.h:558)"]
        MERGE["Merge Cv with stack[sp]<br/>depth determined by rule"]
        PUSH["Push to stack"]
    end
    
    LOOP --> FMA
    FMA --> RULER
    RULER --> MERGE
    MERGE --> PUSH
    PUSH --> LOOP
```

This pattern ensures that values of similar magnitude are added together, keeping error growth logarithmic relative to the matrix dimension `K` [llamafile/tinyblas_cpu_sgemm.inc:37-38]().

**Sources:** [llamafile/tinyblas_cpu.h:547-569](), [llamafile/tinyblas_cpu_sgemm.inc:37-41]()

## Mixture of Experts (MoE) Optimization

The `MixMul` class in [llamafile/tinyblas_cpu_mixmul.inc:77-155]() implements optimized tensor multiplication for MoE models like Mixtral.

### MoE Data Flow

MoE requires routing tokens to different expert weights based on a routing plan [llamafile/tinyblas_cpu_mixmul.inc:39-50]().

| Entity | Shape | Role |
|--------|-------|------|
| `weights` | [cols, rows, experts] | Expert weight matrices [llamafile/tinyblas_cpu_mixmul.inc:34]() |
| `thought` | [cols, tasks, tokens] | Input hidden states [llamafile/tinyblas_cpu_mixmul.inc:35]() |
| `plan` | [thinkers, tokens] | Routing indices [llamafile/tinyblas_cpu_mixmul.inc:37]() |
| `result` | [rows, thinkers, tokens] | Output tensor [llamafile/tinyblas_cpu_mixmul.inc:36]() |

The implementation manages shared memory for quantized thoughts and row pointers via `allocate_shared_memory()` [llamafile/tinyblas_cpu_mixmul.inc:97-107]().

**Sources:** [llamafile/tinyblas_cpu_mixmul.inc:32-155](), [llamafile/tinyblas_cpu_mixmul.inc:77-95]()

---

