<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 1 Overview of GCC · fetched 2026-11-17 -->

# Overview of GCC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [contrib/ChangeLog](contrib/ChangeLog)
- [contrib/config-list.mk](contrib/config-list.mk)
- [contrib/header-tools/README](contrib/header-tools/README)
- [contrib/header-tools/reduce-headers](contrib/header-tools/reduce-headers)
- [contrib/regression/btest-gcc.sh](contrib/regression/btest-gcc.sh)
- [contrib/sarif-listener.py](contrib/sarif-listener.py)
- [gcc/ChangeLog](gcc/ChangeLog)
- [gcc/DATESTAMP](gcc/DATESTAMP)
- [gcc/acinclude.m4](gcc/acinclude.m4)
- [gcc/ada/ChangeLog](gcc/ada/ChangeLog)
- [gcc/algol68/ChangeLog](gcc/algol68/ChangeLog)
- [gcc/c-family/ChangeLog](gcc/c-family/ChangeLog)
- [gcc/c/ChangeLog](gcc/c/ChangeLog)
- [gcc/cobol/ChangeLog](gcc/cobol/ChangeLog)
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
- [gcc/cp/ChangeLog](gcc/cp/ChangeLog)
- [gcc/diagnostics/sarif-sink.h](gcc/diagnostics/sarif-sink.h)
- [gcc/doc/install.texi](gcc/doc/install.texi)
- [gcc/fortran/ChangeLog](gcc/fortran/ChangeLog)
- [gcc/gcc-ar.cc](gcc/gcc-ar.cc)
- [gcc/gcc.cc](gcc/gcc.cc)
- [gcc/go/gospec.cc](gcc/go/gospec.cc)
- [gcc/intl.h](gcc/intl.h)
- [gcc/system.h](gcc/system.h)
- [gcc/testsuite/ChangeLog](gcc/testsuite/ChangeLog)
- [gcc/testsuite/gcc.dg/stack-usage-1.c](gcc/testsuite/gcc.dg/stack-usage-1.c)
- [gcc/testsuite/gcc.target/i386/pr61599-1.c](gcc/testsuite/gcc.target/i386/pr61599-1.c)
- [gcc/toplev.cc](gcc/toplev.cc)
- [libgcobol/ChangeLog](libgcobol/ChangeLog)
- [libgomp/ChangeLog](libgomp/ChangeLog)
- [libstdc++-v3/ChangeLog](libstdc++-v3/ChangeLog)

</details>



The GNU Compiler Collection (GCC) is a robust compiler system supporting multiple programming languages and target architectures. This document provides a high-level introduction to GCC's architecture, including the three-phase compilation model (frontend, middle-end, backend) and its major subsystems. 

For detailed information on the repository layout, directory structure, configuration, and bootstrapping, see [Repository Layout and Getting Started](#1.1). For project governance, maintainer structure, and contribution workflows, see [Project Governance and Contribution](#1.2).

## GCC Architecture and Three-Phase Compilation Model

GCC follows a classic three-phase compiler architecture where source code flows through language-specific frontends, a common middle-end for optimization, and target-specific backends for code generation. This modular design enables GCC to share the bulk of its optimization and analysis infrastructure across multiple source languages and target architectures.

### Three-Phase Architecture Diagram

```mermaid
flowchart TD
    subgraph Driver["Driver (`gcc/gcc.cc`, `gcc/toplev.cc`)"]
        driver["gcc driver"]
        toplev["toplev_main()"]
    end
    
    subgraph Frontend["Phase 1: Language Frontends"]
        c_parse["c-parser.cc\nc_parser_translation_unit()"]
        cpp_parse["cp/parser.cc\ncp_parser_translation_unit()"]
        fort_parse["fortran/parse.cc\ngfc_parse_file()"]
        ada_parse["ada/par.adb\nPar()"]
        cobol_parse["cobol/parse.y\nyyparse()"]
    end
    
    subgraph Middleend["Phase 2: Middle-End (Language-Independent)"]
        gimplify["gimplify.cc\ngimplify_function_tree()"]
        ssa_passes["tree-ssa passes\npass_manager::execute_pass_mode()"]
        vectorize["tree-vect-loop.cc\nvect_transform_loop()"]
        ipa["ipa-cp.cc, ipa-icf.cc\nIPA optimization"]
    end
    
    subgraph Backend["Phase 3: Target Backends"]
        rtl_expand["cfgexpand.cc\nexpand_gimple_basic_block()"]
        i386["config/i386/i386.cc"]
        aarch64["config/aarch64/aarch64.cc"]
        riscv["config/riscv/riscv.cc"]
    end

    driver --> toplev
    toplev --> c_parse & cpp_parse & fort_parse & ada_parse & cobol_parse
    
    c_parse & cpp_parse & fort_parse & ada_parse & cobol_parse --> gimplify
    gimplify --> ssa_passes
    ssa_passes --> vectorize
    ssa_passes --> ipa
    vectorize --> rtl_expand
    ipa --> rtl_expand
    
    rtl_expand --> i386 & aarch64 & riscv
```

Sources: [gcc/gcc.cc:1-100](), [gcc/toplev.cc:1-100](), [gcc/c/c-parser.cc:1-100](), [gcc/cp/parser.cc:1-100](), [gcc/fortran/parse.cc:1-100](), [gcc/cobol/parse.y:1-100](), [gcc/gimplify.cc:1-100](), [gcc/passes.cc:1-100](), [gcc/tree-vect-loop.cc:1-100](), [gcc/ipa-cp.cc:1-100](), [gcc/cfgexpand.cc:1-100](), [gcc/config/i386/i386.cc:1-100](), [gcc/config/aarch64/aarch64.cc:1-100](), [gcc/config/riscv/riscv.cc:1-100]()

## Major Subsystems and Compilation Flow

The compilation process is managed by the driver (`gcc/gcc.cc`) and initialized via `toplev_main()` in [gcc/toplev.cc](), which sequences passes through the `pass_manager` defined in [gcc/passes.cc](). Source code is parsed by language frontends into abstract syntax trees (AST) and lowered into GENERIC and GIMPLE. The middle-end optimizes GIMPLE in Static Single Assignment (SSA) form, and the backend expands GIMPLE into Register Transfer Language (RTL) for final machine code generation.

### Compilation Pipeline Flow Diagram

```mermaid
flowchart LR
    src["Source Code"] --> parsing["Language Parser\n(c-parser.cc, cp/parser.cc, cobol/parse.y)"]
    parsing --> ast["Parse Trees\n(tree nodes)"]
    ast --> generic["GENERIC Trees\n(tree.h, tree.def)"]
    generic --> gimplify["gimplify.cc\ngimplify_function_tree()"]
    gimplify --> gimple["GIMPLE\n(gimple.h, gimple.def)"]
    gimple --> ssa["SSA Form\ntree-into-ssa.cc"]
    ssa --> optpasses["Optimization Passes\npass_manager"]
    optpasses --> optgimple["Optimized GIMPLE SSA"]
    optgimple --> expand["cfgexpand.cc\nexpand_gimple_basic_block()"]
    expand --> rtl["RTL\n(rtl.h, rtl.def)"]
    rtl --> rtlpasses["RTL Passes\ncombine.cc, sched-rgn.cc"]
    rtlpasses --> final["final.cc\nfinal_start_function()"]
    final --> asm["Assembly\n(.s files)"]
    
    subgraph Frontend["Frontend"]
        parsing
        ast
        generic
    end
    
    subgraph Middleend["Middle-End"]
        gimplify
        gimple
        ssa
        optpasses
        optgimple
    end
    
    subgraph Backend["Backend"]
        expand
        rtl
        rtlpasses
        final
        asm
    end
```

Sources: [gcc/passes.cc:1-100](), [gcc/c/c-parser.cc:1-100](), [gcc/cp/parser.cc:1-100](), [gcc/cobol/parse.y:1-100](), [gcc/gimplify.cc:1-100](), [gcc/tree-into-ssa.cc:1-100](), [gcc/cfgexpand.cc:1-100](), [gcc/combine.cc:1-100](), [gcc/sched-rgn.cc:1-100](), [gcc/final.cc:1-100]()

## Child Areas and Detailed Documentation

GCC's codebase is partitioned into distinct subsystems. For detailed coverage of each area, refer to the corresponding child sections:

- **1.1. Repository Layout and Getting Started**: Tour of top-level directory structures (`gcc/`, `libgcc/`, `libstdc++-v3/`, `libgomp/`, target libraries), configuration via `configure.ac` [gcc/configure.ac:1-30](), bootstrapping, and subsystem locations. For details, see [Repository Layout and Getting Started](#1.1).
- **1.2. Project Governance and Contribution**: Maintainer structure in `MAINTAINERS` [MAINTAINERS:34-50](), contribution workflows, test suites, and project policies. For details, see [Project Governance and Contribution](#1.2).

Sources: [gcc/configure.ac:1-30](), [MAINTAINERS:34-50]()

---

