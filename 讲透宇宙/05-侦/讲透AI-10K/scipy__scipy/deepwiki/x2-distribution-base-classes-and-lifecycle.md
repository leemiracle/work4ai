<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Distribution Base Classes and Lifecycle · fetched 2026-11-19 -->

# Distribution Base Classes and Lifecycle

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

This document explains the base classes `rv_continuous` and `rv_discrete` that underpin all probability distributions in `scipy.stats`, including their template method pattern, parameter handling infrastructure, and the lifecycle from distribution class definition through instantiation to frozen distribution objects. 

For information about specific continuous distribution implementations, see [3.2](#3.2). For the distribution fitting infrastructure, see [3.2.2](#3.2.2). For statistical functions that operate on distributions, see [3.1](#3.1).

## Base Class Architecture

The distribution framework is built on two abstract base classes that implement a template method pattern. All ~100 continuous distributions inherit from `rv_continuous`, and all ~20 discrete distributions inherit from `rv_discrete`, both of which share common infrastructure through `rv_generic`.

```mermaid
graph TB
    rv_generic["rv_generic<br/>Common infrastructure:<br/>- random_state property<br/>- _stats_has_moments detection"]
    rv_continuous["rv_continuous<br/>Continuous distributions:<br/>- pdf, cdf, ppf, sf, isf<br/>- logpdf, logcdf, logsf<br/>- moment, entropy<br/>- fit (MLE/MM)"]
    rv_discrete["rv_discrete<br/>Discrete distributions:<br/>- pmf, cdf, ppf, sf, isf<br/>- logpmf, logcdf, logsf<br/>- moment, entropy<br/>- fit (MLE/MM)"]
    
    rv_continuous_frozen["rv_continuous_frozen<br/>Immutable distribution:<br/>- Fixed shape/loc/scale<br/>- Simplified API"]
    rv_discrete_frozen["rv_discrete_frozen<br/>Immutable distribution:<br/>- Fixed shape/loc<br/>- Simplified API"]
    
    norm_gen["norm_gen<br/>Example: Normal distribution"]
    binom_gen["binom_gen<br/>Example: Binomial distribution"]
    
    rv_generic --> rv_continuous
    rv_generic --> rv_discrete
    
    rv_continuous --> norm_gen
    rv_discrete --> binom_gen
    
    rv_continuous -.->|"creates via __call__"| rv_continuous_frozen
    rv_discrete -.->|"creates via __call__"| rv_discrete_frozen
```

**Sources:** [scipy/stats/_distn_infrastructure.py:680-1461](), [scipy/stats/_continuous_distns.py:1-100](), [scipy/stats/_discrete_distns.py:1-50]()

## Template Method Pattern

The distribution framework uses the template method pattern extensively. Public methods (e.g., `pdf`, `cdf`) perform parameter validation and standardization, then delegate to private "template methods" (e.g., `_pdf`, `_cdf`) that subclasses override with distribution-specific implementations.

```mermaid
graph LR
    subgraph "Public API (rv_continuous)"
        pdf["pdf(x, *shapes, loc, scale)"]
        cdf["cdf(x, *shapes, loc, scale)"]
        rvs["rvs(*shapes, loc, scale, size, random_state)"]
        stats["stats(*shapes, loc, scale, moments)"]
    end
    
    subgraph "Parameter Processing"
        parse_args["_parse_args()<br/>Extract shapes, loc, scale"]
        argcheck["_argcheck()<br/>Validate shape parameters"]
        get_support["_get_support()<br/>Compute support [a, b]"]
    end
    
    subgraph "Template Methods (Override These)"
        _pdf["_pdf(x, *shapes)<br/>Standardized PDF"]
        _cdf["_cdf(x, *shapes)<br/>Standardized CDF"]
        _rvs["_rvs(*shapes, size, random_state)<br/>Generate random variates"]
        _stats["_stats(*shapes, moments)<br/>Compute moments"]
    end
    
    pdf --> parse_args
    parse_args --> argcheck
    argcheck --> _pdf
    _pdf -->|"standardize:<br/>x → (x-loc)/scale"| pdf
    
    cdf --> parse_args
    parse_args --> _cdf
    
    rvs --> parse_args
    parse_args --> _rvs
    _rvs -->|"transform:<br/>z → loc + scale*z"| rvs
    
    stats --> parse_args
    parse_args --> _stats
```

**Key Method Categories:**

| Public Method | Template Method | Purpose | Standardization |
|--------------|----------------|---------|-----------------|
| `pdf(x, ...)` | `_pdf(x, *shapes)` | Probability density | Input: `(x-loc)/scale` |
| `cdf(x, ...)` | `_cdf(x, *shapes)` | Cumulative distribution | Input: `(x-loc)/scale` |
| `ppf(q, ...)` | `_ppf(q, *shapes)` | Percent point (inverse CDF) | Output: `loc + scale*z` |
| `rvs(...)` | `_rvs(*shapes, size, random_state)` | Random variates | Output: `loc + scale*z` |
| `stats(...)` | `_stats(*shapes, moments)` | Moments (mean, var, skew, kurt) | Output scaled by loc/scale |
| `entropy(...)` | `_entropy(*shapes)` | Differential entropy | Added: `log(scale)` |

**Sources:** [scipy/stats/_distn_infrastructure.py:1462-2500](), [scipy/stats/_distn_infrastructure.py:52-147]()

### Standardization Flow Example

For `pdf`, the flow demonstrates how parameters move through the system:

```mermaid
sequenceDiagram
    participant User
    participant pdf["pdf (public)"]
    participant parse["_parse_args"]
    participant check["_argcheck"]
    participant _pdf["_pdf (template)"]
    
    User->>pdf: pdf(x=5.2, mu=3.0, sigma=2.0)
    Note over pdf: shapes=(mu, sigma)<br/>loc=0, scale=1 (defaults)
    pdf->>parse: shapes, loc, scale
    parse-->>pdf: (3.0, 2.0), 0, 1
    pdf->>check: _argcheck(3.0, 2.0)
    check-->>pdf: True (valid)
    Note over pdf: Standardize input:<br/>x_std = (5.2 - 0) / 1 = 5.2
    pdf->>_pdf: _pdf(5.2, 3.0, 2.0)
    _pdf-->>pdf: 0.0267 (standardized PDF value)
    Note over pdf: Adjust for scale:<br/>result = 0.0267 / 1
    pdf-->>User: 0.0267
```

**Sources:** [scipy/stats/_distn_infrastructure.py:1600-1650]()

## Parameter Infrastructure

Every distribution has three types of parameters that control its behavior:

### Parameter Types

```mermaid
graph TB
    subgraph "Shape Parameters"
        shapes["Shape parameters (variable count)<br/>- Define distribution family<br/>- Examples: df, alpha, beta<br/>- Stored in distribution class"]
    end
    
    subgraph "Location Parameter"
        loc["loc (default: 0)<br/>- Shifts distribution left/right<br/>- Continuous: affects all x<br/>- Discrete: shifts support"]
    end
    
    subgraph "Scale Parameter"
        scale["scale (default: 1)<br/>- Stretches/compresses distribution<br/>- Continuous only<br/>- Discrete distributions have no scale"]
    end
    
    shapes --> parse["_parse_args(shapes, loc, scale)"]
    loc --> parse
    scale --> parse
    
    parse --> standardized["Standardized form:<br/>x_std = (x - loc) / scale<br/>All _pdf, _cdf operate on x_std"]
```

**Sources:** [scipy/stats/_distn_infrastructure.py:668-677]()

### Dynamic Parameter Parsing

The `_parse_args` method is dynamically generated for each distribution based on its shape parameter count, using code generation:

**Template (from `parse_arg_template`):**
```python
def _parse_args(self, <shape_arg_str> <locscale_in>):
    return (<shape_arg_str>), <locscale_out>

def _parse_args_rvs(self, <shape_arg_str> <locscale_in>, size=None):
    return self._argcheck_rvs(<shape_arg_str> <locscale_out>, size=size)
```

**Generated Example (for Normal distribution with no shapes):**
```python
def _parse_args(self, loc=0, scale=1):
    return (), loc, scale
```

**Generated Example (for Beta distribution with shapes a, b):**
```python
def _parse_args(self, a, b, loc=0, scale=1):
    return (a, b), loc, scale
```

**Sources:** [scipy/stats/_distn_infrastructure.py:668-677]()

## Shape Information System

The `_ShapeInfo` class provides rich metadata about each shape parameter, enabling automatic validation, documentation generation, and bounds checking.

```mermaid
classDiagram
    class _ShapeInfo {
        +string name
        +bool integrality
        +tuple domain
        +tuple inclusive
        +__init__(name, integrality, domain, inclusive)
    }
    
    class rv_continuous {
        +_shape_info() list[_ShapeInfo]
        +numargs int
        +shapes string
        +_construct_argparser()
        +_argcheck()
    }
    
    class norm_gen {
        +_shape_info() []
    }
    
    class beta_gen {
        +_shape_info() [ShapeInfo("a"...), ShapeInfo("b"...)]
    }
    
    class gamma_gen {
        +_shape_info() [ShapeInfo("a", False, (0, inf), (False, False))]
    }
    
    _ShapeInfo --> rv_continuous : "returns list of"
    rv_continuous <|-- norm_gen
    rv_continuous <|-- beta_gen
    rv_continuous <|-- gamma_gen
```

### Shape Information Fields

| Field | Type | Purpose | Example (Beta distribution, parameter `a`) |
|-------|------|---------|-------------------------------------------|
| `name` | str | Parameter name | `"a"` |
| `integrality` | bool | Must be integer? | `False` |
| `domain` | tuple | Valid range | `(0, np.inf)` |
| `inclusive` | tuple | Include endpoints? | `(False, False)` means `0 < a < ∞` |

**Example from Beta distribution:**

```python
# scipy/stats/_continuous_distns.py, beta_gen class
def _shape_info(self):
    ia = _ShapeInfo("a", False, (0, np.inf), (False, False))
    ib = _ShapeInfo("b", False, (0, np.inf), (False, False))
    return [ia, ib]
```

This specifies that beta requires two shape parameters `a` and `b`, both must be positive real numbers (not including 0 or infinity).

**Sources:** [scipy/stats/_distn_infrastructure.py:420-470](), [scipy/stats/_continuous_distns.py:749-752]()

## Distribution Lifecycle

A distribution transitions through several states from class definition to usage:

```mermaid
stateDiagram-v2
    [*] --> DistClass: 1. Define subclass
    
    state DistClass {
        [*] --> _pdf_defined: Override _pdf
        _pdf_defined --> _cdf_defined: Override _cdf
        _cdf_defined --> _rvs_defined: Override _rvs
        _rvs_defined --> _stats_defined: Override _stats
        _stats_defined --> register: Register instance
    }
    
    DistClass --> GenInstance: 2. Module-level instance
    
    state GenInstance {
        note right of GenInstance
            norm = norm_gen(name='norm')
            Callable singleton
        end note
    }
    
    GenInstance --> FunctionCall: 3. Call with args
    FunctionCall --> MethodCall: norm.pdf(x, loc, scale)
    FunctionCall --> FrozenDist: norm(loc=5, scale=2)
    
    state FrozenDist {
        [*] --> FixedParams: Parameters frozen
        FixedParams --> SimplifiedAPI: No loc/scale args
    }
    
    MethodCall --> [*]: Return result
    FrozenDist --> [*]: Return frozen object
```

### Stage 1: Class Definition

Distributions are defined by subclassing `rv_continuous` or `rv_discrete` and overriding template methods:

```python
# Example: Normal distribution
class norm_gen(rv_continuous):
    def _shape_info(self):
        return []  # No shape parameters
    
    def _rvs(self, size=None, random_state=None):
        return random_state.standard_normal(size)
    
    def _pdf(self, x):
        return np.exp(-x**2/2.0) / np.sqrt(2*np.pi)
    
    def _cdf(self, x):
        return sc.ndtr(x)  # Standard normal CDF
    
    def _stats(self):
        return 0.0, 1.0, 0.0, 0.0  # mean, var, skew, kurt
```

**Sources:** [scipy/stats/_continuous_distns.py:394-506]()

### Stage 2: Module-Level Instance

Each distribution class is instantiated once at module import time, creating a callable singleton:

```python
# scipy/stats/_continuous_distns.py
norm = norm_gen(name='norm')
beta = beta_gen(a=0.0, b=1.0, name='beta')
```

Users interact with these instances (e.g., `stats.norm`, `stats.beta`), not the classes directly.

**Sources:** [scipy/stats/_continuous_distns.py:506](), [scipy/stats/distributions.py:8-24]()

### Stage 3: Distribution Usage

The module-level instance supports two usage patterns:

**Pattern A: Direct Method Calls** (parameters passed each time)
```python
# Each call specifies all parameters
stats.norm.pdf(x=1.5, loc=0, scale=1)
stats.norm.rvs(loc=5, scale=2, size=100, random_state=rng)
```

**Pattern B: Frozen Distributions** (parameters fixed once)
```python
# Fix parameters, get immutable object
dist = stats.norm(loc=5, scale=2)
dist.pdf(1.5)  # Uses loc=5, scale=2
dist.rvs(size=100, random_state=rng)
```

**Sources:** [scipy/stats/_distn_infrastructure.py:506-610]()

## Frozen Distribution Objects

Calling a distribution instance with parameters creates a "frozen" distribution object with those parameters fixed:

```mermaid
graph TB
    gen_instance["norm (rv_continuous instance)<br/>Mutable, requires params each call"]
    
    call["norm(loc=5, scale=2)"]
    
    frozen["rv_continuous_frozen<br/>- self.args = (5, 2)<br/>- self.kwds = {}<br/>- self.dist = norm copy<br/>- self.a, self.b = support"]
    
    subgraph "Frozen API"
        frozen_pdf["pdf(x)<br/>No loc/scale args"]
        frozen_cdf["cdf(x)"]
        frozen_rvs["rvs(size, random_state)"]
        frozen_stats["stats(moments)"]
    end
    
    gen_instance -->|"__call__(loc, scale)"| call
    call --> frozen
    
    frozen --> frozen_pdf
    frozen --> frozen_cdf
    frozen --> frozen_rvs
    frozen --> frozen_stats
    
    frozen_pdf -.->|"delegates to"| gen_pdf["self.dist.pdf(x, *self.args, **self.kwds)"]
```

### Frozen Object Implementation

The `rv_frozen` base class stores distribution parameters and delegates to the unfrozen distribution:

```python
class rv_frozen:
    def __init__(self, dist, *args, **kwds):
        self.args = args          # (shapes, loc, scale) or (shapes, loc)
        self.kwds = kwds          # Additional keywords
        self.dist = dist.__class__(**dist._updated_ctor_param())
        shapes, _, _ = self.dist._parse_args(*args, **kwds)
        self.a, self.b = self.dist._get_support(*shapes)
    
    def pdf(self, x):
        return self.dist.pdf(x, *self.args, **self.kwds)
    
    def cdf(self, x):
        return self.dist.cdf(x, *self.args, **self.kwds)
    
    def rvs(self, size=None, random_state=None):
        kwds = self.kwds.copy()
        kwds.update({'size': size, 'random_state': random_state})
        return self.dist.rvs(*self.args, **kwds)
```

**Benefits:**
- Cleaner syntax when using same parameters repeatedly
- No risk of accidentally using wrong parameters
- Faster (no repeated parameter validation)
- Can be pickled and unpickled

**Sources:** [scipy/stats/_distn_infrastructure.py:506-592]()

## Key Template Methods

Distributions customize behavior by overriding specific template methods. The framework provides sensible defaults but allows specialization for accuracy or performance.

### Essential Template Methods

| Method | Required? | Purpose | Default Behavior |
|--------|-----------|---------|------------------|
| `_pdf(x, *shapes)` | Recommended | Probability density | Numerical derivative of `_cdf` |
| `_cdf(x, *shapes)` | Yes (continuous) | Cumulative distribution | Numerical integration of `_pdf` |
| `_ppf(q, *shapes)` | No | Percent point function | Root finding on `_cdf` |
| `_rvs(*shapes, size, random_state)` | Recommended | Random variates | Inverse transform: `_ppf(U)` |
| `_stats(*shapes, moments)` | No | Moments (mean, var, skew, kurt) | Numerical integration |
| `_munp(n, *shapes)` | No | Non-central moments | Numerical integration |
| `_entropy(*shapes)` | No | Differential entropy | Numerical integration |
| `_sf(x, *shapes)` | No | Survival function | `1 - _cdf(x)` |
| `_isf(q, *shapes)` | No | Inverse survival | `_ppf(1 - q)` |
| `_logpdf(x, *shapes)` | No | Log probability density | `log(_pdf(x))` |
| `_logcdf(x, *shapes)` | No | Log cumulative dist | `log(_cdf(x))` |
| `_logsf(x, *shapes)` | No | Log survival | `log(_sf(x))` |

### Template Method Relationships

```mermaid
graph TD
    _pdf["_pdf(x, *shapes)<br/>Override for accuracy"]
    _cdf["_cdf(x, *shapes)<br/>Override for accuracy"]
    _ppf["_ppf(q, *shapes)<br/>Override for speed"]
    _rvs["_rvs(*shapes, size, rs)<br/>Override for speed"]
    _stats["_stats(*shapes, moments)<br/>Override for accuracy"]
    
    _logpdf["_logpdf<br/>Default: log(_pdf)"]
    _sf["_sf<br/>Default: 1 - _cdf"]
    _isf["_isf<br/>Default: _ppf(1-q)"]
    _logcdf["_logcdf<br/>Default: log(_cdf)"]
    _logsf["_logsf<br/>Default: log(_sf)"]
    _munp["_munp(n, *shapes)<br/>Default: integrate x^n * pdf"]
    _entropy["_entropy<br/>Default: integrate -pdf*log(pdf)"]
    
    _pdf -.->|"if not overridden:<br/>numerical deriv"| _cdf
    _cdf -.->|"if not overridden:<br/>root finding"| _ppf
    _ppf -.->|"if not overridden:<br/>inverse transform"| _rvs
    
    _pdf --> _logpdf
    _cdf --> _sf
    _cdf --> _logcdf
    _sf --> _logsf
    _sf --> _isf
    _ppf --> _isf
    
    _pdf -.->|"numerical integration"| _munp
    _munp --> _stats
    _pdf -.->|"numerical integration"| _entropy
    
    style _pdf fill:#f9f9f9
    style _cdf fill:#f9f9f9
    style _ppf fill:#f9f9f9
    style _rvs fill:#f9f9f9
    style _stats fill:#f9f9f9
```

**Sources:** [scipy/stats/_distn_infrastructure.py:1462-2500]()

### Additional Customization Points

Beyond the core template methods, distributions can override:

- **`_argcheck(*shapes)`**: Validate shape parameters (default: returns True)
- **`_get_support(*shapes)`**: Compute distribution support `[a, b]` (default: uses class attributes `self.a`, `self.b`)
- **`_fitstart(data, args)`**: Provide initial guess for `fit()` method (default: method of moments)
- **`fit(data, *args, **kwds)`**: Override entire fitting procedure (some distributions provide analytical MLE)
- **`_shape_info()`**: Return list of `_ShapeInfo` objects describing each shape parameter
- **`_updated_ctor_param()`**: Return dict of constructor parameters for creating new instances

**Sources:** [scipy/stats/_distn_infrastructure.py:1462-1600](), [scipy/stats/_continuous_distns.py:454-491]()

### Example: Normal Distribution Implementation

The normal distribution demonstrates a minimal implementation that overrides only essential methods:

```python
class norm_gen(rv_continuous):
    def _shape_info(self):
        return []  # No shape parameters
    
    def _rvs(self, size=None, random_state=None):
        # Use optimized NumPy implementation
        return random_state.standard_normal(size)
    
    def _pdf(self, x):
        # Standard normal PDF
        return np.exp(-x**2/2.0) / np.sqrt(2*np.pi)
    
    def _cdf(self, x):
        # Use special function for accuracy
        return sc.ndtr(x)
    
    def _ppf(self, q):
        # Use special function inverse
        return sc.ndtri(q)
    
    def _stats(self):
        # Return mean, variance, skewness, kurtosis
        return 0.0, 1.0, 0.0, 0.0
    
    def _entropy(self):
        # Analytical formula
        return 0.5*(np.log(2*np.pi)+1)
    
    # Overrides fit() with analytical MLE
    def fit(self, data, **kwds):
        # ... analytical maximum likelihood estimation
        loc = data.mean()
        scale = np.sqrt(((data - loc)**2).mean())
        return loc, scale
```

The framework automatically provides `sf`, `isf`, `logpdf`, `logcdf`, `logsf`, `moment`, and other methods based on these overrides.

**Sources:** [scipy/stats/_continuous_distns.py:394-506]()

---

