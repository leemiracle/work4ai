<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Parameterized Derived Types and Coarrays · fetched 2026-11-17 -->

# Parameterized Derived Types and Coarrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/fortran/check.cc](gcc/fortran/check.cc)
- [gcc/fortran/class.cc](gcc/fortran/class.cc)
- [gcc/fortran/decl.cc](gcc/fortran/decl.cc)
- [gcc/fortran/dump-parse-tree.cc](gcc/fortran/dump-parse-tree.cc)
- [gcc/fortran/expr.cc](gcc/fortran/expr.cc)
- [gcc/fortran/frontend-passes.cc](gcc/fortran/frontend-passes.cc)
- [gcc/fortran/gfortran.h](gcc/fortran/gfortran.h)
- [gcc/fortran/match.cc](gcc/fortran/match.cc)
- [gcc/fortran/module.cc](gcc/fortran/module.cc)
- [gcc/fortran/openmp.cc](gcc/fortran/openmp.cc)
- [gcc/fortran/parse.cc](gcc/fortran/parse.cc)
- [gcc/fortran/primary.cc](gcc/fortran/primary.cc)
- [gcc/fortran/resolve.cc](gcc/fortran/resolve.cc)
- [gcc/fortran/st.cc](gcc/fortran/st.cc)
- [gcc/fortran/symbol.cc](gcc/fortran/symbol.cc)
- [gcc/fortran/trans-openmp.cc](gcc/fortran/trans-openmp.cc)
- [gcc/testsuite/gfortran.dg/associate_76.f90](gcc/testsuite/gfortran.dg/associate_76.f90)
- [gcc/testsuite/gfortran.dg/associate_77.f90](gcc/testsuite/gfortran.dg/associate_77.f90)
- [gcc/testsuite/gfortran.dg/associate_80.f90](gcc/testsuite/gfortran.dg/associate_80.f90)
- [gcc/testsuite/gfortran.dg/associate_90.f90](gcc/testsuite/gfortran.dg/associate_90.f90)
- [gcc/testsuite/gfortran.dg/class_array_24.f90](gcc/testsuite/gfortran.dg/class_array_24.f90)
- [gcc/testsuite/gfortran.dg/coarray/collective_stopped_1.f90](gcc/testsuite/gfortran.dg/coarray/collective_stopped_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/collective_stopped_2.f90](gcc/testsuite/gfortran.dg/coarray/collective_stopped_2.f90)
- [gcc/testsuite/gfortran.dg/coarray/error_stop_1.f90](gcc/testsuite/gfortran.dg/coarray/error_stop_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/num_images_stopped_1.f90](gcc/testsuite/gfortran.dg/coarray/num_images_stopped_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/signal_sync_1.f90](gcc/testsuite/gfortran.dg/coarray/signal_sync_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/signal_team_1.f90](gcc/testsuite/gfortran.dg/coarray/signal_team_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/stop_end_team_1.f90](gcc/testsuite/gfortran.dg/coarray/stop_end_team_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/stop_sync_1.f90](gcc/testsuite/gfortran.dg/coarray/stop_sync_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/stop_sync_team_1.f90](gcc/testsuite/gfortran.dg/coarray/stop_sync_team_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/sync_failed_stat_1.f90](gcc/testsuite/gfortran.dg/coarray/sync_failed_stat_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/sync_memory_stopped_1.f90](gcc/testsuite/gfortran.dg/coarray/sync_memory_stopped_1.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays.f90](gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays_2.f90](gcc/testsuite/gfortran.dg/coarray/team_allocated_coarrays_2.f90)
- [gcc/testsuite/gfortran.dg/contiguous_18.f90](gcc/testsuite/gfortran.dg/contiguous_18.f90)
- [gcc/testsuite/gfortran.dg/do_concurrent_typespec_1.f90](gcc/testsuite/gfortran.dg/do_concurrent_typespec_1.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-1.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-1.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-2.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-2.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-3.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-3.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-4.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-4.f90)
- [gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-5.f90](gcc/testsuite/gfortran.dg/gomp/spatial-dimensions-5.f90)
- [gcc/testsuite/gfortran.dg/gomp/underscore_directives-2.f90](gcc/testsuite/gfortran.dg/gomp/underscore_directives-2.f90)
- [gcc/testsuite/gfortran.dg/gomp/underscore_directives.f90](gcc/testsuite/gfortran.dg/gomp/underscore_directives.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_27.f90](gcc/testsuite/gfortran.dg/inline_matmul_27.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_28.f90](gcc/testsuite/gfortran.dg/inline_matmul_28.f90)
- [gcc/testsuite/gfortran.dg/inline_matmul_29.f90](gcc/testsuite/gfortran.dg/inline_matmul_29.f90)
- [gcc/testsuite/gfortran.dg/lto/pr126170_0.f90](gcc/testsuite/gfortran.dg/lto/pr126170_0.f90)
- [gcc/testsuite/gfortran.dg/lto/pr126170_1.f90](gcc/testsuite/gfortran.dg/lto/pr126170_1.f90)
- [gcc/testsuite/gfortran.dg/optional_class_2.f90](gcc/testsuite/gfortran.dg/optional_class_2.f90)
- [gcc/testsuite/gfortran.dg/pdt_77.f03](gcc/testsuite/gfortran.dg/pdt_77.f03)
- [gcc/testsuite/gfortran.dg/pdt_93.f90](gcc/testsuite/gfortran.dg/pdt_93.f90)
- [gcc/testsuite/gfortran.dg/pdt_96.f03](gcc/testsuite/gfortran.dg/pdt_96.f03)
- [gcc/testsuite/gfortran.dg/pr126210.f90](gcc/testsuite/gfortran.dg/pr126210.f90)
- [gcc/testsuite/gfortran.dg/pr126234.f90](gcc/testsuite/gfortran.dg/pr126234.f90)
- [gcc/testsuite/gfortran.dg/pr126303.f](gcc/testsuite/gfortran.dg/pr126303.f)
- [gcc/testsuite/gfortran.dg/pr126909.f90](gcc/testsuite/gfortran.dg/pr126909.f90)
- [gcc/testsuite/gfortran.dg/pr127683.f90](gcc/testsuite/gfortran.dg/pr127683.f90)
- [gcc/testsuite/gfortran.dg/pr80012.f90](gcc/testsuite/gfortran.dg/pr80012.f90)
- [gcc/testsuite/gfortran.dg/pr94978.f90](gcc/testsuite/gfortran.dg/pr94978.f90)
- [gcc/testsuite/gfortran.dg/protected_8.f90](gcc/testsuite/gfortran.dg/protected_8.f90)
- [gcc/testsuite/gfortran.dg/stop_function_code_1.f90](gcc/testsuite/gfortran.dg/stop_function_code_1.f90)
- [libgfortran/caf/shmem.c](libgfortran/caf/shmem.c)
- [libgfortran/caf/shmem/alloc.c](libgfortran/caf/shmem/alloc.c)
- [libgfortran/caf/shmem/allocator.c](libgfortran/caf/shmem/allocator.c)
- [libgfortran/caf/shmem/allocator.h](libgfortran/caf/shmem/allocator.h)
- [libgfortran/caf/shmem/collective_subroutine.c](libgfortran/caf/shmem/collective_subroutine.c)
- [libgfortran/caf/shmem/collective_subroutine.h](libgfortran/caf/shmem/collective_subroutine.h)
- [libgfortran/caf/shmem/counter_barrier.c](libgfortran/caf/shmem/counter_barrier.c)
- [libgfortran/caf/shmem/counter_barrier.h](libgfortran/caf/shmem/counter_barrier.h)
- [libgfortran/caf/shmem/shared_memory.c](libgfortran/caf/shmem/shared_memory.c)
- [libgfortran/caf/shmem/shared_memory.h](libgfortran/caf/shmem/shared_memory.h)
- [libgfortran/caf/shmem/supervisor.c](libgfortran/caf/shmem/supervisor.c)
- [libgfortran/caf/shmem/supervisor.h](libgfortran/caf/shmem/supervisor.h)
- [libgfortran/caf/shmem/sync.c](libgfortran/caf/shmem/sync.c)
- [libgfortran/caf/shmem/sync.h](libgfortran/caf/shmem/sync.h)
- [libgfortran/caf/shmem/teams_mgmt.c](libgfortran/caf/shmem/teams_mgmt.c)
- [libgfortran/caf/shmem/teams_mgmt.h](libgfortran/caf/shmem/teams_mgmt.h)
- [libgfortran/caf/shmem/thread_support.c](libgfortran/caf/shmem/thread_support.c)

</details>



## Purpose and Scope

This page documents the implementation of two advanced Fortran features in gfortran: **Parameterized Derived Types (PDTs)** and **Coarrays**. PDTs (Fortran 2003) allow derived types with compile-time or deferred parameters (similar to C++ templates but with runtime support). Coarrays (Fortran 2008) provide a parallel programming model with Partitioned Global Address Space (PGAS) semantics. While these features can be used independently, they can also be combined (e.g., coarrays of parameterized types).

For general type resolution, see [gcc/fortran/resolve.cc:1-153](). For non-parameterized array handling, see [gcc/fortran/gfortran.h:194-199]().

Sources: [gcc/fortran/resolve.cc:1-153](), [gcc/fortran/gfortran.h:194-199]()

---

## Parameterized Derived Types (PDTs)

### Overview

PDTs extend Fortran's derived types by allowing type parameters that can specify properties like array dimensions or character lengths. These parameters can be either:
- **KIND parameters**: Must be constant at compile time.
- **LEN parameters**: Can be deferred until allocation/instantiation.

The frontend stores PDT parameter lists in `decl_type_param_list` and `type_param_spec_list` during parsing in `gcc/fortran/decl.cc`, then resolves them during semantic analysis in `gcc/fortran/resolve.cc`.

Sources: [gcc/fortran/decl.cc:112-118](), [gcc/fortran/match.cc:36-38]()

### Type Parameter Declaration and Storage

```mermaid
graph TB
    subgraph "PDT_Declaration_Phase"
        SRC["Source Code: TYPE::matrix(k,n,m)"] --> PARSE["gfc_match_derived_decl"]
        PARSE --> PARAMS["decl_type_param_list"]
        PARAMS --> FPARAM["gfc_actual_arglist"]
    end
    
    subgraph "Component_Declaration"
        COMP["Component: REAL(k)::data(n,m)"] --> SAVE["saved_kind_expr"]
        SAVE --> RESOLVE_COMP["resolve_component"]
        RESOLVE_COMP --> COMP_LIST["gfc_component"]
    end
    
    subgraph "Type_Symbol_Storage"
        FPARAM --> DERIVED_SYM["gfc_symbol (FL_DERIVED)"]
        COMP_LIST --> DERIVED_SYM
    end
    
    DERIVED_SYM --> TS_DERIVED["gfc_typespec (BT_DERIVED)"]
```
**Figure 1: PDT Parameter Flow and Storage Architecture**

The parsing phase collects type parameters into `decl_type_param_list` [gcc/fortran/decl.cc:117](). Component expressions referencing these parameters, especially kind expressions, are temporarily stored in `saved_kind_expr` [gcc/fortran/decl.cc:113]().

Sources: [gcc/fortran/decl.cc:112-118](), [gcc/fortran/match.cc:36-38]()

### Component Resolution with Type Parameters

When resolving components of a PDT, kind expressions referencing type parameters must be handled. The resolution process via `resolve_typespec_used` [gcc/fortran/resolve.cc:134-153]() substitutes actual parameter values from `type_param_spec_list` [gcc/fortran/match.cc:37-38]() into the component definitions.

Sources: [gcc/fortran/match.cc:36-38](), [gcc/fortran/resolve.cc:134-153]()

### Key PDT Data Structures

| Structure | Field | Purpose |
|-----------|-------|---------|
| `gfc_actual_arglist` | `decl_type_param_list` | Stores declared type parameters during parsing [gcc/fortran/decl.cc:117]() |
| `gfc_actual_arglist` | `type_param_spec_list` | Stores type parameter values at instantiation [gcc/fortran/match.cc:37]() |
| `gfc_expr*` | `saved_kind_expr` | Temporary storage for parameterized kind expressions [gcc/fortran/decl.cc:113]() |
| `gfc_symbol` | `f2k_derived->pdt_template` | Points to PDT parameter list in derived type |

Sources: [gcc/fortran/decl.cc:112-118](), [gcc/fortran/match.cc:36-38]()

---

## Coarrays

### Overview

Coarrays provide parallel programming through a PGAS model where arrays are distributed across images. Each image has its own address space but can access data on other images using coindexing syntax.

The implementation uses two strategies:
- **Single-image mode** (`-fcoarray=single`): No runtime library required.
- **Library mode** (`-fcoarray=lib`): Uses `libcaf` runtime interfaces (such as `_gfortran_caf_init` [libgfortran/caf/shmem.c:82-116]() and `_gfortran_caf_register` [libgfortran/caf/shmem.c:201-227]()) for inter-image communication.

Sources: [libgfortran/caf/shmem.c:82-116](), [libgfortran/caf/shmem.c:201-227]()

### Coarray Attributes and Symbol Properties

Coarray symbols are distinguished by the `codimension` attribute. The `gfc_array_spec` contains both normal dimensions (`rank`) and codimensions (`corank`) [gcc/fortran/gfortran.h:194-199]().

```mermaid
graph TB
    subgraph "Coarray_Symbol_Space"
        DECL["Source Statement: REAL::a[10]"] --> ATTR_SET["gfc_symbol::attr"]
        ATTR_SET --> CODIMENSION["codimension = 1"]
    end
    
    subgraph "Array_Specification_Space"
        CODIMENSION --> AS_SPEC["gfc_array_spec"]
        AS_SPEC --> RANK["as->rank = 0"]
        AS_SPEC --> CORANK["as->corank = 1"]
    end
    
    subgraph "Backend_Mapping"
        AS_SPEC --> CAF_TOKEN["gfc_conv_descriptor_token"]
        CAF_TOKEN --> DESC["gfc_descriptor_t"]
    end
```
**Figure 2: Coarray Symbol Structure and Descriptor Mapping**

Sources: [gcc/fortran/gfortran.h:194-199](), [libgfortran/caf/shmem.c:201-227]()

### Coarray Registration and Memory Management

The coarray runtime uses a token-based system to track distributed memory. Through `_gfortran_caf_register` [libgfortran/caf/shmem.c:201-227](), static and allocated coarrays obtain tokens and manage backing store.

Sources: [libgfortran/caf/shmem.c:201-227]()

### Coarray Communication Library Interface

The coarray runtime library (`libcaf`) provides functions mapped to backend declarations:

| Function / Symbol | Purpose |
|-------------------|---------|
| `_gfortran_caf_init` | Initialize coarray environment [libgfortran/caf/shmem.c:82-116]() |
| `_gfortran_caf_finalize` | Finalize coarray environment [libgfortran/caf/shmem.c:137-163]() |
| `_gfortran_caf_register` | Register coarray memory [libgfortran/caf/shmem.c:201-227]() |
| `_gfortran_caf_this_image` | Query current image index [libgfortran/caf/shmem.c:165-170]() |
| `_gfortran_caf_num_images` | Query total image count [libgfortran/caf/shmem.c:171-197]() |

Sources: [libgfortran/caf/shmem.c:82-227]()

### Translation of Coarray Operations

Coarray references are translated into library calls or direct loads/stores depending on whether they reside on the local image or a remote image. Helper checks like `gfc_omp_check_optional_argument` [gcc/fortran/trans-openmp.cc:101-152]() and descriptor helpers facilitate index and bounds evaluation.

Sources: [gcc/fortran/trans-openmp.cc:101-152]()

### Coarray Array Descriptors

Coarrays use extended array descriptors containing token fields (`caf_token_t`). Access to these descriptor components is handled via backend descriptor helpers [gcc/fortran/gfortran.h:108-142]().

Sources: [gcc/fortran/gfortran.h:108-142]()

---

## Integration of PDTs and Coarrays

When PDTs and coarrays are combined, the compiler must handle coarray components within parameterized types. The token for a coarray component must be resolved relative to the specific PDT instance and instantiated memory layout.

Sources: [gcc/fortran/decl.cc:112-118](), [libgfortran/caf/shmem.c:201-227]()

---

## Translation Pipeline

### PDT Translation Steps

1. **Parsing**: `gfc_match_derived_decl` in `gcc/fortran/decl.cc` captures type parameters into `decl_type_param_list` [gcc/fortran/decl.cc:117]().
2. **Resolution**: `resolve_symbol` and type resolution passes in `gcc/fortran/resolve.cc` validate parameter types and substitute constraints [gcc/fortran/resolve.cc:204-236]().
3. **Backend Lowering**: The backend generates corresponding `RECORD_TYPE` nodes with appropriate component fields.

Sources: [gcc/fortran/decl.cc:112-118](), [gcc/fortran/resolve.cc:204-236]()

### Coarray Translation Steps

1. **Declaration**: Identification of coarrays via the `codimension` attribute [gcc/fortran/gfortran.h:194-199]().
2. **Registration**: Generation of `_gfortran_caf_register` calls during initialization and allocation [libgfortran/caf/shmem.c:201-227]().
3. **Communication**: Conversion of coindexed references into `libcaf` communication primitives [libgfortran/caf/shmem.c:52-70]().

Sources: [gcc/fortran/gfortran.h:194-199](), [libgfortran/caf/shmem.c:52-227]()

---

