<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 1 SciPy Repository Overview · fetched 2026-11-19 -->

# SciPy Repository Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/_static/tutorial_stft_sliding_win_start.svg](doc/source/_static/tutorial_stft_sliding_win_start.svg)
- [doc/source/_static/tutorial_stft_sliding_win_stop.svg](doc/source/_static/tutorial_stft_sliding_win_stop.svg)
- [doc/source/tutorial/examples/signal_Filtering_firwin2_example.py](doc/source/tutorial/examples/signal_Filtering_firwin2_example.py)
- [doc/source/tutorial/examples/signal_Filtering_firwin_example.py](doc/source/tutorial/examples/signal_Filtering_firwin_example.py)
- [doc/source/tutorial/stats.rst](doc/source/tutorial/stats.rst)
- [doc/source/tutorial/stats/continuous.rst](doc/source/tutorial/stats/continuous.rst)
- [doc/source/tutorial/stats/continuous_studentized_range.rst](doc/source/tutorial/stats/continuous_studentized_range.rst)
- [doc/source/tutorial/stats/discrete.rst](doc/source/tutorial/stats/discrete.rst)
- [doc/source/tutorial/stats/discrete_betabinom.rst](doc/source/tutorial/stats/discrete_betabinom.rst)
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
- [scipy/linalg/_testutils.py](scipy/linalg/_testutils.py)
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
- [scipy/optimize/_lbfgsb_py.py](scipy/optimize/_lbfgsb_py.py)
- [scipy/optimize/_minimize.py](scipy/optimize/_minimize.py)
- [scipy/optimize/_minpack_py.py](scipy/optimize/_minpack_py.py)
- [scipy/optimize/_nonlin.py](scipy/optimize/_nonlin.py)
- [scipy/optimize/_optimize.py](scipy/optimize/_optimize.py)
- [scipy/optimize/_root.py](scipy/optimize/_root.py)
- [scipy/optimize/_root_scalar.py](scipy/optimize/_root_scalar.py)
- [scipy/optimize/_slsqp_py.py](scipy/optimize/_slsqp_py.py)
- [scipy/optimize/_spectral.py](scipy/optimize/_spectral.py)
- [scipy/optimize/_tnc.py](scipy/optimize/_tnc.py)
- [scipy/optimize/_tstutils.py](scipy/optimize/_tstutils.py)
- [scipy/optimize/_zeros_py.py](scipy/optimize/_zeros_py.py)
- [scipy/optimize/cobyla.py](scipy/optimize/cobyla.py)
- [scipy/optimize/lbfgsb.py](scipy/optimize/lbfgsb.py)
- [scipy/optimize/linesearch.py](scipy/optimize/linesearch.py)
- [scipy/optimize/minpack.py](scipy/optimize/minpack.py)
- [scipy/optimize/nonlin.py](scipy/optimize/nonlin.py)
- [scipy/optimize/optimize.py](scipy/optimize/optimize.py)
- [scipy/optimize/slsqp.py](scipy/optimize/slsqp.py)
- [scipy/optimize/tests/test__spectral.py](scipy/optimize/tests/test__spectral.py)
- [scipy/optimize/tests/test_cobyla.py](scipy/optimize/tests/test_cobyla.py)
- [scipy/optimize/tests/test_lbfgsb_hessinv.py](scipy/optimize/tests/test_lbfgsb_hessinv.py)
- [scipy/optimize/tests/test_linesearch.py](scipy/optimize/tests/test_linesearch.py)
- [scipy/optimize/tests/test_minpack.py](scipy/optimize/tests/test_minpack.py)
- [scipy/optimize/tests/test_nonlin.py](scipy/optimize/tests/test_nonlin.py)
- [scipy/optimize/tests/test_optimize.py](scipy/optimize/tests/test_optimize.py)
- [scipy/optimize/tests/test_slsqp.py](scipy/optimize/tests/test_slsqp.py)
- [scipy/optimize/tests/test_tnc.py](scipy/optimize/tests/test_tnc.py)
- [scipy/optimize/tests/test_zeros.py](scipy/optimize/tests/test_zeros.py)
- [scipy/optimize/tnc.py](scipy/optimize/tnc.py)
- [scipy/optimize/zeros.py](scipy/optimize/zeros.py)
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
- [scipy/stats/__init__.py](scipy/stats/__init__.py)
- [scipy/stats/_axis_nan_policy.py](scipy/stats/_axis_nan_policy.py)
- [scipy/stats/_binned_statistic.py](scipy/stats/_binned_statistic.py)
- [scipy/stats/_continuous_distns.py](scipy/stats/_continuous_distns.py)
- [scipy/stats/_covariance.py](scipy/stats/_covariance.py)
- [scipy/stats/_discrete_distns.py](scipy/stats/_discrete_distns.py)
- [scipy/stats/_distn_infrastructure.py](scipy/stats/_distn_infrastructure.py)
- [scipy/stats/_distr_params.py](scipy/stats/_distr_params.py)
- [scipy/stats/_fit.py](scipy/stats/_fit.py)
- [scipy/stats/_hypotests.py](scipy/stats/_hypotests.py)
- [scipy/stats/_kde.py](scipy/stats/_kde.py)
- [scipy/stats/_mannwhitneyu.py](scipy/stats/_mannwhitneyu.py)
- [scipy/stats/_morestats.py](scipy/stats/_morestats.py)
- [scipy/stats/_mstats_basic.py](scipy/stats/_mstats_basic.py)
- [scipy/stats/_mstats_extras.py](scipy/stats/_mstats_extras.py)
- [scipy/stats/_multivariate.py](scipy/stats/_multivariate.py)
- [scipy/stats/_qmvnt.py](scipy/stats/_qmvnt.py)
- [scipy/stats/_qmvnt_cy.pyx](scipy/stats/_qmvnt_cy.pyx)
- [scipy/stats/_resampling.py](scipy/stats/_resampling.py)
- [scipy/stats/_stats.pxd](scipy/stats/_stats.pxd)
- [scipy/stats/_stats.pyx](scipy/stats/_stats.pyx)
- [scipy/stats/_stats_mstats_common.py](scipy/stats/_stats_mstats_common.py)
- [scipy/stats/_stats_py.py](scipy/stats/_stats_py.py)
- [scipy/stats/_stats_pythran.py](scipy/stats/_stats_pythran.py)
- [scipy/stats/_wilcoxon.py](scipy/stats/_wilcoxon.py)
- [scipy/stats/distributions.py](scipy/stats/distributions.py)
- [scipy/stats/kde.py](scipy/stats/kde.py)
- [scipy/stats/morestats.py](scipy/stats/morestats.py)
- [scipy/stats/mstats_basic.py](scipy/stats/mstats_basic.py)
- [scipy/stats/mstats_extras.py](scipy/stats/mstats_extras.py)
- [scipy/stats/stats.py](scipy/stats/stats.py)
- [scipy/stats/tests/common_tests.py](scipy/stats/tests/common_tests.py)
- [scipy/stats/tests/data/_mvt.py](scipy/stats/tests/data/_mvt.py)
- [scipy/stats/tests/data/studentized_range_mpmath_ref.json](scipy/stats/tests/data/studentized_range_mpmath_ref.json)
- [scipy/stats/tests/test_axis_nan_policy.py](scipy/stats/tests/test_axis_nan_policy.py)
- [scipy/stats/tests/test_binned_statistic.py](scipy/stats/tests/test_binned_statistic.py)
- [scipy/stats/tests/test_continuous_basic.py](scipy/stats/tests/test_continuous_basic.py)
- [scipy/stats/tests/test_discrete_basic.py](scipy/stats/tests/test_discrete_basic.py)
- [scipy/stats/tests/test_discrete_distns.py](scipy/stats/tests/test_discrete_distns.py)
- [scipy/stats/tests/test_distributions.py](scipy/stats/tests/test_distributions.py)
- [scipy/stats/tests/test_fit.py](scipy/stats/tests/test_fit.py)
- [scipy/stats/tests/test_generation/reference_distribution_infrastructure_tests.py](scipy/stats/tests/test_generation/reference_distribution_infrastructure_tests.py)
- [scipy/stats/tests/test_generation/reference_distributions.py](scipy/stats/tests/test_generation/reference_distributions.py)
- [scipy/stats/tests/test_hypotests.py](scipy/stats/tests/test_hypotests.py)
- [scipy/stats/tests/test_kdeoth.py](scipy/stats/tests/test_kdeoth.py)
- [scipy/stats/tests/test_morestats.py](scipy/stats/tests/test_morestats.py)
- [scipy/stats/tests/test_mstats_basic.py](scipy/stats/tests/test_mstats_basic.py)
- [scipy/stats/tests/test_mstats_extras.py](scipy/stats/tests/test_mstats_extras.py)
- [scipy/stats/tests/test_multivariate.py](scipy/stats/tests/test_multivariate.py)
- [scipy/stats/tests/test_resampling.py](scipy/stats/tests/test_resampling.py)
- [scipy/stats/tests/test_stats.py](scipy/stats/tests/test_stats.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the SciPy repository located at https://github.com/scipy/scipy. SciPy is a fundamental open-source library for scientific computing in Python, building on NumPy to provide high-level algorithms and data structures for scientific and technical computing.

This page covers:
- Overall repository structure and major subsystems
- Module organization and inter-module dependencies
- Common architectural patterns employed throughout the codebase
- Key infrastructure components enabling cross-cutting concerns

For detailed documentation on specific subsystems, see:
- Statistical analysis: [scipy.stats](#3)
- Optimization methods: [scipy.optimize](#5)
- Linear algebra operations: [scipy.linalg](#6)
- Sparse matrix implementations: [scipy.sparse](#7)
- Signal processing: [scipy.signal](#4)
- Common architectural patterns: [Common Architecture Patterns](#2)
- Testing methodology: [Testing Infrastructure](#11)

## Repository Organization

The SciPy repository is organized into major functional modules, each providing a coherent collection of scientific computing capabilities. The repository follows a consistent structure where public-facing modules delegate to private implementations, and performance-critical operations are implemented in compiled extensions.

### Primary Module Structure

```mermaid
graph TB
    subgraph "Statistical & Probabilistic"
        stats["scipy.stats<br/>stats.py → _stats_py.py<br/>Statistical functions & distributions"]
    end
    
    subgraph "Numerical Computing Core"
        linalg["scipy.linalg<br/>Linear algebra operations<br/>LAPACK/BLAS wrappers"]
        optimize["scipy.optimize<br/>optimize.py → _minimize.py<br/>Minimization & root finding"]
        special["scipy.special<br/>~200 special functions<br/>Gamma, Bessel, error functions"]
    end
    
    subgraph "Signal & Data Processing"
        signal["scipy.signal<br/>signaltools.py → _signaltools.py<br/>Filtering & spectral analysis"]
        interpolate["scipy.interpolate<br/>Splines & interpolation"]
    end
    
    subgraph "Spatial & Structural"
        spatial["scipy.spatial<br/>Distance metrics & trees"]
        cluster["scipy.cluster<br/>Hierarchical & k-means"]
        sparse["scipy.sparse<br/>compressed.py, base.py<br/>7 sparse matrix formats"]
    end
    
    subgraph "Shared Infrastructure"
        lib["scipy._lib<br/>_array_api: Backend compatibility<br/>_util: Common utilities"]
    end
    
    stats --> lib
    optimize --> lib
    signal --> lib
    
    optimize --> linalg
    optimize --> special
    stats --> special
    signal --> special
    cluster --> spatial
```

**Sources:** [scipy/stats/stats.py:1-42](), [scipy/stats/__init__.py:1-216](), [scipy/optimize/optimize.py:1-41](), [scipy/signal/signaltools.py:1-28](), [scipy/sparse/compressed.py:1-8]()

## Module Ecosystem and Dependencies

The modules form a dependency hierarchy where foundational capabilities support higher-level functionality:

### Dependency Architecture

```mermaid
graph TB
    subgraph "scipy.stats - Statistical Analysis"
        stats_core["_stats_py.py<br/>pearsonr, spearmanr, ttest_1samp<br/>gmean, hmean, skew, kurtosis"]
        stats_dists["_continuous_distns.py<br/>_discrete_distns.py<br/>norm, beta, gamma, binom"]
        stats_infra["_distn_infrastructure.py<br/>rv_continuous, rv_discrete"]
    end
    
    subgraph "scipy.optimize"
        minimize["_minimize.py<br/>minimize(), root()"]
    end
    
    subgraph "scipy.linalg"
        linalg_ops["Basic operations<br/>solve, inv, det, lstsq"]
        decomp["Decompositions<br/>LU, QR, SVD, Cholesky"]
    end
    
    subgraph "scipy.special"
        special_funcs["gamma, beta, erf<br/>Bessel functions"]
    end
    
    subgraph "scipy._lib._array_api"
        array_ns["array_namespace()<br/>xp_capabilities()"]
    end
    
    subgraph "scipy.stats._axis_nan_policy"
        axis_factory["_axis_nan_policy_factory<br/>Standardized parameter handling"]
    end
    
    stats_core --> stats_infra
    stats_dists --> stats_infra
    stats_core --> special_funcs
    stats_dists --> special_funcs
    stats_dists --> minimize
    
    minimize --> linalg_ops
    minimize --> special_funcs
    
    stats_core --> array_ns
    stats_core --> axis_factory
    
    linalg_ops --> decomp
```

**Sources:** [scipy/stats/_stats_py.py:1-112](), [scipy/stats/_continuous_distns.py:1-40](), [scipy/stats/_distn_infrastructure.py:1-44](), [scipy/optimize/_minimize.py:1-18]()

## Four-Layer Architecture Pattern

Nearly all SciPy modules follow a consistent four-layer architecture that provides API stability, enables refactoring, and delivers optimal performance:

### Architectural Layers

```mermaid
graph TB
    subgraph "Layer 1: Public API Facade"
        pub_stats["scipy.stats.stats.py<br/>__getattr__() delegation"]
        pub_signal["scipy.signal.signaltools.py<br/>_sub_module_deprecation"]
        pub_optimize["scipy.optimize.optimize.py<br/>Legacy interface"]
    end
    
    subgraph "Layer 2: Private Python Implementation"
        priv_stats["scipy.stats._stats_py.py<br/>Parameter validation<br/>High-level logic"]
        priv_signal["scipy.signal._signaltools.py<br/>Algorithm dispatch<br/>Method selection"]
        priv_optimize["scipy.optimize._optimize.py<br/>Optimization infrastructure"]
    end
    
    subgraph "Layer 3: Compiled Extensions"
        cython_stats["scipy.stats._stats.pyx<br/>rankdata, kendalltau"]
        c_signal["scipy.signal._sigtools<br/>C extension for correlation"]
        cpp_linalg["scipy.linalg._batched_linalg.cc<br/>Batched matrix operations"]
    end
    
    subgraph "Layer 4: External Libraries"
        lapack["LAPACK/BLAS<br/>Dense linear algebra"]
        fitpack["FITPACK (Fortran)<br/>Spline fitting"]
        highs["HiGHS<br/>Linear programming"]
    end
    
    pub_stats -->|"__getattr__"| priv_stats
    pub_signal -->|"__getattr__"| priv_signal
    pub_optimize -->|"__getattr__"| priv_optimize
    
    priv_stats --> cython_stats
    priv_signal --> c_signal
    priv_optimize --> cpp_linalg
    
    cpp_linalg --> lapack
    c_signal --> fitpack
    priv_optimize --> highs
```

**Sources:** [scipy/stats/stats.py:1-42](), [scipy/signal/signaltools.py:1-28](), [scipy/optimize/optimize.py:1-41]()

### Layer Details

**Layer 1: Public API Modules** - These modules provide backward-compatible interfaces using Python's `__getattr__` mechanism. When users import from the public module, the attribute access is intercepted and delegated to the private implementation with appropriate deprecation warnings.

Example from [scipy/stats/stats.py:38-41]():
```python
def __getattr__(name):
    return _sub_module_deprecation(
        sub_package="stats", module="stats",
        private_modules=["_stats_py", "_mgc"], 
        all=__all__, attribute=name
    )
```

**Layer 2: Private Python Implementation** - Modules prefixed with underscore contain the actual implementation logic including input validation, parameter processing, and dispatching to compiled code. These modules can be refactored freely without breaking user code.

**Layer 3: Compiled Extensions** - Performance-critical operations are implemented in Cython (`.pyx` files), C, or C++. These provide significant speedups while maintaining Python-like interfaces in Cython or direct C interfaces for maximum performance.

**Layer 4: External Libraries** - SciPy wraps established numerical libraries like LAPACK/BLAS (dense linear algebra), FITPACK (Fortran splines), HiGHS (linear programming), and ARPACK (eigenvalues).

**Sources:** [scipy/stats/_stats_py.py:92-112](), [scipy/linalg/tests/test_basic.py:1-27]()

## Array API Compatibility Infrastructure

A critical cross-cutting infrastructure component in `scipy._lib._array_api` enables SciPy functions to work with multiple array backends beyond NumPy:

### Backend Compatibility Architecture

```mermaid
graph TB
    subgraph "Supported Array Backends"
        numpy["np.ndarray<br/>NumPy arrays"]
        cupy["cupy.ndarray<br/>GPU arrays"]
        jax["jax.Array<br/>Autodiff/JIT"]
        torch["torch.Tensor<br/>Deep learning"]
        dask["dask.array<br/>Distributed"]
    end
    
    subgraph "scipy._lib._array_api Core"
        array_ns["array_namespace(x)<br/>Detects backend from input"]
        xp_caps["xp_capabilities()<br/>Function decorator for compatibility"]
        xp_ops["xp_mean, xp_var, xp_sum<br/>Backend-agnostic operations"]
    end
    
    subgraph "Testing Infrastructure"
        make_xp["make_xp_test_case<br/>Parametrizes tests across backends"]
        skip_xp["skip_xp_backends<br/>xfail_xp_backends<br/>Backend-specific test control"]
    end
    
    subgraph "Usage in Modules"
        stats_pearsonr["scipy.stats.pearsonr<br/>@xp_capabilities()"]
        signal_convolve["scipy.signal.convolve<br/>array_namespace()"]
        spatial_pdist["scipy.spatial.distance.pdist<br/>Backend dispatch"]
    end
    
    numpy --> array_ns
    cupy --> array_ns
    jax --> array_ns
    torch --> array_ns
    dask --> array_ns
    
    array_ns --> xp_caps
    xp_caps --> xp_ops
    
    xp_caps --> stats_pearsonr
    array_ns --> signal_convolve
    array_ns --> spatial_pdist
    
    make_xp --> stats_pearsonr
    make_xp --> signal_convolve
    skip_xp --> stats_pearsonr
```

**Key Components:**

1. **`array_namespace(x)`** - Detects which array library created the input array and returns the appropriate namespace module (`numpy`, `cupy.array_api`, `jax.numpy`, etc.)

2. **`@xp_capabilities()`** - Decorator that marks functions as compatible with multiple backends. Parameters include:
   - `jax_jit`: Whether the function supports JAX JIT compilation
   - `allow_dask_compute`: How to handle Dask's lazy evaluation
   - Device placement and memory layout hints

3. **Backend-agnostic operations** - Functions like `xp_mean()`, `xp_var()`, `xp_ravel()` provide consistent interfaces across all backends, abstracting differences in API conventions

4. **Testing utilities** - `make_xp_test_case` automatically parametrizes test classes to run with all supported backends, while `skip_xp_backends` and `xfail_xp_backends` decorators control which backends to test

**Example Usage** from [scipy/stats/_stats_py.py:149-231]():
```python
@xp_capabilities()
@_axis_nan_policy_factory(
    lambda x: x, n_samples=1, n_outputs=1, 
    too_small=0, paired=True
)
def gmean(a, axis=0, dtype=None, weights=None):
    xp = array_namespace(a, weights)
    # Function now works with any array backend
```

**Sources:** [scipy/stats/tests/test_stats.py:41-50](), [scipy/stats/_stats_py.py:67-87](), [scipy/signal/tests/test_signaltools.py:29-39]()

## Statistical Analysis Subsystem

The `scipy.stats` module represents the largest and most complex subsystem in SciPy, combining statistical functions, hypothesis tests, and a comprehensive distribution framework:

### Statistical Module Architecture

```mermaid
graph TB
    subgraph "User-Facing Statistical Functions"
        hypotests["Hypothesis Tests<br/>pearsonr, spearmanr<br/>ttest_1samp, ttest_ind, ttest_rel<br/>mannwhitneyu, wilcoxon<br/>kstest, anderson, shapiro"]
        descriptive["Descriptive Statistics<br/>gmean, hmean, pmean<br/>mode, skew, kurtosis<br/>describe, iqr, zscore"]
    end
    
    subgraph "Distribution Framework"
        distributions["~100 Distributions<br/>norm, beta, gamma<br/>binom, poisson<br/>t, chi2, f"]
        rv_methods["Common Methods<br/>pdf, cdf, ppf, sf, isf<br/>rvs, fit, stats<br/>moment, entropy"]
    end
    
    subgraph "Core Infrastructure"
        axis_nan_factory["_axis_nan_policy_factory<br/>Standardizes axis & nan_policy<br/>Used by 40+ functions<br/>Eliminates ~1000 lines boilerplate"]
        result_objects["Result Objects<br/>SignificanceResult<br/>FitResult<br/>ConfidenceInterval"]
        rv_base["rv_continuous<br/>rv_discrete<br/>Base classes with template methods"]
    end
    
    subgraph "Computational Backend"
        special_funcs["scipy.special<br/>gamma, beta, erf<br/>Bessel functions"]
        optimize_fit["scipy.optimize<br/>minimize() for MLE<br/>fmin, differential_evolution"]
        cython_impl["_stats.pyx<br/>rankdata, kendalltau<br/>_ttest, _mannwhitneyu"]
    end
    
    hypotests --> axis_nan_factory
    descriptive --> axis_nan_factory
    axis_nan_factory --> result_objects
    
    distributions --> rv_base
    rv_base --> rv_methods
    distributions --> optimize_fit
    
    rv_base --> special_funcs
    hypotests --> cython_impl
    optimize_fit --> special_funcs
```

**Key Innovation: `_axis_nan_policy_factory`**

The `_axis_nan_policy_factory` decorator is a sophisticated infrastructure component that standardizes parameter handling across 40+ statistical functions. It eliminates approximately 1,000 lines of repetitive boilerplate by providing:

- **Axis handling**: Standardized processing of the `axis` parameter for N-dimensional arrays
- **NaN policy**: Consistent `nan_policy` options ('propagate', 'raise', 'omit')
- **Broadcasting**: Automatic shape validation and broadcasting
- **Sample pairing**: Correct alignment of paired samples (e.g., `weights` paired with data)

Example from [scipy/stats/_stats_py.py:149-231]():
```python
@xp_capabilities()
@_axis_nan_policy_factory(
    lambda x: x, 
    n_samples=1,      # Number of input samples
    n_outputs=1,      # Number of output values
    too_small=0,      # Minimum sample size
    paired=True,      # Weights paired with data
    kwd_samples=['weights']
)
def gmean(a, axis=0, dtype=None, weights=None):
    # Function body focuses purely on computation logic
    xp = array_namespace(a, weights)
    # ... geometric mean calculation ...
```

**Distribution Framework Design Pattern**

The distribution framework employs the template method pattern where:

1. **Base classes** (`rv_continuous`, `rv_discrete`) implement generic algorithms (pdf, cdf, rvs, stats, fit)
2. **Specific distributions** inherit and override internal methods (`_pdf`, `_cdf`, `_rvs`, `_stats`) to provide their mathematical definitions
3. **Shared infrastructure** handles parameter validation, loc/scale transformations, numerical integration, optimization

This allows ~100 probability distributions to share common infrastructure while specializing only their core mathematics.

**Sources:** [scipy/stats/_stats_py.py:92-231](), [scipy/stats/_distn_infrastructure.py:1-260](), [scipy/stats/_continuous_distns.py:1-80](), [scipy/stats/tests/test_stats.py:77-282]()

## Testing Infrastructure

SciPy employs a comprehensive multi-layered testing strategy to ensure correctness across diverse numerical algorithms:

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Data Sources"
        exact["Known Exact Values<br/>Mathematical identities<br/>Simple test cases"]
        reference["External Reference Implementations<br/>R, MATLAB, Boost, GSL"]
        mpmath_ref["mpmath High Precision<br/>400+ decimal places<br/>Definitive numerical validation"]
        regression["Regression Data<br/>.npz files<br/>Historical bug fixes"]
    end
    
    subgraph "Test Strategies"
        parametric["Parametric Testing<br/>@pytest.mark.parametrize<br/>Test all distributions<br/>Test all metrics"]
        common_suites["Common Test Suites<br/>check_named_results<br/>Systematic validation"]
        backend_compat["Backend Compatibility<br/>make_xp_test_case<br/>NumPy/JAX/CuPy/PyTorch/Dask"]
        numerical_val["Numerical Validation<br/>assert_allclose<br/>Tolerance management"]
    end
    
    subgraph "Module-Specific Testing"
        test_stats["test_stats.py<br/>~10,000 lines<br/>axis_nan_policy across 40+ functions"]
        test_dists["test_distributions.py<br/>Systematic distribution testing<br/>KS tests, moments, entropy"]
        test_linalg["test_basic.py, test_decomp.py<br/>LAPACK reference validation<br/>Ill-conditioned matrices"]
        test_signal["test_signaltools.py<br/>Filter stability<br/>Convolution methods"]
    end
    
    exact --> parametric
    reference --> numerical_val
    mpmath_ref --> numerical_val
    regression --> parametric
    
    parametric --> test_stats
    parametric --> test_dists
    common_suites --> test_stats
    backend_compat --> test_stats
    backend_compat --> test_signal
    numerical_val --> test_linalg
```

**Testing Patterns:**

1. **Parametric Testing** - Use `@pytest.mark.parametrize` to iterate over all distributions, distance metrics, or parameter combinations systematically

2. **Reference Validation** - Compare SciPy output against:
   - R statistical packages
   - MATLAB implementations
   - Boost C++ library
   - GNU Scientific Library (GSL)
   - mpmath with 400+ decimal places of precision

3. **Backend Compatibility Testing** - The `make_xp_test_case` decorator automatically generates test variants for each supported array backend (NumPy, CuPy, JAX, PyTorch, Dask)

4. **Common Test Suites** - Reusable test patterns like `check_named_results` ensure consistent behavior across similar functions (e.g., all result objects have expected attributes)

5. **Regression Protection** - Store expected outputs in `.npz` files for historical bug fixes to prevent regressions

**Example: Backend-Compatible Testing** from [scipy/stats/tests/test_stats.py:399-433]():
```python
@make_xp_test_case(stats.pearsonr)
class TestPearsonr:
    def test_basic(self, xp):
        # xp is numpy, cupy, jax.numpy, etc.
        a = xp.asarray([-1, 0, 1])
        b = xp.asarray([0, 0, 3])
        r, prob = stats.pearsonr(a, b)
        xp_assert_close(r, xp.asarray(3**0.5/2))
```

**Sources:** [scipy/stats/tests/test_stats.py:1-60](), [scipy/stats/tests/test_distributions.py:1-45](), [scipy/linalg/tests/test_basic.py:1-27](), [scipy/signal/tests/test_signaltools.py:1-40]()

## Performance Optimization Strategy

SciPy employs a sophisticated multi-layered approach to performance optimization, progressively moving from Python to compiled implementations for performance-critical operations:

### Performance Optimization Layers

```mermaid
graph TB
    subgraph "Implementation Languages"
        python["Pure Python<br/>Parameter validation<br/>API interface<br/>Dispatch logic"]
        cython["Cython (.pyx)<br/>C-speed with Python syntax<br/>Type annotations<br/>Moderate speedup"]
        c_cpp["C/C++<br/>Manual optimization<br/>SIMD vectorization<br/>Template metaprogramming"]
        fortran["Fortran Libraries<br/>LAPACK, BLAS<br/>FITPACK, ARPACK<br/>Battle-tested algorithms"]
    end
    
    subgraph "Optimization Techniques"
        gil_release["GIL Release<br/>Multi-threading<br/>OpenMP parallelization"]
        simd["SIMD Vectorization<br/>Auto-vectorization<br/>Manual intrinsics"]
        batching["Batched Operations<br/>_batched_linalg<br/>Multiple matrices at once"]
        memory["Memory Optimization<br/>Sparse formats<br/>In-place operations"]
    end
    
    subgraph "Module-Specific Examples"
        stats_perf["scipy.stats<br/>Python: validation<br/>Cython: rankdata<br/>Fortran: special functions"]
        signal_perf["scipy.signal<br/>Python: method selection<br/>C: _sigtools<br/>Fortran: FITPACK"]
        linalg_perf["scipy.linalg<br/>Python: interface<br/>C++: batched ops<br/>Fortran: LAPACK/BLAS"]
        spatial_perf["scipy.spatial.distance<br/>Python: metric selection<br/>C++: ILP optimization<br/>Manual loop unrolling"]
    end
    
    python --> cython
    cython --> c_cpp
    c_cpp --> fortran
    
    c_cpp --> gil_release
    c_cpp --> simd
    c_cpp --> batching
    c_cpp --> memory
    
    python --> stats_perf
    python --> signal_perf
    python --> linalg_perf
    python --> spatial_perf
```

**Optimization by Module:**

- **scipy.stats**: Python validation/API → Cython (`_stats.pyx` for `rankdata`, `kendalltau`) → Special functions (Fortran/C)
- **scipy.signal**: Python dispatch → C extensions (`_sigtools` for correlation) → FITPACK (Fortran splines)
- **scipy.linalg**: Python interface → C++ (`_batched_linalg.cc`) → LAPACK/BLAS (Fortran)
- **scipy.spatial**: Python metric selection → C++ template metaprogramming → ILP optimization with manual loop unrolling
- **scipy.sparse**: Python format dispatch → C++ `_sparsetools` and Cython compressed format implementations

**Advanced Optimization Techniques:**

1. **Global Interpreter Lock (GIL) Release** - C/C++/Cython code releases the GIL during expensive computations, enabling true parallel execution in multi-threaded contexts

2. **SIMD Vectorization** - Single Instruction Multiple Data operations process multiple values simultaneously. SciPy uses both compiler auto-vectorization (with pragmas) and manual SIMD intrinsics

3. **Batched Operations** - The `_batched_linalg` module processes multiple matrices simultaneously, improving cache utilization and reducing function call overhead

4. **Template Metaprogramming** - C++ templates enable compile-time optimization. Distance calculations use templates to specialize code for each metric without runtime overhead

5. **Instruction-Level Parallelism (ILP)** - Manual loop unrolling and careful instruction ordering maximize CPU pipeline utilization in tight inner loops

**Sources:** [scipy/stats/_stats_py.py:27-28](), [scipy/linalg/tests/test_basic.py:1-27](), [scipy/spatial reference in diagrams]

## Key Architectural Principles

1. **Modular Organization** - Clear separation of concerns with domain-specific modules (stats, optimize, linalg, signal, sparse, spatial, special, interpolate, cluster)

2. **Layered Architecture** - Consistent four-layer pattern (public facade → private Python → compiled extensions → external libraries) throughout the codebase

3. **Backend Agnostic** - Array API compatibility infrastructure (`scipy._lib._array_api`) enables seamless operation with NumPy, CuPy, JAX, PyTorch, and Dask

4. **Standardized Patterns** - Decorators like `@_axis_nan_policy_factory` eliminate boilerplate by standardizing parameter handling across dozens of functions

5. **Template Methods** - Distribution framework uses template method pattern to share infrastructure across ~100 distributions while specializing mathematics

6. **Comprehensive Testing** - Multi-source validation (exact values, external references, high-precision mpmath) combined with automatic backend compatibility testing

7. **Progressive Optimization** - Performance improvements move from Python → Cython → C/C++ → Fortran as needed, with advanced techniques (SIMD, ILP, batching, threading)

8. **API Stability** - Public/private module separation and `_sub_module_deprecation` mechanism enable internal refactoring while maintaining backward compatibility

**Sources:** All sections above

---

For detailed subsystem documentation, refer to the specialized pages: [Common Architecture Patterns](#2), [scipy.stats](#3), [scipy.optimize](#5), [scipy.linalg](#6), [scipy.sparse](#7), [scipy.signal](#4), [scipy.spatial and scipy.cluster](#10), [Testing Infrastructure](#11).

---

