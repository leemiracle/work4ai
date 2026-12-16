<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 2 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/config-list.mk](contrib/config-list.mk)
- [contrib/header-tools/README](contrib/header-tools/README)
- [contrib/header-tools/reduce-headers](contrib/header-tools/reduce-headers)
- [contrib/regression/btest-gcc.sh](contrib/regression/btest-gcc.sh)
- [contrib/sarif-listener.py](contrib/sarif-listener.py)
- [gcc/acinclude.m4](gcc/acinclude.m4)
- [gcc/builtins.cc](gcc/builtins.cc)
- [gcc/builtins.def](gcc/builtins.def)
- [gcc/builtins.h](gcc/builtins.h)
- [gcc/c-family/c-attribs.cc](gcc/c-family/c-attribs.cc)
- [gcc/c-family/c-common.cc](gcc/c-family/c-common.cc)
- [gcc/c-family/c-common.h](gcc/c-family/c-common.h)
- [gcc/c/c-decl.cc](gcc/c/c-decl.cc)
- [gcc/c/c-objc-common.cc](gcc/c/c-objc-common.cc)
- [gcc/c/c-objc-common.h](gcc/c/c-objc-common.h)
- [gcc/c/c-parser.cc](gcc/c/c-parser.cc)
- [gcc/c/c-tree.h](gcc/c/c-tree.h)
- [gcc/c/c-typeck.cc](gcc/c/c-typeck.cc)
- [gcc/c/gimple-parser.cc](gcc/c/gimple-parser.cc)
- [gcc/config.gcc](gcc/config.gcc)
- [gcc/config.in](gcc/config.in)
- [gcc/config/i386/sol2.h](gcc/config/i386/sol2.h)
- [gcc/config/i386/x86-64.h](gcc/config/i386/x86-64.h)
- [gcc/config/sol2.h](gcc/config/sol2.h)
- [gcc/config/sol2.opt](gcc/config/sol2.opt)
- [gcc/config/sparc/driver-sparc.cc](gcc/config/sparc/driver-sparc.cc)
- [gcc/config/sparc/freebsd.h](gcc/config/sparc/freebsd.h)
- [gcc/config/sparc/linux.h](gcc/config/sparc/linux.h)
- [gcc/config/sparc/linux64.h](gcc/config/sparc/linux64.h)
- [gcc/config/sparc/sol2.h](gcc/config/sparc/sol2.h)
- [gcc/config/sparc/sparc.cc](gcc/config/sparc/sparc.cc)
- [gcc/config/sparc/sparc.h](gcc/config/sparc/sparc.h)
- [gcc/config/sparc/sparc.md](gcc/config/sparc/sparc.md)
- [gcc/configure](gcc/configure)
- [gcc/configure.ac](gcc/configure.ac)
- [gcc/cp/cp-objcp-common.cc](gcc/cp/cp-objcp-common.cc)
- [gcc/cp/cp-objcp-common.h](gcc/cp/cp-objcp-common.h)
- [gcc/diagnostics/sarif-sink.h](gcc/diagnostics/sarif-sink.h)
- [gcc/doc/install.texi](gcc/doc/install.texi)
- [gcc/doc/md.texi](gcc/doc/md.texi)
- [gcc/expr.cc](gcc/expr.cc)
- [gcc/expr.h](gcc/expr.h)
- [gcc/fold-const-call.cc](gcc/fold-const-call.cc)
- [gcc/gcc-ar.cc](gcc/gcc-ar.cc)
- [gcc/gcc.cc](gcc/gcc.cc)
- [gcc/gimplify.cc](gcc/gimplify.cc)
- [gcc/go/gospec.cc](gcc/go/gospec.cc)
- [gcc/hwint.cc](gcc/hwint.cc)
- [gcc/hwint.h](gcc/hwint.h)
- [gcc/internal-fn.cc](gcc/internal-fn.cc)
- [gcc/internal-fn.def](gcc/internal-fn.def)
- [gcc/internal-fn.h](gcc/internal-fn.h)
- [gcc/intl.h](gcc/intl.h)
- [gcc/langhooks-def.h](gcc/langhooks-def.h)
- [gcc/langhooks.cc](gcc/langhooks.cc)
- [gcc/langhooks.h](gcc/langhooks.h)
- [gcc/machmode.h](gcc/machmode.h)
- [gcc/optabs-libfuncs.cc](gcc/optabs-libfuncs.cc)
- [gcc/optabs-libfuncs.h](gcc/optabs-libfuncs.h)
- [gcc/optabs.cc](gcc/optabs.cc)
- [gcc/optabs.def](gcc/optabs.def)
- [gcc/read-rtl.cc](gcc/read-rtl.cc)
- [gcc/system.h](gcc/system.h)
- [gcc/target-insns.def](gcc/target-insns.def)
- [gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c](gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c)
- [gcc/testsuite/c-c++-common/builtin-bswapg-1.c](gcc/testsuite/c-c++-common/builtin-bswapg-1.c)
- [gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C](gcc/testsuite/g++.dg/opt/mem-notrap-load-builtin.C)
- [gcc/testsuite/g++.dg/torture/pr119969.C](gcc/testsuite/g++.dg/torture/pr119969.C)
- [gcc/testsuite/gcc.c-torture/compile/pr124250.c](gcc/testsuite/gcc.c-torture/compile/pr124250.c)
- [gcc/testsuite/gcc.c-torture/compile/pr124280.c](gcc/testsuite/gcc.c-torture/compile/pr124280.c)
- [gcc/testsuite/gcc.dg/attr-callback.c](gcc/testsuite/gcc.dg/attr-callback.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-1.c](gcc/testsuite/gcc.dg/builtin-bitreverse-1.c)
- [gcc/testsuite/gcc.dg/builtin-bitreverse-2.c](gcc/testsuite/gcc.dg/builtin-bitreverse-2.c)
- [gcc/testsuite/gcc.dg/gimplefe-58.c](gcc/testsuite/gcc.dg/gimplefe-58.c)
- [gcc/testsuite/gcc.dg/gimplefe-59.c](gcc/testsuite/gcc.dg/gimplefe-59.c)
- [gcc/testsuite/gcc.dg/gimplefe-60.c](gcc/testsuite/gcc.dg/gimplefe-60.c)
- [gcc/testsuite/gcc.dg/gimplefe-61.c](gcc/testsuite/gcc.dg/gimplefe-61.c)
- [gcc/testsuite/gcc.dg/pr127336.c](gcc/testsuite/gcc.dg/pr127336.c)
- [gcc/testsuite/gcc.dg/stack-usage-1.c](gcc/testsuite/gcc.dg/stack-usage-1.c)
- [gcc/testsuite/gcc.dg/torture/bitint-100.c](gcc/testsuite/gcc.dg/torture/bitint-100.c)
- [gcc/testsuite/gcc.dg/torture/bitint-109.c](gcc/testsuite/gcc.dg/torture/bitint-109.c)
- [gcc/testsuite/gcc.dg/torture/pr125708-1.c](gcc/testsuite/gcc.dg/torture/pr125708-1.c)
- [gcc/testsuite/gcc.dg/torture/pr84830.c](gcc/testsuite/gcc.dg/torture/pr84830.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr86937.c](gcc/testsuite/gcc.dg/tree-ssa/pr86937.c)
- [gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c](gcc/testsuite/gcc.dg/tree-ssa/ssa-ccp-45.c)
- [gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c](gcc/testsuite/gcc.dg/warn-strnlen-no-nul.c)
- [gcc/testsuite/gcc.target/arm/muldi-1.c](gcc/testsuite/gcc.target/arm/muldi-1.c)
- [gcc/testsuite/gcc.target/i386/pr108477.c](gcc/testsuite/gcc.target/i386/pr108477.c)
- [gcc/testsuite/gcc.target/i386/pr125708-2.c](gcc/testsuite/gcc.target/i386/pr125708-2.c)
- [gcc/testsuite/gcc.target/i386/pr126221-1.c](gcc/testsuite/gcc.target/i386/pr126221-1.c)
- [gcc/testsuite/gcc.target/i386/pr126221-2.c](gcc/testsuite/gcc.target/i386/pr126221-2.c)
- [gcc/testsuite/gcc.target/i386/pr48609-2.c](gcc/testsuite/gcc.target/i386/pr48609-2.c)
- [gcc/testsuite/gcc.target/i386/pr61599-1.c](gcc/testsuite/gcc.target/i386/pr61599-1.c)
- [gcc/testsuite/gcc.target/i386/pr99668.c](gcc/testsuite/gcc.target/i386/pr99668.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr118019-2.c)
- [gcc/testsuite/gfortran.dg/pr126221.f90](gcc/testsuite/gfortran.dg/pr126221.f90)
- [gcc/toplev.cc](gcc/toplev.cc)
- [gcc/tree-core.h](gcc/tree-core.h)
- [gcc/tree-pretty-print.cc](gcc/tree-pretty-print.cc)
- [gcc/tree.cc](gcc/tree.cc)
- [gcc/tree.h](gcc/tree.h)

</details>



## Purpose and Scope

This document describes the complete compilation flow in GCC, from source code input to assembly output. It covers the sequential phases of compilation, the intermediate representations (IRs) used at each stage, and how control flows through the compiler driver and processing stages.

As a parent page, this section provides a high-level architectural overview. For detailed technical information about specific subsystems, refer to the dedicated child pages:
- For driver initialization, spec language, and pass management, see [Driver and Top-Level Control](#2.1).
- For lexical analysis, macro expansion, and line-map source location infrastructure, see [Preprocessing and Lexing (libcpp)](#2.2).
- For language-specific parsing and semantic analysis, see [Language Frontends](#3).
- For optimization pass details and SSA infrastructure, see [Middle-End Optimizations](#4).
- For target-specific code generation and RTL systems, see [Backend Code Generation](#5).

Sources: `[gcc/configure.ac:1-30]()`, `[gcc/doc/install.texi:1-50]()`

---

## Compilation Overview

GCC implements a multi-phase compilation architecture that transforms source code through several intermediate representations before producing target machine assembly code. The pipeline consists of three major phases orchestrated by the compiler driver and top-level control logic:

1. **Frontend Phase**: Language-specific parsing, lexing (via `libcpp`), and semantic analysis, producing high-level Abstract Syntax Trees (GENERIC) and lowering them to GIMPLE IR.
2. **Middle-End Phase**: Language-independent optimization operating on GIMPLE Static Single Assignment (SSA) form.
3. **Backend Phase**: Target-specific Register Transfer Language (RTL) generation, optimization, register allocation, and final assembly emission.

```mermaid
graph TD
    subgraph "Driver & Control"
        DRIVER["gcc.cc / toplev.cc<br/>toplev::main"]
    end
    subgraph "Frontend"
        LIBCPP["libcpp<br/>Preprocessing & Lexing"]
        PARSER["Frontend Parsers<br/>c_parser / cp_parser"]
        GIMPLIFY["gimplify.cc<br/>GENERIC to GIMPLE"]
    end
    subgraph "Middle-End"
        PASSMGR["passes.cc<br/>Pass Manager"]
        SSA["GIMPLE SSA Optimizations<br/>tree-ssa-*.cc"]
    end
    subgraph "Backend"
        EXPAND["expr.cc<br/>GIMPLE to RTL"]
        BACKEND["Machine Descriptions<br/>targetm / .md"]
        EMIT["final.cc<br/>Assembly Emission"]
    end

    DRIVER --> LIBCPP
    LIBCPP --> PARSER
    PARSER --> GIMPLIFY
    GIMPLIFY --> PASSMGR
    PASSMGR --> SSA
    SSA --> EXPAND
    EXPAND --> BACKEND
    BACKEND --> EMIT
```
*Figure 1: Global compilation flow linking top-level control, frontends, middle-end passes, and backend code generation.*

Sources: `[gcc/configure.ac:26-30]`, `[gcc/tree.cc:1-50]`, `[gcc/expr.cc:1-50]`

---

## Pipeline Phases

### Driver and Top-Level Control

The compilation process is initiated by the compiler driver (`gcc.cc`), which parses command-line arguments, translates user intent via spec strings into subprocess invocations, and launches the compiler proper (`cc1`, `cc1plus`, etc.). The compiler proper begins execution in `toplev::main` (`[gcc/toplev.cc:2100-2300]()`), which initializes global state, configures target hooks (`[gcc/target.h]()`), and invokes the pass manager (`[gcc/passes.cc]()`).

For a detailed explanation of driver specs, option handling (`[gcc/opts.cc:450-650]()`), and initialization routines, see [Driver and Top-Level Control](#2.1).

Sources: `[gcc/configure.ac:34-40]`, `[gcc/config.gcc:1-50]`

---

### Preprocessing and Lexing (libcpp)

Before language frontends parse source files, raw character streams are processed by `libcpp`. This library handles macro expansion, directive processing (`#include`, `#define`), character set conversions, and include file resolution. It also maintains the `line_map` source location infrastructure (`[gcc/input.cc:1-50]()`) shared across all frontends for precise diagnostic tracking.

For detailed documentation on macro tables, directive handlers, and location maps, see [Preprocessing and Lexing (libcpp)](#2.2).

Sources: `[gcc/configure.ac:1-30]`, `[gcc/config.in:1-50]`

---

### Phase 1: Frontend Processing (Source to GIMPLE)

Language frontends consume preprocessed tokens and build language-specific parse trees, which are subsequently converted into language-independent GENERIC trees (`[gcc/tree.cc:1-50]()`). The gimplification phase (`[gcc/gimplify.cc:1-50]()`) then flattens these trees into GIMPLE, a restricted three-address code representation suitable for optimization.

```mermaid
graph TD
    TOKENS["Preprocessed Tokens<br/>libcpp"]
    PARSER["Frontend Parser<br/>c_parser / cp_parser"]
    GENERIC["GENERIC AST<br/>tree.cc / tree.h"]
    GIMPLIFY["Gimplifier<br/>gimplify.cc"]
    GIMPLE["GIMPLE IR<br/>gimple.h"]

    TOKENS --> PARSER
    PARSER --> GENERIC
    GENERIC --> GIMPLIFY
    GIMPLIFY --> GIMPLE
```
*Figure 2: Frontend lowering path from preprocessed tokens to GIMPLE representation.*

Sources: `[gcc/c/c-parser.cc:1-100]()`, `[gcc/tree.cc:1-40]()`

---

### Phase 2: Middle-End Optimization (GIMPLE Passes)

The middle-end operates entirely on GIMPLE in Static Single Assignment (SSA) form. The pass manager (`[gcc/passes.cc]()`) schedules dozens of optimization passes—such as constant propagation (`[gcc/tree-ssa-ccp.cc]()`), forward propagation (`[gcc/tree-ssa-forwprop.cc:6-50]()`), value numbering, loop transformations, and vectorization—to improve code efficiency while preserving semantics.

Sources: `[gcc/tree.cc:38-45]()`, `[gcc/tree.h:1-30]()`

---

### Phase 3: Backend Processing (GIMPLE to Assembly)

Once middle-end optimizations complete, optimized GIMPLE functions are lowered to Register Transfer Language (RTL) via `[gcc/expr.cc:1-100]()`. RTL is a low-level, machine-independent (and later machine-dependent) list representation modeled after hardware instruction sets. The backend matches RTL against target instruction patterns defined in machine description (`.md`) files (`[gcc/doc/md.texi:1-100]()`), performs register allocation (using LRA or reload), and emits final assembly code via `[gcc/final.cc]()`.

```mermaid
graph TD
    GIMPLE_OPT["Optimized GIMPLE"]
    EXPAND["RTL Expansion<br/>expr.cc"]
    RTL_VIRT["RTL with Virtual Registers"]
    REGS["Register Allocation<br/>LRA / reload"]
    RTL_PHYS["RTL with Hard Registers"]
    ASM["Assembly Emission<br/>final.cc"]

    GIMPLE_OPT --> EXPAND
    EXPAND --> RTL_VIRT
    RTL_VIRT --> REGS
    REGS --> RTL_PHYS
    RTL_PHYS --> ASM
```
*Figure 3: Backend lowering and code emission pipeline from GIMPLE to assembly.*

Sources: `[gcc/expr.cc:1-50]()`, `[gcc/doc/md.texi:55-102]()`

---

## Intermediate Representations

GCC utilizes three primary intermediate representations across the compilation pipeline, each tailored to a specific abstraction layer:

| Representation | Abstraction Level | Primary Data Structure | Key Subsystems & Files |
|----------------|-------------------|------------------------|------------------------|
| **GENERIC** | High (Language AST) | `tree` nodes | `[gcc/tree.h]()`, `[gcc/tree.cc]()` |
| **GIMPLE** | Medium (3-Address SSA) | `gimple` statements | `[gcc/gimple.h]()`, `[gcc/gimplify.cc]()` |
| **RTL** | Low (Register Transfer) | `rtx` expressions | `[gcc/rtl.h]()`, `[gcc/expr.cc]()` |

Sources: `[gcc/tree.h:1-50]()`, `[gcc/tree.cc:1-50]()`, `[gcc/expr.cc:1-50]()`

---

