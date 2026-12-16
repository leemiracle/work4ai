<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Attributes, Contracts, and Language Extensions · fetched 2026-11-17 -->

# Attributes, Contracts, and Language Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/c-family/c-attribs.cc](gcc/c-family/c-attribs.cc)
- [gcc/c-family/c-common.cc](gcc/c-family/c-common.cc)
- [gcc/c-family/c-common.h](gcc/c-family/c-common.h)
- [gcc/c-family/c-opts.cc](gcc/c-family/c-opts.cc)
- [gcc/c-family/c.opt](gcc/c-family/c.opt)
- [gcc/c/c-decl.cc](gcc/c/c-decl.cc)
- [gcc/c/c-objc-common.cc](gcc/c/c-objc-common.cc)
- [gcc/c/c-objc-common.h](gcc/c/c-objc-common.h)
- [gcc/c/c-parser.cc](gcc/c/c-parser.cc)
- [gcc/c/c-tree.h](gcc/c/c-tree.h)
- [gcc/c/c-typeck.cc](gcc/c/c-typeck.cc)
- [gcc/c/gimple-parser.cc](gcc/c/gimple-parser.cc)
- [gcc/common.opt](gcc/common.opt)
- [gcc/config/aarch64/aarch64-cores.def](gcc/config/aarch64/aarch64-cores.def)
- [gcc/config/aarch64/aarch64-cost-tables.h](gcc/config/aarch64/aarch64-cost-tables.h)
- [gcc/config/aarch64/aarch64-tune.md](gcc/config/aarch64/aarch64-tune.md)
- [gcc/config/aarch64/tuning_models/cortexa320.h](gcc/config/aarch64/tuning_models/cortexa320.h)
- [gcc/config/aarch64/tuning_models/hip12.h](gcc/config/aarch64/tuning_models/hip12.h)
- [gcc/config/rs6000/aix71.h](gcc/config/rs6000/aix71.h)
- [gcc/config/rs6000/aix72.h](gcc/config/rs6000/aix72.h)
- [gcc/config/rs6000/aix73.h](gcc/config/rs6000/aix73.h)
- [gcc/config/rs6000/darwin.opt](gcc/config/rs6000/darwin.opt)
- [gcc/config/rs6000/mma.md](gcc/config/rs6000/mma.md)
- [gcc/config/rs6000/rs6000-builtin.cc](gcc/config/rs6000/rs6000-builtin.cc)
- [gcc/config/rs6000/rs6000-builtins.def](gcc/config/rs6000/rs6000-builtins.def)
- [gcc/config/rs6000/rs6000-c.cc](gcc/config/rs6000/rs6000-c.cc)
- [gcc/config/rs6000/rs6000-cpus.def](gcc/config/rs6000/rs6000-cpus.def)
- [gcc/config/rs6000/rs6000-gen-builtins.cc](gcc/config/rs6000/rs6000-gen-builtins.cc)
- [gcc/config/rs6000/rs6000-opts.h](gcc/config/rs6000/rs6000-opts.h)
- [gcc/config/rs6000/rs6000-overload.def](gcc/config/rs6000/rs6000-overload.def)
- [gcc/config/rs6000/rs6000-protos.h](gcc/config/rs6000/rs6000-protos.h)
- [gcc/config/rs6000/rs6000-tables.opt](gcc/config/rs6000/rs6000-tables.opt)
- [gcc/config/rs6000/rs6000.cc](gcc/config/rs6000/rs6000.cc)
- [gcc/config/rs6000/rs6000.opt](gcc/config/rs6000/rs6000.opt)
- [gcc/config/rs6000/sync.md](gcc/config/rs6000/sync.md)
- [gcc/config/rs6000/sysv4.opt](gcc/config/rs6000/sysv4.opt)
- [gcc/cp/contracts.cc](gcc/cp/contracts.cc)
- [gcc/cp/contracts.h](gcc/cp/contracts.h)
- [gcc/cp/cp-gimplify.cc](gcc/cp/cp-gimplify.cc)
- [gcc/cp/cp-objcp-common.cc](gcc/cp/cp-objcp-common.cc)
- [gcc/cp/cp-objcp-common.h](gcc/cp/cp-objcp-common.h)
- [gcc/cp/method.cc](gcc/cp/method.cc)
- [gcc/cp/typeck2.cc](gcc/cp/typeck2.cc)
- [gcc/doc/extend.texi](gcc/doc/extend.texi)
- [gcc/doc/invoke.texi](gcc/doc/invoke.texi)
- [gcc/gimplify.cc](gcc/gimplify.cc)
- [gcc/langhooks-def.h](gcc/langhooks-def.h)
- [gcc/langhooks.cc](gcc/langhooks.cc)
- [gcc/langhooks.h](gcc/langhooks.h)
- [gcc/machmode.h](gcc/machmode.h)
- [gcc/opts.cc](gcc/opts.cc)
- [gcc/read-rtl.cc](gcc/read-rtl.cc)
- [gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c](gcc/testsuite/c-c++-common/builtin-bitreverseg-1.c)
- [gcc/testsuite/c-c++-common/builtin-bswapg-1.c](gcc/testsuite/c-c++-common/builtin-bswapg-1.c)
- [gcc/testsuite/g++.dg/cpp0x/nsdmi-template27.C](gcc/testsuite/g++.dg/cpp0x/nsdmi-template27.C)
- [gcc/testsuite/g++.dg/cpp1y/defaulted1.C](gcc/testsuite/g++.dg/cpp1y/defaulted1.C)
- [gcc/testsuite/g++.dg/cpp1y/defaulted2.C](gcc/testsuite/g++.dg/cpp1y/defaulted2.C)
- [gcc/testsuite/g++.dg/cpp26/cplusplus.C](gcc/testsuite/g++.dg/cpp26/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp29/cplusplus.C](gcc/testsuite/g++.dg/cpp29/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp2a/is-constant-evaluated16.C](gcc/testsuite/g++.dg/cpp2a/is-constant-evaluated16.C)
- [gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor1.C](gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor1.C)
- [gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor2.C](gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor2.C)
- [gcc/testsuite/g++.dg/ext/is_constructible9.C](gcc/testsuite/g++.dg/ext/is_constructible9.C)
- [gcc/testsuite/g++.dg/ext/is_destructible3.C](gcc/testsuite/g++.dg/ext/is_destructible3.C)
- [gcc/testsuite/g++.dg/modules/consteval-1_a.C](gcc/testsuite/g++.dg/modules/consteval-1_a.C)
- [gcc/testsuite/g++.dg/modules/consteval-1_b.C](gcc/testsuite/g++.dg/modules/consteval-1_b.C)
- [gcc/testsuite/g++.dg/opt/is_constant_evaluated3a.C](gcc/testsuite/g++.dg/opt/is_constant_evaluated3a.C)
- [gcc/testsuite/g++.dg/opt/is_constant_evaluated3b.C](gcc/testsuite/g++.dg/opt/is_constant_evaluated3b.C)
- [gcc/testsuite/g++.dg/reflect/cwg3153-2.C](gcc/testsuite/g++.dg/reflect/cwg3153-2.C)
- [gcc/testsuite/g++.dg/torture/constexpr-array-string.C](gcc/testsuite/g++.dg/torture/constexpr-array-string.C)
- [gcc/testsuite/g++.dg/torture/pr119969.C](gcc/testsuite/g++.dg/torture/pr119969.C)
- [gcc/testsuite/g++.dg/warn/Walloc-size-2.C](gcc/testsuite/g++.dg/warn/Walloc-size-2.C)
- [gcc/testsuite/g++.dg/warn/Wformat-truncation-nonstring.C](gcc/testsuite/g++.dg/warn/Wformat-truncation-nonstring.C)
- [gcc/testsuite/gcc.dg/attr-callback.c](gcc/testsuite/gcc.dg/attr-callback.c)
- [gcc/testsuite/gcc.dg/autopar/runtime-auto.c](gcc/testsuite/gcc.dg/autopar/runtime-auto.c)
- [gcc/testsuite/gcc.dg/gimplefe-58.c](gcc/testsuite/gcc.dg/gimplefe-58.c)
- [gcc/testsuite/gcc.dg/gimplefe-59.c](gcc/testsuite/gcc.dg/gimplefe-59.c)
- [gcc/testsuite/gcc.dg/gimplefe-60.c](gcc/testsuite/gcc.dg/gimplefe-60.c)
- [gcc/testsuite/gcc.dg/gimplefe-61.c](gcc/testsuite/gcc.dg/gimplefe-61.c)
- [gcc/testsuite/gcc.dg/torture/bitint-100.c](gcc/testsuite/gcc.dg/torture/bitint-100.c)
- [gcc/testsuite/gcc.dg/torture/pr84830.c](gcc/testsuite/gcc.dg/torture/pr84830.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst.c](gcc/testsuite/gcc.target/powerpc/acmp-tst.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c](gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin.c)
- [gcc/testsuite/gcc.target/powerpc/future-3.c](gcc/testsuite/gcc.target/powerpc/future-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c)
- [gcc/testsuite/lib/g++-dg.exp](gcc/testsuite/lib/g++-dg.exp)
- [gcc/tree-core.h](gcc/tree-core.h)
- [gcc/tree-parloops.cc](gcc/tree-parloops.cc)
- [gcc/tree-pretty-print.cc](gcc/tree-pretty-print.cc)
- [gcc/tree.cc](gcc/tree.cc)
- [gcc/tree.h](gcc/tree.h)

</details>



## Purpose and Scope

This document details GCC's attribute, pragma, C++26 contracts, and language extension systems for the C and C++ frontends. These features permit developers to supply explicit semantic information to the compiler beyond standard syntax, covering:

- Function, variable, and type attributes influencing code generation, diagnostics, and optimization.
- GNU-style `__attribute__((...))` and standard C++11/C23 `[[...]]` attribute syntaxes.
- Compiler pragmas governing behavior at specific program locations.
- C++26 contract annotations and their lowering via `cp-gimplify.cc` and `contracts.cc`.
- Non-standard numeric types (e.g., `__int128`, fixed-point types, and complex extensions).
- Compile-time reflection infrastructure (`std::meta::info`, `REFLECT_EXPR`).

For middle-end GIMPLE lowering details, see the middle-end optimization documentation. Target-specific attributes are documented in the respective backend manuals.

Sources: [gcc/c-family/c-attribs.cc:1-19](), [gcc/cp/cp-gimplify.cc:1-48]()

---

## Attribute Syntax Systems

GCC processes two primary attribute syntaxes, which converge into a unified internal `TREE_LIST` representation.

### GNU Attribute Syntax
GNU attributes use double parentheses following `__attribute__`. The C parser processes these via `c_parser_attributes` [gcc/c/c-parser.cc:5382-5450](), while the C++ parser uses `cp_parser_gnu_attributes`.

### Standard Attribute Syntax
C++11 and C23 standardize double-bracket attributes `[[...]]`, parsed in C++ via `cp_parser_std_attribute_spec`.

**Attribute Syntax Processing Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        SRC["Source Attribute Annotation"]
    end

    subgraph "Code Entity Space"
        LEX["c_parser_attributes() / cp_parser_std_attribute_spec()"]
        TREE["tree TREE_LIST node"]
        DECL["decl_attributes()"]
        HANDLER["c_common_attribute_table handler"]
    end

    SRC --> LEX
    LEX --> TREE
    TREE --> DECL
    DECL --> HANDLER
```

Sources: [gcc/c/c-parser.cc:5382-5450](), [gcc/tree.cc:48-78]()

---

## Bounds Safety Attributes

GCC supports safety-oriented attributes that describe array bounds and pointer relationships.

### The `counted_by` Attribute
The `counted_by` attribute associates a flexible array member (FAM) with a scalar counter field. Validation is performed by `handle_counted_by_p` [gcc/c/c-typeck.cc:143-144](), and attribute application is driven by handlers in `gcc/c-family/c-attribs.cc`.

**Counted-By Processing Architecture**

```mermaid
graph LR
    subgraph "Natural Language Space"
        FAM["Flexible Array Member counted_by"]
    end

    subgraph "Code Entity Space"
        CHECK["handle_counted_by_p() in c-typeck.cc"]
        ATTR["TYPE_ATTRIBUTES / DECL_ATTRIBUTES"]
        OPT["__builtin_dynamic_object_size()"]
    end

    FAM -.-> CHECK
    CHECK --> ATTR
    ATTR --> OPT
```

Sources: [gcc/c/c-typeck.cc:140-145](), [gcc/c-family/c-attribs.cc:5500-5700]()

---

## C++26 Contracts and Lowering

C++26 contracts (`expect`, `ensure`, `assert`) introduce precondition, postcondition, and assertion checks into function signatures and block scopes. 

### Implementation and Lowering
Contract syntax and semantics are analyzed in the C++ frontend (`cp/contracts.cc`), which constructs specialized contract check expressions (e.g., via `build_contract_check`). During frontend tree transformation, `cp_genericize_r` [gcc/cp/cp-gimplify.cc:104-105]() lowers these contract constructs into standard GENERIC conditional control flow (`COND_EXPR`) and violation handlers. The resulting GENERIC trees are subsequently lowered to GIMPLE via `gimplify.cc`.

**Contract Lowering Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ANNOTATION["C++26 Contract Annotation (expect/ensure)"]
    end

    subgraph "Code Entity Space"
        BUILD["build_contract_check() in contracts.cc"]
        GENERICIZE["cp_genericize_r() in cp-gimplify.cc"]
        GIMPLIFY["gimplify_expr() in gimplify.cc"]
        GIMPLE_IR["GIMPLE SSA Control Flow"]
    end

    ANNOTATION -.-> BUILD
    BUILD --> GENERICIZE
    GENERICIZE --> GIMPLIFY
    GIMPLIFY --> GIMPLE_IR
```

Sources: [gcc/cp/cp-gimplify.cc:46-48](), [gcc/cp/contracts.cc:1-50](), [gcc/gimplify.cc:1-60]()

---

## C++ Reflection and Metafunctions

GCC includes experimental support for compile-time reflection, implementing `std::meta::info` and operators such as `^^`.

### Implementation Details
- **Initialization**: `init_reflection()` sets up the `std::meta` namespace and `meta_info_type_node` [gcc/cp/reflect.cc:59-81]().
- **Reflection Operator**: The `^^` operator creates a `REFLECT_EXPR` via `get_reflection()` [gcc/cp/reflect.cc:141-200]().
- **Metafunctions**: Query evaluation over reflection tokens is handled by constant expression evaluators.

**Reflection Entity Association**

```mermaid
graph TD
    subgraph "Natural Language Space"
        REF_OP["Reflection Operator ^^"]
        META_INFO["std::meta::info Type"]
    end

    subgraph "Code Entity Space"
        REF_EXPR["REFLECT_EXPR (tree_code)"]
        META_NODE["meta_info_type_node (tree)"]
        GET_REF["get_reflection()"]
        INIT_REF["init_reflection()"]
    end

    REF_OP -.-> GET_REF
    GET_REF --> REF_EXPR
    META_INFO -.-> INIT_REF
    INIT_REF --> META_NODE
```

Sources: [gcc/cp/reflect.cc:59-200]()

---

## Attribute Handler Implementation

Attributes are managed through lookup tables (`attribute_spec`) evaluated when processing declarations.

### Handler Registry
Attribute handlers inspect and modify `tree` nodes when `decl_attributes` [gcc/tree.cc:48-78]() executes.

| Handler Function | File | Role |
|------------------|------|------|
| `handle_init_priority_attribute` | [gcc/cp/tree.cc:47]() | Sets C++ constructor priority |
| `handle_abi_tag_attribute` | [gcc/cp/tree.cc:48]() | Attaches ABI tags for mangling |
| `handle_aligned_attribute` | [gcc/c-family/c-attribs.cc:1000]() | Enforces alignment constraints |

Sources: [gcc/cp/tree.cc:40-57](), [gcc/c-family/c-attribs.cc:1-100](), [gcc/tree.cc:48-78]()

---

## Language Extensions: Pragmas and Types

### Pragma Dispatching
Pragmas are registered and dispatched during parsing (e.g., `cp_parser_pragma` [gcc/cp/parser.cc:50000-51000]()). Handlers reside in `gcc/c-family/c-pragma.cc`.

### Extended Types
Non-standard scalar types like `__int128` are mapped during initialization [gcc/c/c-parser.cc:113-186]() to frontend type nodes.

Sources: [gcc/c/c-parser.cc:113-186](), [gcc/c-family/c-pragma.cc:1-50]()

---

