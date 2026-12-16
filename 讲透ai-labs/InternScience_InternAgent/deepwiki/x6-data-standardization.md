<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Data Standardization · fetched 2026-11-19 -->

# Data Standardization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/utils/tools.py](tasks/AutoTSF/utils/tools.py)

</details>



## Purpose and Scope

This page documents the data standardization mechanism used in the AutoTSF task to normalize time series data before training and denormalize predictions for evaluation. Data standardization is a critical preprocessing step that ensures numerical stability during neural network training and enables fair comparison of results across different scales.

For broader data preprocessing topics including time features and data splitting, see [Data Preprocessing](#5.3.3). For information on how standardization integrates into the training loop, see [Training Loop (Exp_Main)](#5.4.2).

---

## Why Data Standardization Matters

Time series datasets often contain features with vastly different scales. For example, in the ETT datasets, temperature might range from -20 to 40 degrees, while oil temperature could range from 0 to 200 degrees. Without standardization:

- Neural network training becomes unstable due to large gradient magnitudes
- Features with larger scales dominate the loss function
- Learning rates must be tuned carefully to accommodate different feature scales
- Model convergence is slower and less reliable

The AutoTSF implementation uses z-score normalization (standardization) to transform all features to have zero mean and unit variance, then applies the inverse transformation to predictions to restore the original scale for evaluation.

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

---

## StandardScaler Implementation

### Class Structure

The `StandardScaler` class provides a simple but essential standardization interface:

```mermaid
classDiagram
    class StandardScaler {
        +float mean
        +float std
        +__init__(mean, std)
        +transform(data) ndarray
        +inverse_transform(data) ndarray
    }
    
    note for StandardScaler "Z-score normalization:\ntransform: (x - μ) / σ\ninverse: (x * σ) + μ"
```

**Diagram: StandardScaler Class Structure**

The scaler stores two statistics computed from the training data:

| Attribute | Type | Description |
|-----------|------|-------------|
| `mean` | `float` or `ndarray` | Mean value(s) of training data features |
| `std` | `float` or `ndarray` | Standard deviation(s) of training data features |

**Sources:** [tasks/AutoTSF/utils/tools.py:73-76]()

---

### Transform Method

The `transform` method applies z-score normalization to input data:

```python
def transform(self, data):
    return (data - self.mean) / self.std
```

**Mathematical Formula:**

$$x_{normalized} = \frac{x - \mu}{\sigma}$$

Where:
- $x$ is the raw input data
- $\mu$ is the mean computed from training data
- $\sigma$ is the standard deviation computed from training data
- $x_{normalized}$ has mean ≈ 0 and std ≈ 1

**Key Characteristics:**
- The transformation is **deterministic** and **invertible**
- Mean and std are computed **only from training data** to prevent data leakage
- The same mean/std are applied to validation and test sets
- Supports both scalar and vector statistics for multi-variate time series

**Sources:** [tasks/AutoTSF/utils/tools.py:78-79]()

---

### Inverse Transform Method

The `inverse_transform` method restores data to its original scale:

```python
def inverse_transform(self, data):
    return (data * self.std) + self.mean
```

**Mathematical Formula:**

$$x_{original} = x_{normalized} \times \sigma + \mu$$

This operation is critical for:
- Converting model predictions back to interpretable units
- Computing evaluation metrics on the original scale
- Generating visualizations that match ground truth data

**Sources:** [tasks/AutoTSF/utils/tools.py:81-82]()

---

## Usage in the Pipeline

### Data Flow Through Standardization

```mermaid
graph TB
    subgraph DataLoading["Data Loading Phase"]
        RawData["Raw CSV Data<br/>(ETTh1.csv, ETTm1.csv, etc.)"]
        TrainSplit["Training Split<br/>(border1s[0]:border1s[1])"]
        ValSplit["Validation Split<br/>(border2s[0]:border2s[1])"]
        TestSplit["Test Split<br/>(border2s[0]:border2s[1])"]
    end
    
    subgraph Fitting["Scaler Fitting (Train Only)"]
        ComputeMean["Compute mean:<br/>train_data.mean(axis=0)"]
        ComputeStd["Compute std:<br/>train_data.std(axis=0)"]
        CreateScaler["StandardScaler(mean, std)"]
    end
    
    subgraph Transform["Transform All Splits"]
        TransformTrain["scaler.transform(train_data)"]
        TransformVal["scaler.transform(val_data)"]
        TransformTest["scaler.transform(test_data)"]
    end
    
    subgraph Training["Model Training"]
        ForwardPass["Forward pass on<br/>normalized data"]
        LossComp["Compute MSE loss<br/>(still normalized)"]
    end
    
    subgraph Evaluation["Evaluation Phase"]
        Predictions["Model predictions<br/>(normalized scale)"]
        InverseTransform["scaler.inverse_transform(preds)"]
        InverseGT["scaler.inverse_transform(true)"]
        ComputeMetrics["Calculate MAE, MSE, RMSE<br/>(original scale)"]
    end
    
    RawData --> TrainSplit
    RawData --> ValSplit
    RawData --> TestSplit
    
    TrainSplit --> ComputeMean
    TrainSplit --> ComputeStd
    ComputeMean --> CreateScaler
    ComputeStd --> CreateScaler
    
    CreateScaler --> TransformTrain
    CreateScaler --> TransformVal
    CreateScaler --> TransformTest
    
    TransformTrain --> ForwardPass
    TransformVal --> ForwardPass
    ForwardPass --> LossComp
    
    TransformTest --> Predictions
    Predictions --> InverseTransform
    TestSplit --> InverseGT
    InverseTransform --> ComputeMetrics
    InverseGT --> ComputeMetrics
```

**Diagram: Standardization in the AutoTSF Pipeline**

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

---

### Training Phase Usage

During training, standardization is applied in the dataset's `__init__` method. The typical pattern in AutoTSF dataset classes:

| Step | Action | Code Location |
|------|--------|---------------|
| 1. Load data | Read CSV file using pandas | Dataset class `__init__` |
| 2. Split data | Create train/val/test borders | Dataset class `__init__` |
| 3. Fit scaler | Compute mean/std from training split only | Dataset class `__init__` |
| 4. Transform all | Apply `scaler.transform()` to all splits | Dataset class `__getitem__` or preprocessing |
| 5. Training | Model sees only normalized data | `Exp_Main.train()` |

**Critical Implementation Detail:** The scaler is fit **only on the training data** to prevent information leakage from validation or test sets. This ensures the model never sees statistics from future data.

**Sources:** [tasks/AutoTSF/data_provider/data_loader.py]() (Dataset implementations)

---

### Evaluation Phase Usage

During evaluation and prediction, the inverse transformation restores the original scale:

```mermaid
graph LR
    ModelOutput["Model Output<br/>(normalized)"]
    InvPreds["scaler.inverse_transform(preds)"]
    InvTrue["scaler.inverse_transform(true)"]
    Metrics["metric(inv_preds, inv_true)<br/>MAE, MSE, RMSE, etc."]
    
    ModelOutput --> InvPreds
    ModelOutput --> InvTrue
    InvPreds --> Metrics
    InvTrue --> Metrics
```

**Diagram: Inverse Transformation for Evaluation**

**Why Inverse Transform Both Predictions and Ground Truth?**

In the AutoTSF implementation, both predictions and ground truth are in normalized space during the forward pass. The inverse transformation is applied to both before computing metrics to ensure:

- Metrics are interpretable in original units
- Results can be compared across different datasets and scales
- Visualizations match the original data distribution

**Sources:** [tasks/AutoTSF/utils/tools.py:81-82](), [tasks/AutoTSF/exp/exp_main.py]()

---

## Mathematical Properties

### Z-Score Normalization

The StandardScaler implements z-score normalization with the following properties:

| Property | Description |
|----------|-------------|
| **Linearity** | The transformation is a linear affine function |
| **Invertibility** | `inverse_transform(transform(x))` ≈ `x` (up to floating point precision) |
| **Center & Scale** | Transforms data to mean ≈ 0 and std ≈ 1 |
| **Outlier Sensitivity** | Sensitive to outliers (mean and std can be skewed) |
| **Feature Independence** | Each feature dimension is standardized independently |

### Numerical Stability

The implementation uses simple arithmetic operations that are numerically stable for typical time series data. However, considerations include:

- **Division by zero:** If `std = 0` (constant feature), division will produce `inf` or `nan`
- **Floating point precision:** Very small std values may cause numerical issues
- **Broadcasting:** NumPy broadcasting allows the same scaler to work with different batch sizes

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

---

## Code Entity Mapping

### StandardScaler in the Codebase

```mermaid
graph TB
    UtilsTools["utils/tools.py"]
    StandardScalerClass["StandardScaler class<br/>lines 73-82"]
    
    DatasetClasses["Dataset Classes<br/>(data_loader.py)"]
    ETTHour["Dataset_ETT_hour"]
    ETTMinute["Dataset_ETT_minute"]
    Custom["Dataset_Custom"]
    Pred["Dataset_Pred"]
    
    ExpMain["exp/exp_main.py"]
    ValiMethod["Exp_Main.vali()"]
    TestMethod["Exp_Main.test()"]
    PredMethod["Exp_Main.predict()"]
    
    UtilsTools --> StandardScalerClass
    
    StandardScalerClass -.->|"imported by"| DatasetClasses
    DatasetClasses --> ETTHour
    DatasetClasses --> ETTMinute
    DatasetClasses --> Custom
    DatasetClasses --> Pred
    
    ETTHour -.->|"creates scaler<br/>in __init__"| StandardScalerClass
    ETTMinute -.->|"creates scaler<br/>in __init__"| StandardScalerClass
    Custom -.->|"creates scaler<br/>in __init__"| StandardScalerClass
    Pred -.->|"creates scaler<br/>in __init__"| StandardScalerClass
    
    StandardScalerClass -.->|"used for<br/>inverse_transform"| ExpMain
    ExpMain --> ValiMethod
    ExpMain --> TestMethod
    ExpMain --> PredMethod
```

**Diagram: StandardScaler Usage Across Modules**

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82](), [tasks/AutoTSF/data_provider/data_loader.py](), [tasks/AutoTSF/exp/exp_main.py]()

---

## Best Practices

### When to Use StandardScaler

| Scenario | Recommendation |
|----------|----------------|
| **Time series forecasting** | ✅ Always use for neural network models |
| **Multi-variate data** | ✅ Standardize each feature independently |
| **Single-variate data** | ✅ Still beneficial for numerical stability |
| **Tree-based models** | ❌ Not required (decision trees are scale-invariant) |
| **Data with known physical bounds** | ⚠️ Consider min-max scaling instead |

### Common Pitfalls to Avoid

1. **Fitting on validation/test data:** Always fit scaler only on training data
2. **Forgetting inverse transform:** Predictions must be inverse-transformed before evaluation
3. **Inconsistent scaling:** Use the same scaler instance for all data splits
4. **Scaling targets differently:** In regression, scale features and targets with the same approach
5. **Not handling constant features:** Check for zero std before division

### Implementation Checklist

- [ ] Compute mean and std from training data only
- [ ] Apply `transform()` to all data splits (train, val, test)
- [ ] Train model on normalized data
- [ ] Apply `inverse_transform()` to predictions before computing metrics
- [ ] Apply `inverse_transform()` to ground truth if it was also normalized
- [ ] Save scaler statistics for deployment/inference

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

---

## Integration with Other Components

The `StandardScaler` integrates with several other AutoTSF components:

| Component | Interaction | Details |
|-----------|-------------|---------|
| **Data Loader** | Creates scaler | Dataset classes instantiate `StandardScaler` during `__init__` |
| **Training Loop** | Uses normalized data | `Exp_Main.train()` operates on transformed data |
| **Evaluation** | Inverse transforms | `Exp_Main.test()` and `vali()` restore original scale |
| **Metrics** | Computed on original scale | All metrics in `metrics.py` expect denormalized data |
| **Visualization** | Plots original scale | `visual()` function expects inverse-transformed data |

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82](), [tasks/AutoTSF/utils/metrics.py](), [tasks/AutoTSF/utils/tools.py:85-94]()

---

## Summary

The `StandardScaler` class provides essential data normalization capabilities for the AutoTSF task:

- **Simple API:** Two methods (`transform` and `inverse_transform`) for z-score normalization
- **Correct usage:** Fit on training data only, transform all splits, inverse transform predictions
- **Critical for training:** Ensures numerical stability and balanced feature contributions
- **Essential for evaluation:** Metrics must be computed on original scale for interpretability

The implementation is lightweight, efficient, and follows best practices for machine learning pipelines by preventing data leakage and maintaining clear separation between training-time statistics and inference-time transformations.

**Sources:** [tasks/AutoTSF/utils/tools.py:73-82]()

---

