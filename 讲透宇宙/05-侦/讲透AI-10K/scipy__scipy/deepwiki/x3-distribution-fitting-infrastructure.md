<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Distribution Fitting Infrastructure · fetched 2026-11-19 -->

# Distribution Fitting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/tutorial/stats.rst](doc/source/tutorial/stats.rst)
- [doc/source/tutorial/stats/continuous.rst](doc/source/tutorial/stats/continuous.rst)
- [doc/source/tutorial/stats/discrete.rst](doc/source/tutorial/stats/discrete.rst)
- [doc/source/tutorial/stats/discrete_betabinom.rst](doc/source/tutorial/stats/discrete_betabinom.rst)
- [scipy/stats/__init__.py](scipy/stats/__init__.py)
- [scipy/stats/_continuous_distns.py](scipy/stats/_continuous_distns.py)
- [scipy/stats/_covariance.py](scipy/stats/_covariance.py)
- [scipy/stats/_discrete_distns.py](scipy/stats/_discrete_distns.py)
- [scipy/stats/_distn_infrastructure.py](scipy/stats/_distn_infrastructure.py)
- [scipy/stats/_distr_params.py](scipy/stats/_distr_params.py)
- [scipy/stats/_fit.py](scipy/stats/_fit.py)
- [scipy/stats/_multivariate.py](scipy/stats/_multivariate.py)
- [scipy/stats/_qmvnt.py](scipy/stats/_qmvnt.py)
- [scipy/stats/_qmvnt_cy.pyx](scipy/stats/_qmvnt_cy.pyx)
- [scipy/stats/_stats_pythran.py](scipy/stats/_stats_pythran.py)
- [scipy/stats/distributions.py](scipy/stats/distributions.py)
- [scipy/stats/tests/common_tests.py](scipy/stats/tests/common_tests.py)
- [scipy/stats/tests/data/_mvt.py](scipy/stats/tests/data/_mvt.py)
- [scipy/stats/tests/test_continuous_basic.py](scipy/stats/tests/test_continuous_basic.py)
- [scipy/stats/tests/test_discrete_basic.py](scipy/stats/tests/test_discrete_basic.py)
- [scipy/stats/tests/test_discrete_distns.py](scipy/stats/tests/test_discrete_distns.py)
- [scipy/stats/tests/test_distributions.py](scipy/stats/tests/test_distributions.py)
- [scipy/stats/tests/test_fit.py](scipy/stats/tests/test_fit.py)
- [scipy/stats/tests/test_generation/reference_distribution_infrastructure_tests.py](scipy/stats/tests/test_generation/reference_distribution_infrastructure_tests.py)
- [scipy/stats/tests/test_generation/reference_distributions.py](scipy/stats/tests/test_generation/reference_distributions.py)
- [scipy/stats/tests/test_multivariate.py](scipy/stats/tests/test_multivariate.py)

</details>



## Purpose and Scope

This page documents the infrastructure for fitting probability distributions to data in `scipy.stats`. The fitting framework allows estimating distribution parameters from observed data using Maximum Likelihood Estimation (MLE) or Method of Moments (MM). The system handles both uncensored and censored data, provides mechanisms for initial parameter guessing, and allows distribution-specific customization of the fitting process.

For information about the broader distribution framework (distribution base classes, template methods), see page [3.2.1](#3.2.1). For information about how fitted distributions are used in hypothesis testing, see page [3.1.2](#3.1.2).

## The fit() Method Architecture

The `fit()` method is the primary public interface for parameter estimation, implemented in the `rv_continuous` and `rv_discrete` base classes. It accepts data (either a plain array or a `CensoredData` object) and returns estimated parameters.

```mermaid
graph TB
    subgraph "User Interface"
        fit_method["fit(data, method='mle', **kwds)"]
    end
    
    subgraph "Method Dispatch"
        check_method{"method == 'mle'?"}
        mle_path["MLE Path"]
        mm_path["MM Path"]
    end
    
    subgraph "Data Handling"
        data_check{"isinstance(data, CensoredData)?"}
        censored_mle["_fitstart + optimizer + nnlf"]
        uncensored_mle["Distribution-specific fit() or generic MLE"]
        mm_impl["Method of Moments implementation"]
    end
    
    subgraph "Parameter Constraints"
        fixed_params["Process floc, fscale, f0, f1, etc."]
        bounds["Apply distribution domain constraints"]
    end
    
    subgraph "Optimization"
        optimizer_select["_fit_determine_optimizer()"]
        scipy_optimize["scipy.optimize methods"]
        custom_solver["Custom solvers (fsolve, root_scalar)"]
    end
    
    fit_method --> check_method
    check_method -->|"Yes"| mle_path
    check_method -->|"No"| mm_path
    
    mle_path --> data_check
    data_check -->|"Yes"| censored_mle
    data_check -->|"No"| uncensored_mle
    mm_path --> mm_impl
    
    censored_mle --> fixed_params
    uncensored_mle --> fixed_params
    mm_impl --> fixed_params
    
    fixed_params --> bounds
    bounds --> optimizer_select
    optimizer_select --> scipy_optimize
    optimizer_select --> custom_solver
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2450-2750]()

The fit method signature varies slightly between continuous and discrete distributions but follows a common pattern:

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | array_like or CensoredData | Observed data to fit |
| `method` | str | 'mle' (default) or 'mm' |
| `floc` | float | Fixed location parameter |
| `fscale` | float | Fixed scale parameter (continuous only) |
| `f0`, `f1`, ... | float | Fixed shape parameters |
| `optimizer` | callable or str | Optimization method to use |

**Sources:** [scipy/stats/_distn_infrastructure.py:2450-2490]()

## Maximum Likelihood Estimation (MLE)

### The nnlf Function

The negative log-likelihood function (`nnlf`) is the objective function minimized during MLE. It computes the negative sum of log-probabilities for the observed data given distribution parameters.

```mermaid
graph LR
    subgraph "NNLF Computation"
        params["theta (parameters)"]
        data["x (observations)"]
        
        parse["_parse_args(theta)"]
        support_check["_support_mask()"]
        logpdf_call["_logpdf(x, *shapes)"]
        
        sum_finite["_sum_finite()"]
        penalty["Add penalty for out-of-support"]
        
        nll["Negative Log-Likelihood"]
    end
    
    params --> parse
    parse --> support_check
    data --> support_check
    
    support_check --> logpdf_call
    logpdf_call --> sum_finite
    sum_finite --> penalty
    penalty --> nll
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2090-2150]()

The `nnlf` method has the following logic:

1. **Parse parameters**: Split `theta` into shape, location, and scale parameters
2. **Support checking**: Verify observations are within distribution support
3. **Log-likelihood computation**: Call `_logpdf` for each observation
4. **Finite value handling**: Sum only finite log-likelihoods, penalize non-finite values
5. **Return**: Negative sum (to convert maximization to minimization problem)

Key implementation detail from [scipy/stats/_distn_infrastructure.py:2090-2150]():
- Uses `_sum_finite()` utility to handle `inf` and `nan` values gracefully
- Adds a penalty term proportional to the number of bad observations
- For censored data, there's a separate `nnlf_and_penalty` method

### Optimizer Selection

The framework supports multiple optimization methods, selected via the `optimizer` parameter or defaulting to `'fmin'` (Nelder-Mead simplex).

```mermaid
graph TB
    optimizer_input["optimizer parameter"]
    
    check_callable{"callable?"}
    check_string{"isinstance(str)?"}
    
    use_directly["Use optimizer directly"]
    add_prefix["Add 'fmin_' prefix if needed"]
    get_from_optimize["getattr(scipy.optimize, name)"]
    
    default["Default: 'fmin' (Nelder-Mead)"]
    
    optimizer_input --> check_callable
    check_callable -->|"Yes"| use_directly
    check_callable -->|"No"| check_string
    
    check_string -->|"Yes"| add_prefix
    check_string -->|"No"| default
    
    add_prefix --> get_from_optimize
    
    subgraph "Available Optimizers"
        fmin["fmin (Nelder-Mead)"]
        fmin_powell["fmin_powell"]
        fmin_bfgs["fmin_bfgs"]
        fmin_l_bfgs_b["fmin_l_bfgs_b"]
        custom["Custom callable"]
    end
    
    get_from_optimize -.-> fmin
    get_from_optimize -.-> fmin_powell
    get_from_optimize -.-> fmin_bfgs
    get_from_optimize -.-> fmin_l_bfgs_b
    use_directly -.-> custom
```

**Sources:** [scipy/stats/_distn_infrastructure.py:467-477]()

The optimizer is invoked with:
- Initial parameter guess from `_fitstart()`
- Bounds derived from distribution domain constraints
- Additional keyword arguments passed through from `fit()`

### Distribution-Specific MLE Implementations

Many distributions override the generic `fit()` method with analytical or more efficient MLE implementations. These overrides often use the `@_call_super_mom` decorator.

**Example: Normal Distribution**

The normal distribution has a closed-form MLE solution:

```mermaid
graph LR
    data["data"]
    floc_check{"floc provided?"}
    fscale_check{"fscale provided?"}
    
    compute_mean["loc = data.mean()"]
    use_floc["loc = floc"]
    
    compute_std["scale = sqrt(((data - loc)**2).mean())"]
    use_fscale["scale = fscale"]
    
    result["Return (loc, scale)"]
    
    data --> floc_check
    floc_check -->|"No"| compute_mean
    floc_check -->|"Yes"| use_floc
    
    compute_mean --> fscale_check
    use_floc --> fscale_check
    
    fscale_check -->|"No"| compute_std
    fscale_check -->|"Yes"| use_fscale
    
    compute_std --> result
    use_fscale --> result
```

**Sources:** [scipy/stats/_continuous_distns.py:462-490]()

**Example: Beta Distribution with Fixed loc/scale**

When both `floc` and `fscale` are provided, beta distribution uses a system of equations based on digamma functions:

```mermaid
graph TB
    beta_fit["beta.fit(data, floc=0, fscale=1)"]
    
    normalize["data = (data - floc) / fscale"]
    validate["Check 0 < data < 1"]
    
    fixed_check{"f0 or f1 fixed?"}
    
    one_param["Solve _beta_mle_a using fsolve"]
    two_param["Solve _beta_mle_ab system using fsolve"]
    
    result["Return (a, b, floc, fscale)"]
    
    beta_fit --> normalize
    normalize --> validate
    validate --> fixed_check
    
    fixed_check -->|"One fixed"| one_param
    fixed_check -->|"Neither fixed"| two_param
    
    one_param --> result
    two_param --> result
    
    subgraph "Equations"
        eqn1["s1 - n*(-psi(a+b) + psi(a)) = 0"]
        eqn2["s2 - n*(-psi(a+b) + psi(b)) = 0"]
    end
    
    two_param -.-> eqn1
    two_param -.-> eqn2
```

**Sources:** [scipy/stats/_continuous_distns.py:820-919]()

The beta distribution MLE implementation demonstrates several important patterns:
- **Data validation**: Ensures data is strictly between 0 and 1 after normalization
- **Error handling**: Raises `FitDataError` if data is invalid
- **Specialized solvers**: Uses `scipy.optimize.fsolve` for nonlinear system
- **Initial guess**: Uses method of moments for starting values

## Method of Moments (MM)

Method of Moments estimates parameters by matching theoretical moments to sample moments. The generic implementation in the base class:

```mermaid
graph TB
    mm_start["fit(data, method='mm')"]
    
    compute_moments["Compute sample moments"]
    theoretical["Get theoretical moment functions"]
    
    setup_system["Setup system: theoretical(params) = sample"]
    solve["Solve using optimizer"]
    
    validate["Check parameter constraints"]
    result["Return estimated parameters"]
    
    mm_start --> compute_moments
    compute_moments --> theoretical
    theoretical --> setup_system
    setup_system --> solve
    solve --> validate
    validate --> result
    
    subgraph "Sample Moments"
        mean["mean = data.mean()"]
        var["var = data.var()"]
        skew["skew = _skew(data)"]
        kurt["kurtosis = _kurtosis(data)"]
    end
    
    compute_moments -.-> mean
    compute_moments -.-> var
    compute_moments -.-> skew
    compute_moments -.-> kurt
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2600-2700]()

The MM approach:
1. Computes sample moments (mean, variance, skewness, kurtosis)
2. Sets up equations: `dist.stats(*params) = (sample_mean, sample_var, ...)`
3. Solves the system of equations using numerical optimization
4. Returns parameters that make theoretical moments match sample moments

Key limitations:
- Requires finite theoretical moments
- May be less efficient than MLE for some distributions
- Not all distributions support MM (raises error if attempted)

**Sources:** [scipy/stats/tests/test_fit.py:66-82]()

## Parameter Initialization (_fitstart)

The `_fitstart()` method provides initial parameter guesses for optimization. Good initial guesses are critical for convergence.

```mermaid
graph TB
    fitstart["_fitstart(data, args)"]
    
    subgraph "Default Strategy"
        compute_stats["Compute sample statistics"]
        moment_based["Use method of moments if available"]
        fallback["Use midpoint of valid parameter range"]
    end
    
    subgraph "Distribution-Specific Overrides"
        beta_start["beta._fitstart: Solve skew/kurtosis system"]
        gamma_start["gamma._fitstart: Use shape from variance"]
        weibull_start["weibull._fitstart: Log-based estimator"]
    end
    
    fitstart --> compute_stats
    compute_stats --> moment_based
    moment_based --> fallback
    
    fitstart -.->|"if overridden"| beta_start
    fitstart -.->|"if overridden"| gamma_start
    fitstart -.->|"if overridden"| weibull_start
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2200-2250](), [scipy/stats/_continuous_distns.py:797-812]()

The default `_fitstart` implementation in `rv_continuous`:
1. Computes `loc` and `scale` from data quantiles (typically median and IQR)
2. For shape parameters, uses midpoint of valid range if no better estimate available
3. Ensures initial guess satisfies parameter constraints

Many distributions override this with domain-specific logic. For example, beta distribution [scipy/stats/_continuous_distns.py:797-812]():
```python
def _fitstart(self, data):
    g1 = _skew(data)
    g2 = _kurtosis(data)
    
    def func(x):
        a, b = x
        sk = 2*(b-a)*np.sqrt(a + b + 1) / (a + b + 2) / np.sqrt(a*b)
        ku = # ... kurtosis formula
        return [sk-g1, ku-g2]
    
    a, b = optimize.fsolve(func, (1.0, 1.0))
    return super()._fitstart(data, args=(a, b))
```

## Censored Data Support

The framework supports censored data through the `CensoredData` class. Censored observations have known constraints (intervals, left-censored, right-censored) rather than exact values.

```mermaid
graph TB
    subgraph "CensoredData Types"
        uncensored["Uncensored: exact values"]
        left["Left-censored: x <= value"]
        right["Right-censored: x >= value"]
        interval["Interval-censored: lower <= x <= upper"]
    end
    
    subgraph "Fit Process with Censoring"
        create_cd["CensoredData(uncensored, left, right, interval)"]
        
        fit_call["dist.fit(censored_data, method='mle')"]
        
        nnlf_censored["nnlf_and_penalty()"]
        
        subgraph "Likelihood Components"
            unc_ll["log P(X=x) for uncensored"]
            left_ll["log P(X<=x) = logcdf(x)"]
            right_ll["log P(X>=x) = logsf(x)"]
            int_ll["log P(a<=X<=b) = log(cdf(b)-cdf(a))"]
        end
        
        sum_ll["Sum all components"]
        optimize_censored["Optimize parameters"]
    end
    
    create_cd --> fit_call
    fit_call --> nnlf_censored
    
    nnlf_censored --> unc_ll
    nnlf_censored --> left_ll
    nnlf_censored --> right_ll
    nnlf_censored --> int_ll
    
    unc_ll --> sum_ll
    left_ll --> sum_ll
    right_ll --> sum_ll
    int_ll --> sum_ll
    
    sum_ll --> optimize_censored
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2150-2250](), [scipy/stats/tests/test_fit.py:146-166]()

The `nnlf_and_penalty` method handles censored data:

| Censoring Type | Log-Likelihood Term | Method Called |
|---------------|---------------------|---------------|
| Uncensored | `log pdf(x)` | `_logpdf` |
| Left-censored | `log cdf(x)` | `_logcdf` |
| Right-censored | `log sf(x)` | `_logsf` |
| Interval | `log(cdf(upper) - cdf(lower))` | `_logcdf` twice |

**Key constraint**: Method of Moments is not supported with censored data (raises error if attempted). Only MLE is valid for censored observations.

**Sources:** [scipy/stats/_continuous_distns.py:60-78]()

## The @_call_super_mom Decorator

Distributions with custom MLE implementations use the `@_call_super_mom` decorator to handle MM and censored data fallback:

```mermaid
graph TB
    custom_fit["Custom fit() method"]
    
    decorator["@_call_super_mom"]
    
    method_check{"method == 'mm'?"}
    censored_check{"data is CensoredData with censored values?"}
    
    super_fit["Call generic rv_continuous.fit()"]
    custom_impl["Execute custom MLE implementation"]
    
    decorator --> method_check
    method_check -->|"Yes"| super_fit
    method_check -->|"No"| censored_check
    
    censored_check -->|"Yes"| super_fit
    censored_check -->|"No"| custom_impl
```

**Sources:** [scipy/stats/_continuous_distns.py:60-78]()

Example usage pattern:
```python
@_call_super_mom
@extend_notes_in_docstring(rv_continuous, notes="""...""")
def fit(self, data, **kwds):
    # Custom MLE implementation
    # This only runs for uncensored MLE
    # MM and censored cases automatically use generic implementation
    ...
```

## Testing and Validation

The fitting infrastructure includes extensive testing to validate convergence and accuracy.

**Test Strategy for fit():**

```mermaid
graph TB
    subgraph "Test Generation"
        gen_data["Generate synthetic data from known parameters"]
        fit_data["Fit distribution to synthetic data"]
    end
    
    subgraph "Validation Checks"
        convergence["Check fit() converged"]
        param_accuracy["assert_allclose(fitted_params, true_params)"]
        ll_comparison["Compare log-likelihood: fitted vs true"]
        
        nnlf_check["distfn.nnlf(fitted_params, data)"]
        nnlf_true["distfn.nnlf(true_params, data)"]
        assert_ll["Assert fitted_ll <= true_ll (or close)"]
    end
    
    subgraph "Special Cases"
        fixed_params["Test with floc, fscale fixed"]
        censored_test["Test with CensoredData"]
        method_compare["Test MLE vs MM"]
    end
    
    gen_data --> fit_data
    fit_data --> convergence
    convergence --> param_accuracy
    convergence --> ll_comparison
    
    ll_comparison --> nnlf_check
    ll_comparison --> nnlf_true
    nnlf_check --> assert_ll
    nnlf_true --> assert_ll
    
    fit_data --> fixed_params
    fit_data --> censored_test
    fit_data --> method_compare
```

**Sources:** [scipy/stats/tests/test_fit.py:98-170](), [scipy/stats/tests/test_distributions.py:284-316]()

Key testing utilities:

**`_assert_less_or_close_loglike`** [scipy/stats/tests/test_distributions.py:284-316]():
- Compares analytical MLE result with generic numerical MLE
- Verifies analytical solution has better or equal log-likelihood
- Uses tolerance `rtol=1e-15` for "equal" comparison

**Test categories** [scipy/stats/tests/test_fit.py:24-95]():
- `mle_failing_fits`: Distributions where generic MLE doesn't work well
- `mle_Xslow_fits`: Distributions with slow MLE (>1s)
- `mm_failing_fits`: Distributions where MM fails
- `mle_use_floc0`: Distributions that need fixed location for stable MLE

Test parametrization ensures:
1. Multiple sample sizes tested (1000, 5000, 10000)
2. Both MLE and MM methods tested (where applicable)
3. Fixed and free parameters tested
4. Censored data tested for MLE

**Sources:** [scipy/stats/tests/test_fit.py:1-170](), [scipy/stats/tests/test_continuous_basic.py:215-274]()

## Implementation Flow Summary

The complete flow from user call to parameter estimation:

```mermaid
graph TB
    user["user calls dist.fit(data, ...)"]
    
    subgraph "Input Processing"
        validate_data["Validate data (finite, type)"]
        parse_fixed["Parse floc, fscale, f0, f1, ..."]
        select_method{"method parameter"}
    end
    
    subgraph "MLE Branch"
        mle_censored{"Censored data?"}
        custom_mle{"Custom fit()?"}
        
        generic_mle["Generic MLE"]
        distribution_mle["Distribution-specific MLE"]
        
        initial_guess["_fitstart(data)"]
        
        setup_nnlf["Create nnlf callable"]
        bounds_setup["Setup parameter bounds"]
        optimizer_call["Call optimizer (fmin, etc)"]
    end
    
    subgraph "MM Branch"
        compute_sample_moments["Compute sample moments"]
        setup_moment_eqs["Setup moment equations"]
        solve_moments["Solve for parameters"]
    end
    
    subgraph "Post-Processing"
        validate_result["Validate result in domain"]
        format_output["Format as tuple (shape, loc, scale)"]
    end
    
    user --> validate_data
    validate_data --> parse_fixed
    parse_fixed --> select_method
    
    select_method -->|"mle"| mle_censored
    select_method -->|"mm"| compute_sample_moments
    
    mle_censored -->|"Yes"| generic_mle
    mle_censored -->|"No"| custom_mle
    
    custom_mle -->|"Yes"| distribution_mle
    custom_mle -->|"No"| generic_mle
    
    generic_mle --> initial_guess
    distribution_mle --> initial_guess
    
    initial_guess --> setup_nnlf
    setup_nnlf --> bounds_setup
    bounds_setup --> optimizer_call
    
    compute_sample_moments --> setup_moment_eqs
    setup_moment_eqs --> solve_moments
    
    optimizer_call --> validate_result
    solve_moments --> validate_result
    
    validate_result --> format_output
    format_output --> user
```

**Sources:** [scipy/stats/_distn_infrastructure.py:2450-2750](), [scipy/stats/_continuous_distns.py:454-490](), [scipy/stats/_continuous_distns.py:814-919]()

---

