<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Vector Extensions (SSE/AVX) · fetched 2026-11-17 -->

# Vector Extensions (SSE/AVX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/i386/acev1intrin.h](gcc/config/i386/acev1intrin.h)
- [gcc/config/i386/avx10v2auxintrin.h](gcc/config/i386/avx10v2auxintrin.h)
- [gcc/config/i386/driver-i386.cc](gcc/config/i386/driver-i386.cc)
- [gcc/config/i386/i386-builtin-types.def](gcc/config/i386/i386-builtin-types.def)
- [gcc/config/i386/i386-builtin.def](gcc/config/i386/i386-builtin.def)
- [gcc/config/i386/i386-expand.cc](gcc/config/i386/i386-expand.cc)
- [gcc/config/i386/i386-protos.h](gcc/config/i386/i386-protos.h)
- [gcc/config/i386/i386.cc](gcc/config/i386/i386.cc)
- [gcc/config/i386/i386.h](gcc/config/i386/i386.h)
- [gcc/config/i386/i386.md](gcc/config/i386/i386.md)
- [gcc/config/i386/predicates.md](gcc/config/i386/predicates.md)
- [gcc/config/i386/sse.md](gcc/config/i386/sse.md)
- [gcc/config/i386/x86-tune-costs.h](gcc/config/i386/x86-tune-costs.h)
- [gcc/config/i386/x86-tune-sched.cc](gcc/config/i386/x86-tune-sched.cc)
- [gcc/config/i386/x86-tune.def](gcc/config/i386/x86-tune.def)
- [gcc/doc/tm.texi](gcc/doc/tm.texi)
- [gcc/doc/tm.texi.in](gcc/doc/tm.texi.in)
- [gcc/target.def](gcc/target.def)
- [gcc/targhooks.cc](gcc/targhooks.cc)
- [gcc/targhooks.h](gcc/targhooks.h)
- [gcc/testsuite/g++.dg/other/i386-2.C](gcc/testsuite/g++.dg/other/i386-2.C)
- [gcc/testsuite/g++.dg/other/i386-3.C](gcc/testsuite/g++.dg/other/i386-3.C)
- [gcc/testsuite/g++.target/i386/avx512-pr71921.C](gcc/testsuite/g++.target/i386/avx512-pr71921.C)
- [gcc/testsuite/g++.target/i386/pr71921.C](gcc/testsuite/g++.target/i386/pr71921.C)
- [gcc/testsuite/gcc.target/i386/ace-check.h](gcc/testsuite/gcc.target/i386/ace-check.h)
- [gcc/testsuite/gcc.target/i386/acev1-1.c](gcc/testsuite/gcc.target/i386/acev1-1.c)
- [gcc/testsuite/gcc.target/i386/apx-zu-4.c](gcc/testsuite/gcc.target/i386/apx-zu-4.c)
- [gcc/testsuite/gcc.target/i386/avx-1.c](gcc/testsuite/gcc.target/i386/avx-1.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1b.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1b.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1i.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1i.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1j.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1j.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1k.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1k.c)
- [gcc/testsuite/gcc.target/i386/avx_vbroadcastf128.c](gcc/testsuite/gcc.target/i386/avx_vbroadcastf128.c)
- [gcc/testsuite/gcc.target/i386/c86-4g-m7-vect-load-cost-reduc.c](gcc/testsuite/gcc.target/i386/c86-4g-m7-vect-load-cost-reduc.c)
- [gcc/testsuite/gcc.target/i386/pr122598.c](gcc/testsuite/gcc.target/i386/pr122598.c)
- [gcc/testsuite/gcc.target/i386/pr126283.c](gcc/testsuite/gcc.target/i386/pr126283.c)
- [gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c](gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c)
- [gcc/testsuite/gcc.target/i386/pr127720-f16c.c](gcc/testsuite/gcc.target/i386/pr127720-f16c.c)
- [gcc/testsuite/gcc.target/i386/sse-12.c](gcc/testsuite/gcc.target/i386/sse-12.c)
- [gcc/testsuite/gcc.target/i386/sse-13.c](gcc/testsuite/gcc.target/i386/sse-13.c)
- [gcc/testsuite/gcc.target/i386/sse-14.c](gcc/testsuite/gcc.target/i386/sse-14.c)
- [gcc/testsuite/gcc.target/i386/sse-22.c](gcc/testsuite/gcc.target/i386/sse-22.c)
- [gcc/testsuite/gcc.target/i386/sse-23.c](gcc/testsuite/gcc.target/i386/sse-23.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c)
- [gcc/testsuite/gcc.target/i386/xchg-1.c](gcc/testsuite/gcc.target/i386/xchg-1.c)
- [gcc/testsuite/gcc.target/i386/xchg-2.c](gcc/testsuite/gcc.target/i386/xchg-2.c)

</details>



## Purpose and Scope

This document describes the implementation of x86 SIMD vector extensions (SSE, AVX, AVX-512, AVX10) in the GCC x86/x86-64 backend. It covers register architecture, vector instruction patterns, intrinsic header mappings, cost modeling, and optimization strategies specific to vector operations. For general x86 code generation topics, see [Core Code Generation](#5.4.1).

The x86 vector instruction set has evolved through several generations:
- **SSE/SSE2/SSE3/SSE4**: 128-bit XMM registers (`xmm0-xmm15`).
- **AVX/AVX2**: 256-bit YMM registers (`ymm0-ymm15`).
- **AVX-512**: 512-bit ZMM registers (`zmm0-zmm31`) and mask registers (`k0-k7`).
- **AVX10**: A convergence of AVX-512 features with support for multiple vector lengths (128/256/512).

Sources: [gcc/config/i386/i386.cc:1-186](), [gcc/config/i386/sse.md:1-292]()

## Register Architecture

### Register Classes and Hierarchy

The x86 backend defines several register classes for vector operations, organized hierarchically based on ISA extensions in `regclass_map` [gcc/config/i386/i386.cc:146-182]().

```mermaid
graph TB
    subgraph "Register Class Hierarchy"
        SSE_FIRST_REG["SSE_FIRST_REG<br/>(reg 20)"[i386.cc]]
        SSE_REGS["SSE_REGS<br/>xmm0-xmm15"[i386.cc]]
        ALL_SSE_REGS["ALL_SSE_REGS<br/>xmm0-xmm31"[i386.cc]]
        MMX_REGS["MMX_REGS<br/>mm0-mm7"[i386.cc]]
        MASK_REGS["MASK_REGS<br/>k1-k7"[i386.cc]]
        ALL_MASK_REGS["ALL_MASK_REGS<br/>k0-k7"[i386.cc]]
    end
    
    subgraph "Physical Aliasing"
        XMM["XMM Registers<br/>128-bit"]
        YMM["YMM Registers<br/>256-bit (alias XMM)"]
        ZMM["ZMM Registers<br/>512-bit (alias YMM/XMM)"]
        KMASK["Mask Registers<br/>k0-k7 (AVX-512)"]
    end
    
    SSE_FIRST_REG --> SSE_REGS
    SSE_REGS --> ALL_SSE_REGS
    XMM -.aliases.-> YMM
    YMM -.aliases.-> ZMM
    ALL_MASK_REGS --> MASK_REGS
```

Sources: [gcc/config/i386/i386.cc:146-182](), [gcc/config/i386/i386.h:144-158]()

### Register Allocation and Constraints

The mapping of hardware registers to internal indices is defined for both 32-bit and 64-bit modes via `debugger_register_map` [gcc/config/i386/i386.cc:190-212]().

| Register Range | GCC Internal Index | Class | ISA Requirement |
|---------------|--------------|-------|-----------------|
| 20-27 | `SSE_FIRST_REG` to 27 | `SSE_REGS` | `TARGET_SSE` [gcc/config/i386/i386.cc:158-160]() |
| 44-51 | 44 to 51 | `SSE_REGS` | `TARGET_64BIT` [gcc/config/i386/i386.cc:167-168]() |
| 52-67 | 52 to 67 | `ALL_SSE_REGS` | `TARGET_AVX512F` [gcc/config/i386/i386.cc:170-173]() |
| 68-75 | 68 to 75 | `ALL_MASK_REGS` | `TARGET_AVX512F` [gcc/config/i386/i386.cc:175-176]() |

Sources: [gcc/config/i386/i386.cc:146-212](), [gcc/config/i386/i386.h:50-61]()

## Vector Modes and Data Types

### Supported Vector Modes

The backend supports a wide range of vector modes for different element types and sizes, iterated using `VMOVE` and related iterators across machine description files [gcc/config/i386/sse.md:1-292]() and header definitions [gcc/config/i386/i386.h:122-159]().

| Mode | Elements | Element Type | Total Size | ISA |
|------|----------|--------------|------------|-----|
| `V4SF` | 4 | float (32-bit) | 128-bit | SSE [gcc/config/i386/i386-builtin.def:37-43]() |
| `V2DF` | 2 | double (64-bit) | 128-bit | SSE2 [gcc/config/i386/i386-builtin.def:50-55]() |
| `V8SF` | 8 | float (32-bit) | 256-bit | AVX [gcc/config/i386/sse.md:68-76]() |
| `V16SF` | 16 | float (32-bit) | 512-bit | AVX-512 [gcc/config/i386/sse.md:83-103]() |
| `V16HF` | 16 | half-float (16-bit) | 256-bit | AVX10/AVX512FP16 [gcc/config/i386/sse.md:178-186]() |
| `V8BF` | 8 | bfloat16 (16-bit) | 128-bit | AVX10/AVX512BF16 [gcc/config/i386/sse.md:175-177]() |

Sources: [gcc/config/i386/sse.md:68-199](), [gcc/config/i386/i386.h:122-159]()

## Instruction Patterns and Classification

### Instruction Type Taxonomy

The machine description categorizes vector instructions using attributes in `i386.md` and `sse.md` [gcc/config/i386/i386.md:538-554]().

```mermaid
graph TB
    subgraph "Instruction Mapping (Code Entity Space)"
        SSE_TYPES["Vector Instruction Patterns" [sse.md]]
        SSE_TYPES --> unspec_mov["UNSPEC_MOVNT<br/>(sse.md)"]
        SSE_TYPES --> unspec_vperm["UNSPEC_VPERMIL<br/>(sse.md)"]
        SSE_TYPES --> unspec_vtern["UNSPEC_VTERNLOG<br/>(sse.md)"]
        SSE_TYPES --> unspec_mask["UNSPEC_MASKLOAD<br/>(sse.md)"]
    end
    
    subgraph "Expansion Engine (i386-expand.cc)"
        SPLIT_DOUBLE["split_double_mode"<br/>(i386-expand.cc)]
        SPLIT_CONCAT["split_double_concat"<br/>(i386-expand.cc)]
    end
    
    unspec_mov --> SPLIT_DOUBLE
    unspec_vperm --> SPLIT_CONCAT
```

Sources: [gcc/config/i386/i386.md:68-228](), [gcc/config/i386/sse.md:20-292](), [gcc/config/i386/i386-expand.cc:105-245]()

### ISA Feature Detection and Predicates

Instruction availability is controlled by target flags like `TARGET_AVX`, `TARGET_AVX512F`, and `TARGET_APX_EGPR` [gcc/config/i386/i386.h:42-61](). Predicates in `predicates.md` validate operands for these instructions.

- `sse_reg_operand`: Matches any SSE register [gcc/config/i386/predicates.md:65-67]().
- `mask_reg_operand`: Matches AVX-512 mask registers `k0-k7` [gcc/config/i386/predicates.md:96-98]().
- `register_ssemem_operand`: Matches register or memory, specifically for `TARGET_SSE_MATH` [gcc/config/i386/predicates.md:123-127]().

Sources: [gcc/config/i386/i386.h:42-61](), [gcc/config/i386/predicates.md:65-127]()

## Cost Modeling

### Processor Costs Structure

The `processor_costs` structure defines relative costs for vector operations, used by the register allocator and vectorizer [gcc/config/i386/i386.h:122-159]().

| Field | Description |
|-------|-------------|
| `xmm_move` | Cost of moving an XMM register [gcc/config/i386/i386.h:143]() |
| `ymm_move` | Cost of moving a YMM register [gcc/config/i386/i386.h:144]() |
| `zmm_move` | Cost of moving a ZMM register [gcc/config/i386/i386.h:145]() |
| `sse_load` | Array of costs for loading 32/64/128/256/512-bit vectors [gcc/config/i386/i386.h:146-147]() |
| `sse_to_integer` | Cost of moving from SSE to general-purpose registers [gcc/config/i386/i386.h:150]() |

Sources: [gcc/config/i386/i386.h:122-159](), [gcc/config/i386/i386.cc:128-132]()

## Optimization Tuning Features

### X86 Tuning Definitions

Tuning features are defined in `x86-tune.def` and control how the backend generates vector code for specific microarchitectures.

- `X86_TUNE_SSE_PARTIAL_REG_DEPENDENCY`: Promotes store destinations to 128-bit to allow register renaming [gcc/config/i386/x86-tune.def:58-67]().
- `X86_TUNE_SSE_SPLIT_REGS`: Used for architectures where dependencies are resolved on register parts (e.g., Athlon K8) [gcc/config/i386/x86-tune.def:92-96]().
- `X86_TUNE_DEST_FALSE_DEP_FOR_GLC`: Inserts zero-idioms to break false dependencies on Alder Lake/Sapphire Rapids [gcc/config/i386/x86-tune.def:89-90]().

Sources: [gcc/config/i386/x86-tune.def:58-105]()

## Implementation of Vector Builtins

### Builtin Categories

Vector builtins are defined in `i386-builtin.def` and mapped to RTL patterns via `BDESC` and `BDESC_FIRST` macros [gcc/config/i386/i386-builtin.def:26-35]().

Key functions in `i386-expand.cc` handle the lowering of these builtins and vector operations to RTL:
- `split_double_mode`: Splits double-mode RTL references into pairs of half-mode references [gcc/config/i386/i386-expand.cc:105-174]().
- `split_double_concat`: Emits double-word assignments from split components [gcc/config/i386/i386-expand.cc:178-245]().
- `ix86_expand_vector_move`: Handles vector moves and alignment requirements [gcc/config/i386/i386-protos.h:109-111]().
- `ix86_expand_vector_logical_operator`: Lowers vector bitwise logic operations [gcc/config/i386/i386-protos.h:125-127]().

Sources: [gcc/config/i386/i386-builtin.def:26-98](), [gcc/config/i386/i386-expand.cc:105-245](), [gcc/config/i386/i386-protos.h:109-127]()

---

