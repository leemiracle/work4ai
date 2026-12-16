<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Partial Vectorization and Masking · fetched 2026-11-17 -->

# Partial Vectorization and Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/config/rs6000/rs6000.h](gcc/config/rs6000/rs6000.h)
- [gcc/optabs-tree.cc](gcc/optabs-tree.cc)
- [gcc/optabs-tree.h](gcc/optabs-tree.h)
- [gcc/testsuite/g++.dg/torture/pr127049.C](gcc/testsuite/g++.dg/torture/pr127049.C)
- [gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c](gcc/testsuite/gcc.dg/vect/bb-slp-pr126306-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127245.c](gcc/testsuite/gcc.dg/vect/vect-pr127245.c)
- [gcc/testsuite/gcc.dg/vect/vect-pr127407.c](gcc/testsuite/gcc.dg/vect/vect-pr127407.c)
- [gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c](gcc/testsuite/gcc.dg/vect/vect-simd-clone-allones-mask.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-1.c)
- [gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c](gcc/testsuite/gcc.dg/vect/vect-widen-invariant-2.c)
- [gcc/testsuite/gcc.target/aarch64/noeffect2.c](gcc/testsuite/gcc.target/aarch64/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect2.c)
- [gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c](gcc/testsuite/gcc.target/aarch64/sve/noeffect3.c)
- [gcc/testsuite/gcc.target/aarch64/sve/peeled4.c](gcc/testsuite/gcc.target/aarch64/sve/peeled4.c)
- [gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c](gcc/testsuite/gcc.target/aarch64/sve/reduc_3_costly.c)
- [gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c](gcc/testsuite/gcc.target/aarch64/sve/vect-early-break-cbranch_18.c)
- [gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c](gcc/testsuite/gcc.target/aarch64/sve/widen_sum_1.c)
- [gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c](gcc/testsuite/gcc.target/aarch64/widen-invariant-1.c)
- [gcc/testsuite/gcc.target/i386/pr126788.c](gcc/testsuite/gcc.target/i386/pr126788.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c](gcc/testsuite/gcc.target/powerpc/dmf-no-mma.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c](gcc/testsuite/gcc.target/powerpc/dmr1024-alignment.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c](gcc/testsuite/gcc.target/powerpc/dmr1024-compile.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c](gcc/testsuite/gcc.target/powerpc/dmr1024-invalid-use-2.c)
- [gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c](gcc/testsuite/gcc.target/powerpc/mpc860_no_lwsync.c)
- [gcc/tree-vect-data-refs.cc](gcc/tree-vect-data-refs.cc)
- [gcc/tree-vect-loop-manip.cc](gcc/tree-vect-loop-manip.cc)
- [gcc/tree-vect-loop.cc](gcc/tree-vect-loop.cc)
- [gcc/tree-vect-patterns.cc](gcc/tree-vect-patterns.cc)
- [gcc/tree-vect-slp.cc](gcc/tree-vect-slp.cc)
- [gcc/tree-vect-stmts.cc](gcc/tree-vect-stmts.cc)
- [gcc/tree-vectorizer.cc](gcc/tree-vectorizer.cc)
- [gcc/tree-vectorizer.h](gcc/tree-vectorizer.h)

</details>



## Purpose and Scope

This document describes the mechanisms for handling loops with non-constant trip counts or loops where the iteration count is not a multiple of the vectorization factor (VF). Partial vectorization ensures that all scalar iterations execute correctly by using masks or length-based control to selectively activate vector elements in the final (partial) iteration.

For general loop vectorization concepts, see [Loop Vectorization (4.2.1)](). For the cost model that determines whether to use partial vectorization, see [Pattern Recognition and Cost Model (4.2.3)]().

Sources: [gcc/tree-vect-loop.cc:64-160](), [gcc/tree-vectorizer.h:1-22]()

## Problem Statement

When vectorizing a loop, the number of scalar iterations may not be evenly divisible by the vectorization factor (VF). For example, with VF=4 and 13 iterations, there are 3 full vector iterations and 1 remaining scalar iteration. Rather than generating a scalar epilogue loop, partial vectorization handles the final partial iteration using vector operations with selective element activation.

```mermaid
graph LR
    subgraph "Traditional Approach"
        A["Main Vector Loop<br/>(3 full iters)"] --> B["Scalar Epilogue<br/>(1 scalar iter)"]
    end
    
    subgraph "Partial Vectorization"
        C["Main Vector Loop<br/>(3 full iters)"] --> D["Masked Final Iter<br/>(1 partial vector)"]
    end
    
    style D stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
Sources: [gcc/tree-vect-loop.cc:64-160](), [gcc/tree-vect-loop.cc:83-89]()

## Partial Vectorization Styles

GCC supports multiple partial vectorization strategies, controlled by the enumeration defined in `tree-vectorizer.h`.

| Style | Architecture Example | Description |
|-------|---------------------|-------------|
| `vect_partial_vectors_none` | - | No partial vectorization |
| `vect_partial_vectors_while_ult` | AArch64 SVE | Generates masks using `WHILE_ULT` |
| `vect_partial_vectors_avx512` | x86 AVX-512 | Uses architecture-specific kmasks |
| `vect_partial_vectors_len` | RISC-V RVV | Uses explicit length control |

```mermaid
graph TB
    LOOP["loop_vec_info"]
    
    LOOP --> STYLE["partial_vector_style"]
    LOOP --> FLAGS["Control Flags"]
    
    STYLE --> NONE["vect_partial_vectors_none"]
    STYLE --> WHILE["vect_partial_vectors_while_ult"]
    STYLE --> AVX["vect_partial_vectors_avx512"]
    STYLE --> LEN["vect_partial_vectors_len"]
    
    FLAGS --> UPV["using_partial_vectors_p"]
    FLAGS --> UIV["using_decrementing_iv_p"]
    FLAGS --> USV["using_select_vl_p"]
    
    WHILE --> WIFN["IFN_WHILE_ULT"]
    LEN --> LENFN["IFN_SELECT_VL<br/>IFN_LEN_LOAD<br/>IFN_LEN_STORE"]
```
Sources: [gcc/tree-vectorizer.h:1-115](), [gcc/tree-vect-loop.cc:1-160]()

## Mask-Based Control

### WHILE_ULT Style (SVE-like)

The `WHILE_ULT` approach generates boolean vector masks by comparing an induction variable against the loop limit. This is the primary mechanism for AArch64 SVE.

**Key Components:**
- **`IFN_WHILE_ULT`**: Internal function that generates a mask from scalar values.
- **`rgroup_controls`**: Structure managing mask vectors for different vector types.
- **`vect_get_loop_mask`**: Retrieves or creates masks for statements during transformation.

```mermaid
graph LR
    IV["Induction Variable<br/>(scalar)"] --> WHILE["IFN_WHILE_ULT(iv, limit)"]
    LIMIT["Loop Limit<br/>(scalar)"] --> WHILE
    
    WHILE --> MASK["Boolean Mask<br/>(vector)"]
    
    MASK --> MLOAD["IFN_MASK_LOAD"]
    MASK --> MSTORE["IFN_MASK_STORE"]
    
    MLOAD --> DATA["Masked Data"]
    DATA --> COMP["Vector Computation"]
    COMP --> MSTORE
```
Sources: [gcc/tree-vect-loop.cc:1-160](), [gcc/tree-vectorizer.h:1-115]()

### AVX-512 Style

AVX-512 uses specialized kmask registers rather than boolean vector types. The mask computation and storage differ from the generic `WHILE_ULT` approach by utilizing architecture-specific predicates and `vcond_mask` patterns.

Sources: [gcc/tree-vect-loop.cc:1-160]()

## Length-Based Control

### Length Style (RVV-like)

RISC-V Vector (RVV) and similar architectures use an explicit vector length (VL) rather than boolean masks. The vector length specifies how many elements are active in the operation.

**Key Internal Functions:**

| Function | Purpose |
|----------|---------|
| `IFN_SELECT_VL` | Computes the vector length for the current iteration |
| `IFN_LEN_LOAD` | Load with explicit length control |
| `IFN_LEN_STORE` | Store with explicit length control |
| `IFN_MASK_LEN_LOAD` | Combined mask and length load |

```mermaid
graph TB
    REMAIN["Remaining Elements<br/>(scalar)"] --> SELVL["IFN_SELECT_VL(remain, vf)"]
    VF["Vector Factor"] --> SELVL
    
    SELVL --> VL["Active Length<br/>(scalar)"]
    
    VL --> LENLOAD["IFN_LEN_LOAD(ptr, len)"]
    VL --> LENSTORE["IFN_LEN_STORE(ptr, data, len)"]
    
    LENLOAD --> COMPUTE["Vector Computation"]
    COMPUTE --> LENSTORE
```
Sources: [gcc/tree-vect-loop.cc:1-160](), [gcc/tree-vect-data-refs.cc:68-112]()

## Control Flow Structure

The vectorizer generates control values (masks or lengths) that evolve through loop iterations. This involves initializing variables in the preheader and updating them in the loop latch.

```mermaid
graph TB
    PRE["Loop Preheader"]
    HEADER["Loop Header"]
    BODY["Loop Body"]
    LATCH["Loop Latch"]
    
    PRE --> INIT["Initialize Controls<br/>(nitems_total)"]
    INIT --> HEADER
    
    HEADER --> PHI["PHI Nodes<br/>(nitems_remaining)"]
    PHI --> COMPUTE_CTRL["Compute Control<br/>(mask/length)"]
    
    COMPUTE_CTRL --> BODY
    
    BODY --> VECOPS["Vectorized Operations<br/>(with mask/length)"]
    VECOPS --> LATCH
    
    LATCH --> UPDATE["Update Controls<br/>(nitems_remaining -= processed)"]
    UPDATE --> HEADER
```
Sources: [gcc/tree-vect-loop-manip.cc:1-140](), [gcc/tree-vect-loop.cc:1-160]()

## Key Data Structures

### Loop Vec Info Fields

The `_loop_vec_info` class (defined in `tree-vectorizer.h`) contains fields that control partial vectorization behavior.

```cpp
// From tree-vectorizer.h
class _loop_vec_info : public vec_info {
public:
  // Partial vectorization style
  enum vect_partial_vector_style partial_vector_style;
  
  // Boolean flags
  bool using_partial_vectors_p;      // Using partial vectors
  bool using_decrementing_iv_p;      // Decrementing IV approach
  bool using_select_vl_p;            // Using SELECT_VL
  
  // Control data structures
  vec<rgroup_controls> masks;        // Mask management
  vec<rgroup_controls> lens;         // Length management
};
```
Sources: [gcc/tree-vectorizer.h:1-115]()

## Analysis and Transformation Functions

### Determining Feasibility

The function `vect_verify_full_masking` in `tree-vect-loop.cc` determines whether full masking is feasible for the target architecture. It checks target hooks and optabs for `WHILE_ULT` support.

Sources: [gcc/tree-vect-loop.cc:1-160]()

### Read/Write with Zeroing

The `read_vector_array` function in `tree-vect-stmts.cc` demonstrates mask-based zeroing of inactive elements when loading into a vector array.

```cpp
// Logic from tree-vect-stmts.cc:160-196
static tree
read_vector_array (vec_info *vinfo, stmt_vec_info stmt_info, 
                   gimple_stmt_iterator *gsi, tree scalar_dest, 
                   tree array, unsigned HOST_WIDE_INT n,
                   bool need_zeroing, tree mask)
{
  // ... array_ref generation ...
  if (need_zeroing)
    {
      tree vec_els = vect_get_mask_load_else (MASK_LOAD_ELSE_ZERO, vect_type);
      // Generate VEC_COND_EXPR to zero out elements not in mask
      new_stmt = gimple_build_assign (vect_name, VEC_COND_EXPR,
                                      mask, tmp_name, vec_els);
      vect_finish_stmt_generation (vinfo, stmt_info, new_stmt, gsi);
    }
  return vect_name;
}
```
Sources: [gcc/tree-vect-stmts.cc:160-196]()

## Architecture-Specific Optabs

For partial vectorization to be active, the backend must implement specific optabs:
* **Masking**: `while_ult`, `maskload`, `maskstore`.
* **Length**: `select_vl`, `len_load`, `len_store`.
* **Lanes**: `mask_len_load_lanes`, `mask_len_store_lanes`.

Sources: [gcc/tree-vect-data-refs.cc:68-112](), [gcc/optabs-tree.cc:1-50]()

---

