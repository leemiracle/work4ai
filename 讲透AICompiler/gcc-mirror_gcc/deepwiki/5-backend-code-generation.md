<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 5 Backend Code Generation · fetched 2026-11-17 -->

# Backend Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/builtins.cc](gcc/builtins.cc)
- [gcc/builtins.def](gcc/builtins.def)
- [gcc/builtins.h](gcc/builtins.h)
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
- [gcc/doc/md.texi](gcc/doc/md.texi)
- [gcc/doc/tm.texi](gcc/doc/tm.texi)
- [gcc/doc/tm.texi.in](gcc/doc/tm.texi.in)
- [gcc/expr.cc](gcc/expr.cc)
- [gcc/expr.h](gcc/expr.h)
- [gcc/fold-const-call.cc](gcc/fold-const-call.cc)
- [gcc/hwint.cc](gcc/hwint.cc)
- [gcc/hwint.h](gcc/hwint.h)
- [gcc/internal-fn.cc](gcc/internal-fn.cc)
- [gcc/internal-fn.def](gcc/internal-fn.def)
- [gcc/internal-fn.h](gcc/internal-fn.h)
- [gcc/optabs-libfuncs.cc](gcc/optabs-libfuncs.cc)
- [gcc/optabs-libfuncs.h](gcc/optabs-libfuncs.h)
- [gcc/optabs.cc](gcc/optabs.cc)
- [gcc/optabs.def](gcc/optabs.def)
- [gcc/target-insns.def](gcc/target-insns.def)
- [gcc/target.def](gcc/target.def)
- [gcc/targhooks.cc](gcc/targhooks.cc)
- [gcc/targhooks.h](gcc/targhooks.h)
- [gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C](gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C)
- [gcc/testsuite/g++.dg/other/i386-2.C](gcc/testsuite/g++.dg/other/i386-2.C)
- [gcc/testsuite/g++.dg/other/i386-3.C](gcc/testsuite/g++.dg/other/i386-3.C)
- [gcc/testsuite/g++.target/i386/avx512-pr71921.C](gcc/testsuite/g++.target/i386/avx512-pr71921.C)
- [gcc/testsuite/g++.target/i386/pr71921.C](gcc/testsuite/g++.target/i386/pr71921.C)
- [gcc/testsuite/gcc.c-torture/compile/pr124250.c](gcc/testsuite/gcc.c-torture/compile/pr124250.c)
- [gcc/testsuite/gcc.c-torture/compile/pr124280.c](gcc/testsuite/gcc.c-torture/compile/pr124280.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-1.c](gcc/testsuite/gcc.dg/builtin-bitreverse-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-2.c](gcc/testsuite/gcc.dg/builtin-bitreverse-2.c)
- [gcc/testsuite/gcc.dg/pr127336.c](gcc/testsuite/gcc.dg/pr127336.c)
- [gcc/testsuite/gcc.dg/torture/bitint-109.c](gcc/testsuite/gcc.dg/torture/bitint-109.c)
- [gcc/testsuite/gcc.dg/torture/pr125708-1.c](gcc/testsuite/gcc.dg/torture/pr125708-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr86937.c](gcc/testsuite/gcc.dg/tree-ssa/pr86937.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c)
- [gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c](gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c)
- [gcc/testsuite/gcc.target/arm/muldi-1.c](gcc/testsuite/gcc.target/arm/muldi-1.c)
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
- [gcc/testsuite/gcc.target/i386/pr108477.c](gcc/testsuite/gcc.target/i386/pr108477.c)
- [gcc/testsuite/gcc.target/i386/pr122598.c](gcc/testsuite/gcc.target/i386/pr122598.c)
- [gcc/testsuite/gcc.target/i386/pr125708-2.c](gcc/testsuite/gcc.target/i386/pr125708-2.c)
- [gcc/testsuite/gcc.target/i386/pr126221-1.c](gcc/testsuite/gcc.target/i386/pr126221-1.c)
- [gcc/testsuite/gcc.target/i386/pr126221-2.c](gcc/testsuite/gcc.target/i386/pr126221-2.c)
- [gcc/testsuite/gcc.target/i386/pr126283.c](gcc/testsuite/gcc.target/i386/pr126283.c)
- [gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c](gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c)
- [gcc/testsuite/gcc.target/i386/pr127720-f16c.c](gcc/testsuite/gcc.target/i386/pr127720-f16c.c)
- [gcc/testsuite/gcc.target/i386/pr48609-2.c](gcc/testsuite/gcc.target/i386/pr48609-2.c)
- [gcc/testsuite/gcc.target/i386/pr99668.c](gcc/testsuite/gcc.target/i386/pr99668.c)
- [gcc/testsuite/gcc.target/i386/sse-12.c](gcc/testsuite/gcc.target/i386/sse-12.c)
- [gcc/testsuite/gcc.target/i386/sse-13.c](gcc/testsuite/gcc.target/i386/sse-13.c)
- [gcc/testsuite/gcc.target/i386/sse-14.c](gcc/testsuite/gcc.target/i386/sse-14.c)
- [gcc/testsuite/gcc.target/i386/sse-22.c](gcc/testsuite/gcc.target/i386/sse-22.c)
- [gcc/testsuite/gcc.target/i386/sse-23.c](gcc/testsuite/gcc.target/i386/sse-23.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c)
- [gcc/testsuite/gcc.target/i386/xchg-1.c](gcc/testsuite/gcc.target/i386/xchg-1.c)
- [gcc/testsuite/gcc.target/i386/xchg-2.c](gcc/testsuite/gcc.target/i386/xchg-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c)
- [gcc/testsuite/gfortran.dg/pr126221.f90](gcc/testsuite/gfortran.dg/pr126221.f90)

</details>



This document describes the target-specific code generation phase of GCC. In the compilation pipeline, the backend takes the optimized intermediate representation (`GIMPLE`) from the middle-end and translates it into target-specific machine code using Register Transfer Language (`RTL`), machine descriptions (`.md` files), and target hooks defined in `target.def` [gcc/target.def:29-33](). 

For information about the middle-end optimization phase that precedes backend processing, see [Middle-End Optimizations](#4).

## Backend Architecture Overview

The GCC backend provides a target-independent infrastructure that interfaces with target-specific descriptions via the global `targetm` structure [gcc/doc/tm.texi:69-88]() and machine description files [gcc/doc/md.texi:10-17](). The compilation pipeline translates trees/GIMPLE to RTL via `init_expr_target` and expansion functions [gcc/expr.cc:118-120]().

```mermaid
flowchart TD
    subgraph "Middle-End / Frontend"
        GIMPLE["GIMPLE IR"]
    end

    subgraph "Backend Expansion & Optimization"
        GIMPLE --> Exp["rtl generation & expansion\nexpr.cc:init_expr_target"]
        Exp --> RTL["RTL Insn List\nrtl.h"]
        RTL --> Opt["RTL Optimizations & LRA"]
    end

    subgraph "Target Description System"
        MD["Machine Description Files\ni386.md, sse.md"]
        DEF["Target Hooks Definition\ntarget.def"]
        TM["Target Macros & Header\ni386.h, tm.texi"]
    end

    Opt --> Recog["Instruction Recognition\ni386.cc:ix86_expand"]
    MD --> Recog
    DEF --> TargetM["Global targetm Variable\ntargetm"]
    TM --> TargetM
    TargetM --> Recog
    Recog --> Emit["Assembly Emission\nvarasm.cc"]
```

Sources:
- [gcc/expr.cc:118-120]()
- [gcc/doc/md.texi:10-17]()
- [gcc/doc/tm.texi:69-88]()
- [gcc/target.def:29-33]()

## RTL and Machine Description System

RTL is GCC's low-level intermediate representation, modeled as nested `rtx` (Register Transfer Expression) structures [gcc/doc/md.texi:108-115](). The machine description framework combines `.md` files (such as `gcc/config/i386/i386.md` and `gcc/config/i386/sse.md`) with target headers (`i386.h`) and target source files (`i386.cc`) to specify instruction patterns, constraints, and predicates.

```mermaid
flowchart TD
    subgraph "RTL Generation & Lowering"
        Tree["Tree / GIMPLE Expression"] --> Exp["gcc/expr.cc"]
        Exp --> Optabs["gcc/optabs.cc"]
        Optabs --> Insns["RTL Instructions\n(rtx_insn)"]
    end

    subgraph "Target Pattern Matching"
        Insns --> Recog["Instruction Recognizer\nrecog.cc"]
        MD["Machine Description\nconfig/i386/i386.md"] --> Recog
        Pred["Predicates & Constraints\nconfig/i386/predicates.md"] --> Recog
    end

    subgraph "Target Hook Interface"
        Def["gcc/target.def"] --> TargetM["struct gcc_target targetm\ngcc/config/i386/i386.cc"]
        TargetM --> Recog
    end
```

For detailed information on Register Transfer Language, machine description syntax, predicates, constraints, and the target hook interface, see [RTL and Machine Description System](#5.1).

Sources:
- [gcc/config/i386/i386.cc:1-108]()
- [gcc/config/i386/i386.md:1-25]()
- [gcc/config/i386/sse.md:1-20]()
- [gcc/expr.cc:1-120]()
- [gcc/optabs.cc:1-45]()
- [gcc/target.def:1-33]()
- [gcc/doc/md.texi:1-125]()

## Target Description Framework

The target description framework binds the target-independent compiler passes to specific hardware architectures. It relies on three primary artifacts:
1. **Machine Description Files (`.md`)**: Declarative pattern files defining instruction semantics, splittable instructions, and peephole rules [gcc/doc/md.texi:10-53]().
2. **Target Macros and Headers (`tm.h`)**: Compile-time configuration macros describing data storage layout, register counts, and stack conventions [gcc/doc/tm.texi:12-25]().
3. **The `targetm` Variable**: A global structure (`struct gcc_target`) containing pointers to target-specific functions defined in `target.def` [gcc/doc/tm.texi:69-88](), `gcc/target.def` [gcc/target.def:29-33](), and target implementations like `gcc/config/i386/i386.cc` [gcc/config/i386/i386.cc:1-108]().

Sources:
- [gcc/config/i386/i386.cc:106-108]()
- [gcc/config/i386/i386.h:1-35]()
- [gcc/doc/tm.texi:1-94]()
- [gcc/target.def:1-33]()

## Register Allocation (LRA)

The **Local Register Allocator (LRA)** manages hard register assignment, constraint satisfaction, and spilling for pseudo-registers. It replaces older reload mechanisms by iteratively refining constraints, splitting live ranges, and invoking target-specific constraint checks (such as those declared in target `.md` files and helper functions like `split_double_mode` in `gcc/config/i386/i386-expand.cc`) [gcc/config/i386/i386-expand.cc:99-174]().

Sources:
- [gcc/config/i386/i386-expand.cc:99-245]()

## Major Target Backends

GCC provides optimized target-specific backends implementing the `targetm` interface and target-specific expansion routines.

### RISC-V Backend
Supports the modular RISC-V ISA, including base integer profiles, standard extensions (M, A, F, D, C), and the Vector Extension (RVV) with VSETVL optimization and vector builtins.
For details, see [RISC-V Backend](#5.2).

### AArch64 Backend
Supports the AArch64 architecture, featuring instruction selection for core pipelines, Advanced SIMD (Neon), Scalable Vector Extension (SVE), and Scalable Matrix Extension (SME).
For details, see [AArch64 Backend](#5.3).

### x86/x86-64 Backend
Implements IA-32 and x86-64 code generation in `gcc/config/i386/i386.cc` [gcc/config/i386/i386.cc:1-108](), instruction patterns in `gcc/config/i386/i386.md` [gcc/config/i386/i386.md:1-30](), SSE/AVX vector extensions in `gcc/config/i386/sse.md` [gcc/config/i386/sse.md:1-25](), expansion helpers in `gcc/config/i386/i386-expand.cc` [gcc/config/i386/i386-expand.cc:99-174](), and tuning parameters in `gcc/config/i386/i386.h` [gcc/config/i386/i386.h:122-166]().
For details, see [x86/x86-64 Backend](#5.4).

### Other Target Backends
Covers additional architectures such as PowerPC (`rs6000`), LoongArch, MIPS, S/390, AVR, Xtensa, SH, PA-RISC, Alpha, BPF, and GCN.
For details, see [Other Target Backends](#5.5).

Sources:
- [gcc/config/i386/i386.cc:1-112]()
- [gcc/config/i386/i386.md:1-67]()
- [gcc/config/i386/sse.md:1-25]()
- [gcc/config/i386/i386-expand.cc:99-174]()
- [gcc/config/i386/i386.h:1-166]()

---

