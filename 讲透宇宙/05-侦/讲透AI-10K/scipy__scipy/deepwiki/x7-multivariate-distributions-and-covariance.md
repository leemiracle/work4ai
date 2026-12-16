<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Multivariate Distributions and Covariance · fetched 2026-11-19 -->

# Multivariate Distributions and Covariance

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

This document describes the multivariate distribution implementations in `scipy.stats` and the flexible covariance representation system that enables efficient computation across different covariance matrix structures. Multivariate distributions extend univariate distributions to model multiple correlated random variables simultaneously.

For univariate distributions, see [3.2.1](#3.2.1) and [3.2.2](#3.2.2). For general distribution fitting infrastructure, see [3.2.2](#3.2.2).

## Multivariate Distribution Architecture

SciPy provides multiple multivariate distributions that share common infrastructure for parameter validation, random variate generation, and probability function evaluation. All multivariate distributions inherit from `multi_rv_generic` and produce frozen distributions via `multi_rv_frozen`.

```mermaid
graph TB
    subgraph "Base Classes"
        multi_rv_generic["multi_rv_generic<br/>[_multivariate.py:257-290]"]
        multi_rv_frozen["multi_rv_frozen<br/>[_multivariate.py:292-308]"]
    end
    
    subgraph "Continuous Multivariate Distributions"
        mvn["multivariate_normal_gen<br/>Mean vector + covariance"]
        matrix_norm["matrix_normal_gen<br/>Mean matrix + row/col covariance"]
        mvt["multivariate_t_gen<br/>Location + shape + df"]
        matrix_t["matrix_t_gen<br/>Matrix location + df"]
        dirichlet_gen["dirichlet_gen<br/>Concentration parameters"]
        wishart_gen["wishart_gen<br/>Scale matrix + df"]
        invwishart_gen["invwishart_gen<br/>Scale matrix + df"]
        vonmises_fisher_gen["vonmises_fisher_gen<br/>Directional distribution"]
    end
    
    subgraph "Discrete Multivariate Distributions"
        multinomial_gen["multinomial_gen<br/>Trials + probabilities"]
        dirichlet_multinomial_gen["dirichlet_multinomial_gen<br/>Trials + concentration"]
        mv_hypergeom["multivariate_hypergeom_gen<br/>Population + sample"]
    end
    
    multi_rv_generic --> mvn
    multi_rv_generic --> matrix_norm
    multi_rv_generic --> mvt
    multi_rv_generic --> matrix_t
    multi_rv_generic --> dirichlet_gen
    multi_rv_generic --> wishart_gen
    multi_rv_generic --> invwishart_gen
    multi_rv_generic --> vonmises_fisher_gen
    multi_rv_generic --> multinomial_gen
    multi_rv_generic --> dirichlet_multinomial_gen
    multi_rv_generic --> mv_hypergeom
    
    mvn -.->|"creates frozen"| multi_rv_frozen
    dirichlet_gen -.->|"creates frozen"| multi_rv_frozen
```

**Diagram: Multivariate Distribution Class Hierarchy**

Sources: [scipy/stats/_multivariate.py:257-308](), [scipy/stats/__init__.py:173-196]()

## The Covariance Representation System

The `Covariance` abstraction allows covariance matrices to be represented in multiple forms, enabling efficient computation based on the matrix structure. Instead of always computing with the full covariance matrix, operations can leverage specialized representations like diagonal, precision (inverse covariance), Cholesky decomposition, or eigendecomposition.

### Covariance Class Hierarchy

```mermaid
graph TB
    Covariance["Covariance (Abstract Base)<br/>[_covariance.py:12-200]<br/>Cannot be instantiated directly"]
    
    CovViaDiagonal["CovViaDiagonal<br/>[_covariance.py:203-250]<br/>Stores diagonal vector"]
    CovViaPrecision["CovViaPrecision<br/>[_covariance.py:253-327]<br/>Stores inverse covariance"]
    CovViaCholesky["CovViaCholesky<br/>[_covariance.py:330-397]<br/>Stores lower triangular L"]
    CovViaEigendecomposition["CovViaEigendecomposition<br/>[_covariance.py:400-483]<br/>Stores eigenvalues + eigenvectors"]
    CovViaPSD["CovViaPSD<br/>[_covariance.py:486-591]<br/>Wraps legacy _PSD class"]
    
    Covariance --> CovViaDiagonal
    Covariance --> CovViaPrecision
    Covariance --> CovViaCholesky
    Covariance --> CovViaEigendecomposition
    Covariance --> CovViaPSD
    
    subgraph "Factory Methods"
        from_diagonal["Covariance.from_diagonal()"]
        from_precision["Covariance.from_precision()"]
        from_cholesky["Covariance.from_cholesky()"]
        from_eigendecomposition["Covariance.from_eigendecomposition()"]
    end
    
    from_diagonal -.-> CovViaDiagonal
    from_precision -.-> CovViaPrecision
    from_cholesky -.-> CovViaCholesky
    from_eigendecomposition -.-> CovViaEigendecomposition
```

**Diagram: Covariance Representation Class Hierarchy**

Sources: [scipy/stats/_covariance.py:12-591]()

### Common Covariance Operations

All `Covariance` subclasses implement these core operations:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Whitening | `whiten(x)` | Transform `x` to decorrelated space: `x @ U` where `U @ U.T = Σ⁻¹` |
| Coloring | `colorize(x)` | Inverse of whitening: transform decorrelated `x` back to original space |
| Log pseudo-determinant | `log_pdet` | Compute `log(det(Σ))` efficiently |
| Matrix rank | `rank` | Number of non-zero eigenvalues |
| Shape | `shape` | Dimensions of covariance matrix |
| Full covariance | `covariance` | Reconstruct full covariance matrix |

The key insight is that many operations (like evaluating multivariate normal PDF or generating random variates) can be performed more efficiently using specific representations rather than the full covariance matrix.

**Example: Diagonal Covariance**
For a diagonal covariance matrix with diagonal `d`, whitening is simply `x / sqrt(d)` (element-wise), which is much faster than a matrix multiplication.

**Example: Precision Matrix**
When the precision matrix (inverse covariance) is naturally available, it can be used directly without computing the covariance matrix first.

Sources: [scipy/stats/_covariance.py:12-200](), [scipy/stats/tests/test_multivariate.py:53-163]()

### Covariance Factory Methods and Usage

```mermaid
graph LR
    subgraph "Input Formats"
        diagonal["Diagonal vector d"]
        precision["Precision matrix Λ"]
        cholesky["Cholesky factor L"]
        eigen["Eigenvalues λ + vectors V"]
        array["NumPy array"]
    end
    
    subgraph "Factory Methods"
        fd["from_diagonal(d)"]
        fp["from_precision(Λ)"]
        fc["from_cholesky(L)"]
        fe["from_eigendecomposition(λ, V)"]
    end
    
    subgraph "Covariance Objects"
        covd["CovViaDiagonal"]
        covp["CovViaPrecision"]
        covc["CovViaCholesky"]
        cove["CovViaEigendecomposition"]
    end
    
    subgraph "Used By"
        mvn["multivariate_normal"]
        mvt["multivariate_t"]
        other["Other distributions"]
    end
    
    diagonal --> fd --> covd
    precision --> fp --> covp
    cholesky --> fc --> covc
    eigen --> fe --> cove
    array -.->|"legacy path"| mvn
    
    covd --> mvn
    covp --> mvn
    covc --> mvn
    cove --> mvn
    
    covd --> mvt
    covp --> mvt
    covc --> mvt
    cove --> mvt
    
    mvn --> other
```

**Diagram: Covariance Factory Methods and Distribution Usage**

Sources: [scipy/stats/_covariance.py:43-191](), [scipy/stats/_multivariate.py:460-482]()

## The _PSD Class for Coordinate Computation

The `_PSD` (Positive Semi-Definite) class provides coordinated computation of matrix functions that depend on eigenvalue decomposition. It ensures that the pseudoinverse, log pseudo-determinant, and rank are computed consistently with a common tolerance for negligible eigenvalues.

```mermaid
graph TB
    subgraph "Input"
        M["Symmetric positive<br/>semidefinite matrix M"]
    end
    
    subgraph "_PSD Initialization [_multivariate.py:209-238]"
        eigh["scipy.linalg.eigh(M)<br/>Eigenvalue decomposition"]
        eps["Compute tolerance eps<br/>for small eigenvalues"]
        filter["Filter eigenvalues > eps<br/>d = s[s > eps]"]
        U_compute["U = u * sqrt(s_pinv)"]
    end
    
    subgraph "Computed Attributes"
        rank["rank = len(d)<br/>Number of non-zero eigenvalues"]
        log_pdet["log_pdet = sum(log(d))<br/>Log pseudo-determinant"]
        U["U matrix for whitening<br/>x @ U"]
        V["V = null space eigenvectors<br/>For support checking"]
    end
    
    subgraph "Lazy Attributes"
        pinv["pinv = U @ U.T<br/>Pseudoinverse"]
    end
    
    M --> eigh
    eigh --> eps
    eps --> filter
    filter --> U_compute
    U_compute --> U
    filter --> rank
    filter --> log_pdet
    eigh --> V
    
    U -.->|"used to compute"| pinv
    
    V -.->|"used by"| support_mask["_support_mask(x)<br/>Check if x in support"]
```

**Diagram: _PSD Class Computation Flow**

The `_PSD` class is used internally by `multivariate_normal` when plain arrays are passed as covariance, maintaining backward compatibility with the pre-`Covariance` API. It is wrapped by `CovViaPSD` to provide the `Covariance` interface.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `rank` | int | Number of non-negligible eigenvalues |
| `U` | ndarray | Whitening transformation matrix |
| `log_pdet` | float | Log of pseudo-determinant |
| `pinv` | ndarray (lazy) | Moore-Penrose pseudoinverse |
| `eps` | float | Tolerance for eigenvalue filtering |
| `V` | ndarray | Null space eigenvectors |

Sources: [scipy/stats/_multivariate.py:169-255](), [scipy/stats/_covariance.py:486-591]()

## Multivariate Normal Distribution

The `multivariate_normal` distribution is the most commonly used multivariate distribution, parameterized by a mean vector `μ` and covariance matrix `Σ`. The probability density function is:

f(x) = (2π)^(-k/2) |Σ|^(-1/2) exp(-1/2 (x - μ)ᵀ Σ⁻¹ (x - μ))

where `k` is the dimensionality and `|Σ|` is the determinant of the covariance matrix.

### Parameter Processing Pipeline

```mermaid
graph TB
    subgraph "Input Processing [_multivariate.py:460-482]"
        input_mean["mean parameter"]
        input_cov["cov parameter"]
        allow_singular["allow_singular flag"]
    end
    
    subgraph "Path Selection"
        is_cov_obj{"cov is<br/>Covariance object?"}
        process_cov["_process_parameters_Covariance()<br/>[_multivariate.py:484-493]"]
        process_psd["_process_parameters_psd()<br/>[_multivariate.py:495-560]"]
    end
    
    subgraph "Covariance Object Path"
        check_dim["Check mean broadcast<br/>to cov.shape[-1]"]
        return_cov["Return dim, mean, cov_object"]
    end
    
    subgraph "Array Path (Legacy)"
        infer_dim["Infer dimensionality<br/>from mean or cov"]
        validate["Convert to arrays<br/>Check dimensions"]
        create_psd["_PSD(cov, allow_singular)"]
        wrap["CovViaPSD(psd)"]
        return_psd["Return dim, mean, cov_object"]
    end
    
    input_mean --> is_cov_obj
    input_cov --> is_cov_obj
    allow_singular --> is_cov_obj
    
    is_cov_obj -->|"Yes"| process_cov
    is_cov_obj -->|"No"| process_psd
    
    process_cov --> check_dim --> return_cov
    process_psd --> infer_dim --> validate --> create_psd --> wrap --> return_psd
```

**Diagram: Multivariate Normal Parameter Processing**

Sources: [scipy/stats/_multivariate.py:460-560]()

### Key Methods

The `multivariate_normal_gen` class [scipy/stats/_multivariate.py:346-950]() implements:

| Method | Description | Implementation Note |
|--------|-------------|---------------------|
| `pdf(x, mean, cov)` | Probability density function | Uses `cov.log_pdet` and `cov.whiten(x)` |
| `logpdf(x, mean, cov)` | Log probability density | More numerically stable than log of pdf |
| `cdf(x, mean, cov)` | Cumulative distribution | Calls `_qmvn` for numerical integration |
| `rvs(mean, cov, size)` | Random variates | Generates standard normal, then uses `cov.colorize()` |
| `entropy(mean, cov)` | Differential entropy | `0.5 * (k * (1 + log(2π)) + log_pdet)` |
| `fit(x)` | MLE parameter estimation | Computes sample mean and covariance |

The PDF evaluation [scipy/stats/_multivariate.py:634-661]() uses the covariance object to efficiently compute:
1. `dev = x - mean` (deviation from mean)
2. `maha = cov.whiten(dev)` (whitened deviations)
3. `log_pdf = -0.5 * (k*log(2π) + cov.log_pdet + sum(maha**2))`

Sources: [scipy/stats/_multivariate.py:346-950](), [scipy/stats/tests/test_multivariate.py:164-229]()

### Singular Covariance Matrices

When `allow_singular=True`, multivariate normal can handle singular (rank-deficient) covariance matrices. The PDF is only defined on the support of the distribution (the subspace spanned by non-zero eigenvalues). The `_PSD._support_mask()` method [scipy/stats/_multivariate.py:242-248]() checks if points lie in the support by projecting onto the null space:

```python
residual = np.linalg.norm(x @ self.V, axis=-1)
in_support = residual < self.eps
```

Sources: [scipy/stats/_multivariate.py:242-248](), [scipy/stats/tests/test_multivariate.py:236-287]()

## Other Multivariate Distributions

### Dirichlet Distribution

The Dirichlet distribution [scipy/stats/_multivariate.py:1248-1536]() is a multivariate generalization of the Beta distribution, parameterized by concentration parameters `α = (α₁, ..., αₖ)`. It is commonly used as a prior distribution for categorical probabilities.

**PDF:** f(x₁, ..., xₖ) = (1/B(α)) ∏ᵢ xᵢ^(αᵢ-1)

where B(α) is the multivariate Beta function and ∑ᵢ xᵢ = 1.

**Key Methods:**
- `pdf(x, alpha)` - evaluates the probability density
- `logpdf(x, alpha)` - log probability density using `gammaln` for numerical stability
- `mean(alpha)` - returns `alpha / sum(alpha)`
- `var(alpha)` - returns variance-covariance matrix
- `entropy(alpha)` - differential entropy

Sources: [scipy/stats/_multivariate.py:1248-1536]()

### Wishart and Inverse Wishart Distributions

The Wishart distribution [scipy/stats/_multivariate.py:1673-2097]() is a generalization of the chi-squared distribution to positive definite matrices. It is the distribution of the sample covariance matrix of multivariate normal data.

**Parameters:**
- `df` - degrees of freedom (must be ≥ dimension)
- `scale` - scale matrix (positive definite)

The inverse Wishart [scipy/stats/_multivariate.py:2100-2391]() is the distribution of the inverse of a Wishart random matrix, often used as a prior for covariance matrices in Bayesian statistics.

**Key Properties:**
- `mean()` - for Wishart: `df * scale`; for inverse Wishart: `scale / (df - dim - 1)`
- `mode()` - mode of the distribution
- `entropy()` - differential entropy
- `rvs(size)` - random matrix generation

Sources: [scipy/stats/_multivariate.py:1673-2391](), [scipy/stats/tests/test_multivariate.py:1055-1248]()

### Multivariate t Distribution

The multivariate t-distribution [scipy/stats/_multivariate.py:3207-3593]() generalizes the univariate Student's t-distribution. It has heavier tails than the multivariate normal and is parameterized by:
- `loc` - location vector
- `shape` - positive definite shape matrix
- `df` - degrees of freedom

**PDF:** Uses the multivariate Gamma function and Mahalanobis distance

**Implementation Details:**
- PDF/CDF evaluation uses `_qmvt` [scipy/stats/_qmvnt.py]() for numerical integration
- Random variates generated by: `loc + sqrt(df/chi2) * N(0, shape)`
- Supports the `Covariance` abstraction for the shape matrix

Sources: [scipy/stats/_multivariate.py:3207-3593](), [scipy/stats/_qmvnt.py:1-477]()

### Distribution Summary Table

| Distribution | Parameters | Support | Primary Use Case |
|--------------|------------|---------|------------------|
| `multivariate_normal` | mean, cov | ℝᵏ | Modeling correlated continuous variables |
| `dirichlet` | alpha | Simplex (∑xᵢ=1, xᵢ≥0) | Prior for categorical probabilities |
| `wishart` | df, scale | Positive definite matrices | Distribution of sample covariance |
| `invwishart` | df, scale | Positive definite matrices | Prior for covariance matrices |
| `multivariate_t` | loc, shape, df | ℝᵏ | Heavy-tailed alternative to MVN |
| `multinomial` | n, p | Non-negative integers | Categorical count data |
| `matrix_normal` | mean, rowcov, colcov | Matrices | Matrix-variate data |

Sources: [scipy/stats/_multivariate.py:1-4200](), [scipy/stats/__init__.py:173-196]()

## Integration with Array API

Multivariate distributions do not currently support the Array API compatibility layer. All operations use NumPy arrays directly. The covariance infrastructure uses standard NumPy and SciPy linear algebra routines.

Sources: [scipy/stats/_multivariate.py:1-50](), [scipy/stats/_covariance.py:1-50]()

## Testing Infrastructure

The multivariate distribution tests [scipy/stats/tests/test_multivariate.py]() verify:

1. **Covariance Representations** - all representations produce equivalent results [scipy/stats/tests/test_multivariate.py:101-163]()
2. **PDF/CDF Consistency** - numerical integration of PDF equals CDF
3. **Moment Calculations** - mean, variance match analytical formulas
4. **Random Variate Generation** - K-S tests for distributional correctness
5. **Singular Covariance Handling** - support checking and PDF evaluation
6. **Parameter Validation** - proper error messages for invalid inputs
7. **Backward Compatibility** - plain arrays still work via `CovViaPSD` wrapper

**Example Test Pattern:**
```python
# Test all covariance types produce same results
for cov_type_name in ["Diagonal", "Precision", "Cholesky", "Eigendecomposition"]:
    cov_object = create_covariance(cov_type_name, matrix)
    dist = multivariate_normal(mean, cov_object)
    assert_allclose(dist.pdf(x), reference_pdf)
```

Sources: [scipy/stats/tests/test_multivariate.py:53-236]()

---

