<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Array Handling and Descriptors · fetched 2026-11-17 -->

# Array Handling and Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [gcc/fortran/trans-stmt.cc](gcc/fortran/trans-stmt.cc)
- [gcc/fortran/trans-types.cc](gcc/fortran/trans-types.cc)
- [gcc/fortran/trans-types.h](gcc/fortran/trans-types.h)
- [gcc/fortran/trans.cc](gcc/fortran/trans.cc)
- [gcc/fortran/trans.h](gcc/fortran/trans.h)
- [gcc/testsuite/gfortran.dg/c_loc_test_22.f90](gcc/testsuite/gfortran.dg/c_loc_test_22.f90)
- [gcc/testsuite/gfortran.dg/class_to_type_9.f90](gcc/testsuite/gfortran.dg/class_to_type_9.f90)
- [gcc/testsuite/gfortran.dg/coarray/team_stat_1.f90](gcc/testsuite/gfortran.dg/coarray/team_stat_1.f90)
- [gcc/testsuite/gfortran.dg/coarray_atomic_5.f90](gcc/testsuite/gfortran.dg/coarray_atomic_5.f90)
- [gcc/testsuite/gfortran.dg/finalize_61.f90](gcc/testsuite/gfortran.dg/finalize_61.f90)
- [gcc/testsuite/gfortran.dg/gomp/target-span-1.f90](gcc/testsuite/gfortran.dg/gomp/target-span-1.f90)
- [gcc/testsuite/gfortran.dg/interface_abstract_6.f90](gcc/testsuite/gfortran.dg/interface_abstract_6.f90)
- [gcc/testsuite/gfortran.dg/pointer_assign_17.f90](gcc/testsuite/gfortran.dg/pointer_assign_17.f90)
- [gcc/testsuite/gfortran.dg/pr125391.f90](gcc/testsuite/gfortran.dg/pr125391.f90)
- [gcc/testsuite/gfortran.dg/pr95338.f90](gcc/testsuite/gfortran.dg/pr95338.f90)
- [gcc/testsuite/gfortran.dg/select_type_52.f90](gcc/testsuite/gfortran.dg/select_type_52.f90)
- [gcc/testsuite/gfortran.dg/select_type_53.f90](gcc/testsuite/gfortran.dg/select_type_53.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_repack_1.f90](gcc/testsuite/gfortran.dg/target_dummy_repack_1.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_span_1.f90](gcc/testsuite/gfortran.dg/target_dummy_span_1.f90)
- [gcc/testsuite/gfortran.dg/target_dummy_span_2.f90](gcc/testsuite/gfortran.dg/target_dummy_span_2.f90)
- [gcc/testsuite/gfortran.dg/team_form_3.f90](gcc/testsuite/gfortran.dg/team_form_3.f90)

</details>



## Purpose and Scope

This document details the GNU Fortran compiler (`gfortran`) subsystem responsible for handling arrays, including the runtime array descriptor layout, different array specifications (explicit, assumed-shape, deferred, etc.), the scalarization engine (`trans-array.cc`), and how high-level array operations are translated into GIMPLE trees via `trans-array.cc`, `trans-descriptor.cc`, and related translation files.

Sources: [gcc/fortran/trans-array.cc:1-76](), [gcc/fortran/trans-descriptor.cc:33-71]()

---

## Array Descriptor Structure & Access APIs

At runtime, non-constant or non-contiguous Fortran arrays are represented by **array descriptors**. These descriptors hold all metadata required to compute element addresses, verify bounds, and handle multidimensional slicing.

### Standard Descriptor Layout

The internal structure of an array descriptor is defined and accessed via helper macros and functions in `trans-descriptor.cc`:

| Field Index | Field Macro | Type / Subfields | Purpose |
|-------------|-------------|------------------|---------|
| 0 | `DATA_FIELD` | pointer (`void *`) | Base address of the array data buffer [gcc/fortran/trans-descriptor.cc:54]() |
| 1 | `OFFSET_FIELD` | `gfc_array_index_type` | Precalculated offset for index linearization [gcc/fortran/trans-descriptor.cc:55]() |
| 2 | `DTYPE_FIELD` | `dtype_type` struct | Type descriptor containing rank, type, and element length [gcc/fortran/trans-descriptor.cc:56]() |
| 3 | `SPAN_FIELD` | `gfc_array_index_type` | Stride/span in bytes between adjacent elements in non-contiguous slices [gcc/fortran/trans-descriptor.cc:57]() |
| 4 | `DIMENSION_FIELD` | array of dimension structs | Per-dimension bounds and strides [gcc/fortran/trans-descriptor.cc:58]() |
| 5 | `CAF_TOKEN_FIELD` | pointer | Remote memory token for distributed coarrays [gcc/fortran/trans-descriptor.cc:59]() |

Each dimension entry in `DIMENSION_FIELD` contains three subfields (`STRIDE_SUBFIELD`, `LBOUND_SUBFIELD`, `UBOUND_SUBFIELD`) [gcc/fortran/trans-descriptor.cc:61-63]().

```mermaid
graph TB
    subgraph "Descriptor Code Entities"
        GFC_DESCRIPTOR_T["gfc_descriptor_t"]
        CONV_DATA["gfc_conv_descriptor_data_get()<br/>trans-descriptor.cc"]
        CONV_STRIDE["gfc_conv_descriptor_stride_get()<br/>trans-descriptor.cc"]
        CONV_LBOUND["gfc_conv_descriptor_lbound_get()<br/>trans-descriptor.cc"]
        CONV_UBOUND["gfc_conv_descriptor_ubound_get()<br/>trans-descriptor.cc"]
        CONV_RANK["gfc_conv_descriptor_rank_get()<br/>trans-descriptor.cc"]
        
        GFC_DESCRIPTOR_T -->|DATA_FIELD 0| CONV_DATA
        GFC_DESCRIPTOR_T -->|DIMENSION_FIELD 4| CONV_STRIDE
        GFC_DESCRIPTOR_T -->|DIMENSION_FIELD 4| CONV_LBOUND
        GFC_DESCRIPTOR_T -->|DIMENSION_FIELD 4| CONV_UBOUND
        GFC_DESCRIPTOR_T -->|DTYPE_FIELD 2| CONV_RANK
    end
```
Sources: [gcc/fortran/trans-descriptor.cc:33-71](), [gcc/fortran/trans-descriptor.h:23-55]()

### CFI Descriptors for C Interoperability

For ISO C Binding (`iso_c_binding`), `gfortran` also supports **CFI descriptors** adhering to the ISO/IEC TS 19116 / Fortran standard specification. The fields are defined in `trans-array.cc`:
- `base_addr` (Index 0) [gcc/fortran/trans-array.cc:114]()
- `elem_len` (Index 1) [gcc/fortran/trans-array.cc:115]()
- `version` (Index 2) [gcc/fortran/trans-array.cc:116]()
- `rank` (Index 3) [gcc/fortran/trans-array.cc:117]()
- `attribute` (Index 4) [gcc/fortran/trans-array.cc:118]()
- `type` (Index 5) [gcc/fortran/trans-array.cc:119]()
- `dim` (Index 6) [gcc/fortran/trans-array.cc:120]()

Sources: [gcc/fortran/trans-array.cc:113-140]()

---

## Array Types and Specifications

Fortran array variables and dummy arguments are classified by their specification type, determined during semantic resolution in `resolve.cc`.

- **`AS_EXPLICIT`**: Bounds are explicit expressions evaluated at entry time.
- **`AS_ASSUMED_SHAPE`**: Dummy arguments whose bounds are inherited from the caller via the descriptor.
- **`AS_DEFERRED`**: Allocatable arrays and pointer arrays whose bounds are determined at allocation or pointer assignment time.
- **`AS_ASSUMED_SIZE`**: Legacy arrays where the upper bound of the final dimension is `*`.
- **`AS_ASSUMED_RANK`**: Fortran 2018 rank-agnostic entities.

Sources: [gcc/fortran/gfortran.h:194-199](), [gcc/fortran/resolve.cc:204-250]()

---

## Scalarization Architecture

**Scalarization** translates high-level array operations (such as array assignments, vector expressions, and whole-array operations) into explicit loops. The entire scalarization engine is implemented in `trans-array.cc`.

### Scalarization Lifecycle

```mermaid
graph TB
    subgraph "Scalarization Engine Code Entities"
        WALK["gfc_walk_expr()<br/>trans-array.cc"]
        STARTSTRIDE["gfc_conv_ss_startstride()<br/>trans-array.cc"]
        LOOPSETUP["gfc_conv_loop_setup()<br/>trans-array.cc"]
        STARTBODY["gfc_start_scalarized_body()<br/>trans-array.cc"]
        LOOPS["gfc_trans_scalarizing_loops()<br/>trans-array.cc"]
        CLEANUP["gfc_cleanup_loop()<br/>trans-array.cc"]

        WALK -->|Builds gfc_ss chain| STARTSTRIDE
        STARTSTRIDE -->|Calculates bounds & strides| LOOPSETUP
        LOOPSETUP -->|Allocates temps & offsets| STARTBODY
        STARTBODY -->|Generates inner statements| LOOPS
        LOOPS -->|Emits DO loops into GIMPLE| CLEANUP
    end
```
Sources: [gcc/fortran/trans-array.cc:25-76](), [gcc/fortran/trans-array.h:87-141]()

1. **Walking the Expression (`gfc_walk_expr`)**: Traverses the parse tree to build a linear linked list of **Scalarization State (`gfc_ss`)** nodes [gcc/fortran/trans-array.cc:28-30]().
2. **Start and Stride Calculation (`gfc_conv_ss_startstride`)**: Evaluates lower bounds, upper bounds, and strides for all terms in the SS chain [gcc/fortran/trans-array.cc:33-36]().
3. **Loop Setup (`gfc_conv_loop_setup`)**: Sets up loop iteration ranges, computes multi-dimensional indexing offsets, and allocates temporaries if assignment overlap or vector subscripts demand them [gcc/fortran/trans-array.cc:48-54]().
4. **Body Generation (`gfc_start_scalarized_body`)**: Opens binding scopes, declares loop counter variables, and substitutes array references with scalar element references [gcc/fortran/trans-array.cc:55-58]().
5. **Loop Emission (`gfc_trans_scalarizing_loops`)**: Generates the nested `WHILE` or `FOR` loop structures and prepends them to the statement block [gcc/fortran/trans-array.cc:71-73]().

Sources: [gcc/fortran/trans-array.cc:25-76]()

---

## Array Operations Translation & Interoperability

### Temporary Creation and Dependency Resolution

When array assignments have potential memory overlaps (e.g., `A(2:10) = A(1:9)`), `gfc_conv_resolve_dependencies` identifies the dependency, and `gfc_trans_create_temp_array` allocates a temporary array [gcc/fortran/trans-array.h:31-32](). Two sub-loops are emitted: one evaluating the RHS into the temporary, and a second copying the temporary back to the LHS [gcc/fortran/trans-array.cc:65-69]().

Sources: [gcc/fortran/trans-array.cc:37-41](), [gcc/fortran/trans-array.h:31-32]()

### Scalar-to-Descriptor Conversion

When passing scalars or non-descriptor entities where a descriptor is expected (such as assumed-rank dummy arguments or `C_LOC` intrinsics), `gfc_conv_scalar_to_descriptor` wraps the scalar inside an artificial descriptor variable [gcc/fortran/trans-expr.cc:88-113]().

Sources: [gcc/fortran/trans-expr.cc:88-113]()

---

## Data Structures Reference

- **`gfc_loopinfo`**: Holds global scalarization state, loop variables, loop bounds, and pre/post statement blocks. Defined in `trans.h`.
- **`gfc_ss`**: Scalarization state node representing an individual array or scalar term in an expression. Defined in `gfortran.h` and manipulated in `trans-array.cc`.
- **`gfc_se`**: Expression translation state holding expression trees, pre/post code blocks, and active scalarization references [gcc/fortran/trans.h:40-115]().

Sources: [gcc/fortran/trans.h:32-115](), [gcc/fortran/gfortran.h:1-200]()

---

