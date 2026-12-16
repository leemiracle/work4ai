<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 3 Language Frontends · fetched 2026-11-17 -->

# Language Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [gcc/cp/call.cc](gcc/cp/call.cc)
- [gcc/cp/class.cc](gcc/cp/class.cc)
- [gcc/cp/constexpr.cc](gcc/cp/constexpr.cc)
- [gcc/cp/constraint.cc](gcc/cp/constraint.cc)
- [gcc/cp/cp-objcp-common.cc](gcc/cp/cp-objcp-common.cc)
- [gcc/cp/cp-objcp-common.h](gcc/cp/cp-objcp-common.h)
- [gcc/cp/cp-trait.def](gcc/cp/cp-trait.def)
- [gcc/cp/cp-tree.def](gcc/cp/cp-tree.def)
- [gcc/cp/cp-tree.h](gcc/cp/cp-tree.h)
- [gcc/cp/cxx-pretty-print.cc](gcc/cp/cxx-pretty-print.cc)
- [gcc/cp/decl.cc](gcc/cp/decl.cc)
- [gcc/cp/decl2.cc](gcc/cp/decl2.cc)
- [gcc/cp/metafns.gperf](gcc/cp/metafns.gperf)
- [gcc/cp/metafns.h](gcc/cp/metafns.h)
- [gcc/cp/module.cc](gcc/cp/module.cc)
- [gcc/cp/name-lookup.cc](gcc/cp/name-lookup.cc)
- [gcc/cp/name-lookup.h](gcc/cp/name-lookup.h)
- [gcc/cp/parser.cc](gcc/cp/parser.cc)
- [gcc/cp/pt.cc](gcc/cp/pt.cc)
- [gcc/cp/reflect.cc](gcc/cp/reflect.cc)
- [gcc/cp/semantics.cc](gcc/cp/semantics.cc)
- [gcc/cp/tree.cc](gcc/cp/tree.cc)
- [gcc/gimplify.cc](gcc/gimplify.cc)
- [gcc/langhooks-def.h](gcc/langhooks-def.h)
- [gcc/langhooks.cc](gcc/langhooks.cc)
- [gcc/langhooks.h](gcc/langhooks.h)
- [gcc/machmode.h](gcc/machmode.h)
- [gcc/read-rtl.cc](gcc/read-rtl.cc)
- [gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c](gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c)
- [gcc/testsuite/c-c++-common/builtin-bswapg-1.c](gcc/testsuite/c-c++-common/builtin-bswapg-1.c)
- [gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C](gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C)
- [gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C](gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C)
- [gcc/testsuite/g++.dg/cpp0x/initlist134.C](gcc/testsuite/g++.dg/cpp0x/initlist134.C)
- [gcc/testsuite/g++.dg/cpp0x/pr123692.C](gcc/testsuite/g++.dg/cpp0x/pr123692.C)
- [gcc/testsuite/g++.dg/cpp0x/ref-qual5.C](gcc/testsuite/g++.dg/cpp0x/ref-qual5.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime13.C](gcc/testsuite/g++.dg/cpp26/within-lifetime13.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime14.C](gcc/testsuite/g++.dg/cpp26/within-lifetime14.C)
- [gcc/testsuite/g++.dg/cpp2a/explicit21.C](gcc/testsuite/g++.dg/cpp2a/explicit21.C)
- [gcc/testsuite/g++.dg/lookup/builtin4.C](gcc/testsuite/g++.dg/lookup/builtin4.C)
- [gcc/testsuite/g++.dg/lookup/hidden-class10.C](gcc/testsuite/g++.dg/lookup/hidden-class10.C)
- [gcc/testsuite/g++.dg/modules/tpl-friend-22.C](gcc/testsuite/g++.dg/modules/tpl-friend-22.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec7.C](gcc/testsuite/g++.dg/reflect/data_member_spec7.C)
- [gcc/testsuite/g++.dg/reflect/eh1.C](gcc/testsuite/g++.dg/reflect/eh1.C)
- [gcc/testsuite/g++.dg/reflect/eh2.C](gcc/testsuite/g++.dg/reflect/eh2.C)
- [gcc/testsuite/g++.dg/reflect/members_of15.C](gcc/testsuite/g++.dg/reflect/members_of15.C)
- [gcc/testsuite/g++.dg/reflect/members_of8.C](gcc/testsuite/g++.dg/reflect/members_of8.C)
- [gcc/testsuite/g++.dg/reflect/ns12.C](gcc/testsuite/g++.dg/reflect/ns12.C)
- [gcc/testsuite/g++.dg/template/friend88.C](gcc/testsuite/g++.dg/template/friend88.C)
- [gcc/testsuite/g++.dg/torture/pr119969.C](gcc/testsuite/g++.dg/torture/pr119969.C)
- [gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C](gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C)
- [gcc/testsuite/gcc.dg/attr-callback.c](gcc/testsuite/gcc.dg/attr-callback.c)
- [gcc/testsuite/gcc.dg/gimplefe-58.c](gcc/testsuite/gcc.dg/gimplefe-58.c)
- [gcc/testsuite/gcc.dg/gimplefe-59.c](gcc/testsuite/gcc.dg/gimplefe-59.c)
- [gcc/testsuite/gcc.dg/gimplefe-60.c](gcc/testsuite/gcc.dg/gimplefe-60.c)
- [gcc/testsuite/gcc.dg/gimplefe-61.c](gcc/testsuite/gcc.dg/gimplefe-61.c)
- [gcc/testsuite/gcc.dg/torture/bitint-100.c](gcc/testsuite/gcc.dg/torture/bitint-100.c)
- [gcc/testsuite/gcc.dg/torture/pr84830.c](gcc/testsuite/gcc.dg/torture/pr84830.c)
- [gcc/tree-core.h](gcc/tree-core.h)
- [gcc/tree-pretty-print.cc](gcc/tree-pretty-print.cc)
- [gcc/tree.cc](gcc/tree.cc)
- [gcc/tree.h](gcc/tree.h)
- [libstdc++-v3/include/std/meta](libstdc++-v3/include/std/meta)

</details>



## Purpose and Scope

This page documents the language frontend subsystems of GCC, which translate source code from various programming languages into GIMPLE intermediate representation (IR). Each frontend implements language-specific parsing, semantic analysis, and code generation while converging to a common GIMPLE IR output for middle-end optimization.

As a parent page, this section provides a high-level overview of shared infrastructure and frontend orchestration. For deep technical details on individual frontend architectures, see the child pages:
- [C/C++ Frontend](#3.1) — Architecture of the C and C++ frontends, covering parsing, type checking, and language extension support.
- [Ada Frontend (GNAT)](#3.2) — Overview of the GNAT Ada compiler architecture, including semantic analysis and code expansion.
- [Fortran Frontend (gfortran)](#3.3) — GNU Fortran compiler architecture, covering resolution, translation, and Fortran-specific features.
- [Rust Frontend](#3.4) — Overview of the Rust frontend architecture and multi-pass compilation strategy.
- [Additional Language Frontends](#3.5) — Overview of other language frontends supported by GCC: COBOL, Algol 68, Go, D, Modula-2, and Objective-C.

For information on GIMPLE IR generation and subsequent optimization phases, see [Compilation Pipeline](#2).

Sources: `gcc/c/c-parser.cc:1-10`, `gcc/cp/parser.cc:1-15`

---

## Frontend Architecture Overview

All GCC frontends follow a structured pipeline to translate source text into middle-end GIMPLE IR:
1. **Lexing and Preprocessing**: Managed via `libcpp` to tokenize input stream.
2. **Parsing and Abstract Syntax Trees (AST)**: Frontends build language-specific trees using `tree` nodes (`[gcc/cp/parser.cc:191-212]`, `[gcc/c/c-parser.cc:191-212]`).
3. **Semantic Analysis and Lowering**: Type checking, symbol resolution, and expansion into GENERIC/GIMPLE via language hooks (`[gcc/cp/semantics.cc:1-55]`, `[gcc/c/c-typeck.cc:21-45]`).

### Frontend to GIMPLE Flow

```mermaid
graph TB
    subgraph "C Frontend"
        CPARSE["c_parser_declaration_or_fndef<br/>gcc/c/c-parser.cc"]
        CTYPE["c_typeck<br/>gcc/c/c-typeck.cc"]
        CGIMPLE["c_gimplify_expr<br/>gcc/c/c-objc-common.cc"]
    end
    
    subgraph "C++ Frontend"
        CPPPARSE["cp_parser_declaration<br/>gcc/cp/parser.cc"]
        CPPSEM["finish_expr_stmt<br/>gcc/cp/semantics.cc"]
        CPPTEMP["instantiate_decl<br/>gcc/cp/pt.cc"]
        CPPGIMPLE["cp_gimplify_expr<br/>gcc/cp/cp-gimplify.cc"]
    end
    
    CPARSE --> CTYPE --> CGIMPLE
    CPPPARSE --> CPPSEM --> CPPGIMPLE
    CPPPARSE --> CPPTEMP --> CPPGIMPLE
    
    CGIMPLE --> GIMPLEIR["GIMPLE IR<br/>gcc/gimple.h"]
    CPPGIMPLE --> GIMPLEIR
```

Sources: `gcc/c/c-parser.cc:1-80`, `gcc/cp/parser.cc:1-50`, `gcc/cp/pt.cc:55-70`

---

## Common Tree Representation

All frontends represent constructs using the `tree` data structure (`[gcc/cp/cp-tree.h:53-121]`, `[gcc/tree.h:209-235]`). The tree system categorizes nodes into classes such as declarations (`tcc_declaration`), types (`tcc_type`), constants (`tcc_constant`), and expressions (`tcc_expression`).

Key subsystems interact with these trees during parsing and semantic analysis:
- **Tree Nodes and Customizations**: Each language frontend defines language-specific tree codes (`[gcc/cp/cp-tree.def]`).
- **Gimplification**: Converting high-level trees into flat GIMPLE sequences is driven by `gimplify_expr()` (`[gcc/gimplify.cc:1-30]`).

Sources: `gcc/cp/cp-tree.h:53-121`, `gcc/tree.h:209-235`

---

## Frontend Subsystems

### C/C++ Frontend
The C and C++ frontends share common infrastructural roots in `gcc/c-family/`, but maintain distinct parsers (`[gcc/c/c-parser.cc:191-212]`, `[gcc/cp/parser.cc:191-212]`). C++ adds advanced features including template instantiation (`[gcc/cp/pt.cc:55-124]`), C++20 modules via the ELROND format (`[gcc/cp/module.cc:98-115]`), C++26 reflection (`[gcc/cp/reflect.cc:58-81]`), constexpr evaluation (`[gcc/cp/constexpr.cc:57-88]`), and contract support.

For details, see [C/C++ Frontend](#3.1).

Sources: `gcc/cp/parser.cc:191-212`, `gcc/cp/module.cc:98-115`, `gcc/cp/reflect.cc:58-81`, `gcc/cp/constexpr.cc:57-88`

### Ada Frontend (GNAT)
The GNAT frontend translates Ada source code through extensive semantic analysis (`Sem_Ch3`, `Sem_Res`), tree expansion of high-level tasking and aggregate constructs, and the `gigi` translation interface (`gcc-interface/`) which maps Ada ASTs to GCC GENERIC/GIMPLE trees.

For details, see [Ada Frontend (GNAT)](#3.2).

Sources: `gcc/ada/gcc-interface/`

### Fortran Frontend (gfortran)
GNU Fortran performs name resolution and type checking in `resolve.cc`, manages complex array descriptors and scalarization in `trans-array.cc`, and lowers Fortran constructs directly to GIMPLE.

For details, see [Fortran Frontend (gfortran)](#3.3).

Sources: `gcc/fortran/resolve.cc`, `gcc/fortran/trans-array.cc`

### Rust Frontend
The Rust frontend implements a multi-pass compilation strategy comprising lexing, parsing, macro expansion, name resolution (`ForeverStack`), HIR lowering, type checking (`rust-tyty`), borrow checking, and code generation.

For details, see [Rust Frontend](#3.4).

Sources: `gcc/rust/`

### Additional Language Frontends
GCC supports additional language frontends including COBOL (`gcobol`), Algol 68 (`ga68`), Go (`gccgo`), D (`GDC`), Modula-2 (`gm2`), and Objective-C. Each translates its respective language into GIMPLE IR and links against a dedicated runtime library.

For details, see [Additional Language Frontends](#3.5).

Sources: `gcc/cobol/`, `gcc/d/`, `gcc/go/`

---

## Shared Frontend Infrastructure

Frontends share multiple cross-cutting components:
- **Lexical Analysis (`libcpp`)**: Handles source tokenization, macro expansion, and input charset conversion.
- **Diagnostics**: Provides rich diagnostic contexts, source-range highlighting, and pretty-printing (`[gcc/tree-pretty-print.cc]`).
- **Gimplifier**: The universal lowering engine that transforms language-specific ASTs into low-level 3-address GIMPLE statement lists (`[gcc/gimplify.cc:1-40]`).

Sources: `libcpp/`, `gcc/gimplify.cc:1-40`

---

## Language Frontend Entity Mapping

This diagram bridges natural language frontend concepts to code entities within the GCC codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PAR["Source Parsing"]
        SEM["Type Checking & Semantics"]
        MOD["C++ Modules & Reflection"]
    end

    subgraph "Code Entity Space"
        CPARSE["c_parser<br/>gcc/c/c-parser.cc"]
        CPPPARSE["cp_parser<br/>gcc/cp/parser.cc"]
        CTYPCK["c_typeck<br/>gcc/c/c-typeck.cc"]
        SEMCC["semantics.cc<br/>gcc/cp/semantics.cc"]
        MODCC["module.cc<br/>gcc/cp/module.cc"]
        REFCC["init_reflection<br/>gcc/cp/reflect.cc"]
    end

    PAR --> CPARSE
    PAR --> CPPARSE
    SEM --> CTYPCK
    SEM --> SEMCC
    MOD --> MODCC
    MOD --> REFCC
```

Sources: `gcc/c/c-parser.cc:191-212`, `gcc/cp/parser.cc:191-212`, `gcc/cp/module.cc:98-115`, `gcc/cp/reflect.cc:58-81`

---

