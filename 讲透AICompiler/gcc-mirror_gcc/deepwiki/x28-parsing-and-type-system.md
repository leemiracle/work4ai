<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Parsing and Type System · fetched 2026-11-17 -->

# Parsing and Type System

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

This page details the parsing and type system infrastructure for the C and C++ frontends in GCC. It covers the hand-written recursive descent parsers, the internal representation of types via the `tree` data structure, semantic processing of declarations, name lookup, and advanced type features such as compile-time reflection (`std::meta::info`) and constexpr support. This infrastructure translates source code into the Abstract Syntax Tree (AST) / GENERIC form before lowering to GIMPLE.

For template-specific processing, see [Template System](#3.1.2). For C++20 modules, see [Module System](#3.1.3). For compile-time evaluation and reflection, see [Constexpr Evaluation and Reflection](#3.1.4).

---

## Parser Architecture

Both C and C++ frontends utilize recursive descent parsers. While they share common `c-family` infrastructure for attributes and pragmas, their core parsing logic is separate to handle the distinct grammatical requirements of each language.

### Token Management and Lexing

The parsers consume tokens produced by `libcpp`. The C parser uses a simple look-ahead mechanism, while the C++ parser supports extensive look-ahead, tentative parsing, and token caching to disambiguate complex C++ constructs.

- **C Parser**: Uses `c_token` structures and maintains a small buffer in `c_parser` (`c_parser.tokens_buf`). [gcc/c/c-parser.cc:191-204]()
- **C++ Parser**: Uses `cp_token` and a `cp_lexer` which supports saving and restoring state for backtracking. [gcc/cp/parser.cc:56-110]()

**Token Data Flow**

```mermaid
graph "LexicalAnalysis" {
    LEX["_cpp_lex_direct"]
    MACRO["cpp_get_token"]
    CPARSER["c_parser_peek_token"]
    CPPLEXER["cp_lexer_peek_token"]
    CBUF["c_parser.tokens_buf[4]"]
    CPPBUF["cp_lexer.buffer"]

    LEX --> MACRO
    MACRO --> CPARSER
    MACRO --> CPPLEXER
    CPARSER --> CBUF
    CPPLEXER --> CPPBUF
}
```
Sources: [gcc/c/c-parser.cc:191-219](), [libcpp/lex.cc:1-100](), [gcc/cp/parser.cc:56-110]()

### C Parser Execution Flow

The C parser entry point is `c_parser_translation_unit`, which loops until the end of the file. It builds `tree` nodes directly as it parses, calling semantic routines in `c-decl.cc` and `c-typeck.cc`.

| Function | File | Purpose |
|:---|:---|:---|
| `c_parse_init` | [gcc/c/c-parser.cc:113-186]() | Initializes reserved words and RID codes. |
| `c_parser_translation_unit` | [gcc/c/c-parser.cc:1900-1950]() | Top-level loop for parsing a translation unit. |
| `c_parser_declaration_or_fndef` | [gcc/c/c-parser.cc:2000-2200]() | Distinguishes between declarations and function bodies. |
| `c_parser_declspecs` | [gcc/c/c-parser.cc:3000-3500]() | Parses type specifiers, qualifiers, and storage classes. |

Sources: [gcc/c/c-parser.cc:113-2200]()

---

## Tree Data Structures

The `tree` is the fundamental data structure in GCC, acting as a discriminated union for all high-level constructs.

### Tree Node Layout

All tree nodes share a `tree_base` header containing the `tree_code` and various flags. Specific node types (such as `tree_typed`, `tree_common`, `tree_decl_common`, or `tree_type_common`) extend this base.

**Tree Inheritance Hierarchy**

```mermaid
graph "TreeHierarchy" {
    T_BASE["tree_base"]
    T_TYPED["tree_typed"]
    T_COMMON["tree_common"]
    T_DECL["tree_decl_minimal"]
    T_TYPE["tree_type_common"]
    T_EXP["tree_exp"]
    T_DECL_COMMON["tree_decl_common"]
    T_TYPE_NON_COMMON["tree_type_non_common"]

    T_BASE --> T_TYPED
    T_TYPED --> T_COMMON
    T_COMMON --> T_DECL
    T_COMMON --> T_TYPE
    T_COMMON --> T_EXP
    T_DECL --> T_DECL_COMMON
    T_TYPE --> T_TYPE_NON_COMMON
}
```
Sources: [gcc/tree-core.h:1-2000](), [gcc/tree.h:1-250]()

### Memory Management (GGC)

Trees are allocated via the GCC Garbage Collector (GGC). The `tree.cc` file provides primitives for node construction and canonicalization.
- `make_node(code)`: Allocates a new node of a given code. [gcc/tree.cc:1000-1050]()
- `copy_node(node)`: Creates a shallow copy. [gcc/tree.cc:1200-1250]()
- `type_hash_table`: A cache used to ensure type canonicalization and merging. [gcc/tree.cc:177-178]()

Sources: [gcc/tree.cc:1-200]()

---

## Type System Implementation

Types are represented by tree nodes with the `tcc_type` class. The system distinguishes between "main variants" and qualified variants (e.g., `const int` is a variant of `int`).

### Core Type Nodes

Standard types are initialized globally in `c-common.cc` and shared across C-family languages. In C++, additional types such as `meta_info_type_node` are initialized for reflection and metaprogramming (`gcc/cp/reflect.cc`).

| Node Name | Language Equivalent | Definition Site |
|:---|:---|:---|
| `integer_type_node` | `int` | [gcc/c-family/c-common.cc:60-100]() |
| `void_type_node` | `void` | [gcc/c-family/c-common.cc:160-165]() |
| `ptr_type_node` | `void *` | [gcc/c-family/c-common.cc:123-125]() |
| `boolean_type_node` | `_Bool` / `bool` | [gcc/c-family/c-common.cc:80-83]() |
| `meta_info_type_node` | `std::meta::info` | [gcc/cp/reflect.cc:58-81]() |

Sources: [gcc/c-family/c-common.cc:60-165](), [gcc/cp/reflect.cc:58-81]()

### Type Composition and Comparison

Types are built recursively. For example, a `POINTER_TYPE` node's `TREE_TYPE` points to its target type. [gcc/tree.h:2220-2250]()

- **Compatibility**: In C, `comptypes` determines if two types are compatible according to ISO rules. [gcc/c/c-typeck.cc:1000-1100]()
- **Assignment**: `convert_for_assignment` handles implicit conversions and diagnostics for assignment operations. [gcc/c/c-typeck.cc:7000-7500]()
- **Null Pointers**: `null_pointer_constant_p` identifies integer 0, `(void*)0`, or `nullptr`. [gcc/c/c-typeck.cc:149-169]()
- **Literal Types**: `literal_type_p` checks if a type is valid for constexpr contexts in C++. [gcc/cp/constexpr.cc:70-88]()

**Type Variant Chain**

```mermaid
graph "TypeVariantChain" {
    INT["INTEGER_TYPE_int"]
    C_INT["INTEGER_TYPE_const_int"]
    V_INT["INTEGER_TYPE_volatile_int"]

    INT -->|"TYPE_NEXT_VARIANT"| C_INT
    C_INT -->|"TYPE_NEXT_VARIANT"| V_INT
    C_INT -->|"TYPE_MAIN_VARIANT"| INT
    V_INT -->|"TYPE_MAIN_VARIANT"| INT
}
```
Sources: [gcc/tree.h:3800-3900](), [gcc/c/c-decl.cc:5800-6000](), [gcc/cp/constexpr.cc:70-88]()

---

## Declaration Processing and Name Lookup

Declarations bridge source identifiers and semantic entities (variables, functions, types).

### Grokdeclarator

The function `grokdeclarator` is the central logic for turning a declarator and declaration specifiers into a `tree` node.

- **C Implementation**: `grokdeclarator` in `c-decl.cc`. [gcc/c/c-decl.cc:6500-7000]()
- **C++ Implementation**: `grokdeclarator` in `cp/decl.cc`. [gcc/cp/decl.cc:9000-14000]()

It handles contexts defined by `enum decl_context`: `NORMAL`, `FUNCDEF`, `PARM`, `FIELD`, `TYPENAME`. [gcc/c/c-decl.cc:69-75]()

### Scoping and Bindings

Names are managed via `c_binding` (C) or `cxx_binding` (C++) and namespace slots (`find_namespace_slot`, `create_local_binding`).

- **C Scopes**: Managed by a stack of `c_scope` structures. `pushdecl` adds a declaration to the current scope. [gcc/c/c-decl.cc:2800-3000]()
- **C++ Name Lookup**: Managed via `cp_binding_level` and binding vectors in `gcc/cp/name-lookup.cc`. [gcc/cp/name-lookup.cc:75-110]()

**Natural Language to Code Entity Mapping: Symbol Table Association**

```mermaid
graph "SymbolTableAssociation" {
    SRC["SourceDecl: static int my_var = 10;"]
    PARSER["c_parser_declaration"]
    GROK["grokdeclarator"]
    PUSH["pushdecl"]
    VAR_DECL["VAR_DECL_my_var"]
    BINDING["c_binding_or_cxx_binding"]

    SRC --> PARSER
    PARSER --> GROK
    GROK --> PUSH
    PUSH --> VAR_DECL
    PUSH --> BINDING
}
```
Sources: [gcc/c/c-parser.cc:2000-2100](), [gcc/c/c-decl.cc:2800-3200](), [gcc/cp/name-lookup.cc:75-110]()

---

## Reflection and Compile-Time Metaprogramming Types

With C++26 reflection support, the parser and type system handle meta-types and reflection expressions (`REFLECT_EXPR`).

- **Reflection Initialization**: `init_reflection` creates `meta_info_type_node` representing `std::meta::info`. [gcc/cp/reflect.cc:58-81]()
- **Reflection Construction**: `get_reflection` validates and builds `REFLECT_EXPR` nodes for types, declarations, and namespaces. [gcc/cp/reflect.cc:140-191]()

**Natural Language to Code Entity Mapping: Reflection Representation**

```mermaid
graph "ReflectionMapping" {
    EXPR["SourceExpr: ^^int"]
    FUNC["get_reflection"]
    NODE["REFLECT_EXPR"]
    TYPE["meta_info_type_node"]

    EXPR --> FUNC
    FUNC --> NODE
    NODE --> TYPE
}
```
Sources: [gcc/cp/reflect.cc:58-107](), [gcc/cp/reflect.cc:140-191]()

---

## Attributes and Extensions

GCC supports extensive attributes (`__attribute__((packed))`, `counted_by`) that modify type and declaration behavior.

- **Attribute Handling**: Processed in `c-family/c-attribs.cc`. [gcc/c-family/c-attribs.cc:1-100]()
- **Counted By**: The `counted_by` attribute for bounds-checked arrays is handled via `handle_counted_by_attribute`. [gcc/c-family/c-attribs.cc:109-110]()
- **Type Checking Extensions**: Attributes like `nonnull` or `access` are checked during function call type-checking in `c-typeck.cc`. [gcc/c/c-typeck.cc:53-54]()

Sources: [gcc/c-family/c-attribs.cc:1-200](), [gcc/c/c-typeck.cc:1-100]()

---

