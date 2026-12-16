<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 3 scipy.stats - Statistical Analysis · fetched 2026-11-19 -->

# scipy.stats - Statistical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/tutorial/stats.rst](doc/source/tutorial/stats.rst)
- [doc/source/tutorial/stats/continuous.rst](doc/source/tutorial/stats/continuous.rst)
- [doc/source/tutorial/stats/continuous_studentized_range.rst](doc/source/tutorial/stats/continuous_studentized_range.rst)
- [doc/source/tutorial/stats/discrete.rst](doc/source/tutorial/stats/discrete.rst)
- [doc/source/tutorial/stats/discrete_betabinom.rst](doc/source/tutorial/stats/discrete_betabinom.rst)
- [scipy/_lib/_array_api.py](scipy/_lib/_array_api.py)
- [scipy/_lib/_util.py](scipy/_lib/_util.py)
- [scipy/_lib/tests/test__util.py](scipy/_lib/tests/test__util.py)
- [scipy/_lib/tests/test_array_api.py](scipy/_lib/tests/test_array_api.py)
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

The `scipy.stats` module is one of the largest subsystems in SciPy, providing comprehensive functionality for statistical analysis and probability theory. It encompasses two major areas:

1. **Statistical Functions**: Hypothesis tests, descriptive statistics, correlation measures, and statistical tests for comparing samples
2. **Probability Distributions**: A framework of 100+ continuous and discrete probability distributions with methods for density/mass functions, cumulative distribution functions, random variate generation, and parameter estimation

This page provides an architectural overview of the `scipy.stats` module. For detailed information about specific components:
- Statistical functions and hypothesis testing: see [3.1](#3.1)
- Probability distribution framework: see [3.2](#3.2)

The module follows SciPy's common architectural patterns (see [2](#2)) with public API modules delegating to private implementations and performance-critical code in Cython extensions.

Sources: [scipy/stats/__init__.py:1-20](), [scipy/stats/stats.py:1-42](), [scipy/stats/distributions.py:1-25]()

## Module Organization

The `scipy.stats` module follows a layered architecture with clear separation between public APIs, Python implementations, and compiled performance-critical code:

```mermaid
graph TB
    subgraph "Public API Layer"
        init["scipy.stats.__init__.py<br/>Main module exports"]
        stats_pub["scipy.stats.stats.py<br/>Statistical functions facade<br/>(deprecated)"]
        morestats_pub["scipy.stats.morestats.py<br/>Additional tests facade<br/>(deprecated)"]
        distributions_pub["scipy.stats.distributions.py<br/>Distribution exports"]
    end
    
    subgraph "Python Implementation Layer"
        stats_py["scipy.stats._stats_py.py<br/>Core statistical functions<br/>pearsonr, ttest, describe, etc."]
        morestats_py["scipy.stats._morestats.py<br/>Additional statistical tests<br/>shapiro, anderson, wilcoxon, etc."]
        continuous["scipy.stats._continuous_distns.py<br/>~100 continuous distributions"]
        discrete["scipy.stats._discrete_distns.py<br/>~20 discrete distributions"]
        infrastructure["scipy.stats._distn_infrastructure.py<br/>rv_continuous, rv_discrete<br/>base classes"]
        multivariate["scipy.stats._multivariate.py<br/>Multivariate distributions"]
        hypotests["scipy.stats._hypotests.py<br/>Advanced hypothesis tests"]
    end
    
    subgraph "Compiled Extensions Layer"
        stats_pyx["scipy.stats._stats.pyx<br/>Cython implementations<br/>rankdata, kendalltau"]
    end
    
    subgraph "Infrastructure Layer"
        axis_nan["scipy.stats._axis_nan_policy.py<br/>Standardizes axis & nan_policy<br/>across 40+ functions"]
        resampling["scipy.stats._resampling.py<br/>Bootstrap, permutation tests"]
    end
    
    init --> stats_py
    init --> morestats_py
    init --> distributions_pub
    
    stats_pub --> stats_py
    morestats_pub --> morestats_py
    distributions_pub --> continuous
    distributions_pub --> discrete
    distributions_pub --> infrastructure
    
    stats_py --> axis_nan
    morestats_py --> axis_nan
    hypotests --> axis_nan
    
    stats_py --> stats_pyx
    morestats_py --> infrastructure
    continuous --> infrastructure
    discrete --> infrastructure
```

**Key Organizational Patterns:**

- **Facade Pattern**: Public modules like `stats.py` and `morestats.py` serve as deprecated facades that delegate to private implementation modules using `_sub_module_deprecation`
- **Naming Convention**: Private implementation modules are prefixed with underscore (e.g., `_stats_py.py`, `_morestats.py`)
- **Layered Compilation**: Pure Python in `_stats_py.py`, performance-critical algorithms in `_stats.pyx` (Cython)
- **Shared Infrastructure**: `_axis_nan_policy.py` provides common parameter handling used across the module

Sources: [scipy/stats/__init__.py:1-216](), [scipy/stats/stats.py:1-42](), [scipy/stats/_stats_py.py:1-113](), [scipy/stats/_distn_infrastructure.py:1-50]()

## Dual Functionality: Statistics and Distributions

The `scipy.stats` module provides two distinct but complementary categories of functionality:

```mermaid
graph LR
    subgraph "Statistical Functions"
        hypothesis["Hypothesis Tests<br/>pearsonr, spearmanr<br/>ttest_1samp, ttest_ind<br/>mannwhitneyu, wilcoxon<br/>kstest, anderson"]
        descriptive["Descriptive Statistics<br/>gmean, hmean, mode<br/>skew, kurtosis<br/>describe, iqr<br/>zscore, sem"]
        correlation["Correlation & Association<br/>pearsonr, spearmanr<br/>kendalltau, pointbiserialr<br/>linregress"]
    end
    
    subgraph "Distribution Framework"
        continuous_dists["Continuous Distributions<br/>norm, beta, gamma<br/>t, chi2, f<br/>~100 distributions"]
        discrete_dists["Discrete Distributions<br/>binom, poisson<br/>hypergeom, nbinom<br/>~20 distributions"]
        multivar_dists["Multivariate Distributions<br/>multivariate_normal<br/>dirichlet, wishart"]
        methods["Common Methods<br/>pdf/pmf, cdf, sf<br/>rvs (sampling)<br/>fit (parameter estimation)"]
    end
    
    hypothesis --> result_objects["Result Objects<br/>SignificanceResult<br/>FitResult<br/>ConfidenceInterval"]
    descriptive --> result_objects
    
    continuous_dists --> methods
    discrete_dists --> methods
    multivar_dists --> methods
```

**Statistical Functions** ([scipy/stats/_stats_py.py:92-112]()):
- Accept arrays of data as input
- Return test statistics, p-values, and confidence intervals
- Use `_axis_nan_policy_factory` decorator for consistent parameter handling
- Return named tuples like `SignificanceResult(statistic, pvalue)`

**Probability Distributions** ([scipy/stats/_distn_infrastructure.py:1-50]()):
- Represent parametric probability distributions
- Provide methods for density evaluation, sampling, and parameter estimation
- Implemented as classes inheriting from `rv_continuous` or `rv_discrete`
- Can be "frozen" with fixed parameters to create callable distribution objects

Sources: [scipy/stats/__init__.py:32-216](), [scipy/stats/_stats_py.py:92-112](), [scipy/stats/_distn_infrastructure.py:233-365]()

## Core Infrastructure Components

### The _axis_nan_policy_factory System

One of the most important architectural elements in `scipy.stats` is the `_axis_nan_policy_factory` decorator, which standardizes how functions handle the `axis` and `nan_policy` parameters:

```mermaid
graph TB
    user["User calls function<br/>stats.pearsonr(x, y, axis=1)"]
    
    subgraph "Decorator Chain"
        xp_cap["@xp_capabilities()<br/>Declares array backend support"]
        axis_nan["@_axis_nan_policy_factory()<br/>Standardizes axis & nan_policy"]
    end
    
    subgraph "Processing Steps"
        validate["Parameter Validation<br/>Check axis bounds<br/>Check nan_policy value"]
        broadcast["Array Broadcasting<br/>Align input shapes<br/>Handle keepdims"]
        nan_handle["NaN Handling<br/>propagate: pass through<br/>omit: remove NaNs<br/>raise: error on NaN"]
        apply["Apply Function<br/>Call actual implementation<br/>on processed arrays"]
        reshape["Result Reshaping<br/>Restore proper output shape<br/>Handle keepdims"]
    end
    
    user --> xp_cap
    xp_cap --> axis_nan
    axis_nan --> validate
    validate --> broadcast
    broadcast --> nan_handle
    nan_handle --> apply
    apply --> reshape
    reshape --> result["Return Result Object"]
```

**Functions Using This Infrastructure** (40+ functions):
- Correlation functions: `pearsonr`, `spearmanr`, `kendalltau`
- T-tests: `ttest_1samp`, `ttest_ind`, `ttest_rel`
- Summary statistics: `gmean`, `hmean`, `skew`, `kurtosis`
- Trimmed statistics: `tmean`, `tvar`, `tsem`

**Configuration Options** [scipy/stats/_axis_nan_policy.py:1-100]():
- `n_samples`: Number of sample arguments expected
- `n_outputs`: Number of output values
- `paired`: Whether samples must have matching shapes
- `too_small`: Minimum sample size required
- `result_to_tuple`: How to unpack result objects
- `kwd_samples`: Keyword arguments that are also samples (e.g., `weights`)

Sources: [scipy/stats/_axis_nan_policy.py:1-100](), [scipy/stats/_stats_py.py:149-231](), [scipy/stats/_stats_py.py:399-473]()

### Result Objects and Named Tuples

The module uses structured result objects to return multiple values from statistical functions:

| Result Class | Fields | Used By |
|-------------|--------|---------|
| `SignificanceResult` | `statistic`, `pvalue` | Most hypothesis tests |
| `CorrelationResult` | `statistic`, `pvalue`, `correlation` | Correlation functions |
| `TtestResult` | `statistic`, `pvalue`, `df`, `confidence_interval()` | T-tests |
| `FitResult` | `params`, `success`, `message` | Distribution fitting |
| `ConfidenceInterval` | `low`, `high` | Confidence intervals |
| `ModeResult` | `mode`, `count` | Mode calculation |
| `DescribeResult` | `nobs`, `minmax`, `mean`, `variance`, `skewness`, `kurtosis` | `describe()` |

These result objects provide:
- **Named field access**: `result.statistic` instead of `result[0]`
- **Method attributes**: `result.confidence_interval()` for computing intervals
- **Backward compatibility**: Still work as tuples for unpacking

Sources: [scipy/stats/_stats_py.py:132-146](), [scipy/stats/_morestats.py:45-60](), [scipy/stats/_fit.py:1-50]()

## Integration with Other SciPy Modules

The `scipy.stats` module extensively leverages other SciPy subsystems:

```mermaid
graph TB
    subgraph "scipy.stats Components"
        stats_funcs["Statistical Functions<br/>_stats_py.py"]
        distributions["Distribution Classes<br/>_continuous_distns.py<br/>_discrete_distns.py"]
        fitting["Parameter Estimation<br/>fit() methods"]
        hypothesis["Hypothesis Tests<br/>_hypotests.py"]
    end
    
    subgraph "scipy.special - Special Functions"
        special_prob["Probability Functions<br/>ndtr (normal CDF)<br/>ndtri (normal quantile)"]
        special_gamma["Gamma Functions<br/>gamma, gammaln<br/>betaln, psi"]
        special_bessel["Bessel Functions<br/>For von Mises, etc."]
    end
    
    subgraph "scipy.optimize - Optimization"
        mle["Maximum Likelihood<br/>minimize() for MLE<br/>root_scalar() for equations"]
        fit_methods["Fitting Methods<br/>differential_evolution<br/>fmin"]
    end
    
    subgraph "scipy.integrate - Integration"
        quad["Numerical Integration<br/>quad() for expectations<br/>integrate.odeint"]
    end
    
    subgraph "scipy.linalg - Linear Algebra"
        decomp["Matrix Decomposition<br/>eigh, svd<br/>For multivariate"]
        solve["Linear Systems<br/>For covariance"]
    end
    
    distributions --> special_prob
    distributions --> special_gamma
    distributions --> special_bessel
    
    fitting --> mle
    fitting --> fit_methods
    
    distributions --> quad
    
    hypothesis --> special_prob
    stats_funcs --> special_gamma
    
    distributions --> decomp
    distributions --> solve
```

**Key Dependencies:**

1. **scipy.special**: Used for computing probability functions
   - Normal distribution: `ndtr()`, `ndtri()`, `log_ndtr()` [scipy/stats/_continuous_distns.py:370-391]()
   - Beta/Gamma functions: `betaln()`, `gammaln()`, `psi()` [scipy/stats/_continuous_distns.py:685-706]()
   - Special case distributions rely heavily on Bessel functions, hypergeometric functions

2. **scipy.optimize**: Used for parameter estimation and root finding
   - MLE fitting: `minimize()` for general optimization [scipy/stats/_distn_infrastructure.py:1-50]()
   - Root finding: `root_scalar()`, `brentq()` for quantile functions
   - Global optimization: `differential_evolution()` for difficult fits

3. **scipy.integrate**: Used for numerical integration
   - Expected values: `quad()` for computing moments [scipy/stats/_distn_infrastructure.py:100-120]()
   - Normalization: Verifying distribution integrals

4. **scipy.linalg**: Used for multivariate distributions
   - Covariance decomposition: `eigh()` for multivariate normal [scipy/stats/_multivariate.py:169-255]()
   - Matrix operations: For Wishart, matrix-normal distributions

Sources: [scipy/stats/_continuous_distns.py:1-50](), [scipy/stats/_distn_infrastructure.py:1-50](), [scipy/stats/_multivariate.py:1-50](), [scipy/stats/_stats_py.py:45-50]()

## Array API Compatibility

The `scipy.stats` module increasingly supports multiple array backends through the Array API standard, enabling functions to work with NumPy, CuPy, JAX, PyTorch, and Dask arrays:

```mermaid
graph TB
    subgraph "Array Backends"
        numpy["NumPy Arrays<br/>np.ndarray"]
        cupy["CuPy Arrays<br/>GPU computation"]
        jax["JAX Arrays<br/>Autodiff + JIT"]
        torch["PyTorch Tensors<br/>Deep learning"]
    end
    
    subgraph "Array API Infrastructure"
        detect["array_namespace(x)<br/>Detects input backend"]
        capabilities["@xp_capabilities()<br/>Declares function support"]
        operations["Backend-agnostic ops<br/>xp.mean, xp.sum, xp.exp"]
    end
    
    subgraph "Compatible Stats Functions"
        correlation["Correlation Functions<br/>pearsonr (40+ distributions)"]
        descriptive["Descriptive Stats<br/>gmean, hmean, mode"]
        tests["Some Hypothesis Tests<br/>ttest_ind, mannwhitneyu"]
    end
    
    numpy --> detect
    cupy --> detect
    jax --> detect
    torch --> detect
    
    detect --> capabilities
    capabilities --> operations
    operations --> correlation
    operations --> descriptive
    operations --> tests
```

**Array API Support Status** [scipy/stats/_stats_py.py:149-231]():

Functions marked with `@xp_capabilities()`:
- Basic statistics: `gmean`, `hmean`, `pmean`, `mode`
- Trimmed statistics: `tmean`, `tvar`, `tsem`, `tmin`, `tmax`
- Correlation: `pearsonr`, `spearmanr`
- T-tests: `ttest_ind`, `ttest_rel`, `ttest_1samp`

**Key Implementation Details:**
- `array_namespace(x)` detects the array library from input arrays
- Functions use `xp.` prefix for operations (e.g., `xp.mean()`, `xp.sum()`)
- `@xp_capabilities()` decorator declares backend compatibility
- `make_xp_test_case()` parametrizes tests across backends

**Current Limitations:**
- Most distributions still NumPy-only
- Complex hypothesis tests may not support all backends
- Resampling methods typically require NumPy for random number generation

Sources: [scipy/_lib/_array_api.py:1-100](), [scipy/stats/_stats_py.py:149-231](), [scipy/stats/tests/test_stats.py:399-473]()

## Performance Architecture

The module uses a multi-layered performance strategy:

| Layer | Language | Example Components | Use Case |
|-------|----------|-------------------|----------|
| **Python** | Pure Python | Parameter validation, result packaging | User-facing API, flexibility |
| **NumPy** | Vectorized ops | Array operations, broadcasting | Standard statistical computations |
| **Cython** | Cython (`.pyx`) | `rankdata()`, `kendalltau()` | Tight loops, integer operations |
| **C/C++** | Compiled extensions | Special function wrappers | Maximum performance |
| **Fortran** | LAPACK/BLAS | Matrix operations (multivariate) | Battle-tested linear algebra |

**Example: Kendall's Tau** [scipy/stats/_stats.pyx:1-50]():
- User-facing function in `_stats_py.py` (Python)
- Validation and parameter processing in Python
- Core algorithm in `_stats.pyx` (Cython) with release of GIL
- Calls optimized integer comparison loops

**Example: Normal Distribution** [scipy/stats/_continuous_distns.py:394-506]():
- Class definition in Python (`norm_gen`)
- PDF/CDF delegate to `scipy.special` functions (C/Fortran)
- RVS uses NumPy's `random_state.standard_normal()` (C)

Sources: [scipy/stats/_stats.pyx:1-100](), [scipy/stats/_continuous_distns.py:394-506](), [scipy/stats/_stats_py.py:1-113]()

## Testing Infrastructure

The module has extensive testing organized by component:

| Test File | Coverage | Key Features |
|-----------|----------|--------------|
| `test_stats.py` | Core statistical functions | 722+ importance score, ~10,000 lines |
| `test_distributions.py` | All distributions | Parametric testing, reference comparisons |
| `test_continuous_basic.py` | Continuous distribution methods | PDF/CDF consistency, moments |
| `test_discrete_basic.py` | Discrete distribution methods | PMF/CDF consistency |
| `test_axis_nan_policy.py` | Infrastructure | Axis handling, NaN policies |
| `test_morestats.py` | Additional tests | Shapiro, Anderson, Wilcoxon |
| `test_hypotests.py` | Hypothesis tests | Advanced tests, exact methods |
| `test_multivariate.py` | Multivariate distributions | High-dimensional cases |

**Testing Strategies:**
- **Reference Comparisons**: Against R, MATLAB, Boost, GSL
- **High Precision**: Using `mpmath` with 400+ decimal places for validation
- **Parametric Testing**: Iterate over all distributions with `pytest.mark.parametrize`
- **Backend Testing**: `make_xp_test_case` tests across array libraries
- **Regression Data**: Pre-computed results stored in `.npz` files

Sources: [scipy/stats/tests/test_stats.py:1-100](), [scipy/stats/tests/test_distributions.py:1-100](), [scipy/stats/tests/test_axis_nan_policy.py:1-50]()

---

