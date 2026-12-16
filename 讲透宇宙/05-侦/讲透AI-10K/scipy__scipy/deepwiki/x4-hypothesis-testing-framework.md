<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Hypothesis Testing Framework · fetched 2026-11-19 -->

# Hypothesis Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/tutorial/stats/continuous_studentized_range.rst](doc/source/tutorial/stats/continuous_studentized_range.rst)
- [scipy/_lib/_array_api.py](scipy/_lib/_array_api.py)
- [scipy/_lib/_util.py](scipy/_lib/_util.py)
- [scipy/_lib/tests/test__util.py](scipy/_lib/tests/test__util.py)
- [scipy/_lib/tests/test_array_api.py](scipy/_lib/tests/test_array_api.py)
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

This page documents the common architectural pattern used across hypothesis testing functions in `scipy.stats`. Hypothesis tests evaluate whether observed data is consistent with a null hypothesis by computing a test statistic and determining how extreme that statistic is under the null distribution. This framework provides standardized components for input validation, test statistic computation, null distribution determination (exact, asymptotic, or resampling-based), p-value calculation, and result packaging.

For information about the `axis` and `nan_policy` standardization that hypothesis tests use, see [3.1.1](#3.1.1). For details about specific statistical tests and their mathematical properties, see [3.1](#3.1).

---

## Common Pattern Overview

All hypothesis tests in `scipy.stats` follow a five-stage pipeline:

```mermaid
flowchart TD
    Input["Input Data & Parameters"] --> Validate["1. Input Validation"]
    Validate --> Statistic["2. Test Statistic Computation"]
    Statistic --> Distribution["3. Null Distribution Determination"]
    Distribution --> PValue["4. P-value Calculation"]
    PValue --> Package["5. Result Packaging"]
    Package --> Output["SignificanceResult or subclass"]
    
    Distribution --> Exact["Exact: fisher_exact, wilcoxon"]
    Distribution --> Asymptotic["Asymptotic: pearsonr, ttest_ind"]
    Distribution --> Resampling["Resampling: permutation_test, monte_carlo_test"]
```

**Sources:** [scipy/stats/_stats_py.py:132-142](), [scipy/stats/_hypotests.py:1-26](), [scipy/stats/_morestats.py:45-54]()

---

## Input Validation Stage

Input validation ensures data meets requirements before computation begins. Common validations include:

| Validation Type | Purpose | Example Functions |
|----------------|---------|-------------------|
| Array conversion | Convert array-like inputs to arrays | `_chk_asarray`, `array_namespace` |
| Shape compatibility | Ensure samples can be compared | `_broadcast_arrays`, shape checks |
| Sample size | Verify minimum observations | Small sample warnings, too_small checks |
| Data type | Ensure numeric, non-complex data | dtype checks |
| Parameter ranges | Validate alternative, method, etc. | ValueError for invalid parameters |

### Input Validation Flow

```mermaid
flowchart TD
    RawInput["Raw Input: x, y, ..."] --> ArrayConvert["array_namespace(x, y)"]
    ArrayConvert --> ShapeCheck["Shape Compatibility Check"]
    ShapeCheck --> SizeCheck["Sample Size Check"]
    SizeCheck --> DtypeCheck["Data Type Check"]
    DtypeCheck --> ParamCheck["Parameter Validation"]
    ParamCheck --> ValidData["Validated Data"]
    
    SizeCheck -->|"too small"| Warn["SmallSampleWarning + NaN result"]
    ShapeCheck -->|"incompatible"| Error1["ValueError: shapes incompatible"]
    DtypeCheck -->|"complex"| Error2["ValueError: complex not supported"]
    ParamCheck -->|"invalid"| Error3["ValueError: invalid parameter"]
```

**Example:** `pearsonr` input validation pattern

```python
# Array namespace detection and conversion
xp = array_namespace(x, y)
x = xp.asarray(x)
y = xp.asarray(y)

# Shape and size checks
if x.shape[-1] != y.shape[-1]:
    raise ValueError('`x` and `y` must have the same length along `axis`.')
if x.shape[-1] < 2:
    raise ValueError('`x` and `y` must have length at least 2.')

# Data type check
if not xp.isdtype(x.dtype, 'numeric'):
    raise ValueError('This function does not support complex data')

# Parameter validation
if alternative not in {'two-sided', 'less', 'greater'}:
    raise ValueError("alternative must be 'less', 'greater', or 'two-sided'")
```

**Sources:** [scipy/stats/_stats_py.py:115-129](), [scipy/stats/_stats_py.py:592-625](), [scipy/stats/_axis_nan_policy.py:1-26]()

---

## Test Statistic Computation

The test statistic is a single number that summarizes how far the observed data deviates from the null hypothesis. Different tests use different statistics:

### Common Test Statistics

| Test | Statistic | Interpretation |
|------|-----------|----------------|
| `pearsonr` | Correlation coefficient r | Linear association strength |
| `ttest_1samp` | t-statistic | Difference from hypothesized mean |
| `ks_1samp` | D-statistic | Maximum CDF deviation |
| `chisquare` | χ² statistic | Goodness-of-fit measure |
| `mannwhitneyu` | U statistic | Stochastic dominance |

### Computation Architecture

```mermaid
flowchart TD
    ValidData["Validated Input Data"] --> Summary["Compute Summary Statistics"]
    Summary --> Transform["Apply Transformations"]
    Transform --> Combine["Combine into Test Statistic"]
    Combine --> Statistic["Test Statistic Value"]
    
    Summary --> Mean["Means: _xp_mean"]
    Summary --> Var["Variances: _xp_var"]
    Summary --> Rank["Rankings: rankdata"]
    
    Transform --> Center["Centering"]
    Transform --> Standardize["Standardization"]
    Transform --> Normalize["Normalization"]
    
    Combine --> Difference["Differences"]
    Combine --> Ratio["Ratios"]
    Combine --> Distance["Distances"]
```

**Example:** Pearson correlation coefficient computation

The correlation coefficient r is computed using a numerically stable algorithm that handles very large and very small values:

```python
# From _stats_py.py:5536-5619
# Compute means and centered values
xmean = _xp_mean(x, axis=-1, keepdims=True)
ymean = _xp_mean(y, axis=-1, keepdims=True)
xm = x - xmean
ym = y - ymean

# Compute normalization factors
normxm = xp_vector_norm(xm, axis=-1, keepdims=True)
normym = xp_vector_norm(ym, axis=-1, keepdims=True)

# Compute correlation coefficient
r = np.sum(xm * ym, axis=-1, keepdims=True)
r = r / normxm / normym
```

**Sources:** [scipy/stats/_stats_py.py:5536-5619](), [scipy/stats/_stats_py.py:3654-3748](), [scipy/stats/_mannwhitneyu.py:83-192]()

---

## Null Distribution Determination

The null distribution describes the sampling distribution of the test statistic when the null hypothesis is true. SciPy implements three approaches:

### Distribution Determination Methods

```mermaid
flowchart TD
    Statistic["Test Statistic"] --> Choose["Choose Method"]
    
    Choose --> Exact["Exact Methods"]
    Choose --> Asymptotic["Asymptotic Methods"]
    Choose --> Resampling["Resampling Methods"]
    
    Exact --> ExactDist["Exact Distribution Objects"]
    Asymptotic --> AsymptDist["Asymptotic Distribution Objects"]
    Resampling --> Empirical["Empirical Distribution"]
    
    ExactDist --> Hypergeom["Hypergeometric: fisher_exact"]
    ExactDist --> WilcoxonDist["Wilcoxon distribution: wilcoxon"]
    ExactDist --> Binomial["Binomial: binomtest"]
    
    AsymptDist --> Normal["Normal: pearsonr, spearmanr"]
    AsymptDist --> TDist["t-distribution: ttest_*"]
    AsymptDist --> ChiSq["χ²-distribution: chisquare"]
    AsymptDist --> F["F-distribution: f_oneway"]
    
    Resampling --> Permutation["PermutationMethod"]
    Resampling --> MonteCarlo["MonteCarloMethod"]
    Resampling --> Bootstrap["BootstrapMethod"]
```

### 1. Exact Methods

Exact methods compute p-values using the exact sampling distribution, typically for small samples or discrete data.

**Implementation Pattern:**
```python
# fisher_exact uses hypergeometric distribution
from scipy.stats import hypergeom
# Compute exact p-value by summing probabilities
pvalue = sum(hypergeom.pmf(k, ...) for k in range(...))
```

**Key Functions:**
- `fisher_exact`: Uses hypergeometric distribution [scipy/stats/_stats_py.py:4469-4668]()
- `wilcoxon`: Uses precomputed exact distribution for small n [scipy/stats/_wilcoxon.py:1-250]()
- `binomtest`: Uses binomial distribution [scipy/stats/_binomtest.py]()

### 2. Asymptotic Methods

Asymptotic methods use limiting distributions that are valid for large sample sizes.

**Implementation Pattern - Helper Distribution Classes:**

```mermaid
classDiagram
    class _SimpleNormal {
        +sf(x)
        +cdf(x)
        +ppf(p)
    }
    
    class _SimpleChi2 {
        +df: degrees of freedom
        +sf(x)
        +cdf(x)
    }
    
    class _SimpleT {
        +df: degrees of freedom
        +sf(x)
        +cdf(x)
        +ppf(p)
    }
    
    class _SimpleF {
        +dfn: numerator df
        +dfd: denominator df
        +sf(x)
        +cdf(x)
    }
    
    _SimpleNormal --> get_pvalue : "used by"
    _SimpleChi2 --> get_pvalue : "used by"
    _SimpleT --> get_pvalue : "used by"
    _SimpleF --> get_pvalue : "used by"
```

**Common Asymptotic Distributions:**

| Test | Null Distribution | Implementation |
|------|-------------------|----------------|
| `pearsonr` | t-distribution with n-2 df | `_SimpleT(n-2)` |
| `ttest_1samp` | t-distribution with n-1 df | `_SimpleT(n-1)` |
| `chisquare` | χ² distribution | `_SimpleChi2(ddof)` |
| `f_oneway` | F-distribution | `_SimpleF(dfn, dfd)` |
| `kstest` | Kolmogorov distribution | `distributions.kstwo` |

**Example:** Pearson correlation uses t-distribution

```python
# From _stats_py.py:5622-5625
ab = n_obs / 2 - 1
distribution = _SimpleT(ab * 2)
statistic = r * xp.sqrt(ab / ((r + 1.0) * (1.0 - r)))
pvalue = _get_pvalue(statistic, distribution, alternative, xp=xp, symmetric=True)
```

### 3. Resampling Methods

Resampling methods empirically construct the null distribution by repeatedly shuffling or resampling data.

**Method Classes:**

```mermaid
classDiagram
    class ResamplingMethod {
        <<abstract>>
        +n_resamples
        +batch
        +rng
    }
    
    class PermutationMethod {
        +__init__(n_resamples, random_state)
        +test_statistic: callable
    }
    
    class MonteCarloMethod {
        +rvs: tuple of callables
        +__init__(n_resamples, rvs, random_state)
    }
    
    class BootstrapMethod {
        +__init__(n_resamples, random_state)
        +method: str
    }
    
    ResamplingMethod <|-- PermutationMethod
    ResamplingMethod <|-- MonteCarloMethod
    ResamplingMethod <|-- BootstrapMethod
    
    PermutationMethod --> permutation_test : "used by"
    MonteCarloMethod --> monte_carlo_test : "used by"
    BootstrapMethod --> bootstrap : "used by"
```

**Resampling Integration Pattern:**

```python
# Many tests accept a 'method' parameter
if method is None:
    # Use asymptotic method
    distribution = _SimpleT(df)
    pvalue = _get_pvalue(statistic, distribution, alternative)
elif isinstance(method, PermutationMethod):
    # Use permutation test
    pvalue = permutation_test((x, y), statistic_func, **method.configure()).pvalue
elif isinstance(method, MonteCarloMethod):
    # Use Monte Carlo test
    pvalue = monte_carlo_test((x, y), statistic_func, **method.configure()).pvalue
```

**Sources:** [scipy/stats/_resampling.py:1-30](), [scipy/stats/_stats_py.py:5622-5625](), [scipy/stats/_morestats.py:1663-1820]()

---

## P-value Calculation

The p-value quantifies how extreme the observed test statistic is under the null hypothesis. The `_get_pvalue` function centralizes this calculation.

### P-value Computation Architecture

```mermaid
flowchart TD
    Input["Test Statistic + Distribution + Alternative"] --> GetPValue["_get_pvalue()"]
    
    GetPValue --> CheckAlt["Check Alternative"]
    CheckAlt --> TwoSided["two-sided"]
    CheckAlt --> Less["less"]
    CheckAlt --> Greater["greater"]
    
    TwoSided --> Symmetric{"symmetric?"}
    Symmetric -->|"Yes"| TwoSidedSym["2 * min(cdf(t), sf(t))"]
    Symmetric -->|"No"| TwoSidedAsym["cdf(t) + sf(t) for extreme values"]
    
    Less --> CDFCall["distribution.cdf(statistic)"]
    Greater --> SFCall["distribution.sf(statistic)"]
    
    TwoSidedSym --> PValue["P-value"]
    TwoSidedAsym --> PValue
    CDFCall --> PValue
    SFCall --> PValue
```

### _get_pvalue Function Signature

```python
def _get_pvalue(statistic, distribution, alternative, xp=None, *, symmetric=None):
    """
    Get p-value from a test statistic and null distribution.
    
    Parameters
    ----------
    statistic : array_like
        Test statistic value(s)
    distribution : distribution object
        Must have sf() and cdf() methods
    alternative : {'two-sided', 'less', 'greater'}
        Alternative hypothesis
    symmetric : bool or None
        Whether distribution is symmetric about zero
        
    Returns
    -------
    pvalue : array_like
        Computed p-value(s)
    """
```

### Alternative Hypothesis Handling

| Alternative | Null Hypothesis | P-value Calculation | Tests Using |
|-------------|-----------------|---------------------|-------------|
| `'two-sided'` | θ = θ₀ | 2 × min(P(T ≤ t), P(T ≥ t)) | Most correlation/comparison tests |
| `'less'` | θ < θ₀ | P(T ≤ t) | One-sided tests |
| `'greater'` | θ > θ₀ | P(T ≥ t) | One-sided tests |

**Example Usage:**

```python
# Symmetric distribution (e.g., Normal, t-distribution)
distribution = _SimpleT(df=10)
pvalue = _get_pvalue(t_statistic, distribution, 'two-sided', symmetric=True)

# Asymmetric distribution (e.g., χ², F)
distribution = _SimpleChi2(df=5)
pvalue = _get_pvalue(chi2_statistic, distribution, 'greater', symmetric=False)
```

**Sources:** [scipy/stats/_stats_py.py:137-142](), [scipy/stats/_morestats.py:35-38]()

---

## Result Packaging

All hypothesis tests return results in standardized named tuple structures, enabling consistent attribute access and unpacking.

### Result Type Hierarchy

```mermaid
classDiagram
    class SignificanceResult {
        +statistic: test statistic value
        +pvalue: p-value
    }
    
    class CorrelationResult {
        +statistic: correlation coefficient
        +pvalue: p-value
        +correlation: alias for statistic
    }
    
    class TtestResult {
        +statistic: t-statistic
        +pvalue: p-value
        +df: degrees of freedom
        +_standard_error: internal
        +_estimate: internal
        +confidence_interval(confidence_level)
    }
    
    class KstestResult {
        +statistic: D-statistic
        +pvalue: p-value
        +statistic_location: where max occurs
        +statistic_sign: sign at location
    }
    
    class MannwhitneyuResult {
        +statistic: U statistic
        +pvalue: p-value
    }
    
    SignificanceResult <|-- CorrelationResult
    SignificanceResult <|-- TtestResult
    SignificanceResult <|-- KstestResult
    SignificanceResult <|-- MannwhitneyuResult
```

### Result Creation Patterns

**Basic SignificanceResult:**
```python
# Created by _make_tuple_bunch
SignificanceResult = _make_tuple_bunch('SignificanceResult',
                                       ['statistic', 'pvalue'], [])

# Usage in hypothesis test
return SignificanceResult(test_statistic, p_value)
```

**Extended Results with Methods:**
```python
# TtestResult with confidence interval method
class TtestResult:
    def confidence_interval(self, confidence_level=0.95):
        # Compute confidence interval for mean difference
        alpha = 1 - confidence_level
        df = self.df
        t_crit = distributions.t.ppf(1 - alpha/2, df)
        margin = t_crit * self._standard_error
        low = self._estimate - margin
        high = self._estimate + margin
        return ConfidenceInterval(low, high)
```

**Result Attribute Access:**
```python
# Tests return named tuples with predictable attributes
result = stats.pearsonr(x, y)
result.statistic  # correlation coefficient r
result.pvalue     # p-value
result.correlation  # alias for statistic (legacy)

# Can also unpack
r, p = stats.pearsonr(x, y)

# Extended results
result = stats.ttest_ind(x, y)
result.statistic  # t-statistic
result.pvalue     # p-value
result.df         # degrees of freedom
ci = result.confidence_interval(0.95)  # confidence interval
```

### Common Result Patterns by Test Category

| Test Category | Result Type | Key Attributes |
|--------------|-------------|----------------|
| Correlation tests | `SignificanceResult` + `.correlation` | `statistic`, `pvalue`, `correlation` |
| t-tests | `TtestResult` | `statistic`, `pvalue`, `df`, `confidence_interval()` |
| Rank tests | `SignificanceResult` | `statistic`, `pvalue` |
| Goodness-of-fit | `SignificanceResult` or custom | `statistic`, `pvalue`, sometimes fit info |
| Two-sample tests | `SignificanceResult` | `statistic`, `pvalue` |

**Sources:** [scipy/stats/_stats_py.py:132-146](), [scipy/stats/_common.py](), [scipy/stats/_hypotests.py:28-29]()

---

## Integration with axis_nan_policy

The `_axis_nan_policy_factory` decorator automatically adds `axis` and `nan_policy` support to hypothesis tests, eliminating boilerplate code.

### Decorator Application Pattern

```mermaid
flowchart TD
    RawFunc["Raw Test Function"] --> Decorator["@_axis_nan_policy_factory"]
    Decorator --> WrappedFunc["Wrapped Function"]
    
    WrappedFunc --> AxisNorm["Axis Normalization"]
    AxisNorm --> NaNHandle["NaN Handling"]
    NaNHandle --> BcastCheck["Broadcasting Check"]
    BcastCheck --> CoreCompute["Core Computation"]
    CoreCompute --> ResultShape["Result Reshaping"]
    ResultShape --> Output["Final Result"]
    
    NaNHandle --> Propagate["nan_policy='propagate'"]
    NaNHandle --> Omit["nan_policy='omit'"]
    NaNHandle --> Raise["nan_policy='raise'"]
```

### Example: pearsonr with axis_nan_policy

```python
# Without decorator - implementation receives normalized inputs
@xp_capabilities()
@_axis_nan_policy_factory(
    _pack_CorrelationResult,
    n_samples=2,
    paired=True,
    result_to_tuple=_unpack_CorrelationResult,
    too_small=2
)
def pearsonr(x, y, *, alternative='two-sided', method=None, axis=0):
    # x and y are already validated, NaNs handled, axis normalized to -1
    xp = array_namespace(x, y)
    
    # Compute correlation on axis=-1
    r = compute_correlation(x, y, axis=-1)
    
    # Determine p-value
    pvalue = compute_pvalue(r, n_obs, alternative)
    
    # Return results (decorator handles reshaping)
    return _pack_CorrelationResult(r, pvalue, r)
```

### Decorator Configuration Options

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `result_to_tuple` | Unpacks result object to tuple | `lambda res: (res.statistic, res.pvalue)` |
| `n_samples` | Number of input samples | `2` for two-sample tests |
| `n_outputs` | Number of return values | `2` for (statistic, pvalue) |
| `paired` | Whether samples must have same length | `True` for paired tests |
| `too_small` | Minimum sample size | `2` for correlation, `3` for variance |
| `default_axis` | Default axis value | `0` or `None` |

### Small Sample Handling

When samples are too small, the decorator issues `SmallSampleWarning` and returns NaN:

```python
# Sample size check with warning messages
too_small_1d_not_omit = (
    "One or more sample arguments is too small; all "
    "returned values will be NaN. "
    "See documentation for sample size requirements.")

too_small_nd_omit = (
    "After omitting NaNs, one or more samples along `axis` "
    "contain fewer than {too_small} observations...")
```

**Sources:** [scipy/stats/_axis_nan_policy.py:1-26](), [scipy/stats/_axis_nan_policy.py:688-890](), [scipy/stats/_stats_py.py:5493-5510]()

---

## Complete Example: Hypothesis Test Lifecycle

Here is the complete flow through a typical hypothesis test (`pearsonr`):

```mermaid
flowchart TD
    UserCall["stats.pearsonr(x, y, alternative='two-sided')"] --> Decorator["_axis_nan_policy_factory decorator"]
    
    Decorator --> Step1["1. Convert to arrays via array_namespace"]
    Step1 --> Step2["2. Validate shapes, check for NaNs"]
    Step2 --> Step3["3. Normalize axis to -1"]
    Step3 --> Step4["4. Handle NaN policy (omit/propagate/raise)"]
    
    Step4 --> CoreFunc["pearsonr core function"]
    
    CoreFunc --> Stat1["Compute means, center data"]
    Stat1 --> Stat2["Compute norms"]
    Stat2 --> Stat3["Compute r = sum(xm*ym) / (norm_x * norm_y)"]
    
    Stat3 --> Dist1["Transform r to t-statistic"]
    Dist1 --> Dist2["Create _SimpleT(df=n-2) distribution"]
    
    Dist2 --> PVal["_get_pvalue(t, dist, 'two-sided')"]
    
    PVal --> Result["_pack_CorrelationResult(r, p, r)"]
    
    Result --> DecoratorPost["Decorator post-processing"]
    DecoratorPost --> Reshape["Reshape results to match input"]
    Reshape --> Return["Return SignificanceResult"]
    
    Return --> UserCode["User accesses .statistic, .pvalue, .correlation"]
```

**Key Functions Involved:**

1. **Input Processing:** `array_namespace()`, `_axis_nan_policy_factory` [scipy/stats/_stats_py.py:5493-5510]()
2. **Statistic Computation:** `_xp_mean()`, `xp_vector_norm()` [scipy/stats/_stats_py.py:5536-5619]()
3. **Distribution:** `_SimpleT()` [scipy/stats/_stats_py.py:5622-5625]()
4. **P-value:** `_get_pvalue()` [scipy/stats/_morestats.py:35-38]()
5. **Result:** `_pack_CorrelationResult()` [scipy/stats/_stats_py.py:138-141]()

**Sources:** [scipy/stats/_stats_py.py:5493-5741](), [scipy/stats/_axis_nan_policy.py:688-890](), [scipy/stats/_morestats.py:35-38]()

---

