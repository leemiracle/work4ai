<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 2 Common Architecture Patterns · fetched 2026-11-19 -->

# Common Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/_static/tutorial_stft_sliding_win_start.svg](doc/source/_static/tutorial_stft_sliding_win_start.svg)
- [doc/source/_static/tutorial_stft_sliding_win_stop.svg](doc/source/_static/tutorial_stft_sliding_win_stop.svg)
- [doc/source/tutorial/examples/signal_Filtering_firwin2_example.py](doc/source/tutorial/examples/signal_Filtering_firwin2_example.py)
- [doc/source/tutorial/examples/signal_Filtering_firwin_example.py](doc/source/tutorial/examples/signal_Filtering_firwin_example.py)
- [doc/source/tutorial/stats/continuous_studentized_range.rst](doc/source/tutorial/stats/continuous_studentized_range.rst)
- [scipy/_lib/_array_api.py](scipy/_lib/_array_api.py)
- [scipy/_lib/_util.py](scipy/_lib/_util.py)
- [scipy/_lib/tests/test__util.py](scipy/_lib/tests/test__util.py)
- [scipy/_lib/tests/test_array_api.py](scipy/_lib/tests/test_array_api.py)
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
- [scipy/signal/__init__.py](scipy/signal/__init__.py)
- [scipy/signal/_arraytools.py](scipy/signal/_arraytools.py)
- [scipy/signal/_delegators.py](scipy/signal/_delegators.py)
- [scipy/signal/_filter_design.py](scipy/signal/_filter_design.py)
- [scipy/signal/_fir_filter_design.py](scipy/signal/_fir_filter_design.py)
- [scipy/signal/_lti_conversion.py](scipy/signal/_lti_conversion.py)
- [scipy/signal/_ltisys.py](scipy/signal/_ltisys.py)
- [scipy/signal/_polyutils.py](scipy/signal/_polyutils.py)
- [scipy/signal/_savitzky_golay.py](scipy/signal/_savitzky_golay.py)
- [scipy/signal/_short_time_fft.py](scipy/signal/_short_time_fft.py)
- [scipy/signal/_signaltools.py](scipy/signal/_signaltools.py)
- [scipy/signal/_spectral_py.py](scipy/signal/_spectral_py.py)
- [scipy/signal/_spline_filters.py](scipy/signal/_spline_filters.py)
- [scipy/signal/_support_alternative_backends.py](scipy/signal/_support_alternative_backends.py)
- [scipy/signal/_waveforms.py](scipy/signal/_waveforms.py)
- [scipy/signal/_wavelets.py](scipy/signal/_wavelets.py)
- [scipy/signal/bsplines.py](scipy/signal/bsplines.py)
- [scipy/signal/filter_design.py](scipy/signal/filter_design.py)
- [scipy/signal/fir_filter_design.py](scipy/signal/fir_filter_design.py)
- [scipy/signal/lti_conversion.py](scipy/signal/lti_conversion.py)
- [scipy/signal/ltisys.py](scipy/signal/ltisys.py)
- [scipy/signal/signaltools.py](scipy/signal/signaltools.py)
- [scipy/signal/spectral.py](scipy/signal/spectral.py)
- [scipy/signal/tests/_scipy_spectral_test_shim.py](scipy/signal/tests/_scipy_spectral_test_shim.py)
- [scipy/signal/tests/test_array_tools.py](scipy/signal/tests/test_array_tools.py)
- [scipy/signal/tests/test_bsplines.py](scipy/signal/tests/test_bsplines.py)
- [scipy/signal/tests/test_cont2discrete.py](scipy/signal/tests/test_cont2discrete.py)
- [scipy/signal/tests/test_dltisys.py](scipy/signal/tests/test_dltisys.py)
- [scipy/signal/tests/test_filter_design.py](scipy/signal/tests/test_filter_design.py)
- [scipy/signal/tests/test_fir_filter_design.py](scipy/signal/tests/test_fir_filter_design.py)
- [scipy/signal/tests/test_ltisys.py](scipy/signal/tests/test_ltisys.py)
- [scipy/signal/tests/test_max_len_seq.py](scipy/signal/tests/test_max_len_seq.py)
- [scipy/signal/tests/test_savitzky_golay.py](scipy/signal/tests/test_savitzky_golay.py)
- [scipy/signal/tests/test_short_time_fft.py](scipy/signal/tests/test_short_time_fft.py)
- [scipy/signal/tests/test_signaltools.py](scipy/signal/tests/test_signaltools.py)
- [scipy/signal/tests/test_spectral.py](scipy/signal/tests/test_spectral.py)
- [scipy/signal/tests/test_splines.py](scipy/signal/tests/test_splines.py)
- [scipy/signal/tests/test_waveforms.py](scipy/signal/tests/test_waveforms.py)
- [scipy/signal/tests/test_wavelets.py](scipy/signal/tests/test_wavelets.py)
- [scipy/signal/tests/test_windows.py](scipy/signal/tests/test_windows.py)
- [scipy/signal/waveforms.py](scipy/signal/waveforms.py)
- [scipy/signal/wavelets.py](scipy/signal/wavelets.py)
- [scipy/signal/windows/__init__.py](scipy/signal/windows/__init__.py)
- [scipy/signal/windows/_windows.py](scipy/signal/windows/_windows.py)
- [scipy/signal/windows/windows.py](scipy/signal/windows/windows.py)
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
- [scipy/stats/_axis_nan_policy.py](scipy/stats/_axis_nan_policy.py)
- [scipy/stats/_binned_statistic.py](scipy/stats/_binned_statistic.py)
- [scipy/stats/_hypotests.py](scipy/stats/_hypotests.py)
- [scipy/stats/_kde.py](scipy/stats/_kde.py)
- [scipy/stats/_mannwhitneyu.py](scipy/stats/_mannwhitneyu.py)
- [scipy/stats/_morestats.py](scipy/stats/_morestats.py)
- [scipy/stats/_mstats_basic.py](scipy/stats/_mstats_basic.py)
- [scipy/stats/_mstats_extras.py](scipy/stats/_mstats_extras.py)
- [scipy/stats/_resampling.py](scipy/stats/_resampling.py)
- [scipy/stats/_stats.pxd](scipy/stats/_stats.pxd)
- [scipy/stats/_stats.pyx](scipy/stats/_stats.pyx)
- [scipy/stats/_stats_mstats_common.py](scipy/stats/_stats_mstats_common.py)
- [scipy/stats/_stats_py.py](scipy/stats/_stats_py.py)
- [scipy/stats/_wilcoxon.py](scipy/stats/_wilcoxon.py)
- [scipy/stats/kde.py](scipy/stats/kde.py)
- [scipy/stats/morestats.py](scipy/stats/morestats.py)
- [scipy/stats/mstats_basic.py](scipy/stats/mstats_basic.py)
- [scipy/stats/mstats_extras.py](scipy/stats/mstats_extras.py)
- [scipy/stats/stats.py](scipy/stats/stats.py)
- [scipy/stats/tests/data/studentized_range_mpmath_ref.json](scipy/stats/tests/data/studentized_range_mpmath_ref.json)
- [scipy/stats/tests/test_axis_nan_policy.py](scipy/stats/tests/test_axis_nan_policy.py)
- [scipy/stats/tests/test_binned_statistic.py](scipy/stats/tests/test_binned_statistic.py)
- [scipy/stats/tests/test_hypotests.py](scipy/stats/tests/test_hypotests.py)
- [scipy/stats/tests/test_kdeoth.py](scipy/stats/tests/test_kdeoth.py)
- [scipy/stats/tests/test_morestats.py](scipy/stats/tests/test_morestats.py)
- [scipy/stats/tests/test_mstats_basic.py](scipy/stats/tests/test_mstats_basic.py)
- [scipy/stats/tests/test_mstats_extras.py](scipy/stats/tests/test_mstats_extras.py)
- [scipy/stats/tests/test_resampling.py](scipy/stats/tests/test_resampling.py)
- [scipy/stats/tests/test_stats.py](scipy/stats/tests/test_stats.py)

</details>



## Purpose and Scope

This document describes the cross-cutting architectural patterns used throughout the SciPy codebase. These patterns provide consistency across modules and enable key capabilities:

- **API Stability**: Refactoring implementations without breaking user code
- **Multi-Backend Support**: Working with NumPy, CuPy, JAX, PyTorch, and Dask arrays
- **Performance Optimization**: Progressive implementation from Python to Fortran
- **Consistent Testing**: Systematic validation across backends and edge cases

For module-specific architectures, see:
- Statistical functions implementation: [3.1](#3.1)
- Distribution framework patterns: [3.2](#3.2)
- Signal processing architecture: [4](#4)
- Linear algebra operations: [6](#6)

---

## Public/Private Module Organization

Nearly all SciPy modules follow a consistent 4-layer architecture that separates stable public APIs from implementation details that can be refactored.

### The Facade Pattern

SciPy uses a facade pattern where public modules act as thin wrappers that delegate to private implementation modules. This enables API stability during internal refactoring.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Layer_1[Layer 1: Public API Facade]"
        stats_py["scipy.stats.stats"]
        morestats["scipy.stats.morestats"]
        signaltools["scipy.signal.signaltools"]
        filter_design["scipy.signal.filter_design"]
        linalg_basic["scipy.linalg.basic"]
        sparse_coo["scipy.sparse.coo"]
    end
    
    subgraph "Layer_2[Layer 2: Private Implementation]"
        _stats_py["scipy.stats._stats_py"]
        _morestats["scipy.stats._morestats"]
        _signaltools["scipy.signal._signaltools"]
        _filter_design["scipy.signal._filter_design"]
        _basic["scipy.linalg._basic"]
        _coo["scipy.sparse._coo"]
    end
    
    subgraph "Layer_3[Layer 3: Compiled Extensions]"
        stats_pyx["scipy.stats._stats.pyx"]
        sigtools["scipy.signal._sigtools"]
        batched_linalg["scipy.linalg._batched_linalg.cc"]
        sparsetools["scipy.sparse._sparsetools"]
    end
    
    subgraph "Layer_4[Layer 4: External Libraries]"
        lapack["LAPACK/BLAS"]
        fitpack["FITPACK"]
        highs["HiGHS"]
    end
    
    stats_py -->|"_sub_module_deprecation"| _stats_py
    morestats -->|"_sub_module_deprecation"| _morestats
    signaltools -->|"_sub_module_deprecation"| _signaltools
    filter_design -->|"_sub_module_deprecation"| _filter_design
    linalg_basic -->|"_sub_module_deprecation"| _basic
    sparse_coo -->|"_sub_module_deprecation"| _coo
    
    _stats_py --> stats_pyx
    _signaltools --> sigtools
    _basic --> batched_linalg
    _coo --> sparsetools
    
    batched_linalg --> lapack
    _basic --> lapack
```

**Public Module Template**

Every public module follows this standard structure:

```python
# scipy/stats/stats.py
from scipy._lib.deprecation import _sub_module_deprecation

__all__ = ['gmean', 'hmean', 'pearsonr', 'spearmanr', ...]

def __dir__():
    return __all__

def __getattr__(name):
    return _sub_module_deprecation(
        sub_package="stats",
        module="stats",
        private_modules=["_stats_py", "_mgc"],
        all=__all__,
        attribute=name
    )
```

**Key Characteristics**

1. **Explicit `__all__`**: Lists all public symbols exported by the module
2. **`__getattr__` Hook**: Intercepts attribute access and delegates to private modules
3. **Deprecation Warning**: Issues `FutureWarning` when importing from public module paths
4. **Zero Implementation**: Public modules contain no actual implementation code

**Benefits**

| Benefit | Description |
|---------|-------------|
| **API Stability** | Public paths remain stable while internals reorganize |
| **Gradual Migration** | Users warned but not broken during v1.x → v2.0 transition |
| **Clear Separation** | Leading underscore marks implementation as private |
| **Future Flexibility** | Internal structure can change without affecting users |

Sources: [scipy/stats/stats.py:1-42](), [scipy/signal/signaltools.py:1-28](), [scipy/linalg/basic.py:1-24](), [scipy/sparse/compressed.py:1-21](), [scipy/sparse/coo.py:1-23](), [scipy/sparse/lil.py:1-23]()

---

## Deprecation Infrastructure

### The `_sub_module_deprecation` Mechanism

The `_sub_module_deprecation` function provides the core deprecation logic that enables smooth API transitions.

**Control Flow**

```mermaid
graph LR
    User["User imports:<br/>scipy.stats.stats.pearsonr"]
    GetAttr["__getattr__<br/>triggered"]
    SubModDep["_sub_module_deprecation<br/>called"]
    Warning["FutureWarning<br/>issued"]
    Import["Import from<br/>_stats_py"]
    Return["Return<br/>function"]
    
    User --> GetAttr
    GetAttr --> SubModDep
    SubModDep --> Warning
    SubModDep --> Import
    Import --> Return
```

**How It Works**

When a user accesses `scipy.stats.stats.pearsonr`:

1. Python's `__getattr__` is invoked on the `stats` module
2. `_sub_module_deprecation` is called with module metadata
3. A `FutureWarning` is issued explaining the migration path
4. The actual function is imported from `_stats_py` and returned
5. Subsequent accesses bypass the hook (Python caches attribute lookups)

**Configuration Parameters**

```python
_sub_module_deprecation(
    sub_package="stats",           # Subpackage name
    module="stats",                # Public module name
    private_modules=["_stats_py"], # Where to find implementation
    all=__all__,                   # List of public symbols
    attribute=name                 # Symbol being accessed
)
```

**Usage Across SciPy**

This pattern is used in:

- **scipy.stats**: [scipy/stats/stats.py:38-41](), [scipy/stats/morestats.py:24-27](), [scipy/stats/mstats_basic.py:39-42]()
- **scipy.signal**: [scipy/signal/signaltools.py:24-27](), [scipy/signal/filter_design.py:25-28](), [scipy/signal/ltisys.py:23-25]()
- **scipy.linalg**: [scipy/linalg/basic.py:20-23](), [scipy/linalg/decomp.py:20-23]()
- **scipy.sparse**: [scipy/sparse/compressed.py:17-20](), [scipy/sparse/base.py:22-24](), [scipy/sparse/coo.py:20-22](), [scipy/sparse/csr.py:17-19](), [scipy/sparse/dok.py:17-19](), [scipy/sparse/lil.py:19-22]()

**Migration Path**

The warning message guides users:

```
Importing from scipy.stats.stats is deprecated.
Use scipy.stats.pearsonr instead.
```

This enables a multi-release deprecation cycle:
- **v1.x**: Warning issued, old path still works
- **v2.0**: Public module removed, only namespace imports work

Sources: [scipy/stats/stats.py:38-41](), [scipy/signal/signaltools.py:24-27](), [scipy/linalg/basic.py:20-23](), [scipy/sparse/base.py:22-24]()

---

## Multi-Layered Implementation Strategy

SciPy uses a progressive performance optimization strategy, implementing functionality in layers from pure Python to highly-optimized Fortran.

### Performance Hierarchy

```mermaid
graph TB
    subgraph "Layer_1[Layer 1: Python - API & Validation]"
        python_role["Role: Parameter validation, type checking,<br/>dispatch logic, result formatting"]
        python_stats["scipy.stats._stats_py<br/>gmean, hmean, pearsonr"]
        python_signal["scipy.signal._signaltools<br/>convolve method selection"]
        python_linalg["scipy.linalg._basic<br/>solve, inv input validation"]
    end
    
    subgraph "Layer_2[Layer 2: Cython - Medium Performance]"
        cython_role["Role: NumPy integration with C speed,<br/>typed loops, array manipulation"]
        cython_stats["scipy.stats._stats.pyx<br/>rankdata, kendalltau"]
        cython_interp["scipy.interpolate._ppoly.pyx<br/>Polynomial evaluation"]
    end
    
    subgraph "Layer_3[Layer 3: C/C++ - High Performance]"
        cpp_role["Role: Custom algorithms, tight loops,<br/>SIMD optimization"]
        cpp_signal["scipy.signal._sigtools<br/>Correlation, convolution"]
        cpp_spatial["scipy.spatial.distance<br/>Distance computations"]
        cpp_linalg["scipy.linalg._batched_linalg.cc<br/>Batched operations"]
    end
    
    subgraph "Layer_4[Layer 4: Fortran - Maximum Performance]"
        fortran_role["Role: Battle-tested numerical<br/>algorithms, BLAS/LAPACK"]
        lapack["LAPACK<br/>Matrix decompositions"]
        blas["BLAS<br/>Matrix multiplication"]
        fitpack["FITPACK<br/>Spline fitting"]
    end
    
    python_stats --> cython_stats
    python_signal --> cpp_signal
    python_linalg --> cpp_linalg
    cpp_linalg --> lapack
    python_linalg --> blas
```

**Decision Criteria**

| Layer | Use When | Performance | Example |
|-------|----------|-------------|---------|
| **Python** | API surface, parameter dispatch, < 100 operations | 1× | [scipy/stats/_stats_py.py:149-231]() `gmean()` validation |
| **Cython** | Moderate loops (100-10k ops), NumPy integration | 10-50× | [scipy/stats/_stats.pyx]() `rankdata()` |
| **C/C++** | Tight inner loops (> 10k ops), custom algorithms | 50-200× | [scipy/signal/_sigtools]() correlation |
| **Fortran** | Standard linear algebra, proven algorithms | 100-500× | LAPACK/BLAS routines |

**Example: Statistics Module Layering**

```mermaid
graph TB
    user["User calls:<br/>stats.gmean(data)"]
    
    python_gmean["Python Layer<br/>_stats_py.gmean()<br/>• Validate axis, dtype<br/>• Handle weights<br/>• Get array namespace"]
    
    xp_ops["Array Operations<br/>xp.log(a)<br/>xp.exp(mean)<br/>• Backend-agnostic"]
    
    special_funcs["Special Functions<br/>scipy.special<br/>• Fortran/C implementations"]
    
    user --> python_gmean
    python_gmean --> xp_ops
    python_gmean --> special_funcs
```

For `gmean()`, the Python layer handles all complexity because the operation (log → mean → exp) is already vectorized.

**Example: Signal Processing Layering**

```mermaid
graph TB
    user2["User calls:<br/>signal.correlate(x, y)"]
    
    python_sig["Python Layer<br/>_signaltools.correlate()<br/>• Validate mode<br/>• Choose method (FFT vs direct)<br/>• Handle edge cases"]
    
    method_choice{{"Method?"}}
    
    fft_path["FFT Method<br/>scipy.fft<br/>• O(n log n)"]
    
    direct_path["Direct Method<br/>_sigtools C extension<br/>• O(n²) but fast for small n<br/>• SIMD optimized"]
    
    user2 --> python_sig
    python_sig --> method_choice
    method_choice -->|"Large input"| fft_path
    method_choice -->|"Small input"| direct_path
```

The Python layer decides which algorithm to use, then delegates to the appropriate compiled implementation.

**Example: Linear Algebra Layering**

```mermaid
graph TB
    user3["User calls:<br/>linalg.solve(A, b)"]
    
    python_la["Python Layer<br/>_basic.solve()<br/>• Validate shapes<br/>• Detect special structure<br/>• Choose LAPACK driver"]
    
    structure{{"Matrix<br/>Structure?"}}
    
    general["General Solver<br/>DGESV/ZGESV<br/>• LU decomposition"]
    
    symmetric["Symmetric Solver<br/>DSYSV/ZSYSV<br/>• Bunch-Kaufman"]
    
    triangular["Triangular Solver<br/>DTRSV/ZTRSV<br/>• Back substitution"]
    
    user3 --> python_la
    python_la --> structure
    structure --> general
    structure --> symmetric
    structure --> triangular
```

The Python layer detects matrix structure and selects the most efficient LAPACK routine.

**GIL Release Strategy**

Performance-critical sections release Python's Global Interpreter Lock (GIL):

- **Cython**: Use `with nogil:` blocks for tight loops
- **C Extensions**: Don't hold GIL during computation
- **Benefits**: Enables true parallelism with threading

Sources: [scipy/stats/_stats_py.py:149-231](), [scipy/signal/_signaltools.py:1-50](), [scipy/linalg/_basic.py:1-50]()

---

## Array API Compatibility Infrastructure

The Array API compatibility layer enables SciPy functions to seamlessly work with multiple array backends without code duplication.

### Architecture Overview

```mermaid
graph TB
    subgraph "Array_Backends[Supported Array Backends]"
        numpy["NumPy<br/>np.ndarray"]
        cupy["CuPy<br/>GPU arrays"]
        jax["JAX<br/>autodiff/JIT"]
        torch["PyTorch<br/>tensors"]
        dask["Dask<br/>lazy/distributed"]
    end
    
    subgraph "Detection[Backend Detection]"
        array_ns["array_namespace(x)<br/>Returns backend module (xp)"]
        type_check["is_numpy(xp)<br/>is_cupy(xp)<br/>is_jax(xp)<br/>is_lazy_array(x)"]
    end
    
    subgraph "Decorator[Function Decoration]"
        xp_cap["@xp_capabilities()<br/>Mark backend compatibility"]
        skip_back["@skip_xp_backends()<br/>Skip specific backends"]
        xfail_back["@xfail_xp_backends()<br/>Expected failures"]
    end
    
    subgraph "Testing[Test Infrastructure]"
        make_xp["make_xp_test_case(func)<br/>Parametrize across backends"]
        xp_assert_close["xp_assert_close()<br/>Backend-agnostic assertions"]
        xp_assert_equal["xp_assert_equal()<br/>Exact equality"]
    end
    
    numpy --> array_ns
    cupy --> array_ns
    jax --> array_ns
    torch --> array_ns
    dask --> array_ns
    
    array_ns --> type_check
    type_check --> xp_cap
    
    xp_cap --> make_xp
    skip_back --> make_xp
    xfail_back --> make_xp
    make_xp --> xp_assert_close
    make_xp --> xp_assert_equal
```

**Function Implementation Pattern**

Functions that support multiple backends follow this pattern:

```python
@xp_capabilities()
@_axis_nan_policy_factory(...)
def gmean(a, axis=0, dtype=None, weights=None):
    xp = array_namespace(a, weights)  # Get backend
    a = xp.asarray(a, dtype=dtype)     # Use backend's asarray
    
    if weights is not None:
        weights = xp.asarray(weights, dtype=dtype)
    
    with np.errstate(divide='ignore'):
        log_a = xp.log(a)              # Use backend's log
    
    return xp.exp(_xp_mean(log_a, axis=axis, weights=weights))
```

**Key Infrastructure Functions**

| Function | Purpose | Returns | Location |
|----------|---------|---------|----------|
| `array_namespace(x)` | Detect array backend | Backend module `xp` | [scipy/_lib/_array_api.py]() |
| `xp_capabilities()` | Mark function as compatible | Decorator | [scipy/_lib/_array_api.py]() |
| `is_numpy(xp)` | Check if NumPy backend | Boolean | [scipy/_lib/_array_api.py]() |
| `is_lazy_array(x)` | Check if lazy backend | Boolean | [scipy/_lib/_array_api.py]() |
| `xp_assert_close()` | Backend-agnostic assertion | None | [scipy/_lib/_array_api_no_0d.py]() |

**Capability Decorator**

The `@xp_capabilities()` decorator accepts configuration:

```python
@xp_capabilities(
    jax_jit=False,          # Disable JAX JIT for this function
    allow_dask_compute=1,   # Allow Dask to compute intermediate results
    skip_backends=[         # Skip specific backends
        ('dask.array', "reason: lazy evaluation incompatible"),
        ('jax.numpy', "reason: requires concrete values")
    ]
)
def my_function(x):
    xp = array_namespace(x)
    ...
```

**Testing Pattern**

Tests use `make_xp_test_case` to parametrize across backends:

```python
@make_xp_test_case(stats.tmean)
class TestTrimmedStats:
    def test_tmean(self, xp):
        # 'xp' is automatically parametrized as numpy, cupy, jax, etc.
        default_dtype = xp_default_dtype(xp)
        x = xp.asarray(X, dtype=default_dtype)
        
        y = stats.tmean(x, (2, 8), (True, True))
        xp_assert_close(y, xp.asarray(5.0))
```

This single test automatically runs with:
- NumPy arrays
- CuPy arrays (if installed)
- JAX arrays (if installed)
- PyTorch tensors (if installed)
- Dask arrays (if installed)

**Backend-Specific Skip Patterns**

```python
@skip_xp_backends(np_only=True, 
                  reason="Only NumPy supports scalar input")
def test_scalar_input(self, xp):
    # Only runs on NumPy
    assert_equal(stats.tmin(4), 4)

@skip_xp_backends("jax.numpy", 
                  reason="JAX returns float; scipy returns int")
def test_integer_dtype(self, xp):
    # Skipped for JAX backend
    ...

@skip_xp_backends(eager_only=True,
                  reason="Requires concrete array values")
def test_data_dependent(self, xp):
    # Skipped for Dask, JAX (lazy evaluation)
    ...
```

**Implementation Requirements**

To support multiple backends, functions must:

1. Use `array_namespace()` to get backend module
2. Use `xp.*` functions instead of `np.*`
3. Avoid NumPy-specific behavior (e.g., `np.ndarray` checks)
4. Handle backend-specific dtypes with `xp_default_dtype(xp)`
5. Use `xp_assert_close()` in tests instead of `assert_allclose()`

Sources: [scipy/_lib/_array_api.py:1-100](), [scipy/stats/_stats_py.py:149-231](), [scipy/stats/tests/test_stats.py:81-273]()

---

## Common Testing Patterns

SciPy employs systematic testing strategies to ensure correctness across configurations, backends, and edge cases.

### Testing Infrastructure

```mermaid
graph TB
    subgraph "Parametrization[Test Parametrization]"
        pytest_param["@pytest.mark.parametrize<br/>Standard pytest parametrization"]
        make_xp_test["@make_xp_test_case(func)<br/>Array backend parametrization"]
        skip_xp["@skip_xp_backends<br/>Skip specific backends"]
        xfail_xp["@xfail_xp_backends<br/>Expected failures"]
    end
    
    subgraph "Data_Sources[Test Data Sources]"
        known_vals["Known Values<br/>Mathematical constants,<br/>simple cases"]
        reference["External References<br/>R, MATLAB, Boost,<br/>GSL, mpmath"]
        regression["Regression Data<br/>Pre-computed .npz files,<br/>historical bug data"]
    end
    
    subgraph "Validation[Common Validation Patterns]"
        named_res["check_named_results()<br/>Verify result attributes"]
        axis_nan_tests["Axis & NaN Policy<br/>Systematic coverage:<br/>axis=0,1,-1,None<br/>nan_policy variations"]
        small_sample["SmallSampleWarning<br/>Edge case handling"]
    end
    
    subgraph "Assertions[Assertion Utilities]"
        xp_close["xp_assert_close()<br/>Backend-agnostic<br/>tolerance check"]
        xp_equal["xp_assert_equal()<br/>Exact equality"]
        np_testing["numpy.testing<br/>assert_allclose<br/>assert_array_equal"]
    end
    
    pytest_param --> axis_nan_tests
    make_xp_test --> xp_close
    skip_xp --> make_xp_test
    xfail_xp --> make_xp_test
    
    known_vals --> np_testing
    reference --> xp_close
    regression --> xp_equal
    
    named_res --> xp_equal
    axis_nan_tests --> small_sample
```

### Result Object Testing

Many SciPy functions return result objects with named attributes. The `check_named_results()` helper validates these:

```python
def test_pearsonr_result_attributes(self):
    res = stats.pearsonr(X, X)
    attributes = ('correlation', 'pvalue')
    check_named_results(res, attributes)
    assert_equal(res.correlation, res.statistic)
```

This pattern ensures:
- All expected attributes exist
- Attributes have correct types
- Backward-compatible aliases work (e.g., `correlation` → `statistic`)

### Backend Parametrization

The `make_xp_test_case()` decorator automatically runs tests across all backends:

```python
@make_xp_test_case(stats.pearsonr)
class TestPearsonr:
    def test_basic(self, xp):
        # 'xp' is automatically injected as numpy, cupy, jax, torch
        a = xp.asarray([-1, 0, 1])
        b = xp.asarray([0, 0, 3])
        r, prob = stats.pearsonr(a, b)
        xp_assert_close(r, xp.asarray(3**0.5/2))
```

Each test method runs N times (once per available backend).

### Axis and NaN Policy Testing

Statistical functions need comprehensive testing of `axis` and `nan_policy`:

**Test Matrix**

| Dimension | Axis Values | NaN Policy Values | Special Cases |
|-----------|-------------|-------------------|---------------|
| 1D | `0`, `None` | `'propagate'`, `'omit'`, `'raise'` | Empty, single element |
| 2D | `0`, `1`, `-1`, `None` | `'propagate'`, `'omit'`, `'raise'` | Broadcasting, constant inputs |
| ND | `0`, `-1`, `None`, tuple | `'propagate'`, `'omit'`, `'raise'` | Multiple axes |

**Example Test Pattern**

```python
@pytest.mark.parametrize('axis', [0, 1, None])
@pytest.mark.parametrize('alternative', ['less', 'greater', 'two-sided'])
def test_array_api(self, xp, axis, alternative):
    x, y = rng.normal(size=(2, 10, 11))
    res = stats.pearsonr(xp.asarray(x), xp.asarray(y),
                         axis=axis, alternative=alternative)
    ref = stats.pearsonr(x, y, axis=axis, alternative=alternative)
    xp_assert_close(res.statistic, xp.asarray(ref.statistic))
    xp_assert_close(res.pvalue, xp.asarray(ref.pvalue))
```

### Small Sample Warnings

Functions warn when sample sizes are insufficient:

```python
@pytest.mark.parametrize('x', ([], [1], [1, 2]))
def test_not_enough_values(self, x):
    with pytest.warns(SmallSampleWarning, match=too_small_1d_not_omit):
        res = stats.shapiro(x)
        assert_equal(res.statistic, np.nan)
        assert_equal(res.pvalue, np.nan)
```

Standard warning messages:
- `too_small_1d_not_omit`: 1D array too small
- `too_small_1d_omit`: 1D array too small after omitting NaNs
- `too_small_nd_not_omit`: ND array slice too small
- `too_small_nd_omit`: ND array slice too small after omitting NaNs

### Reference Data Testing

Tests compare results against external implementations:

**R Reference Example**

```python
def test_normal(self):
    # Reference from R:
    # > library(nortest)
    # > v <- rep(1, 10)
    # > v[1] <- 0
    # > result <- ad.test(v)
    # > result$statistic
    #        A
    # 3.208057
    
    x1 = rs.standard_exponential(size=50)
    A, crit, sig = stats.anderson(x1)
    assert_allclose(A, 3.208057)
```

**Common Reference Sources**

| Source | Use Case | Precision |
|--------|----------|-----------|
| **R** | Statistical tests, distributions | ~15 digits |
| **MATLAB** | Signal processing, linear algebra | ~15 digits |
| **mpmath** | High-precision validation | 100+ digits |
| **Boost** | Special functions | ~15 digits |
| **GSL** | Numerical algorithms | ~15 digits |

### Sparse Matrix Testing

Sparse tests use a mixin pattern to test both `sparray` and `spmatrix`:

```python
class _MatrixMixin:
    """Mixin for spmatrix interface"""
    bsr_container = bsr_matrix
    coo_container = coo_matrix
    csc_container = csc_matrix
    # ...

class _TestCommon:
    """Base tests for sparray interface"""
    bsr_container = bsr_array
    coo_container = coo_array
    csc_container = csc_array
    # ...

class TestBSR_Matrix(_MatrixMixin, _TestCommon):
    """Tests bsr_matrix by inheriting from both"""
    pass

class TestBSR_Array(_TestCommon):
    """Tests bsr_array"""
    pass
```

Tests defined in `_TestCommon` automatically run for both interfaces.

### Skip and XFail Decorators

**Common Skip Patterns**

```python
# Only test on NumPy (exclude all backends)
@skip_xp_backends(np_only=True)
def test_numpy_specific(self):
    ...

# Skip specific backend
@skip_xp_backends("jax.numpy", reason="JAX incompatibility")
def test_no_jax(self):
    ...

# Skip lazy backends (Dask, JAX)
@skip_xp_backends(eager_only=True, reason="Requires concrete values")
def test_eager_only(self):
    ...

# Expected failure on specific backend
@xfail_xp_backends("cupy", reason="CuPy bug #12345")
def test_known_issue(self):
    ...
```

Sources: [scipy/stats/tests/test_stats.py:399-797](), [scipy/stats/tests/test_morestats.py:201-280](), [scipy/stats/tests/test_axis_nan_policy.py:1-100](), [scipy/sparse/tests/test_base.py:271-350](), [scipy/signal/tests/test_signaltools.py:42-285]()

---

## Axis and NaN Policy Factory

The `_axis_nan_policy_factory` decorator provides standardized handling of `axis` and `nan_policy` parameters, eliminating thousands of lines of boilerplate code across 40+ statistical functions.

### Architecture

```mermaid
graph TB
    user["User calls:<br/>pearsonr(x, y, axis=1, nan_policy='omit')"]
    
    decorator["@_axis_nan_policy_factory()"]
    
    validate["Input Validation<br/>• axis bounds check<br/>• nan_policy in {'propagate', 'omit', 'raise'}"]
    
    nan_handle["NaN Handling<br/>• propagate: pass through<br/>• omit: mask NaNs<br/>• raise: error if NaNs found"]
    
    axis_norm["Axis Normalization<br/>• Move specified axis to -1<br/>• Broadcast arrays together<br/>• Store original shape"]
    
    sample_check["Sample Size Check<br/>• Compare to too_small<br/>• Warn if insufficient<br/>• Return NaN if needed"]
    
    core["Core Implementation<br/>(assumes axis=-1,<br/>NaNs handled)"]
    
    restore["Result Processing<br/>• Restore original axis<br/>• Handle keepdims<br/>• Format output"]
    
    user --> decorator
    decorator --> validate
    validate --> nan_handle
    nan_handle --> axis_norm
    axis_norm --> sample_check
    sample_check --> core
    core --> restore
```

### Decorator Configuration

**Basic Usage**

```python
@xp_capabilities()
@_axis_nan_policy_factory(
    lambda x: x,              # result_to_tuple
    n_samples=1,              # number of input samples
    n_outputs=1,              # number of return values
    too_small=0,              # minimum sample size (0 = no limit)
    paired=True,              # samples must broadcast
    result_to_tuple=lambda x, _: (x,),
    kwd_samples=['weights']   # keyword args that are samples
)
def gmean(a, axis=0, dtype=None, weights=None):
    xp = array_namespace(a, weights)
    # Implementation assumes axis=-1 and NaNs already handled
    ...
```

**Configuration Parameters**

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `n_samples` | int | Number of array inputs | `1` (gmean), `2` (pearsonr) |
| `n_outputs` | int | Number of return values | `1`, `2`, `3` |
| `too_small` | int | Minimum sample size | `0`, `3`, `4` |
| `paired` | bool | Samples must broadcast together | `True`, `False` |
| `kwd_samples` | list | Keywords that are sample arrays | `['weights']`, `['rvs']` |
| `result_to_tuple` | callable | Unpack result object | `lambda x, _: (x,)` |
| `default_axis` | int | Default axis value | `0`, `None` |

### What the Decorator Handles

**1. Axis Validation**

```python
# Rejects invalid axis values
stats.pearsonr(x, y, axis=5)  # ValueError: axis 5 out of bounds
stats.pearsonr(x, y, axis=1.5)  # ValueError: axis must be an integer
```

**2. NaN Policy Implementation**

```python
# 'propagate': NaNs flow through to result
stats.gmean([1, 2, np.nan])  # Returns: nan

# 'omit': NaNs are masked out
stats.gmean([1, 2, np.nan], nan_policy='omit')  # Returns: sqrt(2)

# 'raise': Error if NaNs present
stats.gmean([1, 2, np.nan], nan_policy='raise')  # ValueError
```

**3. Axis Normalization**

Before calling core implementation:
- Specified axis is moved to position `-1`
- Arrays are broadcasted together
- Original shape information is stored

After core implementation:
- Result axis is moved back to original position
- `keepdims` parameter is honored

**4. Small Sample Warnings**

```python
@_axis_nan_policy_factory(..., too_small=4)
def epps_singleton_2samp(x, y, t=(0.4, 0.8), axis=0):
    ...

# Warns if sample size < 4
epps_singleton_2samp([1, 2], [3, 4])  # SmallSampleWarning
```

### Functions Using This Pattern

**From scipy.stats**

| Function | n_samples | too_small | Purpose |
|----------|-----------|-----------|---------|
| `gmean`, `hmean`, `pmean` | 1 | 0 | Means |
| `mode` | 1 | 0 | Mode |
| `tmean`, `tvar`, `tstd`, `tsem` | 1 | 0 | Trimmed statistics |
| `tmin`, `tmax` | 1 | 0 | Trimmed extrema |
| `moment`, `skew`, `kurtosis` | 1 | 1-4 | Higher moments |
| `pearsonr`, `spearmanr` | 2 | 2 | Correlation |
| `epps_singleton_2samp` | 2 | 4 | Two-sample test |

### Benefits

**Code Reduction**

Without decorator (hypothetical):
```python
def gmean(a, axis=0, dtype=None, nan_policy='propagate'):
    # 50+ lines of:
    # - axis validation
    # - nan_policy validation
    # - NaN detection
    # - Array masking
    # - Axis normalization
    # - Shape tracking
    # - Result restoration
    ...
```

With decorator:
```python
@_axis_nan_policy_factory(...)
def gmean(a, axis=0, dtype=None):
    # 10 lines of core logic
    xp = array_namespace(a)
    with np.errstate(divide='ignore'):
        log_a = xp.log(a)
    return xp.exp(_xp_mean(log_a, axis=axis))
```

**Estimated Impact**: Eliminated ~1000+ lines of boilerplate across scipy.stats.

Sources: [scipy/stats/_stats_py.py:149-597](), [scipy/stats/_axis_nan_policy.py](), [scipy/stats/tests/test_axis_nan_policy.py:1-100](), [scipy/stats/_hypotests.py:32-35]()

---

