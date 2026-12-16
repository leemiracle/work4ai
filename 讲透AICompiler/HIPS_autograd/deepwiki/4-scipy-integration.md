<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 4 SciPy Integration · fetched 2026-11-17 -->

# SciPy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autograd/scipy/__init__.py](autograd/scipy/__init__.py)
- [autograd/scipy/integrate.py](autograd/scipy/integrate.py)
- [autograd/scipy/signal.py](autograd/scipy/signal.py)
- [autograd/scipy/stats/__init__.py](autograd/scipy/stats/__init__.py)
- [autograd/scipy/stats/beta.py](autograd/scipy/stats/beta.py)
- [autograd/scipy/stats/chi2.py](autograd/scipy/stats/chi2.py)
- [autograd/scipy/stats/gamma.py](autograd/scipy/stats/gamma.py)
- [autograd/scipy/stats/poisson.py](autograd/scipy/stats/poisson.py)
- [tests/test_scipy.py](tests/test_scipy.py)

</details>



This document describes how Autograd integrates with SciPy libraries, enabling automatic differentiation for a wide range of scientific computing functions. This integration allows users to compute gradients of functions that use SciPy operations, making it possible to incorporate these operations in machine learning models and optimization algorithms.

For information about NumPy integration, see [NumPy Integration](#3).

## Overview

Autograd's SciPy integration provides automatic differentiation support for selected modules from the SciPy library, including:

- Statistical distributions (`scipy.stats`)
- Signal processing functions (`scipy.signal`)
- Special mathematical functions (`scipy.special`)
- Differential equation solvers (`scipy.integrate`)
- Linear algebra functions (`scipy.linalg`)

The integration follows the same pattern as NumPy integration but focuses on specialized scientific computing operations.

Sources: [autograd/scipy/__init__.py:1-1]()

## Architecture

The SciPy integration is organized into separate modules that mirror the structure of SciPy itself:

```mermaid
graph TD
    subgraph "Autograd SciPy Integration"
        AutogradScipy["autograd.scipy"]
        Stats["autograd.scipy.stats"]
        Signal["autograd.scipy.signal"]
        Special["autograd.scipy.special"]
        Integrate["autograd.scipy.integrate"]
        Linalg["autograd.scipy.linalg"]
        
        AutogradScipy --> Stats
        AutogradScipy --> Signal
        AutogradScipy --> Special
        AutogradScipy --> Integrate
        AutogradScipy --> Linalg
    end
    
    subgraph "Statistical Distributions"
        Stats --> Beta["beta.py"]
        Stats --> Chi2["chi2.py"]
        Stats --> Gamma["gamma.py"]
        Stats --> Norm["norm.py"]
        Stats --> Poisson["poisson.py"]
        Stats --> T["t.py"]
        Stats --> MVN["multivariate_normal.py"]
        Stats --> Dirichlet["dirichlet.py"]
    end
    
    Core["Autograd Core"] --- AutogradScipy
    User["User Code"] --> AutogradScipy
```

Sources: [autograd/scipy/__init__.py:1-1](), [autograd/scipy/stats/__init__.py:1-13]()

## Implementation Approach

The SciPy integration follows a consistent pattern across all modules:

1. Import the original SciPy function
2. Wrap it with the `primitive` decorator to mark it for differentiation
3. Define vector-Jacobian products (VJPs) using `defvjp` to specify how gradients propagate

This pattern is demonstrated in the following diagram:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Wrapper as "Autograd SciPy Wrapper"
    participant Original as "Original SciPy Function"
    participant VJP as "VJP Definition"
    
    User->>Wrapper: Call function with parameters
    Wrapper->>Original: Forward to original function
    Original-->>Wrapper: Return result
    Wrapper-->>User: Return result
    
    User->>Wrapper: Request gradient
    Wrapper->>VJP: Compute VJP for parameters
    VJP-->>Wrapper: Return gradient information
    Wrapper-->>User: Return gradient
```

Sources: [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/poisson.py:1-20]()

## Module Details

### SciPy Stats

The `scipy.stats` integration provides gradient support for various statistical distributions. Each distribution has primitives for its PDF (probability density function), log-PDF, and CDF (cumulative distribution function).

Supported distributions include:

| Distribution | Functions | File |
|--------------|-----------|------|
| Beta | pdf, logpdf, cdf | stats/beta.py |
| Chi-square | pdf, logpdf, cdf | stats/chi2.py |
| Gamma | pdf, logpdf, cdf | stats/gamma.py |
| Normal | pdf, logpdf, cdf, sf, logcdf, logsf | stats/norm.py |
| Poisson | pmf, logpmf, cdf | stats/poisson.py |
| Student's t | pdf, logpdf, cdf, logcdf | stats/t.py |
| Multivariate normal | pdf, logpdf, entropy | stats/multivariate_normal.py |
| Dirichlet | pdf, logpdf | stats/dirichlet.py |

Example implementation pattern for a distribution:

```mermaid
graph TD
    subgraph "Chi-square Distribution Implementation"
        OrigFunc["Original scipy.stats.chi2 functions"]
        Primitives["Primitives: cdf, logpdf, pdf"]
        GradFuncs["Gradient functions"]
        VJPs["Vector-Jacobian Products"]
        
        OrigFunc --> Primitives
        GradFuncs --> VJPs
        Primitives --> VJPs
    end
```

The implementation typically defines gradient functions specific to each statistical distribution, as seen in the Chi-square example:

```python
def grad_chi2_logpdf(x, df):
    return np.where(df % 1 == 0, (df - x - 2) / (2 * x), 0)
```

Sources: [autograd/scipy/stats/__init__.py:1-13](), [autograd/scipy/stats/chi2.py:1-25](), [autograd/scipy/stats/gamma.py:1-35](), [autograd/scipy/stats/beta.py:1-43](), [autograd/scipy/stats/poisson.py:1-20](), [tests/test_scipy.py:49-226]()

### SciPy Signal

The signal processing module currently focuses on the convolution operation, which is crucial for many signal processing and machine learning applications.

```mermaid
graph TD
    subgraph "Signal Module Implementation"
        Convolve["convolve function"]
        GradConvolve["grad_convolve function"]
        Helper["Helper functions:
        - einsum_tensordot
        - pad_to_full
        - parse_axes
        - compute_conv_size
        - flipped_idxs"]
        
        Convolve --> GradConvolve
        Helper --> Convolve
        Helper --> GradConvolve
    end
```

The convolution implementation is quite sophisticated, supporting:
- Multi-dimensional convolution
- Different convolution modes (full, valid)
- Arbitrary axes for convolution
- Custom dot axes for tensor operations

Sources: [autograd/scipy/signal.py:1-162](), [tests/test_scipy.py:268-327]()

### SciPy Integrate

The integration module provides differentiation support for ordinary differential equation (ODE) solvers, specifically the `odeint` function.

```mermaid
graph TD
    subgraph "Integrate Module"
        Odeint["odeint function"]
        GradOdeint["grad_odeint function"]
        ArgnumsUnpack["argnums_unpack helper"]
        
        Odeint --> GradOdeint
        ArgnumsUnpack --> Odeint
    end
```

The implementation of the gradient for `odeint` is particularly complex as it requires solving an augmented ODE system backward in time to compute the gradient. This approach is based on the adjoint sensitivity method for ODEs.

Sources: [autograd/scipy/integrate.py:1-80](), [tests/test_scipy.py:417-422]()

### SciPy Special

The special module provides differentiation for a wide range of special mathematical functions such as:
- Beta and gamma functions
- Bessel functions
- Error functions
- Polygamma functions
- Logarithm of the sum of exponentials (logsumexp)

Testing for the special functions is particularly thorough, using both the `combo_check` methodology for multiple argument functions and `unary_ufunc_check` for functions with a single argument.

Sources: [tests/test_scipy.py:229-416]()

### SciPy Linalg

The linear algebra module provides differentiation for matrix operations such as:
- Square root of a matrix (`sqrtm`)
- Sylvester equation solver (`solve_sylvester`)
- Banded matrix solver (`solve_banded`)

Because many linear algebra operations require symmetric matrices, a helper function `symmetrize_matrix_arg` is provided to ensure matrix symmetry.

Sources: [tests/test_scipy.py:424-437]()

## Testing Framework

The SciPy integration has a comprehensive testing framework that verifies the correctness of the gradients for all the implemented functions.

```mermaid
graph TD
    subgraph "SciPy Testing Framework"
        Test["test_scipy.py"]
        ComboCheck["combo_check function"]
        UnaryUfuncCheck["unary_ufunc_check function"]
        CheckGrads["check_grads function"]
        
        Test --> ComboCheck
        Test --> UnaryUfuncCheck
        Test --> CheckGrads
        
        subgraph "Test Categories"
            StatsTests["Statistical distribution tests"]
            SignalTests["Signal processing tests"]
            SpecialTests["Special function tests"]
            IntegrateTests["ODE integration tests"]
            LinalgTests["Linear algebra tests"]
        end
        
        ComboCheck --> StatsTests
        ComboCheck --> SignalTests
        ComboCheck --> SpecialTests
        ComboCheck --> IntegrateTests
        ComboCheck --> LinalgTests
    end
```

The testing utilizes several key testing utilities:

1. `combo_check`: Tests functions across various combinations of arguments
2. `unary_ufunc_check`: Tests unary universal functions
3. `check_grads`: Verifies gradient calculations against numerical approximations

Currently, the tests for SciPy functions focus on reverse-mode differentiation (VJPs) as noted in the code comment "Fwd mode not yet implemented for scipy functions".

Sources: [tests/test_scipy.py:1-33](), [tests/test_scipy.py:49-437]()

## Usage Example

Here's a simple example of how the SciPy integration might be used in practice:

```python
import autograd.numpy as np
import autograd.scipy.stats as stats
from autograd import grad

# Define a function that uses a SciPy stats distribution
def neg_log_likelihood(params, data):
    mu, sigma = params
    return -np.sum(stats.norm.logpdf(data, mu, sigma))

# Get the gradient function
grad_neg_log_likelihood = grad(neg_log_likelihood)

# Sample data and initial parameters
data = np.random.randn(100)
initial_params = np.array([0.0, 1.0])

# Compute the gradient
gradient = grad_neg_log_likelihood(initial_params, data)
```

This example demonstrates how users can leverage automatic differentiation with SciPy statistical functions for optimization problems like maximum likelihood estimation.

## Limitations

There are a few limitations to be aware of when using the SciPy integration:

1. Not all SciPy functions are supported yet - only those with defined VJPs
2. Forward-mode differentiation (JVPs) is not yet implemented for SciPy functions
3. Some functions have special constraints (e.g., certain statistical functions require positive parameters)

For functions requiring symmetric matrices, like multivariate normal distributions, use the provided `symmetrize_matrix_arg` helper to ensure proper gradient behavior.

Sources: [tests/test_scipy.py:30-33](), [tests/test_scipy.py:35-47]()

---

