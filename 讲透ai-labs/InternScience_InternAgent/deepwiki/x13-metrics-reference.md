<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Metrics Reference · fetched 2026-11-19 -->

# Metrics Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/metrics.py](tasks/AutoTSF/utils/metrics.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for the evaluation metrics used in the AutoTSF task. All metrics are implemented in [tasks/AutoTSF/utils/metrics.py]() and are used to assess the quality of time series forecasting predictions against ground truth values.

For guidance on interpreting metric results and output artifacts, see [Understanding Results](#5.6.2). For information on how metrics are computed during the evaluation phase, see [Experiment Runner](#5.4.1) and [Training Loop](#5.4.2).

## Overview

The AutoTSF evaluation framework computes seven distinct metrics for each forecasting experiment. These metrics measure different aspects of prediction quality, from absolute error magnitudes to relative errors and correlation patterns. All metrics operate on NumPy arrays where `pred` represents model predictions and `true` represents ground truth values.

**Sources:** [tasks/AutoTSF/utils/metrics.py:1-45]()

## Metric Computation Pipeline

The following diagram illustrates how predictions flow through the metric computation system:

```mermaid
graph TD
    subgraph "Input Data"
        Pred["pred (numpy array)<br/>Model predictions"]
        True["true (numpy array)<br/>Ground truth"]
    end
    
    subgraph "Metric Functions"
        MAE_fn["MAE(pred, true)<br/>np.mean(np.abs(pred - true))"]
        MSE_fn["MSE(pred, true)<br/>np.mean((pred - true) ** 2)"]
        RMSE_fn["RMSE(pred, true)<br/>np.sqrt(MSE(pred, true))"]
        MAPE_fn["MAPE(pred, true)<br/>np.mean(np.abs((pred - true) / true))"]
        MSPE_fn["MSPE(pred, true)<br/>np.mean(np.square((pred - true) / true))"]
        RSE_fn["RSE(pred, true)<br/>Normalized root squared error"]
        CORR_fn["CORR(pred, true)<br/>Correlation coefficient"]
    end
    
    subgraph "Aggregation"
        MetricFn["metric(pred, true)<br/>Returns all 7 metrics as tuple"]
    end
    
    subgraph "Output"
        Results["(mae, mse, rmse, mape, mspe, rse, corr)<br/>Tuple of metric values"]
    end
    
    Pred --> MAE_fn
    True --> MAE_fn
    Pred --> MSE_fn
    True --> MSE_fn
    MSE_fn --> RMSE_fn
    Pred --> MAPE_fn
    True --> MAPE_fn
    Pred --> MSPE_fn
    True --> MSPE_fn
    Pred --> RSE_fn
    True --> RSE_fn
    Pred --> CORR_fn
    True --> CORR_fn
    
    MAE_fn --> MetricFn
    MSE_fn --> MetricFn
    RMSE_fn --> MetricFn
    MAPE_fn --> MetricFn
    MSPE_fn --> MetricFn
    RSE_fn --> MetricFn
    CORR_fn --> MetricFn
    
    MetricFn --> Results
```

**Sources:** [tasks/AutoTSF/utils/metrics.py:35-44]()

## Detailed Metric Specifications

### MAE: Mean Absolute Error

**Function:** `MAE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:15-16]()

**Mathematical Formula:**
```
MAE = (1/n) * Σ|yᵢ - ŷᵢ|
```

**Implementation:**
```python
return np.mean(np.abs(pred - true))
```

**Characteristics:**
- **Scale:** Same units as the original data (not normalized)
- **Range:** [0, ∞), where 0 indicates perfect prediction
- **Sensitivity:** Linear penalty for errors; all deviations weighted equally
- **Robustness:** Less sensitive to outliers than MSE

**Use Cases:**
- Primary metric when all errors should be weighted equally regardless of magnitude
- Preferred when outliers should not dominate the evaluation
- Provides interpretable error magnitude in original data units

**Sources:** [tasks/AutoTSF/utils/metrics.py:15-16]()

---

### MSE: Mean Squared Error

**Function:** `MSE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:19-20]()

**Mathematical Formula:**
```
MSE = (1/n) * Σ(yᵢ - ŷᵢ)²
```

**Implementation:**
```python
return np.mean((pred - true) ** 2)
```

**Characteristics:**
- **Scale:** Squared units of the original data
- **Range:** [0, ∞), where 0 indicates perfect prediction
- **Sensitivity:** Quadratic penalty for errors; large errors weighted heavily
- **Robustness:** Highly sensitive to outliers

**Use Cases:**
- Primary optimization objective during model training (loss function)
- Emphasized when large errors are particularly undesirable
- Foundation for RMSE computation

**Sources:** [tasks/AutoTSF/utils/metrics.py:19-20]()

---

### RMSE: Root Mean Squared Error

**Function:** `RMSE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:23-24]()

**Mathematical Formula:**
```
RMSE = √(MSE) = √[(1/n) * Σ(yᵢ - ŷᵢ)²]
```

**Implementation:**
```python
return np.sqrt(MSE(pred, true))
```

**Characteristics:**
- **Scale:** Same units as the original data (square root of MSE)
- **Range:** [0, ∞), where 0 indicates perfect prediction
- **Sensitivity:** Penalizes large errors more than MAE but returns to original scale
- **Robustness:** Moderately sensitive to outliers

**Use Cases:**
- Preferred over MSE when interpretability in original units is needed
- Standard metric for time series forecasting benchmarks
- Balances sensitivity to large errors with interpretability

**Sources:** [tasks/AutoTSF/utils/metrics.py:23-24]()

---

### MAPE: Mean Absolute Percentage Error

**Function:** `MAPE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:27-28]()

**Mathematical Formula:**
```
MAPE = (1/n) * Σ|(yᵢ - ŷᵢ) / yᵢ|
```

**Implementation:**
```python
return np.mean(np.abs((pred - true) / true))
```

**Characteristics:**
- **Scale:** Percentage (scale-independent)
- **Range:** [0, ∞), where 0 indicates perfect prediction
- **Sensitivity:** Linear in percentage terms; normalized by true values
- **Robustness:** Undefined when true values contain zeros; biased toward underestimation

**Use Cases:**
- Cross-dataset comparison without scale dependency
- Business applications where relative error is more meaningful than absolute error
- **Caution:** Avoid when ground truth values can be zero or near-zero

**Sources:** [tasks/AutoTSF/utils/metrics.py:27-28]()

---

### MSPE: Mean Squared Percentage Error

**Function:** `MSPE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:31-32]()

**Mathematical Formula:**
```
MSPE = (1/n) * Σ[(yᵢ - ŷᵢ) / yᵢ]²
```

**Implementation:**
```python
return np.mean(np.square((pred - true) / true))
```

**Characteristics:**
- **Scale:** Squared percentage (scale-independent)
- **Range:** [0, ∞), where 0 indicates perfect prediction
- **Sensitivity:** Quadratic penalty in percentage terms; heavily penalizes large relative errors
- **Robustness:** Undefined when true values contain zeros; more sensitive to outliers than MAPE

**Use Cases:**
- Scale-independent evaluation with emphasis on large percentage errors
- Percentage-based equivalent of MSE
- **Caution:** Avoid when ground truth values can be zero or near-zero

**Sources:** [tasks/AutoTSF/utils/metrics.py:31-32]()

---

### RSE: Root Squared Error (Normalized)

**Function:** `RSE(pred, true)` at [tasks/AutoTSF/utils/metrics.py:4-5]()

**Mathematical Formula:**
```
RSE = √[Σ(yᵢ - ŷᵢ)²] / √[Σ(yᵢ - ȳ)²]
```
where ȳ is the mean of true values.

**Implementation:**
```python
return np.sqrt(np.sum((true - pred) ** 2)) / np.sqrt(np.sum((true - true.mean()) ** 2))
```

**Characteristics:**
- **Scale:** Dimensionless ratio
- **Range:** [0, ∞), where 0 indicates perfect prediction, 1 indicates performance equivalent to mean prediction
- **Sensitivity:** Normalizes error by the variance of ground truth
- **Robustness:** Scale-independent; compares model against naive baseline (mean predictor)

**Use Cases:**
- Normalized performance metric independent of data scale
- Comparing models across different datasets with different value ranges
- Baseline comparison: RSE < 1 indicates model outperforms mean prediction

**Sources:** [tasks/AutoTSF/utils/metrics.py:4-5]()

---

### CORR: Correlation Coefficient

**Function:** `CORR(pred, true)` at [tasks/AutoTSF/utils/metrics.py:8-12]()

**Mathematical Formula:**
```
CORR = 0.01 * mean[(true - μ_true) * (pred - μ_pred) / √(σ²_true * σ²_pred)]
```
where μ represents mean and σ² represents variance.

**Implementation:**
```python
u = ((true - true.mean(0)) * (pred - pred.mean(0))).sum(0)
d = np.sqrt(((true - true.mean(0)) ** 2 * (pred - pred.mean(0)) ** 2).sum(0))
d += 1e-12  # Numerical stability
return 0.01*(u / d).mean(-1)
```

**Characteristics:**
- **Scale:** Scaled by 0.01 factor (implementation-specific)
- **Range:** Approximately [-0.01, 0.01] for this implementation
- **Sensitivity:** Measures linear relationship strength between predictions and ground truth
- **Robustness:** Includes epsilon (1e-12) for numerical stability when variance is zero

**Use Cases:**
- Assessing whether predictions capture the directional trends in data
- Complementary metric to error-based measures
- **Note:** The 0.01 scaling factor is implementation-specific and differs from standard Pearson correlation

**Sources:** [tasks/AutoTSF/utils/metrics.py:8-12]()

## Metric Aggregation Function

The `metric(pred, true)` function at [tasks/AutoTSF/utils/metrics.py:35-44]() serves as the primary interface for computing all metrics simultaneously.

```mermaid
graph LR
    subgraph "Function Call"
        Input["metric(pred, true)"]
    end
    
    subgraph "Sequential Computation"
        Compute1["mae = MAE(pred, true)"]
        Compute2["mse = MSE(pred, true)"]
        Compute3["rmse = RMSE(pred, true)"]
        Compute4["mape = MAPE(pred, true)"]
        Compute5["mspe = MSPE(pred, true)"]
        Compute6["rse = RSE(pred, true)"]
        Compute7["corr = CORR(pred, true)"]
    end
    
    subgraph "Return Value"
        Output["Tuple:<br/>(mae, mse, rmse,<br/>mape, mspe, rse, corr)"]
    end
    
    Input --> Compute1
    Compute1 --> Compute2
    Compute2 --> Compute3
    Compute3 --> Compute4
    Compute4 --> Compute5
    Compute5 --> Compute6
    Compute6 --> Compute7
    Compute7 --> Output
```

**Return Type:** 7-element tuple of float values in fixed order

**Usage Pattern:**
This function is called by [tasks/AutoTSF/exp/exp_main.py]() during test and validation phases to compute comprehensive evaluation metrics. The returned tuple is unpacked and logged to output files.

**Sources:** [tasks/AutoTSF/utils/metrics.py:35-44]()

## Metric Comparison Table

The following table summarizes the characteristics and appropriate use cases for each metric:

| Metric | Scale | Outlier Sensitivity | Best Use Case | Limitations |
|--------|-------|---------------------|---------------|-------------|
| **MAE** | Original units | Low | General-purpose, interpretable error | Not differentiable at zero |
| **MSE** | Squared units | High | Training loss, penalizing large errors | Non-interpretable scale |
| **RMSE** | Original units | Medium-High | Standard benchmark comparison | More complex than MAE |
| **MAPE** | Percentage | Medium | Cross-scale comparison | Undefined for zero values |
| **MSPE** | Squared percentage | High | Percentage-based with outlier emphasis | Undefined for zero values |
| **RSE** | Dimensionless | Medium | Baseline comparison, normalized evaluation | Less intuitive than RMSE |
| **CORR** | Scaled [-0.01, 0.01] | Low | Trend capture assessment | Implementation-specific scaling |

## Metric Selection Guidelines

### Primary Metrics for Model Comparison

**For general forecasting tasks:**
- **RMSE**: Standard benchmark metric, interpretable in original units
- **MAE**: Robust alternative when outliers should not dominate

**For scale-independent comparison:**
- **RSE**: Compares performance against mean prediction baseline
- **MAPE**: Business-friendly percentage interpretation (when applicable)

**For trend analysis:**
- **CORR**: Assesses directional accuracy independent of magnitude errors

### Metric Computation Order

The metrics are computed independently and can be calculated in any order. However, the `metric()` function enforces a specific return order for consistency:

1. MAE (most interpretable)
2. MSE (training loss)
3. RMSE (standard benchmark)
4. MAPE (relative error)
5. MSPE (squared relative error)
6. RSE (normalized comparison)
7. CORR (trend assessment)

**Sources:** [tasks/AutoTSF/utils/metrics.py:35-44]()

## Implementation Notes

### Numerical Stability

The CORR implementation includes a stability epsilon:
```python
d += 1e-12  # Prevents division by zero
```

This prevents numerical errors when variance is zero or near-zero.

### Input Requirements

All metric functions expect:
- **Input type:** NumPy arrays (1D or multi-dimensional)
- **Shape:** `pred.shape == true.shape`
- **Data type:** Numeric (float or int)
- **Special values:** MAPE and MSPE require `true` to contain no zeros

### Performance Considerations

- All metrics use vectorized NumPy operations for efficiency
- RMSE delegates to MSE for intermediate computation, avoiding redundant calculations
- The `metric()` function computes all metrics in a single pass through the data

**Sources:** [tasks/AutoTSF/utils/metrics.py:1-45]()

---

