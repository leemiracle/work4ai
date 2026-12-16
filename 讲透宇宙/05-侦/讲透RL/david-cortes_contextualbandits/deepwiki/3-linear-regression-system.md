<!-- source: DeepWiki mcp.deepwiki.com · repo david-cortes/contextualbandits · page 3 Linear Regression System · fetched 2026-12-07 -->

# Linear Regression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contextualbandits/linreg/__init__.py](contextualbandits/linreg/__init__.py)

</details>



## Purpose and Scope

The Linear Regression System provides specialized linear regression implementations optimized for contextual bandit algorithms. Unlike standard regression libraries, this system maintains aggregated statistics to support efficient incremental learning through `partial_fit` operations, making it suitable for online learning scenarios where data arrives continuously.

This system focuses exclusively on linear regression with L2 regularization (`LinearRegression`) and elastic net regression with L1+L2 regularization (`ElasticNet`). For the broader contextual bandit algorithms that utilize these regression components, see [Online Contextual Bandits](#2.1). For performance optimization details including Cython extensions, see [Performance and Optimization](#4).

## Core Classes and Components

The system provides two main regression classes designed for contextual bandit applications:

### LinearRegression Class

The `LinearRegression` class implements exact linear regression with L2 regularization, maintaining sufficient statistics for incremental updates.

```mermaid
graph TD
    LR["LinearRegression"] --> Methods["Core Methods"]
    LR --> Attrs["Key Attributes"]
    LR --> Prediction["Prediction Modes"]
    
    Methods --> fit["fit()"]
    Methods --> partial_fit["partial_fit()"]
    Methods --> predict["predict()"]
    
    Attrs --> coef_["coef_: Coefficients"]
    Attrs --> XtX["_XtX: X^T*X Matrix"]
    Attrs --> invXtX["_invXtX: Inverse Matrix"]
    Attrs --> XtY["_XtY: X^T*y Vector"]
    
    Prediction --> predict_ucb["predict_ucb()"]
    Prediction --> predict_thompson["predict_thompson()"]
    
    subgraph "Fitting Methods"
        chol["method='chol'<br/>Cholesky Decomposition"]
        sm["method='sm'<br/>Sherman-Morrison"]
    end
    
    LR --> chol
    LR --> sm
```

**Sources:** [contextualbandits/linreg/__init__.py:39-133]()

Key parameters include:
- `lambda_`: L2 regularization strength
- `method`: Either 'chol' (Cholesky) or 'sm' (Sherman-Morrison) 
- `fit_intercept`: Whether to include intercept term
- `use_float`: Precision control (float32 vs float64)

### ElasticNet Class

The `ElasticNet` class implements elastic net regression with both L1 and L2 regularization, solved through coordinate descent on a non-negative least squares formulation.

```mermaid
graph TD
    EN["ElasticNet"] --> Params["Parameters"]
    EN --> Internal["Internal State"]
    EN --> Solver["Solver"]
    
    Params --> alpha["alpha: Overall strength"]
    Params --> l1_ratio["l1_ratio: L1/L2 balance"]
    Params --> l1_l2["l1/l2: Direct values"]
    
    Internal --> XtX_en["_XtX: Gram Matrix"]
    Internal --> XtY_en["_XtY: Cross Product"]
    Internal --> buffer["_buffer_XtY2: Solver Buffer"]
    Internal --> prev_coef["_prev_coef: Previous Solution"]
    
    Solver --> nnls["Non-Negative Least Squares"]
    Solver --> coord_desc["Coordinate Descent"]
    
    EN --> solve_elasticnet["solve_elasticnet()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:754-833]()

## Implementation Architecture

The linear regression system uses a hybrid approach combining Python interfaces with optimized Cython backends for numerical operations.

### Data Flow and Processing Pipeline

```mermaid
flowchart TD
    Input["Input Data<br/>(X, y, sample_weight)"] --> Process["_process_X_y_w()"]
    
    Process --> TypeCheck["Type & Format Validation"]
    TypeCheck --> SparseCheck{"Sparse Matrix?"}
    
    SparseCheck -->|Yes| CSR["Convert to CSR<br/>Store in Xcsr"]
    SparseCheck -->|No| Dense["Dense Array<br/>Memory Layout Check"]
    
    CSR --> CyFuns["Cython Functions"]
    Dense --> MemCheck["_copy_if_subview()"]
    MemCheck --> CyFuns
    
    CyFuns --> Precision{"use_float?"}
    Precision -->|True| Float["_wrapper_float"]
    Precision -->|False| Double["_wrapper_double"]
    
    Float --> Operations["Matrix Operations"]
    Double --> Operations
    
    Operations --> FitMethod{"Fitting Method"}
    FitMethod -->|chol| Cholesky["fit_model_noinv()<br/>update_running_noinv()"]
    FitMethod -->|sm| ShermanMorrison["fit_model_inv()<br/>update_running_inv()"]
    
    Cholesky --> Results["Update Matrices<br/>& Coefficients"]
    ShermanMorrison --> Results
```

**Sources:** [contextualbandits/linreg/__init__.py:316-368](), [contextualbandits/linreg/__init__.py:10-37]()

### Matrix Storage and Updates

The system maintains different matrix representations depending on the chosen method:

| Method | Primary Matrix | Inverse Matrix | Update Strategy |
|--------|---------------|----------------|-----------------|
| `chol` | `_XtX` (X^T*X) | `_invXtX` (optional) | Cholesky decomposition per batch |
| `sm` | `_invXtX` (inverse) | `_XtX` (computed) | Sherman-Morrison incremental |

**Sources:** [contextualbandits/linreg/__init__.py:200-212]()

## Prediction Modes for Contextual Bandits

The system provides specialized prediction methods tailored for contextual bandit exploration strategies:

### Upper Confidence Bound (UCB) Predictions

```mermaid
graph LR
    X["Input X"] --> predict_ucb["predict_ucb()"]
    predict_ucb --> base_pred["Base Prediction<br/>X * coef_"]
    predict_ucb --> uncertainty["Uncertainty Calculation<br/>sqrt(X * invXtX * X^T)"]
    
    base_pred --> combine["Combine"]
    uncertainty --> alpha_mult["α * uncertainty"]
    alpha_mult --> combine
    
    combine --> ucb_pred["UCB Prediction<br/>μ + α*σ"]
    
    subgraph "Matrix Operation"
        x_A_x["x_A_x_batch()"]
    end
    
    uncertainty --> x_A_x
    x_A_x --> sqrt["sqrt()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:526-593]()

### Thompson Sampling Predictions

Thompson sampling requires sampling coefficients from their estimated distribution:

```mermaid
graph TD
    predict_thompson["predict_thompson()"] --> precompute_check{"precompute_ts?"}
    
    precompute_check -->|True| use_precomp["Use Pre-computed<br/>Eigendecomposition"]
    precompute_check -->|False| runtime_sample["Runtime Sampling"]
    
    use_precomp --> exact_mult{"v_sq == multiplier?"}
    exact_mult -->|Yes| fast_path["mvnorm_from_Eig()"]
    exact_mult -->|No| diff_mult["mvnorm_from_Eig_different_m()"]
    
    runtime_sample --> method_check{"method == 'chol'?"}
    method_check -->|Yes| multivariate_normal["multivariate_normal()"]
    method_check -->|No| from_invcov["mvnorm_from_invcov()"]
    
    fast_path --> sample_unique{"sample_unique?"}
    diff_mult --> sample_unique
    multivariate_normal --> sample_unique
    from_invcov --> sample_unique
    
    sample_unique -->|True| per_obs["Sample per observation"]
    sample_unique -->|False| single_sample["Single sample for all"]
    
    per_obs --> compute_pred["Compute predictions"]
    single_sample --> compute_pred
```

**Sources:** [contextualbandits/linreg/__init__.py:595-752]()

## Performance Optimizations

### Precision Control

The system provides configurable precision to balance memory usage and numerical accuracy:

```python
# Float32 for memory efficiency (default)
model = LinearRegression(use_float=True)

# Float64 for higher precision
model = LinearRegression(use_float=False)
```

**Sources:** [contextualbandits/linreg/__init__.py:165-187]()

### Thompson Sampling Pre-computation

For frequent Thompson sampling, the system can pre-compute eigendecompositions:

```mermaid
graph TD
    precompute_ts["precompute_ts=True"] --> eigen_decomp["Eigendecomposition<br/>of Covariance Matrix"]
    eigen_decomp --> EigMultiplier["_EigMultiplier"]
    eigen_decomp --> EigValsUsed["_EigValsUsed"] 
    eigen_decomp --> EigValsOrig["_EigValsOrig"]
    
    n_presampled["n_presampled > 0"] --> presample["Pre-sample Coefficients"]
    presample --> coef_precomputed["_coef_precomputed"]
    
    EigMultiplier --> fast_sampling["Fast Thompson Sampling"]
    EigValsUsed --> fast_sampling
    EigValsOrig --> fast_sampling
    coef_precomputed --> fast_sampling
```

**Sources:** [contextualbandits/linreg/__init__.py:157-161](), [contextualbandits/linreg/__init__.py:307-314]()

### Memory Layout Optimization

The system includes memory layout optimization for efficient matrix operations:

```python
def _is_row_major(X):
    return X.strides[1] == X.dtype.itemsize

def _copy_if_subview(X):
    # Ensures contiguous memory layout for BLAS operations
    if leading_dimension != expected_dimension:
        X = X.copy()
```

**Sources:** [contextualbandits/linreg/__init__.py:10-28]()

## Integration with Cython Backend

The system delegates computationally intensive operations to Cython extensions:

```mermaid
graph LR
    PythonAPI["Python API<br/>LinearRegression<br/>ElasticNet"] --> Precision{"Precision Choice"}
    
    Precision -->|use_float=True| wrapper_float["_wrapper_float"]
    Precision -->|use_float=False| wrapper_double["_wrapper_double"]
    
    wrapper_float --> CyFunctions["Cython Functions"]
    wrapper_double --> CyFunctions
    
    CyFunctions --> fit_model_noinv["fit_model_noinv()"]
    CyFunctions --> fit_model_inv["fit_model_inv()"]
    CyFunctions --> update_running_noinv["update_running_noinv()"]
    CyFunctions --> update_running_inv["update_running_inv()"]
    CyFunctions --> x_A_x_batch["x_A_x_batch()"]
    CyFunctions --> mvnorm_from_Eig["mvnorm_from_Eig()"]
    CyFunctions --> solve_elasticnet["solve_elasticnet()"]
```

**Sources:** [contextualbandits/linreg/__init__.py:6](), [contextualbandits/linreg/__init__.py:399-433]()

This architecture enables the linear regression system to provide both the flexibility required for research applications and the performance needed for production contextual bandit deployments.

---

