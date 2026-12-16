<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Constexpr Evaluation and Reflection · fetched 2026-11-17 -->

# Constexpr Evaluation and Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/cp/call.cc](gcc/cp/call.cc)
- [gcc/cp/class.cc](gcc/cp/class.cc)
- [gcc/cp/constexpr.cc](gcc/cp/constexpr.cc)
- [gcc/cp/constraint.cc](gcc/cp/constraint.cc)
- [gcc/cp/cp-gimplify.cc](gcc/cp/cp-gimplify.cc)
- [gcc/cp/cp-trait.def](gcc/cp/cp-trait.def)
- [gcc/cp/cp-tree.def](gcc/cp/cp-tree.def)
- [gcc/cp/cp-tree.h](gcc/cp/cp-tree.h)
- [gcc/cp/cxx-pretty-print.cc](gcc/cp/cxx-pretty-print.cc)
- [gcc/cp/decl.cc](gcc/cp/decl.cc)
- [gcc/cp/decl2.cc](gcc/cp/decl2.cc)
- [gcc/cp/metafns.gperf](gcc/cp/metafns.gperf)
- [gcc/cp/metafns.h](gcc/cp/metafns.h)
- [gcc/cp/method.cc](gcc/cp/method.cc)
- [gcc/cp/module.cc](gcc/cp/module.cc)
- [gcc/cp/name-lookup.cc](gcc/cp/name-lookup.cc)
- [gcc/cp/name-lookup.h](gcc/cp/name-lookup.h)
- [gcc/cp/parser.cc](gcc/cp/parser.cc)
- [gcc/cp/pt.cc](gcc/cp/pt.cc)
- [gcc/cp/reflect.cc](gcc/cp/reflect.cc)
- [gcc/cp/semantics.cc](gcc/cp/semantics.cc)
- [gcc/cp/tree.cc](gcc/cp/tree.cc)
- [gcc/cp/typeck2.cc](gcc/cp/typeck2.cc)
- [gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C](gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C)
- [gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C](gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C)
- [gcc/testsuite/g++.dg/cpp0x/initlist134.C](gcc/testsuite/g++.dg/cpp0x/initlist134.C)
- [gcc/testsuite/g++.dg/cpp0x/nsdmi-template27.C](gcc/testsuite/g++.dg/cpp0x/nsdmi-template27.C)
- [gcc/testsuite/g++.dg/cpp0x/pr123692.C](gcc/testsuite/g++.dg/cpp0x/pr123692.C)
- [gcc/testsuite/g++.dg/cpp0x/ref-qual5.C](gcc/testsuite/g++.dg/cpp0x/ref-qual5.C)
- [gcc/testsuite/g++.dg/cpp1y/defaulted1.C](gcc/testsuite/g++.dg/cpp1y/defaulted1.C)
- [gcc/testsuite/g++.dg/cpp1y/defaulted2.C](gcc/testsuite/g++.dg/cpp1y/defaulted2.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime13.C](gcc/testsuite/g++.dg/cpp26/within-lifetime13.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime14.C](gcc/testsuite/g++.dg/cpp26/within-lifetime14.C)
- [gcc/testsuite/g++.dg/cpp2a/explicit21.C](gcc/testsuite/g++.dg/cpp2a/explicit21.C)
- [gcc/testsuite/g++.dg/cpp2a/is-constant-evaluated16.C](gcc/testsuite/g++.dg/cpp2a/is-constant-evaluated16.C)
- [gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor1.C](gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor1.C)
- [gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor2.C](gcc/testsuite/g++.dg/ext/gnu-inline-inh-ctor2.C)
- [gcc/testsuite/g++.dg/ext/is_constructible9.C](gcc/testsuite/g++.dg/ext/is_constructible9.C)
- [gcc/testsuite/g++.dg/ext/is_destructible3.C](gcc/testsuite/g++.dg/ext/is_destructible3.C)
- [gcc/testsuite/g++.dg/lookup/builtin4.C](gcc/testsuite/g++.dg/lookup/builtin4.C)
- [gcc/testsuite/g++.dg/lookup/hidden-class10.C](gcc/testsuite/g++.dg/lookup/hidden-class10.C)
- [gcc/testsuite/g++.dg/modules/consteval-1_a.C](gcc/testsuite/g++.dg/modules/consteval-1_a.C)
- [gcc/testsuite/g++.dg/modules/consteval-1_b.C](gcc/testsuite/g++.dg/modules/consteval-1_b.C)
- [gcc/testsuite/g++.dg/modules/tpl-friend-22.C](gcc/testsuite/g++.dg/modules/tpl-friend-22.C)
- [gcc/testsuite/g++.dg/opt/is_constant_evaluated3a.C](gcc/testsuite/g++.dg/opt/is_constant_evaluated3a.C)
- [gcc/testsuite/g++.dg/opt/is_constant_evaluated3b.C](gcc/testsuite/g++.dg/opt/is_constant_evaluated3b.C)
- [gcc/testsuite/g++.dg/reflect/cwg3153-2.C](gcc/testsuite/g++.dg/reflect/cwg3153-2.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec7.C](gcc/testsuite/g++.dg/reflect/data_member_spec7.C)
- [gcc/testsuite/g++.dg/reflect/eh1.C](gcc/testsuite/g++.dg/reflect/eh1.C)
- [gcc/testsuite/g++.dg/reflect/eh2.C](gcc/testsuite/g++.dg/reflect/eh2.C)
- [gcc/testsuite/g++.dg/reflect/members_of15.C](gcc/testsuite/g++.dg/reflect/members_of15.C)
- [gcc/testsuite/g++.dg/reflect/members_of8.C](gcc/testsuite/g++.dg/reflect/members_of8.C)
- [gcc/testsuite/g++.dg/reflect/ns12.C](gcc/testsuite/g++.dg/reflect/ns12.C)
- [gcc/testsuite/g++.dg/template/friend88.C](gcc/testsuite/g++.dg/template/friend88.C)
- [gcc/testsuite/g++.dg/torture/constexpr-array-string.C](gcc/testsuite/g++.dg/torture/constexpr-array-string.C)
- [gcc/testsuite/g++.dg/warn/Walloc-size-2.C](gcc/testsuite/g++.dg/warn/Walloc-size-2.C)
- [gcc/testsuite/g++.dg/warn/Wformat-truncation-nonstring.C](gcc/testsuite/g++.dg/warn/Wformat-truncation-nonstring.C)
- [gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C](gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C)
- [libstdc++-v3/include/std/meta](libstdc++-v3/include/std/meta)

</details>



## Purpose and Scope

This page describes the C++ frontend's constant expression evaluation system (`gcc/cp/constexpr.cc`) and the C++26 reflection subsystem (`gcc/cp/reflect.cc`), which perform compile-time computation of expressions marked `constexpr`, template arguments, and reflection meta-programming constructs (`std::meta::info`, `REFLECT_EXPR`, and associated metafunctions). The evaluator interprets C++ code at compile time, producing compile-time constant values without generating runtime code.

For template processing that triggers constant evaluation during instantiation, see [Template Processing System](3.1.2) [gcc/cp/pt.cc:1-185](). For module-related constant evaluation considerations, see [Module System](3.1.3) [gcc/cp/module.cc:1-136]().

Sources: [gcc/cp/constexpr.cc:1-51](), [gcc/cp/reflect.cc:1-107]()

## Overview

Constant evaluation in GCC's C++ frontend enables compile-time execution of C++ code and reflection metadata generation. This includes:

- **`constexpr` variables**: Variables whose initializers must be computed at compile time.
- **`constexpr` functions**: Functions callable during constant evaluation.
- **Template arguments**: Non-type template parameters requiring constant values.
- **C++26 Reflection**: Processing expressions wrapped in `REFLECT_EXPR`, operating on `std::meta::info` handles, and evaluating compile-time metafunctions.
- **Literal types**: Validation that types used in constant expressions satisfy `literal_type_p` [gcc/cp/constexpr.cc:70-88]().

Sources: [gcc/cp/constexpr.cc:60-143](), [gcc/cp/reflect.cc:58-191]()

## Architecture Overview

The system bridges high-level C++ constant requirements and reflection queries with the internal tree-based interpreter.

### Logic to Entity Mapping: Entry Points

Title: "Constexpr and Reflection Entry Points to Code Entities"
```mermaid
graph TB
    subgraph "Logic Space"
        L1["Try optional evaluation"]
        L2["Force mandatory constant"]
        L3["Template expression folding"]
        L4["Reflection extraction"]
    end

    subgraph "Code Entity Space"
        E1["maybe_constant_value()"]
        E2["cxx_constant_value()"]
        E3["fold_non_dependent_expr()"]
        E4["get_reflection()"]
        E5["cxx_eval_constant_expression()"]
    end

    L1 -.-> E1
    L2 -.-> E2
    L3 -.-> E3
    L4 -.-> E4
    E1 --> E5
    E2 --> E5
    E3 --> E5
    E4 --> E5
```
Sources: [gcc/cp/constexpr.cc:6000-8000](), [gcc/cp/reflect.cc:140-191]()

### Detailed Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        maybe_constant_value["maybe_constant_value()<br/>Try evaluation"]
        cxx_constant_value["cxx_constant_value()<br/>Require constant"]
        get_reflection["get_reflection()<br/>Build REFLECT_EXPR"]
    end
    
    subgraph "Core Evaluation"
        cxx_eval_constant_expression["cxx_eval_constant_expression()<br/>Main dispatcher"]
        cxx_eval_call_expression["cxx_eval_call_expression()<br/>Function calls"]
        eval_reflect_constant["eval_reflect_constant()<br/>Reflection evaluation"]
    end
    
    subgraph "Context Management"
        constexpr_ctx["constexpr_ctx<br/>Evaluation context"]
        constexpr_global_ctx["constexpr_global_ctx<br/>Global state"]
        call_stack["call_stack<br/>Call depth tracking"]
    end
    
    maybe_constant_value --> cxx_eval_constant_expression
    cxx_constant_value --> cxx_eval_constant_expression
    get_reflection --> cxx_eval_constant_expression
    
    cxx_eval_constant_expression --> cxx_eval_call_expression
    cxx_eval_constant_expression --> eval_reflect_constant
    
    cxx_eval_constant_expression --> constexpr_ctx
    constexpr_ctx --> constexpr_global_ctx
    constexpr_ctx --> call_stack
```

Sources: [gcc/cp/constexpr.cc:1-8000](), [gcc/cp/reflect.cc:38-191]()

## Key Data Structures

### Evaluation Context (`constexpr_ctx`)

The `constexpr_ctx` structure tracks the state of an ongoing constant evaluation, maintaining variable bindings, recursion depth, and execution flags (`quiet`, `strict`, `manifestly_const_eval`).

Sources: [gcc/cp/constexpr.cc:1100-1300]()

### Function Definitions (`constexpr_fundef`)

Constexpr function definitions are cached in a global hash table `constexpr_fundef_table` for efficient retrieval during evaluation via `retrieve_constexpr_fundef`.

Sources: [gcc/cp/constexpr.cc:184-224]()

### Reflection Types (`std::meta::info` and `REFLECT_EXPR`)

Initialized during frontend startup in `init_reflection()`, `meta_info_type_node` represents the scalar type `std::meta::info` [gcc/cp/reflect.cc:58-81](). Reflected entities are wrapped in `REFLECT_EXPR` nodes carrying a specific `reflect_kind` [gcc/cp/reflect.cc:98-107]().

Sources: [gcc/cp/reflect.cc:58-107]()

## Evaluation Process

### Main Evaluation Dispatcher

The `cxx_eval_constant_expression` function dispatches to specialized handlers based on expression tree code.

| Tree Code | Evaluator Function | Description |
|-----------|--------------------|-------------|
| `CALL_EXPR` | `cxx_eval_call_expression` | Evaluates function calls and caches results. |
| `VAR_DECL` | `cxx_eval_constant_expression` | Performs lookup in `ctx->values`. |
| `REFLECT_EXPR` | `eval_reflect_constant` | Evaluates C++26 reflection operators (`^^`). |

Sources: [gcc/cp/constexpr.cc:6000-7500](), [gcc/cp/reflect.cc:38-45]()

## C++26 Reflection Subsystem

The reflection subsystem supports compile-time reflection queries and metafunction evaluation.

### Logic to Entity Mapping: Reflection Pipeline

Title: "Reflection Subsystem Pipeline and Code Entities"
```mermaid
graph TB
    subgraph "Logic Space"
        L1["Initialize meta types"]
        L2["Create reflection handle"]
        L3["Resolve reflected decl type"]
        L4["Evaluate reflection constant"]
    end

    subgraph "Code Entity Space"
        E1["init_reflection()"]
        E2["get_reflection_raw()"]
        E3["resolve_type_of_reflected_decl()"]
        E4["eval_reflect_constant()"]
    end

    L1 --> E1
    L2 --> E2
    L3 --> E3
    L4 --> E4
```
Sources: [gcc/cp/reflect.cc:58-94](), [gcc/cp/reflect.cc:38-39]()

### Reflection Implementation Details

- **Initialization**: `init_reflection()` sets up `meta_info_type_node` as a scalar pointer-sized type and constructs the `std::meta` namespace [gcc/cp/reflect.cc:58-81]().
- **Raw Reflection**: `get_reflection_raw()` builds a `REFLECT_EXPR` with `meta_info_type_node` as its type [gcc/cp/reflect.cc:98-107]().
- **Validation**: `get_reflection()` validates that the operand of `^^` is a valid entity (rejecting pack index expressions, non-type template parameters, init-captures, and local entities separated by an intervening lambda scope) [gcc/cp/reflect.cc:140-191]().
- **Metafunctions**: Specialized helper functions (`eval_is_function_type`, `eval_is_object_type`, `eval_reflect_constant_array`, `eval_reflect_function`) process reflection metadata during constant evaluation [gcc/cp/reflect.cc:35-45]().

Sources: [gcc/cp/reflect.cc:58-191]()

## Validation and Diagnostics

### Constant Expression Validity

The `potential_constant_expression_1` function checks validity without attempting evaluation. Non-literal types [gcc/cp/constexpr.cc:70-88](), uninitialized variables, and invalid pointer casts are rejected.

### Error Reporting

The `constexpr_error` function issues diagnostics for invalid constexpr constructs, respecting `-Winvalid-constexpr` and the active C++ dialect [gcc/cp/constexpr.cc:154-182]().

Sources: [gcc/cp/constexpr.cc:70-182]()

## Integration with Template System

Constant evaluation integrates with template instantiation and substitution. `local_specialization_stack` manages local variable mappings during template substitution in `gcc/cp/pt.cc` [gcc/cp/pt.cc:90-108]().

Sources: [gcc/cp/pt.cc:90-108](), [gcc/cp/constexpr.cc:60-67]()

---

