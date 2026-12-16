<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Vector Extension (RVV) · fetched 2026-11-17 -->

# Vector Extension (RVV)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/riscv/autovec-opt.md](gcc/config/riscv/autovec-opt.md)
- [gcc/config/riscv/autovec.md](gcc/config/riscv/autovec.md)
- [gcc/config/riscv/constraints.md](gcc/config/riscv/constraints.md)
- [gcc/config/riscv/genrvv-type-indexer.cc](gcc/config/riscv/genrvv-type-indexer.cc)
- [gcc/config/riscv/predicates.md](gcc/config/riscv/predicates.md)
- [gcc/config/riscv/riscv-cores.def](gcc/config/riscv/riscv-cores.def)
- [gcc/config/riscv/riscv-ext-spacemit.def](gcc/config/riscv/riscv-ext-spacemit.def)
- [gcc/config/riscv/riscv-opts.h](gcc/config/riscv/riscv-opts.h)
- [gcc/config/riscv/riscv-protos.h](gcc/config/riscv/riscv-protos.h)
- [gcc/config/riscv/riscv-string.cc](gcc/config/riscv/riscv-string.cc)
- [gcc/config/riscv/riscv-v.cc](gcc/config/riscv/riscv-v.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.cc](gcc/config/riscv/riscv-vector-builtins-bases.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.h](gcc/config/riscv/riscv-vector-builtins-bases.h)
- [gcc/config/riscv/riscv-vector-builtins-functions.def](gcc/config/riscv/riscv-vector-builtins-functions.def)
- [gcc/config/riscv/riscv-vector-builtins-types.def](gcc/config/riscv/riscv-vector-builtins-types.def)
- [gcc/config/riscv/riscv-vector-builtins.cc](gcc/config/riscv/riscv-vector-builtins.cc)
- [gcc/config/riscv/riscv-vector-builtins.h](gcc/config/riscv/riscv-vector-builtins.h)
- [gcc/config/riscv/riscv-vsetvl.cc](gcc/config/riscv/riscv-vsetvl.cc)
- [gcc/config/riscv/riscv-zicfilp.cc](gcc/config/riscv/riscv-zicfilp.cc)
- [gcc/config/riscv/riscv.cc](gcc/config/riscv/riscv.cc)
- [gcc/config/riscv/riscv.h](gcc/config/riscv/riscv.h)
- [gcc/config/riscv/riscv.md](gcc/config/riscv/riscv.md)
- [gcc/config/riscv/riscv.opt](gcc/config/riscv/riscv.opt)
- [gcc/config/riscv/riscv_vector.h](gcc/config/riscv/riscv_vector.h)
- [gcc/config/riscv/sync-rvwmo.md](gcc/config/riscv/sync-rvwmo.md)
- [gcc/config/riscv/sync-ztso.md](gcc/config/riscv/sync-ztso.md)
- [gcc/config/riscv/sync.md](gcc/config/riscv/sync.md)
- [gcc/config/riscv/tt-ascalon-d8.md](gcc/config/riscv/tt-ascalon-d8.md)
- [gcc/config/riscv/vector-iterators.md](gcc/config/riscv/vector-iterators.md)
- [gcc/config/riscv/vector.md](gcc/config/riscv/vector.md)
- [gcc/doc/riscv-mcpu.texi](gcc/doc/riscv-mcpu.texi)
- [gcc/doc/riscv-mtune.texi](gcc/doc/riscv-mtune.texi)
- [gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C](gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C)
- [gcc/testsuite/gcc.target/riscv/load-zalasr.c](gcc/testsuite/gcc.target/riscv/load-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load.c](gcc/testsuite/gcc.target/riscv/load.c)
- [gcc/testsuite/gcc.target/riscv/load32-zalasr.c](gcc/testsuite/gcc.target/riscv/load32-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load32.c](gcc/testsuite/gcc.target/riscv/load32.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c](gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c)
- [gcc/testsuite/gcc.target/riscv/pr108031.c](gcc/testsuite/gcc.target/riscv/pr108031.c)
- [gcc/testsuite/gcc.target/riscv/pr121982.c](gcc/testsuite/gcc.target/riscv/pr121982.c)
- [gcc/testsuite/gcc.target/riscv/pr126245-negcc.c](gcc/testsuite/gcc.target/riscv/pr126245-negcc.c)
- [gcc/testsuite/gcc.target/riscv/pr126873.c](gcc/testsuite/gcc.target/riscv/pr126873.c)
- [gcc/testsuite/gcc.target/riscv/predef-smt-1.c](gcc/testsuite/gcc.target/riscv/predef-smt-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c](gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c)
- [gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c](gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c](gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c)
- [gcc/testsuite/gcc.target/riscv/store-zalasr.c](gcc/testsuite/gcc.target/riscv/store-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/store.c](gcc/testsuite/gcc.target/riscv/store.c)
- [gcc/testsuite/gcc.target/riscv/store32-zalasr.c](gcc/testsuite/gcc.target/riscv/store32-zalasr.c)

</details>



## Purpose and Scope

This document details the implementation of the RISC-V Vector Extension (RVV) version 1.0 within the GCC RISC-V backend. It covers the instruction emission infrastructure (`riscv-v.cc`), the VSETVL configuration optimization pass, machine description patterns (`vector.md`, `autovec.md`, `autovec-opt.md`), vector builtins (`riscv-vector-builtins.cc`), and support for both Fixed-Length (VLS) and Variable-Length (VLA) vector handling.

For general backend architecture, see [5.2.1](). For CPU tuning and cost models, see [5.2.3]().

---

## Architecture Overview

The RVV backend infrastructure bridges high-level vector operations (from auto-vectorization or user intrinsics) down to concrete RISC-V vector instructions using several cooperating subsystems.

**System Concept to Code Entity Map**
```mermaid
graph TB
    subgraph "High-Level Generation"
        AUTOVEC["Auto-Vectorization<br/>gcc/config/riscv/autovec.md"]
        BUILTINS["Vector Intrinsics<br/>gcc/config/riscv/riscv-vector-builtins.cc"]
        AUTOVEC_OPT["Optimization Patterns<br/>gcc/config/riscv/autovec-opt.md"]
    end
    
    subgraph "Emission and Expansion"
        RISCV_V["riscv_vector Namespace<br/>gcc/config/riscv/riscv-v.cc"]
        EXPANDER["insn_expander Template<br/>gcc/config/riscv/riscv-v.cc"]
    end
    
    subgraph "Machine Description"
        VECTOR_MD["Instruction Patterns<br/>gcc/config/riscv/vector.md"]
        ITERATORS["Mode Iterators<br/>gcc/config/riscv/vector-iterators.md"]
    end
    
    subgraph "Configuration Management"
        VSETVL_PASS["VSETVL Optimization Pass<br/>gcc/config/riscv/riscv-vsetvl.cc"]
        RATIO["Ratio Calculation<br/>calculate_ratio"]
    end
    
    AUTOVEC --> RISCV_V
    BUILTINS --> RISCV_V
    AUTOVEC_OPT --> RISCV_V
    RISCV_V --> EXPANDER
    EXPANDER --> VECTOR_MD
    VECTOR_MD --> ITERATORS
    VSETVL_PASS --> RATIO
```
Sources: [gcc/config/riscv/riscv-v.cc:1-54](), [gcc/config/riscv/vector.md:1-28](), [gcc/config/riscv/autovec.md:1-20](), [gcc/config/riscv/riscv-vector-builtins.cc:1-56]()

---

## Instruction Emission Framework

### The insn_expander Class

The `insn_expander` template class defined in `riscv-v.cc` constructs RTL instruction operands in the precise sequence required by RISC-V vector patterns, accommodating up to 11 operands per instruction [gcc/config/riscv/riscv-v.cc:24-26](). It validates instruction flags, handles tail/mask policies, and manages implicit `vl` and `vtype` operands.

**Operand Addition Sequence**
```mermaid
graph TB
    subgraph "insn_expander Flow"
        START["Constructor<br/>check_insn_flags"]
        OUT["add_output_operand<br/>Destination"]
        MASK["add_mask_operand<br/>HAS_MASK_P"]
        MERGE["add_merge_operand<br/>HAS_MERGE_P"]
        SRCS["Source Operands<br/>add_input_operand"]
        VL["set_vl<br/>Vector Length"]
        POLICY["add_policy_operand<br/>Tail/Mask Policies"]
    end
    
    START --> OUT
    OUT --> MASK
    MASK --> MERGE
    MERGE --> SRCS
    SRCS --> VL
    VL --> POLICY
```
Sources: [gcc/config/riscv/riscv-v.cc:110-220]()

### Core Emission API

The backend provides wrapper functions to emit instructions with specific vector length constraints:

| Function | File and Line Range | Description |
| :--- | :--- | :--- |
| `emit_vlmax_insn` | [gcc/config/riscv/riscv-v.cc:414-421]() | Emits an instruction using maximum vector length (VLMAX). |
| `emit_nonvlmax_insn` | [gcc/config/riscv/riscv-v.cc:424-432]() | Emits an instruction with a non-VLMAX `rtx` length operand. |
| `emit_vlmax_insn_lra` | [gcc/config/riscv/riscv-v.cc:465-478]() | VLMAX emission routine utilized during/after Local Register Allocation (LRA). |

Sources: [gcc/config/riscv/riscv-v.cc:414-478]()

---

## VSETVL and Vector Configuration

RVV instructions depend on global CSR state (`vtype` and `vl`). The backend manages these dependencies through dedicated helper functions and optimization passes.

### Configuration Helpers
*   `imm_avl_p`: Evaluates whether the vector length (AVL) fits within a 5-bit immediate for `vsetivli` instructions [gcc/config/riscv/riscv-v.cc:60-77]().
*   `is_vlmax_len_p`: Determines if a given `len` RTX matches the mode's VLMAX size [gcc/config/riscv/riscv-v.cc:84-96]().

### The VSETVL Pass
Implemented in `riscv-vsetvl.cc`, this pass optimizes configuration instructions (`vsetvl`, `vsetivli`, `vsetvli`) across basic blocks by eliminating redundant configurations and minimizing register pressure.

Sources: [gcc/config/riscv/riscv-v.cc:60-96]()

---

## Machine Description and Iterators

Pattern definitions in `vector.md` utilize mode iterators from `vector-iterators.md` to support varying Standard Element Widths (SEW) and Register Groupings (LMUL).

### Instruction Attributes
Machine description attributes inform the backend and the VSETVL pass about register usage:
*   `has_vtype_op`: Identifies instructions that implicitly read or modify the `vtype` CSR [gcc/config/riscv/vector.md:41-61]().
*   `has_vl_op`: Identifies instructions that implicitly read the `vl` register [gcc/config/riscv/vector.md:73-92]().
*   `sew`: Specifies the default SEW for the instruction pattern [gcc/config/riscv/vector.md:98-150]().

Sources: [gcc/config/riscv/vector.md:41-150]()

---

## Auto-Vectorization Support

Middle-end vectorization targets RISC-V via expanders defined in `autovec.md` and optimization splitters in `autovec-opt.md`.

### Memory Access and Gather/Scatter
*   `mask_len_load` and `mask_len_store`: Expand masked vector loads and stores via `riscv_vector::expand_load_store` [gcc/config/riscv/autovec.md:25-48]().
*   Gather/Scatter: `mask_len_gather_load` and `mask_len_scatter_store` handle indexed vector memory operations across various EEW and index scale configurations [gcc/config/riscv/autovec.md:55-184]().

### Optimization Splitters
`autovec-opt.md` contains combine patterns and splitters:
*   Comparison simplifications mapping `OP(V, V)` directly to `VMCLR.m` or `VMSET.m` [gcc/config/riscv/autovec-opt.md:39-59]().
*   Predicated operations combining arithmetic with `vmerge` into `cond_len_<op>` patterns [gcc/config/riscv/autovec-opt.md:101-135]().

Sources: [gcc/config/riscv/autovec.md:25-184](), [gcc/config/riscv/autovec-opt.md:39-135]()

---

## Vector Builtins (Intrinsics)

C and C++ language intrinsics follow the RISC-V RVV intrinsic specification, mapping high-level builtin calls to internal compiler functions.

**Builtin Resolution and Expansion Map**
```mermaid
graph TB
    subgraph "Intrinsic Definitions"
        DEF_BASE["riscv-vector-builtins-bases.cc<br/>function_base"]
        DEF_SHAPE["riscv-vector-builtins-shapes.cc<br/>function_shape"]
    end
    
    subgraph "Lookup Infrastructure"
        REG_FUNC["registered_function<br/>gcc/config/riscv/riscv-vector-builtins.cc"]
        HASHER["registered_function_hasher<br/>Hash Table Lookup"]
    end
    
    subgraph "Frontend Integration"
        RESOLVE["riscv_vector::resolve_overloaded_builtin<br/>Overload Resolution"]
        EXPAND_BI["riscv_vector::expand_builtin<br/>RTL Expansion"]
    end
    
    DEF_BASE --> REG_FUNC
    DEF_SHAPE --> REG_FUNC
    REG_FUNC --> HASHER
    HASHER --> RESOLVE
    RESOLVE --> EXPAND_BI
```
Sources: [gcc/config/riscv/riscv-vector-builtins.cc:1-165]()

---

## VLS and VLA Handling

The backend supports two distinct vector length models based on target flags:
*   **VLA (Variable-Length Architecture)**: Uses `poly_int64` and runtime `vlenb` queries, ensuring binary portability across hardware implementations with different VLEN.
*   **VLS (Vector Length-Specific)**: Treats vectors as fixed-size modes (e.g., `V1QI`, `V512SF`) when `-mrvv-vector-bits` specifies a constant vector length.

Sources: [gcc/config/riscv/riscv-v.cc:60-77](), [gcc/config/riscv/vector.md:108-109]()

---

