<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 9 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [Makefile.def](Makefile.def)
- [Makefile.in](Makefile.in)
- [Makefile.tpl](Makefile.tpl)
- [config/acx.m4](config/acx.m4)
- [config/clang-plugin.m4](config/clang-plugin.m4)
- [config/gcc-plugin.m4](config/gcc-plugin.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [contrib/ChangeLog](contrib/ChangeLog)
- [contrib/gen_autofdo_event.py](contrib/gen_autofdo_event.py)
- [gcc/ChangeLog](gcc/ChangeLog)
- [gcc/DATESTAMP](gcc/DATESTAMP)
- [gcc/Makefile.in](gcc/Makefile.in)
- [gcc/ada/ChangeLog](gcc/ada/ChangeLog)
- [gcc/algol68/ChangeLog](gcc/algol68/ChangeLog)
- [gcc/auto-profile.cc](gcc/auto-profile.cc)
- [gcc/auto-profile.h](gcc/auto-profile.h)
- [gcc/c-family/ChangeLog](gcc/c-family/ChangeLog)
- [gcc/c-family/c-pragma.cc](gcc/c-family/c-pragma.cc)
- [gcc/c-family/c-pragma.h](gcc/c-family/c-pragma.h)
- [gcc/c/ChangeLog](gcc/c/ChangeLog)
- [gcc/c/Make-lang.in](gcc/c/Make-lang.in)
- [gcc/cfg-flags.def](gcc/cfg-flags.def)
- [gcc/cobol/ChangeLog](gcc/cobol/ChangeLog)
- [gcc/config/aarch64/gcc-auto-profile](gcc/config/aarch64/gcc-auto-profile)
- [gcc/config/i386/gcc-auto-profile](gcc/config/i386/gcc-auto-profile)
- [gcc/cp/ChangeLog](gcc/cp/ChangeLog)
- [gcc/cp/Make-lang.in](gcc/cp/Make-lang.in)
- [gcc/fortran/ChangeLog](gcc/fortran/ChangeLog)
- [gcc/gcov-dump.cc](gcc/gcov-dump.cc)
- [gcc/gcov-io.h](gcc/gcov-io.h)
- [gcc/gcov.cc](gcc/gcov.cc)
- [gcc/lto-ltrans-cache.cc](gcc/lto-ltrans-cache.cc)
- [gcc/lto/Make-lang.in](gcc/lto/Make-lang.in)
- [gcc/lto/lto-lang.cc](gcc/lto/lto-lang.cc)
- [gcc/profile.cc](gcc/profile.cc)
- [gcc/profile.h](gcc/profile.h)
- [gcc/testsuite/ChangeLog](gcc/testsuite/ChangeLog)
- [gcc/testsuite/c-c++-common/gomp/groupprivate-1.c](gcc/testsuite/c-c++-common/gomp/groupprivate-1.c)
- [gcc/testsuite/lib/profopt.exp](gcc/testsuite/lib/profopt.exp)
- [libbacktrace/aclocal.m4](libbacktrace/aclocal.m4)
- [libbacktrace/configure](libbacktrace/configure)
- [libgcobol/ChangeLog](libgcobol/ChangeLog)
- [libgomp/ChangeLog](libgomp/ChangeLog)
- [libiberty/aclocal.m4](libiberty/aclocal.m4)
- [libiberty/configure](libiberty/configure)
- [libstdc++-v3/ChangeLog](libstdc++-v3/ChangeLog)
- [libtool.m4](libtool.m4)
- [zlib/configure](zlib/configure)

</details>



**Purpose**: This document describes GCC's build system, version control infrastructure, and testing framework. It covers the distributed ChangeLog system for tracking development activity, `DATESTAMP` versioning, and the comprehensive test suite organization used to validate compiler changes.

**Scope**: This page focuses on development workflow and testing infrastructure. For information about command-line options processing, see page 6.1. For diagnostics, see page 6.2.

---

## Overview

GCC uses a distributed ChangeLog system to track all development activity. This is the highest-importance cluster identified in the codebase, reflecting its central role in coordinating development across multiple frontends, backends, and runtime libraries.

```mermaid
graph TB
    subgraph "Version Control"
        GIT["Git Repository<br/>github.com/gcc-mirror/gcc"]
        COMMIT["Commit"]
    end
    
    subgraph "ChangeLog Files"
        CL_ROOT["ChangeLog<br/>(root)"]
        CL_GCC["gcc/ChangeLog"]
        CL_CPP["gcc/cp/ChangeLog"]
        CL_C["gcc/c/ChangeLog"]
        CL_FORT["gcc/fortran/ChangeLog"]
        CL_ADA["gcc/ada/ChangeLog"]
        CL_COBOL["gcc/cobol/ChangeLog"]
        CL_ALGOL68["gcc/algol68/ChangeLog"]
        CL_LIBSTD["libstdc++-v3/ChangeLog"]
        CL_TEST["gcc/testsuite/ChangeLog"]
        CL_LIBGOMP["libgomp/ChangeLog"]
    end
    
    subgraph "Versioning"
        DATESTAMP["gcc/DATESTAMP<br/>Build Date"]
    end
    
    subgraph "Bug Tracking"
        PR["PR References<br/>PR component/number"]
    end
    
    COMMIT --> CL_ROOT
    COMMIT --> CL_GCC
    COMMIT --> CL_CPP
    COMMIT --> CL_C
    COMMIT --> CL_FORT
    COMMIT --> CL_ADA
    COMMIT --> CL_COBOL
    COMMIT --> CL_ALGOL68
    COMMIT --> CL_LIBSTD
    COMMIT --> CL_TEST
    COMMIT --> CL_LIBGOMP
    
    CL_GCC --> DATESTAMP
    CL_GCC --> PR
    CL_CPP --> PR
    CL_FORT --> PR
    
    GIT --> COMMIT
```

Sources: [gcc/ChangeLog:1-10](), [gcc/cp/ChangeLog:1-10](), [gcc/testsuite/ChangeLog:1-10](), [gcc/DATESTAMP:1]()

---

## ChangeLog File Structure

### Distributed Organization

Each major component maintains its own `ChangeLog` file to record granular changes to source files and logic. For details on the ChangeLog format and development workflow, see [ChangeLog System and Version Control](#9.1).

| Component | Path | Purpose |
|-----------|------|---------|
| Root | `ChangeLog` | Top-level infrastructure and project-wide metadata |
| Core Compiler | `gcc/ChangeLog` | Middle-end, RTL, backends, and optimization passes |
| C++ Frontend | `gcc/cp/ChangeLog` | Templates, modules, and C++ specific semantics |
| C Frontend | `gcc/c/ChangeLog` | C language implementation |
| Fortran Frontend | `gcc/fortran/ChangeLog` | Fortran translation and gfortran resolution |
| Ada Frontend | `gcc/ada/ChangeLog` | Ada semantics and GNAT-specific infrastructure |
| COBOL Frontend | `gcc/cobol/ChangeLog` | COBOL parser, symbols, and genapi changes |
| Algol 68 Frontend | `gcc/algol68/ChangeLog` | Algol 68 parser, lowering, and module system |
| C++ Library | `libstdc++-v3/ChangeLog` | Standard library containers, algorithms, and headers |
| OpenMP Runtime | `libgomp/ChangeLog` | Parallel runtime and GPU offloading |
| Test Suite | `gcc/testsuite/ChangeLog` | Test case additions and adjustments |

Sources: [gcc/ChangeLog:1-20](), [gcc/cp/ChangeLog:1-20](), [gcc/c/ChangeLog:1-20](), [gcc/fortran/ChangeLog:1-20](), [gcc/ada/ChangeLog:1-10](), [gcc/cobol/ChangeLog:1-10](), [gcc/algol68/ChangeLog:1-10](), [libstdc++-v3/ChangeLog:1-20](), [gcc/testsuite/ChangeLog:1-20]()

### Entry Format

ChangeLog entries follow a standardized format that links code changes to bug reports (PRs) and provides a per-function summary of modifications.

Example from [gcc/ChangeLog:4-14]():
```
	* config/riscv/riscv.md ((x << C1) + C2 splitter): Do not
	trigger for Zbkb when C1 is half the word size.

2026-10-11  Jeff Law  <jeffreyalaw@gmail.com>

	* config/riscv/predicates.md (movcc_operand): Replace
	TARGET_ZICOND_LIKE with TARGET_ZICOND.
	* config/riscv/riscv.cc (riscv_rtx_costs): Likewise.
	(riscv_expand_conditional_move): Likewise.
```

Sources: [gcc/ChangeLog:1-50](), [gcc/cp/ChangeLog:1-50]()

---

## DATESTAMP Versioning

The file `gcc/DATESTAMP` contains the current build date in `YYYYMMDD` format. This file is updated automatically and used by the build system to embed versioning and build-identity information into the compiler binary and runtime libraries.

```
20261012
```

Sources: [gcc/DATESTAMP:1]()

---

## PR Reference System

ChangeLog entries frequently reference bug reports using the format `PR component/number`. This creates traceability between code changes and issue reports in the GCC Bugzilla. Common components include `tree-optimization`, `target`, `testsuite`, and language-specific tags like `c++` or `fortran`.

Example from [gcc/testsuite/ChangeLog:7-8]():
```
	PR middle-end/84877
	* gcc.dg/pr84877.c: Remove 32-bit hppa*-*-* xfail.
```

Sources: [gcc/testsuite/ChangeLog:1-20](), [gcc/ChangeLog:1-10]()

---

## Test Suite Organization

GCC employs a comprehensive validation infrastructure based on the DejaGnu framework. Tests are organized by language and target architecture within the `gcc/testsuite/` directory. For detailed test organization and validation procedures, see [Test Suite Organization](#9.2).

### Major Test Subsystems

```mermaid
graph TB
    subgraph "Language-Specific DG"
        GCC_DG["gcc.dg/<br/>C Tests"]
        GPP_DG["g++.dg/<br/>C++ Tests"]
        GNAT_DG["gnat.dg/<br/>Ada Tests"]
        GFORT_DG["gfortran.dg/<br/>Fortran Tests"]
        GM2_DG["gm2.dg/<br/>Modula-2 Tests"]
    end
    
    subgraph "Target & Backend"
        I386_TEST["gcc.target/i386/"]
        RISCV_TEST["gcc.target/riscv/"]
        S390_TEST["gcc.target/s390/"]
        SPARC_TEST["gcc.target/sparc/"]
    end
    
    subgraph "Middle-End & Optimization"
        VECT_TEST["gcc.dg/vect/"]
        TSSA_TEST["gcc.dg/tree-ssa/"]
        TORTURE["gcc.dg/torture/"]
    end
    
    GCC_DG --- TORTURE
    GPP_DG --- TSSA_TEST
    RISCV_TEST --- VECT_TEST
    S390_TEST --- TSSA_TEST
    SPARC_TEST --- TSSA_TEST
```

Sources: [gcc/testsuite/ChangeLog:4-10](), [gcc/testsuite/ChangeLog:111-121](), [gcc/testsuite/ChangeLog:155-166](), [gcc/testsuite/ChangeLog:174-179]()

### Target and Feature Validation

Backends implement target-specific tests to verify instruction selection, ABI compliance, and architecture-specific optimizations. For instance, `gcc.target/riscv/` handles RISC-V specific features, while `gcc.dg/vect/` focuses on auto-vectorization across all supported architectures.

Example from [gcc/testsuite/ChangeLog:118-121]():
```
	* gcc.dg/tree-ssa/pr123311-2.c: Pattern ctzsi2 becomes available
	with z17.
	* gcc.target/s390/clz-ctz-1.c: New test.
```

Sources: [gcc/testsuite/ChangeLog:4-10](), [gcc/testsuite/ChangeLog:111-121]()

---

## Build System and Bootstrap

GCC's build system is based on GNU Autoconf and Automake, providing a highly configurable and portable build process. The top-level `configure.ac` script orchestrates the build configuration, generating `Makefile`s that drive the compilation of the compiler, its runtime libraries, and the test suite. The build process typically involves multiple "bootstrap" stages to ensure the compiler can build itself reliably. For details, see [Build System and Bootstrap](#9.3).

```mermaid
graph TD
    A[configure.ac] --> B{configure script}
    B --> C[Makefile.in templates]
    C --> D[Generated Makefiles]
    D --> E[Bootstrap Stage 1: Build a basic compiler]
    E --> F[Bootstrap Stage 2: Use basic compiler to rebuild itself]
    F --> G[Bootstrap Stage 3: Use Stage 2 compiler to rebuild itself (final)]
    G --> H[Install GCC]

    subgraph "Configuration Files"
        I[Makefile.tpl]
        J[Makefile.def]
        K[config/acx.m4]
        L[config/gcc-plugin.m4]
        M[config/clang-plugin.m4]
    end

    B -- uses --> I
    B -- uses --> J
    B -- uses --> K
    B -- uses --> L
    B -- uses --> M
```

Sources: [configure.ac](), [Makefile.tpl](), [Makefile.def](), [config/acx.m4](), [config/gcc-plugin.m4](), [config/clang-plugin.m4]()

### Profile-Guided Optimization (PGO) and Auto-Profile

The build system supports profile-guided optimization (PGO) and auto-profile builds to optimize the compiler itself. This involves compiling the compiler with instrumentation, running a test workload, and then recompiling the compiler using the collected profile data.

*   `gcc/auto-profile.cc`: Implements the auto-profile infrastructure.
*   `gcc/profile.cc`: Contains general profiling support.
*   `gcc/gcov.cc`: Handles GCOV-based coverage and profiling data.
*   `gcc/testsuite/lib/profopt.exp`: DejaGnu test suite library for profile optimization.

Sources: [gcc/auto-profile.cc](), [gcc/profile.cc](), [gcc/gcov.cc](), [gcc/testsuite/lib/profopt.exp]()

---

## Contributor Tooling

The project provides several scripts in the `contrib/` directory to aid development and maintenance.
*   **Maintainer Management**: `contrib/gen-MAINTAINERS.py` generates the project-wide `MAINTAINERS` file from the YAML source `MAINTAINERS.yml`.
*   **Code Formatting**: Configuration files like `.editorconfig` and `.gitignore` manage repository-wide settings for indentation and file exclusion.
*   **AutoFDO Event Generation**: `contrib/gen_autofdo_event.py` is used for generating AutoFDO events, which are part of the profile-guided optimization workflow.

Sources: [MAINTAINERS:1-8](), [ChangeLog:1-6](), [contrib/gen_autofdo_event.py]()

---

## Child Pages

*   [ChangeLog System and Version Control](#9.1) — Detailed ChangeLog format requirements, `DATESTAMP` versioning, and the standard development/commit workflow.
*   [Test Suite Organization](#9.2) — DejaGnu framework internals, test categories (dg, torture, target), and how to add new validation cases.
*   [Build System and Bootstrap](#9.3) — The top-level autoconf/automake build (Makefile.tpl, Makefile.def, configure.ac), per-directory Make-lang.in fragments, multilib and target library configuration, bootstrap stages, and profile-guided/auto-profile build support.

---

