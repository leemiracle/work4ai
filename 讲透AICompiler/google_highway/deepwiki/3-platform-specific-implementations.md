<!-- source: DeepWiki mcp.deepwiki.com · repo google/highway · page 3 Platform-Specific Implementations · fetched 2026-11-17 -->

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hwy/ops/arm_neon-inl.h](hwy/ops/arm_neon-inl.h)
- [hwy/ops/arm_sve-inl.h](hwy/ops/arm_sve-inl.h)
- [hwy/ops/generic_ops-inl.h](hwy/ops/generic_ops-inl.h)
- [hwy/ops/ppc_vsx-inl.h](hwy/ops/ppc_vsx-inl.h)
- [hwy/ops/rvv-inl.h](hwy/ops/rvv-inl.h)
- [hwy/ops/wasm_128-inl.h](hwy/ops/wasm_128-inl.h)
- [hwy/ops/x86_128-inl.h](hwy/ops/x86_128-inl.h)
- [hwy/ops/x86_256-inl.h](hwy/ops/x86_256-inl.h)

</details>



This document covers Highway's platform-specific SIMD implementations and how the library abstracts vector operations across different CPU architectures. It explains the target system, dispatch mechanism, and the structure of platform-specific code.

For information about the dispatch mechanism and target detection, see [Dispatch Mechanism](#2.2). For details about specific SIMD operations, see [Vector Operations API](#2.3).

## Overview

Highway implements SIMD operations across multiple CPU architectures by defining "targets" - specific instruction set combinations that represent different SIMD capabilities. Each target maps to platform-specific implementation files that provide the same unified API using native intrinsics for that architecture.

The library supports the following major architectures:
- **x86/x64**: SSE2, SSSE3, SSE4, AVX2, AVX-512, and AVX10 variants.
- **ARM**: NEON (with/without AES), SVE, SVE2.
- **RISC-V**: RVV (RISC-V Vector extension).
- **PowerPC**: VSX (Power8/9/10).
- **IBM Z**: Z14, Z15.
- **WebAssembly**: WASM SIMD, WASM_EMU256.
- **Fallback**: EMU128, SCALAR.

## Target Architecture

The following diagram illustrates the hierarchy of targets within major architecture families.

### Target Hierarchy and Feature Inheritance
```mermaid
graph TB
    subgraph "Target Hierarchy"
        subgraph "x86 Targets"
            SSE2["HWY_SSE2<br/>sse2"]
            SSSE3["HWY_SSSE3<br/>sse2,ssse3"]  
            SSE4["HWY_SSE4<br/>+sse4.1,sse4.2,aes,pclmul"]
            AVX2["HWY_AVX2<br/>+avx,avx2,bmi,bmi2,fma"]
            AVX3["HWY_AVX3<br/>+avx512f,avx512cd,avx512vl,avx512dq,avx512bw"]
            AVX3_DL["HWY_AVX3_DL<br/>+vpclmulqdq,avx512vbmi,avx512vbmi2,vaes,avx512vnni"]
            AVX3_ZEN4["HWY_AVX3_ZEN4<br/>+avx512bf16"]
            AVX10_2["HWY_AVX10_2<br/>+avx10.2 ops"]
        end
        
        subgraph "ARM Targets"
            NEON_NO_AES["HWY_NEON_WITHOUT_AES"]
            NEON["HWY_NEON<br/>+AES support"]
            NEON_BF16["HWY_NEON_BF16<br/>+fp16/dot/bf16"]
            SVE["HWY_SVE<br/>Scalable Vector Extension"]
            SVE2["HWY_SVE2<br/>SVE2 instructions"]
            SVE2_128["HWY_SVE2_128<br/>Specialized for 128-bit"]
        end
        
        subgraph "Other Architectures"
            RVV["HWY_RVV<br/>RISC-V Vector"]
            PPC8["HWY_PPC8<br/>Power8 VSX"]
            PPC9["HWY_PPC9<br/>Power9 VSX"]
            PPC10["HWY_PPC10<br/>Power10 VSX"]
            WASM["HWY_WASM<br/>WebAssembly SIMD"]
            WASM_EMU256["HWY_WASM_EMU256<br/>Emulated 256-bit"]
        end
        
        subgraph "Fallbacks"
            EMU128["HWY_EMU128<br/>Emulated 128-bit vectors"]
            SCALAR["HWY_SCALAR<br/>Single-lane fallback"]
        end
    end
    
    SSE2 --> SSSE3
    SSSE3 --> SSE4  
    SSE4 --> AVX2
    AVX2 --> AVX3
    AVX3 --> AVX3_DL
    AVX3_DL --> AVX3_ZEN4
    AVX3_ZEN4 --> AVX10_2
    
    NEON_NO_AES --> NEON
    NEON --> NEON_BF16
    SVE --> SVE2
    
    PPC8 --> PPC9
    PPC9 --> PPC10
```

Sources: [hwy/ops/x86_128-inl.h:34-41](), [hwy/ops/x86_256-inl.h:50-76](), [hwy/ops/arm_sve-inl.h:31-35](), [hwy/ops/ppc_vsx-inl.h:50-68]()

## Implementation File Structure

Each target is implemented through specific header files in the `hwy/ops/` directory. These files provide platform-specific intrinsic implementations behind Highway's unified API.

### Target to Code Entity Mapping
```mermaid
graph LR
    subgraph "Target to Implementation Mapping"
        subgraph "x86 Targets"
            X86_128[HWY_SSSE3/HWY_SSE4] --> X86_128_FILE["hwy/ops/x86_128-inl.h"]
            X86_256[HWY_AVX2] --> X86_256_FILE["hwy/ops/x86_256-inl.h"] 
            X86_512[HWY_AVX3*] --> X86_512_FILE["hwy/ops/x86_512-inl.h"]
        end
        
        subgraph "ARM Targets"
            ARM_NEON[HWY_NEON*] --> ARM_NEON_FILE["hwy/ops/arm_neon-inl.h"]
            ARM_SVE[HWY_SVE*] --> ARM_SVE_FILE["hwy/ops/arm_sve-inl.h"]
        end
        
        subgraph "Other Platforms"
            RVV_TARGET[HWY_RVV] --> RVV_FILE["hwy/ops/rvv-inl.h"]
            PPC_TARGET[HWY_PPC*] --> PPC_FILE["hwy/ops/ppc_vsx-inl.h"]
            WASM_TARGET[HWY_WASM*] --> WASM_FILE["hwy/ops/wasm_128-inl.h"]
        end
        
        subgraph "Shared Components"
            GENERIC[All Targets] --> GENERIC_FILE["hwy/ops/generic_ops-inl.h"]
            SHARED[All Targets] --> SHARED_FILE["hwy/ops/shared-inl.h"]
        end
    end
```

Sources: [hwy/ops/x86_128-inl.h:43](), [hwy/ops/x86_256-inl.h:82-84](), [hwy/ops/arm_neon-inl.h:25](), [hwy/ops/arm_sve-inl.h:22](), [hwy/ops/rvv-inl.h:34](), [hwy/ops/ppc_vsx-inl.h:43](), [hwy/ops/wasm_128-inl.h:22](), [hwy/ops/generic_ops-inl.h:19-25]()

## x86 Implementation

The x86 implementations are split across three main files based on vector width.
- `x86_128-inl.h`: Implements `Vec128` using SSE2 through SSE4 intrinsics. It defines `Raw128` structures to map Highway types to `__m128i`, `__m128`, and `__m128d` [hwy/ops/x86_128-inl.h:82-101]().
- `x86_256-inl.h`: Implements `Vec256` using AVX2. It handles `__m256i`, `__m256`, and `__m256d` [hwy/ops/x86_256-inl.h:91-109]().
- `x86_512-inl.h`: Implements `Vec512` using AVX-512.

These files also handle the transition to AVX-512 masking (opmask registers `__mmask8` to `__mmask64`) when the target is `HWY_AVX3` or higher [hwy/ops/x86_128-inl.h:152-176]().

For details, see [x86 Implementation](#3.1).

## ARM Implementation

The ARM implementation covers both fixed-size NEON vectors and scalable SVE vectors.
- **NEON**: Uses `Vec128` and extensive macros like `HWY_NEON_DEF_FUNCTION` to wrap `arm_neon.h` intrinsics for various lane sizes [hwy/ops/arm_neon-inl.h:79-143]().
- **SVE**: Supports scalable vectors where the length is not known at compile time. It uses `svptrue_b*` for predicates and `svld1_*` for loads [hwy/ops/arm_sve-inl.h:17-20]().

For details, see [ARM Implementation](#3.2).

## RISC-V and Other Architectures

- **RISC-V (RVV)**: Implements scalable vectors using the RISC-V Vector extension. It uses a `kPow2` parameter in the `Simd` tag to determine the `LMUL` (Vector Length Multiplier), allowing vectors to span multiple registers [hwy/ops/rvv-inl.h:55-61]().
- **PowerPC (VSX)**: Implements 128-bit vectors using Altivec/VSX intrinsics. It defines `Raw128` to map to `__vector` types [hwy/ops/ppc_vsx-inl.h:89-120]().
- **WebAssembly**: Implements 128-bit SIMD using `wasm_simd128.h`. It also supports an emulated 256-bit target (`HWY_WASM_EMU256`) [hwy/ops/wasm_128-inl.h:19-54]().

For details, see [RISC-V and Other Architectures](#3.3).

## Fallback Implementations

When native SIMD is unavailable, Highway provides fallback targets:
- `HWY_SCALAR`: Implements a single-lane "vector" (`Vec1`).
- `HWY_EMU128`: Provides a 128-bit vector implementation using raw arrays, ensuring code remains portable even on non-SIMD platforms.
- **Generic Synthesis**: Many complex operations are synthesized in `generic_ops-inl.h` using more basic primitives. For example, `Clamp` is implemented using `Min` and `Max` [hwy/ops/generic_ops-inl.h:57-60]().

For details, see [Fallback Implementations](#3.4).

Sources: [hwy/ops/x86_128-inl.h](), [hwy/ops/x86_256-inl.h](), [hwy/ops/arm_neon-inl.h](), [hwy/ops/arm_sve-inl.h](), [hwy/ops/rvv-inl.h](), [hwy/ops/ppc_vsx-inl.h](), [hwy/ops/wasm_128-inl.h](), [hwy/ops/generic_ops-inl.h]()

---

