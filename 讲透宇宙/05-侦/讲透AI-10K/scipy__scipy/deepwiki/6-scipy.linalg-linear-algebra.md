<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 6 scipy.linalg - Linear Algebra · fetched 2026-11-19 -->

# scipy.linalg - Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scipy/linalg/__init__.py](scipy/linalg/__init__.py)
- [scipy/linalg/_basic.py](scipy/linalg/_basic.py)
- [scipy/linalg/_decomp.py](scipy/linalg/_decomp.py)
- [scipy/linalg/_decomp_cholesky.py](scipy/linalg/_decomp_cholesky.py)
- [scipy/linalg/_decomp_lu.py](scipy/linalg/_decomp_lu.py)
- [scipy/linalg/_decomp_qr.py](scipy/linalg/_decomp_qr.py)
- [scipy/linalg/_decomp_qz.py](scipy/linalg/_decomp_qz.py)
- [scipy/linalg/_decomp_schur.py](scipy/linalg/_decomp_schur.py)
- [scipy/linalg/_decomp_svd.py](scipy/linalg/_decomp_svd.py)
- [scipy/linalg/_expm_frechet.py](scipy/linalg/_expm_frechet.py)
- [scipy/linalg/_matfuncs.py](scipy/linalg/_matfuncs.py)
- [scipy/linalg/_solvers.py](scipy/linalg/_solvers.py)
- [scipy/linalg/_special_matrices.py](scipy/linalg/_special_matrices.py)
- [scipy/linalg/basic.py](scipy/linalg/basic.py)
- [scipy/linalg/decomp.py](scipy/linalg/decomp.py)
- [scipy/linalg/decomp_cholesky.py](scipy/linalg/decomp_cholesky.py)
- [scipy/linalg/decomp_lu.py](scipy/linalg/decomp_lu.py)
- [scipy/linalg/decomp_qr.py](scipy/linalg/decomp_qr.py)
- [scipy/linalg/decomp_schur.py](scipy/linalg/decomp_schur.py)
- [scipy/linalg/decomp_svd.py](scipy/linalg/decomp_svd.py)
- [scipy/linalg/misc.py](scipy/linalg/misc.py)
- [scipy/linalg/special_matrices.py](scipy/linalg/special_matrices.py)
- [scipy/linalg/src/_batched_linalg_module.cc](scipy/linalg/src/_batched_linalg_module.cc)
- [scipy/linalg/src/_common_array_utils.hh](scipy/linalg/src/_common_array_utils.hh)
- [scipy/linalg/src/_linalg_inv.hh](scipy/linalg/src/_linalg_inv.hh)
- [scipy/linalg/src/_linalg_solve.hh](scipy/linalg/src/_linalg_solve.hh)
- [scipy/linalg/src/_npymath.hh](scipy/linalg/src/_npymath.hh)
- [scipy/linalg/tests/test_basic.py](scipy/linalg/tests/test_basic.py)
- [scipy/linalg/tests/test_decomp.py](scipy/linalg/tests/test_decomp.py)
- [scipy/linalg/tests/test_decomp_cholesky.py](scipy/linalg/tests/test_decomp_cholesky.py)
- [scipy/linalg/tests/test_matmul_toeplitz.py](scipy/linalg/tests/test_matmul_toeplitz.py)
- [scipy/linalg/tests/test_solve_toeplitz.py](scipy/linalg/tests/test_solve_toeplitz.py)
- [scipy/linalg/tests/test_solvers.py](scipy/linalg/tests/test_solvers.py)
- [scipy/linalg/tests/test_special_matrices.py](scipy/linalg/tests/test_special_matrices.py)

</details>



## Purpose and Scope

The `scipy.linalg` module provides comprehensive linear algebra operations for NumPy arrays. It includes basic operations (solve, inv, det), matrix decompositions (LU, QR, SVD, Cholesky, Schur, eigenvalue), matrix equation solvers (Sylvester, Lyapunov, Riccati), and special matrix constructors. All operations interface with optimized LAPACK/BLAS routines for high performance.

This page provides an overview of the module's architecture and capabilities. For detailed information on specific subsystems, see:
- [Core Linear Algebra Operations](#6.1) - solve, inv, det, and structure detection
- [Matrix Decompositions](#6.2) - eigenvalue, SVD, QR, LU, Cholesky
- [Matrix Equations and LAPACK Integration](#6.3) - Specialized equation solvers

**Note**: While `numpy.linalg` provides similar functions, `scipy.linalg` offers more options, better control over computational methods, and additional specialized solvers.

Sources: [scipy/linalg/__init__.py:1-235]()

## Module Organization

The `scipy.linalg` module follows SciPy's standard 4-layer architecture pattern with public facades delegating to private implementations that call compiled extensions backed by LAPACK/BLAS.

### File Structure by Functionality

```mermaid
graph TB
    subgraph "Public Facades (Deprecated in v2.0)"
        basic["basic.py<br/>solve, inv, det"]
        decomp["decomp.py<br/>eig, eigvals"]
        decomp_chol["decomp_cholesky.py"]
        decomp_lu["decomp_lu.py"]
        decomp_qr["decomp_qr.py"]
        decomp_svd["decomp_svd.py"]
        decomp_schur["decomp_schur.py"]
        special["special_matrices.py"]
    end
    
    subgraph "Private Python Implementations"
        _basic["_basic.py<br/>solve(), solve0(), inv()"]
        _decomp["_decomp.py<br/>eig(), eigvals(), eigh()"]
        _decomp_chol["_decomp_cholesky.py"]
        _decomp_lu["_decomp_lu.py"]
        _decomp_qr["_decomp_qr.py"]
        _decomp_svd["_decomp_svd.py"]
        _decomp_schur["_decomp_schur.py"]
        _solvers["_solvers.py<br/>Sylvester, Lyapunov, Riccati"]
        _special["_special_matrices.py"]
    end
    
    subgraph "Compiled Extensions"
        batched_cc["_batched_linalg.cc<br/>Batched solve & inv<br/>C++ with LAPACK calls"]
        inv_hh["_linalg_inv.hh<br/>Template implementations"]
        solve_hh["_linalg_solve.hh<br/>Template implementations"]
        utils_hh["_common_array_utils.hh<br/>LAPACK prototypes"]
    end
    
    subgraph "External Libraries"
        lapack["LAPACK<br/>gesv, getrf, getrs<br/>posv, sysv, hesv<br/>geev, gesvd"]
        blas["BLAS<br/>gemm, gemv<br/>trmm, trsm"]
    end
    
    basic --> _basic
    decomp --> _decomp
    decomp_chol --> _decomp_chol
    decomp_lu --> _decomp_lu
    decomp_qr --> _decomp_qr
    decomp_svd --> _decomp_svd
    
    _basic --> batched_cc
    _basic -.->|"lapack.get_lapack_funcs()"| lapack
    _decomp -.-> lapack
    _decomp_chol -.-> lapack
    _decomp_lu -.-> lapack
    _decomp_qr -.-> lapack
    _decomp_svd -.-> lapack
    _solvers -.-> lapack
    
    batched_cc --> inv_hh
    batched_cc --> solve_hh
    inv_hh --> utils_hh
    solve_hh --> utils_hh
    utils_hh --> lapack
    utils_hh --> blas
```

**Key architectural patterns:**

1. **Public/Private Module Split**: Public modules (e.g., `basic.py`) use `_sub_module_deprecation` to delegate to private modules (e.g., `_basic.py`). This enables API evolution without breaking user code.

2. **Python-to-C++ Boundary**: The `_batched_linalg` module (C++ extension) handles batched operations efficiently, while Python code handles validation, structure detection, and dispatching.

3. **LAPACK Integration**: Functions use `get_lapack_funcs()` from `lapack.py` to retrieve the appropriate LAPACK routine based on array dtype.

Sources: [scipy/linalg/__init__.py:1-235](), [scipy/linalg/basic.py:1-24](), [scipy/linalg/_basic.py:1-24](), [scipy/linalg/src/_batched_linalg_module.cc:1-100]()

## Core Linear Algebra Operations

### The `solve()` Function with Automatic Structure Detection

The `solve()` function solves `A @ x = b` with automatic detection of matrix structure to select the optimal LAPACK routine. The new batched implementation supports N-D arrays.

```mermaid
graph TB
    solve_entry["solve(a, b, ...)<br/>[_basic.py:96]"]
    
    validate["Validate inputs<br/>Check finite, alignment<br/>Broadcast batch dimensions<br/>[_basic.py:233-270]"]
    
    structure_check{"assume_a<br/>provided?"}
    
    detect["_find_matrix_structure()<br/>[_basic.py:44-63]"]
    
    subgraph "Structure Detection Logic"
        bandwidth_check["bandwidth(a)<br/>Count non-zero bands"]
        diagonal{"All off-diagonals<br/>zero?"}
        triangular{"One side<br/>zero?"}
        tridiag{"±1 bands<br/>only?"}
        symm_check["issymmetric(a)<br/>ishermitian(a)"]
    end
    
    structure_map["Map to integer code:<br/>diagonal=11<br/>tridiagonal=31<br/>triangular=21/22<br/>pos=101, sym=201, her=211<br/>general=0<br/>[_basic.py:219-229]"]
    
    batched_solve["_batched_linalg._solve()<br/>C++ implementation<br/>[_batched_linalg.cc]"]
    
    subgraph "C++ Solver Dispatch"
        cpp_diag["Diagonal: b/diag(A)"]
        cpp_tri["Triangular: trtrs"]
        cpp_tridag["Tridiagonal: gttrf+gttrs"]
        cpp_posdef["Pos. Def.: potrf+potrs"]
        cpp_symm["Symmetric: sytrf+sytrs"]
        cpp_herm["Hermitian: hetrf+hetrs"]
        cpp_general["General: getrf+getrs"]
    end
    
    error_check["Check errors<br/>Singular? Ill-conditioned?<br/>[_basic.py:286-287]"]
    
    solve_entry --> validate
    validate --> structure_check
    structure_check -->|No| detect
    structure_check -->|Yes| structure_map
    detect --> bandwidth_check
    bandwidth_check --> diagonal
    diagonal -->|Yes| structure_map
    diagonal -->|No| triangular
    triangular -->|Yes| structure_map
    triangular -->|No| tridiag
    tridiag -->|Yes| structure_map
    tridiag -->|No| symm_check
    symm_check --> structure_map
    structure_map --> batched_solve
    batched_solve --> cpp_diag
    batched_solve --> cpp_tri
    batched_solve --> cpp_tridag
    batched_solve --> cpp_posdef
    batched_solve --> cpp_symm
    batched_solve --> cpp_herm
    batched_solve --> cpp_general
    cpp_diag --> error_check
    cpp_tri --> error_check
    cpp_tridag --> error_check
    cpp_posdef --> error_check
    cpp_symm --> error_check
    cpp_herm --> error_check
    cpp_general --> error_check
```

**Structure detection functions:**
- `bandwidth()`: Returns `(lower_band, upper_band)` by counting non-zero off-diagonals
- `issymmetric()`: Checks if `A == A.T` 
- `ishermitian()`: Checks if `A == A.conj().T`

These are implemented in Cython at [scipy/linalg/_cythonized_array_utils.pyx]() for performance.

Sources: [scipy/linalg/_basic.py:96-292](), [scipy/linalg/_basic.py:44-63](), [scipy/linalg/_cythonized_array_utils.py:18-19]()

### Matrix Inversion with Structure-Specific Methods

The `inv()` function inverts matrices using structure-specific LAPACK routines, similar to `solve()`:

| Structure | LAPACK Routines | Implementation |
|-----------|----------------|----------------|
| **Diagonal** | Manual `1/diag(A)` | [_linalg_inv.hh:163-194]() |
| **Triangular** | `trtri` + `trcon` | [_linalg_inv.hh:136-159]() |
| **Positive Definite** | `potrf` + `potri` + `pocon` | [_linalg_inv.hh:54-85]() |
| **Symmetric** | `sytrf` + `sytri` + `sycon` | [_linalg_inv.hh:88-132]() |
| **Hermitian** | `hetrf` + `hetri` + `hecon` | [_linalg_inv.hh:88-132]() |
| **General** | `getrf` + `getri` + `gecon` | [_linalg_inv.hh:16-47]() |

Each path computes both the inverse and the reciprocal condition number (`rcond`) to detect ill-conditioning.

Sources: [scipy/linalg/_basic.py:1026-1111](), [scipy/linalg/src/_linalg_inv.hh:1-260]()

### Batched Operations Infrastructure

The C++ `_batched_linalg` module processes N-D arrays as batches of 2-D slices:

```mermaid
graph LR
    subgraph "Python Side"
        py_solve["solve(A, b)<br/>A: (..., N, N)<br/>b: (..., N, M)"]
        py_validate["Validation & broadcasting<br/>[_basic.py:233-270]"]
    end
    
    subgraph "C++ Module [_batched_linalg.cc]"
        cpp_entry["_solve(a, b, structure, lower, trans)<br/>[line 98]"]
        cpp_loop["Loop over batch dimensions<br/>outer_size = prod(shape[:-2])<br/>[_linalg_solve.hh:147-152]"]
        cpp_slice["Process single slice<br/>solve_slice_*(N, data, ...)<br/>[_linalg_solve.hh:16-134]"]
        status["Collect SliceStatus<br/>is_singular, rcond, lapack_info<br/>[_common_array_utils.hh:449-455]"]
    end
    
    subgraph "LAPACK"
        getrf["getrf: LU factorization"]
        getrs["getrs: Solve with LU"]
        gecon["gecon: Condition number"]
    end
    
    py_solve --> py_validate
    py_validate --> cpp_entry
    cpp_entry --> cpp_loop
    cpp_loop --> cpp_slice
    cpp_slice --> getrf
    cpp_slice --> getrs
    cpp_slice --> gecon
    cpp_slice --> status
    status --> py_validate
```

**Key data structures:**

```cpp
// [_common_array_utils.hh:449-455]
struct SliceStatus {
    Py_ssize_t lapack_info;
    double rcond;
    bool is_singular;
    bool is_ill_conditioned;
};

using SliceStatusVec = std::vector<SliceStatus>;
```

The C++ layer processes each slice independently, collects error/warning information in `SliceStatusVec`, and returns it to Python for error/warning emission via `_format_emit_errors_warnings()`.

Sources: [scipy/linalg/src/_batched_linalg_module.cc:1-250](), [scipy/linalg/src/_linalg_solve.hh:1-200](), [scipy/linalg/src/_common_array_utils.hh:449-455](), [scipy/linalg/_basic.py:66-94]()

## Matrix Decompositions

### Eigenvalue Problems

The eigenvalue problem solvers are organized by problem type:

| Function | Problem Type | LAPACK Driver | Notes |
|----------|-------------|---------------|-------|
| `eig(A)` | General | `geev` | Returns eigenvalues and eigenvectors |
| `eig(A, B)` | Generalized | `ggev` | Solves `A @ v = λ @ B @ v` |
| `eigh(A)` | Symmetric/Hermitian | `syev`/`heev`, `syevd`/`heevd`, `syevr`/`heevr` | User selects driver |
| `eig_banded(A)` | Banded symmetric/Hermitian | `sbev`/`hbev`, `sbevd`/`hbevd`, `sbevx`/`hbevx` | Exploits band structure |
| `eigh_tridiagonal(d, e)` | Tridiagonal | `sterf`, `stev`, `stevd`, `stebz`, `stemr` | Multiple drivers available |

**Driver selection for `eigh()`:**

```python
# [_decomp.py:600-900]
driver_map = {
    None: 'auto',  # Selects evr if available, else ev
    'ev': 'syev/heev',      # QR algorithm
    'evd': 'syevd/heevd',   # Divide-and-conquer (faster for large N)
    'evr': 'syevr/heevr',   # RRR algorithm (can do subset)
    'evx': 'syevx/heevx',   # bisection/inverse iteration (subset only)
    'gv': 'sygv/hegv',      # Generalized (type 1, 2, or 3)
    'gvd': 'sygvd/hegvd',   # Generalized divide-and-conquer
    'gvx': 'sygvx/hegvx',   # Generalized bisection
}
```

The `evr` driver is generally fastest and can compute subsets via `subset_by_index` or `subset_by_value`.

Sources: [scipy/linalg/_decomp.py:1-1500]()

### QR, LU, SVD, and Cholesky Decompositions

```mermaid
graph TB
    subgraph "QR Decomposition [_decomp_qr.py]"
        qr_entry["qr(A, mode='full')"]
        qr_mode{"mode?"}
        qr_full["Full: Q (M, M), R (M, N)<br/>geqrf + orgqr/ungqr"]
        qr_econ["Economic: Q (M, K), R (K, N)<br/>K = min(M, N)"]
        qr_raw["Raw: H, tau<br/>geqrf only"]
        qr_r["R only: geqrf"]
        
        qr_entry --> qr_mode
        qr_mode -->|"'full'"| qr_full
        qr_mode -->|"'economic'"| qr_econ
        qr_mode -->|"'raw'"| qr_raw
        qr_mode -->|"'r'"| qr_r
    end
    
    subgraph "LU Decomposition [_decomp_lu.py]"
        lu_entry["lu(A, permute_l=True)"]
        lu_perm{"permute_l?"}
        lu_true["Returns: P @ L, U<br/>getrf + permutation"]
        lu_false["Returns: P, L, U<br/>getrf + lu_dispatcher"]
        
        lu_entry --> lu_perm
        lu_perm -->|True| lu_true
        lu_perm -->|False| lu_false
    end
    
    subgraph "SVD [_decomp_svd.py]"
        svd_entry["svd(A, lapack_driver='gesdd')"]
        svd_driver{"driver?"}
        svd_gesdd["gesdd: Divide-and-conquer<br/>Fast, more memory"]
        svd_gesvd["gesvd: QR iteration<br/>Slower, less memory"]
        
        svd_entry --> svd_driver
        svd_driver -->|"'gesdd'"| svd_gesdd
        svd_driver -->|"'gesvd'"| svd_gesvd
    end
    
    subgraph "Cholesky [_decomp_cholesky.py]"
        chol_entry["cholesky(A, lower=False)"]
        chol_check["Check: A = A.T and<br/>all eigenvalues > 0"]
        chol_potrf["potrf: Cholesky factor<br/>Returns L or U"]
        
        chol_entry --> chol_check
        chol_check --> chol_potrf
    end
```

**Key differences from `numpy.linalg`:**

- **QR modes**: SciPy offers `'raw'` mode returning Householder reflectors directly
- **LU permutation**: Control over permutation matrix format via `permute_l`
- **SVD driver**: Choice between `gesdd` (faster) and `gesvd` (more robust)
- **Cholesky lower/upper**: Explicitly control triangular factor orientation

Sources: [scipy/linalg/_decomp_qr.py:1-500](), [scipy/linalg/_decomp_lu.py:1-400](), [scipy/linalg/_decomp_svd.py:1-600](), [scipy/linalg/_decomp_cholesky.py:1-400]()

## Matrix Equation Solvers

The `_solvers.py` module provides specialized solvers for matrix equations:

### Solver Functions and Algorithms

| Function | Equation | Algorithm | Implementation |
|----------|----------|-----------|----------------|
| `solve_sylvester(A, B, Q)` | `A @ X + X @ B = Q` | Bartels-Stewart (Schur + trsyl) | [_solvers.py:32-113]() |
| `solve_continuous_lyapunov(A, Q)` | `A @ X + X @ A.H = Q` | Bartels-Stewart (calls Sylvester) | [_solvers.py:117-213]() |
| `solve_discrete_lyapunov(A, Q)` | `A @ X @ A.H - X + Q = 0` | Direct or bilinear transform | [_solvers.py:251-339]() |
| `solve_continuous_are(A, B, Q, R)` | `X @ A + A.H @ X - X @ B @ R^-1 @ B.H @ X + Q = 0` | Schur/eigenvector method | [_solvers.py:342-600]() |
| `solve_discrete_are(A, B, Q, R)` | `A.H @ X @ A - X - A.H @ X @ B @ (R + B.H @ X @ B)^-1 @ B.H @ X @ A + Q = 0` | Schur/eigenvector method | [_solvers.py:603-900]() |

**Bartels-Stewart Algorithm for Sylvester:**

```mermaid
graph LR
    input["Input: A, B, Q"]
    schur_a["Schur(A) = U.T @ R @ U"]
    schur_b["Schur(B) = V.T @ S @ V"]
    transform["F = U.T @ Q @ V"]
    trsyl["trsyl: Solve<br/>R @ Y + Y @ S.T = F"]
    backtransform["X = U @ Y @ V.T"]
    output["Output: X"]
    
    input --> schur_a
    input --> schur_b
    input --> transform
    schur_a --> transform
    schur_b --> transform
    transform --> trsyl
    trsyl --> backtransform
    schur_a --> backtransform
    schur_b --> backtransform
    backtransform --> output
```

The Schur decompositions reduce the problem to a triangular system solvable by LAPACK's `trsyl` routine.

Sources: [scipy/linalg/_solvers.py:1-900]()

## LAPACK Integration and Workspace Management

All decomposition and solver functions use LAPACK via the `lapack` module's interface:

### Getting LAPACK Functions

```python
# [_basic.py:487-489]
from .lapack import get_lapack_funcs

gecon, getrf, getrs = get_lapack_funcs(('gecon', 'getrf', 'getrs'), (a1, b1))
```

The `get_lapack_funcs()` function:
1. Determines the appropriate dtype prefix (`s`/`d`/`c`/`z` for float32/float64/complex64/complex128)
2. Returns the corresponding LAPACK wrapper function
3. Handles ILP64 vs LP64 BLAS/LAPACK interfaces automatically

### Workspace Queries

LAPACK routines often require workspace arrays. SciPy queries the optimal size:

```python
# [_decomp_qr.py:50-60]
from .lapack import _compute_lwork

# Query optimal workspace size
qr, = get_lapack_funcs(('geqrf',), (a1,))
lwork = _compute_lwork(qr, m, n)

# Call with optimal workspace
qr, tau, work, info = qr(a1, lwork=lwork, overwrite_a=overwrite_a)
```

The `_compute_lwork()` utility calls the LAPACK function with `lwork=-1` to query the optimal size, then scales it by a safety factor (typically 1.01) to ensure sufficient space.

Sources: [scipy/linalg/lapack.py:1-100](), [scipy/linalg/_basic.py:487-561](), [scipy/linalg/_decomp_qr.py:50-100]()

## Special Matrices and Utilities

The module provides constructors for special matrices:

| Function | Matrix Type | Use Case |
|----------|------------|----------|
| `toeplitz(c, r)` | Toeplitz | Constant diagonals, signal processing |
| `circulant(c)` | Circulant | Convolution matrices, FFT diagonalizable |
| `hankel(c, r)` | Hankel | Anti-diagonals constant |
| `hadamard(n)` | Hadamard | Orthogonal, `H @ H.T = n * I` |
| `companion(a)` | Companion | Polynomial root finding |
| `block_diag(*arrs)` | Block diagonal | Combining independent systems |
| `hilbert(n)` | Hilbert | Ill-conditioned test matrices |
| `pascal(n)` | Pascal | Binomial coefficients |

The `block_diag()` function supports array API compatibility and batched operations:

```python
# [_special_matrices.py:147-216]
@make_xp_test_case(block_diag)
class TestBlockDiag:
    def test_basic(self, xp):
        # Works with NumPy, CuPy, JAX, etc.
        x = block_diag(xp.eye(2), xp.asarray([[1, 2], [3, 4]]))
```

Sources: [scipy/linalg/_special_matrices.py:1-700](), [scipy/linalg/tests/test_special_matrices.py:147-216]()

## Error Handling and Warnings

The module provides structured error reporting:

### Exception Types

```python
# [_misc.py:1-50]
class LinAlgError(Exception):
    """Generic linear algebra error (e.g., singular matrix)"""
    
class LinAlgWarning(RuntimeWarning):
    """Warning for ill-conditioned matrices"""
```

### Condition Number Checking

All solve/inverse operations compute the reciprocal condition number (`rcond`):

```python
# [_basic.py:28-41]
def _solve_check(n, info, lamch=None, rcond=None):
    if info < 0:
        raise ValueError(f'LAPACK reported illegal value in {-info}-th argument.')
    elif 0 < info or rcond == 0:
        raise LinAlgError('Matrix is singular.')
    
    if lamch is None:
        return
    E = lamch('E')  # Machine epsilon
    if not (rcond >= E):
        warn(f'Ill-conditioned matrix (rcond={rcond:.6g}): '
             'result may not be accurate.', LinAlgWarning, stacklevel=3)
```

The condition number `cond(A) = 1/rcond` indicates sensitivity to perturbations:
- `rcond ≈ 1`: Well-conditioned
- `rcond < ε`: Ill-conditioned (warning issued)
- `rcond = 0`: Singular (exception raised)

Sources: [scipy/linalg/_misc.py:1-50](), [scipy/linalg/_basic.py:28-41]()

## Testing Infrastructure

The test suite validates all operations across multiple dtypes and matrix structures:

### Test Organization

```mermaid
graph TB
    subgraph "Basic Operations Tests [test_basic.py]"
        test_solve["TestSolve<br/>20+ test methods<br/>1600+ lines"]
        test_inv["TestInv"]
        test_det["TestDet"]
        test_lstsq["TestLstsq"]
        test_banded["TestSolveBanded<br/>TestSolveHBanded"]
    end
    
    subgraph "Decomposition Tests [test_decomp.py]"
        test_eig["TestEig<br/>TestEigVals"]
        test_eigh["TestEigh"]
        test_svd["TestSVD"]
        test_qr["TestQR"]
        test_lu["TestLU"]
        test_banded_eig["TestEigBanded<br/>TestEigTridiagonal"]
    end
    
    subgraph "Solver Tests [test_solvers.py]"
        test_lyap["TestSolveLyapunov"]
        test_care["TestSolveContinuousAre<br/>20 Carex benchmark cases"]
        test_dare["TestSolveDiscreteAre"]
    end
    
    subgraph "Test Strategies"
        parametric["@pytest.mark.parametrize<br/>dtype: float32/64, complex64/128"]
        reference["Compare to NumPy/MATLAB/Boost"]
        properties["Mathematical properties<br/>A @ inv(A) ≈ I<br/>A @ V = V @ D"]
        edge_cases["Empty arrays, 1x1, singular"]
    end
    
    test_solve --> parametric
    test_eig --> reference
    test_care --> properties
    test_banded --> edge_cases
```

**Example parametrized test:**

```python
# [test_basic.py:192-207]
@pytest.mark.parametrize('dt_ab', [int, float, np.float32, complex, np.complex64])
@pytest.mark.parametrize('dt_b', [int, float, np.float32, complex, np.complex64])
def test_empty(self, dt_ab, dt_b):
    ab = np.array([[]], dtype=dt_ab)
    b = np.array([], dtype=dt_b)
    x = solve_banded((0, 0), ab, b)
    
    assert x.shape == (0,)
    assert x.dtype == solve(np.eye(1, dtype=dt_ab), 
                            np.ones(1, dtype=dt_b)).dtype
```

### Carex Benchmark Suite for Algebraic Riccati Equations

The Carex collection ([test_solvers.py:139-307]()) provides 20 challenging test cases for continuous-time algebraic Riccati equations with known solutions, including ill-conditioned and near-singular cases.

Sources: [scipy/linalg/tests/test_basic.py:1-2000](), [scipy/linalg/tests/test_decomp.py:1-3000](), [scipy/linalg/tests/test_solvers.py:1-1000]()

---

