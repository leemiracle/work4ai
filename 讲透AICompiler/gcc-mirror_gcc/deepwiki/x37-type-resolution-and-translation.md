<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Type Resolution and Translation · fetched 2026-11-17 -->

# Type Resolution and Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/fortran/check.cc](gcc/fortran/check.cc)
- [gcc/fortran/class.cc](gcc/fortran/class.cc)
- [gcc/fortran/decl.cc](gcc/fortran/decl.cc)
- [gcc/fortran/dependency.cc](gcc/fortran/dependency.cc)
- [gcc/fortran/dump-parse-tree.cc](gcc/fortran/dump-parse-tree.cc)
- [gcc/fortran/expr.cc](gcc/fortran/expr.cc)
- [gcc/fortran/frontend-passes.cc](gcc/fortran/frontend-passes.cc)
- [gcc/fortran/gfortran.h](gcc/fortran/gfortran.h)
- [gcc/fortran/gfortran.texi](gcc/fortran/gfortran.texi)
- [gcc/fortran/interface.cc](gcc/fortran/interface.cc)
- [gcc/fortran/intrinsic.cc](gcc/fortran/intrinsic.cc)
- [gcc/fortran/intrinsic.h](gcc/fortran/intrinsic.h)
- [gcc/fortran/intrinsic.texi](gcc/fortran/intrinsic.texi)
- [gcc/fortran/io.cc](gcc/fortran/io.cc)
- [gcc/fortran/iresolve.cc](gcc/fortran/iresolve.cc)
- [gcc/fortran/match.cc](gcc/fortran/match.cc)
- [gcc/fortran/module.cc](gcc/fortran/module.cc)
- [gcc/fortran/openmp.cc](gcc/fortran/openmp.cc)
- [gcc/fortran/parse.cc](gcc/fortran/parse.cc)
- [gcc/fortran/primary.cc](gcc/fortran/primary.cc)
- [gcc/fortran/resolve.cc](gcc/fortran/resolve.cc)
- [gcc/fortran/simplify.cc](gcc/fortran/simplify.cc)
- [gcc/fortran/st.cc](gcc/fortran/st.cc)
- [gcc/fortran/symbol.cc](gcc/fortran/symbol.cc)
- [gcc/fortran/target-memory.cc](gcc/fortran/target-memory.cc)
- [gcc/fortran/target-memory.h](gcc/fortran/target-memory.h)
- [gcc/fortran/trans-array.cc](gcc/fortran/trans-array.cc)
- [gcc/fortran/trans-array.h](gcc/fortran/trans-array.h)
- [gcc/fortran/trans-const.cc](gcc/fortran/trans-const.cc)
- [gcc/fortran/trans-const.h](gcc/fortran/trans-const.h)
- [gcc/fortran/trans-decl.cc](gcc/fortran/trans-decl.cc)
- [gcc/fortran/trans-descriptor.cc](gcc/fortran/trans-descriptor.cc)
- [gcc/fortran/trans-descriptor.h](gcc/fortran/trans-descriptor.h)
- [gcc/fortran/trans-expr.cc](gcc/fortran/trans-expr.cc)
- [gcc/fortran/trans-intrinsic.cc](gcc/fortran/trans-intrinsic.cc)
- [gcc/fortran/trans-openmp.cc](gcc/fortran/trans-openmp.cc)
- [gcc/fortran/trans-stmt.cc](gcc/fortran/trans-stmt.cc)
- [gcc/fortran/trans-types.cc](gcc/fortran/trans-types.cc)
- [gcc/fortran/trans-types.h](gcc/fortran/trans-types.h)
- [gcc/fortran/trans.cc](gcc/fortran/trans.cc)
- [gcc/fortran/trans.h](gcc/fortran/trans.h)
- [gcc/testsuite/gfortran.dg/associate_76.f90](gcc/testsuite/gfortran.dg/associate_76.f90)
- [gcc/testsuite/gfortran.dg/associate_77.f90](gcc/testsuite/gfortran.dg/associate_77.f90)
- [gcc/testsuite/gfortran.dg/associate_80.f90](gcc/testsuite/gfortran.dg/associate_80.f90)
- [gcc/testsuite/gfortran.dg/associate_90.f90](gcc/testsuite/gfortran.dg/associate_90.f90)
- [gcc/testsuite/gfortran.dg/block_18.f90](gcc/testsuite/gfortran.dg/block_18.f90)
- [gcc/testsuite/gfortran.dg/c_loc_test_22.f90](gcc/testsuite/gfortran.dg/c_loc_test_22.f90)
- [gcc/testsuite/gfortran.dg/class_array_24.f90](gcc/testsuite/gfortran.dg/class_array_24.f90)
- [gcc/testsuite/gfortran.dg/class_to_type_9.f90](gcc/testsuite/gfortran.dg/class_to_type_9.f90)
- [gcc/testsuite/gfortran.dg/coarray/cobounds_subobject_1.f90](gcc/testsuite/gfortran.dg/coarray/cobounds_subobject_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/num_images_team_1.f90](gcc/testsuite/gfortran.dg/coarray/num_images_team_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/num_images_team_2.f90](gcc/testsuite/gfortran.dg/coarray/num_images_team_2.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays.f90](gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays_2.f90](gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays_2.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_number_1.f90](gcc/testsuite/gfortran.dg/coarray/team_number_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_stat_1.f90](gcc/testsuite/gfortran.dg/coarray/team_stat_1.f90)
- [gcc/testsuite/gfortran.dg/coarray_52.f90](gcc/testsuite/gfortran.dg/coarray_52.f90)
- [gcc/testsuite/gfortran.dg/coarray_atomic_5.f90](gcc/testsuite/gfortran.dg/coarray_atomic_5.f90)
- [gcc/testsuite/gfortran.dg/coarray_team_kw_1.f90](gcc/testsuite/gfortran.dg/coarray_team_kw_1.f90)
- [gcc/testsuite/gfortran.dg/coarray_team_std_1.f90](gcc/testsuite/gfortran.dg/coarray_team_std_1.f90)
- [gcc/testsuite/gfortran.dg/contiguous_18.f90](gcc/testsuite/gfortran.dg/contiguous_18.f90)
- [gcc/testsuite/gfortran.dg/defined_assignment_13.f90](gcc/testsuite/gfortran.dg/defined_assignment_13.f90)
- [gcc/testsuite/gfortran.dg/do_concurrent_typespec_1.f90](gcc/testsuite/gfortran.dg/do_concurrent_typespec_1.f90)
- [gcc/testsuite/gfortran.dg/finalize_61.f90](gcc/testsuite/gfortran.dg/finalize_61.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-1.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-1.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-2.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-2.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-3.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-3.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-4.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-4.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-5.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-5.f90)
- [gcc/testsuite/gfortran.dg/gomp/target-span-1.f90](gcc/testsuite/gfortran.dg/gomp/target-span-1.f90)
- [gcc/testsuite/gfortran.dg/gomp/underscore_directives-2.f90](gcc/testsuite/gfortran.dg/gomp/underscore_directives-2.f90)
- [gcc/testsuite/gfortran.dg/gomp/underscore_directives.f90](gcc/testsuite/gfortran.dg/gomp/underscore_directives.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_27.f90](gcc/testsuite/gfortran.dg/inline_matmul_27.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_28.f90](gcc/testsuite/gfortran.dg/inline_matmul_28.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_29.f90](gcc/testsuite/gfortran.dg/inline_matmul_29.f90)
- [gcc/testsuite/gfortran.dg/interface_abstract_6.f90](gcc/testsuite/gfortran.dg/interface_abstract_6.f90)
- [gcc/testsuite/gfortran.dg/lto/pr126170_0.f90](gcc/testsuite/gfortran.dg/lto/pr126170_0.f90)
- [gcc/testsuite/gfortran.dg/lto/pr126170_1.f90](gcc/testsuite/gfortran.dg/lto/pr126170_1.f90)
- [gcc/testsuite/gfortran.dg/optional_class_2.f90](gcc/testsuite/gfortran.dg/optional_class_2.f90)
- [gcc/testsuite/gfortran.dg/pdt_77.f03](gcc/testsuite/gfortran.dg/pdt_77.f03)
- [gcc/testsuite/gfortran.dg/pdt_93.f90](gcc/testsuite/gfortran.dg/pdt_93.f90)
- [gcc/testsuite/gfortran.dg/pdt_96.f03](gcc/testsuite/gfortran.dg/pdt_96.f03)
- [gcc/testsuite/gfortran.dg/pointer_assign_17.f90](gcc/testsuite/gfortran.dg/pointer_assign_17.f90)
- [gcc/testsuite/gfortran.dg/pr101399_1.f90](gcc/testsuite/gfortran.dg/pr101399_1.f90)
- [gcc/testsuite/gfortran.dg/pr101399_2.f90](gcc/testsuite/gfortran.dg/pr101399_2.f90)
- [gcc/testsuite/gfortran.dg/pr109788.f90](gcc/testsuite/gfortran.dg/pr109788.f90)
- [gcc/testsuite/gfortran.dg/pr124739.f90](gcc/testsuite/gfortran.dg/pr124739.f90)
- [gcc/testsuite/gfortran.dg/pr125391.f90](gcc/testsuite/gfortran.dg/pr125391.f90)
- [gcc/testsuite/gfortran.dg/pr126210.f90](gcc/testsuite/gfortran.dg/pr126210.f90)
- [gcc/testsuite/gfortran.dg/pr126234.f90](gcc/testsuite/gfortran.dg/pr126234.f90)
- [gcc/testsuite/gfortran.dg/pr126303.f](gcc/testsuite/gfortran.dg/pr126303.f)
- [gcc/testsuite/gfortran.dg/pr126909.f90](gcc/testsuite/gfortran.dg/pr126909.f90)
- [gcc/testsuite/gfortran.dg/pr127683.f90](gcc/testsuite/gfortran.dg/pr127683.f90)
- [gcc/testsuite/gfortran.dg/pr80012.f90](gcc/testsuite/gfortran.dg/pr80012.f90)
- [gcc/testsuite/gfortran.dg/pr94978.f90](gcc/testsuite/gfortran.dg/pr94978.f90)
- [gcc/testsuite/gfortran.dg/pr95338.f90](gcc/testsuite/gfortran.dg/pr95338.f90)
- [gcc/testsuite/gfortran.dg/protected_8.f90](gcc/testsuite/gfortran.dg/protected_8.f90)
- [gcc/testsuite/gfortran.dg/select_type_52.f90](gcc/testsuite/gfortran.dg/select_type_52.f90)
- [gcc/testsuite/gfortran.dg/select_type_53.f90](gcc/testsuite/gfortran.dg/select_type_53.f90)
- [gcc/testsuite/gfortran.dg/simd-builtins-9.f90](gcc/testsuite/gfortran.dg/simd-builtins-9.f90)
- [gcc/testsuite/gfortran.dg/simd-builtins-9.h](gcc/testsuite/gfortran.dg/simd-builtins-9.h)
- [gcc/testsuite/gfortran.dg/stop_function_code_1.f90](gcc/testsuite/gfortran.dg/stop_function_code_1.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_repack_1.f90](gcc/testsuite/gfortran.dg/target_dummy_repack_1.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_span_1.f90](gcc/testsuite/gfortran.dg/target_dummy_span_1.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_span_2.f90](gcc/testsuite/gfortran.dg/target_dummy_span_2.f90)
- [gcc/testsuite/gfortran.dg/team_form_3.f90](gcc/testsuite/gfortran.dg/team_form_3.f90)
- [gcc/testsuite/gfortran.dg/transfer_array_subref_2.f90](gcc/testsuite/gfortran.dg/transfer_array_subref_2.f90)
- [gcc/testsuite/gfortran.dg/volatile_15.f90](gcc/testsuite/gfortran.dg/volatile_15.f90)
- [gcc/testsuite/gfortran.dg/warn_unused_but_set_error_1.f90](gcc/testsuite/gfortran.dg/warn_unused_but_set_error_1.f90)
- [gcc/testsuite/gfortran.dg/warn_unused_intent_out_2.f90](gcc/testsuite/gfortran.dg/warn_unused_intent_out_2.f90)
- [libgfortran/caf/caf_error.c](libgfortran/caf/caf_error.c)
- [libgfortran/caf/caf_error.h](libgfortran/caf/caf_error.h)
- [libgfortran/caf/libcaf.h](libgfortran/caf/libcaf.h)
- [libgfortran/caf/mpi.c](libgfortran/caf/mpi.c)
- [libgfortran/caf/shmem/alloc.h](libgfortran/caf/shmem/alloc.h)
- [libgfortran/caf/single.c](libgfortran/caf/single.c)
- [libgfortran/intrinsics/args.c](libgfortran/intrinsics/args.c)
- [libgfortran/intrinsics/chmod.c](libgfortran/intrinsics/chmod.c)

</details>



## Purpose and Scope

This page describes the type resolution and translation phases of the GNU Fortran (`gfortran`) compiler frontend. Type resolution validates and determines the types, attributes, and properties of all entities in a Fortran program, while translation converts the resolved Fortran representation into GIMPLE intermediate representation via the `trans-*.cc` subsystem. This serves as the critical bridge between the Fortran parser and GCC's middle-end optimization pipeline.

For information about array-specific handling including array descriptors and scalarization, see [3.3.2](). For parameterized derived types (PDTs) and coarray support, see [3.3.3]().

Sources: [gcc/fortran/resolve.cc:1-20](), [gcc/fortran/trans-expr.cc:1-25]()

## Overview of Resolution and Translation

The Fortran frontend operates in two distinct phases after parsing:

1.  **Resolution Phase (`resolve.cc`)**: Semantic analysis that validates types, resolves symbols, checks array specifications, and verifies procedure interfaces [gcc/fortran/resolve.cc:1-20]().
2.  **Translation Phase (`trans-*.cc`)**: Code generation that converts the resolved Fortran abstract syntax tree (`gfc_code`, `gfc_expr`) into GENERIC/GIMPLE trees using backend infrastructure [gcc/fortran/trans-expr.cc:22]().

```mermaid
graph TB
    PARSE["Parse Tree gfc_code / gfc_expr"] --> RESOLVE["Resolution Phase resolve.cc"]
    RESOLVE --> TRANS["Translation Phase trans-*.cc"]
    TRANS --> GIMPLE["GIMPLE IR"]
    
    subgraph "Resolution Stages"
        RESOLVE --> R1["Symbol Resolution resolve_symbol()"]
        RESOLVE --> R2["Type Checking resolve_typespec_used()"]
        RESOLVE --> R3["Array Specs gfc_resolve_array_spec()"]
        RESOLVE --> R4["Procedure Interfaces resolve_procedure_interface()"]
    end
    
    subgraph "Translation Stages"
        TRANS --> T1["Expressions gfc_conv_expr()"]
        TRANS --> T2["Statements gfc_trans_code()"]
        TRANS --> T3["Declarations gfc_get_symbol_decl()"]
    end
```
Sources: [gcc/fortran/resolve.cc:1-204](), [gcc/fortran/trans-expr.cc:22-50]()

## Key Data Structures

### Symbol, Type, and Expression Structures

The resolution and translation phases operate on several fundamental data structures defined in `gfortran.h`:

| Structure | Purpose | Key Fields |
| :--- | :--- | :--- |
| `gfc_symbol` | Represents named entities (variables, functions, types) | `name`, `ts` (typespec), `attr` (attributes), `as` (array spec), `ns` (namespace) [gcc/fortran/gfortran.h:1-215]() |
| `gfc_typespec` | Type specification | `type` (BT_INTEGER, BT_REAL, etc.), `kind`, `u.derived` (for derived types) [gcc/fortran/gfortran.h:1-215]() |
| `gfc_expr` | Expression node | `expr_type` (EXPR_VARIABLE, EXPR_OP, etc.), `ts`, `value`, `symtree`, `ref` [gcc/fortran/gfortran.h:178-192]() |
| `gfc_namespace` | Namespace/scope | `proc_name`, `parent`, `sym_root`, `data`, `code` [gcc/fortran/symbol.cc:100-110]() |
| `gfc_se` | Scalarizer evaluator context for expression translation | `expr`, `pre`, `post`, `ss`, `string_length` [gcc/fortran/trans-expr.cc:88-113]() |

```mermaid
graph LR
    subgraph "Code Entity Space"
        SYM["struct gfc_symbol"] --> TS["struct gfc_typespec"]
        SYM --> AS["struct gfc_array_spec"]
        EXPR["struct gfc_expr"] --> TSE["struct gfc_typespec"]
        SE["struct gfc_se"] --> STMTBLOCK["struct stmtblock_t pre / post"]
    end
```
Sources: [gcc/fortran/gfortran.h:178-192](), [gcc/fortran/symbol.cc:100-110](), [gcc/fortran/trans-expr.cc:88-113]()

## The Resolution Phase

### Entry Point and Orchestration

Resolution begins with namespace-level traversal, validating symbols, formal argument lists, typespecs, and statement execution trees.

**Key Resolution Functions:**
*   `resolve_symbol()`: Validates individual symbol attributes, types, and array specifications [gcc/fortran/resolve.cc:204]()
*   `resolve_typespec_used()`: Ensures typespec validity (e.g. non-abstract types) [gcc/fortran/resolve.cc:134-153]()
*   `resolve_procedure_interface()`: Resolves procedure interface bindings and checks signature compliance [gcc/fortran/resolve.cc:209-278]()

```mermaid
graph TB
    START["gfc_resolve(gfc_namespace* ns)"] --> TYPES["resolve_types(ns)"]
    TYPES --> SYM["resolve_symbol(gfc_symbol* sym)"]
    SYM --> TSCHECK["resolve_typespec_used(gfc_typespec* ts, locus* where, const char* name)"]
    SYM --> IFACECHECK["resolve_procedure_interface(gfc_symbol* sym)"]
    IFACECHECK --> PROCINT["check_proc_interface(gfc_symbol* ifc, locus* where)"]
```
Sources: [gcc/fortran/resolve.cc:134-278]()

### Procedure Interfaces and Intrinsics

Procedure interfaces are validated to ensure that dummy procedures, statement functions, and explicit interfaces adhere to Fortran standard requirements [gcc/fortran/resolve.cc:157-201](). Intrinsics are resolved via `gfc_resolve_intrinsic()` and mapped during translation to built-ins or library functions (`gfc_intrinsic_map`) [gcc/fortran/trans-intrinsic.cc:50-133]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CHK["check_proc_interface(gfc_symbol* ifc, locus* where)"] --> ISINT["gfc_is_intrinsic(ifc, ...)"]
        ISINT --> RESINT["gfc_resolve_intrinsic(gfc_symbol* sym, locus* where)"]
        RESINT --> MAP["gfc_intrinsic_map[] in trans-intrinsic.cc"]
    end
```
Sources: [gcc/fortran/resolve.cc:157-201](), [gcc/fortran/trans-intrinsic.cc:50-133]()

## The Translation Phase (`trans-*.cc`)

### Translation Architecture and Modules

The translation phase transforms the resolved parse tree into GENERIC and GIMPLE trees using several specialized translation units:

| File | Subsystem Role |
| :--- | :--- |
| `gcc/fortran/trans-expr.cc` | Translates expressions (`gfc_expr` to `tree`), handles scalar-to-descriptor conversion and class objects [gcc/fortran/trans-expr.cc:1-50]() |
| `gcc/fortran/trans-stmt.cc` | Translates control flow statements, assignments, and loops [gcc/fortran/trans-stmt.cc:1-46]() |
| `gcc/fortran/trans-decl.cc` | Sets up backend function declarations, variables, and runtime library function decls (`gfor_fndecl_*`) [gcc/fortran/trans-decl.cc:1-131]() |
| `gcc/fortran/trans-array.cc` | Implements array operations, allocation, and the scalarizer (`gfc_ss`, `gfc_loopinfo`) [gcc/fortran/trans-array.cc:1-76]() |
| `gcc/fortran/trans-descriptor.cc` | Low-level array descriptor field accessors (`data`, `offset`, `dtype`, `span`, `dim`) [gcc/fortran/trans-descriptor.cc:33-70]() |
| `gcc/fortran/trans-intrinsic.cc` | Maps Fortran intrinsics to GCC built-ins or `libgfortran` runtime calls [gcc/fortran/trans-intrinsic.cc:48-133]() |

```mermaid
graph TB
    subgraph "Code Entity Space"
        GEN["gfc_generate_function_code(gfc_namespace* ns)"] --> DECL["gfc_trans_deferred_vars()"]
        GEN --> CODE["gfc_trans_code(gfc_code* code)"]
        CODE --> EXPR["gfc_conv_expr(gfc_se* se, gfc_expr* expr)"]
        EXPR --> VAR["gfc_conv_variable()"]
        EXPR --> ARR["gfc_conv_array_parameter()"]
    end
```
Sources: [gcc/fortran/trans-expr.cc:1-113](), [gcc/fortran/trans-array.cc:1-76](), [gcc/fortran/trans-descriptor.cc:33-70]()

### Array Descriptors and Class Object Lowering

Array descriptors are accessed strictly via helper routines in `trans-descriptor.cc` to encapsulate layout details [gcc/fortran/trans-descriptor.cc:33-50](). Polymorphic `CLASS` objects are lowered into record types containing `_data`, `_vptr`, and `_len` fields [gcc/fortran/trans-expr.cc:180-231]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        DESC["gfc_get_descriptor_field(tree desc, unsigned field_idx)"] --> DATA["conv_descriptor_data(tree desc)"]
        DESC --> OFF["conv_descriptor_offset(tree desc)"]
        DESC --> DTYPE["conv_descriptor_dtype(tree desc)"]
        CLASS["gfc_class_data_get(tree decl)"] --> COMP["COMPONENT_REF _data"]
    end
```
Sources: [gcc/fortran/trans-descriptor.cc:72-105](), [gcc/fortran/trans-expr.cc:214-225]()

---

