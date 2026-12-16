<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Vector Extensions (SVE, SME, SIMD) · fetched 2026-11-17 -->

# Vector Extensions (SVE, SME, SIMD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/aarch64/aarch64-acle-builtins.cc](gcc/config/aarch64/aarch64-acle-builtins.cc)
- [gcc/config/aarch64/aarch64-acle-builtins.h](gcc/config/aarch64/aarch64-acle-builtins.h)
- [gcc/config/aarch64/aarch64-builtins.cc](gcc/config/aarch64/aarch64-builtins.cc)
- [gcc/config/aarch64/aarch64-builtins.h](gcc/config/aarch64/aarch64-builtins.h)
- [gcc/config/aarch64/aarch64-c.cc](gcc/config/aarch64/aarch64-c.cc)
- [gcc/config/aarch64/aarch64-json-tunings-printer.cc](gcc/config/aarch64/aarch64-json-tunings-printer.cc)
- [gcc/config/aarch64/aarch64-json-tunings-printer.h](gcc/config/aarch64/aarch64-json-tunings-printer.h)
- [gcc/config/aarch64/aarch64-linux.h](gcc/config/aarch64/aarch64-linux.h)
- [gcc/config/aarch64/aarch64-neon-builtins-base.cc](gcc/config/aarch64/aarch64-neon-builtins-base.cc)
- [gcc/config/aarch64/aarch64-neon-builtins-base.def](gcc/config/aarch64/aarch64-neon-builtins-base.def)
- [gcc/config/aarch64/aarch64-neon-sve-bridge-builtins.def](gcc/config/aarch64/aarch64-neon-sve-bridge-builtins.def)
- [gcc/config/aarch64/aarch64-opts.h](gcc/config/aarch64/aarch64-opts.h)
- [gcc/config/aarch64/aarch64-protos.h](gcc/config/aarch64/aarch64-protos.h)
- [gcc/config/aarch64/aarch64-simd-builtin-types.def](gcc/config/aarch64/aarch64-simd-builtin-types.def)
- [gcc/config/aarch64/aarch64-simd-builtins.def](gcc/config/aarch64/aarch64-simd-builtins.def)
- [gcc/config/aarch64/aarch64-simd-pragma-builtins.def](gcc/config/aarch64/aarch64-simd-pragma-builtins.def)
- [gcc/config/aarch64/aarch64-simd.md](gcc/config/aarch64/aarch64-simd.md)
- [gcc/config/aarch64/aarch64-sme.md](gcc/config/aarch64/aarch64-sme.md)
- [gcc/config/aarch64/aarch64-sve-builtins-base.cc](gcc/config/aarch64/aarch64-sve-builtins-base.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-base.def](gcc/config/aarch64/aarch64-sve-builtins-base.def)
- [gcc/config/aarch64/aarch64-sve-builtins-functions.h](gcc/config/aarch64/aarch64-sve-builtins-functions.h)
- [gcc/config/aarch64/aarch64-sve-builtins-shapes.cc](gcc/config/aarch64/aarch64-sve-builtins-shapes.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-shapes.h](gcc/config/aarch64/aarch64-sve-builtins-shapes.h)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.cc](gcc/config/aarch64/aarch64-sve-builtins-sme.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.def](gcc/config/aarch64/aarch64-sve-builtins-sme.def)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.h](gcc/config/aarch64/aarch64-sve-builtins-sme.h)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.cc](gcc/config/aarch64/aarch64-sve-builtins-sve2.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.def](gcc/config/aarch64/aarch64-sve-builtins-sve2.def)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.h](gcc/config/aarch64/aarch64-sve-builtins-sve2.h)
- [gcc/config/aarch64/aarch64-sve-builtins.def](gcc/config/aarch64/aarch64-sve-builtins.def)
- [gcc/config/aarch64/aarch64-sve.md](gcc/config/aarch64/aarch64-sve.md)
- [gcc/config/aarch64/aarch64-sve2.md](gcc/config/aarch64/aarch64-sve2.md)
- [gcc/config/aarch64/aarch64-tuning-enums.def](gcc/config/aarch64/aarch64-tuning-enums.def)
- [gcc/config/aarch64/aarch64.cc](gcc/config/aarch64/aarch64.cc)
- [gcc/config/aarch64/aarch64.h](gcc/config/aarch64/aarch64.h)
- [gcc/config/aarch64/aarch64.md](gcc/config/aarch64/aarch64.md)
- [gcc/config/aarch64/aarch64.opt](gcc/config/aarch64/aarch64.opt)
- [gcc/config/aarch64/arm_neon.h](gcc/config/aarch64/arm_neon.h)
- [gcc/config/aarch64/iterators.md](gcc/config/aarch64/iterators.md)
- [gcc/config/aarch64/predicates.md](gcc/config/aarch64/predicates.md)
- [gcc/config/aarch64/t-aarch64](gcc/config/aarch64/t-aarch64)
- [gcc/testsuite/gcc.dg/rtl/aarch64/subs_general_reg.c](gcc/testsuite/gcc.dg/rtl/aarch64/subs_general_reg.c)
- [gcc/testsuite/gcc.target/aarch64/acle/fcvt_intrinsics.c](gcc/testsuite/gcc.target/aarch64/acle/fcvt_intrinsics.c)
- [gcc/testsuite/gcc.target/aarch64/acle/memtag_1.c](gcc/testsuite/gcc.target/aarch64/acle/memtag_1.c)
- [gcc/testsuite/gcc.target/aarch64/neon/arm_neon_test.h](gcc/testsuite/gcc.target/aarch64/neon/arm_neon_test.h)
- [gcc/testsuite/gcc.target/aarch64/neon/discarded_result.c](gcc/testsuite/gcc.target/aarch64/neon/discarded_result.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vaes.c](gcc/testsuite/gcc.target/aarch64/neon/vaes.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vext.c](gcc/testsuite/gcc.target/aarch64/neon/vext.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vhadd.c](gcc/testsuite/gcc.target/aarch64/neon/vhadd.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vrev.c](gcc/testsuite/gcc.target/aarch64/neon/vrev.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vrhadd.c](gcc/testsuite/gcc.target/aarch64/neon/vrhadd.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsha1.c](gcc/testsuite/gcc.target/aarch64/neon/vsha1.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsm3.c](gcc/testsuite/gcc.target/aarch64/neon/vsm3.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsm4.c](gcc/testsuite/gcc.target/aarch64/neon/vsm4.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsqrt.c](gcc/testsuite/gcc.target/aarch64/neon/vsqrt.c)
- [gcc/testsuite/gcc.target/aarch64/pr123206.c](gcc/testsuite/gcc.target/aarch64/pr123206.c)
- [gcc/testsuite/gcc.target/aarch64/pr66462.c](gcc/testsuite/gcc.target/aarch64/pr66462.c)
- [gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_3.c](gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_3.c)
- [gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_4.c](gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_4.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_1.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_1.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_2.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_2.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_3.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_3.c)
- [gcc/testsuite/gcc.target/aarch64/sme/inlining_10.c](gcc/testsuite/gcc.target/aarch64/sme/inlining_10.c)
- [gcc/testsuite/gcc.target/aarch64/sme/inlining_11.c](gcc/testsuite/gcc.target/aarch64/sme/inlining_11.c)
- [gcc/testsuite/gcc.target/aarch64/sme/zt0_state_8.c](gcc/testsuite/gcc.target/aarch64/sme/zt0_state_8.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f16.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f16.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f32.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f32.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f64.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f64.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-3.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-3.c)
- [gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_2.c](gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_2.c)
- [gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_3.c](gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_3.c)
- [gcc/testsuite/lib/target-supports.exp](gcc/testsuite/lib/target-supports.exp)

</details>



This document details the implementation of vector extensions in the AArch64 backend, covering the Scalable Vector Extension (SVE), Scalable Matrix Extension (SME), and Advanced SIMD (Neon). These extensions provide a range of fixed-length and length-agnostic vector processing capabilities, matrix operations, and specialized execution modes.

**Scope**: This page focuses on the architectural support, register models, type systems, and the Arm C Language Extensions (ACLE) infrastructure for SVE, SME, and SIMD. For core AArch64 code generation, see [gcc/config/aarch64/aarch64.cc:1-120]().

## Architecture Overview

### SVE and Advanced SIMD Register Model
Advanced SIMD (Neon) uses fixed 128-bit registers (`V0-V31`). SVE extends these to scalable vector registers (`Z0-Z31`) and introduces predicate registers (`P0-P15`) for fine-grained control over vector elements.

```mermaid
graph TB
    subgraph "Vector Registers (Z0-Z31)"
        Z_REG["Scalable Vectors<br/>VNx16QI to VNx2DF"]
        V_REG["Neon Aliases (V0-V31)<br/>Fixed 128-bit"]
    end
    
    subgraph "Predicate Registers (P0-P15)"
        P_REG["Governing Predicates<br/>VNx16BI to VNx2BI"]
        FFR["FFR_REGNUM (85)<br/>First-Fault Register"]
        FFRT["FFRT_REGNUM (86)<br/>FFR Scheduling Token"]
    end
    
    subgraph "SME Matrix State"
        ZA["ZA_REGNUM (93)<br/>Matrix Array Storage"]
        ZT0["ZT0_REGNUM (94)<br/>Lookup Table Storage"]
    end

    subgraph "Special Control"
        VG["VG_REGNUM (67)<br/>Vector Granule (VL/64)"]
        FPM["FPM_REGNUM (84)<br/>FP Mode (FP8)"]
    end

    Z_REG --- V_REG
    P_REG --- FFR
```
**Diagram: Vector and Matrix Register Hierarchy**

Sources: [gcc/config/aarch64/aarch64.md:77-108](), [gcc/config/aarch64/aarch64.md:133-138](), [gcc/config/aarch64/aarch64.md:191-194]()

### SME State Management
SME introduces streaming execution mode (`PSTATE.SM`) and ZA array storage. The backend uses "fake" registers to model abstract architectural state and manage lazy save/restore operations.

| Register Symbol | Register Number | Purpose |
|:---|:---|:---|
| `SME_STATE_REGNUM` | 89 | Tracks target `PSTATE.ZA` value and acts as a sequencing point. [gcc/config/aarch64/aarch64.md:168-168]() |
| `ZA_FREE_REGNUM` | 91 | Indicates if an incoming lazy save has been committed. [gcc/config/aarch64/aarch64.md:179-179]() |
| `ZA_SAVED_REGNUM` | 92 | Tracks if ZA contents are in the lazy save buffer instead of hardware. [gcc/config/aarch64/aarch64.md:183-183]() |
| `TPIDR2_BLOCK_REGNUM`| 88 | Abstract representation of the TPIDR2 block contents. [gcc/config/aarch64/aarch64.md:154-154]() |

Sources: [gcc/config/aarch64/aarch64.md:156-183]()

## Type System and ABI

### Pure Scalable Types (PST)
According to the AAPCS64, SVE types are categorized as Pure Scalable Types. The compiler analyzes these to determine register allocation for function calls.

```mermaid
graph LR
    subgraph "aarch64.cc Analysis"
        TYPE["tree type"] --> ANALYZE["pure_scalable_type_info::analyze"]
        ANALYZE --> RESULT{"Analysis Result"}
    end

    subgraph "Entity Mapping"
        RESULT -->|IS_PST| PIECE["struct piece<br/>mode, offset, num_zr, num_pr"]
        RESULT -->|ISNT_PST| NON_PST["Standard ABI Handling"]
    end

    subgraph "Limits"
        PIECE --> MAX["MAX_PIECES = 12"]
    end
```
**Diagram: Pure Scalable Type (PST) Analysis Flow**

Sources: [gcc/config/aarch64/aarch64.cc:1-120]()

### Vector Modes and Iterators
The backend uses intensive mode and code iterators in `iterators.md` to handle the combinatorial explosion of element types (QI, HI, SI, DI) and vector lengths.

*   `VDQ_I`: Integer Advanced SIMD modes (e.g., `V8QI`, `V2DI`). [gcc/config/aarch64/iterators.md:96-96]()
*   `VQ`: Quad vector modes (e.g., `V16QI`, `V8HF`, `V4SF`). [gcc/config/aarch64/iterators.md:134-134]()
*   `SVE_NO2E`: SVE modes without 2-element modes. [gcc/config/aarch64/iterators.md:169-170]()

Sources: [gcc/config/aarch64/iterators.md:22-185]()

## ACLE Builtins Infrastructure

The AArch64 backend provides a unified framework for SIMD, SVE, and SME intrinsics.

### Builtin Function Representation
Builtins are represented by the `aarch64_simd_builtin_data` struct and SVE-specific `function_instance` classes.

```mermaid
graph TB
    subgraph "Code Entity: aarch64_builtins.cc"
        SIMD_DATA["aarch64_simd_builtin_data"]
    end

    subgraph "Code Entity: aarch64_sve_builtins.h"
        SVE_INST["class function_instance"]
        SVE_BASE["class function_base"]
        SVE_SHAPE["class function_shape"]
    end

    subgraph "Execution Flow"
        RESOLVER["function_resolver"]
        EXPANDER["function_expander"]
    end

    SVE_INST --> RESOLVER
    RESOLVER --> EXPANDER
```
**Diagram: Builtin Infrastructure Mapping**

Sources: [gcc/config/aarch64/aarch64-builtins.cc:1-213](), [gcc/config/aarch64/aarch64-sve-builtins.def:1-50]()

### Predication Handling
SVE intrinsics support multiple predication types, which are mapped to specific RTL `UNSPEC` codes:
*   `PRED_z` (Zeroing): Inactive lanes are set to zero. [gcc/config/aarch64/aarch64-sve-builtins.h:98-106]()
*   `PRED_m` (Merging): Inactive lanes retain their previous value. [gcc/config/aarch64/aarch64-sve-builtins.h:98-106]()
*   `PRED_x` (Don't care): Inactive lanes are undefined. [gcc/config/aarch64/aarch64-sve-builtins.h:98-106]()

Sources: [gcc/config/aarch64/aarch64-sve-builtins.h:98-106]()

## Code Generation Patterns

### SVE Instruction Patterns
SVE patterns in `aarch64-sve.md` and `aarch64-sve2.md` utilize target-specific representations for predicated operations.

| Pattern Category | Description | Source File |
|:---|:---|:---|
| **Moves** | Handling scalable vector and predicate moves. | [gcc/config/aarch64/aarch64-sve.md:34-40]() |
| **Loads/Stores** | Contiguous, gather, and scatter memory access. | [gcc/config/aarch64/aarch64-sve.md:41-62]() |
| **Arithmetic** | Predicated integer and FP unary/binary/ternary ops. | [gcc/config/aarch64/aarch64-sve.md:74-126]() |
| **Reductions** | Tree and left-to-right reductions. | [gcc/config/aarch64/aarch64-sve.md:136-142]() |

Sources: [gcc/config/aarch64/aarch64-sve.md:1-189](), [gcc/config/aarch64/aarch64-sve2.md:1-148]()

### Advanced SIMD (Neon) Patterns
Neon patterns are defined in `aarch64-simd.md`. A key feature is the use of `define_subst` to handle implicit zeroing of the upper 64 bits of a 128-bit register when performing 64-bit operations.

*   `add_vec_concat_subst_le`: Subst rule for little-endian zero-extension. [gcc/config/aarch64/aarch64-simd.md:27-34]()
*   `aarch64_simd_dup<mode>`: Patterns for duplicating scalars into vectors. [gcc/config/aarch64/aarch64-simd.md:118-127]()

Sources: [gcc/config/aarch64/aarch64-simd.md:23-174]()

### SME Patterns
SME patterns focus on matrix operations and streaming mode state transitions using `aarch64-sme.md`.

Sources: [gcc/config/aarch64/aarch64.md:21-40]()

## Target Macros and Builtin Definitions
Target-specific macros for C/C++ are defined in `aarch64-c.cc`. These allow the frontend to detect available vector features.

*   `__ARM_FEATURE_SVE`: Defined if SVE is enabled. [gcc/config/aarch64/aarch64-c.cc:55-131]()
*   `__ARM_FEATURE_SVE2`: Defined if SVE2 is enabled. [gcc/config/aarch64/aarch64-c.cc:55-131]()
*   `__arm_streaming`: Macro expanding to `[[arm::streaming]]` attribute. [gcc/config/aarch64/aarch64-c.cc:90-100]()

Sources: [gcc/config/aarch64/aarch64-c.cc:56-131](), [gcc/config/aarch64/aarch64-c.cc:137-197]()

---

