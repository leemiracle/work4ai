<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page axis and nan_policy Standardization · fetched 2026-11-19 -->

# axis and nan_policy Standardization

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

This document describes the `_axis_nan_policy_factory` decorator system that standardizes `axis` and `nan_policy` parameter handling across 40+ statistical functions in `scipy.stats`. This infrastructure eliminates approximately 1000+ lines of boilerplate code by providing a unified approach to:

- Normalizing and validating the `axis` parameter across different array shapes
- Implementing consistent `nan_policy` behavior ('propagate', 'omit', 'raise')
- Broadcasting multiple input arrays correctly
- Handling edge cases (small samples, empty slices, masked arrays)
- Supporting the `keepdims` parameter for dimensionality preservation

For information about the statistical functions themselves, see [3.1](#3.1). For the broader Array API compatibility layer, see [2.2](#2.2).

**Sources:** [scipy/stats/_axis_nan_policy.py:1-46]()

## The Problem: Boilerplate Explosion

Before the `_axis_nan_policy_factory` decorator was introduced, each statistical function had to manually implement:

1. **Axis normalization**: Converting negative axis values to positive, handling `axis=None` to flatten arrays
2. **NaN handling**: Implementing three different behaviors for NaN values
3. **Broadcasting**: Ensuring multiple input arrays can be broadcast together
4. **Sample size validation**: Checking minimum sample sizes along the specified axis
5. **Result shaping**: Handling `keepdims` to preserve reduced dimensions

This pattern was repeated in dozens of functions, leading to code duplication, inconsistent behavior, and maintenance burden.

**Sources:** [scipy/stats/_axis_nan_policy.py:1-6]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Statistical Functions (40+)"
        gmean["@_axis_nan_policy_factory<br/>gmean()"]
        hmean["@_axis_nan_policy_factory<br/>hmean()"]
        ttest["@_axis_nan_policy_factory<br/>ttest_1samp()"]
        pearson["@_axis_nan_policy_factory<br/>pearsonr()"]
        kruskal["@_axis_nan_policy_factory<br/>kruskal()"]
        mode["@_axis_nan_policy_factory<br/>mode()"]
        entropy["@_axis_nan_policy_factory<br/>entropy()"]
    end
    
    subgraph "Decorator Factory"
        factory["_axis_nan_policy_factory()<br/>Lines 418-882"]
        config["Configuration<br/>- n_samples<br/>- n_outputs<br/>- paired<br/>- too_small<br/>- default_axis"]
    end
    
    subgraph "Core Processing Pipeline"
        normalize["_normalize_axis_index()<br/>Convert axis to positive"]
        validate["_validate_nan_policy()<br/>Check 'propagate'/'omit'/'raise'"]
        broadcast["_broadcast_arrays()<br/>Align shapes"]
        nan_check["_contains_nan()<br/>Detect NaN values"]
        omit_logic["_axis_nan_policy_impl()<br/>Apply omit logic"]
        small_check["_check_too_small()<br/>Sample size warnings"]
    end
    
    subgraph "Result Processing"
        tuple_conv["result_to_tuple()<br/>Convert to tuple"]
        keepdims_proc["_add_keepdims()<br/>Preserve dimensions"]
        unpack["tuple_to_result()<br/>Unpack result"]
    end
    
    factory --> normalize
    factory --> validate
    factory --> broadcast
    factory --> nan_check
    factory --> omit_logic
    factory --> small_check
    
    gmean --> factory
    hmean --> factory
    ttest --> factory
    pearson --> factory
    kruskal --> factory
    mode --> factory
    entropy --> factory
    
    normalize --> omit_logic
    validate --> omit_logic
    broadcast --> omit_logic
    nan_check --> omit_logic
    
    omit_logic --> small_check
    small_check --> tuple_conv
    tuple_conv --> keepdims_proc
    keepdims_proc --> unpack
```

**Diagram: _axis_nan_policy_factory Processing Pipeline**

The decorator wraps statistical functions and intercepts their `axis`, `nan_policy`, and `keepdims` parameters to provide standardized behavior.

**Sources:** [scipy/stats/_axis_nan_policy.py:418-882](), [scipy/stats/tests/test_axis_nan_policy.py:87-192]()

## Configuration Parameters

The `_axis_nan_policy_factory` decorator accepts extensive configuration to adapt to different function requirements:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `result_to_tuple` | callable | Converts function result to tuple format | required |
| `n_samples` | int | Number of input sample arrays | 1 |
| `n_outputs` | int | Number of values returned by function | required |
| `paired` | bool | Whether samples must have equal length along axis | False |
| `too_small` | int | Minimum sample size; warn if smaller | 0 |
| `default_axis` | int or None | Default axis value if not provided | 0 |
| `kwd_samples` | list[str] | Names of keyword args that are samples | [] |
| `result_unpacker` | callable | Extracts values from result object | None |
| `override` | dict | Override specific behaviors | {} |

**Sources:** [scipy/stats/_axis_nan_policy.py:418-485]()

### Configuration Examples

```mermaid
graph LR
    subgraph "Single Sample (n_samples=1)"
        gmean_ex["gmean(a, axis=0)<br/>n_samples=1<br/>n_outputs=1<br/>paired=False"]
    end
    
    subgraph "Two Samples Unpaired (n_samples=2)"
        ranksums_ex["ranksums(x, y, axis=0)<br/>n_samples=2<br/>n_outputs=2<br/>paired=False"]
    end
    
    subgraph "Two Samples Paired (n_samples=2, paired=True)"
        ttest_rel_ex["ttest_rel(a, b, axis=0)<br/>n_samples=2<br/>n_outputs=7<br/>paired=True"]
    end
    
    subgraph "Multiple Samples (n_samples=3+)"
        kruskal_ex["kruskal(*samples, axis=0)<br/>n_samples=3+<br/>n_outputs=2<br/>paired=False"]
    end
    
    subgraph "Weighted Samples (kwd_samples)"
        gmean_w["gmean(a, weights, axis=0)<br/>n_samples=1<br/>kwd_samples=['weights']<br/>paired=True"]
    end
```

**Diagram: Common Configuration Patterns**

**Sources:** [scipy/stats/tests/test_axis_nan_policy.py:87-192]()

## The Three NaN Policies

The decorator implements three distinct behaviors for handling NaN values:

### 1. propagate (default)

NaN values in input propagate to output. No data is removed; NaN appears in any output slice containing NaN input.

```mermaid
graph LR
    input["Input: [1, 2, NaN, 4, 5]"]
    process["mean() with<br/>nan_policy='propagate'"]
    output["Output: NaN"]
    
    input --> process --> output
```

### 2. omit

NaN values are removed before computation. Only non-NaN values contribute to the statistic.

```mermaid
graph LR
    input["Input: [1, 2, NaN, 4, 5]"]
    filter["Remove NaNs:<br/>[1, 2, 4, 5]"]
    process["mean()"]
    output["Output: 3.0"]
    
    input --> filter --> process --> output
```

### 3. raise

Raises `ValueError` if any NaN values are present in input.

```mermaid
graph LR
    input["Input: [1, 2, NaN, 4, 5]"]
    check["Contains NaN?"]
    error["ValueError:<br/>'input contains nan'"]
    
    input --> check --> error
```

**Diagram: Three NaN Policy Behaviors**

**Sources:** [scipy/stats/_axis_nan_policy.py:113-176]()

## Implementation: The Decorator Wrapper

The decorator generates a wrapper function that intercepts calls to the decorated function:

```mermaid
graph TB
    user_call["User calls:<br/>stats.gmean(data, axis=1,<br/>nan_policy='omit')"]
    
    wrapper["Decorator Wrapper<br/>_axis_nan_policy_decorator()"]
    
    subgraph "Parameter Processing"
        extract["Extract axis, nan_policy,<br/>keepdims from kwargs"]
        default["Apply default_axis<br/>if axis not provided"]
        normalize["Normalize axis:<br/>-1 → ndim-1"]
    end
    
    subgraph "Sample Collection"
        identify["Identify samples:<br/>args + kwd_samples"]
        validate_bc["Validate broadcasting"]
        check_paired["Check paired constraint"]
    end
    
    subgraph "NaN Handling"
        policy_check["Check nan_policy value"]
        has_nan["_contains_nan()"]
        
        prop["'propagate':<br/>Pass through"]
        raise_err["'raise':<br/>ValueError"]
        omit["'omit':<br/>Mask NaNs"]
    end
    
    subgraph "Function Execution"
        move_axis["Move axis to -1"]
        call_func["Call original function"]
        restore_axis["Restore original axis"]
    end
    
    subgraph "Result Processing"
        to_tuple["Convert to tuple"]
        check_small["Check sample size,<br/>emit warnings"]
        add_keepdims["Apply keepdims"]
        from_tuple["Unpack tuple"]
    end
    
    result["Return result"]
    
    user_call --> wrapper
    wrapper --> extract --> default --> normalize
    normalize --> identify --> validate_bc --> check_paired
    check_paired --> policy_check
    
    policy_check --> has_nan
    has_nan -->|"No NaN"| move_axis
    has_nan -->|"Has NaN"| prop
    has_nan -->|"Has NaN"| raise_err
    has_nan -->|"Has NaN"| omit
    
    prop --> move_axis
    omit --> move_axis
    
    move_axis --> call_func --> restore_axis
    restore_axis --> to_tuple --> check_small
    check_small --> add_keepdims --> from_tuple --> result
```

**Diagram: Decorator Wrapper Execution Flow**

**Sources:** [scipy/stats/_axis_nan_policy.py:707-882]()

## Key Implementation Functions

### _axis_nan_policy_impl: Core Logic

The heart of the decorator is `_axis_nan_policy_impl`, which orchestrates the entire processing pipeline:

```mermaid
graph TB
    start["_axis_nan_policy_impl()"]
    
    inputs["samples: array(s)<br/>unpacker: extract result<br/>sentinel: NaN placeholder"]
    
    check_empty["All samples empty?"]
    handle_empty["Return NaN sentinel"]
    
    check_nan["_contains_nan()<br/>for each sample"]
    no_nan["No NaNs found"]
    has_nan["NaNs detected"]
    
    propagate_check["nan_policy ==<br/>'propagate'?"]
    propagate_path["Pass samples<br/>unchanged"]
    
    omit_path["Create masks<br/>for NaN positions"]
    
    sentinel_replace["Replace masked<br/>values with sentinel"]
    
    hypotest_func["Call original<br/>function"]
    
    result_process["Unpack result,<br/>inject NaN where needed"]
    
    start --> inputs --> check_empty
    check_empty -->|Yes| handle_empty
    check_empty -->|No| check_nan
    
    check_nan --> no_nan
    check_nan --> has_nan
    
    no_nan --> hypotest_func
    has_nan --> propagate_check
    
    propagate_check -->|Yes| propagate_path
    propagate_check -->|No| omit_path
    
    propagate_path --> hypotest_func
    omit_path --> sentinel_replace --> hypotest_func
    
    hypotest_func --> result_process
```

**Diagram: _axis_nan_policy_impl Core Logic Flow**

**Sources:** [scipy/stats/_axis_nan_policy.py:177-415]()

### Broadcasting and Axis Movement

The decorator handles complex broadcasting scenarios and moves the working axis to position -1 for internal processing:

```mermaid
graph LR
    subgraph "Input Arrays"
        a1["a: shape (3, 10, 5)<br/>axis=1"]
        a2["b: shape (10, 5)<br/>axis=0"]
    end
    
    subgraph "Broadcasting"
        bc["_broadcast_arrays()<br/>→ (3, 10, 5)"]
    end
    
    subgraph "Axis Movement"
        move["moveaxis(axis, -1)<br/>→ (3, 5, 10)"]
    end
    
    subgraph "Function Execution"
        func["Function operates<br/>on axis=-1"]
    end
    
    subgraph "Result"
        res["shape (3, 5)"]
    end
    
    a1 --> bc
    a2 --> bc
    bc --> move
    move --> func
    func --> res
```

**Diagram: Broadcasting and Axis Standardization**

**Sources:** [scipy/stats/_axis_nan_policy.py:82-111](), [scipy/stats/_axis_nan_policy.py:707-767]()

## Small Sample Warnings

The decorator automatically checks if samples are too small and emits `SmallSampleWarning` with appropriate messages:

| Scenario | Message Constant | Condition |
|----------|------------------|-----------|
| 1D array, omit | `too_small_1d_omit` | After omitting NaNs, sample too small |
| 1D array, not omit | `too_small_1d_not_omit` | Original sample too small |
| ND array, omit | `too_small_nd_omit` | One or more axis-slices too small after omitting NaNs |
| ND array, not omit | `too_small_nd_not_omit` | One or more axis-slices too small |

**Sources:** [scipy/stats/_axis_nan_policy.py:20-45]()

## Usage Examples in scipy.stats

### Example 1: Simple Single-Sample Function

```python
# From scipy/stats/_stats_py.py
@xp_capabilities()
@_axis_nan_policy_factory(
    lambda x: x, n_samples=1, n_outputs=1, too_small=0, paired=True,
    result_to_tuple=lambda x, _: (x,), kwd_samples=['weights']
)
def gmean(a, axis=0, dtype=None, weights=None):
    # Function only implements the core logic
    # axis, nan_policy, keepdims handled by decorator
    xp = array_namespace(a, weights)
    a = xp.asarray(a, dtype=dtype)
    # ... computation ...
    return result
```

**Sources:** [scipy/stats/_stats_py.py:149-230]()

### Example 2: Two-Sample Paired Function

```python
# From scipy/stats/_stats_py.py
@xp_capabilities()
@_axis_nan_policy_factory(
    TtestResult, n_samples=2, paired=True, n_outputs=7, 
    too_small=1, result_to_tuple=_ttest_unpack
)
def ttest_rel(a, b, axis=0, nan_policy='propagate', alternative='two-sided'):
    # Decorator ensures a and b have same shape along axis
    # ... test statistic computation ...
    return TtestResult(statistic=t, pvalue=p, df=df, ...)
```

**Sources:** [scipy/stats/tests/test_axis_nan_policy.py:115-116]()

### Example 3: N-Sample Function with Variable Inputs

```python
# From scipy/stats/_stats_py.py
@_axis_nan_policy_factory(
    lambda x: x, n_samples=None, n_outputs=2, too_small=0
)
def kruskal(*samples, axis=0, nan_policy='propagate'):
    # Decorator handles any number of samples
    # Each sample can have different length (not paired)
    # ... Kruskal-Wallis computation ...
    return statistic, pvalue
```

**Sources:** [scipy/stats/tests/test_axis_nan_policy.py:91]()

## Testing Infrastructure

The test suite validates decorator behavior across dozens of functions with parametrized tests:

```mermaid
graph TB
    subgraph "Test Cases"
        suite["axis_nan_policy_cases<br/>40+ function configurations"]
    end
    
    subgraph "Test Dimensions"
        axis_tests["Axis values:<br/>0, 1, -1, None"]
        nan_tests["NaN policies:<br/>propagate, omit, raise"]
        shape_tests["Array shapes:<br/>1D, 2D, ND"]
        edge_tests["Edge cases:<br/>empty, all-NaN, small"]
    end
    
    subgraph "Validation"
        comp_1d["Compare 1D result<br/>with/without decorator"]
        comp_nd["Compare ND result<br/>slice-by-slice"]
        check_shape["Verify output shape"]
        check_warn["Verify warnings"]
    end
    
    suite --> axis_tests
    suite --> nan_tests
    suite --> shape_tests
    suite --> edge_tests
    
    axis_tests --> comp_1d
    nan_tests --> comp_1d
    shape_tests --> comp_nd
    edge_tests --> check_warn
    
    comp_1d --> check_shape
    comp_nd --> check_shape
```

**Diagram: Test Suite Architecture**

The test framework validates that:
1. 1D behavior matches reference implementations
2. ND behavior is equivalent to looping over all axis-slices
3. Output shapes are correct with various axis/keepdims combinations
4. Warnings are emitted for edge cases

**Sources:** [scipy/stats/tests/test_axis_nan_policy.py:1-1100]()

## Override Mechanisms

The `override` dictionary allows fine-tuning specific behaviors:

```python
# Example: Override NaN propagation behavior
@_axis_nan_policy_factory(
    result_func, n_samples=1, n_outputs=1,
    override={'nan_propagation': False}  # Don't propagate NaN to entire slice
)
def mode(a, axis=0, nan_policy='propagate', keepdims=False):
    # mode() can still return non-NaN values even if slice contains NaN
    # (it counts NaN as a distinct value)
    pass
```

Available override keys:
- `'nan_propagation'`: Control whether NaN in input → NaN in output
- `'domain_check'`: Custom validation for input values

**Sources:** [scipy/stats/_stats_py.py:482-596](), [scipy/stats/_axis_nan_policy.py:440-444]()

## Benefits and Impact

The `_axis_nan_policy_factory` decorator provides:

1. **Code Reduction**: Eliminates ~1000+ lines of repetitive boilerplate across 40+ functions
2. **Consistency**: All functions handle axis/NaN uniformly
3. **Maintainability**: Changes to axis/NaN logic only need to be made once
4. **Correctness**: Comprehensive test suite catches edge cases
5. **Array API Support**: Integrates seamlessly with Array API compatibility layer ([2.2](#2.2))
6. **Extensibility**: New functions can adopt standardized behavior with minimal configuration

**Sources:** [scipy/stats/_axis_nan_policy.py:1-6](), Diagram 4 from high-level architecture overview

---

