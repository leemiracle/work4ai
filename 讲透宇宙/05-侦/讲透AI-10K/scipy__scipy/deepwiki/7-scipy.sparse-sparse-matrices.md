<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 7 scipy.sparse - Sparse Matrices · fetched 2026-11-19 -->

# scipy.sparse - Sparse Matrices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scipy/sparse/base.py](scipy/sparse/base.py)
- [scipy/sparse/bsr.py](scipy/sparse/bsr.py)
- [scipy/sparse/compressed.py](scipy/sparse/compressed.py)
- [scipy/sparse/coo.py](scipy/sparse/coo.py)
- [scipy/sparse/csc.py](scipy/sparse/csc.py)
- [scipy/sparse/csr.py](scipy/sparse/csr.py)
- [scipy/sparse/data.py](scipy/sparse/data.py)
- [scipy/sparse/dia.py](scipy/sparse/dia.py)
- [scipy/sparse/dok.py](scipy/sparse/dok.py)
- [scipy/sparse/lil.py](scipy/sparse/lil.py)
- [scipy/sparse/sputils.py](scipy/sparse/sputils.py)
- [scipy/sparse/tests/test_base.py](scipy/sparse/tests/test_base.py)

</details>



## Purpose and Scope

The `scipy.sparse` module provides data structures and algorithms for working with sparse matrices—matrices where most elements are zero. Sparse matrix formats store only nonzero elements, enabling efficient representation and computation on large matrices that would be impractical to store densely. This module implements seven distinct sparse matrix formats, each optimized for different use cases, along with comprehensive arithmetic operations and format conversion utilities.

For sparse linear algebra operations (solvers, decompositions, eigenvalue computations), see [scipy.linalg](#6). For general linear algebra on dense matrices, see [scipy.linalg - Linear Algebra](#6).

**Sources:** [scipy/sparse/tests/test_base.py:1-50]()

## Architecture Overview

The sparse matrix subsystem consists of two parallel class hierarchies (`spmatrix` and `sparray`), seven storage formats, and a shared infrastructure for index management and operations.

```mermaid
graph TB
    subgraph "Base Classes"
        spmatrix["spmatrix<br/>(matrix semantics)<br/>2D only, * is matmul"]
        sparray["sparray<br/>(array semantics)<br/>2D only, * is elementwise"]
    end
    
    subgraph "Compressed Formats (Fast Arithmetic)"
        csr_matrix["csr_matrix/csr_array<br/>Compressed Sparse Row<br/>Fast row slicing"]
        csc_matrix["csc_matrix/csc_array<br/>Compressed Sparse Column<br/>Fast column slicing"]
        bsr_matrix["bsr_matrix/bsr_array<br/>Block Sparse Row<br/>Dense sub-matrices"]
    end
    
    subgraph "Flexible Formats (Fast Construction)"
        lil_matrix["lil_matrix/lil_array<br/>List of Lists<br/>Incremental construction"]
        dok_matrix["dok_matrix/dok_array<br/>Dictionary of Keys<br/>Random access"]
    end
    
    subgraph "Specialized Formats"
        coo_matrix["coo_matrix/coo_array<br/>Coordinate<br/>Fast assembly"]
        dia_matrix["dia_matrix/dia_array<br/>Diagonal<br/>Banded matrices"]
    end
    
    subgraph "Supporting Infrastructure"
        compressed["_compressed.py<br/>Base for CSR/CSC/BSR"]
        sputils["_sputils.py<br/>get_index_dtype()<br/>Index management"]
        sparsetools["_sparsetools<br/>C++ optimized operations"]
    end
    
    spmatrix --> csr_matrix
    spmatrix --> csc_matrix
    spmatrix --> bsr_matrix
    spmatrix --> lil_matrix
    spmatrix --> dok_matrix
    spmatrix --> coo_matrix
    spmatrix --> dia_matrix
    
    sparray --> csr_matrix
    sparray --> csc_matrix
    sparray --> bsr_matrix
    sparray --> lil_matrix
    sparray --> dok_matrix
    sparray --> coo_matrix
    sparray --> dia_matrix
    
    csr_matrix --> compressed
    csc_matrix --> compressed
    bsr_matrix --> compressed
    
    csr_matrix --> sputils
    csc_matrix --> sputils
    bsr_matrix --> sputils
    lil_matrix --> sputils
    dok_matrix --> sputils
    coo_matrix --> sputils
    dia_matrix --> sputils
    
    compressed --> sparsetools
```

**Sources:** [scipy/sparse/tests/test_base.py:39-43](), [scipy/sparse/tests/test_base.py:271-316]()

## Class Hierarchy: spmatrix vs sparray

SciPy sparse provides two parallel class hierarchies with different semantics. Each of the seven formats has both a `*_matrix` and `*_array` variant.

### Type System Diagram

```mermaid
graph TB
    subgraph "Matrix Semantics (Legacy)"
        spmatrix_base["spmatrix<br/>- 2D only<br/>- operator * means matrix multiply<br/>- .getrow()/.getcol() methods"]
        csr_mat["csr_matrix"]
        csc_mat["csc_matrix"]
        bsr_mat["bsr_matrix"]
        lil_mat["lil_matrix"]
        dok_mat["dok_matrix"]
        coo_mat["coo_matrix"]
        dia_mat["dia_matrix"]
    end
    
    subgraph "Array Semantics (Preferred)"
        sparray_base["sparray<br/>- 2D only<br/>- operator * means elementwise multiply<br/>- @ for matrix multiply"]
        csr_arr["csr_array"]
        csc_arr["csc_array"]
        bsr_arr["bsr_array"]
        lil_arr["lil_array"]
        dok_arr["dok_array"]
        coo_arr["coo_array"]
        dia_arr["dia_array"]
    end
    
    spmatrix_base --> csr_mat
    spmatrix_base --> csc_mat
    spmatrix_base --> bsr_mat
    spmatrix_base --> lil_mat
    spmatrix_base --> dok_mat
    spmatrix_base --> coo_mat
    spmatrix_base --> dia_mat
    
    sparray_base --> csr_arr
    sparray_base --> csc_arr
    sparray_base --> bsr_arr
    sparray_base --> lil_arr
    sparray_base --> dok_arr
    sparray_base --> coo_arr
    sparray_base --> dia_arr
```

**Key Differences:**

| Feature | `spmatrix` | `sparray` |
|---------|-----------|----------|
| Operator `*` | Matrix multiplication | Element-wise multiplication |
| Matrix multiply | `*` operator | `@` operator |
| NumPy compatibility | Legacy behavior | Consistent with NumPy arrays |
| Shape mutation | `.shape` can be set | `.shape` is read-only |
| Row/column access | `.getrow()`, `.getcol()` | `.getrow()`, `.getcol()` |
| Status | Legacy, maintained | Preferred for new code |

**Sources:** [scipy/sparse/tests/test_base.py:271-316](), [scipy/sparse/tests/test_base.py:282-288](), [scipy/sparse/tests/test_base.py:894-900]()

## Sparse Matrix Format Comparison

Each format is optimized for different operations. The choice of format significantly impacts performance.

### Format Characteristics Table

| Format | Storage | Construction | Arithmetic | Slicing | Best Use Case |
|--------|---------|-------------|-----------|---------|--------------|
| **CSR** | 3 arrays: data, indices, indptr | Slow | Fast | Fast rows | General-purpose, row operations |
| **CSC** | 3 arrays: data, indices, indptr | Slow | Fast | Fast columns | General-purpose, column operations |
| **BSR** | 3 arrays + blocksize | Slow | Fast | Fast rows | Dense sub-blocks |
| **COO** | 3 arrays: data, row, col | Fast | Slow | Slow | Assembly, format conversion |
| **LIL** | List of lists | Fast | Slow | Fast rows | Incremental construction |
| **DOK** | Python dict | Fast | Slow | Slow | Random element access |
| **DIA** | 2 arrays: data, offsets | Fast | Fast | N/A | Diagonal/banded matrices |

### Format Selection Flowchart

```mermaid
graph TD
    start["Choose Sparse Format"]
    
    construction{"Construction<br/>pattern?"}
    arithmetic{"Need fast<br/>arithmetic?"}
    structure{"Matrix<br/>structure?"}
    access{"Access<br/>pattern?"}
    
    start --> construction
    
    construction -->|"Incremental<br/>element-by-element"| access
    construction -->|"Bulk assembly"| COO["COO<br/>coo_matrix/array"]
    construction -->|"Already built"| arithmetic
    
    access -->|"Random access"| DOK["DOK<br/>dok_matrix/array"]
    access -->|"Row-wise"| LIL["LIL<br/>lil_matrix/array"]
    
    arithmetic -->|"Yes"| structure
    arithmetic -->|"No"| LIL
    
    structure -->|"Diagonal/banded"| DIA["DIA<br/>dia_matrix/array"]
    structure -->|"Dense blocks"| BSR["BSR<br/>bsr_matrix/array"]
    structure -->|"General"| direction
    
    direction{"Primary<br/>access?"}
    direction -->|"By row"| CSR["CSR<br/>csr_matrix/array"]
    direction -->|"By column"| CSC["CSC<br/>csc_matrix/array"]
```

**Sources:** [scipy/sparse/tests/test_base.py:39-43](), [scipy/sparse/tests/test_base.py:62]()

## Compressed Sparse Format Details

The three compressed formats (CSR, CSC, BSR) share a common base class and storage strategy.

### Compressed Storage Structure

```mermaid
graph LR
    subgraph "CSR/CSC/BSR Common Structure"
        data["data array<br/>Nonzero values"]
        indices["indices array<br/>Column/row indices"]
        indptr["indptr array<br/>Row/column pointers"]
    end
    
    subgraph "Example CSR Matrix"
        matrix["Matrix:<br/>[[1, 0, 2],<br/> [0, 3, 0],<br/> [4, 0, 5]]"]
    end
    
    subgraph "CSR Storage"
        data_vals["data = [1,2,3,4,5]"]
        indices_vals["indices = [0,2,1,0,2]"]
        indptr_vals["indptr = [0,2,3,5]"]
    end
    
    matrix --> data_vals
    matrix --> indices_vals
    matrix --> indptr_vals
    
    data_vals -.->|"values"| data
    indices_vals -.->|"column indices"| indices
    indptr_vals -.->|"row boundaries"| indptr
```

**Storage Arrays:**

- **`data`**: 1D array of nonzero values (length = nnz)
- **`indices`**: 1D array of column indices (CSR) or row indices (CSC) (length = nnz)
- **`indptr`**: 1D array of pointers into `data` and `indices` (length = nrows+1 for CSR, ncols+1 for CSC)

For CSR, row `i` has nonzeros at `data[indptr[i]:indptr[i+1]]` with column indices `indices[indptr[i]:indptr[i+1]]`.

**Sources:** [scipy/sparse/tests/test_base.py:377-400](), [scipy/sparse/compressed.py:1-21]()

## Format Interoperability and Conversion

All sparse formats provide conversion methods to switch between representations. The general pattern is `.to<format>()` methods.

### Format Conversion Methods

```mermaid
graph TB
    any["Any Sparse Format"]
    
    any -->|".tocsr()"| csr["CSR Format<br/>csr_matrix/array"]
    any -->|".tocsc()"| csc["CSC Format<br/>csc_matrix/array"]
    any -->|".tocoo()"| coo["COO Format<br/>coo_matrix/array"]
    any -->|".tolil()"| lil["LIL Format<br/>lil_matrix/array"]
    any -->|".todok()"| dok["DOK Format<br/>dok_matrix/array"]
    any -->|".todia()"| dia["DIA Format<br/>dia_matrix/array"]
    any -->|".tobsr(blocksize=...)"| bsr["BSR Format<br/>bsr_matrix/array"]
    any -->|".toarray()"| dense["Dense ndarray"]
    any -->|".todense()"| dense_mat["Dense matrix"]
    
    csr -.->|"copy=False<br/>may share data"| csr
    csc -.->|"copy=False<br/>may share data"| csc
```

**Conversion Rules:**

1. **Same format conversion**: `copy=False` may return `self` without copying
2. **Cross-format conversion**: Always creates a new object with independent data
3. **Dense conversion**: `.toarray()` returns NumPy ndarray, `.todense()` returns matrix (legacy)

**Common Conversion Patterns:**

- **Construction**: Build in LIL or DOK, convert to CSR/CSC for computation
- **Assembly**: Accumulate in COO, convert to CSR/CSC
- **Computation**: Use CSR for row operations, CSC for column operations
- **Interoperability**: Convert to COO for easy inspection/manipulation

**Sources:** [scipy/sparse/tests/test_base.py:176-179](), [scipy/sparse/tests/test_base.py:766-776]()

## Index Dtype Management

Sparse matrices use integer arrays for indices. The `get_index_dtype()` function manages the selection between 32-bit and 64-bit index types based on matrix dimensions and nonzero count.

### Index Dtype Selection System

```mermaid
graph TD
    start["get_index_dtype(arrays, maxval, check_contents)"]
    
    check_maxval{"maxval provided<br/>and > threshold?"}
    check_arrays{"Check input<br/>arrays?"}
    check_contents_flag{"check_contents<br/>= True?"}
    inspect{"Inspect array<br/>max/min values"}
    
    dtype32["Return np.int32"]
    dtype64["Return np.int64"]
    
    start --> check_maxval
    
    check_maxval -->|"Yes"| dtype64
    check_maxval -->|"No"| check_arrays
    
    check_arrays -->|"No arrays"| dtype32
    check_arrays -->|"Has arrays"| check_contents_flag
    
    check_contents_flag -->|"False"| check_dtype{"Any array<br/>dtype > int32?"}
    check_contents_flag -->|"True"| inspect
    
    check_dtype -->|"Yes"| dtype64
    check_dtype -->|"No"| dtype32
    
    inspect -->|"Values fit<br/>in int32"| dtype32
    inspect -->|"Values exceed<br/>int32 range"| dtype64
```

**Key Functions:**

- **`get_index_dtype(arrays=(), maxval=None, check_contents=False)`**: Determines appropriate index dtype
  - Returns `np.int32` when indices fit in 32-bit range (saves memory)
  - Returns `np.int64` for large matrices or when explicit indices require it
  - Used throughout sparse matrix construction

**Usage Patterns:**

```python
# Pattern 1: Based on maximum index value
idx_dtype = get_index_dtype(maxval=max_dimension)

# Pattern 2: Based on input arrays
idx_dtype = get_index_dtype(arrays=[row_indices, col_indices])

# Pattern 3: Check actual array contents
idx_dtype = get_index_dtype(arrays=[indices], check_contents=True)
```

**Testing Infrastructure:**

The test suite includes `with_64bit_maxval_limit()` decorator to control the threshold for 32/64-bit selection, enabling testing of both code paths.

**Sources:** [scipy/sparse/tests/test_base.py:86-173](), [scipy/sparse/sputils.py:1-18](), [scipy/sparse/tests/test_base.py:45-46]()

## Sparse Matrix Operations

Sparse matrices support a comprehensive set of operations, with implementations varying by format.

### Arithmetic Operations

All sparse formats support basic arithmetic operations with appropriate broadcasting:

| Operation | Syntax | Sparse/Sparse | Sparse/Dense | Sparse/Scalar |
|-----------|--------|---------------|--------------|---------------|
| Addition | `A + B` | ✓ | ✓ | ✓ |
| Subtraction | `A - B` | ✓ | ✓ | ✓ |
| Element-wise multiply | `A * B` (array), `A.multiply(B)` (matrix) | ✓ | ✓ | ✓ |
| Matrix multiply | `A @ B` (array), `A * B` (matrix) | ✓ | ✓ | ✗ |
| Element-wise power | `A.power(n)` | N/A | N/A | ✓ |
| Negation | `-A` | ✓ | N/A | N/A |
| Absolute value | `abs(A)` | ✓ | N/A | N/A |

**Sources:** [scipy/sparse/tests/test_base.py:778-801](), [scipy/sparse/tests/test_base.py:788-793]()

### Comparison Operations

Comparison operations are implemented for CSR, CSC, and BSR formats, returning sparse boolean matrices:

| Operation | Syntax | Notes |
|-----------|--------|-------|
| Equal | `A == B` | Element-wise comparison |
| Not equal | `A != B` | Element-wise comparison |
| Less than | `A < B` | Element-wise comparison |
| Greater than | `A > B` | Element-wise comparison |
| Less or equal | `A <= B` | Element-wise comparison |
| Greater or equal | `A >= B` | Element-wise comparison |

**Comparison Rules:**

- Sparse/sparse comparisons produce sparse boolean results
- Sparse/dense comparisons produce dense boolean results
- Sparse/scalar comparisons produce sparse results (zeros compared to scalar)
- Different shapes return `False` (equality) or `True` (inequality) without raising

**Sources:** [scipy/sparse/tests/test_base.py:366-400](), [scipy/sparse/tests/test_base.py:397-437](), [scipy/sparse/tests/test_base.py:439-444]()

### Slicing and Indexing

```mermaid
graph TB
    subgraph "Indexing Operations"
        basic["Basic Indexing<br/>A[i, j] - single element<br/>A[i, :] - row<br/>A[:, j] - column"]
        
        fancy["Fancy Indexing<br/>A[rows, :]<br/>A[:, cols]<br/>A[mask]"]
        
        slice["Slice Indexing<br/>A[start:stop:step, :]<br/>A[:, start:stop:step]"]
    end
    
    subgraph "Format-Specific Performance"
        csr_fast["CSR: Fast row slicing"]
        csc_fast["CSC: Fast column slicing"]
        lil_fast["LIL: Fast row operations"]
        dok_slow["DOK: Slow slicing"]
        coo_slow["COO: Slow slicing"]
    end
    
    basic --> csr_fast
    basic --> csc_fast
    
    slice --> csr_fast
    slice --> csc_fast
    slice --> lil_fast
    
    fancy --> csr_fast
    fancy --> csc_fast
```

**Sources:** [scipy/sparse/tests/test_base.py:282-288]()

### Aggregation Operations

| Method | Description | Axis Support |
|--------|-------------|-------------|
| `.sum(axis=None)` | Sum of elements | None, 0, 1 |
| `.mean(axis=None)` | Mean of elements | None, 0, 1 |
| `.diagonal(k=0)` | Extract diagonal | N/A |
| `.trace(offset=0)` | Sum of diagonal | N/A |
| `.count_nonzero(axis=None)` | Count nonzeros | None, 0, 1 (CSR/CSC/COO/LIL only) |

**Sources:** [scipy/sparse/tests/test_base.py:679-698](), [scipy/sparse/tests/test_base.py:813-844](), [scipy/sparse/tests/test_base.py:846-857]()

### Shape Manipulation

| Method | Description | Notes |
|--------|-------------|-------|
| `.reshape(shape)` | Change shape | C or F order |
| `.transpose()` | Transpose | Returns new format-specific object |
| `.T` | Transpose property | View where possible |

**Reshape Behavior:**

- Same-size reshape with `copy=False` may return `self`
- Different-size reshape always creates new object
- Negative dimensions (`-1`) infer size automatically
- For `spmatrix`, `.shape` can be set directly; for `sparray`, it's read-only

**Sources:** [scipy/sparse/tests/test_base.py:859-904]()

## Specialized Operations

### Diagonal Operations

```mermaid
graph LR
    subgraph "Diagonal Access"
        diagonal["diagonal(k=0)<br/>Extract k-th diagonal"]
        setdiag["setdiag(values, k=0)<br/>Set k-th diagonal"]
        trace["trace(offset=0)<br/>Sum of diagonal"]
    end
    
    subgraph "Diagonal Matrix"
        dia_create["dia_matrix/array<br/>Efficient diagonal storage"]
    end
    
    diagonal -.->|"Returns"| array["1D NumPy array"]
    setdiag -.->|"Modifies"| sparse["Sparse matrix in place"]
    trace -.->|"Returns"| scalar["Scalar value"]
    
    dia_create -.->|"Optimized for"| diagonal
```

**Sources:** [scipy/sparse/tests/test_base.py:813-844](), [scipy/sparse/tests/test_base.py:906-1006]()

### Type Conversion

| Method | Purpose |
|--------|---------|
| `.astype(dtype)` | Change data dtype |
| `.asfptype()` | Convert to floating point |
| `.real` | Real part (complex matrices) |
| `.imag` | Imaginary part (complex matrices) |

**Sources:** [scipy/sparse/tests/test_base.py:290-300](), [scipy/sparse/tests/test_base.py:803-811]()

## Testing Infrastructure

The sparse matrix testing infrastructure is extensive and follows common patterns across all formats.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Generic Test Base Classes"
        TestCommon["_TestCommon<br/>Common functionality for all formats"]
        MatrixMixin["_MatrixMixin<br/>Additional tests for spmatrix"]
    end
    
    subgraph "Format-Specific Test Classes"
        TestCSR["TestCSR<br/>CSR-specific tests"]
        TestCSC["TestCSC<br/>CSC-specific tests"]
        TestCOO["TestCOO<br/>COO-specific tests"]
        TestLIL["TestLIL<br/>LIL-specific tests"]
        TestDOK["TestDOK<br/>DOK-specific tests"]
        TestDIA["TestDIA<br/>DIA-specific tests"]
        TestBSR["TestBSR<br/>BSR-specific tests"]
    end
    
    subgraph "Test Utilities"
        with_64bit["with_64bit_maxval_limit<br/>Test 32/64-bit paths"]
        toarray["toarray()<br/>Convert to dense for comparison"]
        BinopTester["BinopTester<br/>Test binary operations"]
        ComparisonTester["ComparisonTester<br/>Test comparisons"]
    end
    
    TestCommon --> TestCSR
    TestCommon --> TestCSC
    TestCommon --> TestCOO
    TestCommon --> TestLIL
    TestCommon --> TestDOK
    TestCommon --> TestDIA
    TestCommon --> TestBSR
    
    MatrixMixin --> TestCSR
    MatrixMixin --> TestCSC
    MatrixMixin --> TestCOO
    MatrixMixin --> TestLIL
    MatrixMixin --> TestDOK
    MatrixMixin --> TestDIA
    MatrixMixin --> TestBSR
    
    with_64bit -.->|"Used by"| TestCSR
    with_64bit -.->|"Used by"| TestCSC
    toarray -.->|"Used by"| TestCommon
    BinopTester -.->|"Used by"| TestCommon
    ComparisonTester -.->|"Used by"| TestCommon
```

**Key Testing Components:**

1. **`_TestCommon`** [scipy/sparse/tests/test_base.py:305-678](): Base class with tests applied to all formats
   - Arithmetic operations
   - Comparisons  
   - Shape manipulation
   - Aggregations
   - Type conversions

2. **`_MatrixMixin`** [scipy/sparse/tests/test_base.py:271-301](): Additional tests for `spmatrix` semantics
   - `.getrow()` and `.getcol()` methods
   - Matrix-specific operations

3. **`with_64bit_maxval_limit()` decorator** [scipy/sparse/tests/test_base.py:86-173](): Tests index dtype selection
   - Monkeypatches `get_index_dtype()` to control 32/64-bit threshold
   - Enables testing both code paths

4. **Helper classes** for operator overloading tests:
   - `BinopTester` [scipy/sparse/tests/test_base.py:182-208](): Tests binary operations with custom types
   - `ComparisonTester` [scipy/sparse/tests/test_base.py:245-263](): Tests comparison operations

**Test Data Patterns:**

```python
# Canonical test matrix (used throughout tests)
cls.dat = array([[1, 0, 0, 2], [3, 0, 1, 0], [0, 2, 0, 0]], 'd')
cls.datsp = cls.spcreator(cls.dat)

# Per-dtype test matrices
cls.dat_dtypes = {}
cls.datsp_dtypes = {}
for dtype in supported_dtypes:
    cls.dat_dtypes[dtype] = cls.dat.astype(dtype)
    cls.datsp_dtypes[dtype] = cls.spcreator(cls.dat.astype(dtype))
```

**Sources:** [scipy/sparse/tests/test_base.py:305-340](), [scipy/sparse/tests/test_base.py:271-301](), [scipy/sparse/tests/test_base.py:86-173](), [scipy/sparse/tests/test_base.py:182-263]()

## Module Organization and Deprecation

The `scipy.sparse` module follows SciPy's standard public/private module pattern for API stability.

### Module Structure

```mermaid
graph TB
    subgraph "Public API (Stable)"
        csr_pub["scipy.sparse.csr<br/>Public facade"]
        csc_pub["scipy.sparse.csc<br/>Public facade"]
        coo_pub["scipy.sparse.coo<br/>Public facade"]
        lil_pub["scipy.sparse.lil<br/>Public facade"]
        dok_pub["scipy.sparse.dok<br/>Public facade"]
        dia_pub["scipy.sparse.dia<br/>Public facade"]
        bsr_pub["scipy.sparse.bsr<br/>Public facade"]
        base_pub["scipy.sparse.base<br/>Public facade"]
        compressed_pub["scipy.sparse.compressed<br/>Public facade"]
    end
    
    subgraph "Private Implementation"
        csr_priv["scipy.sparse._csr<br/>Implementation"]
        csc_priv["scipy.sparse._csc<br/>Implementation"]
        coo_priv["scipy.sparse._coo<br/>Implementation"]
        lil_priv["scipy.sparse._lil<br/>Implementation"]
        dok_priv["scipy.sparse._dok<br/>Implementation"]
        dia_priv["scipy.sparse._dia<br/>Implementation"]
        bsr_priv["scipy.sparse._bsr<br/>Implementation"]
        base_priv["scipy.sparse._base<br/>Implementation"]
        compressed_priv["scipy.sparse._compressed<br/>Implementation"]
    end
    
    subgraph "Utilities"
        sputils["scipy.sparse._sputils<br/>get_index_dtype()<br/>Helper functions"]
        sparsetools["scipy.sparse._sparsetools<br/>C++ optimized operations"]
    end
    
    csr_pub -->|"_sub_module_deprecation"| csr_priv
    csc_pub -->|"_sub_module_deprecation"| csc_priv
    coo_pub -->|"_sub_module_deprecation"| coo_priv
    lil_pub -->|"_sub_module_deprecation"| lil_priv
    dok_pub -->|"_sub_module_deprecation"| dok_priv
    dia_pub -->|"_sub_module_deprecation"| dia_priv
    bsr_pub -->|"_sub_module_deprecation"| bsr_priv
    base_pub -->|"_sub_module_deprecation"| base_priv
    compressed_pub -->|"_sub_module_deprecation"| compressed_priv
    
    csr_priv --> sputils
    csc_priv --> sputils
    coo_priv --> sputils
    lil_priv --> sputils
    dok_priv --> sputils
    dia_priv --> sputils
    bsr_priv --> sputils
    
    csr_priv --> sparsetools
    csc_priv --> sparsetools
    bsr_priv --> sparsetools
    compressed_priv --> sparsetools
```

**Public Module Pattern:**

Each public module (e.g., `csr.py`, `csc.py`) is a thin facade that uses `_sub_module_deprecation` to redirect to private implementation modules. This enables:

1. **API Stability**: Public module names remain constant
2. **Gradual Migration**: Imports from submodules emit deprecation warnings
3. **Namespace Cleanup**: Encourages importing from `scipy.sparse` directly

**Example public module structure** [scipy/sparse/csr.py:1-23]():

```python
from scipy._lib.deprecation import _sub_module_deprecation

__all__ = ['csr_matrix', 'isspmatrix_csr', 'spmatrix']

def __getattr__(name):
    return _sub_module_deprecation(
        sub_package="sparse", 
        module="csr",
        private_modules=["_csr"], 
        all=__all__,
        attribute=name
    )
```

**Preferred Import Pattern:**

```python
# Recommended (imports from main namespace)
from scipy.sparse import csr_matrix, csc_array

# Discouraged (submodule imports, will be removed in v2.0.0)
from scipy.sparse.csr import csr_matrix  # DeprecationWarning
```

**Sources:** [scipy/sparse/csr.py:1-23](), [scipy/sparse/csc.py:1-23](), [scipy/sparse/base.py:1-25](), [scipy/sparse/compressed.py:1-21]()

## Memory Efficiency Considerations

Sparse matrices trade memory efficiency for computational complexity. Understanding the memory footprint of each format helps choose the optimal representation.

### Memory Footprint by Format

| Format | Memory Formula | Notes |
|--------|---------------|-------|
| **CSR/CSC** | `nnz * (sizeof(data) + sizeof(idx)) + (nrows+1) * sizeof(idx)` | Compact, ~12-20 bytes per nonzero |
| **BSR** | `nblocks * blocksize² * sizeof(data) + nblocks * sizeof(idx) + (nrows/R+1) * sizeof(idx)` | Efficient for dense blocks |
| **COO** | `nnz * (sizeof(data) + 2*sizeof(idx))` | Extra row array compared to CSR |
| **LIL** | `nrows * sizeof(list) + nnz * (sizeof(data) + sizeof(idx))` | Python object overhead |
| **DOK** | `nnz * sizeof(dict entry)` | Significant Python object overhead |
| **DIA** | `ndiags * min(nrows, ncols) * sizeof(data)` | Stores zeros on diagonals |

**Notes:**
- `nnz`: number of nonzero elements
- `sizeof(data)`: 4 bytes (float32), 8 bytes (float64), 16 bytes (complex128)
- `sizeof(idx)`: 4 bytes (int32), 8 bytes (int64) - managed by `get_index_dtype()`

**Sources:** [scipy/sparse/tests/test_base.py:45-46]()

## Warnings and Efficiency

The sparse module defines custom warning classes for efficiency issues:

- **`SparseEfficiencyWarning`**: Raised when an operation would be more efficient in a different format
- **`SparseWarning`**: Base class for sparse-related warnings

**Common scenarios triggering efficiency warnings:**

1. Setting individual elements in compressed formats (CSR/CSC/BSR)
2. Using operations not optimized for the current format
3. Performing operations that change sparsity structure

**Sources:** [scipy/sparse/base.py:8-14](), [scipy/sparse/compressed.py:8-10](), [scipy/sparse/tests/test_base.py:64](), [scipy/sparse/tests/test_base.py:369-371]()

---

