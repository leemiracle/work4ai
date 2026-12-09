<!-- source: DeepWiki mcp.deepwiki.com · repo hyperopt/hyperopt · page 5 Random Distributions and Criteria · fetched 2026-11-28 -->

# Random Distributions and Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperopt/criteria.py](hyperopt/criteria.py)
- [hyperopt/rdists.py](hyperopt/rdists.py)

</details>



## Purpose and Scope

This document explains the probability distributions and evaluation criteria used in Hyperopt for hyperparameter optimization. It covers custom distributions defined in Hyperopt that extend scipy.stats and the optimization criteria that guide the search algorithms in selecting promising hyperparameter configurations. For information about search space definition with these distributions, see [Search Space Definition](#2.1).

## Random Distributions

Hyperopt extends the standard distributions available in scipy.stats with additional distributions tailored for hyperparameter optimization. These distributions, defined in `rdists.py`, provide flexible ways to sample from different probability distributions, particularly for quantized parameters (parameters that can only take discrete values).

```mermaid
graph TD
    subgraph "Random Distributions in Hyperopt"
        subgraph "Continuous Distributions"
            loguniform["loguniform_gen
            Y = e^X where X ~ U(low, high)"]
            lognorm["lognorm_gen
            Extended scipy lognormal"]
        end
        
        subgraph "Quantized Distributions"
            quniform["quniform_gen
            Y = q * round(X / q) where X ~ U(low, high)"]
            qloguniform["qloguniform_gen
            Y = q * round(e^X / q) where X ~ U(low, high)"]
            qnormal["qnormal_gen
            Y = q * round(X / q) where X ~ N(mu, sigma)"]
            qlognormal["qlognormal_gen
            Y = q * round(e^X / q) where X ~ N(mu, sigma)"]
        end
    end
    
    loguniform --> qloguniform
    lognorm --> qlognormal
```

Sources: [hyperopt/rdists.py:13-277]()

### Continuous Distributions

#### loguniform Distribution

The `loguniform_gen` class implements a log-uniform distribution where Y = e^X and X ~ U(low, high). This distribution is useful for sampling values across several orders of magnitude, such as learning rates or regularization parameters.

```python
# Core methods in loguniform_gen
_rvs: Generates random samples from the distribution
_pdf: Computes the probability density function
_logpdf: Computes the log probability density function
_cdf: Computes the cumulative distribution function
```

Sources: [hyperopt/rdists.py:13-34]()

#### lognorm Distribution

The `lognorm_gen` class extends scipy's lognormal distribution to make it more convenient for use in Hyperopt's sampling framework. It provides a lognormal distribution parameterized directly by mu and sigma.

Sources: [hyperopt/rdists.py:35-54]()

### Quantized Distributions

Quantized distributions generate discrete values that are multiples of some quantum q. These are particularly useful for integer hyperparameters or parameters that must be discretized to certain steps.

#### quniform Distribution

The `quniform_gen` class implements a quantized uniform distribution where Y = q * round(X / q) and X ~ U(low, high). This is useful for integer hyperparameters with a uniform prior over a range.

```python
# Core methods in quniform_gen
pmf: Computes the probability mass function
logpmf: Computes the log probability mass function
rvs: Generates random samples from the distribution
```

Sources: [hyperopt/rdists.py:80-122]()

#### qloguniform Distribution

The `qloguniform_gen` class implements a quantized log-uniform distribution where Y = q * round(e^X / q) and X ~ U(low, high). This is useful for integer hyperparameters that range over several orders of magnitude.

Sources: [hyperopt/rdists.py:124-177]()

#### qnormal Distribution

The `qnormal_gen` class implements a quantized normal distribution where Y = q * round(X / q) and X ~ N(mu, sigma). This is useful when integer values should be centered around some mean value with decreasing probability further from the mean.

Sources: [hyperopt/rdists.py:180-221]()

#### qlognormal Distribution

The `qlognormal_gen` class implements a quantized log-normal distribution where Y = q * round(e^X / q) and X ~ N(mu, sigma). This is useful for integer hyperparameters that should be concentrated around a certain order of magnitude.

Sources: [hyperopt/rdists.py:224-266]()

### Implementation Details

Each distribution implements key methods required for both sampling and probability calculations:

- `rvs`: Random variate sampling - generates random values from the distribution
- `pmf`/`pdf`: Probability mass/density function - computes the probability at a given point
- `logpmf`/`logpdf`: Log probability - computes the log probability (numerically more stable)
- `cdf`: Cumulative distribution function - computes the probability of values less than or equal to a given value

## Optimization Criteria

Hyperopt uses several criteria to guide the search for optimal hyperparameters. These criteria, defined in `criteria.py`, help determine which points in the search space should be evaluated next.

```mermaid
graph TB
    subgraph "Optimization Criteria"
        subgraph "Expected Improvement (EI)"
            ei_emp["EI_empirical
            Calculates EI from samples"]
            ei_gauss_emp["EI_gaussian_empirical
            Empirical EI for Gaussian"]
            ei_gauss["EI_gaussian
            Analytical EI for Gaussian"]
            logei_gauss["logEI_gaussian
            Log of EI (prevents underflow)"]
        end
        
        subgraph "Upper Confidence Bound"
            ucb["UCB
            mean + zscore * sqrt(var)"]
        end
    end
    
    subgraph "Usage in Algorithms"
        tpe["TPE Algorithm"]
        rand["Random Search"]
        anneal["Simulated Annealing"]
    end
    
    ei_emp --> ei_gauss_emp
    ei_gauss_emp --> ei_gauss
    ei_gauss --> logei_gauss
    
    logei_gauss --> tpe
    ucb --> tpe
```

Sources: [hyperopt/criteria.py:1-97]()

### Expected Improvement (EI)

Expected Improvement is a key criterion in Bayesian optimization that measures the expected amount by which an evaluation will improve upon the current best observed value.

#### EI_empirical

The `EI_empirical` function calculates the expected improvement empirically from a set of samples. It measures the average improvement over a threshold.

```python
def EI_empirical(samples, thresh):
    improvement = np.maximum(samples - thresh, 0)
    return improvement.mean()
```

Sources: [hyperopt/criteria.py:8-14]()

#### EI_gaussian_empirical

The `EI_gaussian_empirical` function estimates the expected improvement of a Gaussian distribution empirically by generating random samples.

Sources: [hyperopt/criteria.py:17-22]()

#### EI_gaussian

The `EI_gaussian` function calculates the expected improvement of a Gaussian distribution analytically, which is more efficient than the empirical approach.

```python
def EI_gaussian(mean, var, thresh):
    sigma = np.sqrt(var)
    score = (mean - thresh) / sigma
    n = scipy.stats.norm
    return sigma * (score * n.cdf(score) + n.pdf(score))
```

Sources: [hyperopt/criteria.py:25-33]()

#### logEI_gaussian

The `logEI_gaussian` function calculates the logarithm of the expected improvement, which helps avoid numerical underflow in cases where the expected improvement is extremely small.

Sources: [hyperopt/criteria.py:36-83]()

### Upper Confidence Bound (UCB)

The Upper Confidence Bound criterion balances exploration and exploitation by favoring points with high predicted means or high uncertainty.

```python
def UCB(mean, var, zscore):
    return mean + np.sqrt(var) * zscore
```

The `zscore` parameter controls the trade-off between exploration (high uncertainty) and exploitation (high mean).

Sources: [hyperopt/criteria.py:86-93]()

## Integration with Search Algorithms

The distributions and criteria described in this document are integral components of Hyperopt's search algorithms. Here's how they fit together:

```mermaid
flowchart TD
    subgraph "Search Space Definition"
        hp["hp.* Functions"]
        rdists["Random Distributions
        loguniform, quniform, etc."]
    end
    
    subgraph "Search Algorithms"
        tpe["TPE Algorithm"]
        random["Random Search"]
        anneal["Simulated Annealing"]
    end
    
    subgraph "Optimization Criteria"
        ei["Expected Improvement"]
        ucb["Upper Confidence Bound"]
    end
    
    subgraph "Evaluation Process"
        suggest["Suggest Parameters"]
        evaluate["Evaluate Objective"]
        update["Update Model"]
    end
    
    hp --> rdists
    rdists --> suggest
    
    suggest --> evaluate
    evaluate --> update
    update --> suggest
    
    tpe --> suggest
    random --> suggest
    anneal --> suggest
    
    ei --> tpe
    ucb --> tpe
```

Sources: [hyperopt/rdists.py:13-277](), [hyperopt/criteria.py:1-97]()

### Usage Example

When defining a search space in Hyperopt, you use the probability distributions indirectly through the `hp.*` functions. The search algorithms then use these distributions together with optimization criteria to guide the search process.

| Distribution | hp Function | Usage Example |
|--------------|-------------|---------------|
| loguniform | hp.loguniform | `hp.loguniform('learning_rate', -5, 0)` |
| quniform | hp.quniform | `hp.quniform('num_layers', 1, 5, 1)` |
| qloguniform | hp.qloguniform | `hp.qloguniform('num_units', 3, 8, 1)` |
| qnormal | hp.qnormal | `hp.qnormal('dropout', 0.5, 0.1, 0.05)` |
| qlognormal | hp.qlognormal | `hp.qlognormal('num_units', 6, 1, 1)` |

## Technical Implementation Details

The random distribution classes in Hyperopt are designed to either extend or complement the distributions provided by scipy.stats. Some extend existing scipy.stats classes (like `lognorm_gen`), while others are implemented from scratch (like the quantized distributions).

For the quantized distributions, the implementation uses a probability mass function (PMF) that handles the discretization of the continuous distributions. A utility function `safe_int_cast` ensures that quantized values are correctly converted to integers.

Sources: [hyperopt/rdists.py:13-277]()

Similarly, the criteria functions are implemented with careful attention to numerical stability, particularly in the case of `logEI_gaussian`, which avoids underflow in cases where the threshold is far from the mean.

Sources: [hyperopt/criteria.py:1-97]()

## Summary

Hyperopt's random distributions and criteria form the foundation of its hyperparameter optimization capabilities. The custom distributions allow for flexible search space definitions, while the optimization criteria guide the search algorithms towards promising areas of the search space. Together, they enable Hyperopt to efficiently optimize hyperparameters for machine learning models.

---

