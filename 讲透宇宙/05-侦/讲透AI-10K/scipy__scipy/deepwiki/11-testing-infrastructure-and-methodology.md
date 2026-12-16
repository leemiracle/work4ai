<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 11 Testing Infrastructure and Methodology · fetched 2026-11-19 -->

# Testing Infrastructure and Methodology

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
- [scipy/special/__init__.py](scipy/special/__init__.py)
- [scipy/special/_basic.py](scipy/special/_basic.py)
- [scipy/special/_gufuncs_docs.cpp](scipy/special/_gufuncs_docs.cpp)
- [scipy/special/_lambertw.py](scipy/special/_lambertw.py)
- [scipy/special/_orthogonal.py](scipy/special/_orthogonal.py)
- [scipy/special/_sf_error.py](scipy/special/_sf_error.py)
- [scipy/special/_spfun_stats.py](scipy/special/_spfun_stats.py)
- [scipy/special/add_newdocs.py](scipy/special/add_newdocs.py)
- [scipy/special/basic.py](scipy/special/basic.py)
- [scipy/special/orthogonal.py](scipy/special/orthogonal.py)
- [scipy/special/sf_error.py](scipy/special/sf_error.py)
- [scipy/special/specfun.py](scipy/special/specfun.py)
- [scipy/special/spfun_stats.py](scipy/special/spfun_stats.py)
- [scipy/special/tests/test_basic.py](scipy/special/tests/test_basic.py)
- [scipy/special/tests/test_cython_special.py](scipy/special/tests/test_cython_special.py)
- [scipy/special/tests/test_data.py](scipy/special/tests/test_data.py)
- [scipy/special/tests/test_exponential_integrals.py](scipy/special/tests/test_exponential_integrals.py)
- [scipy/special/tests/test_lambertw.py](scipy/special/tests/test_lambertw.py)
- [scipy/special/tests/test_legendre.py](scipy/special/tests/test_legendre.py)
- [scipy/special/tests/test_mpmath.py](scipy/special/tests/test_mpmath.py)
- [scipy/special/tests/test_orthogonal.py](scipy/special/tests/test_orthogonal.py)
- [scipy/special/tests/test_pcf.py](scipy/special/tests/test_pcf.py)
- [scipy/special/tests/test_pdtr.py](scipy/special/tests/test_pdtr.py)
- [scipy/special/tests/test_spfun_stats.py](scipy/special/tests/test_spfun_stats.py)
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

This document describes the comprehensive testing infrastructure and methodology used throughout the SciPy codebase. It covers test data sources, testing strategies, backend compatibility testing, parametric testing patterns, common test suites, and module-specific testing approaches. For information about the array API compatibility layer that enables backend testing, see [Array API Compatibility Layer](#2.2).

## Test Data Sources

SciPy employs multiple sources of test data to ensure correctness across diverse scenarios:

```mermaid
graph TB
    subgraph "Test Data Sources"
        known["Known Exact Values<br/>scipy.stats.tests.test_stats.py:66-75<br/>Simple analytically-computable cases"]
        reference["External Reference Libraries<br/>R, MATLAB, Boost, GSL<br/>Cross-validation against<br/>established implementations"]
        mpmath["High-Precision Validation<br/>mpmath with 50-400 digits<br/>scipy.special.tests.test_mpmath.py"]
        property["Property-Based Testing<br/>hypothesis library<br/>scipy.stats.tests.test_stats.py:16"]
        regression["Regression Test Data<br/>.npz files with<br/>pre-computed results"]
    end
    
    subgraph "Usage in Tests"
        numeric["Numerical Validation<br/>assert_allclose with<br/>rtol, atol tolerances"]
        parametric["Parametric Tests<br/>@pytest.mark.parametrize<br/>Iterate over test cases"]
        fuzzing["Fuzzing & Edge Cases<br/>Random input generation<br/>Boundary conditions"]
    end
    
    known --> parametric
    reference --> numeric
    mpmath --> numeric
    property --> fuzzing
    regression --> parametric
```

**Sources:** [scipy/stats/tests/test_stats.py:1-100](), [scipy/special/tests/test_mpmath.py:1-50](), [scipy/stats/tests/test_distributions.py:1-50]()

### Known Exact Values

Test datasets with analytically known results are used for basic validation:

| Dataset | Source | Purpose |
|---------|--------|---------|
| `X = [1,2,3,4,5,6,7,8,9]` | [scipy/stats/tests/test_stats.py:66]() | Basic statistical properties |
| `ZERO`, `BIG`, `LITTLE` | [scipy/stats/tests/test_stats.py:67-71]() | Numerical stability testing |
| `HUGE`, `TINY` | [scipy/stats/tests/test_stats.py:72-73]() | Extreme value handling |

**Sources:** [scipy/stats/tests/test_stats.py:66-75]()

### External Reference Libraries

Tests validate against established implementations:

- **R**: Statistical functions compared via `stats.pearsonr` expected values computed with R 3.6.2 `cor.test` ([scipy/stats/tests/test_stats.py:545-568]())
- **MATLAB**: Signal processing and filter design functions
- **Boost**: Special functions validated against Boost Math library ([scipy/stats/tests/test_distributions.py:728]())
- **GSL**: GNU Scientific Library for special functions
- **mpmath**: High-precision arithmetic with 50+ decimal places for critical validation ([scipy/special/tests/test_mpmath.py:1-100]())

**Sources:** [scipy/stats/tests/test_stats.py:545-568](), [scipy/stats/tests/test_distributions.py:110-140](), [scipy/special/tests/test_mpmath.py:1-50]()

### Property-Based Testing

The `hypothesis` library generates random test cases to verify properties:

```python
# scipy/stats/tests/test_stats.py:15-16
import hypothesis.extra.numpy as npst
import hypothesis
```

Property-based tests verify invariants without specifying exact outputs, useful for:
- Distribution symmetries
- Algebraic properties (e.g., `dist.cdf(dist.ppf(q)) ≈ q`)
- Monotonicity and boundedness constraints

**Sources:** [scipy/stats/tests/test_stats.py:15-16]()

### Regression Test Data

Pre-computed results stored in `.npz` files preserve historical bug fixes and ensure no regressions occur. These datasets capture edge cases discovered through bug reports.

**Sources:** [scipy/stats/tests/test_distributions.py:1-50]()

## Testing Strategies

```mermaid
graph TB
    subgraph "Parametric Testing"
        param_mark["@pytest.mark.parametrize<br/>Decorator-based iteration"]
        param_iter["Iterate over distributions<br/>distcont, distdiscrete"]
        param_metrics["Iterate over distance metrics<br/>20+ metrics in spatial.distance"]
    end
    
    subgraph "Common Test Suites"
        check_named["check_named_results()<br/>Verify result object attributes"]
        check_dist["Distribution checks<br/>check_normalization<br/>check_moment, check_entropy"]
        check_op["Operator overloading<br/>scipy.sparse matrix ops"]
    end
    
    subgraph "Backend Compatibility"
        make_xp["make_xp_test_case(func)<br/>Parametrize across backends"]
        xp_assert["xp_assert_close<br/>xp_assert_equal<br/>Backend-agnostic assertions"]
        skip_xp["@skip_xp_backends<br/>@xfail_xp_backends<br/>Backend-specific exclusions"]
    end
    
    subgraph "Numerical Validation"
        tolerances["assert_allclose<br/>rtol, atol parameters<br/>Context-specific precision"]
        nulp["assert_array_almost_equal_nulp<br/>Units in Last Place validation"]
        special_cases["NaN, Inf, edge values<br/>Boundary condition testing"]
    end
    
    param_mark --> check_named
    param_iter --> check_dist
    make_xp --> xp_assert
    xp_assert --> tolerances
```

**Sources:** [scipy/stats/tests/test_stats.py:81-127](), [scipy/stats/tests/common_tests.py:1-100](), [scipy/_lib/_array_api.py:1-100]()

### Parametric Testing

The `@pytest.mark.parametrize` decorator enables testing functions across multiple parameter sets:

```python
# Example from scipy/stats/tests/test_stats.py:553-559
@skip_xp_backends(np_only=True)
@pytest.mark.parametrize('alternative, pval, rlow, rhigh, sign',
        [('two-sided', 0.325800137536, -0.814938968841, 0.99230697523, 1),
         ('less', 0.8370999312316, -1, 0.985600937290653, 1),
         ('greater', 0.1629000687684, -0.6785654158217636, 1, 1), ...])
def test_basic_example(self, alternative, pval, rlow, rhigh, sign, xp):
    # Test multiple scenarios with different parameters
```

Common parametric patterns:
- **Distribution iteration**: Test all 100+ distributions with standard checks ([scipy/stats/tests/test_continuous_basic.py:1-100]())
- **Method comparison**: Compare `method='fft'` vs `method='direct'` ([scipy/signal/tests/test_signaltools.py:42-166]())
- **Alternative hypotheses**: Test `alternative='two-sided'|'less'|'greater'` ([scipy/stats/tests/test_stats.py:553-576]())

**Sources:** [scipy/stats/tests/test_stats.py:553-576](), [scipy/signal/tests/test_signaltools.py:42-166](), [scipy/stats/tests/test_continuous_basic.py:1-50]()

### Common Test Suites

Reusable test functions verify consistent behavior across similar functions:

```mermaid
graph LR
    subgraph "scipy.stats Common Tests"
        check_named["check_named_results()"]
        check_norm["check_normalization()"]
        check_moment["check_moment()"]
        check_entropy["check_entropy()"]
        check_pickling["check_pickling()"]
    end
    
    subgraph "Applied To"
        stats_funcs["40+ stats functions<br/>pearsonr, spearmanr, etc."]
        distributions["100+ distributions<br/>norm, beta, gamma, etc."]
    end
    
    check_named --> stats_funcs
    check_norm --> distributions
    check_moment --> distributions
    check_entropy --> distributions
    check_pickling --> distributions
```

**Sources:** [scipy/stats/tests/common_tests.py:1-100](), [scipy/stats/tests/test_stats.py:33]()

#### check_named_results

Validates that result objects have the expected attributes:

```python
# scipy/stats/tests/test_stats.py:401-405
def test_pearsonr_result_attributes(self):
    res = stats.pearsonr(X, X)
    attributes = ('correlation', 'pvalue')
    check_named_results(res, attributes)
    assert_equal(res.correlation, res.statistic)
```

**Sources:** [scipy/stats/tests/test_stats.py:401-405](), [scipy/stats/tests/common_tests.py:1-50]()

#### Distribution Checks

Common validation for probability distributions ([scipy/stats/tests/test_continuous_basic.py:10-22]()):
- `check_normalization`: Verify PDF integrates to 1
- `check_moment`: Compare computed moments with expected values
- `check_mean_expect`, `check_var_expect`: Verify mean and variance calculations
- `check_entropy`: Validate entropy computation
- `check_edge_support`: Test behavior at distribution boundaries

**Sources:** [scipy/stats/tests/test_continuous_basic.py:10-22]()

### Backend Compatibility Testing

The `make_xp_test_case` decorator parametrizes tests across multiple array backends:

```mermaid
graph TB
    subgraph "Test Decorator"
        make_xp["@make_xp_test_case(func)<br/>scipy._lib._array_api"]
    end
    
    subgraph "Supported Backends"
        numpy["numpy.ndarray<br/>Default/reference"]
        cupy["cupy.ndarray<br/>GPU arrays"]
        jax["jax.numpy.ndarray<br/>Autodiff/JIT"]
        torch["torch.Tensor<br/>Deep learning"]
        dask["dask.array<br/>Lazy/distributed"]
    end
    
    subgraph "Test Execution"
        xp_param["xp parameter injected<br/>Array namespace object"]
        xp_assert["xp_assert_close<br/>xp_assert_equal"]
        skip["@skip_xp_backends<br/>@xfail_xp_backends"]
    end
    
    make_xp --> numpy
    make_xp --> cupy
    make_xp --> jax
    make_xp --> torch
    make_xp --> dask
    
    numpy --> xp_param
    cupy --> xp_param
    xp_param --> xp_assert
    xp_assert --> skip
```

**Sources:** [scipy/_lib/_array_api.py:1-100](), [scipy/stats/tests/test_stats.py:41-46]()

#### Usage Pattern

```python
# scipy/stats/tests/test_stats.py:81-88
@make_xp_test_case(stats.tmean)
def test_tmean(self, xp):
    default_dtype = xp_default_dtype(xp)
    x = xp.asarray(X, dtype=default_dtype)
    
    y = stats.tmean(x, (2, 8), (True, True))
    xp_assert_close(y, xp.asarray(5.0))
```

The decorator automatically:
1. Runs the test for each supported backend
2. Injects `xp` parameter with the array namespace
3. Handles backend-specific behavior differences
4. Skips/xfails backends marked with decorators

**Sources:** [scipy/stats/tests/test_stats.py:81-88]()

#### Backend-Specific Exclusions

```python
# scipy/stats/tests/test_stats.py:192-207
@skip_xp_backends(np_only=True,
                  reason="Only NumPy arrays support scalar input/`nan_policy`.")
def test_tmin_scalar_and_nanpolicy(self, xp):
    assert_equal(stats.tmin(4), 4)
    # ...

@skip_xp_backends("jax.numpy",
                  reason="jax returns floats; scipy returns ints; cf gh-6076")
def test_basic(self, xp):
    # Test that should be skipped for JAX
```

**Sources:** [scipy/stats/tests/test_stats.py:192-207](), [scipy/signal/tests/test_signaltools.py:45-55]()

### Numerical Validation

Tests use context-appropriate tolerances based on numerical precision requirements:

| Function | Tolerance Strategy | Example |
|----------|-------------------|---------|
| `assert_allclose` | Relative & absolute | `rtol=1e-15, atol=1e-15` |
| `assert_almost_equal` | Decimal places | `decimal=6` |
| `assert_array_almost_equal_nulp` | Units in Last Place | `nulp=3` |

**Sources:** [scipy/stats/tests/test_stats.py:19-22]()

#### Tolerance Selection

```python
# scipy/stats/tests/test_stats.py:469-471
# Expected values computed with mpmath with 80 digits of precision
xp_assert_close(r, xp.asarray(0.7272930540750450, dtype=xp.float64))
xp_assert_close(p, xp.asarray(0.1637805429533202, dtype=xp.float64))
```

Tolerance values depend on:
- **Algorithm precision**: Higher tolerance for iterative methods
- **Input scale**: Relative tolerance adjusts with magnitude
- **Backend differences**: Looser tolerance for GPU/JIT backends ([scipy/stats/tests/test_stats.py:469-471]())

**Sources:** [scipy/stats/tests/test_stats.py:469-471]()

## Module-Specific Testing Patterns

```mermaid
graph TB
    subgraph "scipy.stats Testing"
        stats_wilkinson["Wilkinson's Statistics Quiz<br/>test_stats.py:52-59<br/>Essential functionality baseline"]
        stats_axis["axis_nan_policy Testing<br/>40+ functions tested<br/>with axis & nan_policy"]
        stats_dist["Distribution Testing<br/>100+ distributions<br/>Systematic validation"]
    end
    
    subgraph "scipy.linalg Testing"
        linalg_decomp["Decomposition Tests<br/>Orthogonality preservation<br/>Reconstruction accuracy"]
        linalg_cond["Conditioning Tests<br/>Ill-conditioned matrices<br/>Singular value handling"]
        linalg_overwrite["No-overwrite Checks<br/>assert_no_overwrite()"]
    end
    
    subgraph "scipy.signal Testing"
        signal_methods["Method Comparison<br/>'direct' vs 'fft'<br/>'auto' selection"]
        signal_stability["Filter Stability<br/>Pole-zero analysis<br/>Frequency response"]
        signal_ref["Reference Implementations<br/>Compare with MATLAB/R"]
    end
    
    subgraph "scipy.special Testing"
        special_systematic["Systematic Testing<br/>TestSystematic class<br/>Grid-based validation"]
        special_mpmath["mpmath Reference<br/>50-400 digit precision<br/>Critical validation"]
        special_boost["Boost Comparison<br/>Cross-library validation"]
    end
```

**Sources:** [scipy/stats/tests/test_stats.py:1-100](), [scipy/linalg/tests/test_basic.py:1-50](), [scipy/signal/tests/test_signaltools.py:1-50](), [scipy/special/tests/test_basic.py:1-50]()

### scipy.stats Module Testing

#### Wilkinson's Statistics Quiz

Tests based on Wilkinson's Statistics Quiz validate essential functionality ([scipy/stats/tests/test_stats.py:52-59]()):

```python
# scipy/stats/tests/test_stats.py:1-8
""" Test functions for stats module

    WRITTEN BY LOUIS LUANGKESORN <lluang@yahoo.com> FOR THE STATS MODULE
    BASED ON WILKINSON'S STATISTICS QUIZ
    https://www.stanford.edu/~clint/bench/wilk.txt
"""
```

The quiz provides standard datasets (`X`, `BIG`, `LITTLE`, `HUGE`, `TINY`, `ROUND`) for testing numerical robustness across extreme scales.

**Sources:** [scipy/stats/tests/test_stats.py:1-8](), [scipy/stats/tests/test_stats.py:66-75]()

#### axis_nan_policy Testing

The `_axis_nan_policy` infrastructure is systematically tested across 40+ functions ([scipy/stats/tests/test_axis_nan_policy.py:1-100]()):

- **Axis handling**: Tests with `axis=0`, `axis=1`, `axis=None`
- **NaN policies**: `'propagate'`, `'omit'`, `'raise'`
- **Broadcasting**: Multi-dimensional arrays with different axis specifications
- **Small sample warnings**: Tests for `SmallSampleWarning` with insufficient data

**Sources:** [scipy/stats/tests/test_axis_nan_policy.py:1-100](), [scipy/stats/tests/test_stats.py:34-36]()

#### Distribution Testing

Systematic validation of 100+ probability distributions ([scipy/stats/tests/test_distributions.py:1-100](), [scipy/stats/tests/test_continuous_basic.py:1-100]()):

```python
# scipy/stats/tests/test_continuous_basic.py:40-45
DECIMAL = 5  # specify the precision of the tests

xslow_test_cont_basic = {'studentized_range', 'kstwo', 'ksone', ...}
slow_test_cont_basic = {'crystalball', 'powerlognorm', 'pearson3'}
```

Test categories:
- **Basic properties**: PDF/CDF/PPF consistency, normalization
- **Moment calculations**: Mean, variance, skewness, kurtosis
- **Entropy computation**: Differential entropy validation
- **Fitting**: MLE and method of moments parameter estimation
- **Special cases**: Boundary values, extreme parameters

**Sources:** [scipy/stats/tests/test_distributions.py:1-100](), [scipy/stats/tests/test_continuous_basic.py:40-65]()

### scipy.linalg Module Testing

#### Decomposition Validation

Linear algebra decomposition tests verify ([scipy/linalg/tests/test_decomp.py:1-50]()):

- **Orthogonality**: `Q.T @ Q ≈ I` for QR, SVD decompositions
- **Reconstruction**: `A ≈ Q @ R` or `A ≈ U @ Σ @ V.H`
- **Determinant preservation**: `det(A) ≈ product(singular_values)`
- **Eigenvalue ordering**: Proper sorting of eigenvalues

**Sources:** [scipy/linalg/tests/test_decomp.py:1-50]()

#### Conditioning and Singular Matrices

Tests explicitly check behavior with ill-conditioned and singular matrices:

```python
# Tests verify LinAlgError raised for singular matrices
# Tests verify warning for near-singular matrices
# Tests verify numerical stability with high condition numbers
```

**Sources:** [scipy/linalg/tests/test_basic.py:1-50]()

#### No-Overwrite Testing

The `assert_no_overwrite` utility verifies that functions respect the `overwrite_a` parameter:

```python
# scipy/linalg/tests/test_basic.py:29-31
parametrize_overwrite_arg = pytest.mark.parametrize(
    "overwrite_kw", [{"overwrite_a": True}, {"overwrite_a": False}, {}]
)
```

**Sources:** [scipy/linalg/tests/test_basic.py:29-31]()

### scipy.signal Module Testing

#### Method Comparison

Signal processing functions support multiple methods, and tests validate consistency:

```python
# scipy/signal/tests/test_signaltools.py:89-99
@xfail_xp_backends("jax.numpy", reason="disagreement between methods")
def test_broadcastable(self, xp):
    # ...
    x = convolve(a, xp.reshape(b, tuple(b_shape)), method='direct')
    y = convolve(a, xp.reshape(b, tuple(b_shape)), method='fft')
    xp_assert_close(x, y, atol=1e-14)
```

Methods tested:
- `'direct'`: Time-domain convolution
- `'fft'`: Frequency-domain via FFT
- `'auto'`: Automatic selection based on input size

**Sources:** [scipy/signal/tests/test_signaltools.py:89-99]()

#### Filter Stability Testing

Digital filter tests verify:
- **Pole locations**: All poles inside unit circle for stability
- **Frequency response**: Magnitude and phase at test frequencies
- **Zero-pole-gain conversions**: Consistency across representations
- **Filter cascades**: SOS (second-order sections) vs transfer function

**Sources:** [scipy/signal/tests/test_filter_design.py:1-100]()

### scipy.special Module Testing

#### Systematic Testing

The `TestSystematic` class provides grid-based validation of special functions:

```python
# Grid-based testing across parameter space
# Compare against mpmath with high precision
# Verify function properties (monotonicity, bounds)
```

**Sources:** [scipy/special/tests/test_basic.py:1-100]()

#### mpmath High-Precision Validation

Critical functions validated against mpmath with 50-400 decimal places ([scipy/special/tests/test_mpmath.py:1-100]()):

```python
# Example validation pattern:
# 1. Compute reference value with mpmath at 50+ digits
# 2. Compare scipy result with rtol=1e-14 or better
# 3. Document expected value in test comment
```

**Sources:** [scipy/special/tests/test_mpmath.py:1-100]()

## Test Infrastructure Components

```mermaid
graph TB
    subgraph "Core Testing Utilities"
        array_api["scipy._lib._array_api<br/>make_xp_test_case<br/>xp_assert_close/equal<br/>skip_xp_backends"]
        common_tests["scipy.stats.tests.common_tests<br/>check_named_results<br/>check_normalization<br/>Distribution validation"]
        testutils["scipy.special._testutils<br/>FuncData<br/>assert_func_equal<br/>with_special_errors"]
    end
    
    subgraph "Test Markers and Decorators"
        pytest_markers["@pytest.mark.parametrize<br/>@pytest.mark.slow<br/>@pytest.mark.xslow<br/>@pytest.mark.xfail"]
        custom_markers["@make_xp_test_case<br/>@skip_xp_backends<br/>@xfail_xp_backends"]
    end
    
    subgraph "Assertion Utilities"
        numpy_assert["numpy.testing<br/>assert_allclose<br/>assert_array_equal<br/>assert_almost_equal"]
        xp_assert["Backend-agnostic<br/>xp_assert_close<br/>xp_assert_equal"]
        scipy_assert["scipy.linalg._testutils<br/>assert_no_overwrite"]
    end
    
    array_api --> custom_markers
    common_tests --> numpy_assert
    testutils --> numpy_assert
    custom_markers --> xp_assert
```

**Sources:** [scipy/_lib/_array_api.py:1-100](), [scipy/stats/tests/common_tests.py:1-50](), [scipy/special/_testutils.py:1-50]()

### make_xp_test_case

The primary decorator for backend compatibility testing:

```python
# scipy/stats/tests/test_stats.py:81
@make_xp_test_case(stats.tmean)
def test_tmean(self, xp):
    # Test body receives xp (array namespace)
```

**Functionality:**
- Parametrizes test across all supported backends
- Injects `xp` parameter with array namespace object
- Handles backend-specific setup/teardown
- Respects `skip_xp_backends` and `xfail_xp_backends` decorators

**Sources:** [scipy/_lib/_array_api.py:1-100](), [scipy/stats/tests/test_stats.py:81]()

### xp_assert_close and xp_assert_equal

Backend-agnostic assertion functions that work across array types:

```python
# scipy/stats/tests/test_stats.py:87
xp_assert_close(y, xp.asarray(5.0))
xp_assert_equal(res.statistic, xp.asarray([1, -1, -1, 1.]))
```

These functions:
- Accept arrays from any supported backend
- Handle device placement (CPU/GPU)
- Apply appropriate tolerances for backend
- Convert types as needed for comparison

**Sources:** [scipy/_lib/_array_api_no_0d.py:1-50](), [scipy/stats/tests/test_stats.py:87]()

### FuncData

A utility class for testing special functions against reference data ([scipy/special/_testutils.py:1-100]()):

```python
# Example usage from scipy/special/tests/test_basic.py:145
dataset = np.asarray([
    (1000, 500, 2.70288240945436551e+299),
    (1002, 501, 1.08007396880791225e+300),
    # ... more test cases
])
FuncData(cephes.binom, dataset, (0, 1), 2, rtol=1e-12).check()
```

**Features:**
- Systematic testing across parameter grids
- Automatic tolerance checking
- Support for complex and multi-output functions

**Sources:** [scipy/special/_testutils.py:1-100](), [scipy/special/tests/test_basic.py:145]()

### Common Test Suite Functions

Reusable validation functions from `scipy.stats.tests.common_tests`:

| Function | Purpose | Applied To |
|----------|---------|-----------|
| `check_named_results` | Verify result object attributes | All hypothesis test functions |
| `check_normalization` | Verify PDF integrates to 1 | All continuous distributions |
| `check_moment` | Validate moment calculations | All distributions |
| `check_entropy` | Verify entropy computation | All distributions |
| `check_edge_support` | Test boundary behavior | All distributions |

**Sources:** [scipy/stats/tests/common_tests.py:1-100]()

## Test Execution Patterns

### Test Organization

```mermaid
graph TB
    subgraph "Test Classification"
        unit["Unit Tests<br/>Individual functions<br/>Fast execution"]
        integration["Integration Tests<br/>Multiple components<br/>Moderate speed"]
        slow["Slow Tests<br/>@pytest.mark.slow<br/>Complex algorithms"]
        xslow["Extra Slow Tests<br/>@pytest.mark.xslow<br/>Exhaustive validation"]
    end
    
    subgraph "Test Selection"
        markers["Test Markers<br/>Filter by marker"]
        skip["Skip Patterns<br/>Platform-specific<br/>Backend-specific"]
        xfail["Expected Failures<br/>Known issues<br/>Precision limits"]
    end
    
    subgraph "Execution Strategy"
        parallel["Parallel Execution<br/>pytest-xdist"]
        sequential["Sequential Tests<br/>Resource contention"]
        conditional["Conditional Skip<br/>Missing dependencies"]
    end
    
    unit --> markers
    slow --> markers
    xslow --> markers
    markers --> parallel
    skip --> conditional
    xfail --> sequential
```

**Sources:** [scipy/stats/tests/test_continuous_basic.py:40-60]()

### Slow Test Management

Tests are categorized by execution time:

```python
# scipy/stats/tests/test_continuous_basic.py:47-60
xslow_test_cont_basic = {'studentized_range', 'kstwo', 'ksone', ...}
slow_test_cont_basic = {'crystalball', 'powerlognorm', 'pearson3'}
xslow_test_moments = {'studentized_range', 'ksone', 'vonmises', ...}
slow_fit_mle = {'exponweib', 'genexpon', 'genhyperbolic', ...}
xslow_fit_mle = {'gausshyper', 'ncf', 'ncx2', ...}
skip_fit_mle = {'levy_stable', 'studentized_range'}  # >10 minutes
```

**Execution:**
- Default: Run only fast tests
- `pytest -m slow`: Include slow tests (>0.5s)
- `pytest -m xslow`: Include extra slow tests (>1s)

**Sources:** [scipy/stats/tests/test_continuous_basic.py:47-60]()

### Regression Test Strategy

When bugs are fixed, tests are added to prevent regressions:

```python
# scipy/stats/tests/test_distributions.py:864-879
def test_gh4130(self):
    # Previously, a fudge factor used to distinguish between theoretically
    # and numerically different probability masses was 1e-4; it has been
    # tightened to fix gh4130. Accuracy checked against R fisher.test.
    x = [[6, 37], [108, 200]]
    res = stats.fisher_exact(x)
    assert_allclose(res[1], 0.005092697748126)
```

Pattern:
1. Document the GitHub issue number in test name (`test_gh####`)
2. Add comment explaining the bug
3. Include reference values from external validation
4. Test the specific edge case that triggered the bug

**Sources:** [scipy/stats/tests/test_distributions.py:864-879]()

## Summary

The SciPy testing infrastructure provides comprehensive validation through:

1. **Multi-source test data**: Known values, external references (R, MATLAB, Boost, GSL), high-precision mpmath validation, property-based testing, and regression datasets

2. **Layered testing strategies**: Parametric testing across parameter spaces, common test suites for similar functions, backend compatibility testing with `make_xp_test_case`, and numerical validation with context-appropriate tolerances

3. **Module-specific patterns**: Stats module tests based on Wilkinson's Quiz and systematic distribution validation, linalg tests for orthogonality and conditioning, signal tests for method comparison and stability, and special function tests with systematic grid-based validation

4. **Robust infrastructure**: Backend-agnostic assertions (`xp_assert_close`), reusable validation functions, organized test classification (unit/slow/xslow), and comprehensive regression test coverage

This multi-layered approach ensures numerical correctness, cross-platform compatibility, and long-term stability across the diverse scientific computing functionality provided by SciPy.

**Sources:** [scipy/stats/tests/test_stats.py:1-800](), [scipy/_lib/_array_api.py:1-100](), [scipy/stats/tests/common_tests.py:1-100](), [scipy/special/tests/test_mpmath.py:1-100](), [scipy/linalg/tests/test_decomp.py:1-50](), [scipy/signal/tests/test_signaltools.py:1-200]()